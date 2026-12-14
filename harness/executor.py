"""Executa as variantes de um caso e coleta uma linha por execução."""

from __future__ import annotations

import json
import os
import platform
import statistics
import subprocess
import time
from datetime import UTC, datetime
from typing import Any

import psycopg

from .casos import RAIZ, Caso, dividir
from .plano import metricas

DSN = os.environ.get("LAB_DSN", "postgresql://lab:lab@localhost:5433/lab")
CONFIGS = ("shared_buffers", "work_mem", "effective_cache_size", "random_page_cost", "jit",
           "max_parallel_workers_per_gather", "default_statistics_target")
INSTAVEL_CV = 0.15  # desvio-padrão / média acima disso: resultado marcado como instável...
RUIDO_MS = 0.05     # ...a menos que o desvio absoluto seja menor que o ruído do relógio


def contexto(conn: psycopg.Connection) -> dict[str, Any]:
    """Tudo o que é preciso para saber se dois resultados são comparáveis."""
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True).stdout
    sujo = subprocess.run(["git", "status", "--porcelain"], cwd=RAIZ, capture_output=True, text=True).stdout
    cpu = platform.processor() or platform.machine()
    try:
        with open("/proc/cpuinfo") as f:
            cpu = next(linha.split(":", 1)[1].strip() for linha in f if linha.startswith("model name"))
    except (OSError, StopIteration):
        pass
    with conn.cursor() as cur:
        versao = cur.execute("show server_version").fetchall()[0][0]
        configs = {c: cur.execute(f"show {c}").fetchall()[0][0] for c in CONFIGS}
        linhas = cur.execute(
            "select coalesce((select reltuples::bigint from pg_class where oid = to_regclass('lab.events')), 0)"
        ).fetchall()[0][0]
    return {
        "pg_version": versao,
        "git_sha": (sha.strip() or "sem-git") + ("-sujo" if sujo.strip() else ""),
        "cpu": f"{cpu} x{os.cpu_count()}",
        "dataset_rows": int(linhas),
        "settings": json.dumps(configs, sort_keys=True),
    }


def executar_script(conn: psycopg.Connection, sql: str) -> None:
    """Um comando por vez em autocommit: VACUUM e CREATE INDEX CONCURRENTLY não aceitam transação."""
    with conn.cursor() as cur:
        for comando in dividir(sql):
            cur.execute(comando)


def tamanho_indices(conn: psycopg.Connection, nomes: list[str]) -> int:
    """Bytes dos índices que o plano usou: o custo em disco da solução."""
    if not nomes:
        return 0
    with conn.cursor() as cur:
        return int(cur.execute(
            "select coalesce(sum(pg_relation_size(c.oid)), 0) from pg_class c "
            "where c.relkind = 'i' and c.relname = any(%s)", (nomes,)
        ).fetchall()[0][0])


def medir(conn: psycopg.Connection, preparo: list[str], consulta: str) -> tuple[dict[str, Any], list]:
    """Uma execução: dentro de transação desfeita no fim (DML e SET não deixam rastro)."""
    with conn.transaction(force_rollback=True), conn.cursor() as cur:
        for comando in preparo:
            cur.execute(comando)
        explain = cur.execute(f"explain (analyze, buffers, format json) {consulta}").fetchall()[0][0]
    return metricas(explain), explain


def rodar_caso(caso: Caso, n: int, manter: bool = False) -> list[dict[str, Any]]:
    linhas: list[dict[str, Any]] = []
    pasta_planos = RAIZ / "results" / "planos" / caso.id
    pasta_planos.mkdir(parents=True, exist_ok=True)
    with psycopg.connect(DSN, autocommit=True) as conn:
        ctx = contexto(conn)
        executar_script(conn, caso.sql("teardown"))  # estado do "before": sem a solução
        for variante in ("before", "after"):
            if variante == "after":
                t0 = time.perf_counter()
                executar_script(conn, caso.sql("setup"))
                custo_setup = time.perf_counter() - t0
            preparo, consulta = caso.variante(variante)
            for execucao in range(n + 1):  # a execução 0 é o aquecimento (cache frio)
                m, explain = medir(conn, preparo, consulta)
                if execucao == 0:
                    bytes_indices = tamanho_indices(conn, m["indexes"])
                linhas.append({
                    "case_id": caso.id, "variant": variante, "run": execucao, "cold": execucao == 0,
                    **{k: v for k, v in m.items() if k != "indexes"}, "indexes": ",".join(m["indexes"]),
                    "index_bytes": bytes_indices,
                    "setup_s": custo_setup if variante == "after" else 0.0,
                    "measured_at": datetime.now(UTC), **ctx,
                })
            (pasta_planos / f"{variante}.json").write_text(json.dumps(explain, indent=2))
        if not manter:
            executar_script(conn, caso.sql("cleanup") or caso.sql("teardown"))
    return linhas


def resumo(linhas: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    out = {}
    for variante in ("before", "after"):
        ms = sorted(r["exec_ms"] for r in linhas if r["variant"] == variante and not r["cold"])
        if not ms:
            continue
        media = statistics.fmean(ms)
        desvio = statistics.pstdev(ms)
        cv = desvio / media if media else 0.0
        out[variante] = {
            "p50": statistics.median(ms),
            "p95": ms[min(len(ms) - 1, round(0.95 * (len(ms) - 1)))],
            "cv": cv,
            "instavel": cv > INSTAVEL_CV and desvio > RUIDO_MS,
        }
    return out

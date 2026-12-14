"""Baselines versionadas e comparação: o plano vira contrato.

baselines/<TAMANHO>/<caso>.json guarda, por variante, o formato do plano, a impressão digital,
os índices usados e o p50; e o speedup before/after. A comparação (ADR 0003):

- formato do plano do `after` diferente da baseline  -> FALHA (a solução parou de ser usada);
- formato do `before` diferente                        -> aviso (o problema mudou de cara);
- speedup abaixo de min(1/4 da baseline, 20x), se a baseline >= 2x -> FALHA (regressão).

Milissegundos absolutos não são comparados: a máquina do CI não é a da baseline.
"""

from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

from .casos import RAIZ

PASTA = RAIZ / "baselines"
TAMANHOS = {"S": 1_000_000, "M": 5_000_000, "L": 20_000_000, "XL": 50_000_000}
FATOR_REGRESSAO = 0.25
TETO_DO_LIMITE = 20.0  # 8.000x vs 3.000x é ruído de microssegundos, não regressão
SPEEDUP_MINIMO_PARA_COMPARAR = 2.0


def tamanho(linhas: int) -> str:
    return min(TAMANHOS, key=lambda t: abs(TAMANHOS[t] - linhas))


def resumir(arquivo: Path) -> tuple[str, dict[str, dict[str, Any]]]:
    linhas = [r for r in pq.read_table(arquivo).to_pylist() if not r["cold"]]
    grupos: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in linhas:
        grupos[(r["case_id"], r["variant"])].append(r)
    casos: dict[str, dict[str, Any]] = defaultdict(dict)
    for (caso, variante), rs in grupos.items():
        casos[caso][variante] = {
            "shape": rs[-1]["shape"],
            "fingerprint": rs[-1]["fingerprint"],
            "indexes": [i for i in rs[-1]["indexes"].split(",") if i],
            "p50_ms": round(statistics.median(r["exec_ms"] for r in rs), 3),
        }
    for v in casos.values():
        v["speedup"] = round(v["before"]["p50_ms"] / v["after"]["p50_ms"], 2)
    return tamanho(linhas[0]["dataset_rows"]), casos


def gravar(arquivo: Path) -> list[Path]:
    rotulo, casos = resumir(arquivo)
    pasta = PASTA / rotulo
    pasta.mkdir(parents=True, exist_ok=True)
    escritos = []
    for caso, dados in sorted(casos.items()):
        destino = pasta / f"{caso}.json"
        destino.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n")
        escritos.append(destino)
    return escritos


def comparar(arquivo: Path) -> tuple[list[str], list[str]]:
    """Devolve (falhas, avisos)."""
    rotulo, casos = resumir(arquivo)
    falhas, avisos = [], []
    for caso, atual in sorted(casos.items()):
        ref_arquivo = PASTA / rotulo / f"{caso}.json"
        if not ref_arquivo.exists():
            avisos.append(f"{caso}: sem baseline para o tamanho {rotulo} (rode `make baseline`)")
            continue
        ref = json.loads(ref_arquivo.read_text())
        a, r = atual["after"], ref["after"]
        if a["fingerprint"] != r["fingerprint"]:
            sumiram = sorted(set(r["indexes"]) - set(a["indexes"]))
            motivo = f"índice(s) que a solução usava e o plano não usa mais: {', '.join(sumiram)}. " if sumiram else ""
            falhas.append(
                f"{caso}: o plano do `after` mudou. {motivo}\n"
                f"    baseline: {r['shape']}\n"
                f"    agora:    {a['shape']}"
            )
        if atual["before"]["fingerprint"] != ref["before"]["fingerprint"]:
            avisos.append(f"{caso}: o plano do `before` mudou (o problema que o caso mostra pode ter mudado)")
        limite = min(ref["speedup"] * FATOR_REGRESSAO, TETO_DO_LIMITE)
        if ref["speedup"] >= SPEEDUP_MINIMO_PARA_COMPARAR and atual["speedup"] < limite:
            falhas.append(
                f"{caso}: speedup caiu de {ref['speedup']:.1f}x para {atual['speedup']:.1f}x (limite: {limite:.1f}x)"
            )
    return falhas, avisos

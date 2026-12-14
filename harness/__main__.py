"""CLI do harness.

    python -m harness run [-c 01 03] [-n 7] [--manter]
    python -m harness whatif -c 02        # índices do setup como hipotéticos (HypoPG)
    python -m harness report [--todos]    # results/report.md a partir do Parquet
    python -m harness baseline            # grava baselines/<TAMANHO>/ a partir do último resultado
    python -m harness compare             # falha se o plano ou o speedup regrediu
    python -m harness novo 13-meu-caso    # esqueleto de um caso novo
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import baseline, casos, executor, hipotetico, relatorio, resultados


def cmd_run(a: argparse.Namespace) -> int:
    lista = casos.listar(a.casos)
    if not lista:
        print("nenhum caso encontrado", file=sys.stderr)
        return 1
    todas = []
    for caso in lista:
        linhas = executor.rodar_caso(caso, a.n, a.manter)
        todas += linhas
        r = executor.resumo(linhas)
        b, d = r["before"], r["after"]
        aviso = "  INSTÁVEL" if b["instavel"] or d["instavel"] else ""
        print(f"{caso.id:<32} before p50 {b['p50']:>10.2f} ms | after p50 {d['p50']:>9.2f} ms | "
              f"{b['p50'] / d['p50']:>7.1f}x{aviso}", flush=True)
    print(f"-> {resultados.gravar(todas).relative_to(casos.RAIZ)}")
    return 0


def cmd_whatif(a: argparse.Namespace) -> int:
    for caso in casos.listar(a.casos):
        print("\n".join(hipotetico.simular(caso)), flush=True)
    return 0


def cmd_report(a: argparse.Namespace) -> int:
    arquivos = sorted(resultados.PASTA.glob("execucoes-*.parquet"))
    if not arquivos:
        print("sem resultados: rode `make bench` antes", file=sys.stderr)
        return 1
    print(relatorio.gerar(arquivos if a.todos else arquivos[-1:], resultados.PASTA / "report.md"))
    return 0


def _ultimo() -> Path | None:
    arquivos = sorted(resultados.PASTA.glob("execucoes-*.parquet"))
    return arquivos[-1] if arquivos else None


def cmd_baseline(a: argparse.Namespace) -> int:
    if not (arquivo := _ultimo()):
        print("sem resultados: rode `make bench` antes", file=sys.stderr)
        return 1
    for destino in baseline.gravar(arquivo):
        print(destino.relative_to(casos.RAIZ))
    return 0


def cmd_compare(a: argparse.Namespace) -> int:
    if not (arquivo := _ultimo()):
        print("sem resultados: rode `make bench` antes", file=sys.stderr)
        return 1
    falhas, avisos = baseline.comparar(arquivo)
    for aviso in avisos:
        print(f"AVISO  {aviso}")
    for falha in falhas:
        print(f"FALHA  {falha}")
    print(f"{len(falhas)} falha(s), {len(avisos)} aviso(s) contra baselines/{baseline.resumir(arquivo)[0]}/")
    return 1 if falhas else 0


MODELOS = {
    "README.md": "# {titulo}\n\n**Sintoma.** O que o usuário vê.\n\n**Diagnóstico.** O que o EXPLAIN mostra.\n\n"
                 "**Solução.** O que muda e por quê.\n\n**Custo.** Disco, escrita, manutenção, limites.\n",
    "teardown.sql": "-- Deixa o banco no estado do PROBLEMA (roda antes do before). Idempotente.\n",
    "before.sql": "-- A consulta lenta. Comandos antes da última consulta (SET LOCAL...) são preparo.\nselect 1;\n",
    "setup.sql": "-- Aplica a solução (roda antes do after). Idempotente: create ... if not exists.\n",
    "after.sql": "-- A mesma pergunta, resolvida.\nselect 1;\n",
    "cleanup.sql": "-- Opcional: desfaz tudo no fim. Sem este arquivo, roda o teardown.\n",
}


def cmd_novo(a: argparse.Namespace) -> int:
    pasta = casos.CASOS / a.nome
    if pasta.exists():
        print(f"{pasta.relative_to(casos.RAIZ)} já existe", file=sys.stderr)
        return 1
    pasta.mkdir(parents=True)
    titulo = a.nome.split("-", 1)[0] + ": " + a.nome.split("-", 1)[-1].replace("-", " ")
    for nome, texto in MODELOS.items():
        (pasta / nome).write_text(texto.format(titulo=titulo))
    print(f"criado {pasta.relative_to(casos.RAIZ)}/: edite os .sql, rode `make bench CASOS={a.nome[:2]}` "
          f"e depois `make baseline`")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="harness")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="mede before/after dos casos")
    r.add_argument("-c", "--casos", nargs="*", help="prefixos dos casos (padrão: todos)")
    r.add_argument("-n", type=int, default=7, help="execuções medidas por variante, além do aquecimento")
    r.add_argument("--manter", action="store_true", help="não roda o teardown no fim (para inspecionar)")
    r.set_defaults(f=cmd_run)
    w = sub.add_parser("whatif", help="simula os índices do setup.sql com HypoPG, sem criá-los")
    w.add_argument("-c", "--casos", nargs="*", help="prefixos dos casos (padrão: todos)")
    w.set_defaults(f=cmd_whatif)
    rp = sub.add_parser("report", help="gera results/report.md")
    rp.add_argument("--todos", action="store_true", help="usa todos os Parquet, não só o mais recente")
    rp.set_defaults(f=cmd_report)
    sub.add_parser("baseline", help="grava as baselines do tamanho do dataset").set_defaults(f=cmd_baseline)
    sub.add_parser("compare", help="compara o último resultado com as baselines").set_defaults(f=cmd_compare)
    nv = sub.add_parser("novo", help="cria o esqueleto de um caso em cases/")
    nv.add_argument("nome", help="NN-nome-em-kebab-case, ex.: 13-hash-index")
    nv.set_defaults(f=cmd_novo)
    a = p.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())

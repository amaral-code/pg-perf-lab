"""CLI do harness.

    python -m harness run [-c 01 03] [-n 7] [--manter]
    python -m harness whatif -c 02        # índices do setup como hipotéticos (HypoPG)
    python -m harness report [--todos]    # results/report.md a partir do Parquet
"""

from __future__ import annotations

import argparse
import sys

from . import casos, executor, hipotetico, relatorio, resultados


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
    a = p.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())

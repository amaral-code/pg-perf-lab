"""Caso 06 com pgbench: vazão de INSERT em lote conforme os índices do laboratório são somados à tabela.

    python -m harness.custo_escrita [-T 10] [-c 4]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import tempfile
from pathlib import Path

import psycopg

from .casos import CASOS, dividir
from .executor import DSN, executar_script
from .resultados import PASTA

CASO = CASOS / "06-write-cost-of-indexes"
LOTE = 100  # linhas por transação: ingestão em lote, onde a manutenção dos índices domina
INSERT = f"""\\set g random(1, 50000000)
insert into lab.events_escrita (user_id, tenant_id, kind, created_at, sku, amount, processed, payload, note)
select 1 + (:g + i) % 100000, 1 + (:g + i) % 500, 'buy', now(), (:g + i) % 100000, 10.5, (:g + i) % 200 <> 0,
       jsonb_build_object('sku', (:g + i) % 100000, 'origem', 'app', 'beta', false),
       'pedido ' || (:g + i) || ' presente'
from generate_series(1, {LOTE}) as i;
"""


def tps(duracao: int, clientes: int, script: Path) -> float:
    saida = subprocess.run(
        ["pgbench", "-n", "-T", str(duracao), "-c", str(clientes), "-j", str(min(clientes, 4)), "-f", str(script), DSN],
        capture_output=True, text=True, check=True,
    ).stdout
    return float(re.search(r"tps = ([\d.]+)", saida).group(1))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("-T", type=int, default=10, help="segundos por medição")
    p.add_argument("-c", type=int, default=4, help="clientes concorrentes")
    a = p.parse_args()
    indices = dividir((CASO / "setup.sql").read_text())
    linhas = []
    with psycopg.connect(DSN, autocommit=True) as conn, tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "insert.sql"
        script.write_text(INSERT)
        executar_script(conn, (CASO / "teardown.sql").read_text())
        for n in range(len(indices) + 1):
            if n:
                executar_script(conn, indices[n - 1])
            conn.execute("truncate lab.events_escrita")
            conn.execute("checkpoint")
            valor = tps(a.T, a.c, script)
            nome = "só a PK" if n == 0 else re.search(r"exists (\w+)", indices[n - 1]).group(1)
            linhas.append((n, nome, valor))
            print(f"{n} índices extras ({nome:<26}) {valor * LOTE:>10,.0f} linhas/s  {valor / linhas[0][2]:>5.0%}",
                  flush=True)
        executar_script(conn, (CASO / "cleanup.sql").read_text())
    PASTA.mkdir(exist_ok=True)
    (PASTA / "custo_escrita.csv").write_text(
        "indices_extras,ultimo_indice,linhas_por_s\n" + "".join(f"{n},{nome},{v * LOTE:.0f}\n" for n, nome, v in linhas)
    )


if __name__ == "__main__":
    main()

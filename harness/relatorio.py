"""report.md a partir do Parquet mais recente (ou de todos com --todos), via DuckDB."""

from __future__ import annotations

from pathlib import Path

import duckdb

from .resultados import PASTA

CONSULTA = """
with execucoes as (
    select * from read_parquet(?) where not cold
),
por_variante as (
    select case_id, variant,
           median(exec_ms) as p50, quantile_cont(exec_ms, 0.95) as p95,
           stddev_pop(exec_ms) / nullif(avg(exec_ms), 0) as cv,
           stddev_pop(exec_ms) as desvio,
           median(shared_hit + shared_read) as blocos,
           median(temp_written) as temp,
           max(estimate_error) as erro_est,
           max(index_bytes) as bytes_idx,
           any_value(shape) as formato
    from execucoes group by all
)
select b.case_id,
       b.p50 as antes_p50, a.p50 as depois_p50, b.p50 / a.p50 as speedup,
       b.p95 as antes_p95, a.p95 as depois_p95,
       b.blocos as antes_blocos, a.blocos as depois_blocos,
       b.erro_est as antes_erro, a.erro_est as depois_erro,
       a.bytes_idx,
       (b.cv > 0.15 and b.desvio > 0.05) or (a.cv > 0.15 and a.desvio > 0.05) as instavel,
       greatest(b.cv, a.cv) as cv
from por_variante b join por_variante a on a.case_id = b.case_id and a.variant = 'after'
where b.variant = 'before'
order by b.case_id
"""


def _br(texto: str) -> str:
    """1,234.5 -> 1.234,5"""
    return texto.translate(str.maketrans(",.", ".,"))


def _ms(v: float) -> str:
    return _br(f"{v:,.2f}" if v < 100 else f"{v:,.0f}")


def _bytes(v: int) -> str:
    for unidade in ("B", "KB", "MB", "GB"):
        if v < 1024:
            return _br(f"{v:,.0f} {unidade}")
        v /= 1024
    return f"{v:.1f} TB"


def gerar(arquivos: list[Path], destino: Path) -> str:
    con = duckdb.connect()
    caminhos = [str(a) for a in arquivos]
    linhas = con.execute(CONSULTA, [caminhos]).fetchall()
    ctx = con.execute(
        "select any_value(pg_version), any_value(git_sha), any_value(cpu), max(dataset_rows), any_value(settings), "
        "max(measured_at), count(*) filter (where not cold) / count(distinct case_id || variant) "
        "from read_parquet(?)", [caminhos]
    ).fetchall()[0]
    texto = [
        "# Relatório do pg-perf-lab",
        "",
        f"PostgreSQL {ctx[0]} · commit `{ctx[1]}` · {ctx[2]} · `lab.events` com {ctx[3]:,} linhas · "
        f"{ctx[6]:.0f} execuções quentes por variante · {ctx[5]:%Y-%m-%d}".replace(",", "."),
        "",
        f"Configuração: `{ctx[4]}`",
        "",
        "Tempos em ms (mediana das execuções quentes). *Blocos*: buffers lidos (hit + read). "
        "*Erro est.*: pior razão entre linhas estimadas e reais num nó do plano.",
        "",
        "| Caso | before p50 | after p50 | speedup | before p95 | after p95 | blocos before → after "
        "| erro est. before → after | índice usado | |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for (caso, bp50, ap50, sp, bp95, ap95, bb, ab, be, ae, bi, inst, cv) in linhas:
        nota = f"instável (cv {cv:.0%})" if inst else ""
        texto.append(
            f"| [{caso}](../cases/{caso}/README.md) | {_ms(bp50)} | {_ms(ap50)} | **{_br(f'{sp:,.1f}')}×** | "
            f"{_ms(bp95)} | {_ms(ap95)} | {_br(f'{bb:,.0f}')} → {_br(f'{ab:,.0f}')} | "
            f"{_br(f'{be:,.1f}')} → {_br(f'{ae:,.1f}')} | {_bytes(bi) if bi else '—'} | {nota} |"
        )
    custo = PASTA / "custo_escrita.csv"
    if custo.exists():
        texto += ["", "## Custo de escrita (caso 06, pgbench, lotes de 100 linhas)", "",
                  "| Índices extras | Último somado | Linhas/s | Relativo |", "|---:|---|---:|---:|"]
        dados = [linha.split(",") for linha in custo.read_text().splitlines()[1:]]
        base = float(dados[0][2])
        texto += [f"| {n} | `{nome}` | {_br(f'{float(v):,.0f}')} | {float(v) / base:.0%} |" for n, nome, v in dados]
    destino.write_text("\n".join(texto) + "\n")
    return destino.read_text()

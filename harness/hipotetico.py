"""'E se' com HypoPG: testa os índices do setup.sql de um caso sem construí-los.

O índice hipotético existe só no planejador da sessão: não ocupa disco, não custa escrita e
não serve para EXPLAIN ANALYZE (nada é executado de fato). Responde à pergunta "o planejador
usaria este índice, e quanto acha que economiza?" em milissegundos, antes de pagar o
CREATE INDEX em 50 M de linhas.
"""

from __future__ import annotations

import re

import psycopg

from .casos import Caso
from .executor import DSN, executar_script
from .plano import formato

CREATE_INDEX = re.compile(r"^\s*create\s+(unique\s+)?index\b", re.IGNORECASE)


def explain(cur: psycopg.Cursor, preparo: list[str], consulta: str) -> tuple[float, str]:
    for comando in preparo:
        cur.execute(comando)
    plano = cur.execute(f"explain (format json) {consulta}").fetchall()[0][0][0]["Plan"]
    return plano["Total Cost"], formato(plano)


def simular(caso: Caso) -> list[str]:
    from .casos import dividir

    indices = [c for c in dividir(caso.sql("setup")) if CREATE_INDEX.match(c)]
    if not indices:
        return [f"{caso.id}: o setup não cria índice; nada a simular"]
    saida = []
    with psycopg.connect(DSN, autocommit=True) as conn:
        executar_script(conn, caso.sql("teardown"))
        with conn.transaction(force_rollback=True), conn.cursor() as cur:
            preparo, consulta = caso.variante("after")
            custo_antes, formato_antes = explain(cur, preparo, consulta)
            nao_suportados = []
            for ddl in indices:
                # CONCURRENTLY e IF NOT EXISTS não fazem sentido para um índice hipotético
                ddl = re.sub(r"\b(concurrently|if not exists)\b", "", ddl, flags=re.IGNORECASE)
                try:
                    with conn.transaction():  # savepoint: um índice recusado não derruba os outros
                        cur.execute("select indexname from hypopg_create_index(%s)", (ddl,))
                except psycopg.Error as e:  # HypoPG simula btree, brin, hash e bloom; não gin/gist
                    nao_suportados.append(f"  não simulado: {e.diag.message_primary}")
            custo_depois, formato_depois = explain(cur, preparo, consulta)
            tamanhos = cur.execute(
                "select index_name, pg_size_pretty(hypopg_relation_size(indexrelid)) from hypopg_list_indexes"
            ).fetchall()
            cur.execute("select hypopg_reset()")
        executar_script(conn, caso.sql("cleanup") or caso.sql("teardown"))
    saida.append(f"{caso.id}")
    saida.append(f"  sem o índice: custo {custo_antes:>12,.0f}  {formato_antes}")
    saida.append(f"  hipotético:   custo {custo_depois:>12,.0f}  {formato_depois}")
    usado = any(nome.split(">", 1)[-1] in formato_depois for nome, _ in tamanhos)
    saida.append(f"  usado pelo planejador: {'sim' if usado else 'NÃO'}; redução estimada "
                 f"{custo_antes / max(custo_depois, 0.01):,.0f}x")
    saida += [f"  tamanho estimado de {nome}: {tamanho}" for nome, tamanho in tamanhos]
    saida += nao_suportados
    return saida

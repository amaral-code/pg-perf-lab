# pg-perf-lab

Casos reproduzíveis de tuning em **PostgreSQL 16**: cada caso tem a consulta lenta, o
diagnóstico, a solução e o custo da solução, medidos por um harness que roda tudo do mesmo
jeito, guarda o plano e falha o CI quando o plano regride.

**12 casos**, de 4.900× (paginação keyset) a 0,1× (o custo de escrita de 6 índices, de
propósito). Tabela completa, com p95, blocos lidos, erro de estimativa e tamanho do índice, em
**[results/report.md](results/report.md)**.

| # | Caso | before → after (p50, 5 M linhas) | |
|---|---|---|---:|
| 01 | [paginação OFFSET vs keyset](cases/01-keyset-pagination/README.md) | 138 ms → 0,03 ms | 4.919× |
| 02 | [índice parcial para fila](cases/02-partial-index/README.md) | 169 ms → 0,02 ms | 8.041× |
| 03 | [covering index e index-only scan](cases/03-covering-index-only-scan/README.md) | 28,6 ms → 10,8 ms | 2,6× |
| 04 | [BRIN em série temporal](cases/04-brin-time-series/README.md) | 157 ms → 11,6 ms | 13,5× |
| 05 | [GIN jsonb + pg_trgm](cases/05-gin-jsonb-trgm/README.md) | 461 ms → 73 ms | 6,3× |
| 06 | [custo de escrita dos índices](cases/06-write-cost-of-indexes/README.md) | 71 ms → 718 ms | 0,1× |
| 07 | [estatísticas estendidas](cases/07-extended-statistics/README.md) | erro de estimativa 28× → 2× | 1,1× |
| 08 | [CTE materializada vs inline](cases/08-cte-materialized-vs-inlined/README.md) | 1.739 ms → 3,3 ms | 530× |
| 09 | [NOT IN vs NOT EXISTS](cases/09-not-in-vs-not-exists/README.md) | 4.678 ms → 3,3 ms | 1.419× |
| 10 | [work_mem e sort em disco](cases/10-work-mem-external-sort/README.md) | mais memória **não** ajudou aqui | 1,0× |
| 11 | [partition pruning](cases/11-partition-pruning/README.md) | 191 ms → 37 ms | 5,1× |
| 12 | [resumo incremental](cases/12-incremental-summary-table/README.md) | 216 ms → 21 ms | 10,1× |

Os casos com *speedup* ≤ 1 são parte do portfólio: o 06 mede o preço das soluções dos
casos 01 a 05 (a ingestão cai para 27 % com os 6 índices), o 07 corrige a estimativa sem
mudar o tempo e o 10 desmente uma regra de bolso.

## Como rodar

```bash
make up                 # Postgres 16 com config fixa, pg_stat_statements, auto_explain, HypoPG, pg_trgm
make dados TAMANHO=M    # 5 M eventos (S = 1 M, L = 20 M, XL = 50 M)
make bench              # mede todos os casos; CASOS="01 05" N=11 para filtrar
make report             # results/report.md
make whatif CASOS=02    # HypoPG: o planejador usaria o índice? sem construí-lo
make custo-escrita      # caso 06 com pgbench
```

O bench completo leva ~2 min com 5 M de linhas (4 vCPUs).

## Metodologia

Medir errado é pior do que não medir. As regras do harness:

1. **Servidor fixo.** `docker/postgresql.conf` fixa memória, custos do planejador,
   paralelismo e desliga o JIT. O harness lê esses valores do servidor e grava em cada
   resultado, junto da versão do Postgres, do commit e da CPU. Resultados de configurações
   diferentes não se comparam.
2. **Variantes isoladas.** Antes do `before` roda o `teardown.sql` do caso, que deixa o banco
   no estado do problema; depois roda o `setup.sql` (idempotente) e mede o `after`; no fim roda
   o `cleanup.sql` (ou o `teardown`). Os casos não contaminam uns aos outros.
3. **Transação desfeita.** Cada execução é `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)` dentro de
   uma transação com rollback: `SET work_mem`, `INSERT` e `UPDATE` dos casos não deixam rastro.
4. **Aquecimento separado.** A execução 0 de cada variante é o cache frio e fica registrada com
   `cold = true`, mas fora das estatísticas. As N seguintes (padrão 7) são cache quente.
5. **Mediana, não média.** O resultado é o p50 das N execuções; p95 e buffers lidos vêm junto.
   Desvio-padrão acima de 15 % da média marca o resultado como **instável** (exceto abaixo de
   0,05 ms, que é ruído do relógio).
6. **Erro de estimativa.** O pior `linhas estimadas / reais` entre os nós do plano é
   registrado (ignorando o que para cedo: abaixo de `Limit` e o lado interno de semi/anti
   join). É assim que o caso 07 mostra ganho sem ganhar tempo.
7. **Plano como dado.** O formato do plano (tipos de nó, índices e tabelas, sem custos) vira
   uma impressão digital. É ela que o CI compara com a baseline.

Cada execução vira uma linha em `results/*.parquet`, consultável com DuckDB:

```sql
select case_id, variant,
       percentile_cont(0.5) within group (order by exec_ms) as p50_ms,
       percentile_cont(0.95) within group (order by exec_ms) as p95_ms,
       avg(shared_read) as avg_blocks_read
from 'results/*.parquet'
where not cold
group by 1, 2 order by 1, 2;
```

## Estrutura

```
docker/      postgresql.conf fixo, Dockerfile (+HypoPG), extensões
datasets/    gerador SQL parametrizado por tamanho (Zipf, correlação, série temporal)
cases/NN-*/  setup.sql, teardown.sql, [cleanup.sql], before.sql, after.sql, README.md
harness/     runner, métricas do plano, Parquet, relatório, HypoPG, pgbench
results/     Parquet (ignorado pelo git) e report.md (versionado)
docs/adr/    decisões
tests/       testes do harness (sem banco)
```

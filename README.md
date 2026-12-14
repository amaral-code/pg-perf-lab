# pg-perf-lab

Casos reproduzíveis de tuning em **PostgreSQL 16**: cada caso tem a consulta lenta, o
diagnóstico, a solução e o custo da solução, medidos por um harness que roda tudo do mesmo
jeito, guarda o plano e falha o CI quando o plano regride.

*Em construção: harness pronto, casos chegando.*

## Como rodar

```bash
make up                 # Postgres 16 com config fixa, pg_stat_statements, auto_explain, HypoPG, pg_trgm
make dados TAMANHO=M    # 5 M eventos (S = 1 M, L = 20 M, XL = 50 M)
make bench              # mede todos os casos; CASOS="01 05" N=11 para filtrar
```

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
6. **Plano como dado.** O formato do plano (tipos de nó, índices e tabelas, sem custos) vira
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
cases/NN-*/  setup.sql, teardown.sql, before.sql, after.sql, README.md
harness/     runner, métricas do plano, Parquet
tests/       testes do harness (sem banco)
```

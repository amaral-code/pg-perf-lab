# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/), versões em [SemVer](https://semver.org/lang/pt-BR/).

## [Não lançado]

## [0.4.0] - 2026-12-14
### Adicionado
- Casos 11 (partition pruning) e 12 (tabela de resumo incremental com marca d'água).
- `make report`: `results/report.md` com p50, p95, blocos, erro de estimativa e tamanho dos índices.
- ADR 0001 (mediana, cache frio e quente) e ADR 0002 (tamanhos de dataset).
### Corrigido
- O erro de estimativa ignorava `Limit` e semi/anti join, e acusava erro onde o executor só parou cedo.

## [0.3.0] - 2026-12-14
### Adicionado
- Casos 07 (estatísticas estendidas), 08 (CTE materializada), 09 (NOT IN vs NOT EXISTS) e
  10 (work_mem e sort em disco).
- Métrica de pior erro de estimativa por plano; `make whatif` com HypoPG.

## [0.2.0] - 2026-12-14
### Adicionado
- Casos 01 a 06: keyset, índice parcial, covering index, BRIN, GIN jsonb + pg_trgm e custo de
  escrita (com pgbench, `make custo-escrita`).
- Harness: scripts comando a comando, `cleanup.sql`, tamanho dos índices usados.

## [0.1.0] - 2026-12-14
### Adicionado
- Postgres 16 em Docker com configuração fixa; gerador de dataset parametrizado.
- Harness: variantes em transação desfeita, planos JSON, impressão digital do plano, Parquet.
### Corrigido
- Gerador: `random()` em LATERAL sem correlação rodava uma vez só (todas as linhas iguais).

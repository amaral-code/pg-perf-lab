# Relatório do pg-perf-lab

PostgreSQL 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1) · commit `dec95c2-sujo` · Intel(R) Xeon(R) Processor @ 2.30GHz x4 · `lab.events` com 5.000.007 linhas · 7 execuções quentes por variante · 2026-12-14

Configuração: `{"default_statistics_target": "100", "effective_cache_size": "2GB", "jit": "off", "max_parallel_workers_per_gather": "2", "random_page_cost": "1.1", "shared_buffers": "512MB", "work_mem": "4MB"}`

Tempos em ms (mediana das execuções quentes). *Blocos*: buffers lidos (hit + read). *Erro est.*: pior razão entre linhas estimadas e reais num nó do plano.

| Caso | before p50 | after p50 | speedup | before p95 | after p95 | blocos before → after | erro est. before → after | índice usado | |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| [01-keyset-pagination](../cases/01-keyset-pagination/README.md) | 138 | 0,03 | **4.919,4×** | 155 | 0,13 | 100.128 → 53 | 1,0 → 1,0 | 193 MB |  |
| [02-partial-index](../cases/02-partial-index/README.md) | 169 | 0,02 | **8.040,8×** | 183 | 0,04 | 100.114 → 57 | 1,2 → 1,2 | 784 KB |  |
| [03-covering-index-only-scan](../cases/03-covering-index-only-scan/README.md) | 28,58 | 10,84 | **2,6×** | 30,67 | 11,00 | 15.918 → 1.024 | 25,0 → 25,0 | 185 MB |  |
| [04-brin-time-series](../cases/04-brin-time-series/README.md) | 157 | 11,60 | **13,5×** | 174 | 12,46 | 100.000 → 1.970 | 1,5 → 5,3 | 120 KB |  |
| [05-gin-jsonb-trgm](../cases/05-gin-jsonb-trgm/README.md) | 461 | 73,38 | **6,3×** | 488 | 75,50 | 100.000 → 7.066 | 26,1 → 20,8 | 231 MB |  |
| [06-write-cost-of-indexes](../cases/06-write-cost-of-indexes/README.md) | 71,26 | 718 | **0,1×** | 94,37 | 753 | 153.961 → 920.128 | 1,1 → 1,1 | 107 MB | instável (cv 15%) |
| [07-extended-statistics](../cases/07-extended-statistics/README.md) | 206 | 196 | **1,1×** | 216 | 223 | 179.822 → 179.822 | 28,5 → 2,1 | 35 MB |  |
| [08-cte-materialized-vs-inlined](../cases/08-cte-materialized-vs-inlined/README.md) | 1.739 | 3,28 | **530,0×** | 1.821 | 3,45 | 26.634 → 56 | 68,5 → 27,2 | 193 MB |  |
| [09-not-in-vs-not-exists](../cases/09-not-in-vs-not-exists/README.md) | 4.678 | 3,30 | **1.419,2×** | 4.822 | 3,93 | 6.730.348 → 1.814 | 4,5 → 4,3 | 44 MB |  |
| [10-work-mem-external-sort](../cases/10-work-mem-external-sort/README.md) | 564 | 578 | **1,0×** | 579 | 596 | 100.128 → 100.128 | 1,2 → 1,2 | — |  |
| [11-partition-pruning](../cases/11-partition-pruning/README.md) | 191 | 37,06 | **5,1×** | 259 | 43,24 | 100.014 → 8.234 | 1,5 → 1,5 | — | instável (cv 17%) |
| [12-incremental-summary-table](../cases/12-incremental-summary-table/README.md) | 216 | 21,48 | **10,1×** | 223 | 24,12 | 100.014 → 1.168 | 1,5 → 2,0 | — |  |

## Custo de escrita (caso 06, pgbench, lotes de 100 linhas)

| Índices extras | Último somado | Linhas/s | Relativo |
|---:|---|---:|---:|
| 0 | `só a PK` | 409.594 | 100% |
| 1 | `escrita_tenant_created_id` | 374.955 | 92% |
| 2 | `escrita_pendentes` | 372.101 | 91% |
| 3 | `escrita_tenant_kind_cov` | 306.819 | 75% |
| 4 | `escrita_created_brin` | 263.837 | 64% |
| 5 | `escrita_note_trgm` | 148.285 | 36% |
| 6 | `escrita_payload_gin` | 111.001 | 27% |

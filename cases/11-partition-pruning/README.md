# 11: particionamento e partition pruning

**Sintoma.** Relatórios de um mês leem a tabela inteira, e a tabela só cresce.

**Diagnóstico.** Sem índice em `created_at`, `Parallel Seq Scan` sobre 12 meses para usar 1.
Um B-tree resolveria a leitura, mas não resolve o resto da operação: apagar meses antigos
(`DELETE` gigante + `VACUUM`), autovacuum sobre uma tabela única enorme etc.

**Solução.** `partition by range (created_at)`, uma partição por mês. O plano mostra só
`events_part_2025_06`: as outras 11 nem entram (*pruning* em tempo de planejamento). Reter
dados vira `DROP`/`DETACH PARTITION`, instantâneo.

**Custo.**
- O predicado precisa ser na coluna de partição, de forma "sargável". Com
  `date_trunc('month', created_at) = '2025-06-01'` não há pruning.
- Consultas sem filtro de data pagam o planejamento de todas as partições.
- A chave primária precisa incluir a coluna de partição.
- É preciso criar as partições futuras com antecedência (pg_partman ou um job). A partição
  `default` evita erro de inserção, mas atrapalha criar partições novas depois.

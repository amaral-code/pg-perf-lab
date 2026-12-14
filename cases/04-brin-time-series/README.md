# 04: BRIN em série temporal

**Sintoma.** Consultas por intervalo de datas varrem a tabela inteira; um B-tree em
`created_at` resolveria, mas seria do tamanho de uma fração relevante da tabela.

**Diagnóstico.** `Parallel Seq Scan` lendo todas as páginas para devolver uma semana (2 %).
Em `pg_stats`, `correlation` de `created_at` é ~1: a ordem física acompanha o tempo, porque
os eventos são inseridos em ordem.

**Solução.** `brin (created_at) with (pages_per_range = 32)`: guarda só o mínimo e o máximo de
cada faixa de 32 páginas. O plano vira `Bitmap Heap Scan` com `Rows Removed by Index Recheck`
pequeno e as faixas fora do intervalo nem são lidas.

**Custo.** O índice tem KB onde o B-tree teria centenas de MB. Mas é *lossy*: depende da
correlação. `UPDATE` que move linhas, carga fora de ordem ou `CLUSTER` por outra coluna
espalham os valores e o BRIN passa a descartar pouco. Não serve para buscar um valor exato.

# 02: índice parcial para fila

**Sintoma.** O worker que busca eventos pendentes leva dezenas de ms por chamada e piora
conforme a tabela cresce, mesmo com a fila quase vazia.

**Diagnóstico.** Pendentes são 0,5 % das linhas. Sem índice, `Seq Scan` com filtro descarta
99,5 % do que lê (`Rows Removed by Filter`). Um índice comum em `(tenant_id, created_at)`
resolveria, mas indexaria 100 % da tabela para servir 0,5 %.

**Solução.** `create index ... (tenant_id, created_at) where not processed`. Só as linhas
pendentes entram no índice; ao processar (`processed = true`), a linha sai dele.

**Custo.** O índice tem uma fração do tamanho de um completo e só é usado quando o `WHERE`
implica o predicado (`not processed`). Escrever `processed = false` também funciona;
`processed is not true` não, e o planejador volta para a varredura.

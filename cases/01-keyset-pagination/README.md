# 01: paginação por OFFSET vs keyset

**Sintoma.** A listagem do histórico fica mais lenta a cada página. A página 1 é instantânea;
a 300 demora segundos.

**Diagnóstico.** `OFFSET n` não pula linhas: o executor produz as `n` primeiras e as joga fora.
Sem índice no formato do `ORDER BY`, ainda ordena todas as linhas do tenant antes (`Sort` com
`top-N heapsort` sobre a tabela inteira). O `EXPLAIN` mostra `rows` lidas ≫ 50.

**Solução.** Índice `(tenant_id, created_at desc, event_id desc)`: igualdade primeiro, depois
a ordenação, no mesmo sentido. E a consulta passa a ser *keyset*: o cliente devolve o último
`(created_at, event_id)` visto e o `WHERE (a, b) < (x, y)` vira um ponto de partida no índice.
`event_id` entra como desempate para a ordem ser total (dois eventos no mesmo instante).

**Custo.** Um índice de 3 colunas (ver `index_bytes` no relatório) e uma mudança de contrato
na API: não dá para pular direto para a página 300, só "próxima" e "anterior". Para quem
precisa de "ir para a página N", combinar com um cache de cursores ou limitar a profundidade.

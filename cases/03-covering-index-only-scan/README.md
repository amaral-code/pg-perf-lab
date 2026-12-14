# 03: covering index (INCLUDE) e index-only scan

**Sintoma.** Um relatório agregado por tenant usa índice, mas lê muitos blocos.

**Diagnóstico.** O índice `(tenant_id, kind)` acha as linhas, mas `amount` não está nele:
cada entrada vira uma ida ao heap (`Bitmap Heap Scan` / `Index Scan` com `Buffers` altos).

**Solução.** `(tenant_id, kind) include (amount)`. `INCLUDE` guarda a coluna só nas folhas,
sem participar da ordenação. Com o visibility map em dia (`VACUUM`), o plano vira
`Index Only Scan` com `Heap Fetches: 0`.

**Custo.** O índice cresce no tamanho de `amount` por linha, e o benefício depende do
autovacuum: numa tabela com muito `UPDATE`, páginas "sujas" no visibility map trazem as
idas ao heap de volta (`Heap Fetches` > 0). Vale para colunas pequenas e lidas sempre juntas.

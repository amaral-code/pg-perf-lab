# 05: GIN em jsonb e pg_trgm para LIKE '%x%'

**Sintoma.** A busca do suporte ("pedido 4242 ou SKU 4242") demora centenas de ms.

**Diagnóstico.** `LIKE '%...%'` (curinga no começo) e `payload @> '{...}'` não usam B-tree.
O plano é `Parallel Seq Scan` com os dois filtros.

**Solução.** Dois índices GIN: `gin (note gin_trgm_ops)` (pg_trgm transforma o padrão em
trigramas) e `gin (payload jsonb_path_ops)` (só `@>`, mas menor que o `jsonb_ops`). O `OR`
vira `BitmapOr` dos dois índices.

**Custo.** GIN é o índice mais caro de manter (caso 06): cada linha gera muitas entradas.
O trigrama só ajuda com padrões de 3+ caracteres e seletivos; `'%a%'` lê o índice inteiro.
`fastupdate` (padrão) amortiza a escrita, mas cria uma lista pendente que a leitura paga.

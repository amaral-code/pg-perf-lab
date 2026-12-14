# 08: CTE materializada vs inline

**Sintoma.** Uma consulta escrita com CTE para "organizar" leva quase 2 s, mesmo filtrando
um único tenant que tem índice.

**Diagnóstico.** `MATERIALIZED` (ou qualquer CTE antes do PG 12) é uma barreira de
otimização: a CTE é calculada inteira, para os 500 tenants, e o `WHERE tenant_id = 42` só se
aplica no fim. O plano mostra `CTE Scan` com `Rows Removed by Filter` enorme.

**Solução.** `NOT MATERIALIZED` (o padrão no PG 12+ quando a CTE é referenciada uma vez e não
tem efeito colateral). O filtro desce para dentro do `GROUP BY` e o índice
`(tenant_id, created_at ...)` lê só as linhas do tenant.

**Custo.** Nenhum em disco. `MATERIALIZED` ainda tem uso: CTE referenciada várias vezes e cara
de calcular, ou para *impedir* de propósito que o planejador reescreva algo que ele estima mal.

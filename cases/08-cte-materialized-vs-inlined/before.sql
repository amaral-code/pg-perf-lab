-- Série diária de um tenant a partir de uma CTE "reaproveitável". MATERIALIZED (ou o
-- comportamento padrão antes do PG 12) calcula a CTE inteira, para os 500 tenants, e só
-- depois aplica o filtro: o índice não ajuda.
with por_dia as materialized (
    select tenant_id, date_trunc('day', created_at) as dia, count(*) as eventos
    from lab.events
    group by tenant_id, date_trunc('day', created_at)
)
select dia, eventos
from por_dia
where tenant_id = 42
order by dia;

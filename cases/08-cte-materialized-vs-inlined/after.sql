-- Mesma consulta com NOT MATERIALIZED (padrão do PG 12+ para CTE usada uma vez): o planejador
-- empurra tenant_id = 42 para dentro da CTE e o GROUP BY só vê as linhas do tenant,
-- lidas pelo índice.
with por_dia as not materialized (
    select tenant_id, date_trunc('day', created_at) as dia, count(*) as eventos
    from lab.events
    group by tenant_id, date_trunc('day', created_at)
)
select dia, eventos
from por_dia
where tenant_id = 42
order by dia;

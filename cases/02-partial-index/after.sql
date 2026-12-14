-- Mesma consulta: o índice parcial só tem as linhas pendentes.
select event_id, created_at, kind
from lab.events
where not processed and tenant_id = 7
order by created_at
limit 100;

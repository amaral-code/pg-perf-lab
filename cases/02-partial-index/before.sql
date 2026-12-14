-- Worker da fila: os 100 eventos pendentes mais antigos de um tenant.
-- Pendentes são 0,5 % da tabela, mas sem índice o banco varre os outros 99,5 %.
select event_id, created_at, kind
from lab.events
where not processed and tenant_id = 7
order by created_at
limit 100;

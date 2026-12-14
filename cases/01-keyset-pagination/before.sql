-- Página 31 do histórico do tenant 42, por OFFSET: o banco lê e descarta 1.500 linhas
-- antes de devolver 50, e sem índice ainda ordena tudo o que é do tenant.
select *
from lab.events
where tenant_id = 42
order by created_at desc, event_id desc
offset 1500 limit 50;

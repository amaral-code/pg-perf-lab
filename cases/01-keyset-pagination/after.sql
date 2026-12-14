-- Keyset (seek): o cliente devolve o último (created_at, event_id) que viu e o índice
-- composto vai direto para lá. Custo constante, qualquer que seja a página.
select *
from lab.events
where tenant_id = 42
  and (created_at, event_id) < (timestamptz '2025-07-01 00:00:00+00', 9223372036854775807)
order by created_at desc, event_id desc
limit 50;

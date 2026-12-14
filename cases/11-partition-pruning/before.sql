-- Eventos por tenant em junho, na tabela sem partição. Mesmo com um mês só (8 %), o
-- planejador lê a tabela toda: Parallel Seq Scan com filtro.
select tenant_id, count(*) as eventos, sum(amount) as receita
from lab.events
where created_at >= timestamptz '2025-06-01 00:00:00+00'
  and created_at < timestamptz '2025-07-01 00:00:00+00'
group by tenant_id;

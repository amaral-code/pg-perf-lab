-- Mesma consulta na tabela particionada por mês: partition pruning em tempo de
-- planejamento descarta 11 das 12 partições e lê só events_part_2025_06.
select tenant_id, count(*) as eventos, sum(amount) as receita
from lab.events_part
where created_at >= timestamptz '2025-06-01 00:00:00+00'
  and created_at < timestamptz '2025-07-01 00:00:00+00'
group by tenant_id;

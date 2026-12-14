-- Painel de receita por tenant no ano, calculado a cada abertura sobre os eventos crus:
-- agrega milhões de linhas para devolver 500.
select tenant_id, count(*) as compras, sum(amount) as receita
from lab.events
where kind = 'buy'
  and created_at >= timestamptz '2025-01-01 00:00:00+00'
  and created_at < timestamptz '2026-01-01 00:00:00+00'
group by tenant_id;

-- Mesma consulta. O BRIN guarda min/max de created_at por faixa de 32 páginas (alguns KB
-- para a tabela toda) e descarta as faixas fora da semana: Bitmap Heap Scan em 2 %.
select count(*) as eventos, sum(amount) as receita
from lab.events
where created_at >= timestamptz '2025-03-01 00:00:00+00'
  and created_at < timestamptz '2025-03-08 00:00:00+00';

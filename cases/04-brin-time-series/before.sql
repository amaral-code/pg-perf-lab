-- Uma semana de compras. created_at cresce junto com a posição física da linha, mas sem
-- índice o banco lê a tabela inteira (Parallel Seq Scan) para achar 2 % dela.
select count(*) as eventos, sum(amount) as receita
from lab.events
where created_at >= timestamptz '2025-03-01 00:00:00+00'
  and created_at < timestamptz '2025-03-08 00:00:00+00';

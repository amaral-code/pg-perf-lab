-- Busca do suporte: "o pedido 4242 ou qualquer coisa do SKU 4242". LIKE com % no começo e
-- @> em jsonb não usam B-tree: sem índice próprio, os dois viram varredura completa.
select event_id, created_at, note
from lab.events
where note like '%pedido 4242 %'
   or payload @> '{"sku": 4242}';

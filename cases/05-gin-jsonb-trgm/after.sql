-- Mesma consulta. GIN trigram para o LIKE e GIN jsonb_path_ops para o @>; o planejador
-- combina os dois com BitmapOr.
select event_id, created_at, note
from lab.events
where note like '%pedido 4242 %'
   or payload @> '{"sku": 4242}';

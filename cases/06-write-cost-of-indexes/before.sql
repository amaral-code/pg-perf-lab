-- 50 mil inserções em lote numa tabela só com a PK.
insert into lab.events_escrita (user_id, tenant_id, kind, created_at, sku, amount, processed, payload, note)
select user_id, tenant_id, kind, created_at, sku, amount, processed, payload, note
from lab.events
where event_id <= 50000;

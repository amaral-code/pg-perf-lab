-- As mesmas 50 mil inserções com os 6 índices dos casos 01 a 05: cada um é mantido a cada linha.
insert into lab.events_escrita (user_id, tenant_id, kind, created_at, sku, amount, processed, payload, note)
select user_id, tenant_id, kind, created_at, sku, amount, processed, payload, note
from lab.events
where event_id <= 50000;

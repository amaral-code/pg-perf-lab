-- A ordem das colunas segue o WHERE (igualdade) e depois o ORDER BY, no mesmo sentido.
create index if not exists events_tenant_created_id_idx
    on lab.events (tenant_id, created_at desc, event_id desc);
analyze lab.events;

-- Nas duas variantes o índice do caso 01 existe: a diferença é só se o filtro desce para dentro da CTE.
create index if not exists events_tenant_created_id_idx on lab.events (tenant_id, created_at desc, event_id desc);
analyze lab.events;

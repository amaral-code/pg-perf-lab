create index if not exists escrita_tenant_created_id on lab.events_escrita (tenant_id, created_at desc, event_id desc);
create index if not exists escrita_pendentes on lab.events_escrita (tenant_id, created_at) where not processed;
create index if not exists escrita_tenant_kind_cov on lab.events_escrita (tenant_id, kind) include (amount);
create index if not exists escrita_created_brin on lab.events_escrita using brin (created_at) with (pages_per_range = 32);
create index if not exists escrita_note_trgm on lab.events_escrita using gin (note gin_trgm_ops);
create index if not exists escrita_payload_gin on lab.events_escrita using gin (payload jsonb_path_ops);

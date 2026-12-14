-- Estado do problema: já existe um índice comum em (tenant_id, kind), sem a coluna somada.
drop index if exists lab.events_tenant_kind_cov_idx;
create index if not exists events_tenant_kind_idx on lab.events (tenant_id, kind);
analyze lab.events;

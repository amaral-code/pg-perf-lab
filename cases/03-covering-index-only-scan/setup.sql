-- Troca o índice: mesmas chaves, mais o payload em INCLUDE (não entra na ordenação, só nas folhas).
create index if not exists events_tenant_kind_cov_idx on lab.events (tenant_id, kind) include (amount);
drop index if exists lab.events_tenant_kind_idx;
vacuum (analyze) lab.events;  -- index-only scan depende do visibility map

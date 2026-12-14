-- pg_trgm quebra o texto em trigramas: LIKE '%x%' vira busca por trigramas no índice.
create index if not exists events_note_trgm on lab.events using gin (note gin_trgm_ops);
-- jsonb_path_ops: só suporta @>, mas é bem menor e mais rápido que o jsonb_ops padrão.
create index if not exists events_payload_gin on lab.events using gin (payload jsonb_path_ops);
analyze lab.events;

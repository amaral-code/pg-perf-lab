create index if not exists events_kind_user_idx on lab.events (kind, user_id);
analyze lab.events;

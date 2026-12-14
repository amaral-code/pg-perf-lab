-- Índice parcial: só as linhas com processed = false entram. O predicado da consulta tem de
-- implicar o do índice (not processed) para o planejador poder usá-lo.
create index if not exists events_pendentes_idx
    on lab.events (tenant_id, created_at)
    where not processed;
analyze lab.events;

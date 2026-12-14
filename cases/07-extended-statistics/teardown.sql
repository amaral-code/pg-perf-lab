-- Estado do problema: índice para o join existe, mas o planejador só tem estatísticas por coluna.
create index if not exists events_user_idx on lab.events (user_id);
drop statistics if exists lab.users_city_state;
analyze lab.users;

-- Cópia vazia de lab.events só com a PK: é nela que se mede o custo de escrever.
drop table if exists lab.events_escrita;
create table lab.events_escrita (like lab.events including defaults including identity);
alter table lab.events_escrita add primary key (event_id);

create extension if not exists pg_stat_statements;
create extension if not exists pg_trgm;
create extension if not exists hypopg;
create extension if not exists pg_buffercache;
create schema if not exists lab;
comment on schema lab is 'Dados sintéticos dos casos de performance.';

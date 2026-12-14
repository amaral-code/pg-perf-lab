-- Cópia de lab.events particionada por mês (RANGE em created_at). Idempotente: só cria e
-- carrega se ainda não existir, porque copiar a tabela custa caro.
create table if not exists lab.events_part (
    like lab.events including defaults
) partition by range (created_at);
comment on table lab.events_part is 'lab.events particionada por mês (caso 11).';

do $$
declare
    mes date;
begin
    for mes in select generate_series(date '2025-01-01', date '2025-12-01', interval '1 month')::date loop
        execute format(
            'create table if not exists lab.%I partition of lab.events_part for values from (%L) to (%L)',
            'events_part_' || to_char(mes, 'YYYY_MM'), mes, (mes + interval '1 month')::date);
    end loop;
end $$;
create table if not exists lab.events_part_default partition of lab.events_part default;

insert into lab.events_part
select * from lab.events
where not exists (select 1 from lab.events_part limit 1);

vacuum (analyze) lab.events_part;

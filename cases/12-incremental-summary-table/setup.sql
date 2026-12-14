-- Resumo diário mantido de forma incremental: cada chamada agrega só os dias desde a marca
-- d'água (menos 1 dia de folga para evento atrasado) e faz upsert. Idempotente: rodar duas
-- vezes não duplica nada.
-- O refresh filtra por created_at >= marca d'água: o BRIN do caso 04 faz isso ler só o fim da tabela.
create index if not exists events_created_brin
    on lab.events using brin (created_at) with (pages_per_range = 32);

create table if not exists lab.resumo_diario (
    tenant_id integer not null,
    dia       date    not null,
    compras   bigint  not null,
    receita   numeric(16, 2) not null,
    primary key (tenant_id, dia)
);
comment on table lab.resumo_diario is 'Compras e receita por tenant e dia (caso 12), mantida por lab.atualizar_resumo().';

create table if not exists lab.resumo_marca (
    id    boolean primary key default true check (id),
    ate   date not null
);
comment on table lab.resumo_marca is 'Marca d''água do resumo: último dia já agregado.';

create or replace function lab.atualizar_resumo() returns integer
language plpgsql as $$
declare
    desde date;
    linhas integer;
begin
    select coalesce(max(ate) - 1, date '1900-01-01') into desde from lab.resumo_marca;
    insert into lab.resumo_diario as r (tenant_id, dia, compras, receita)
    select tenant_id, created_at::date, count(*), coalesce(sum(amount), 0)
    from lab.events
    where kind = 'buy' and created_at >= desde
    group by tenant_id, created_at::date
    on conflict (tenant_id, dia) do update
        set compras = excluded.compras, receita = excluded.receita
        where (r.compras, r.receita) is distinct from (excluded.compras, excluded.receita);
    get diagnostics linhas = row_count;
    -- a nova marca também vem só da janela (o BRIN serve aqui de novo); sem dado novo, fica onde está
    insert into lab.resumo_marca (ate)
    select max(created_at)::date from lab.events where created_at >= desde
    on conflict (id) do update set ate = greatest(lab.resumo_marca.ate, excluded.ate);
    return linhas;
end $$;
comment on function lab.atualizar_resumo() is 'Agrega só o que é novo desde a marca d''água; devolve as linhas inseridas ou alteradas.';

select lab.atualizar_resumo();
analyze lab.resumo_diario;

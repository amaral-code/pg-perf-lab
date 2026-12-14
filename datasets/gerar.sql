-- Gerador do dataset do laboratório. Uso: psql -v linhas=5000000 -f datasets/gerar.sql
-- Reproduzível: setseed fixa a sequência de random() da sessão (o INSERT ... SELECT não
-- é paralelo, então a ordem das chamadas é sempre a mesma).
-- Distribuições escolhidas para que os casos aconteçam de verdade:
--   user_id   power(random(), 3): poucos usuários muito ativos (cauda longa, tipo Zipf)
--   tenant_id 500 tenants, uniforme
--   kind      view >> click >> buy >> refund
--   created_at monotônico com o event_id (série temporal: BRIN funciona)
--   processed 99,5 % true: a fila de pendentes é pequena (índice parcial)
--   city/state em users: correlação total (cidade determina o estado) para o caso 07
\set ON_ERROR_STOP on
\if :{?linhas}
\else
  \set linhas 1000000
\endif

select setseed(0.42);

drop table if exists lab.events, lab.users, lab.blocklist cascade;

create table lab.users (
    user_id     integer primary key,
    tenant_id   integer not null,
    city        text not null,
    state       char(2) not null,
    plan        text not null,
    email       text not null,
    created_at  timestamptz not null
);
comment on table lab.users is 'Usuários. city -> state é dependência funcional (estatística estendida, caso 07).';

insert into lab.users
select u,
       (u % 500) + 1,
       c.city, c.state,
       (array['free','free','free','pro','enterprise'])[1 + (u % 5)],
       'user' || u || '@exemplo.com.br',
       timestamptz '2023-01-01' + (u % 730) * interval '1 day'
from generate_series(1, greatest(:linhas / 50, 10000)) u
cross join lateral (
    select (array['São Paulo','Campinas','Santos','Rio de Janeiro','Niterói','Belo Horizonte',
                  'Uberlândia','Curitiba','Londrina','Porto Alegre','Salvador','Recife',
                  'Fortaleza','Manaus','Belém','Goiânia'])[k] as city,
           (array['SP','SP','SP','RJ','RJ','MG','MG','PR','PR','RS','BA','PE','CE','AM','PA','GO'])[k] as state
    from (select 1 + floor(power(random(), 2) * 16)::int as k) s
) c;

create table lab.events (
    event_id    bigint generated always as identity primary key,
    user_id     integer not null,
    tenant_id   integer not null,
    kind        text not null,
    created_at  timestamptz not null,
    sku         integer not null,
    amount      numeric(12, 2),
    processed   boolean not null,
    payload     jsonb not null,
    note        text not null
);
comment on table lab.events is 'Eventos de produto: a tabela grande de todos os casos.';
comment on column lab.events.processed is 'false = pendente na fila (0,5 % das linhas).';
comment on column lab.events.payload is 'jsonb com sku, origem e flags; alvo do GIN no caso 05.';
comment on column lab.events.note is 'Texto livre para busca LIKE %x% (pg_trgm no caso 05).';

insert into lab.events (user_id, tenant_id, kind, created_at, sku, amount, processed, payload, note)
select 1 + floor(power(random(), 3) * (select count(*) from lab.users))::int,
       1 + (g % 500),
       k.kind,
       timestamptz '2025-01-01' + g * (interval '365 days' / :linhas),
       s.sku,
       case when k.kind in ('buy', 'refund') then round((10 + random() * 990)::numeric, 2) end,
       random() > 0.005,
       jsonb_build_object('sku', s.sku,
                          'origem', (array['app','web','api'])[1 + (g % 3)],
                          'beta', (g % 97 = 0)),
       'pedido ' || g || ' ' || (array['entrega expressa','retirada na loja','presente',
                                       'cupom natal','troca solicitada'])[1 + (g % 5)]
from generate_series(1, :linhas) g
cross join lateral (select (array['view','click','buy','refund'])[1 + (random() ^ 2 * 3)::int] as kind) k
cross join lateral (select (random() * 1e5)::int as sku) s;

-- NOT IN vs NOT EXISTS (caso 09): uma lista de bloqueio com um NULL "acidental"
create table lab.blocklist (user_id integer);
comment on table lab.blocklist is 'Usuários bloqueados. Tem um NULL de propósito (caso 09).';
insert into lab.blocklist select u from generate_series(1, 1000) u;
insert into lab.blocklist values (null);

vacuum (analyze) lab.users, lab.events, lab.blocklist;

select 'lab.events' as tabela, count(*) as linhas, pg_size_pretty(pg_total_relation_size('lab.events')) as tamanho
from lab.events
union all
select 'lab.users', count(*), pg_size_pretty(pg_total_relation_size('lab.users')) from lab.users;

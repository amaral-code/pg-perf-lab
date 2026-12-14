-- BRIN só funciona porque a correlação entre created_at e a ordem física é ~1 (inserção em
-- ordem de tempo). Em tabela com UPDATE espalhado ou carga fora de ordem, ele degrada.
create index if not exists events_created_brin
    on lab.events using brin (created_at) with (pages_per_range = 32);
analyze lab.events;

-- Mesma consulta. Com INCLUDE (amount) o índice responde sozinho: Index Only Scan,
-- Heap Fetches = 0 enquanto o visibility map estiver em dia (VACUUM).
select tenant_id, count(*) as compras, sum(amount) as receita
from lab.events
where tenant_id between 100 and 119 and kind = 'buy'
group by tenant_id;

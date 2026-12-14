-- Receita de compras de um grupo de tenants. O índice acha as linhas, mas `amount` não está
-- nele: para cada entrada o banco vai ao heap buscar a linha (Index/Bitmap Heap Scan).
select tenant_id, count(*) as compras, sum(amount) as receita
from lab.events
where tenant_id between 100 and 119 and kind = 'buy'
group by tenant_id;

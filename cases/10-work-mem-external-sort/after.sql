-- SET LOCAL só para esta transação: o sort cabe na memória (quicksort).
-- Subir work_mem no servidor inteiro é perigoso: o limite vale por nó de sort/hash, por
-- conexão. 100 conexões x 3 sorts x 256MB = 75 GB.
set local work_mem = '256MB';
select user_id, created_at, amount
from lab.events
where kind = 'buy'
order by amount desc, created_at;

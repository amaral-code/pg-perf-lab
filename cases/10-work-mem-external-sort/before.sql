-- Ranking de compras por valor. Com work_mem = 4MB o sort de ~1 milhão de linhas não cabe
-- na memória: "Sort Method: external merge  Disk: ...", com arquivos temporários.
select user_id, created_at, amount
from lab.events
where kind = 'buy'
order by amount desc, created_at;

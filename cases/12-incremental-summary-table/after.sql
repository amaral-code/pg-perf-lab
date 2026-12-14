-- O mesmo painel lendo a tabela de resumo diário (tenant x dia): 365 linhas por tenant.
select tenant_id, sum(compras) as compras, sum(receita) as receita
from lab.resumo_diario
where dia >= date '2025-01-01' and dia < date '2026-01-01'
group by tenant_id;

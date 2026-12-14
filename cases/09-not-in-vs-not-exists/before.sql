-- Usuários do tenant 7 que nunca pediram reembolso, com NOT IN. A subconsulta tem ~800 mil
-- linhas e não cabe no work_mem como hash: vira "SubPlan" que percorre a lista para cada
-- usuário. E NOT IN não vira anti-join porque, se a lista tiver um NULL, a resposta muda.
select count(*)
from lab.users as u
where u.tenant_id = 7
  and u.user_id not in (select e.user_id from lab.events as e where e.kind = 'refund');

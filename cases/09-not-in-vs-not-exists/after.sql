-- NOT EXISTS tem a semântica que se queria (NULL não contamina) e vira Anti Join:
-- uma busca no índice (kind, user_id) por usuário.
select count(*)
from lab.users as u
where u.tenant_id = 7
  and not exists (select 1 from lab.events as e where e.kind = 'refund' and e.user_id = u.user_id);

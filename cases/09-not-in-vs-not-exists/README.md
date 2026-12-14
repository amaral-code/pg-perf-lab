# 09: NOT IN vs NOT EXISTS (e o NULL)

**Sintoma.** "Usuários que nunca pediram reembolso" leva segundos. E, numa variação com a
`lab.blocklist`, a mesma forma de consulta devolve **zero linhas**.

**Diagnóstico.** Dois problemas da mesma raiz:
1. *Desempenho*: `NOT IN (subconsulta)` não pode virar anti-join. Se a lista não cabe no
   `work_mem` como hash, vira `SubPlan` que percorre a lista para cada linha de fora.
2. *Correção*: `x NOT IN (1, 2, NULL)` é `NULL` (nem verdadeiro nem falso) para todo `x`.
   Um único `NULL` na subconsulta zera o resultado:

   ```sql
   select count(*) from lab.users where user_id not in (select user_id from lab.blocklist);  -- 0
   select count(*) from lab.users u
   where not exists (select 1 from lab.blocklist b where b.user_id = u.user_id);         -- 99.000
   ```

**Solução.** `NOT EXISTS`: semântica de "não existe par" (o que quase sempre se quer) e plano
`Anti Join` com busca no índice `(kind, user_id)`.

**Custo.** Nenhum. A regra prática: nunca `NOT IN` com subconsulta; `NOT IN` só com lista
literal sem `NULL`.

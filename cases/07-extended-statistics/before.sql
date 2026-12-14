-- Compras de quem mora em Goiânia/GO. Cidade determina o estado, mas o planejador supõe
-- independência e multiplica as seletividades: 3 % × 3 % = 0,1 % dos usuários.
select u.city, count(*) as compras, sum(e.amount) as receita
from lab.users as u
inner join lab.events as e on e.user_id = u.user_id
where u.city = 'Goiânia' and u.state = 'GO' and e.kind = 'buy'
group by u.city;

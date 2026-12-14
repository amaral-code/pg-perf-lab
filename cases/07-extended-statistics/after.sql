-- Mesma consulta. Com a estatística estendida (dependencies + mcv) o planejador sabe que
-- city = Goiânia implica state = GO e estima a cardinalidade certa.
select u.city, count(*) as compras, sum(e.amount) as receita
from lab.users as u
inner join lab.events as e on e.user_id = u.user_id
where u.city = 'Goiânia' and u.state = 'GO' and e.kind = 'buy'
group by u.city;

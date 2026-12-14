# 07: estatísticas estendidas para colunas correlacionadas

**Sintoma.** O plano de uma consulta com `city = ... and state = ...` erra a cardinalidade
em mais de 20 vezes. Aqui o plano escolhido continua bom, mas esse erro se propaga para os
joins e agregações de cima, onde costuma virar nested loop sobre milhões de linhas.

**Diagnóstico.** O planejador supõe colunas independentes e multiplica as seletividades:
P(Goiânia) × P(GO) ≈ 3 % × 3 % = 0,1 % dos usuários, quando na verdade são 3 %. O harness
registra o **pior erro de estimativa** do plano (`estimate_error`, estimado vs real por nó):
**~25x** no `before`.

**Solução.** `create statistics ... (dependencies, mcv) on city, state`. `dependencies`
ensina que city → state; `mcv` guarda as combinações mais comuns. Depois do `ANALYZE` o erro
cai para **~2x**.

**Custo.** Quase nenhum: alguns KB em `pg_statistic_ext_data` e um pouco mais de `ANALYZE`.
O tempo não muda neste caso (*speedup* ~1x de propósito): o ganho é o planejador enxergar
certo. Estatística estendida só cobre colunas da mesma tabela; correlação entre tabelas
diferentes continua invisível.

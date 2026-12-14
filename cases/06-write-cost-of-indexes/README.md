# 06: o custo de escrita dos índices

**Sintoma.** Depois de "otimizar" as leituras com índices, a ingestão ficou várias vezes mais
lenta e o WAL cresceu.

**Diagnóstico.** Cada `INSERT` mantém **todos** os índices da tabela. Aqui o *speedup* é
menor que 1 de propósito: o `after` é a mesma carga de 50 mil linhas, agora com os 6 índices
dos casos 01 a 05.

**Solução.** Não há solução, há escolha: manter só os índices que pagam a própria escrita
(`pg_stat_user_indexes.idx_scan` = 0 há semanas é candidato a sair); em cargas em lote,
criar os índices depois; preferir BRIN e índices parciais onde servem.

**Custo medido.** Ver o relatório: o tempo do `after` sobre o `before` é o multiplicador de
custo de escrita. O `make custo-escrita` mede o mesmo com pgbench (TPS por número de índices).

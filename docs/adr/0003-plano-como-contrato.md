# 0003: o CI compara o formato do plano e a razão before/after, não milissegundos

- Status: aceito
- Data: 2026-12-14

## Contexto
O objetivo do CI é pegar a regressão que importa: um PR que remove ou altera um índice, muda
uma consulta ou uma configuração, e a solução de um caso deixa de funcionar. Comparar tempo
absoluto não serve: o runner do GitHub não é a máquina da baseline, e o mesmo runner varia
20-30 % entre execuções.

## Decisão
- O formato do plano (tipos de nó, estratégia de join e agregação, índice e tabela usados,
  sem custos, linhas ou número de workers) vira uma impressão digital (`harness/plano.py`).
- `baselines/<TAMANHO>/<caso>.json` é versionado e revisado no PR como qualquer código.
  `make baseline` regrava; o diff mostra o que mudou no plano.
- Regras de `make compare`:
  - plano do `after` diferente → **falha**, nomeando os índices que sumiram;
  - plano do `before` diferente → aviso (o problema do caso mudou, não a solução);
  - *speedup* abaixo de `min(25 % do da baseline, 20×)` → **falha**, só para casos com baseline
    ≥ 2×. O teto de 20× existe porque `after` em microssegundos oscila muito: 8.000× contra
    3.000× é ruído, 8.000× contra 1,4× é regressão.
- Os casos com *speedup* ≤ 1 (06, 07, 10) são protegidos só pelo formato do plano.

## Consequências
- Mudança legítima de plano (versão nova do Postgres, caso reescrito) exige regravar a
  baseline no mesmo PR; é uma decisão explícita e revisável.
- O `ANALYZE` amostra linhas; um caso no limiar entre dois planos pode alternar. Se acontecer,
  o caso tem de ser reescrito para um efeito mais claro, não a tolerância relaxada.

# 0001: mediana de execuções quentes, com o cache frio registrado à parte

- Status: aceito
- Data: 2026-12-14

## Contexto
Tempo de consulta tem cauda: um checkpoint, o autovacuum ou outro processo no runner
estragam uma execução isolada. E a primeira execução de uma variante paga a leitura dos
blocos para o `shared_buffers`, o que mistura dois fenômenos (custo do plano e estado do
cache) num número só.

## Decisão
- Cada variante roda N + 1 vezes (N = 7 por padrão). A execução 0 é o **aquecimento** e fica
  no Parquet com `cold = true`, mas fora das estatísticas.
- O número principal é a **mediana** das N execuções quentes; o p95 vai junto. A média não é
  usada porque um único outlier a move.
- O desvio-padrão sobre a média (cv) acima de 15 % marca o resultado como **instável**, a
  menos que o desvio absoluto seja menor que 0,05 ms (ruído do relógio em consultas de
  microssegundos).
- "Frio" aqui é frio para o Postgres, não para o SO: limpar o page cache exige privilégio
  no host, que o runner do CI não dá. Os casos que dependem de I/O de verdade (04, 11)
  mostram o efeito em **blocos lidos**, que não dependem do cache, além do tempo.
- Cada execução roda em transação desfeita (`rollback`), para que DML e `SET` de uma variante
  não afetem a seguinte.

## Consequências
- N = 7 mantém o bench completo em ~2 min com 5 M de linhas. Casos instáveis pedem N maior
  (`make bench N=15 CASOS=06`), não um número escolhido a dedo.
- Comparar tempos de máquinas diferentes continua sem sentido: por isso o CI compara o
  formato do plano e a razão before/after, não milissegundos (ADR 0003).

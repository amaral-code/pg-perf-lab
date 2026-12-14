# 10: work_mem e sort em disco (quando mais memória não ajuda)

**Hipótese de livro.** O sort de ~1 milhão de linhas com `work_mem = 4MB` vai para disco
(`Sort Method: external merge  Disk: 9616kB` por worker). Subir `work_mem` para 256MB deixa
o sort em memória (`quicksort`) e deveria ser bem mais rápido.

**O que a medição mostrou.** Neste hardware o `after` nunca foi mais rápido: entre 0,8× e 1,0× em rodadas diferentes. O
mesmo vale para agregação: `HashAggregate` com 161 batches em disco levou 1,4 s; com tudo em
memória (442 MB), 1,7 s. Motivos:
- os arquivos temporários são pequenos e ficam no *page cache* do SO, então "disco" aqui é
  memória do kernel;
- o external merge ordena blocos que cabem no cache da CPU e depois intercala; o quicksort
  sobre 30 MB e a hash table de 442 MB vivem de *cache miss*;
- com `Gather Merge`, cada worker ordena só a sua parte.

**Quando subir work_mem paga.** Disco temporário lento ou concorrido (volume de rede, I/O
disputado), spill de dezenas de GB ou hash join que se divide em muitos batches. Para achar
esses casos em produção: `log_temp_files = 0` e `temp_blks_written` no `pg_stat_statements`.

**Custo.** `work_mem` vale *por nó* de sort ou hash, *por conexão*: 100 conexões × 3 nós ×
256MB = 75 GB. Por isso a variante usa `SET LOCAL` numa transação, nunca o servidor inteiro.
O caso fica no laboratório como lembrete de medir antes de mudar.

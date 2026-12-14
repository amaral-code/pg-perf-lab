# 12: tabela de resumo incremental

**Sintoma.** O painel de receita por tenant agrega o ano inteiro de eventos a cada abertura.

**Diagnóstico.** O resultado tem 500 linhas, mas o plano agrega ~1 milhão de compras (de
5 milhões de eventos) toda vez. O dado de dias passados quase não muda.

**Solução.** `lab.resumo_diario (tenant_id, dia)`, mantido por `lab.atualizar_resumo()`:
- agrega só desde a **marca d'água** (menos 1 dia de folga para evento atrasado);
- grava com `insert ... on conflict do update ... where ... is distinct from` (upsert que não
  reescreve linha igual, então não gera WAL nem bloat à toa);
- usa o BRIN do caso 04 para ler só o fim da tabela.

| Refresh | Tempo |
|---|---:|
| sem BRIN, sem nada novo | 875 ms |
| com BRIN, sem nada novo | 18 ms |
| com BRIN, 1 evento novo | 11 ms |

Depois de cada refresh, `sum(receita)` do resumo é igual a `sum(amount)` dos eventos.

**Custo.** O painel fica tão atual quanto o último refresh, e evento que chega com mais de
1 dia de atraso exige reprocessar a janela (ou um refresh completo periódico). A
alternativa `materialized view` recalcula tudo a cada `REFRESH`.

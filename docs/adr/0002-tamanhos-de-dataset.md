# 0002: quatro tamanhos de dataset, e o bench semanal com 20 M

- Status: aceito
- Data: 2026-12-14

## Contexto
A especificação pede 50 M de linhas. Com o payload jsonb e o texto livre, 1 M de eventos ocupa
178 MB; 50 M passam de 9 GB só de tabela, mais os índices dos casos (o trigrama sozinho
chega perto do tamanho da tabela). O runner gratuito do GitHub tem ~14 GB de disco livre e
7 GB de RAM.

## Decisão
| Tamanho | Linhas | Uso |
|---|---:|---|
| S | 1 M | desenvolvimento de caso novo (gera em 4 s) |
| M | 5 M | CI de todo PR e os números do README |
| L | 20 M | bench semanal no CI (`schedule`) |
| XL | 50 M | local, para quem tem disco |

O gerador é um único SQL parametrizado (`-v linhas=`), com `setseed` para ser reproduzível.

## Consequências
- Os casos foram escritos para mostrar o efeito já em M: profundidade de página, janelas de
  data e grupos usam proporções, não números absolutos de linhas.
- A forma do plano pode mudar com o tamanho (ex.: o planejador prefere varrer a tabela pequena).
  Por isso cada tamanho tem a própria baseline (ADR 0003).

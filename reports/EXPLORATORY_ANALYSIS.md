# Análise exploratória

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

Agregados mensais da amostra histórica. As faturas descrevem observações em cada mês.
A soma entre meses não representa dívida consolidada. Taxa de atraso mensal deriva de status positivo;
o evento futuro é único por cliente.

| Competência | Clientes | Faturas TWD | Pagamentos TWD | Taxa de atraso |
| --- | --- | --- | --- | --- |
| 2005-04 | 30000 | 1166152812 | 156465077 | 0.10263 |
| 2005-05 | 30000 | 1209342029 | 143981629 | 0.09893 |
| 2005-06 | 30000 | 1297888469 | 144782306 | 0.11700 |
| 2005-07 | 30000 | 1410394644 | 156770445 | 0.14043 |
| 2005-08 | 30000 | 1475372255 | 177634905 | 0.14793 |
| 2005-09 | 30000 | 1536699927 | 169907415 | 0.22727 |

O limite médio foi NT$ 167,484.32 ante mediana de NT$ 140,000.
A utilização média aproximada de setembro foi 42.38%. Na validação, a frequência observada foi 11.36% entre
1999 clientes sem atraso e 60.16% entre
379 clientes com atraso em três a seis meses. A diferença
entre média e mediana deve ser lida em conjunto com as distribuições e valores extremos.
No grupo de treinamento, visite o notebook de EDA para ECDF, caixas, violinos e dispersão.

# Avaliação independente do modelo

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

Modelo LightGBM · Ablation C · 59 entradas.
AUC de validação até 0,002 do melhor elegível; menor Brier e menos atributos. O teste foi avaliado após serialização e registro do pipeline
congelado. O manifesto de divisão possui hash 0135b603528a90bf64c31232b31493d2ca053208cca68bf9e796f4a3e78dbbf8. Hash do modelo
8589f1e4d2dbf85703ebe489256a2285c6a627c3d31fac366ba9f187fe3e288c. Threshold educacional pré-fixado 25%.
Matriz de confusão {'tn': 3818, 'fp': 855, 'fn': 524, 'tp': 803}. KS é o máximo de TPR−FPR sobre a
curva ROC; Gini = 2 × AUC − 1. AP é a média ponderada pelos incrementos de recall, enquanto
PR-AUC usa integração trapezoidal.

| Conjunto | Clientes | Prevalência |
| --- | --- | --- |
| calibration | 3000 | 0.22133 |
| test | 6000 | 0.22117 |
| train | 18000 | 0.22117 |
| validation | 3000 | 0.22133 |

| Métrica no teste | Estimativa | IC 95% |
| --- | --- | --- |
| roc_auc | 0.77957 | 0.76608 a 0.79486 |
| ap | 0.56129 | 0.53619 a 0.58773 |
| pr_auc | 0.56119 | — |
| accuracy | 0.77017 | — |
| balanced_accuracy | 0.71108 | — |
| precision | 0.48432 | — |
| recall | 0.60512 | — |
| specificity | 0.81703 | — |
| f1 | 0.53802 | — |
| f2 | 0.57637 | — |
| mcc | 0.39181 | — |
| log_loss | 0.42927 | — |
| brier | 0.13457 | 0.13056 a 0.13854 |
| ks | 0.42349 | — |
| gini | 0.55914 | — |

Bootstrap estratificado com 600 reamostragens e cliente como unidade.
Quantifica incerteza amostral condicional à partição e ao pipeline treinado; não captura
incerteza de mudança temporal, estrutural ou de população.

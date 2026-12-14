# Explicabilidade global e individual

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

Referência Amostra fixa da validação, n=220, seed 42. A escala é **log-odds** e o
valor-base é -1.57398. A soma do valor-base e das contribuições representa a
saída do pipeline antes da calibração. Contribuições das dummies de um mesmo atributo de origem
são somadas. PDP/ICE variam um atributo mantendo os demais fixos; combinações de atributos
correlacionados podem sair do suporte financeiro. Permutação estima queda de AUC, três repetições.
Atribuição e sensibilidade não estabelecem efeito causal.

| Atributo | Média \|SHAP\| |
| --- | --- |
| months_since_late | 0.26986 |
| late_max | 0.26194 |
| late_latest | 0.18663 |
| util_latest | 0.08126 |
| pay_min | 0.07765 |
| limit_bal | 0.06105 |
| pay_amt2 | 0.06023 |
| pay_amt1 | 0.05811 |
| late_months | 0.05600 |
| pay_mean | 0.05069 |
| bill_amt1 | 0.05040 |
| bill_max | 0.04744 |

| Atributo permutado | Queda média de AUC | DP |
| --- | --- | --- |
| late_latest | 0.01833 | 0.00065 |
| late_max | 0.00838 | 0.00176 |
| months_since_late | 0.00807 | 0.00386 |
| util_latest | 0.00610 | 0.00151 |
| bill_recent_change | 0.00282 | 0.00113 |
| bill_sd | 0.00262 | 0.00034 |
| bill_amt1 | 0.00245 | 0.00026 |
| pay_bill_proxy | 0.00205 | 0.00038 |
| pay_amt3 | 0.00191 | 0.00121 |
| bill_max | 0.00186 | 0.00075 |
| bill_range | 0.00185 | 0.00029 |
| util_min | 0.00183 | 0.00058 |

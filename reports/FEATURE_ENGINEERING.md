# Engenharia de atributos

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

A Feature Layer possui 30000 linhas e 63 atributos
antes da seleção, excluindo ID. São 40 derivados.
A ordem cronológica é abril → setembro. As relações de fatura são proxies e valores negativos
são preservados. A codificação PAY original é categórica no pipeline; nos derivados somente
valores positivos contam como atraso. Imputação de mediana e escala ajustam-se em cada fold.
Valores ausentes em um histórico perturbado ficam sinalizados na camada derivada quando
afetam a fórmula e passam pela mesma imputação na inferência. A análise de redundância e a
nomenclatura estão no [dicionário](../FEATURE_DICTIONARY.md).

| Grupo | Atributos no melhor experimento | AUC validação |
| --- | --- | --- |
| A | 23 | 0.79081 |
| B | 19 | 0.78655 |
| C | 59 | 0.79903 |
| D | 40 | 0.79688 |

## Redundância e estabilidade

Entre 18000 clientes de treino, foram encontrados
21 pares numéricos com |Spearman| ≥ 0,95.
Códigos de atraso de origem são categóricos e ficam fora desse cálculo. VIF de
18000 casos completos no subconjunto numérico abaixo.
VIF é 1/(1−R²) da regressão de um atributo nos demais, com intercepto implícito pela
centralização. Um valor indefinido registra redundância linear perfeita nessa amostra.
A fração de atraso equivale à contagem dividida por seis.

| Atributo | VIF |
| --- | --- |
| limit_bal | 1.46693 |
| util_latest | 1.42782 |
| late_months | — |
| late_fraction | — |
| bill_sd | 1.36179 |

A receita do modelo selecionado foi clonada em 5 folds de treino.
Para permutação, até 600 clientes por classe em cada fold de avaliação e duas permutações
por atributo. Similaridade média de Jaccard entre os dez primeiros de cada par de folds
**0.421**. Importância depende da receita e da
amostra, e atributos correlacionados podem substituir informação entre si.

| Atributo | Queda média de AUC | DP | Folds no top 10 |
| --- | --- | --- | --- |
| late_latest | 0.01810 | 0.00323 | 5 |
| months_since_late | 0.01319 | 0.00321 | 5 |
| late_max | 0.01277 | 0.00423 | 5 |
| late_months | 0.00290 | 0.00113 | 4 |
| pay_min | 0.00262 | 0.00092 | 3 |
| pay_amt3 | 0.00247 | 0.00059 | 4 |
| pay_mean | 0.00234 | 0.00059 | 3 |
| bill_recent_change | 0.00200 | 0.00179 | 3 |
| pay_bill_proxy | 0.00168 | 0.00248 | 3 |
| bill_max | 0.00164 | 0.00083 | 1 |

Diagnóstico descritivo, sem mudança no conjunto de atributos do modelo congelado.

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

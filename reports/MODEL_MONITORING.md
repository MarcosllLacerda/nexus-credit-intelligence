# Estabilidade e monitoramento

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

Referência: treino. Coorte comparada: validação rotulada, 3000 clientes.
PSI = soma (q−p) × ln(q/p). Os limites dos bins são os quantis do treino deduplicados,
mais um bin de ausência. Uma pseudocontagem de 0,5 é adicionada a cada bin. JS é o quadrado
da distância Jensen–Shannon com logaritmo natural. KS e Wasserstein usam valores finitos.
Os índices dependem do binning e do tamanho das amostras.

| Atributo | PSI | JS | KS | Wasserstein | Ausência treino | Ausência validação |
| --- | --- | --- | --- | --- | --- | --- |
| score | 0.00598 | 0.00074 | 0.01833 | 1.71684 | 0.00000 | 0.00000 |
| limit_bal | 0.00369 | 0.00046 | 0.01206 | 2289.22222 | 0.00000 | 0.00000 |
| util_latest | 0.00169 | 0.00021 | 0.01550 | 0.00794 | 0.00000 | 0.00000 |
| bill_amt1 | 0.00433 | 0.00054 | 0.01344 | 1033.76272 | 0.00000 | 0.00000 |
| pay_amt1 | 0.00266 | 0.00033 | 0.01367 | 468.60728 | 0.00000 | 0.00000 |
| late_months | 0.00069 | 7.97e-05 | 0.00506 | 0.01167 | 0.00000 | 0.00000 |

ROC-AUC da validação rotulada 0.79903.
A API e o navegador exercitam cenários de ausência sem rótulo, preservando a distinção entre
drift e desempenho. Cenários disponíveis também incluem aumento de utilização, redução
de pagamentos e mudança de composição. Não há coortes independentes de vários meses.

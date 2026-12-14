# Simulação financeira

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

Cenário de referência na validação, 3.000 clientes. Corte PD 25%, LGD 45%, EAD 50% do limite
com teto NT$ 1.000.000. Custo FP NT$ 500 e FN NT$ 5.000, hipóteses de laboratório.
A aceitação simulada foi 72.57% (2177 perfis),
rejeição 27.43%, taxa histórica do alvo entre selecionados
11.39%, PD média dos selecionados 11.79%.
Exercício resultou em EL de NT$ 9,398,284.18 (média NT$ 4,317.08).
FP 407, FN 248, custo hipotético NT$ 1,443,500.

| Faixa | EL TWD |
| --- | --- |
| Baixo | 4050453.30165 |
| Moderado | 5347830.88115 |
| Alto | 0.00000 |
| Muito alto | 0.00000 |

EL = PD de um mês × LGD hipotética × EAD hipotética. EAD aceita proxy de fatura positiva,
fator do limite ou montante fixo, com teto ajustável. O corte e os custos variam na
validação. Nenhum valor é provisão contábil ou perda realizada.

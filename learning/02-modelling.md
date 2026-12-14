# Aprendizado supervisionado e calibração

Regressão logística modela o logaritmo das odds como combinação de atributos. O coeficiente depende de escala, condicionamento e colinearidade. Random Forest combina árvores de diferentes amostras e subconjuntos de atributos. Boosting ajusta árvores em sequência para reduzir os resíduos da função objetivo. XGBoost usa gradientes e regularização da complexidade. LightGBM explora histogramas e crescimento por folha, o que requer controlar folhas e tamanho mínimo dos nós.

Compare a previsão constante da prevalência com a classe majoritária. AUC de ambas é 0,5, mas a calibração da probabilidade constante da prevalência é geralmente melhor do que atribuir zero a todos. Average Precision pondera os valores de precisão por ganhos de recall e usa a prevalência como referência de um ranking aleatório. AUC ROC é a probabilidade de ordenar um positivo acima de um negativo, com meio crédito para empates. KS é o maior afastamento TPR−FPR. Gini é 2×AUC−1. O Brier é mean((p−y)²), em que a qualidade da discriminação e a calibração influenciam simultaneamente.

Pesos de classe aumentam a contribuição de erros no grupo positivo. AUC pode subir enquanto Brier piora, porque a distribuição das probabilidades depende do objetivo de treino. Ajustar o corte em validação é diferente de mudar o ranking. Oversampling deve permanecer dentro do fold e uma técnica que mistura atributos pode produzir faturas, pagamentos ou códigos incoerentes.

A/B/C/D comparam o conjunto de atributos. Treino aprende a imputação, validação escolhe o modelo, calibração aprende o mapeamento e teste estima desempenho congelado. A sigmoide ajusta intercepto e escala em log-odds. A isotônica aprende uma função monotônica por partes e pode se ajustar demais quando há pouca observação em algumas faixas. A comparação interna fora dos folds limita o otimismo.

**Exercício.** Abra o notebook 07 e encontre um algoritmo que melhora com derivados e outro que piora. Compare a logística ponderada e a C original. Depois compare ECE e Brier em 08. Explique por que não se deve escolher método a partir dessas métricas do teste.

**Entrevista.** Como estimar se dois candidatos diferem de forma material? Calcule diferenças pareadas reamostrando os mesmos clientes com reposição e preservando estratos. Compare o IC e a diferença observada, além de estabilidade, latência e governança.

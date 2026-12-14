# Ablação e baselines

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

A usa originais com demografia em comparação controlada. B usa originais financeiros. C combina
originais financeiros e derivados. D usa somente derivados. Cada algoritmo principal foi
executado nos quatro grupos com a mesma partição, folds e seed. Espera-se alguma variação entre
folds. Comparações de máximos por grupo são descritivas e podem ter viés de seleção.

| Grupo | Algoritmo | Atributos | AUC CV | AUC validação | AP | Brier |
| --- | --- | --- | --- | --- | --- | --- |
| A | LightGBM | 23 | 0.78089 | 0.79081 | 0.57512 | 0.13082 |
| B | LightGBM | 19 | 0.77893 | 0.78655 | 0.57608 | 0.13115 |
| C | LightGBM | 59 | 0.78010 | 0.79903 | 0.58348 | 0.12946 |
| D | Random Forest | 40 | 0.78120 | 0.79688 | 0.57998 | 0.13003 |

Baselines: probabilidades constantes da prevalência de treino, classe majoritária, regressão
logística B e regressão logística reduzida (limite, código recente, utilização recente e meses
em atraso). A comparação pareada com a reduzida é calculada em validação, 95%:
0.01346 a 0.03859.

| Algoritmo | Grupo | AUC CV (média) | AUC CV (DP) | AUC validação | AP | Brier | Tempo s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dummy prevalência | B | 0.50000 | 0.00000 | 0.50000 | 0.22133 | 0.17234 | 0.36441 |
| Dummy majoritária | B | 0.50000 | 0.00000 | 0.50000 | 0.22133 | 0.22133 | 0.29102 |
| Logística reduzida | small | 0.76324 | 0.00104 | 0.77244 | 0.55833 | 0.13400 | 0.25438 |
| Regressão logística | A | 0.76868 | 0.00269 | 0.77726 | 0.55808 | 0.13328 | 0.89752 |
| Random Forest | A | 0.77902 | 0.00440 | 0.78394 | 0.55779 | 0.13324 | 9.50904 |
| XGBoost | A | 0.78079 | 0.00482 | 0.78905 | 0.57016 | 0.13108 | 1.90468 |
| LightGBM | A | 0.78089 | 0.00713 | 0.79081 | 0.57512 | 0.13082 | 1.83253 |
| Regressão logística | B | 0.76822 | 0.00230 | 0.77265 | 0.55596 | 0.13369 | 0.82283 |
| Random Forest | B | 0.77833 | 0.00551 | 0.78482 | 0.56019 | 0.13300 | 8.79031 |
| XGBoost | B | 0.77908 | 0.00453 | 0.78613 | 0.57416 | 0.13136 | 1.61534 |
| LightGBM | B | 0.77893 | 0.00498 | 0.78655 | 0.57608 | 0.13115 | 1.43485 |
| Regressão logística | C | 0.77538 | 0.00430 | 0.77964 | 0.56576 | 0.13344 | 1.74399 |
| Random Forest | C | 0.78254 | 0.00588 | 0.79681 | 0.57842 | 0.13020 | 20.04178 |
| XGBoost | C | 0.78418 | 0.00568 | 0.79672 | 0.58496 | 0.12950 | 3.48525 |
| LightGBM | C | 0.78010 | 0.00605 | 0.79903 | 0.58348 | 0.12946 | 3.68847 |
| Regressão logística | D | 0.76937 | 0.00157 | 0.77208 | 0.54444 | 0.13563 | 0.86900 |
| Random Forest | D | 0.78120 | 0.00643 | 0.79688 | 0.57998 | 0.13003 | 22.27958 |
| XGBoost | D | 0.78262 | 0.00528 | 0.79553 | 0.57994 | 0.12966 | 1.89806 |
| LightGBM | D | 0.77935 | 0.00633 | 0.79362 | 0.57049 | 0.13040 | 2.39595 |
| Logística ponderada | C | 0.77568 | 0.00422 | 0.78060 | 0.56337 | 0.18069 | 2.15391 |
| Regressão logística regularizada | C | 0.77598 | 0.00375 | 0.78070 | 0.56484 | 0.13341 | 1.31041 |
| LightGBM (7 folhas) | C | 0.78355 | 0.00578 | 0.79802 | 0.58292 | 0.12963 | 2.99802 |
| XGBoost ponderado 2 | C | 0.78326 | 0.00688 | 0.79696 | 0.58226 | 0.14150 | 3.34404 |
| XGBoost ponderado 3.5 | C | 0.78296 | 0.00680 | 0.79648 | 0.58063 | 0.17412 | 2.94867 |

A busca manual compara penalização logística, pesos de classe, duas estruturas LightGBM
e XGBoost ponderado no perfil Full. Não foi feita reamostragem sintética de perfis financeiros.


## Desbalanceamento em treino

Comparação adicional com a mesma regressão logística C e os mesmos 5 folds.
Pesos, subamostragem da classe majoritária sem reposição e sobreamostragem da minoritária
com reposição até equilibrar a amostra são aplicados somente no treino de cada fold.
As métricas são calculadas com predições fora dos folds na prevalência natural
(22.12%). Precisão e recall usam o corte didático 25%.
As estratégias são experimentos diagnósticos separados dos candidatos elegíveis.

| Estratégia | ROC-AUC | DP AUC | AP | Precisão | Recall | Brier | ECE | PD média |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original | 0.77531 | 0.00430 | 0.54005 | 0.49054 | 0.59256 | 0.13569 | 0.00782 | 0.22128 |
| weighted | 0.77560 | 0.00422 | 0.53685 | 0.25886 | 0.94901 | 0.18366 | 0.21048 | 0.43165 |
| undersample | 0.77353 | 0.00349 | 0.53270 | 0.25864 | 0.94725 | 0.18558 | 0.21287 | 0.43404 |
| oversample | 0.77586 | 0.00394 | 0.53627 | 0.25883 | 0.94474 | 0.18343 | 0.20969 | 0.43086 |

| Estratégia | Corte | Precisão | Recall | FP | FN |
| --- | --- | --- | --- | --- | --- |
| original | 0.15000 | 0.37445 | 0.74353 | 4945 | 1021 |
| original | 0.25000 | 0.49054 | 0.59256 | 2450 | 1622 |
| original | 0.35000 | 0.58557 | 0.47702 | 1344 | 2082 |
| weighted | 0.15000 | 0.22853 | 0.99272 | 13341 | 29 |
| weighted | 0.25000 | 0.25886 | 0.94901 | 10817 | 203 |
| weighted | 0.35000 | 0.33739 | 0.80759 | 6314 | 766 |
| undersample | 0.15000 | 0.22892 | 0.99246 | 13308 | 30 |
| undersample | 0.25000 | 0.25864 | 0.94725 | 10809 | 210 |
| undersample | 0.35000 | 0.33440 | 0.81186 | 6433 | 749 |
| oversample | 0.15000 | 0.22877 | 0.99196 | 13313 | 32 |
| oversample | 0.25000 | 0.25883 | 0.94474 | 10770 | 220 |
| oversample | 0.35000 | 0.33642 | 0.81110 | 6369 | 752 |

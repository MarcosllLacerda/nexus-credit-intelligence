# Protocolo de validação

Seed 42. Partição estratificada por cliente em 18.000 treino, 3.000 validação, 3.000 calibração e 6.000 teste. Dados mensais herdam o conjunto via ID. O manifesto local registra hash e prevalências. A separação antecede análises e transformações aprendidas. Derivadas determinísticas utilizam apenas o histórico de cada cliente.

Regressão logística, Random Forest, XGBoost e LightGBM aplicados a A/B/C/D com cinco folds de treino. A avaliação de validação mede a curva ROC e PR, AUC/AP/KS, calibração, Brier e métricas por corte fixo. As variantes manuais usam a mesma divisão. Grupo A é excluído da seleção. Predefine-se uma tolerância de 0,002 de AUC e desempate por Brier e quantidade de atributos. Comparações entre máximos de cada grupo são descritivas.

A calibração usa cinco folds internos apenas na coorte de calibração. O pipeline, a escala de score, o cutoff e o hash são registrados antes do teste. Bootstrap estratificado por cliente, 600 repetições no Full, intervalos percentílicos de 95%. A diferença de AUC contra a logística reduzida é pareada na validação. Resultados do teste não alimentam o painel interativo de escolha de cortes.

A partição não é temporal. Existe somente uma janela histórica e um horizonte. As seis competências dentro da janela não são coortes prospectivas. Os cenários perturbados não recebem rótulos artificiais.

Consulte [resultados](reports/MODEL_EVALUATION.md), [ablação](reports/ABLATION_STUDIES.md) e [calibração](reports/CALIBRATION.md).

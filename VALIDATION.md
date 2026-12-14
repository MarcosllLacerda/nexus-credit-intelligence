# Protocolo de validação

Seed 42. Partição estratificada por cliente em 18.000 treino, 3.000 validação, 3.000 calibração e 6.000 teste. Dados mensais herdam o conjunto via ID. O manifesto local registra hash e prevalências. A separação antecede análises e transformações aprendidas. Derivadas determinísticas utilizam apenas o histórico de cada cliente.

Regressão logística, Random Forest, XGBoost e LightGBM aplicados a A/B/C/D com cinco folds de treino. A avaliação de validação mede a curva ROC e PR, AUC/AP/KS, calibração, Brier e métricas por corte fixo. As variantes manuais usam a mesma divisão. Grupo A é excluído da seleção. Predefine-se uma tolerância de 0,002 de AUC e desempate por Brier e quantidade de atributos. Comparações entre máximos de cada grupo são descritivas.

A calibração usa cinco folds internos apenas na coorte de calibração. O pipeline, a escala de score, o cutoff e o hash são registrados antes do teste. Bootstrap estratificado por cliente, 600 repetições no Full, intervalos percentílicos de 95%. A diferença de AUC contra a logística reduzida é pareada na validação. Resultados do teste não alimentam o painel interativo de escolha de cortes.

A partição não é temporal. Existe somente uma janela histórica e um horizonte. As seis competências dentro da janela não são coortes prospectivas. Os cenários perturbados não recebem rótulos artificiais.

Consulte [resultados](reports/MODEL_EVALUATION.md), [ablação](reports/ABLATION_STUDIES.md) e [calibração](reports/CALIBRATION.md).

## Verificação da continuação

`verify-data` checa o ZIP e o XLS para perfis reais, compara a leitura de origem com Bronze e Silver, recalcula o manifesto de partições, confronta a camada de atributos e valida os 12 testes dbt e os CSVs exportados contra o warehouse. Detalhes da partição e casos coincidentes ficam restritos à verificação local. Novas ingestões vinculam a base Silver por SHA-256. O treino recebe atributos de treino, validação e calibração. O código da auditoria de desenvolvimento recebe apenas treino e calibração.

As quatro estratégias de desbalanceamento da regressão logística C são comparadas com previsões OOF na prevalência natural. Variantes e pré-processamento são ajustados dentro de cada fold. Importância por permutação clona a receita congelada por fold, com até 600 clientes por classe na parcela de avaliação e duas permutações por atributo. Quantificamos sobreposição dos dez primeiros com Jaccard e examinamos VIF em um subconjunto numérico com casos completos. Esses diagnósticos não alimentam a escolha do modelo. [Ablação e desbalanceamento](reports/ABLATION_STUDIES.md) · [Redundância e estabilidade](reports/FEATURE_ENGINEERING.md)

O laboratório distingue médias de CV no treino, estimativas da validação, calibração OOF e resultados congelados do teste final. Os ICs mostrados na validação do modelo selecionado são calculados sobre as mesmas PDs finais exibidas pela interface. O intervalo pareado original com a logística reduzida continua registrado junto à seleção. O diagnóstico por grupos usa o corte congelado e os mesmos clientes do teste. [Calibração](reports/CALIBRATION.md) · [Equidade](reports/FAIRNESS_AUDIT.md)

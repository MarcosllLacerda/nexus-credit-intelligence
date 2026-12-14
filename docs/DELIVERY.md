# Relatório final da entrega

## Dados e qualidade

Execução Full do Default of Credit Card Clients, anexado como ZIP UCI com SHA-256
`56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602`.
Foram processados 30.000 clientes, 180.000 observações mensais e 11 tabelas analíticas.
A prevalência foi de 22,12%, com 6.636 eventos. Usamos 23 atributos originais ao todo,
19 deles financeiros, e construímos 40 derivados. O modelo selecionado usa os 19 financeiros
e os 40 derivados. A qualidade inclui reconciliação da posição de setembro, ausência de
IDs duplicados e preservação de valores especiais. [Origem e licença](../DATA_SOURCES.md) · [Qualidade](../reports/DATA_QUALITY.md)

## Estatística e modelagem

Estudamos associações por cliente no treinamento, com Mann–Whitney e efeito rank-biserial,
diferença de medianas com bootstrap, qui-quadrado, V de Cramér e ajuste BH. Entre os históricos
mensais, o status positivo de setembro teve associação mais forte com o evento do que abril
(V de Cramér 0,368 × 0,244). A inferência não estabelece causalidade. [Relatório estatístico](../reports/STATISTICAL_ANALYSIS.md)

As partições estratificadas têm 18.000 treino, 3.000 validação, 3.000 calibração e 6.000 teste.
Foram executados 24 experimentos Full, com baselines Dummy, regressão logística reduzida e
financeira, Random Forest, XGBoost, LightGBM e variantes de ponderação ou regularização.
Os melhores ROC-AUC de validação nos grupos A/B/C/D foram cerca de 0,791/0,787/0,799/0,797,
respectivamente. Os modelos Dummy tiveram AUC de 0,5. A comparação completa de baselines,
hiperparâmetros, ablações, variação dos folds e valores exatos está no relatório.
[Ablation studies](../reports/ABLATION_STUDIES.md)

O LightGBM C foi escolhido pela regra de AUC de validação dentro de 0,002 do líder elegível,
seguida de Brier e quantidade de atributos. A probabilidade original venceu a comparação
fora dos folds na calibração. No teste congelado, o modelo atingiu:

| Métrica | Estimativa | IC 95% |
| --- | ---: | ---: |
| ROC-AUC | 0,77957 | 0,76608–0,79486 |
| Average Precision | 0,56129 | 0,53619–0,58773 |
| Brier | 0,13457 | 0,13056–0,13854 |

[Validação](../VALIDATION.md) · [Avaliação final](../reports/MODEL_EVALUATION.md) · [Calibração](../reports/CALIBRATION.md)

## Interpretação e simulações

Status de setembro e medidas de recorrência estão entre os fatores mais influentes. As
contribuições são em log-odds da saída original. A diferença máxima de seleção de escolaridade
entre grupos com suporte foi de 9,14 pontos percentuais. Auditoria de equidade e análises de
sensibilidade preservam seus limites amostrais. [SHAP](../reports/EXPLAINABILITY.md) · [Fairness](../reports/FAIRNESS_AUDIT.md)

Na validação, a política hipotética de referência teve seleção de 72,57% e perda esperada simulada
de NT$ 9.398.284,18 com corte de 25%, LGD de 45% e fator de limite de 50%. O monitor contrapõe
treino e validação rotulada, além de cenários hipotéticos sem rótulos. [Simulação](../reports/FINANCIAL_SIMULATION.md) · [Monitoramento](../reports/MODEL_MONITORING.md)

## Evidências de engenharia

A plataforma inclui pipeline Python, dbt e DuckDB, MLflow, API FastAPI, oito módulos React,
Docker/Compose e CI. Validação local passou em 15 testes Pytest, 11 verificações dbt, 3 testes
Playwright, 6 consultas SQL e 10 notebooks científicos. Os testes de navegador abordaram oito
módulos, layout móvel e erro recuperável. A captura de cada módulo está no README.
[Execução dos notebooks](../reports/NOTEBOOK_EXECUTION.md) · [Capturas e comandos](../README.md)

Encontramos e corrigimos a incompatibilidade do primeiro Playwright com Node 24,
locators de filtros no teste, serialização de hiperparâmetros NaN e verificação TLS
no container atrás do proxy. A análise de perfis coincidentes, a atualização do Vite e
as verificações de escala e vazamento estão na [auditoria técnica](TECHNICAL_AUDIT.md).

## Limites e inventário

A base representa Taiwan de 2005 com um único horizonte de previsão por cliente. O
Power BI Desktop não foi validado em Linux. Os CSVs agregados, Power Query e medidas estão
preparados. A direção visual usa a especificação escrita, pois a imagem de referência
não acompanhava os anexos. A aplicação permanece um laboratório, sem publicação externa.

| Área | Arquivos |
| --- | --- |
| Dados, ciência, API | nexus/, warehouse/, sql/, requirements.txt, constraints.txt |
| Interface e QA | frontend/, tests/, pyproject.toml, docs/screenshots/ |
| Infraestrutura | Dockerfile, compose.yaml, .dockerignore, .github/workflows/ci.yml |
| Pesquisa e reprodução | notebooks/, scripts/, reports/, learning/ |
| Planejamento e governança | README.md, SPECIFICATION.md, AGENTS.md, ARCHITECTURE.md, DECISIONS.md, ROADMAP.md, TASKS.md e documentos de dados/modelo |

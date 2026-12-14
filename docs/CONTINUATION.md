# Continuação do Nexus Credit Intelligence

## Estado de partida e integridade

O checkout já continha os oito módulos e os artefatos Full dos 24 experimentos científicos.
A nova verificação leu o XLS do ZIP UCI original, conferiu 30.000 clientes, 6.636 eventos
(22,12%), 180.000 observações mensais, 11 tabelas e seis CSVs. Cada observação mensal
foi confrontada com as colunas de origem do cliente. O limite total reconciliado no snapshot
foi NT$ 5.024.529.680.

| Evidência | SHA-256 |
| --- | --- |
| ZIP UCI | `56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602` |
| Partição estratificada | `0135b603528a90bf64c31232b31493d2ca053208cca68bf9e796f4a3e78dbbf8` |
| Modelo Full congelado | `8589f1e4d2dbf85703ebe489256a2285c6a627c3d31fac366ba9f187fe3e288c` |
| Artefato da avaliação final | `e10627ef2df52000543464bd8c74484cf7954a0f5b0e9745851373ae18e0fb52` |

Os hashes do modelo e da avaliação final são idênticos aos do início desta etapa. O
ROC-AUC de 0,77957 no teste e seu IC 95% de 0,76608–0,79486 continuam sendo os resultados
congelados. A reconciliação não alterou partições. [Avaliação final](../reports/MODEL_EVALUATION.md)

## Diagnósticos executados

- Em cinco folds de treino, o recall da logística C no corte de 25% passou de 59,26% na
  amostra natural para cerca de 95% com pesos ou reamostragem. O Brier passou de 0,13569
  para 0,18343–0,18558. A discriminação mudou pouco. A comparação é descritiva, usa
  predições fora dos folds e não entra na seleção original. [Desbalanceamento](../reports/ABLATION_STUDIES.md)
- Entre os atributos numéricos, 21 pares tiveram |Spearman| ≥ 0,95. A redundância linear
  entre a contagem e a fração de meses em atraso produziu VIF não finito nessas duas
  colunas. Atraso recente, tempo desde o último atraso e maior atraso apareceram entre
  os dez primeiros em todos os folds. A similaridade média de Jaccard entre rankings
  top 10 foi 0,421. [Estabilidade e redundância](../reports/FEATURE_ENGINEERING.md)
- Na coorte reservada, o Brier OOF foi 0,13342 para o original, 0,13355 para a sigmoide e
  0,13447 para a isotônica. A sigmoide teve ECE ligeiramente menor que o original.
  O critério congelado era Brier. [Calibração](../reports/CALIBRATION.md)
- Na validação, 11,36% dos 1.999 clientes sem atraso tiveram evento, ante 60,16% dos
  379 com atraso em três a seis meses. A diferença é observacional. A auditoria congelada
  de grupos agora mostra a diferença entre PD média e frequência, com IC de 95% e regras
  de suporte amostral. [Exploração](../reports/EXPLORATORY_ANALYSIS.md) · [Equidade](../reports/FAIRNESS_AUDIT.md)

## Produto e verificação

O CSV da carteira segue os filtros e exporta o recorte antes da paginação. A inteligência
de risco cruza utilização e histórico de atrasos com as faixas de PD. O laboratório distingue
treino, validação, calibração e teste. Credit Scoring e Explainability mostram a decomposição
acumulada e a escala da previsão. Explainability também expõe o dicionário original e os
diagnósticos agregados de fairness. O monitor compara a composição dos códigos de setembro.
A política e as simulações permanecem na coorte de validação.

- **Python:** 20 testes passaram no Full. No Demo, 19 passaram e o caso que requer o XLS
  real foi pulado. O teste de avaliação confirma que um resultado existente é devolvido sem
  novas previsões na coorte final.
- **dbt:** 12 testes passaram nos dois perfis. Em uma cópia da fixture, a alteração de uma
  fatura de maio gerou exatamente uma divergência na reconciliação.
- **Interface e notebooks:** build TypeScript/Vite aprovado, três testes Chromium passaram
  em cada perfil e os dez notebooks foram executados com os dados reais.
- **Docker:** a configuração Compose foi validada. A imagem-base preparada serviu o código e o bundle mais recentes montados para um teste funcional do endpoint Demo, sem repetir a instalação das dependências.
- **Power BI:** os seis CSVs passaram na comparação com o DuckDB. Importação, relacionamento
  e cálculos no Power BI Desktop permanecem pendentes.
- **Limite científico:** a base histórica tem um horizonte por cliente. Validação temporal e
  validade para clientes contemporâneos dependem de coortes independentes e rotuladas.
  A interface conserva a identidade visual implementada a partir das diretrizes escritas.

[Auditoria técnica](TECHNICAL_AUDIT.md) · [Reprodução e capturas](../README.md)

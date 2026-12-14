# Estudo de caso · Nexus Credit Intelligence

## Contexto e perguntas

A análise de risco de cartão exige associar comportamento anterior a um evento futuro sem confundir limite, fatura, pagamento e saldo devedor. A coorte UCI permite estudar três perguntas. Quanto o histórico de atrasos discrimina o evento no mês seguinte? A representação financeira derivada melhora a avaliação sobre atributos originais? Calibrar as probabilidades fora do treino melhora a qualidade probabilística?

## Dados e desenho do estudo

Foram processados 30.000 clientes de Taiwan com observações de abril a setembro de 2005 e 6.636 eventos no horizonte seguinte (22,12%). O ZIP anexado foi validado com CRC e hash. A ingestão encontrou a linha de cabeçalho abaixo das referências X1…X23 e preservou valores extremos legítimos. Faturas negativas e códigos PAY ambíguos permaneceram mensuráveis. Silver tipado, dimensão de cliente, dimensão de mês e fatos separados culminaram em 180.000 observações mensais reconciliadas. Limites são somados uma vez no snapshot.

A divisão estratificada por cliente (60/10/10/20) precedeu os experimentos. A validação cruzada de cinco folds ocorreu no treino. Ajustamos o pipeline somente dentro dos conjuntos autorizados, usando one-hot nos códigos de histórico e normalização no bloco numérico. Quarenta atributos derivados cobrem utilização aproximada, nível e volatilidade de fatura, pagamentos, tendências, recorrência e recuperação. A demografia foi estudada de forma controlada em A e na auditoria agregada.

## Achados e modelos

O limite agregado histórico foi NT$ 5,024 bilhões. A utilização de setembro, definida por fatura/limite, foi aproximadamente 42,38% em média. A frequência de atraso variou ao longo dos meses e o status positivo de setembro teve associação mais forte com o evento do que o de abril, com V de Cramér de 0,368 e 0,244 no treino. Os testes não estabelecem causalidade. Use os notebooks e relatórios para verificar distribuições assimétricas e efeito de extremos sobre a média.

O laboratório executou 24 experimentos no perfil Full, envolvendo dois baselines constantes, duas referências logísticas, quatro classes de algoritmo em quatro grupos e variantes de busca ou peso. O grupo C venceu a seleção com LightGBM, ROC-AUC de 0,7990 na validação. O ganho sobre outros grupos é pequeno e as comparações são condicionadas à coorte. Na calibração interna, a probabilidade bruta teve menor Brier do que sigmoide ou isotônica. No teste congelado, AUC 0,7796 (IC 95% 0,7661–0,7949), AP 0,5613 e Brier 0,1346. Os artefatos e a versão do modelo foram registrados no MLflow local.

## Interpretação e governança

SHAP atribuiu contribuições significativas ao histórico mais recente e à recorrência de atraso, em log-odds do modelo. Permutação e análise de dependência oferecem perspectivas distintas sob correlação de atributos. A auditoria encontrou diferenças de seleção e taxas de erro por grupos agregados. Para escolaridade, a maior diferença de seleção entre grupos elegíveis foi de aproximadamente 9,14 pontos percentuais. Esses tamanhos de efeito dependem da partição e do corte. Grupos com denominadores inadequados têm métricas suprimidas.

No simulador de referência, o corte de 25% na validação, LGD de 45% e EAD de 50% do limite produziram seleção hipotética de 72,57% e perda esperada simulada próxima de NT$ 9,40 milhões. Esse valor decorre de hipóteses, não de perdas realizadas. O monitor compara treino e validação e permite perturbações sem rótulos, com ausência, composição, pagamentos e utilização configuráveis.

## Limitações e competências

Há um único horizonte para uma coorte antiga. O projeto não mede ganhos de negócio, estabilidade prospectiva, compatibilidade regulatória nem aplicabilidade brasileira. Uma continuação científica precisaria de coortes independentes e definições institucionais de EAD, LGD, inadimplência e consentimento. O laboratório demonstra conversão XLS, SQL dimensional, inferência estatística, avaliação pareada, classificação com calibração, governança, inferência reutilizável e entrega web testada.

[Resultados reais](../reports/REAL_DATA_FINDINGS.md) · [Auditoria técnica](TECHNICAL_AUDIT.md) · [README](../README.md)

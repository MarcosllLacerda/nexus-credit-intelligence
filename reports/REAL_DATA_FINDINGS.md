# Resultados da execução real

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

- Arquivo ZIP SHA-256 56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602. XLS interno SHA-256 30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933.
- Cabeçalhos na linha 2 do XLS. 180,000 fatos mensais e 11 tabelas analíticas.
- Prevalência de 22.12% (6,636 eventos). Limite agregado de NT$ 5,024,529,680.
- 23 preditores originais, dos quais 19 financeiros, e 40 derivados construídos.
- Maior efeito ordinal da família Mann–Whitney em late_months (0.461); associação observacional com o evento.
- Foram treinados 24 experimentos neste perfil. Modelo LightGBM do grupo C, calibrador raw, registro nexus-credit-full versão 1.
- Na coorte independente de 6,000 clientes, ROC-AUC 0.7796, AP 0.5613 e Brier 0.1346.
- A perda esperada de NT$ 9,398,284.18 pertence apenas à política hipotética de referência na validação.
- Leia os relatórios temáticos para intervalos de confiança, qualidade, baselines, ablação, fairness, simulação e monitoramento.

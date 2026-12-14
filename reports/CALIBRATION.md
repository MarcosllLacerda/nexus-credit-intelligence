# Calibração de probabilidades

UCI Default of Credit Card Clients · perfil **full** · seed **42**. Ingestão com **30,000** clientes, janela de abril a setembro de 2005 e moeda TWD.

Na coorte de calibração, usamos folds internos estratificados e predições fora do fold para comparar
probabilidade original, sigmoide sobre log-odds e regressão isotônica. Seleção pelo menor Brier.
Método selecionado **raw**. O ajuste, quando selecionado, usa toda a coorte
de calibração após a comparação e antes do teste final. O ECE soma as diferenças absolutas
entre PD média e frequência observada em dez bins de largura igual, ponderadas pela contagem.
Bins vazios são omitidos. O ECE depende da amostra e do binning.

| Método | Brier fora dos folds | Log loss fora dos folds | ECE fora dos folds |
| --- | --- | --- | --- |
| raw | 0.13342 | 0.42481 | 0.01153 |
| sigmoid | 0.13355 | 0.42513 | 0.01086 |
| isotonic | 0.13447 | 0.45939 | 0.01472 |

No teste final, Brier original 0.13457, final 0.13457.
ECE original 0.01084, final 0.01084.
Intercepto e inclinação diagnósticos (ideal 0 e 1): {'intercept': -0.03858138797087035, 'slope': 0.9624254672496105}.

# Arquitetura

```mermaid
flowchart LR
  ZIP[ZIP UCI] --> B[Bronze Parquet e manifesto]
  B --> S[Silver tipado e split por cliente]
  S --> F[Camada de atributos]
  S --> D[dbt e DuckDB]
  F --> T[CV treino e seleção na validação]
  T --> C[Calibração e congelamento]
  C --> E[Teste independente]
  C --> M[Registro MLflow local]
  E --> A[Artefatos científicos]
  D --> A
  A --> API[FastAPI]
  API --> UI[React]
  API --> CSV[CSV agregado]
```

Bronze mantém cabeçalhos e valores extraídos em Parquet com o hash dos bytes do ZIP e do XLS no manifesto. Silver contém tipos inteiros, chaves, a estrutura longa e atribuição por cliente. A tabela mensal tem chave composta (id, month) e duas relações muitos-para-um com as dimensões cliente e mês. O fato de snapshot tem chave id e contém o limite contado uma única vez. A tabela física de atributos tem uma linha por id. Meses são abril a setembro de 2005. A data de snapshot é a referência da janela.

| Tabela | Granularidade e origem |
| --- | --- |
| stg_clients | Registro de origem tipado, Silver |
| dim_customer | Cliente e demografia controlada |
| dim_month | Competência da janela |
| fact_credit_snapshot | Cliente, limite, evento e indicadores de setembro |
| fact_monthly_credit_behavior | Cliente × competência, status, fatura, pagamento e proxy de utilização |
| mart_credit_portfolio | Uma linha com métricas da amostra completa |
| mart_monthly_behavior | Competência, agregados financeiros |
| mart_data_quality | Coluna da origem |
| mart_risk_segments | Faixa estimada na validação |
| mart_model_evaluation | Modelo × experimento × conjunto avaliado |
| mart_model_monitoring | Atributo na comparação treino × validação |

As oito tabelas anteriores ao treino são materializadas por dbt. As três últimas são materializadas com DuckDB depois da avaliação. Arquivos de ciência e de qualidade são artefatos de JSON. O backend só abre modelo serializado local com hash verificado. A API serve agregados e perfis hipotéticos. Campos demográficos aparecem somente em grupos. O frontend é um cliente React que compartilha formatação TWD, navegação, estados de erro, filtros e gráficos interativos.

A etapa de treino valida imputação, escala e codificação dentro dos folds. Os mesmos transformadores são serializados para a inferência. O corte e as faixas do modelo são fixos. O laboratório de política pode variar hipóteses somente com validação. A aplicação não inicia treino por requisição ou por inicialização do servidor.

A verificação `verify-data` conecta a origem, as partições, a fato mensal, os marts e os CSVs. `audit-development` grava diagnósticos OOF e de redundância em separado, expostos por `/api/development-audit`. A validação alimenta o cruzamento de comportamento e risco e o CSV com recorte. Métricas congeladas, diagnósticos e simulações mantêm contratos distintos na API.

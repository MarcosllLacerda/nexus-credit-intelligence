# Camada complementar Power BI

Execute `python -m nexus export` depois da preparação. A pasta `runtime/exports` contém seis CSVs agregados. Os endpoints de exportação entregam os mesmos marts. Power BI Desktop não foi executado neste ambiente Linux. A configuração abaixo permite montar e validar o relatório no Windows.

## Modelo

- Importe `mart_monthly_behavior.csv` como fato agregado de mês. Chave: month. Crie dimensão com as seis datas de 2005-04-01 a 2005-09-01 e relacione 1:* pela data da competência.
- Importe `mart_risk_segments.csv` com chave band. Crie dimensão de quatro faixas com índice ordinal e relacione 1:* por faixa.
- `mart_credit_portfolio.csv` é uma tabela de uma linha. Mantenha-a desconectada para exibir KPIs históricos no contexto correto.
- `mart_model_evaluation.csv` tem grão de algoritmo, grupo e conjunto. Crie dimensões de grupo e conjunto e relacione por essas chaves. AUC e AP são métricas de execução e não devem ser somadas.
- `mart_model_monitoring.csv` e `mart_data_quality.csv` têm grão de atributo e campo, respectivamente. Doc de granularidade em [arquitetura](../ARCHITECTURE.md).

## Power Query

Exemplo para o mart mensal. Defina o parâmetro `ExportPath` para a pasta de exportação.

```powerquery
let
  Source = Csv.Document(File.Contents(ExportPath & "/mart_monthly_behavior.csv"),
           [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Types = Table.TransformColumnTypes(Headers,
     {{"month", type text}, {"clients", Int64.Type}, {"bills", type number},
      {"payments", type number}, {"delay_rate", type number},
      {"mean_utilization", type number}}, "en-US"),
  MonthDate = Table.AddColumn(Types, "MonthDate",
     each Date.FromText([month] & "-01", [Format="yyyy-MM-dd", Culture="en-US"]), type date)
in
  MonthDate
```

Valores do CSV usam ponto decimal. Configure formatação em português brasileiro e rótulos TWD. Use mês pertinente para somar faturas e pagamentos, mantendo despesas e exposições distintas.

## Medidas

```dax
Clientes Históricos = MAX(mart_credit_portfolio[clients])
Limite TWD = MAX(mart_credit_portfolio[total_limit])
Evento Observado = MAX(mart_credit_portfolio[observed_rate])
Faturas do Mês TWD =
    IF(HASONEVALUE(mart_monthly_behavior[MonthDate]), SUM(mart_monthly_behavior[bills]))
Participação do Limite =
    DIVIDE(SUM(mart_risk_segments[exposure]),
           CALCULATE(SUM(mart_risk_segments[exposure]), REMOVEFILTERS(DimRisk)))
ROC AUC Selecionada =
    IF(HASONEVALUE(mart_model_evaluation[name]) &&
       HASONEVALUE(mart_model_evaluation[group]) &&
       HASONEVALUE(mart_model_evaluation[scope]), MAX(mart_model_evaluation[roc_auc]))
```

## Páginas de BI

Visão executiva (KPIs históricos e destaques de teste), Carteira (distribuição de limites por faixa estimada), Comportamento mensal (faturas, pagamentos, atraso e utilização por competência), Segmentação (validação e taxas observadas), Desempenho (algoritmo, grupo, conjunto e métricas). Mantenha títulos que indiquem o conjunto e inclua a atribuição UCI. Compare as contagens e recortes de filtro do relatório com os CSVs antes de publicar.

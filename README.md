# Nexus Credit Intelligence

Laboratório educacional de risco de crédito com a coorte histórica de clientes de cartão de Taiwan do UCI. A plataforma processa a planilha original, compara modelos preditivos, avalia um teste independente e serve indicadores agregados e simulações em português brasileiro. A unidade monetária é TWD.

![Visão executiva executada com os dados UCI](docs/screenshots/01-executive.png)

A execução Full no dataset UCI processou **30.000 clientes** e **180.000 observações mensais**, com **22,12%** de eventos. O LightGBM financeiro com atributos derivados atingiu ROC-AUC **0,7796** no teste final de 6.000 clientes. Os resultados científicos, intervalos e limitações estão no [relatório real](reports/REAL_DATA_FINDINGS.md) e na [avaliação independente](reports/MODEL_EVALUATION.md).

## Executar localmente

Requisitos: Python 3.12, Node.js 24 com npm e o ZIP da fonte UCI para os perfis reais. No Linux:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -c constraints.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
python -m nexus all --profile full --zip "/caminho/default+of+credit+card+clients.zip"
```

No Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints.txt
$env:OPENBLAS_NUM_THREADS="1"; $env:OMP_NUM_THREADS="2"
.\.venv\Scripts\python.exe -m nexus all --profile full --zip "C:\dados\default+of+credit+card+clients.zip"
```

O ZIP bruto não está versionado. Se precisar obtê-lo, use [a fonte oficial](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) ou execute `python -m nexus acquire --zip runtime/input/uci.zip` com acesso HTTPS à UCI. Em CI e para a reprodução rápida, `python -m nexus all --profile demo` usa uma fixture sintética explicitamente identificada. `development` usa toda a base real com menos árvores e reamostragens. `full` amplia esse orçamento e compara pesos adicionais. A opção `NEXUS_RUNTIME` aponta para uma pasta isolada por execução. Por padrão, é `runtime/` na raiz.

Inicie a API **na raiz** e o frontend **em outro terminal**. No Windows, use o mesmo executável Python da instalação.

```sh
python -m uvicorn nexus.api:app --port 8100
```

```sh
cd frontend
npm ci
npm run dev
```

Abra `http://localhost:3000` na máquina que está executando os serviços. OpenAPI em `http://localhost:8100/docs`. Em um ambiente remoto, use a prévia autenticada da porta 3000 se disponível. A API retorna 503 para dados que ainda não foram preparados. Reinicie a API se trocar o diretório de execução ou o modelo.

Etapas separadas: `acquire`, `ingest --profile ... --zip ...`, `warehouse`, `train --profile ...`, `evaluate`, `publish-data` e `export`. Todos são subcomandos de `python -m nexus`. `publish-data` materializa agregados localmente. MLflow grava runs e versões em `runtime/mlruns` sem servidor externo. Parquet, DuckDB, agregados CSV e o modelo ficam em `runtime/`.

## Atualizar e verificar uma execução já preparada

Para atualizar relatórios e visualizações de um runtime existente, exporte `NEXUS_RUNTIME` com
o caminho dessa execução e use as etapas abaixo. O modelo e sua avaliação independente são
reaproveitados.

```sh
python -m nexus warehouse
python -m nexus publish-data
python -m nexus audit-development
python -m nexus export
python -m nexus verify-data --zip "/caminho/default+of+credit+card+clients.zip"
```

No perfil Demo, execute `verify-data` sem ZIP. A verificação confere as exportações que
alimentam o Power BI. A importação e os cálculos no Power BI Desktop exigem execução no Windows.
Consulte [a continuação da entrega](docs/CONTINUATION.md) para as evidências.

## Docker

```sh
docker compose build app
docker compose run --rm --pull never pipeline all --profile demo
docker compose up --no-build app
```

A imagem serve a compilação React e FastAPI na mesma origem, porta 8100 na máquina local. Para a base UCI, monte a pasta que contém o ZIP com `NEXUS_DATA_DIR` (padrão `runtime/input`) e use `docker compose run --rm --pull never pipeline all --profile full --zip /input/uci.zip` com o nome real em `/input`. O volume `nexus-runtime` retém dados processados e modelos. Em ambiente com proxy TLS corporativo, use o certificado confiável fornecido pelo ambiente em `docker build --secret id=proxy_ca,src="$CODEX_PROXY_CERT" -t nexus-credit:local .`, antes do Compose. A imagem não inclui o certificado de sessão.

## Testes e reprodução dos relatórios

```sh
ruff check nexus tests scripts
python -m pytest -q
npm --prefix frontend run build
npm --prefix frontend exec -- playwright install chromium
npm --prefix frontend test
python -m scripts.scientific_reports
python -m scripts.notebooks --execute
```

Com artefatos preparados, defina `NEXUS_INTEGRATION=1` para a integração de API/warehouse e `NEXUS_TEST_ZIP` para validar a planilha UCI. O teste Playwright usa os serviços locais já iniciados, aceita `NEXUS_CHROMIUM` para Chromium instalado e gera capturas em `NEXUS_CAPTURE_DIR` quando definido. O gerador científico exige um perfil real. A execução dos notebooks usa o kernel do Python ativo. O diretório de runtime deve ser o mesmo da execução original.

## Módulos

| Módulo | Evidência de navegador |
| --- | --- |
| Visão executiva | [Captura](docs/screenshots/01-executive.png) |
| Carteira | [Captura](docs/screenshots/02-portfolio.png) |
| Inteligência de risco | [Captura](docs/screenshots/03-risk-intelligence.png) |
| Credit Scoring | [Captura](docs/screenshots/04-credit-scoring.png) |
| Model Laboratory | [Captura](docs/screenshots/05-model-laboratory.png) |
| Explainability | [Captura](docs/screenshots/06-explainability.png) |
| Policy Simulator | [Captura](docs/screenshots/07-policy-simulator.png) |
| Model Monitoring | [Captura](docs/screenshots/08-model-monitoring.png) |

Consulte [arquitetura](ARCHITECTURE.md), [validação](VALIDATION.md), [auditoria](docs/TECHNICAL_AUDIT.md), [relatório de entrega](docs/DELIVERY.md), [estudo de caso](docs/PORTFOLIO_CASE_STUDY.md), [trilha de aprendizado](learning/README.md) e [Power BI](docs/POWER_BI.md). Resultados são históricos, de um único período e de finalidade educacional. As simulações são hipotéticas. Código sob [MIT](LICENSE). O dataset tem [licença e atribuição próprias](DATA_SOURCES.md).

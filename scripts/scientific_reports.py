"""Regenerate the Portuguese scientific reports from a completed real-data run."""

from pathlib import Path

import pandas as pd

from nexus.analytics import ARTIFACTS, load_json
from nexus.data import ROOT
from nexus.model import MODEL_DIR

DEST = Path(__file__).resolve().parents[1] / "reports"


def value(x):
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.5f}" if x == 0 or abs(x) >= 0.0001 else f"{x:.2e}"
    if isinstance(x, list):
        return " a ".join(value(v) for v in x)
    return str(x)


def table(columns, rows):
    def line(cells):
        return "| " + " | ".join(value(item).replace("|", "\\|") for item in cells) + " |"

    return "\n".join([line(columns), line(["---"] * len(columns)), *[line(r) for r in rows]])


def write(name, title, text, metadata):
    path = DEST / (name + ".md")
    path.write_text(f"# {title}\n\n{metadata}\n\n{text.strip()}\n", encoding="utf-8")


def main():
    DEST.mkdir(exist_ok=True)
    data = load_json(ROOT / "bronze/manifest.json")
    if data["synthetic"]:
        raise ValueError("Relatórios científicos exigem dados UCI reais.")
    summary, stats, explain, fair, policy, monitor = [
        load_json(ARTIFACTS / f"{name}.json")
        for name in ["summary", "statistics", "explanation", "fairness", "policy", "monitoring"]
    ]
    quality = load_json(ROOT / "silver/quality.json")
    manifest = load_json(MODEL_DIR / "manifest.json")
    evaluation = load_json(MODEL_DIR / "evaluation.json")
    comparison = load_json(MODEL_DIR / "experiments.json")
    uncertainty = load_json(MODEL_DIR / "validation.json")
    audit = load_json(ARTIFACTS / "development_audit.json")
    if audit["model_sha256"] != manifest["model_sha256"]:
        raise ValueError("Diagnósticos incompatíveis com o modelo do relatório.")
    low_delay, *_, recurring_delay = load_json(ARTIFACTS / "risk_relationships.json")["delay"]
    winners = {
        group: max((r for r in comparison if r["group"] == group), key=lambda r: r["validation"]["roc_auc"])
        for group in "ABCD"
    }
    lead = max(stats["tests"], key=lambda r: abs(r["rank_biserial"]))
    feature_layer = pd.read_parquet(ROOT / "silver/features.parquet")
    derived_count = len(feature_layer.columns) - 1 - data["original_features"]
    reference = (
        f"UCI Default of Credit Card Clients · perfil **{data['profile']}** · seed **{data['seed']}**. "
        f"Ingestão com **{data['rows']:,}** clientes, janela de abril a setembro de 2005 e moeda TWD."
    )

    def report(name, title, body):
        write(name, title, body, reference)

    report(
        "REAL_DATA_FINDINGS",
        "Resultados da execução real",
        f"""
- Arquivo ZIP SHA-256 {data["sha256"]}. XLS interno SHA-256 {data["xls_sha256"]}.
- Cabeçalhos na linha {data["header_row"]} do XLS. {data["monthly_rows"]:,} fatos mensais e {summary["table_count"]} tabelas analíticas.
- Prevalência de {summary["observed_rate"]:.2%} ({round(summary["observed_rate"] * data["rows"]):,} eventos). Limite agregado de NT$ {summary["total_limit"]:,.0f}.
- {data["original_features"]} preditores originais, dos quais 19 financeiros, e {derived_count} derivados construídos.
- Maior efeito ordinal da família Mann–Whitney em {lead["feature"]} ({lead["rank_biserial"]:.3f}); associação observacional com o evento.
- Foram treinados {len(comparison)} experimentos neste perfil. Modelo {manifest["name"]} do grupo {manifest["feature_set"]}, calibrador {manifest["calibrator"]}, registro {manifest["registry"]["name"]} versão {manifest["registry"]["version"]}.
- Na coorte independente de {evaluation["rows"]:,} clientes, ROC-AUC {evaluation["metrics"]["roc_auc"]:.4f}, AP {evaluation["metrics"]["ap"]:.4f} e Brier {evaluation["metrics"]["brier"]:.4f}.
- A perda esperada de NT$ {policy["el"]:,.2f} pertence apenas à política hipotética de referência na validação.
- Leia os relatórios temáticos para intervalos de confiança, qualidade, baselines, ablação, fairness, simulação e monitoramento.
""",
    )
    table_rows = [
        [r["field"], r["missing"], r["distinct"], r["min"], r["max"], r["negative"], r["zero"]]
        for r in quality["fields"]
    ]
    report(
        "DATA_QUALITY",
        "Qualidade dos dados",
        f"""
O pipeline verificou CRC, formato e nome exato do membro ZIP, tipagem inteira, domínio do alvo,
unicidade de ID, seis meses por cliente e reconciliação de setembro. Ausentes {quality["missing"]},
IDs duplicados {quality["duplicate_ids"]}, perfis financeiros/demográficos idênticos sem ID/alvo
{quality["duplicate_profiles"]}, limites não positivos {quality["nonpositive_limit"]}, idade fora de
18–100 {quality["unusual_age"]}. Valores incomuns preservados: {quality["negative_bills"]:,} faturas
negativas e {quality["zero_payments"]:,} pagamentos iguais a zero no total das seis colunas.
Perfis iguais podem pertencer a clientes distintos.

{table(["Campo", "Ausentes", "Distintos", "Mín.", "Máx.", "Negativos", "Zeros"], table_rows)}

Escolaridade por código: {quality["categories"]["education"]}. Estado civil por código:
{quality["categories"]["marriage"]}. Códigos de status de setembro: {quality["categories"]["pay_0"]}.
A rotulagem de códigos ambíguos permanece numérica.
""",
    )
    monthly = [
        [r["month"], r["clients"], round(r["bills"]), round(r["payments"]), r["delay_rate"]]
        for r in summary["monthly"]
    ]
    report(
        "EXPLORATORY_ANALYSIS",
        "Análise exploratória",
        f"""
Agregados mensais da amostra histórica. As faturas descrevem observações em cada mês.
A soma entre meses não representa dívida consolidada. Taxa de atraso mensal deriva de status positivo;
o evento futuro é único por cliente.

{table(["Competência", "Clientes", "Faturas TWD", "Pagamentos TWD", "Taxa de atraso"], monthly)}

O limite médio foi NT$ {summary["average_limit"]:,.2f} ante mediana de NT$ {summary["median_limit"]:,.0f}.
A utilização média aproximada de setembro foi {summary["mean_utilization"]:.2%}. Na validação, a frequência observada foi {low_delay["observed"]:.2%} entre
{low_delay["clients"]} clientes sem atraso e {recurring_delay["observed"]:.2%} entre
{recurring_delay["clients"]} clientes com atraso em três a seis meses. A diferença
entre média e mediana deve ser lida em conjunto com as distribuições e valores extremos.
No grupo de treinamento, visite o notebook de EDA para ECDF, caixas, violinos e dispersão.
""",
    )
    report(
        "STATISTICAL_ANALYSIS",
        "Análise estatística",
        f"""
Treinamento apenas. H0 de Mann–Whitney: distribuições de postos equivalentes entre grupos com
e sem evento. H1 bilateral. A unidade independente é o cliente. Efeito rank-biserial
2U/(n₁n₀)−1. Os intervalos da diferença de medianas usam percentis do bootstrap por grupo,
180 reamostragens, seed 42. O IC refere-se à diferença de medianas; o teste refere-se à ordem
dos valores. Benjamini–Hochberg controla a família dos seis testes. Dependência entre medidas e
empates limitam a interpretação. Nenhum resultado identifica causalidade.

{
            table(
                ["Atributo", "Com evento", "Sem evento", "U", "p", "q", "Efeito", "Δ mediana", "IC 95%"],
                [
                    [
                        r["feature"],
                        r["n_event"],
                        r["n_control"],
                        r["statistic"],
                        r["p"],
                        r["q"],
                        r["rank_biserial"],
                        r["median_delta"],
                        r["ci"],
                    ]
                    for r in stats["tests"]
                ],
            )
        }

Para cada mês, o qui-quadrado testa independência entre atraso positivo e evento por cliente.
V de Cramér acompanha o efeito. Valores exibidos como 0 na coluna p ou q
chegaram ao limite da representação numérica e indicam um valor extremamente pequeno.
Cada teste usa uma linha por cliente. As seis comparações
reutilizam os clientes e formam uma família BH distinta.

{
            table(
                ["Mês", "Qui-quadrado", "p", "q", "V de Cramér", "Menor frequência esperada"],
                [
                    [r["month"], r["chi2"], r["p"], r["q"], r["cramers_v"], r["min_expected"]]
                    for r in stats["delay_tests"]
                ],
            )
        }

{
            table(
                ["Variável", "Evento", "n", "Média", "Mediana", "DP", "Q25", "Q75", "Assimetria", "Curtose"],
                [
                    [
                        r["feature"],
                        r["event"],
                        r["n"],
                        r["mean"],
                        r["median"],
                        r["sd"],
                        r["q25"],
                        r["q75"],
                        r["skew"],
                        r["kurtosis"],
                    ]
                    for r in stats["descriptive"]
                ],
            )
        }
""",
    )
    report(
        "FEATURE_ENGINEERING",
        "Engenharia de atributos",
        f"""
A Feature Layer possui {len(feature_layer)} linhas e {len(feature_layer.columns) - 1} atributos
antes da seleção, excluindo ID. São {derived_count} derivados.
A ordem cronológica é abril → setembro. As relações de fatura são proxies e valores negativos
são preservados. A codificação PAY original é categórica no pipeline; nos derivados somente
valores positivos contam como atraso. Imputação de mediana e escala ajustam-se em cada fold.
Valores ausentes em um histórico perturbado ficam sinalizados na camada derivada quando
afetam a fórmula e passam pela mesma imputação na inferência. A análise de redundância e a
nomenclatura estão no [dicionário](../FEATURE_DICTIONARY.md).

{
            table(
                ["Grupo", "Atributos no melhor experimento", "AUC validação"],
                [[g, r["feature_count"], r["validation"]["roc_auc"]] for g, r in winners.items()],
            )
        }

## Redundância e estabilidade

Entre {audit["train_rows"]} clientes de treino, foram encontrados
{len(audit["redundancy"]["strong_pairs"])} pares numéricos com |Spearman| ≥ 0,95.
Códigos de atraso de origem são categóricos e ficam fora desse cálculo. VIF de
{audit["redundancy"]["vif_rows"]} casos completos no subconjunto numérico abaixo.
VIF é 1/(1−R²) da regressão de um atributo nos demais, com intercepto implícito pela
centralização. Um valor indefinido registra redundância linear perfeita nessa amostra.
A fração de atraso equivale à contagem dividida por seis.

{table(["Atributo", "VIF"], [[r["feature"], r["vif"]] for r in audit["redundancy"]["vif"]])}

A receita do modelo selecionado foi clonada em {audit["folds"]} folds de treino.
Para permutação, até 600 clientes por classe em cada fold de avaliação e duas permutações
por atributo. Similaridade média de Jaccard entre os dez primeiros de cada par de folds
**{audit["permutation"]["top_10_jaccard"]:.3f}**. Importância depende da receita e da
amostra, e atributos correlacionados podem substituir informação entre si.

{
            table(
                ["Atributo", "Queda média de AUC", "DP", "Folds no top 10"],
                [
                    [r["feature"], r["mean"], r["sd"], r["top_10_folds"]]
                    for r in audit["permutation"]["features"][:10]
                ],
            )
        }

Diagnóstico descritivo, sem mudança no conjunto de atributos do modelo congelado.
""",
    )
    report(
        "ABLATION_STUDIES",
        "Ablação e baselines",
        f"""
A usa originais com demografia em comparação controlada. B usa originais financeiros. C combina
originais financeiros e derivados. D usa somente derivados. Cada algoritmo principal foi
executado nos quatro grupos com a mesma partição, folds e seed. Espera-se alguma variação entre
folds. Comparações de máximos por grupo são descritivas e podem ter viés de seleção.

{
            table(
                ["Grupo", "Algoritmo", "Atributos", "AUC CV", "AUC validação", "AP", "Brier"],
                [
                    [
                        g,
                        r["name"],
                        r["feature_count"],
                        r["cv_auc"],
                        r["validation"]["roc_auc"],
                        r["validation"]["ap"],
                        r["validation"]["brier"],
                    ]
                    for g, r in winners.items()
                ],
            )
        }

Baselines: probabilidades constantes da prevalência de treino, classe majoritária, regressão
logística B e regressão logística reduzida (limite, código recente, utilização recente e meses
em atraso). A comparação pareada com a reduzida é calculada em validação, 95%:
{value(uncertainty["intervals"]["paired_auc_delta"])}.

{
            table(
                [
                    "Algoritmo",
                    "Grupo",
                    "AUC CV (média)",
                    "AUC CV (DP)",
                    "AUC validação",
                    "AP",
                    "Brier",
                    "Tempo s",
                ],
                [
                    [
                        r["name"],
                        r["group"],
                        r["cv_auc"],
                        r["cv_auc_sd"],
                        r["validation"]["roc_auc"],
                        r["validation"]["ap"],
                        r["validation"]["brier"],
                        r["seconds"],
                    ]
                    for r in comparison
                ],
            )
        }

A busca manual compara penalização logística, pesos de classe, duas estruturas LightGBM
e XGBoost ponderado no perfil Full. Não foi feita reamostragem sintética de perfis financeiros.


## Desbalanceamento em treino

Comparação adicional com a mesma regressão logística C e os mesmos {audit["folds"]} folds.
Pesos, subamostragem da classe majoritária sem reposição e sobreamostragem da minoritária
com reposição até equilibrar a amostra são aplicados somente no treino de cada fold.
As métricas são calculadas com predições fora dos folds na prevalência natural
({audit["prevalence"]:.2%}). Precisão e recall usam o corte didático {audit["threshold"]:.0%}.
As estratégias são experimentos diagnósticos separados dos candidatos elegíveis.

{
            table(
                ["Estratégia", "ROC-AUC", "DP AUC", "AP", "Precisão", "Recall", "Brier", "ECE", "PD média"],
                [
                    [
                        r[k]
                        for k in (
                            "method",
                            "roc_auc",
                            "auc_sd",
                            "ap",
                            "precision",
                            "recall",
                            "brier",
                            "ece",
                            "mean_pd",
                        )
                    ]
                    for r in audit["imbalance"]
                ],
            )
        }

{
            table(
                ["Estratégia", "Corte", "Precisão", "Recall", "FP", "FN"],
                [
                    [
                        r["method"],
                        row["threshold"],
                        row["precision"],
                        row["recall"],
                        row["confusion"]["fp"],
                        row["confusion"]["fn"],
                    ]
                    for r in audit["imbalance"]
                    for row in r["thresholds"]
                ],
            )
        }

""",
    )
    report(
        "MODEL_EVALUATION",
        "Avaliação independente do modelo",
        f"""
Modelo {manifest["name"]} · Ablation {manifest["feature_set"]} · {len(manifest["features"])} entradas.
{manifest["selection_rule"]} O teste foi avaliado após serialização e registro do pipeline
congelado. O manifesto de divisão possui hash {data["split_sha256"]}. Hash do modelo
{manifest["model_sha256"]}. Threshold educacional pré-fixado {manifest["threshold"]:.0%}.
Matriz de confusão {evaluation["metrics"]["confusion"]}. KS é o máximo de TPR−FPR sobre a
curva ROC; Gini = 2 × AUC − 1. AP é a média ponderada pelos incrementos de recall, enquanto
PR-AUC usa integração trapezoidal.

{
            table(
                ["Conjunto", "Clientes", "Prevalência"],
                [[name, d["rows"], d["prevalence"]] for name, d in data["splits"].items()],
            )
        }

{
            table(
                ["Métrica no teste", "Estimativa", "IC 95%"],
                [
                    [k, v, evaluation["intervals"].get(k)]
                    for k, v in evaluation["metrics"].items()
                    if k != "confusion"
                ],
            )
        }

Bootstrap estratificado com {evaluation["resamples"]} reamostragens e cliente como unidade.
Quantifica incerteza amostral condicional à partição e ao pipeline treinado; não captura
incerteza de mudança temporal, estrutural ou de população.
""",
    )
    report(
        "CALIBRATION",
        "Calibração de probabilidades",
        f"""
Na coorte de calibração, usamos folds internos estratificados e predições fora do fold para comparar
probabilidade original, sigmoide sobre log-odds e regressão isotônica. Seleção pelo menor Brier.
Método selecionado **{manifest["calibrator"]}**. O ajuste, quando selecionado, usa toda a coorte
de calibração após a comparação e antes do teste final. O ECE soma as diferenças absolutas
entre PD média e frequência observada em dez bins de largura igual, ponderadas pela contagem.
Bins vazios são omitidos. O ECE depende da amostra e do binning.

{
            table(
                ["Método", "Brier fora dos folds", "Log loss fora dos folds", "ECE fora dos folds"],
                [
                    [r["method"], r["metrics"]["brier"], r["metrics"]["log_loss"], r["metrics"]["ece"]]
                    for r in audit["calibration"]
                ],
            )
        }

No teste final, Brier original {evaluation["raw"]["brier"]:.5f}, final {evaluation["metrics"]["brier"]:.5f}.
ECE original {evaluation["raw_curves"]["ece"]:.5f}, final {evaluation["curves"]["ece"]:.5f}.
Intercepto e inclinação diagnósticos (ideal 0 e 1): {evaluation["calibrated_calibration_fit"]}.
""",
    )
    report(
        "EXPLAINABILITY",
        "Explicabilidade global e individual",
        f"""
Referência {explain["scope"]}, n={explain["rows"]}, seed 42. A escala é **{explain["scale"]}** e o
valor-base é {explain["base"]:.5f}. A soma do valor-base e das contribuições representa a
saída do pipeline antes da calibração. Contribuições das dummies de um mesmo atributo de origem
são somadas. PDP/ICE variam um atributo mantendo os demais fixos; combinações de atributos
correlacionados podem sair do suporte financeiro. Permutação estima queda de AUC, três repetições.
Atribuição e sensibilidade não estabelecem efeito causal.

{table(["Atributo", "Média |SHAP|"], [[r["feature"], r["shap"]] for r in explain["importance"][:12]])}

{
            table(
                ["Atributo permutado", "Queda média de AUC", "DP"],
                [[r["feature"], r["mean"], r["sd"]] for r in explain["permutation"][:12]],
            )
        }
""",
    )
    report(
        "FAIRNESS_AUDIT",
        "Auditoria de equidade",
        f"""
Escopo {fair["scope"]}, corte {fair["threshold"]:.0%}. Seleção hipotética significa PD abaixo do
corte. TPR, FPR, FNR e AUC são omitidos quando n < 50 ou qualquer classe tem menos de dez
observações. IC de seleção, TPR e FPR pelo método de Wilson. Grupos com menos de dez
clientes exibem apenas a contagem. Categorias numéricas incomuns são preservadas. A remoção direta da demografia não impede proxies financeiros ou viés de coorte.

{
            table(
                [
                    "Atributo",
                    "Grupo",
                    "n",
                    "Prevalência",
                    "Seleção",
                    "IC seleção 95%",
                    "PD média",
                    "TPR",
                    "FPR",
                    "FNR",
                    "Brier",
                    "AUC",
                ],
                [
                    [
                        g[k]
                        for k in (
                            "attribute",
                            "group",
                            "n",
                            "prevalence",
                            "selection",
                            "selection_ci",
                            "mean_pd",
                            "tpr",
                            "fpr",
                            "fnr",
                            "brier",
                            "auc",
                        )
                    ]
                    for g in fair["groups"]
                ],
            )
        }

{
            table(
                ["Atributo", "Dif. máxima de seleção", "Dif. máxima TPR"],
                [[g["attribute"], g["selection_gap"], g["equal_opportunity_gap"]] for g in fair["gaps"]],
            )
        }

A diferença entre PD média e frequência observada tem IC percentílico com
{fair["calibration_resamples"]} reamostragens pareadas por cliente, seed {fair["seed"]}.
Resultados com suporte amostral são exibidos abaixo. Diferenças são descrições
desta amostra, sem conclusão definitiva sobre equidade.

{
            table(
                ["Atributo", "Grupo", "PD − evento", "IC 95% calibração", "IC 95% TPR", "IC 95% FPR"],
                [
                    [
                        g[k]
                        for k in (
                            "attribute",
                            "group",
                            "calibration_gap",
                            "calibration_ci",
                            "tpr_ci",
                            "fpr_ci",
                        )
                    ]
                    for g in fair["groups"]
                    if g["sufficient"]
                ],
            )
        }

""",
    )
    report(
        "FINANCIAL_SIMULATION",
        "Simulação financeira",
        f"""
Cenário de referência na validação, 3.000 clientes. Corte PD 25%, LGD 45%, EAD 50% do limite
com teto NT$ 1.000.000. Custo FP NT$ 500 e FN NT$ 5.000, hipóteses de laboratório.
A aceitação simulada foi {policy["acceptance"]:.2%} ({policy["accepted"]} perfis),
rejeição {policy["rejection"]:.2%}, taxa histórica do alvo entre selecionados
{policy["observed"]:.2%}, PD média dos selecionados {policy["pd"]:.2%}.
Exercício resultou em EL de NT$ {policy["el"]:,.2f} (média NT$ {policy["mean_el"]:,.2f}).
FP {policy["fp"]}, FN {policy["fn"]}, custo hipotético NT$ {policy["cost"]:,.0f}.

{table(["Faixa", "EL TWD"], [[r["band"], r["el"]] for r in policy["by_band"]])}

EL = PD de um mês × LGD hipotética × EAD hipotética. EAD aceita proxy de fatura positiva,
fator do limite ou montante fixo, com teto ajustável. O corte e os custos variam na
validação. Nenhum valor é provisão contábil ou perda realizada.
""",
    )
    report(
        "MODEL_MONITORING",
        "Estabilidade e monitoramento",
        f"""
Referência: treino. Coorte comparada: validação rotulada, {monitor["rows"]} clientes.
PSI = soma (q−p) × ln(q/p). Os limites dos bins são os quantis do treino deduplicados,
mais um bin de ausência. Uma pseudocontagem de 0,5 é adicionada a cada bin. JS é o quadrado
da distância Jensen–Shannon com logaritmo natural. KS e Wasserstein usam valores finitos.
Os índices dependem do binning e do tamanho das amostras.

{
            table(
                ["Atributo", "PSI", "JS", "KS", "Wasserstein", "Ausência treino", "Ausência validação"],
                [
                    [
                        r[k]
                        for k in (
                            "feature",
                            "psi",
                            "js",
                            "ks",
                            "wasserstein",
                            "missing_reference",
                            "missing_candidate",
                        )
                    ]
                    for r in monitor["distributions"]
                ],
            )
        }

ROC-AUC da validação rotulada {monitor["performance"]["roc_auc"]:.5f}.
A API e o navegador exercitam cenários de ausência sem rótulo, preservando a distinção entre
drift e desempenho. Cenários disponíveis também incluem aumento de utilização, redução
de pagamentos e mudança de composição. Não há coortes independentes de vários meses.
""",
    )


if __name__ == "__main__":
    main()

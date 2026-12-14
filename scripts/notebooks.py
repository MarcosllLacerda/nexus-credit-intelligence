"""Generate executable notebooks and optionally verify them with the active kernel."""

import argparse
from pathlib import Path

import nbformat as nb
from nbclient import NotebookClient

from nexus.data import ROOT

REPO = Path(__file__).resolve().parents[1]
CURRICULUM = [
    (
        "data_understanding",
        "Entendimento e qualidade",
        "Verifique a origem, o esquema e os códigos registrados. O manifesto identifica Demo ou UCI.",
        """manifest = load_json(ROOT / 'bronze/manifest.json')
display(pd.Series({k: manifest[k] for k in ['dataset','profile','sha256','header_row','rows','monthly_rows']}))
display(pd.DataFrame(load_json(ROOT / 'silver/quality.json')['fields']))""",
    ),
    (
        "exploratory_analysis",
        "Análise exploratória",
        "Use treino para comparar distribuições condicionais. O corte visual por percentis em alguns "
        "gráficos melhora a leitura e não altera os dados analíticos.",
        """import matplotlib.pyplot as plt
from nexus.model import load_inputs
from nexus.data import TARGET
frame, X, parts = load_inputs()
train = X.loc[parts['train']].assign(event=frame[TARGET])
fig, axes = plt.subplots(2, 3, figsize=(13, 7), layout='constrained')
limit = [train.loc[train.event == label,'limit_bal'] for label in [0,1]]
util = [train.loc[train.event == label,'util_latest'].dropna() for label in [0,1]]
axes[0,0].hist(limit, bins=20, label=['Sem evento','Com evento'], density=True)
axes[0,0].set(title='Histograma do limite', xlabel='TWD')
axes[0,0].legend()
axes[0,1].boxplot(limit, tick_labels=['Sem evento','Com evento'], showfliers=False)
axes[0,1].set(title='Limite (extremos ocultos no gráfico)', ylabel='TWD')
axes[0,2].violinplot([u.clip(-.1,1.5) for u in util], showmedians=True)
axes[0,2].set(title='Utilização (recorte visual)', xticks=[1,2], xticklabels=['Sem evento','Com evento'])
for label, values in zip(['Sem evento','Com evento'], util):
    axes[1,0].ecdf(values, label=label)
axes[1,0].set(title='ECDF da utilização', xlim=(-.1,1.5))
axes[1,0].legend()
sample=train.sample(min(len(train),1400),random_state=42)
axes[1,1].scatter(sample.limit_bal,sample.bill_amt1,c=sample.event,s=5,alpha=.5)
axes[1,1].set(title='Limite e fatura de setembro', xlabel='Limite TWD', ylabel='Fatura TWD')
corr = train[['limit_bal','util_latest','bill_sd','pay_half_change','late_months','event']].corr(method='spearman')
image = axes[1,2].imshow(corr, vmin=-1, vmax=1, cmap='coolwarm')
axes[1,2].set_xticks(range(len(corr)),corr.columns,rotation=55,ha='right')
axes[1,2].set_yticks(range(len(corr)),corr.columns)
axes[1,2].set_title('Spearman')
fig.colorbar(image, ax=axes[1,2])
plt.show()""",
    ),
    (
        "applied_statistics",
        "Estatística aplicada",
        "A unidade é o cliente no treinamento, com famílias BH por tipo de hipótese. "
        "Compare efeito, intervalo e relevância financeira.",
        """stats = load_json(ARTIFACTS / 'statistics.json')
display(pd.DataFrame(stats['tests']))
display(pd.DataFrame(stats['delay_tests']))
display(pd.DataFrame(stats['descriptive']))""",
    ),
    (
        "feature_engineering",
        "Engenharia de atributos",
        "A sequência do XLS é revertida para obter a ordem de abril a setembro. "
        "O exemplo é sintético e usa o mesmo código da inferência.",
        """from nexus.data import features, fixture, MONTHS, BILL, PAY, STATUS
input_frame = fixture()
X = features(input_frame.iloc[:3])
display(pd.DataFrame({'month':MONTHS,'statement':BILL,'payment':PAY,'status':STATUS}))
display(X.filter(regex='trend|late|util').T)
manifest = load_json(MODEL_DIR / 'manifest.json')
display(pd.Series(manifest['features'],name='atributos do pipeline final'))""",
    ),
    (
        "baseline_models",
        "Baselines",
        "Compare probabilidades constantes com regressão logística completa financeira e a "
        "reduzida. AUC e AP usam as mesmas observações de validação.",
        """runs = load_json(MODEL_DIR / 'experiments.json')
baselines = [r for r in runs if r['name'].startswith('Dummy') or r['name']=='Logística reduzida'
             or (r['name']=='Regressão logística' and r['group']=='B')]
display(pd.DataFrame([{'name':r['name'], 'cv_auc':r['cv_auc'], **r['validation']} for r in baselines]))
display(load_json(MODEL_DIR / 'validation.json'))""",
    ),
    (
        "advanced_models",
        "Modelos avançados",
        "Explore o orçamento da busca manual, desempenho médio dos folds e custo computacional. "
        "Os mesmos hiperparâmetros são aplicados entre grupos para os modelos primários.",
        """runs = load_json(MODEL_DIR / 'experiments.json')
view = [{'algoritmo':r['name'],'grupo':r['group'],'cv_auc':r['cv_auc'],
         'cv_sd':r['cv_auc_sd'],'val_auc':r['validation']['roc_auc'],'tempo':r['seconds']} for r in runs]
display(pd.DataFrame(view).sort_values('val_auc',ascending=False))
display(load_json(MODEL_DIR / 'manifest.json')['registry'])""",
    ),
    (
        "ablation_studies",
        "Ablação e seleção de atributos",
        "Compare A a D dentro de cada classe de algoritmo. Uma diferença pequena de AUC "
        "não estabelece ganho futuro. A demografia é permitida apenas em A.",
        """runs = load_json(MODEL_DIR / 'experiments.json')
data = pd.DataFrame([{'modelo':r['name'],'grupo':r['group'],'auc':r['validation']['roc_auc'],
                      'ap':r['validation']['ap'],'brier':r['validation']['brier']}
                     for r in runs if r['group'] in ['A','B','C','D']])
display(data.pivot(index='modelo',columns='grupo',values='auc'))
display(data.pivot(index='modelo',columns='grupo',values='brier'))
display(load_json(MODEL_DIR / 'manifest.json')['selection_rule'])
audit = load_json(ARTIFACTS / 'development_audit.json')
display(pd.DataFrame(audit['imbalance']).drop(columns='thresholds'))
display(pd.DataFrame(audit['permutation']['features']).head(10))
display(pd.DataFrame(audit['redundancy']['vif']))""",
    ),
    (
        "evaluation_calibration",
        "Avaliação e calibração",
        "As curvas congeladas do teste são examinadas depois da seleção e não determinam "
        "hiperparâmetros, cortes ou faixas.",
        """import matplotlib.pyplot as plt
model = load_json(MODEL_DIR / 'manifest.json')
test = load_json(MODEL_DIR / 'evaluation.json')
audit = load_json(ARTIFACTS / 'development_audit.json')
display(pd.DataFrame([{'method':r['method'], **r['metrics']} for r in audit['calibration']]))
display(pd.DataFrame(test['intervals'],index=['p2.5','p97.5']))
fig, axes = plt.subplots(1,3,figsize=(12,3),layout='constrained')
for ax,name in zip(axes,['roc','pr','calibration']):
    points = pd.DataFrame(test['curves'][name])
    ax.plot(points.x,points.y)
    if name in ['roc','calibration']:
        ax.plot([0,1],[0,1],'--',color='gray')
    ax.set(title=name, xlim=(0,1), ylim=(0,1))
plt.show()""",
    ),
    (
        "explainability_fairness",
        "Explainability e fairness",
        "O impacto SHAP usa a escala da saída original. A auditoria por grupo usa a coorte "
        "final e não fornece regras de decisão individual.",
        """import matplotlib.pyplot as plt
explanation = load_json(ARTIFACTS / 'explanation.json')
ranking = pd.DataFrame(explanation['importance']).head(10).iloc[::-1]
ranking.plot.barh(x='feature',y='shap',legend=False,title=explanation['scale'])
plt.show()
display(pd.DataFrame(load_json(ARTIFACTS / 'fairness.json')['groups']))""",
    ),
    (
        "simulation_monitoring",
        "Simulação e estabilidade",
        "Altere hipóteses de perda na validação ou simule ausência sem inferir mudança de "
        "desempenho. Nenhuma série representa produção.",
        """from nexus.analytics import policy, monitoring
from nexus.model import load_model, load_inputs
val = pd.read_parquet(ARTIFACTS / 'validation_cohort.parquet')
scenarios = []
for lgd in [.25,.45,.65]:
    result = policy(val,val.pd.to_numpy(),.25,lgd,'limit',.5,50000,1000000,500,5000)
    scenarios.append({k:result[k] for k in ('acceptance','el','observed','cost')} | {'lgd':lgd})
display(pd.DataFrame(scenarios))
frame, _, split = load_inputs()
model, _ = load_model()
moved = monitoring(model,frame.loc[split['train']],val,'missing',.25)
assert moved['performance'] is None
display(pd.DataFrame(moved['distributions']).drop(columns='bins'))""",
    ),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    output = ROOT / "executed_notebooks"
    if args.execute:
        output.mkdir(parents=True, exist_ok=True)
    evidence = [
        "# Execução dos notebooks",
        "",
        f"Perfil: **{load_profile()}**. "
        "As saídas completas são armazenadas em executed_notebooks no runtime.",
        "",
    ]
    for number, (slug, title, description, code) in enumerate(CURRICULUM, 1):
        path = REPO / "notebooks" / f"{number:02d}_{slug}.ipynb"
        notebook = nb.v4.new_notebook(
            cells=[
                nb.v4.new_markdown_cell(f"# {title}\n\n{description}"),
                nb.v4.new_code_cell(
                    "import pandas as pd\nfrom nexus.data import ROOT\n"
                    "from nexus.analytics import ARTIFACTS, load_json\n"
                    "from nexus.model import MODEL_DIR\n"
                    "print(load_json(ROOT / 'bronze/manifest.json')['profile'])"
                ),
                nb.v4.new_code_cell(code),
            ],
            metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
        )
        for cell_index, cell in enumerate(notebook.cells):
            cell.id = f"nexus-{number}-{cell_index}"
        nb.write(notebook, path)
        if args.execute:
            completed = NotebookClient(
                notebook, timeout=120, kernel_name="python3", resources={"metadata": {"path": str(REPO)}}
            ).execute()
            nb.write(completed, output / path.name)
            count = sum(c.cell_type == "code" and c.execution_count is not None for c in completed.cells)
            assert count == 2
            evidence.append(f"- {path.name} · {count} células executadas.")
            print(path.name, "OK", flush=True)
    if args.execute:
        (REPO / "reports/NOTEBOOK_EXECUTION.md").write_text("\n".join(evidence) + "\n", encoding="utf-8")


def load_profile():
    from nexus.analytics import load_json

    path = ROOT / "bronze/manifest.json"
    return load_json(path)["profile"] if path.exists() else "sem artefatos"


if __name__ == "__main__":
    main()

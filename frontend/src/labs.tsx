import { useState, type FormEvent } from "react";
import { DevelopmentDiagnostics } from "./development";
import {
  Activity,
  ChartNoAxesCombined,
  CircleDollarSign,
  FlaskConical,
  Gauge,
  Play,
  Target,
  Users,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  ReferenceLine,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  post,
  type Explanation,
  type Fairness,
  type FinancialDictionary,
  type GlobalExplanation,
  type Measures,
  type Meta,
  type Models,
  type Monitor,
  type PolicyResult,
  type Quality,
  type Scored,
} from "./types";
import {
  axis,
  categoryTick,
  categoryAxisWidth,
  SelectedModel,
  Bars,
  blue,
  calibratorLabel,
  compact,
  Direction,
  feature,
  KPI,
  Legend,
  Lines,
  money,
  monthName,
  n,
  Note,
  Panel,
  pct,
  Status,
  Table,
  teal,
  tooltip,
  useApi,
} from "./ui";

const months = ["Abr", "Mai", "Jun", "Jul", "Ago", "Set"];
type CreditProfile = {
  limit: number;
  bills: number[];
  payments: number[];
  statuses: number[];
};
const profiles: Record<string, CreditProfile> = {
  regular: {
    limit: 180000,
    bills: [42000, 45000, 41000, 39000, 36000, 34000],
    payments: [7200, 8000, 9000, 9000, 9500, 10000],
    statuses: [0, 0, 0, 0, 0, 0],
  },
  pressure: {
    limit: 90000,
    bills: [52000, 59000, 65000, 77000, 85000, 93700],
    payments: [5500, 4200, 3800, 2100, 1600, 800],
    statuses: [0, 0, 1, 1, 2, 2],
  },
  recovery: {
    limit: 130000,
    bills: [96500, 91000, 82400, 75000, 56000, 43600],
    payments: [1100, 3000, 9500, 14000, 22000, 14700],
    statuses: [2, 2, 1, 0, 0, 0],
  },
};
function Contributions({ value }: { value: Explanation }) {
  const displayed = value.contributions.slice(0, 8).map((row) => ({
    name: feature(row.feature),
    delta: row.value,
  }));
  if (value.contributions.length > 8) {
    displayed.push({
      name: "Demais atributos",
      delta: value.contributions
        .slice(8)
        .reduce((sum, row) => sum + row.value, 0),
    });
  }
  let running = value.base;
  const changes = displayed.map((row) => {
    const start = running;
    running += row.delta;
    return {
      ...row,
      start,
      end: running,
      range: [start, running],
      anchor: false,
    };
  });
  const bars = [
    {
      name: "Valor-base",
      start: 0,
      end: value.base,
      range: [0, value.base],
      delta: value.base,
      anchor: true,
    },
    ...changes,
    {
      name: "Saída original",
      start: 0,
      end: value.total,
      range: [0, value.total],
      delta: value.total,
      anchor: true,
    },
  ];
  return (
    <>
      <div className="mini-list compact-list">
        <div>
          <span>Valor-base</span>
          <strong>{n(value.base, 4)}</strong>
        </div>
        <div>
          <span>Saída explicada · {value.scale}</span>
          <strong>{n(value.total, 4)}</strong>
        </div>
      </div>
      <div
        className="chart waterfall"
        role="img"
        aria-label="Decomposição acumulada da previsão"
      >
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={bars}
            layout="vertical"
            margin={{ top: 8, right: 18, bottom: 8 }}
          >
            <CartesianGrid stroke="#282e39" horizontal={false} />
            <XAxis type="number" tick={axis} tickFormatter={(v) => n(v, 2)} />
            <YAxis
              type="category"
              dataKey="name"
              tick={categoryTick}
              width={categoryAxisWidth}
            />
            <ReferenceLine x={0} stroke="#7888a1" strokeDasharray="4 3" />
            <Tooltip
              contentStyle={tooltip}
              formatter={(_range, _name, item) => [
                n(item.payload.delta, 4),
                item.payload.anchor ? "Valor" : "Contribuição",
              ]}
            />
            <Bar dataKey="range" isAnimationActive={false} maxBarSize={20}>
              {bars.map((bar, index) => (
                <Cell
                  key={index}
                  fill={
                    bar.anchor ? "#8391a8" : bar.delta >= 0 ? blue : "#ed8895"
                  }
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      <details className="advanced-options">
        <summary>Valores da decomposição</summary>
        <Table
          heads={["Etapa", "Contribuição", "Acumulado"]}
          rows={bars.map((row) => [
            row.name,
            row.anchor ? "—" : n(row.delta, 4),
            n(row.end, 4),
          ])}
        />
      </details>
      <Note>
        O modelo anterior à calibração é explicado em {value.scale}. Cada barra
        agrega sua contribuição ao valor anterior.
      </Note>
    </>
  );
}
export function Scoring() {
  const [form, setForm] = useState<CreditProfile>(profiles.regular);
  const [scenario, setScenario] = useState("regular");
  const [state, setState] = useState<{
    busy?: boolean;
    error?: string;
    result?: Scored;
  }>({});
  const [dirty, setDirty] = useState(false);
  const update = (
    key: "bills" | "payments" | "statuses",
    index: number,
    value: number,
  ) => {
    setForm((prev) => ({
      ...prev,
      [key]: prev[key].map((v, i) => (i === index ? value : v)),
    }));
    setDirty(true);
  };
  async function submit(e: FormEvent) {
    e.preventDefault();
    setState({ busy: true });
    try {
      setState({ result: await post<Scored>("scoring", form) });
      setDirty(false);
    } catch (error) {
      setState({ error: (error as Error).message });
    }
  }
  return (
    <>
      <div className="lab-grid">
        <Panel
          title="Perfil financeiro"
          subtitle="Valores em TWD · meses em ordem cronológica"
        >
          <form className="form-body" onSubmit={submit}>
            <div className="filters bare">
              <label>
                Cenário sintético
                <select
                  value={scenario}
                  onChange={(e) => {
                    setScenario(e.target.value);
                    setForm(profiles[e.target.value]);
                    setDirty(true);
                  }}
                >
                  <option value="regular">Pagamento regular</option>
                  <option value="pressure">Pressão financeira</option>
                  <option value="recovery">Recuperação</option>
                </select>
              </label>
              <label>
                Limite de crédito (NT$)
                <input
                  type="number"
                  min="1"
                  max="10000000"
                  value={form.limit}
                  onChange={(e) => {
                    setForm({ ...form, limit: Number(e.target.value) });
                    setDirty(true);
                  }}
                  required
                />
              </label>
            </div>
            <Table
              heads={["Mês", "Fatura", "Pagamento", "Status"]}
              rows={months.map((month, i) => [
                month,
                ...(["bills", "payments", "statuses"] as const).map(
                  (key, j) => (
                    <input
                      key={key}
                      aria-label={
                        month + " " + ["fatura", "pagamento", "status"][j]
                      }
                      type="number"
                      required
                      min={
                        key === "bills" ? -1000000 : key === "statuses" ? -2 : 0
                      }
                      max={key === "statuses" ? 9 : 10000000}
                      value={form[key][i]}
                      onChange={(e) => update(key, i, Number(e.target.value))}
                    />
                  ),
                ),
              ])}
            />
            <button
              type="submit"
              className="button primary"
              disabled={state.busy}
            >
              <Play size={15} /> Calcular score
            </button>
          </form>
        </Panel>
        <Panel
          title="Resultado do cenário"
          subtitle="Probabilidade do evento no mês seguinte"
        >
          {state.busy ? (
            <Status />
          ) : state.error ? (
            <Status error={state.error} />
          ) : state.result ? (
            <>
              <div className="score-value">
                <span>Score demonstrativo</span>
                <strong>{n(state.result.score)}</strong>
                <span className="risk-text">
                  Risco {state.result.risk.toLowerCase()}
                </span>
                <div className="score-track">
                  <i
                    style={{
                      left: ((state.result.score - 300) / 550) * 100 + "%",
                    }}
                  />
                </div>
                <div className="score-range">
                  <span>300</span>
                  <span>850</span>
                </div>
              </div>
              <div className="mini-list">
                <div>
                  <span>PD original</span>
                  <strong>{pct(state.result.raw_pd, 2)}</strong>
                </div>
                <div>
                  <span>
                    {state.result.calibrator === "raw"
                      ? "PD final (original)"
                      : "PD calibrada"}
                  </span>
                  <strong>{pct(state.result.pd, 2)}</strong>
                </div>
                <div>
                  <span>Calibrador</span>
                  <strong>{calibratorLabel(state.result.calibrator)}</strong>
                </div>
              </div>
              {dirty && (
                <Note>
                  O perfil foi alterado. Recalcule para atualizar o resultado.
                </Note>
              )}
              {!!state.result.out_of_range.length && (
                <Note>
                  Fora da faixa histórica:{" "}
                  {state.result.out_of_range.map(feature).join(", ")}.
                </Note>
              )}
            </>
          ) : (
            <div className="empty-box">
              <Gauge size={27} />
              Calcule um perfil para visualizar o score.
            </div>
          )}
        </Panel>
      </div>
      {state.result && (
        <Panel
          title="Fatores da previsão"
          subtitle="Explicação aditiva do cenário atual"
        >
          <Contributions value={state.result.explanation} />
        </Panel>
      )}
      <Note>
        Perfis hipotéticos para estudo. A saída não representa aprovação, recusa
        ou score comercial.
      </Note>
    </>
  );
}

const metrics = [
  ["roc_auc", "ROC-AUC"],
  ["ap", "Average Precision"],
  ["pr_auc", "PR-AUC trapezoidal"],
  ["brier", "Brier"],
  ["gini", "Gini"],
  ["ks", "KS"],
  ["accuracy", "Acurácia"],
  ["balanced_accuracy", "Acurácia balanceada"],
  ["precision", "Precisão"],
  ["recall", "Sensibilidade"],
  ["specificity", "Especificidade"],
  ["f1", "F1"],
  ["f2", "F2"],
  ["mcc", "MCC"],
  ["log_loss", "Log loss"],
] as const;
export function ModelLab({ meta }: { meta: Meta }) {
  const ml = useApi<Models>("models");
  const [selection, setSelection] = useState(meta.model.id);
  const [scope, setScope] = useState<
    "train" | "validation" | "calibration" | "test"
  >("test");
  const [group, setGroup] = useState("all");
  const [chart, setChart] = useState("roc");
  const [threshold, setThreshold] = useState(meta.model.threshold);
  const thresholdData = useApi<Measures>(
    "models/threshold?threshold=" + threshold,
  );
  if (!ml.data) return <Status error={ml.error} retry={ml.retry} />;
  const data = ml.data;
  const selected =
    data.experiments.find((r) => r.id === selection) ?? data.experiments[0];
  const isTest = scope === "test";
  const champion = selection === meta.model.id;
  const active = isTest
    ? data.evaluation
    : champion
      ? data.champion_validation
      : { metrics: selected.validation, curves: selected.curves };
  const labels: Record<string, string> = {
    roc: "Curva ROC",
    pr: "Precisão–recall",
    calibration: "Curva de calibração",
    ks: "Curva KS",
    lift: "Lift acumulado",
    gains: "Ganhos acumulados",
    distribution: "Distribuição de probabilidades",
  };
  const c = active.curves;
  const diagnosticScope =
    scope === "train" || scope === "calibration" ? scope : null;
  const ci = isTest
    ? data.evaluation.intervals
    : champion
      ? data.champion_validation.intervals
      : {};
  const confusion = (
    !isTest && champion && thresholdData.data
      ? thresholdData.data
      : active.metrics
  ).confusion;
  const explorer = (
    <Panel
      title="Explorador de avaliação"
      subtitle={
        isTest
          ? `Teste final congelado · ${n(data.evaluation.rows)} clientes`
          : scope === "train"
            ? "Treinamento · validação cruzada estratificada"
            : scope === "calibration"
              ? "Calibração · probabilidades fora dos folds"
              : "Validação · comparação de candidatos"
      }
    >
      <div className="filters">
        <label>
          Experimento
          <select
            value={selection}
            onChange={(e) => {
              setSelection(e.target.value);
              if (e.target.value !== meta.model.id && scope !== "train")
                setScope("validation");
            }}
          >
            {data.experiments.map((r) => (
              <option key={r.id} value={r.id}>
                {r.name} · {r.group}
              </option>
            ))}
          </select>
        </label>
        <label>
          Conjunto
          <select
            value={scope}
            onChange={(e) => setScope(e.target.value as typeof scope)}
          >
            <option value="train">Treinamento · CV</option>
            <option value="validation">Validação</option>
            <option value="calibration" disabled={!champion}>
              Calibração · OOF
            </option>
            <option value="test" disabled={!champion}>
              Teste final
            </option>
          </select>
        </label>
        <label>
          Visualização
          <select value={chart} onChange={(e) => setChart(e.target.value)}>
            {Object.entries(labels).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>
    </Panel>
  );
  if (diagnosticScope) {
    return (
      <>
        {explorer}
        <DevelopmentDiagnostics
          scope={diagnosticScope}
          experiment={selected}
          calibrator={meta.model.calibrator}
        />
      </>
    );
  }
  return (
    <>
      {explorer}
      <div className="metrics three">
        <KPI
          label="ROC-AUC"
          value={n(active.metrics.roc_auc, 4)}
          note={
            ci.roc_auc
              ? "IC 95% " + ci.roc_auc.map((v) => n(v, 4)).join("–")
              : "Estimativa pontual"
          }
          icon={<Gauge size={16} />}
        />
        <KPI
          label="Average Precision"
          value={n(active.metrics.ap, 4)}
          note={
            ci.ap
              ? "IC 95% " + ci.ap.map((v) => n(v, 4)).join("–")
              : "Estimativa pontual"
          }
          icon={<Target size={16} />}
        />
        <KPI
          label="Brier Score"
          value={n(active.metrics.brier, 4)}
          note="Menor é melhor"
          icon={<FlaskConical size={16} />}
        />
      </div>
      <div className="equal-grid">
        <Panel
          title={labels[chart]}
          subtitle={
            isTest
              ? "Teste final · modelo congelado"
              : "Validação · análise exploratória"
          }
        >
          {chart === "distribution" ? (
            <Bars
              data={c.distribution}
              category="bin"
              series={[{ key: "count", name: "Clientes", color: blue }]}
            />
          ) : chart === "lift" || chart === "gains" ? (
            <Lines
              data={c.lift}
              x="fraction"
              series={[{ key: chart, name: labels[chart], color: blue }]}
              yFormat={chart === "lift" ? (v) => n(v, 2) + "×" : pct}
            />
          ) : (
            <Lines
              data={c[chart as "roc" | "pr" | "ks" | "calibration"]}
              x="x"
              series={[{ key: "y", name: labels[chart], color: blue }]}
              unit
              roc={chart === "roc"}
              baseline={chart === "roc" || chart === "calibration"}
            />
          )}
        </Panel>
        <Panel
          title="Matriz de confusão"
          subtitle={
            isTest
              ? "Corte congelado · teste final"
              : "Classificação demonstrativa · validação"
          }
        >
          {!isTest && champion && (
            <label className="range-control">
              Corte de PD <strong>{pct(threshold)}</strong>
              <input
                aria-label="Corte de PD no laboratório"
                type="range"
                min="0"
                max="1"
                step=".01"
                value={threshold}
                onChange={(e) => setThreshold(Number(e.target.value))}
              />
            </label>
          )}
          <div className="confusion">
            <div>
              <span>Verdadeiros negativos</span>
              <strong>{n(confusion.tn)}</strong>
            </div>
            <div>
              <span>Falsos positivos</span>
              <strong>{n(confusion.fp)}</strong>
            </div>
            <div>
              <span>Falsos negativos</span>
              <strong>{n(confusion.fn)}</strong>
            </div>
            <div>
              <span>Verdadeiros positivos</span>
              <strong>{n(confusion.tp)}</strong>
            </div>
          </div>
        </Panel>
      </div>
      <Panel
        title="Comparação e ablação"
        subtitle="Cinco folds no treino para os dados reais · métricas por candidato na validação"
        actions={
          <select
            aria-label="Conjunto de atributos"
            value={group}
            onChange={(e) => setGroup(e.target.value)}
          >
            <option value="all">Todos os conjuntos</option>
            {["A", "B", "C", "D", "small"].map((g) => (
              <option key={g}>{g}</option>
            ))}
          </select>
        }
      >
        <Table
          heads={[
            "Experimento",
            "Grupo",
            "Atributos",
            "AUC CV",
            "AUC validação",
            "AP",
            "Brier",
            "Tempo",
          ]}
          rows={data.experiments
            .filter((r) => group === "all" || r.group === group)
            .map((r) => [
              <button
                className="text-button"
                key={r.id}
                onClick={() => {
                  setSelection(r.id);
                  setScope("validation");
                }}
              >
                {r.name} {r.id === meta.model.id && <SelectedModel />}
              </button>,
              r.group,
              n(r.feature_count),
              n(r.cv_auc, 4),
              n(r.validation.roc_auc, 4),
              n(r.validation.ap, 4),
              n(r.validation.brier, 4),
              n(r.seconds, 1) + " s",
            ])}
        />
        <Note>
          A inclui demografia para comparação científica e é inelegível. B usa
          atributos financeiros originais, C incorpora derivados e D usa somente
          derivados.
        </Note>
      </Panel>
      <div className="equal-grid">
        <Panel
          title="Métricas detalhadas"
          subtitle={isTest ? "Avaliação independente" : "Validação"}
        >
          <Table
            heads={["Métrica", "Valor"]}
            rows={metrics.map(([key, label]) => [
              label,
              n(active.metrics[key], 4),
            ])}
          />
        </Panel>
        <div>
          <Panel
            title="Escolha de calibração"
            subtitle="Predições fora dos folds · conjunto de calibração"
          >
            <Table
              heads={["Método", "Brier", "Log loss"]}
              rows={meta.model.calibration_comparison.map((row) => [
                row.method === meta.model.calibrator ? (
                  <strong key={row.method}>
                    {calibratorLabel(row.method)}
                  </strong>
                ) : (
                  row.method
                ),
                n(row.brier, 5),
                n(row.log_loss, 5),
              ])}
            />
            {isTest && (
              <Note>
                Teste final: ECE original {n(data.evaluation.raw_curves.ece, 4)}{" "}
                · final {n(c.ece, 4)}.
              </Note>
            )}
          </Panel>
          <Panel
            title="Hiperparâmetros"
            subtitle={selected.name + " · grupo " + selected.group}
            className="stack-gap"
          >
            <Table
              heads={["Parâmetro", "Valor"]}
              rows={Object.entries(selected.params).map(([k, v]) => [
                k,
                String(v),
              ])}
            />
          </Panel>
        </div>
      </div>
    </>
  );
}

export function Explainability() {
  const global = useApi<GlobalExplanation>("explainability");
  const fair = useApi<Fairness>("fairness");
  const dictionary = useApi<FinancialDictionary>("dictionary");
  const [attr, setAttr] = useState("sex");
  const [swarm, setSwarm] = useState("");
  const [caseId, setCaseId] = useState("pressure");
  const [state, setState] = useState<{
    busy?: boolean;
    error?: string;
    example?: Scored;
  }>({});
  async function example() {
    setState({ busy: true });
    try {
      setState({ example: await post<Scored>("scoring", profiles[caseId]) });
    } catch (error) {
      setState({ error: (error as Error).message });
    }
  }
  if (!global.data) return <Status error={global.error} retry={global.retry} />;
  const data = global.data;
  const unique = [...new Set(data.beeswarm.map((r) => r.feature))];
  const points = data.beeswarm.filter(
    (r) => r.feature === (swarm || unique[0]),
  );
  return (
    <>
      <div className="equal-grid">
        <Panel
          title="Importância global"
          subtitle={`Média de |SHAP| · ${n(data.rows)} perfis · ${data.scale}`}
        >
          <Bars
            data={data.importance
              .slice(0, 8)
              .map((r) => ({ ...r, label: feature(r.feature) }))}
            category="label"
            series={[{ key: "shap", name: "Média |SHAP|", color: blue }]}
            horizontal
            format={(v) => n(v, 3)}
          />
        </Panel>
        <Panel
          title="Importância por permutação"
          subtitle="Queda de ROC-AUC · validação · três permutações"
        >
          <Bars
            data={data.permutation
              .slice(0, 8)
              .map((r) => ({ ...r, label: feature(r.feature) }))}
            category="label"
            series={[{ key: "mean", name: "Queda de AUC", color: teal }]}
            horizontal
            format={(v) => n(v, 3)}
          />
        </Panel>
      </div>
      <div className="equal-grid">
        <Panel
          title="Distribuição das contribuições"
          subtitle="SHAP por perfil · azul maior percentil do atributo"
          actions={
            <select
              aria-label="Atributo SHAP"
              value={swarm || unique[0]}
              onChange={(e) => setSwarm(e.target.value)}
            >
              {unique.map((k) => (
                <option key={k} value={k}>
                  {feature(k)}
                </option>
              ))}
            </select>
          }
        >
          <div className="chart standard">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 22, left: 8, bottom: 8 }}>
                <CartesianGrid stroke="#282e39" strokeDasharray="4 4" />
                <XAxis
                  type="number"
                  dataKey="contribution"
                  name="Contribuição"
                  tick={axis}
                />
                <YAxis
                  type="number"
                  dataKey="jitter"
                  domain={[-0.65, 0.65]}
                  hide
                />
                <Tooltip
                  contentStyle={tooltip}
                  itemStyle={{ color: "#ebeff8" }}
                  formatter={(v) => n(Number(v), 3)}
                />
                <Scatter data={points} isAnimationActive={false}>
                  {points.map((p, i) => (
                    <Cell
                      key={i}
                      fill={p.percentile > 0.5 ? blue : "#ad7cca"}
                      opacity={0.72}
                    />
                  ))}
                </Scatter>
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </Panel>
        <Panel
          title="Dependência parcial"
          subtitle={
            feature(data.dependence_feature) +
            " · probabilidade original e cinco perfis ICE"
          }
        >
          <Lines
            data={data.dependence}
            x="x"
            xFormat={(v) => n(v, 2)}
            series={[
              ...Array.from({ length: 5 }, (_, i) => ({
                key: "ice" + i,
                name: "Perfil " + (i + 1),
                color: "#42516e",
              })),
              { key: "y", name: "Dependência parcial", color: blue },
            ]}
          />
        </Panel>
      </div>
      <Panel
        title="Explicação individual"
        subtitle="Cenário sintético selecionável"
        actions={
          <div className="row-controls">
            <select
              aria-label="Cenário de explicabilidade"
              value={caseId}
              onChange={(e) => setCaseId(e.target.value)}
            >
              <option value="pressure">Pressão financeira</option>
              <option value="regular">Pagamento regular</option>
              <option value="recovery">Recuperação</option>
            </select>
            <button
              className="button primary"
              onClick={example}
              disabled={state.busy}
            >
              Explicar
            </button>
          </div>
        }
      >
        {state.example ? (
          <Contributions value={state.example.explanation} />
        ) : state.busy || state.error ? (
          <Status error={state.error} />
        ) : (
          <div className="empty-box">
            Selecione um perfil para explicar sua previsão.
          </div>
        )}
      </Panel>
      <Panel
        title="Dicionário de atributos financeiros"
        subtitle="Campos originais usados pela engenharia de atributos"
      >
        {dictionary.data ? (
          <>
            <Table
              heads={[
                "Mês",
                "Fatura (" + dictionary.data.currency + ")",
                "Pagamento (" + dictionary.data.currency + ")",
                "Status",
              ]}
              rows={dictionary.data.monthly_fields.map((row) => [
                monthName(row.month) + " 2005",
                row.statement,
                row.payment,
                row.status,
              ])}
            />
            <Note>
              {dictionary.data.statement} {dictionary.data.payment}{" "}
              {dictionary.data.status}
            </Note>
          </>
        ) : (
          <Status error={dictionary.error} retry={dictionary.retry} />
        )}
      </Panel>
      <Panel
        title="Auditoria de equidade"
        subtitle="Teste final · corte congelado · métricas agregadas"
        actions={
          <select
            aria-label="Atributo demográfico"
            value={attr}
            onChange={(e) => setAttr(e.target.value)}
          >
            {["sex", "age", "education", "marriage"].map((a) => (
              <option key={a} value={a}>
                {feature(a)}
              </option>
            ))}
          </select>
        }
      >
        {fair.data ? (
          <Table
            heads={[
              "Grupo",
              "Clientes",
              "Evento",
              "Seleção",
              "IC seleção",
              "PD média",
              "PD − evento [IC 95%]",
              "TPR",
              "FPR",
              "FNR",
              "Brier",
              "AUC",
            ]}
            rows={fair.data.groups
              .filter((r) => r.attribute === attr)
              .map((r) => [
                r.group,
                n(r.n),
                pct(r.prevalence),
                pct(r.selection),
                r.selection_ci?.map((v) => pct(v)).join("–") ?? "—",
                pct(r.mean_pd),
                r.calibration_ci
                  ? `${n((r.calibration_gap ?? 0) * 100, 2)} p.p. [${r.calibration_ci.map((v) => n(v * 100, 2)).join(" a ")}]`
                  : "—",
                <span
                  key={r.group}
                  title={r.tpr_ci?.map((v) => pct(v)).join(" a ")}
                >
                  {pct(r.tpr)}
                </span>,
                <span
                  key={r.group}
                  title={r.fpr_ci?.map((v) => pct(v)).join(" a ")}
                >
                  {pct(r.fpr)}
                </span>,
                pct(r.fnr),
                n(r.brier, 4),
                n(r.auc, 4),
              ])}
          />
        ) : (
          <Status error={fair.error} retry={fair.retry} />
        )}
        <Note>
          Grupos com menos de 50 clientes ou menos de 10 casos de uma classe têm
          taxas de erro, diagnóstico de calibração e AUC omitidos. IC do viés de
          calibração por bootstrap de clientes.
        </Note>
      </Panel>
    </>
  );
}

const defaults = {
  threshold: 0.25,
  lgd: 0.45,
  ead: "limit",
  factor: 0.5,
  fixed: 50000,
  cap: 1000000,
  fp_cost: 500,
  fn_cost: 5000,
  low_edge: 0.12,
  medium_edge: 0.25,
  high_edge: 0.45,
};
export function PolicyLab() {
  const [form, setForm] = useState(defaults);
  const [state, setState] = useState<{
    busy?: boolean;
    error?: string;
    data?: PolicyResult;
  }>({});
  const [comparison, setComparison] = useState<PolicyResult[]>([]);
  const [dirty, setDirty] = useState(false);
  const [sensitivity, setSensitivity] = useState("lgd");
  const change = (key: keyof typeof defaults, value: string | number) => {
    setForm((p) => ({ ...p, [key]: value }));
    setDirty(true);
  };
  async function run(e: FormEvent) {
    e.preventDefault();
    setState({ busy: true });
    try {
      setState({ data: await post<PolicyResult>("policy", form) });
      setDirty(false);
    } catch (error) {
      setState({ error: (error as Error).message });
    }
  }
  const result = state.data;
  return (
    <>
      <Panel
        title="Parâmetros do cenário"
        subtitle="Validação histórica · políticas hipotéticas"
      >
        <form className="form-body" onSubmit={run}>
          <div className="filters bare policy-controls">
            {(["threshold", "lgd", "factor"] as const).map((key, i) => (
              <label className="range-control" key={key}>
                {["Corte de PD", "LGD hipotética", "Fator de exposição"][i]}{" "}
                <strong>{pct(form[key], 0)}</strong>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step=".01"
                  aria-label={
                    ["Corte de PD", "LGD hipotética", "Fator de exposição"][i]
                  }
                  value={form[key]}
                  onChange={(e) => change(key, Number(e.target.value))}
                  disabled={key === "factor" && form.ead === "fixed"}
                />
              </label>
            ))}
            <label>
              Método de EAD
              <select
                value={form.ead}
                onChange={(e) => change("ead", e.target.value)}
              >
                <option value="limit">Percentual do limite</option>
                <option value="bill">Proxy da fatura positiva</option>
                <option value="fixed">Valor fixo</option>
              </select>
            </label>
            {(["cap", "fixed", "fp_cost", "fn_cost"] as const).map((key, i) => (
              <label key={key}>
                {
                  [
                    "Teto de EAD (NT$)",
                    "EAD fixa (NT$)",
                    "Custo de FP (NT$)",
                    "Custo de FN (NT$)",
                  ][i]
                }
                <input
                  type="number"
                  min="0"
                  max="10000000"
                  value={form[key]}
                  onChange={(e) => change(key, Number(e.target.value))}
                  disabled={key === "fixed" && form.ead !== "fixed"}
                />
              </label>
            ))}
          </div>
          <details className="advanced-options">
            <summary>Limites das faixas de risco</summary>
            <div className="filters bare">
              {(["low_edge", "medium_edge", "high_edge"] as const).map(
                (key, i) => (
                  <label key={key}>
                    {
                      [
                        "Baixo / moderado (%)",
                        "Moderado / alto (%)",
                        "Alto / muito alto (%)",
                      ][i]
                    }
                    <input
                      type="number"
                      min="1"
                      max="99"
                      step="1"
                      value={Math.round(form[key] * 100)}
                      onChange={(e) =>
                        change(key, Number(e.target.value) / 100)
                      }
                      required
                    />
                  </label>
                ),
              )}
            </div>
          </details>
          <button
            className="button primary"
            type="submit"
            disabled={state.busy}
          >
            <Play size={15} /> Simular política
          </button>
        </form>
      </Panel>
      {state.busy ? (
        <Status />
      ) : state.error ? (
        <Status error={state.error} />
      ) : result ? (
        <>
          {dirty && (
            <Note>
              Parâmetros alterados. Execute uma nova simulação para atualizar os
              resultados.
            </Note>
          )}
          <div className="metrics four">
            <KPI
              label="Aceitação simulada"
              value={pct(result.acceptance)}
              note={n(result.accepted) + " perfis na base de validação"}
              icon={<Users size={15} />}
            />
            <KPI
              label="Rejeição simulada"
              value={pct(result.rejection)}
              note="Acima ou no corte de PD"
              icon={<Activity size={15} />}
            />
            <KPI
              label="Evento entre aceitos"
              value={pct(result.observed)}
              note={"PD média " + pct(result.pd)}
              icon={<Target size={15} />}
            />
            <KPI
              label="Perda esperada simulada"
              value={money(result.el)}
              note={"Média " + money(result.mean_el)}
              icon={<CircleDollarSign size={15} />}
            />
          </div>
          <div className="equal-grid">
            <Panel
              title="Trade-off do corte"
              subtitle="Aceitação simulada e evento histórico entre aceitos"
            >
              <Lines
                data={result.tradeoff}
                x="threshold"
                unit
                series={[
                  { key: "acceptance", name: "Aceitação", color: blue },
                  { key: "observed", name: "Evento observado", color: teal },
                ]}
              />
              <div className="panel-foot">
                <Legend
                  items={[
                    [blue, "Aceitação"],
                    [teal, "Evento observado"],
                  ]}
                />
              </div>
            </Panel>
            <Panel
              title="Sensibilidade da perda"
              subtitle="Perda esperada em TWD no mesmo corte de decisão"
              actions={
                <select
                  aria-label="Variável de sensibilidade"
                  value={sensitivity}
                  onChange={(e) => setSensitivity(e.target.value)}
                >
                  <option value="lgd">LGD</option>
                  <option value="ead">Multiplicador de EAD</option>
                </select>
              }
            >
              {sensitivity === "lgd" ? (
                <Lines
                  data={result.sensitivity}
                  x="lgd"
                  yFormat={compact}
                  series={[{ key: "el", name: "Perda esperada", color: teal }]}
                />
              ) : (
                <Lines
                  data={result.ead_sensitivity}
                  x="multiplier"
                  xFormat={(v) => n(v, 1) + "×"}
                  yFormat={compact}
                  series={[{ key: "el", name: "Perda esperada", color: teal }]}
                />
              )}
            </Panel>
          </div>
          <div className="equal-grid">
            <Panel
              title="Perda por faixa de risco"
              subtitle="Perfis selecionados pela política hipotética"
            >
              <Bars
                data={result.by_band}
                category="band"
                series={[{ key: "el", name: "Perda esperada", color: blue }]}
              />
            </Panel>
            <Panel
              title="Comparação de cenários"
              subtitle="Cenários fixados nesta sessão"
              actions={
                <button
                  className="button"
                  disabled={comparison.length >= 5}
                  onClick={() => setComparison([...comparison, result])}
                >
                  Fixar cenário
                </button>
              }
            >
              <Table
                heads={["Cenário", "Aceitação", "Perda", "Custo", "FP / FN"]}
                rows={[result, ...comparison].map((r, i) => [
                  i === 0 ? "Atual" : `Cenário ${i}`,
                  pct(r.acceptance),
                  money(r.el),
                  money(r.cost),
                  n(r.fp) + " / " + n(r.fn),
                ])}
              />
              {comparison.length > 0 && (
                <div className="panel-foot">
                  <button
                    className="text-button"
                    onClick={() => setComparison([])}
                  >
                    Limpar cenários fixados
                  </button>
                </div>
              )}
            </Panel>
          </div>
        </>
      ) : (
        <div className="empty-box">
          <FlaskConical size={24} />
          Execute a simulação para calcular aceitação, custo e perda esperada.
        </div>
      )}
      <Note>
        EL = PD × LGD × EAD. Limite e fatura são proxies de exposição. Nenhum
        resultado constitui perda observada ou provisão contábil.
      </Note>
    </>
  );
}

export function Monitoring() {
  const [scenario, setScenario] = useState("observed");
  const [intensity, setIntensity] = useState(0.25);
  const [applied, setApplied] = useState("scenario=observed");
  const [field, setField] = useState("score");
  const [qualityPage, setQualityPage] = useState(0);
  const monitor = useApi<Monitor>("monitoring?" + applied);
  const quality = useApi<Quality>("quality");
  const result = monitor.data;
  const chosen = result?.distributions.find((r) => r.feature === field);
  return (
    <>
      <Panel
        title="Cenário de estabilidade"
        subtitle="Distribuição de referência no treino · comparação na validação"
      >
        <form
          className="filters"
          onSubmit={(e) => {
            e.preventDefault();
            setApplied(`scenario=${scenario}&intensity=${intensity}`);
          }}
        >
          <label>
            Cenário
            <select
              value={scenario}
              onChange={(e) => setScenario(e.target.value)}
            >
              <option value="observed">Comparação observada</option>
              <option value="utilization">Aumento de utilização</option>
              <option value="payments">Redução de pagamentos</option>
              <option value="missing">Ausência em pagamentos</option>
              <option value="composition">Mudança de composição</option>
            </select>
          </label>
          <label className="range-control">
            Intensidade <strong>{pct(intensity, 0)}</strong>
            <input
              type="range"
              min="0"
              max=".85"
              step=".05"
              value={intensity}
              disabled={scenario === "observed"}
              aria-label="Intensidade da perturbação"
              onChange={(e) => setIntensity(Number(e.target.value))}
            />
          </label>
          <button className="button primary" type="submit">
            <Play size={15} /> Executar cenário
          </button>
        </form>
      </Panel>
      {result && chosen ? (
        <>
          <div className="metrics three">
            <KPI
              label="PSI · score"
              value={n(result.distributions[0].psi, 4)}
              note="Bins da distribuição de treino"
              icon={<Gauge size={15} />}
            />
            <KPI
              label="Coorte comparada"
              value={n(result.rows)}
              note={
                result.labeled
                  ? "Validação observada"
                  : "Cenário sintético sem rótulos"
              }
              icon={<Users size={15} />}
            />
            <KPI
              label="ROC-AUC da coorte"
              value={n(result.performance?.roc_auc, 4)}
              note={
                result.labeled
                  ? "Rótulos históricos disponíveis"
                  : "Indisponível sem rótulos válidos"
              }
              icon={<ChartNoAxesCombined size={15} />}
            />
          </div>
          <div className="equal-grid">
            <Panel
              title="Distribuição de referência"
              subtitle="Participação por bin, incluindo ausências"
              actions={
                <select
                  aria-label="Atributo monitorado"
                  value={field}
                  onChange={(e) => setField(e.target.value)}
                >
                  {result.distributions.map((r) => (
                    <option value={r.feature} key={r.feature}>
                      {feature(r.feature)}
                    </option>
                  ))}
                </select>
              }
            >
              <Bars
                data={chosen.bins}
                category="bin"
                series={[
                  { key: "reference", name: "Treino", color: blue },
                  { key: "candidate", name: "Coorte comparada", color: teal },
                ]}
                format={pct}
              />
              <div className="panel-foot">
                <Legend
                  items={[
                    [blue, "Treino"],
                    [teal, "Coorte comparada"],
                  ]}
                />
              </div>
            </Panel>
            <Panel
              title="Estabilidade por atributo"
              subtitle="PSI, Jensen–Shannon e KS de duas amostras"
            >
              <Table
                heads={["Atributo", "PSI", "JS", "KS", "Ausência Δ"]}
                rows={result.distributions.map((r) => [
                  <button
                    className="text-button"
                    key={r.feature}
                    onClick={() => setField(r.feature)}
                  >
                    {feature(r.feature)}
                  </button>,
                  n(r.psi, 4),
                  n(r.js, 4),
                  n(r.ks, 4),
                  <Direction
                    key={r.feature}
                    value={r.missing_candidate - r.missing_reference}
                  />,
                ])}
              />
            </Panel>
          </div>
          <Panel
            title="Composição do status de setembro"
            subtitle="Frequência dos códigos de origem · treino e coorte comparada"
          >
            <Bars
              data={result.categories}
              category="code"
              series={[
                { key: "reference", name: "Treino", color: blue },
                { key: "candidate", name: "Coorte comparada", color: teal },
              ]}
              format={pct}
            />
            <div className="panel-foot">
              <Legend
                items={[
                  [blue, "Treino"],
                  [teal, "Coorte comparada"],
                ]}
              />
            </div>
          </Panel>
        </>
      ) : (
        <Status error={monitor.error} retry={monitor.retry} />
      )}
      <Panel
        title="Qualidade dos dados"
        subtitle="Perfil completo das colunas da base de origem"
      >
        {quality.data ? (
          <>
            <Table
              heads={[
                "Campo",
                "Ausentes",
                "Distintos",
                "Mínimo",
                "Máximo",
                "Negativos",
                "Zeros",
              ]}
              rows={quality.data.fields
                .slice(qualityPage * 8, qualityPage * 8 + 8)
                .map((r) => [
                  r.field,
                  n(r.missing),
                  n(r.distinct),
                  n(r.min),
                  n(r.max),
                  n(r.negative),
                  n(r.zero),
                ])}
            />
            <div className="pagination">
              <button
                className="button"
                disabled={!qualityPage}
                onClick={() => setQualityPage((v) => v - 1)}
              >
                Anterior
              </button>
              <span>Página {qualityPage + 1}</span>
              <button
                className="button"
                disabled={(qualityPage + 1) * 8 >= quality.data.fields.length}
                onClick={() => setQualityPage((v) => v + 1)}
              >
                Próxima
              </button>
            </div>
          </>
        ) : (
          <Status error={quality.error} />
        )}
      </Panel>
      <Note>
        Os meses de 2005 descrevem comportamento financeiro de uma única coorte.
        As perturbações são simulações sem rótulos e não medem desempenho em
        produção.
      </Note>
    </>
  );
}

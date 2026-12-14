import { useState } from "react";
import {
  Activity,
  ArrowUpRight,
  ChartNoAxesCombined,
  CreditCard,
  Database,
  Download,
  Gauge,
  Target,
  Users,
} from "lucide-react";
import type { Meta, Models, Monitor, Monthly, Risk, Summary } from "./types";
import {
  adjustedP,
  SelectedModel,
  Bars,
  blue,
  compact,
  Donut,
  feature,
  Heatmap,
  KPI,
  Legend,
  Lines,
  money,
  monthName,
  n,
  Note,
  palette,
  Panel,
  pct,
  Status,
  Table,
  teal,
  Trend,
  useApi,
} from "./ui";

export const monthlyRows = (rows: Monthly[]) =>
  rows.map((row) => [
    monthName(row.month) + " 2005",
    n(row.clients),
    money(row.bills),
    money(row.payments),
    pct(row.delay_rate),
    pct(row.mean_utilization),
  ]);
const monthlyHeads = [
  "Mês",
  "Clientes",
  "Faturas (TWD)",
  "Pagamentos (TWD)",
  "Em atraso",
  "Utilização aprox.",
];
const counts = [{ key: "count", name: "Clientes", color: blue }] as const;

function ModelRows({ data, selected }: { data: Models; selected: string }) {
  const leaders = [...data.experiments]
    .filter((r) => r.eligible && "BCD".includes(r.group))
    .sort((a, b) => b.validation.roc_auc - a.validation.roc_auc)
    .slice(0, 5);
  const champion = data.experiments.find((row) => row.id === selected);
  if (champion && !leaders.some((row) => row.id === selected))
    leaders.push(champion);
  return (
    <Table
      heads={["Modelo", "Conjunto", "ROC-AUC", "AP", "Brier"]}
      rows={leaders.map((r) => [
        <span key={r.id}>
          {r.name} {r.id === selected && <SelectedModel />}
        </span>,
        r.group,
        n(r.validation.roc_auc, 4),
        n(r.validation.ap, 4),
        n(r.validation.brier, 4),
      ])}
    />
  );
}
export function Executive({ data, meta }: { data: Summary; meta: Meta }) {
  const [series, setSeries] = useState<"all" | "bills" | "payments">("all");
  const [period, setPeriod] = useState("full");
  const ml = useApi<Models>("models");
  const drift = useApi<Monitor>("monitoring");
  const stats = useApi<Risk>("risk");
  const visible = period === "full" ? data.monthly : data.monthly.slice(3);
  return (
    <>
      <div className="page-head executive-head">
        <div>
          <div className="eyebrow">
            <span /> PORTFÓLIO DE CRÉDITO
          </div>
          <h1>Visão executiva</h1>
          <p>Desempenho histórico da carteira e do modelo de risco.</p>
        </div>
        <div className="period-control">
          <label htmlFor="executive-period">Janela financeira</label>
          <select
            id="executive-period"
            value={period}
            onChange={(e) => setPeriod(e.target.value)}
          >
            <option value="full">Abr – Set 2005</option>
            <option value="recent">Jul – Set 2005</option>
          </select>
        </div>
      </div>
      <div className="metrics five">
        <KPI
          label="Clientes analisados"
          value={n(data.clients)}
          note="Base histórica · Taiwan"
          icon={<Users size={15} />}
        />
        <KPI
          label="Limite total"
          value={"NT$ " + compact(data.total_limit)}
          note="Soma dos limites por cliente"
          icon={<CreditCard size={15} />}
        />
        <KPI
          label="Inadimplência observada"
          value={pct(data.observed_rate, 2)}
          note="Evento no mês seguinte"
          icon={<Activity size={15} />}
          color="#f0b76e"
        />
        <KPI
          label="PD média estimada"
          value={pct(data.mean_pd, 2)}
          note="Coorte de validação"
          icon={<Target size={15} />}
          color="#60cbb9"
        />
        <KPI
          label="ROC-AUC"
          value={n(data.auc, 4)}
          note="Teste final independente"
          icon={<Gauge size={15} />}
        />
      </div>
      <div className="dashboard-top">
        <Panel
          title="Comportamento financeiro mensal"
          subtitle="Volume observado de faturas e pagamentos · TWD"
          actions={
            <div className="segmented" aria-label="Séries financeiras">
              {(
                [
                  ["all", "Ambos"],
                  ["bills", "Faturas"],
                  ["payments", "Pagamentos"],
                ] as const
              ).map(([key, label]) => (
                <button
                  key={key}
                  aria-pressed={series === key}
                  onClick={() => setSeries(key)}
                >
                  {label}
                </button>
              ))}
            </div>
          }
        >
          <Trend data={visible} series={series} />
          <div className="panel-foot">
            <Legend
              items={[
                [blue, "Faturas"],
                [teal, "Pagamentos"],
              ]}
            />
            <span>Valores agregados em NT$</span>
          </div>
        </Panel>
        <Panel
          title="Distribuição de risco"
          subtitle="Probabilidade estimada · validação"
          className="distribution-panel"
          actions={
            <a
              href="#risco"
              className="icon-button"
              aria-label="Abrir inteligência de risco"
            >
              <ArrowUpRight size={17} />
            </a>
          }
        >
          <Donut data={data.segments} />
          <div className="panel-foot">
            <span>Faixas de PD</span>
            <span>
              {n(data.segments.reduce((a, r) => a + r.clients, 0))} perfis
            </span>
          </div>
        </Panel>
      </div>
      <div className="dashboard-bottom">
        <Panel
          title="Status de pagamento por mês"
          subtitle="Participação de cada código na base histórica"
        >
          <Heatmap
            rows={data.heatmap.filter((r) =>
              visible.some((m) => m.month === r.month),
            )}
          />
        </Panel>
        <Panel
          title="Comparação de modelos"
          subtitle="Melhores experimentos financeiros · validação"
          actions={
            <a
              href="#modelos"
              className="icon-button"
              aria-label="Abrir laboratório de modelos"
            >
              <ArrowUpRight size={17} />
            </a>
          }
        >
          {ml.data ? (
            <ModelRows data={ml.data} selected={meta.model.id} />
          ) : (
            <Status error={ml.error} retry={ml.retry} />
          )}
        </Panel>
      </div>
      <div className="equal-grid">
        <Panel
          title="Discriminação no teste final"
          subtitle={
            meta.model.name + " · " + n(ml.data?.evaluation.rows) + " clientes"
          }
        >
          {ml.data ? (
            <Lines
              data={ml.data.evaluation.curves.roc}
              x="x"
              series={[{ key: "y", name: "Sensibilidade", color: blue }]}
              unit
              baseline
              roc
            />
          ) : (
            <Status error={ml.error} retry={ml.retry} />
          )}
        </Panel>
        <Panel
          title="Concentração de limites"
          subtitle="Montante por faixa estimada · validação"
        >
          <Bars
            data={data.segments}
            category="band"
            series={[{ key: "exposure", name: "Limite em TWD", color: blue }]}
          />
        </Panel>
      </div>
      <div className="equal-grid">
        <Panel
          title="Principais associações"
          subtitle="Treinamento · efeito rank-biserial"
        >
          {stats.data ? (
            <Table
              heads={["Atributo", "Efeito", "p ajustado"]}
              rows={[...stats.data.statistics.tests]
                .sort(
                  (a, b) =>
                    Math.abs(b.rank_biserial) - Math.abs(a.rank_biserial),
                )
                .slice(0, 4)
                .map((r) => [
                  feature(r.feature),
                  n(r.rank_biserial, 3),
                  adjustedP(r.q),
                ])}
            />
          ) : (
            <Status error={stats.error} />
          )}
        </Panel>
        <Panel
          title="Estabilidade e perda simulada"
          subtitle="Comparação de conjuntos · sem histórico de produção"
        >
          {drift.data ? (
            <div className="mini-list">
              <div>
                <span>PSI de score · treino × validação</span>
                <strong>{n(drift.data.distributions[0].psi, 4)}</strong>
              </div>
              <div>
                <span>Perda esperada · política hipotética</span>
                <strong>{money(data.simulation_el)}</strong>
              </div>
            </div>
          ) : (
            <Status error={drift.error} />
          )}
          <Note>
            Perda simulada com corte de PD de 25%, LGD de 45% e EAD de 50% do
            limite.
          </Note>
        </Panel>
      </div>
    </>
  );
}

export function Portfolio({ data }: { data: Summary }) {
  const [month, setMonth] = useState("");
  const [band, setBand] = useState("");
  const [sort, setSort] = useState("month");
  const [page, setPage] = useState(1);
  const [metric, setMetric] = useState("limit");
  const query = new URLSearchParams({
    page: String(page),
    size: "3",
    sort,
    direction: sort === "month" ? "asc" : "desc",
  });
  if (month) query.set("month", month);
  if (band) query.set("band", band);
  const download = new URLSearchParams(query);
  download.delete("page");
  download.delete("size");
  download.set("download", "true");
  const filtered = useApi<{ items: Monthly[]; total: number; scope: string }>(
    "portfolio?" + query,
  );
  return (
    <>
      <div className="metrics three">
        <KPI
          label="Limite médio"
          value={money(data.average_limit)}
          note="Por cliente · base histórica"
          icon={<CreditCard size={15} />}
        />
        <KPI
          label="Limite mediano"
          value={money(data.median_limit)}
          note="Percentil 50 · base histórica"
          icon={<Database size={15} />}
        />
        <KPI
          label="Utilização aproximada"
          value={pct(data.monthly.at(-1)?.mean_utilization)}
          note="Fatura dividida pelo limite · setembro"
          icon={<ChartNoAxesCombined size={15} />}
        />
      </div>
      <div className="equal-grid">
        <Panel
          title="Distribuição financeira"
          subtitle="Clientes por faixa · amostra histórica"
          actions={
            <select
              aria-label="Variável financeira"
              value={metric}
              onChange={(e) => setMetric(e.target.value)}
            >
              <option value="limit">Limite de crédito</option>
              <option value="bills">Fatura de setembro</option>
              <option value="payments">Pagamento de setembro</option>
              <option value="utilization">Utilização</option>
            </select>
          }
        >
          <Bars
            data={data.histograms[metric]}
            category="bin"
            series={[...counts]}
          />
        </Panel>
        <Panel
          title="Concentração por faixa de risco"
          subtitle="Limites atribuídos a clientes da validação"
        >
          <Bars
            data={data.segments}
            category="band"
            series={[{ key: "exposure", name: "Limite em NT$", color: teal }]}
          />
        </Panel>
      </div>
      <Panel
        title="Comportamento mensal"
        subtitle={
          filtered.data?.scope ?? "Agregações sem identificação individual"
        }
        actions={
          <a className="button" href={"/api/portfolio?" + download}>
            <Download size={15} /> Exportar recorte
          </a>
        }
      >
        <div className="filters">
          <label>
            Mês
            <select
              value={month}
              onChange={(e) => {
                setMonth(e.target.value);
                setPage(1);
              }}
            >
              <option value="">Todos</option>
              {data.monthly.map((r) => (
                <option key={r.month} value={r.month}>
                  {monthName(r.month)} 2005
                </option>
              ))}
            </select>
          </label>
          <label>
            Risco estimado
            <select
              value={band}
              onChange={(e) => {
                setBand(e.target.value);
                setPage(1);
              }}
            >
              <option value="">Base completa</option>
              {data.segments.map((r) => (
                <option key={r.band}>{r.band}</option>
              ))}
            </select>
          </label>
          <label>
            Ordenar por
            <select
              value={sort}
              onChange={(e) => {
                setSort(e.target.value);
                setPage(1);
              }}
            >
              <option value="month">Mês</option>
              <option value="bills">Faturas</option>
              <option value="payments">Pagamentos</option>
              <option value="delay_rate">Atrasos</option>
            </select>
          </label>
        </div>
        {filtered.data ? (
          <>
            <Table
              heads={monthlyHeads}
              rows={monthlyRows(filtered.data.items)}
            />
            <div className="pagination">
              <span>{n(filtered.data.total)} registros agregados</span>
              <button
                className="button"
                disabled={page === 1}
                onClick={() => setPage(page - 1)}
              >
                Anterior
              </button>
              <span>Página {page}</span>
              <button
                className="button"
                disabled={page * 3 >= filtered.data.total}
                onClick={() => setPage(page + 1)}
              >
                Próxima
              </button>
            </div>
          </>
        ) : (
          <Status error={filtered.error} retry={filtered.retry} />
        )}
      </Panel>
    </>
  );
}
export function RiskIntelligence({ data }: { data: Summary }) {
  const risk = useApi<Risk>("risk");
  const [relationship, setRelationship] = useState<"utilization" | "delay">(
    "utilization",
  );
  const cohorts = risk.data?.relationships?.[relationship];
  const bands = data.segments.map((row) => row.band);
  return (
    <>
      <div className="equal-grid">
        <Panel
          title="Distribuição de probabilidades"
          subtitle="PD de um mês · validação"
        >
          <Bars
            angledBins
            data={data.histograms.pd}
            category="bin"
            series={[...counts]}
          />
        </Panel>
        <Panel
          title="Distribuição do score"
          subtitle="Escala didática de 300 a 850 · validação"
        >
          <Bars
            angledBins
            data={data.histograms.score}
            category="bin"
            series={[{ key: "count", name: "Clientes", color: teal }]}
          />
        </Panel>
      </div>
      <Panel
        title="Segmentos de risco"
        subtitle="Frequência observada com intervalo de Wilson de 95%"
      >
        <Table
          heads={[
            "Faixa",
            "Clientes",
            "PD média",
            "Evento observado",
            "IC 95%",
            "Limite total",
          ]}
          rows={data.segments.map((r, i) => [
            <span className="inline-dot" key={r.band}>
              <i style={{ background: palette[i] }} />
              {r.band}
            </span>,
            n(r.clients),
            pct(r.pd),
            pct(r.observed),
            r.ci?.map((v) => pct(v)).join(" – ") ?? "—",
            money(r.exposure),
          ])}
        />
      </Panel>
      {cohorts && (
        <Panel
          title="Comportamento e risco na validação"
          subtitle="Clientes por faixa de PD e frequência observada"
          actions={
            <select
              aria-label="Comportamento"
              value={relationship}
              onChange={(e) =>
                setRelationship(e.target.value as typeof relationship)
              }
            >
              <option value="utilization">
                Utilização aproximada em setembro
              </option>
              <option value="delay">Meses com atraso</option>
            </select>
          }
        >
          {
            <Table
              heads={[
                "Grupo",
                "Clientes",
                "PD média",
                "Evento observado [IC 95%]",
                ...bands,
              ]}
              rows={cohorts.map((row) => [
                row.label,
                n(row.clients),
                pct(row.pd),
                row.ci
                  ? pct(row.observed) +
                    " [" +
                    row.ci.map((v) => pct(v)).join(" a ") +
                    "]"
                  : "—",
                ...bands.map((band) => n(row.bands[band])),
              ])}
            />
          }
          <Note>
            O denominador de cada linha é a contagem de clientes no grupo. Os
            intervalos de Wilson descrevem a taxa observada.
          </Note>
        </Panel>
      )}
      <Panel
        title="Associações com o evento"
        subtitle="Mann–Whitney por cliente · ajuste Benjamini–Hochberg"
      >
        {risk.data ? (
          <Table
            heads={[
              "Atributo",
              "Mediana evento",
              "Mediana controle",
              "Efeito",
              "p ajustado",
              "IC diferença",
            ]}
            rows={risk.data.statistics.tests.map((r) => [
              feature(r.feature),
              n(r.event_median, 2),
              n(r.control_median, 2),
              n(r.rank_biserial, 3),
              adjustedP(r.q),
              r.ci.map((v) => n(v, 2)).join(" a "),
            ])}
          />
        ) : (
          <Status error={risk.error} retry={risk.retry} />
        )}
        <Note>
          Um efeito positivo indica valores geralmente maiores no grupo com
          evento. Associação estatística não implica causalidade.
        </Note>
      </Panel>
    </>
  );
}

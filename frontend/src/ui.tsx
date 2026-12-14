import { useEffect, useState, type ReactNode } from "react";
import { AlertCircle, ArrowDownRight, ArrowUpRight, Info } from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ReferenceLine,
  ResponsiveContainer,
  Text,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api, type HeatCell, type Monthly, type Segment } from "./types";

export const blue = "#6186ff";
export const teal = "#42bfb0";
export const palette = ["#567cff", "#36b9ad", "#efb762", "#e97b83"];
export const axis = {
  fontSize: 11,
  fill: "#aeb9cd",
  fontFamily: "IBM Plex Mono, monospace",
};
export const categoryAxisWidth = 156;
export function categoryTick({
  x,
  y,
  payload,
}: {
  x?: number;
  y?: number;
  payload?: { value: string };
}) {
  return (
    <Text
      x={x}
      y={y}
      width={categoryAxisWidth - 16}
      textAnchor="end"
      verticalAnchor="middle"
      style={axis}
    >
      {payload?.value}
    </Text>
  );
}

function columnTick({
  x,
  y,
  payload,
}: {
  x?: number;
  y?: number;
  payload?: { value: string };
}) {
  return (
    <Text
      x={x}
      y={y}
      width={54}
      textAnchor="middle"
      verticalAnchor="start"
      style={axis}
    >
      {payload?.value}
    </Text>
  );
}

export function adjustedP(value: number) {
  return value === 0 ? (
    <span title="Valor abaixo da faixa representável no cálculo">
      Underflow numérico
    </span>
  ) : (
    value.toExponential(2).replace(".", ",")
  );
}

export function SelectedModel() {
  return <span className="selected-model">Selecionado</span>;
}

const grid = "#282e39";
export const n = (value: number | null | undefined, digits = 0) =>
  value == null
    ? "—"
    : new Intl.NumberFormat("pt-BR", {
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
      }).format(value);
export const pct = (value: number | null | undefined, digits = 1) =>
  value == null ? "—" : n(value * 100, digits) + "%";
export const money = (value: number | null | undefined) =>
  value == null ? "—" : "NT$ " + n(value);
export const compact = (v: number) =>
  Math.abs(v) >= 1e9
    ? n(v / 1e9, 1) + " bi"
    : Math.abs(v) >= 1e6
      ? n(v / 1e6, Number.isInteger(v / 1e6) ? 0 : 1) + " mi"
      : Math.abs(v) >= 1e3
        ? n(v / 1e3) + " mil"
        : n(v);
export const monthName = (month: string) =>
  ({
    "04": "Abr",
    "05": "Mai",
    "06": "Jun",
    "07": "Jul",
    "08": "Ago",
    "09": "Set",
  })[month.slice(-2)] ?? month;
export const feature = (value: string) =>
  ({
    pay_0: "Status de setembro",
    pay_2: "Status de agosto",
    pay_3: "Status de julho",
    pay_4: "Status de junho",
    pay_5: "Status de maio",
    pay_6: "Status de abril",
    limit_bal: "Limite de crédito",
    util_latest: "Utilização recente",
    bill_sd: "Volatilidade das faturas",
    pay_half_change: "Variação dos pagamentos",
    late_months: "Meses em atraso",
    late_latest: "Atraso recente",
    bill_amt1: "Fatura de setembro",
    pay_amt1: "Pagamento de setembro",
    score: "Score demonstrativo",
    util_mean: "Utilização média",
    late_fraction: "Frequência de atrasos",
    late_run_max: "Maior sequência",
    late_run_latest: "Sequência recente",
    late_max: "Maior atraso",
    late_recoveries: "Recuperações",
    late_transitions: "Mudanças de atraso",
    late_change: "Variação de atraso",
    months_since_late: "Meses desde o atraso",
    bill_recent_change: "Fatura: variação recente",
    bill_half_change: "Fatura: variação trimestral",
    pay_bill_proxy: "Razão pagto./fatura",
    bill_trend: "Tendência da fatura",
    pay_trend: "Tendência do pagamento",
    util_trend: "Tendência de utilização",
    education: "Escolaridade",
    sex: "Sexo",
    age: "Faixa etária",
    marriage: "Estado civil",
  })[value] ?? value.replaceAll("_", " ");

export const calibratorLabel = (method: string) =>
  ({ raw: "Original", sigmoid: "Sigmoide", isotonic: "Isotônica" })[method] ??
  method;

export function useApi<T>(path: string) {
  const [state, set] = useState<{ data?: T; error?: string; path?: string }>(
    {},
  );
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    api<T>(path, { signal: controller.signal })
      .then((data) => set({ path, data }))
      .catch((error) => {
        if (error.name !== "AbortError") set({ path, error: error.message });
      });
    return () => controller.abort();
  }, [path, retry]);
  return {
    data: state.path === path ? state.data : undefined,
    error: state.path === path ? state.error : undefined,
    retry: () => {
      set({});
      setRetry((v) => v + 1);
    },
  };
}
export function Status({
  error,
  retry,
}: {
  error?: string;
  retry?: () => void;
}) {
  return (
    <div
      className={error ? "status error" : "status"}
      role={error ? "alert" : "status"}
    >
      {error ? <AlertCircle size={18} /> : <span className="spinner" />}
      {error ?? "Carregando resultados…"}
      {error && retry && (
        <button className="button" onClick={retry}>
          Tentar novamente
        </button>
      )}
    </div>
  );
}
export function Panel({
  title,
  subtitle,
  actions,
  children,
  className = "",
}: {
  title: string;
  subtitle?: string;
  actions?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={"panel " + className}>
      <header className="panel-head">
        <div>
          <h2>{title}</h2>
          {subtitle && <p>{subtitle}</p>}
        </div>
        {actions}
      </header>
      {children}
    </section>
  );
}
export function KPI({
  label,
  value,
  note,
  icon,
  color,
}: {
  label: string;
  value: string;
  note: string;
  icon?: ReactNode;
  color?: string;
}) {
  return (
    <article className="kpi">
      <div className="kpi-label">
        {label}
        {icon && (
          <span className="metric-icon" style={{ color }}>
            {icon}
          </span>
        )}
      </div>
      <strong>{value}</strong>
      <small>{note}</small>
    </article>
  );
}
export function Table({
  heads,
  rows,
  empty = "Nenhum resultado para os filtros selecionados.",
}: {
  heads: string[];
  rows: ReactNode[][];
  empty?: string;
}) {
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            {heads.map((head, i) => (
              <th key={i} scope="col">
                {head}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.length ? (
            rows.map((row, i) => (
              <tr key={i}>
                {row.map((cell, j) => (
                  <td key={j}>{cell}</td>
                ))}
              </tr>
            ))
          ) : (
            <tr>
              <td colSpan={heads.length} className="empty">
                {empty}
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
export function Legend({ items }: { items: [string, string][] }) {
  return (
    <div className="legend">
      {items.map(([color, label]) => (
        <span key={label}>
          <i style={{ background: color }} />
          {label}
        </span>
      ))}
    </div>
  );
}
export function Note({ children }: { children: ReactNode }) {
  return (
    <div className="note">
      <Info size={15} />
      <span>{children}</span>
    </div>
  );
}
export const tooltip = {
  background: "#1c2230",
  border: "1px solid #343d51",
  borderRadius: 6,
  color: "#eef2fa",
  fontSize: 12,
};
export const tooltipCursor = { stroke: "#526581", fill: "#52658122" };
export function Trend({
  data,
  series,
}: {
  data: Monthly[];
  series: "all" | "bills" | "payments";
}) {
  return (
    <div
      className="chart trend"
      aria-label="Série histórica de faturas e pagamentos"
    >
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart
          data={data}
          margin={{ top: 12, right: 18, left: 4, bottom: 0 }}
        >
          <defs>
            <linearGradient id="fillBills" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stopColor={blue} stopOpacity={0.23} />
              <stop offset="100%" stopColor={blue} stopOpacity={0} />
            </linearGradient>
            <linearGradient id="fillPayments" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stopColor={teal} stopOpacity={0.18} />
              <stop offset="100%" stopColor={teal} stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid vertical={false} stroke={grid} strokeDasharray="4 4" />
          <XAxis
            dataKey="month"
            tickFormatter={monthName}
            tick={axis}
            axisLine={false}
            tickLine={false}
            dy={8}
          />
          <YAxis
            tickFormatter={compact}
            tick={axis}
            width={67}
            axisLine={false}
            tickLine={false}
            domain={[0, "auto"]}
          />
          <Tooltip
            labelFormatter={(m) => monthName(String(m)) + "/2005"}
            formatter={(v) => money(Number(v))}
            contentStyle={tooltip}
            itemStyle={{ color: "#ebeff8" }}
            cursor={tooltipCursor}
          />
          {series !== "payments" && (
            <Area
              type="linear"
              dataKey="bills"
              name="Faturas"
              stroke={blue}
              strokeWidth={2.4}
              fill="url(#fillBills)"
              dot={{ r: 3, fill: blue, stroke: "#141820" }}
              isAnimationActive={false}
            />
          )}
          {series !== "bills" && (
            <Area
              type="linear"
              dataKey="payments"
              name="Pagamentos"
              stroke={teal}
              strokeWidth={2.2}
              fill="url(#fillPayments)"
              dot={{ r: 3, fill: teal, stroke: "#141820" }}
              isAnimationActive={false}
            />
          )}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
export function Donut({ data }: { data: Segment[] }) {
  const total = data.reduce((sum, r) => sum + r.clients, 0);
  return (
    <div className="risk-breakdown">
      <div className="donut">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="clients"
              nameKey="band"
              innerRadius="70%"
              outerRadius="96%"
              paddingAngle={2}
              startAngle={90}
              endAngle={-270}
              stroke="none"
              isAnimationActive={false}
            >
              {data.map((r, i) => (
                <Cell key={r.band} fill={palette[i]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(v) => n(Number(v)) + " clientes"}
              contentStyle={tooltip}
              itemStyle={{ color: "#ebeff8" }}
            />
          </PieChart>
        </ResponsiveContainer>
        <div className="donut-label">
          <strong>{n(total)}</strong>
          <small>CLIENTES</small>
        </div>
      </div>
      <div className="risk-legend">
        {data.map((r, i) => (
          <div key={r.band}>
            <i style={{ background: palette[i] }} />
            <span>{r.band}</span>
            <strong>{pct(r.clients / Math.max(total, 1), 1)}</strong>
          </div>
        ))}
      </div>
    </div>
  );
}
export function Heatmap({ rows }: { rows: HeatCell[] }) {
  const dates = [...new Set(rows.map((r) => r.month))];
  const codes = [...new Set(rows.map((r) => r.status))];
  return (
    <div className="table-scroll">
      <table className="heatmap">
        <thead>
          <tr>
            <th scope="col">Status</th>
            {dates.map((m) => (
              <th key={m} scope="col">
                {monthName(m)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {codes.map((code) => (
            <tr key={code}>
              <th scope="row">{code}</th>
              {dates.map((month) => {
                const row = rows.find(
                  (r) => r.month === month && r.status === code,
                );
                return (
                  <td key={month} title={row ? n(row.count) + " clientes" : ""}>
                    <span
                      style={{
                        background: `rgba(75,113,255,${0.09 + (row?.value ?? 0) * 0.78})`,
                      }}
                    >
                      {pct(row?.value, 0)}
                    </span>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
type ChartRow = Record<string, unknown>;
export function Bars<T extends object>({
  data,
  category,
  series,
  format = compact,
  horizontal = false,
  angledBins = false,
}: {
  data: T[];
  category: keyof T & string;
  series: { key: keyof T & string; name: string; color: string }[];
  format?: (v: number) => string;
  horizontal?: boolean;
  angledBins?: boolean;
}) {
  return (
    <div className="chart standard">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data as ChartRow[]}
          layout={horizontal ? "vertical" : "horizontal"}
          margin={{ left: 0, right: 26, top: 12, bottom: 6 }}
        >
          <CartesianGrid
            stroke={grid}
            strokeDasharray="4 4"
            vertical={horizontal}
            horizontal={!horizontal}
          />
          <XAxis
            type={horizontal ? "number" : "category"}
            dataKey={horizontal ? undefined : category}
            tick={horizontal || angledBins ? axis : columnTick}
            tickFormatter={horizontal ? (v) => format(v) : undefined}
            angle={angledBins ? -45 : 0}
            textAnchor={angledBins ? "end" : "middle"}
            height={angledBins ? 57 : horizontal ? 30 : 39}
            minTickGap={8}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            type={horizontal ? "category" : "number"}
            dataKey={horizontal ? category : undefined}
            tick={horizontal ? categoryTick : axis}
            tickFormatter={horizontal ? undefined : (v) => format(v)}
            width={horizontal ? categoryAxisWidth : 65}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            formatter={(v) => format(Number(v))}
            contentStyle={tooltip}
            itemStyle={{ color: "#ebeff8" }}
            cursor={tooltipCursor}
          />
          {!horizontal || <ReferenceLine x={0} stroke={grid} />}
          {series.map((s) => (
            <Bar
              key={s.key}
              name={s.name}
              dataKey={s.key}
              fill={s.color}
              maxBarSize={36}
              radius={horizontal ? [0, 3, 3, 0] : [3, 3, 0, 0]}
              isAnimationActive={false}
            >
              {s.key === "value" &&
                data.map((row, i) => (
                  <Cell
                    key={i}
                    fill={Number(row[s.key]) >= 0 ? blue : "#ed8895"}
                  />
                ))}
            </Bar>
          ))}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
export function Lines<T extends object>({
  data,
  x,
  series,
  xFormat = pct,
  yFormat = pct,
  unit = false,
  baseline = false,
  roc = false,
}: {
  data: T[];
  x: keyof T & string;
  series: { key: keyof T & string; name: string; color: string }[];
  xFormat?: (v: number) => string;
  yFormat?: (v: number) => string;
  unit?: boolean;
  baseline?: boolean;
  roc?: boolean;
}) {
  return (
    <div className="chart standard">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart
          data={data}
          margin={{ left: 4, right: 26, top: 12, bottom: 7 }}
        >
          <CartesianGrid stroke={grid} strokeDasharray="4 4" />
          <XAxis
            type="number"
            dataKey={x}
            height={roc ? 40 : 30}
            label={
              roc
                ? {
                    value: "FPR · Taxa de falsos positivos",
                    position: "insideBottom",
                    fill: axis.fill,
                    fontSize: 11,
                  }
                : undefined
            }
            tick={axis}
            domain={unit ? [0, 1] : ["dataMin", "dataMax"]}
            tickFormatter={(v) => xFormat(v)}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            type="number"
            tick={axis}
            domain={unit ? [0, 1] : ["auto", "auto"]}
            tickFormatter={(v) => yFormat(v)}
            width={roc ? 83 : 65}
            label={
              roc
                ? {
                    value: "TPR · Taxa de verdadeiros positivos",
                    angle: -90,
                    position: "insideLeft",
                    style: { textAnchor: "middle" },
                    fill: axis.fill,
                    fontSize: 11,
                  }
                : undefined
            }
            axisLine={false}
            tickLine={false}
          />
          {baseline && (
            <ReferenceLine
              segment={[
                { x: 0, y: 0 },
                { x: 1, y: 1 },
              ]}
              stroke="#6a7488"
              strokeDasharray="4 4"
            />
          )}
          <Tooltip
            labelFormatter={(v) => xFormat(Number(v))}
            formatter={(v) => yFormat(Number(v))}
            contentStyle={tooltip}
            itemStyle={{ color: "#ebeff8" }}
            cursor={tooltipCursor}
          />
          {series.map((s) => (
            <Line
              key={s.key}
              dataKey={s.key}
              name={s.name}
              stroke={s.color}
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4 }}
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
export function Direction({ value }: { value: number }) {
  return (
    <span className={value >= 0 ? "positive" : "negative"}>
      {value >= 0 ? <ArrowUpRight size={13} /> : <ArrowDownRight size={13} />}{" "}
      {n(value, 3)}
    </span>
  );
}

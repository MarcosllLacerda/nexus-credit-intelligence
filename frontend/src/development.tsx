import { useState } from "react";
import type { DevelopmentAudit, Experiment } from "./types";
import {
  blue,
  calibratorLabel,
  feature,
  KPI,
  Lines,
  n,
  Note,
  Panel,
  pct,
  Status,
  Table,
  useApi,
} from "./ui";

const strategies: Record<string, string> = {
  original: "Original",
  weighted: "Pesos de classe",
  undersample: "Subamostragem",
  oversample: "Sobreamostragem",
};

export function DevelopmentDiagnostics({
  scope,
  experiment,
  calibrator,
}: {
  scope: "train" | "calibration";
  experiment: Experiment;
  calibrator: string;
}) {
  const audit = useApi<DevelopmentAudit>("development-audit");
  const [method, setMethod] = useState(calibrator);
  if (!audit.data) return <Status error={audit.error} retry={audit.retry} />;
  const data = audit.data;
  if (scope === "calibration") {
    const current =
      data.calibration.find((row) => row.method === method) ??
      data.calibration[0];
    return (
      <div className="equal-grid">
        <Panel
          title="Confiabilidade fora dos folds"
          subtitle={
            n(data.calibration_rows) +
            " clientes · coorte exclusiva de calibração"
          }
          actions={
            <select
              aria-label="Calibrador"
              value={method}
              onChange={(e) => setMethod(e.target.value)}
            >
              {data.calibration.map((row) => (
                <option key={row.method} value={row.method}>
                  {calibratorLabel(row.method)}
                </option>
              ))}
            </select>
          }
        >
          <Lines
            data={current.curve}
            x="x"
            series={[{ key: "y", name: "Evento observado", color: blue }]}
            unit
            baseline
          />
          <Note>
            Eixo horizontal: PD média. Eixo vertical: frequência observada. Dez
            intervalos de largura igual.
          </Note>
        </Panel>
        <Panel
          title="Comparação de calibração"
          subtitle={data.folds + " folds · seleção histórica por Brier"}
        >
          <Table
            heads={["Método", "Brier", "Log loss", "ECE"]}
            rows={data.calibration.map((row) => [
              row.method === calibrator ? (
                <strong key={row.method}>{calibratorLabel(row.method)}</strong>
              ) : (
                calibratorLabel(row.method)
              ),
              n(row.metrics.brier, 5),
              n(row.metrics.log_loss, 5),
              n(row.metrics.ece, 5),
            ])}
          />
        </Panel>
      </div>
    );
  }
  return (
    <>
      <div className="metrics three">
        <KPI
          label="ROC-AUC média"
          value={n(experiment.cv_auc, 4)}
          note={
            "DP " + n(experiment.cv_auc_sd, 4) + " · " + data.folds + " folds"
          }
        />
        <KPI
          label="Average Precision média"
          value={n(experiment.cv_ap, 4)}
          note={experiment.name + " · " + experiment.group}
        />
        <KPI
          label="Clientes no treinamento"
          value={n(data.train_rows)}
          note={pct(data.prevalence, 2) + " de eventos"}
        />
      </div>
      <Panel
        title="Diagnóstico de desbalanceamento"
        subtitle={
          "Logística C · previsões OOF · corte demonstrativo " +
          pct(data.threshold, 0)
        }
      >
        <Table
          heads={[
            "Estratégia",
            "ROC-AUC",
            "AP",
            "Precisão",
            "Recall",
            "Brier",
            "ECE",
            "PD média",
          ]}
          rows={data.imbalance.map((row) => [
            strategies[row.method],
            n(row.roc_auc, 4),
            n(row.ap, 4),
            pct(row.precision),
            pct(row.recall),
            n(row.brier, 4),
            n(row.ece, 4),
            pct(row.mean_pd),
          ])}
        />
        <Note>
          Pesos e reamostragem são aplicados dentro de cada fold de treino. As
          previsões usam a prevalência natural.
        </Note>
      </Panel>
      <div className="equal-grid">
        <Panel
          title="Estabilidade por fold"
          subtitle={
            "Queda de AUC por permutação · Jaccard do top 10 " +
            n(data.permutation.top_10_jaccard, 2)
          }
        >
          <Table
            heads={["Atributo", "Queda média", "DP", "Folds no top 10"]}
            rows={data.permutation.features
              .slice(0, 10)
              .map((row) => [
                feature(row.feature),
                n(row.mean, 4),
                n(row.sd, 4),
                row.top_10_folds + " / " + data.folds,
              ])}
          />
        </Panel>
        <Panel
          title="Redundância de atributos"
          subtitle="Treinamento · pares com |Spearman| ≥ 0,95"
        >
          <Table
            heads={["Atributo", "Atributo correlacionado", "ρ"]}
            rows={data.redundancy.strong_pairs
              .slice(0, 10)
              .map((row) => [
                feature(row.left),
                feature(row.right),
                n(row.spearman, 3),
              ])}
          />
          <Note>
            Diagnósticos complementares ao modelo congelado. A importância
            depende do modelo e dos atributos correlacionados.
          </Note>
        </Panel>
      </div>
    </>
  );
}

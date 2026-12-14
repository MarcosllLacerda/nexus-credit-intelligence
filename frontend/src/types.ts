export type Metric = number | null;
export type Monthly = {
  month: string;
  clients: number;
  bills: number;
  payments: number;
  delay_rate: number;
  mean_utilization: number;
};
export type Segment = {
  band: string;
  clients: number;
  exposure: number;
  observed: Metric;
  pd: Metric;
  ci: number[] | null;
};
export type Histogram = { bin: string; count: number };
export type HeatCell = {
  month: string;
  status: string;
  value: number;
  count: number;
};
export type Summary = {
  clients: number;
  total_limit: number;
  average_limit: number;
  median_limit: number;
  observed_rate: number;
  mean_pd: number;
  auc: number;
  simulation_el: number;
  table_count: number;
  monthly: Monthly[];
  segments: Segment[];
  heatmap: HeatCell[];
  histograms: Record<string, Histogram[]>;
};
export type Meta = {
  data: {
    dataset: string;
    synthetic: boolean;
    profile: string;
    monthly_rows: number;
    rows: number;
    sha256: string | null;
  };
  model: {
    name: string;
    feature_set: string;
    id: string;
    calibrator: string;
    threshold: number;
    features: string[];
    selection_rule: string;
    calibration_comparison: {
      method: string;
      brier: number;
      log_loss: number;
    }[];
  };
};
export type Point = { x: number; y: number };
export type Curves = {
  roc: Point[];
  pr: Point[];
  calibration: Point[];
  ks: Point[];
  lift: { fraction: number; gains: number; lift: number }[];
  distribution: Histogram[];
  ece: number;
};
export type Measures = {
  roc_auc: number;
  ap: number;
  pr_auc: number;
  brier: number;
  ks: number;
  gini: number;
  log_loss: number;
  accuracy: number;
  balanced_accuracy: number;
  precision: number;
  recall: number;
  specificity: number;
  f1: number;
  f2: number;
  mcc: number;
  confusion: { tn: number; fp: number; fn: number; tp: number };
};
export type Experiment = {
  id: string;
  name: string;
  group: string;
  eligible: boolean;
  cv_auc: number;
  cv_auc_sd: number;
  cv_ap: number;
  feature_count: number;
  validation: Measures;
  curves: Curves;
  seconds: number;
  params: Record<string, boolean | string | number>;
};
export type Models = {
  experiments: Experiment[];
  evaluation: {
    rows: number;
    metrics: Measures;
    raw: Measures;
    curves: Curves;
    raw_curves: Curves;
    intervals: Record<string, number[]>;
    resamples: number;
  };
  validation: { intervals: Record<string, number[]>; resamples: number };
  champion_validation: {
    curves: Curves;
    metrics: Measures;
    intervals: Record<string, number[]>;
  };
};
export type Inference = {
  feature: string;
  p: number;
  q: number;
  rank_biserial: number;
  event_median: number;
  control_median: number;
  median_delta: number;
  ci: number[];
};
export type RiskRelationship = {
  label: string;
  clients: number;
  observed: Metric;
  pd: Metric;
  ci: number[] | null;
  bands: Record<string, number>;
};
export type Risk = {
  relationships: Record<"utilization" | "delay", RiskRelationship[]> | null;
  statistics: {
    tests: Inference[];
    correlation: { x: string; y: string; value: number }[];
  };
};
export type Explanation = {
  base: number;
  scale: string;
  total: number;
  contributions: { feature: string; value: number }[];
};
export type Scored = {
  raw_pd: number;
  pd: number;
  risk: string;
  score: number;
  calibrator: string;
  out_of_range: string[];
  explanation: Explanation;
};
export type GlobalExplanation = {
  scale: string;
  scope: string;
  rows: number;
  base: number;
  importance: { feature: string; shap: number }[];
  permutation: { feature: string; mean: number; sd: number }[];
  beeswarm: {
    feature: string;
    contribution: number;
    percentile: number;
    jitter: number;
  }[];
  dependence_feature: string;
  dependence: (Point & Record<string, number>)[];
};
export type Fairness = {
  groups: {
    attribute: string;
    group: string;
    n: number;
    prevalence: Metric;
    selection: Metric;
    selection_ci: number[] | null;
    brier: Metric;
    mean_pd: Metric;
    calibration_gap: Metric;
    calibration_ci: number[] | null;
    tpr_ci: number[] | null;
    fpr_ci: number[] | null;
    tpr: Metric;
    fpr: Metric;
    fnr: Metric;
    auc: Metric;
    sufficient: boolean;
  }[];
  gaps: {
    attribute: string;
    selection_gap: number;
    equal_opportunity_gap: number;
  }[];
};
export type FinancialDictionary = {
  currency: string;
  statement: string;
  payment: string;
  status: string;
  monthly_fields: {
    month: string;
    statement: string;
    payment: string;
    status: string;
  }[];
};
type DiagnosticMetrics = Pick<
  Measures,
  "roc_auc" | "ap" | "precision" | "recall" | "brier" | "log_loss"
> & {
  ece: number;
  mean_pd: number;
};
export type DevelopmentAudit = {
  seed: number;
  folds: number;
  train_rows: number;
  calibration_rows: number;
  threshold: number;
  prevalence: number;
  imbalance: (DiagnosticMetrics & { method: string; auc_sd: number })[];
  permutation: {
    top_10_jaccard: number;
    features: {
      feature: string;
      mean: number;
      sd: number;
      top_10_folds: number;
    }[];
  };
  redundancy: {
    strong_pairs: { left: string; right: string; spearman: number }[];
    vif: { feature: string; vif: Metric }[];
  };
  calibration: {
    method: string;
    metrics: DiagnosticMetrics;
    curve: (Point & { count: number })[];
  }[];
};
export type PolicyResult = {
  scope: string;
  acceptance: number;
  rejection: number;
  accepted: number;
  observed: Metric;
  pd: Metric;
  el: number;
  mean_el: Metric;
  fp: number;
  fn: number;
  cost: number;
  by_band: { band: string; el: number }[];
  tradeoff: {
    threshold: number;
    acceptance: number;
    observed: Metric;
    el: number;
    cost: number;
  }[];
  sensitivity: { lgd: number; el: number }[];
  ead_sensitivity: { multiplier: number; el: number }[];
};
export type Drift = {
  feature: string;
  psi: number;
  js: number;
  ks: Metric;
  wasserstein: Metric;
  missing_reference: number;
  missing_candidate: number;
  bins: { bin: string; reference: number; candidate: number }[];
};
export type Monitor = {
  labeled: boolean;
  rows: number;
  distributions: Drift[];
  categories: { code: string; reference: number; candidate: number }[];
  performance: Measures | null;
};
export type Quality = {
  missing: number;
  duplicate_ids: number;
  negative_bills: number;
  zero_payments: number;
  duplicate_profiles: number;
  fields: {
    field: string;
    missing: number;
    distinct: number;
    min: number;
    max: number;
    negative: number;
    zero: number;
  }[];
};

export async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch("/api/" + path, options);
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(
      typeof data?.detail === "string"
        ? data.detail
        : "Não foi possível processar a solicitação. Verifique os dados de entrada.",
    );
  }
  return response.json() as Promise<T>;
}
export function post<T>(path: string, payload: unknown) {
  return api<T>(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

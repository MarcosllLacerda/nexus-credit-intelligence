import { test, expect, type Page } from "@playwright/test";
import { mkdirSync } from "node:fs";
import { join } from "node:path";

const captures = process.env.NEXUS_CAPTURE_DIR;
const pages = [
  ["Visão executiva", "01-executive"],
  ["Carteira", "02-portfolio"],
  ["Inteligência de risco", "03-risk-intelligence"],
  ["Credit Scoring", "04-credit-scoring"],
  ["Model Laboratory", "05-model-laboratory"],
  ["Explainability", "06-explainability"],
  ["Policy Simulator", "07-policy-simulator"],
  ["Model Monitoring", "08-model-monitoring"],
] as const;
async function capture(page: Page, id: string) {
  if (!captures) return;
  mkdirSync(captures, { recursive: true });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({
    path: join(captures, id + ".png"),
    animations: "disabled",
    fullPage: true,
  });
}
async function nav(page: Page, label: string) {
  await page
    .getByRole("navigation")
    .getByRole("link", { name: label, exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: label, level: 1 }),
  ).toBeVisible();
}
test("visita os oito módulos e executa os fluxos principais", async ({
  page,
}) => {
  const pageErrors: string[] = [];
  page.on("pageerror", (e) => pageErrors.push(e.message));
  await page.goto("/");
  for (const [label, id] of pages) {
    await nav(page, label);
    if (id === "01-executive") {
      await expect(
        page.getByRole("heading", { name: "Comportamento financeiro mensal" }),
      ).toBeVisible();
      await expect(
        page.getByRole("heading", { name: "Comparação de modelos" }),
      ).toBeVisible();
      await expect(
        page.getByRole("columnheader", { name: "ROC-AUC" }),
      ).toBeVisible();
      await page
        .getByRole("button", { name: "Pagamentos", exact: true })
        .click();
      await expect(
        page.getByRole("button", { name: "Pagamentos", exact: true }),
      ).toHaveAttribute("aria-pressed", "true");
      await page.getByRole("button", { name: "Ambos" }).click();
    } else if (id === "02-portfolio") {
      await expect(page.getByRole("cell", { name: "Abr 2005" })).toBeVisible();
      await page.getByRole("button", { name: "Próxima" }).click();
      await expect(page.getByText("Página 2")).toBeVisible();
      await page
        .getByRole("combobox", { name: "Mês", exact: true })
        .selectOption("2005-09");
      await page.getByLabel("Risco estimado").selectOption("Baixo");
      await expect(page.getByRole("cell", { name: "Set 2005" })).toBeVisible();
      await expect(
        page.getByText("Validação · faixa estimada", { exact: true }),
      ).toBeVisible();
      const href = await page
        .getByRole("link", { name: "Exportar recorte" })
        .getAttribute("href");
      const exported = await page.request.get(href!);
      expect(exported.headers()["content-disposition"]).toContain("attachment");
      expect((await exported.text()).trim().split("\n")).toHaveLength(2);
    } else if (id === "03-risk-intelligence") {
      await expect(
        page.getByRole("columnheader", { name: "p ajustado" }),
      ).toBeVisible();
      await page
        .getByLabel("Comportamento", { exact: true })
        .selectOption("delay");
      await expect(
        page.getByRole("cell", { name: "3 a 6 meses" }),
      ).toBeVisible();
    } else if (id === "04-credit-scoring") {
      await page.getByLabel("Cenário sintético").selectOption("pressure");
      await page.getByRole("button", { name: "Calcular score" }).click();
      await expect(
        page.getByText(/^PD (calibrada|final \(original\))$/),
      ).toBeVisible();
      await expect(
        page.getByRole("heading", { name: "Fatores da previsão" }),
      ).toBeVisible();
      await expect(
        page.getByRole("img", { name: "Decomposição acumulada da previsão" }),
      ).toBeVisible();
    } else if (id === "05-model-laboratory") {
      await expect(
        page.getByRole("heading", { name: "Curva ROC", exact: true }),
      ).toBeVisible();
      await page
        .getByRole("combobox", { name: "Visualização", exact: true })
        .selectOption("pr");
      await expect(
        page.getByRole("heading", { name: "Precisão–recall" }),
      ).toBeVisible();
      await page
        .getByRole("combobox", { name: "Visualização", exact: true })
        .selectOption("roc");
      const scope = page.getByRole("combobox", {
        name: "Conjunto",
        exact: true,
      });
      await scope.selectOption("train");
      await expect(
        page.getByRole("heading", { name: "Diagnóstico de desbalanceamento" }),
      ).toBeVisible();
      await scope.selectOption("calibration");
      await expect(
        page.getByRole("heading", { name: "Confiabilidade fora dos folds" }),
      ).toBeVisible();
      await page
        .getByRole("combobox", { name: "Calibrador" })
        .selectOption("sigmoid");
      await scope.selectOption("test");
      await expect(
        page.getByText("FPR · Taxa de falsos positivos"),
      ).toBeVisible();
      await expect(
        page.getByText("TPR · Taxa de verdadeiros positivos"),
      ).toBeVisible();
    } else if (id === "06-explainability") {
      await expect(
        page.getByRole("heading", { name: "Auditoria de equidade" }),
      ).toBeVisible();
      await expect(
        page.getByRole("cell", { name: "pay_6", exact: true }),
      ).toBeVisible();
      await page.getByLabel("Atributo demográfico").selectOption("age");
      await expect(page.getByRole("cell", { name: "30–39" })).toBeVisible();
      await expect(
        page.getByRole("columnheader", { name: "PD − evento [IC 95%]" }),
      ).toBeVisible();
      await page.getByRole("button", { name: "Explicar", exact: true }).click();
      await expect(
        page.getByRole("img", { name: "Decomposição acumulada da previsão" }),
      ).toBeVisible();
    } else if (id === "07-policy-simulator") {
      await page.getByRole("button", { name: "Simular política" }).click();
      await expect(
        page.getByRole("heading", { name: "Trade-off do corte" }),
      ).toBeVisible();
      await page.getByRole("button", { name: "Fixar cenário" }).click();
      await expect(page.getByRole("cell", { name: "Cenário 1" })).toBeVisible();
    } else {
      await page
        .getByRole("combobox", { name: "Cenário", exact: true })
        .selectOption("missing");
      await page.getByRole("button", { name: "Executar cenário" }).click();
      await expect(
        page.getByText("Indisponível sem rótulos válidos"),
      ).toBeVisible();
      await expect(
        page.getByRole("heading", { name: "Composição do status de setembro" }),
      ).toBeVisible();
    }
    await expect
      .poll(() =>
        page
          .locator(".chart svg.recharts-surface clipPath rect")
          .evaluateAll(
            (rectangles) =>
              rectangles.length > 0 &&
              rectangles.every(
                (rectangle) =>
                  Number(rectangle.getAttribute("width")) > 0 &&
                  Number(rectangle.getAttribute("height")) > 0,
              ),
          ),
      )
      .toBe(true);
    await capture(page, id);
  }
  expect(pageErrors).toEqual([]);
});
test("menu móvel e layout sem transbordamento global", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Visão executiva", level: 1 }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Abrir menu" }).click();
  await nav(page, "Model Laboratory");
  await expect(
    page.getByRole("button", { name: "Abrir menu" }),
  ).toHaveAttribute("aria-expanded", "false");
  await expect(
    page.getByRole("heading", { name: "Explorador de avaliação" }),
  ).toBeVisible();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
});
test("falha da API apresenta estado acessível e permite recuperação", async ({
  page,
}) => {
  await page.route("**/api/metadata", (r) =>
    r.fulfill({ status: 503, json: { detail: "Artefatos indisponíveis." } }),
  );
  await page.goto("/");
  await expect(page.getByRole("alert")).toContainText(
    "Artefatos indisponíveis.",
  );
  await page.unroute("**/api/metadata");
  await page.getByRole("button", { name: "Tentar novamente" }).click();
  await expect(
    page.getByRole("heading", { name: "Visão executiva", level: 1 }),
  ).toBeVisible();
});

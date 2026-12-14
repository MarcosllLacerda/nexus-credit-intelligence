import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ArrowUpRight,
  CalendarDays,
  ChevronRight,
  CreditCard,
  Database,
  FlaskConical,
  Gauge,
  GitFork,
  LayoutDashboard,
  Menu,
  Network,
  ShieldCheck,
  SlidersHorizontal,
  X,
} from "lucide-react";
import "@fontsource-variable/inter";
import "@fontsource-variable/space-grotesk";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "./style.css";
import type { Meta, Summary } from "./types";
import { Executive, Portfolio, RiskIntelligence } from "./dashboard";
import {
  Explainability,
  ModelLab,
  Monitoring,
  PolicyLab,
  Scoring,
} from "./labs";
import { Note, Status, useApi } from "./ui";

const pages = [
  {
    id: "executivo",
    label: "Visão executiva",
    icon: LayoutDashboard,
    group: "CARTEIRA",
    description: "",
  },
  {
    id: "carteira",
    label: "Carteira",
    icon: CreditCard,
    group: "CARTEIRA",
    description:
      "Distribuições e comportamento dos clientes no período histórico.",
  },
  {
    id: "risco",
    label: "Inteligência de risco",
    icon: ShieldCheck,
    group: "CARTEIRA",
    description: "Segmentação, relações financeiras e evidências estatísticas.",
  },
  {
    id: "scoring",
    label: "Credit Scoring",
    icon: Gauge,
    group: "LABORATÓRIO",
    description:
      "Estime a probabilidade de inadimplência de um perfil hipotético.",
  },
  {
    id: "modelos",
    label: "Model Laboratory",
    icon: FlaskConical,
    group: "LABORATÓRIO",
    description:
      "Compare experimentos, avalie calibração e explore o teste independente.",
  },
  {
    id: "explicabilidade",
    label: "Explainability",
    icon: GitFork,
    group: "LABORATÓRIO",
    description:
      "Investigue contribuições, sensibilidade do modelo e métricas por grupo.",
  },
  {
    id: "politica",
    label: "Policy Simulator",
    icon: SlidersHorizontal,
    group: "LABORATÓRIO",
    description: "Explore cenários de seleção, exposição e perda esperada.",
  },
  {
    id: "monitoramento",
    label: "Model Monitoring",
    icon: Activity,
    group: "GOVERNANÇA",
    description: "Compare distribuições e teste perturbações controladas.",
  },
] as const;

function currentPage() {
  return pages.find((p) => p.id === location.hash.slice(1)) ?? pages[0];
}
function App() {
  const [page, setPage] = useState(currentPage);
  const [menu, setMenu] = useState(false);
  const meta = useApi<Meta>("metadata");
  const summary = useApi<Summary>("summary");
  useEffect(() => {
    const navigate = () => {
      setPage(currentPage());
      setMenu(false);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", navigate);
    return () => window.removeEventListener("hashchange", navigate);
  }, []);
  useEffect(() => {
    document.title = page.label + " | Nexus Credit Intelligence";
  }, [page.label]);
  const m = meta.data,
    d = summary.data;
  return (
    <>
      <a
        href="#conteudo"
        className="skip-link"
        onClick={(e) => {
          e.preventDefault();
          document.getElementById("conteudo")?.focus();
        }}
      >
        Pular para conteúdo
      </a>
      {menu && (
        <button
          className="menu-overlay"
          aria-label="Fechar navegação"
          onClick={() => setMenu(false)}
        />
      )}
      <aside className={"sidebar" + (menu ? " open" : "")} id="navigation">
        <a
          href="#executivo"
          className="brand"
          aria-label="Nexus Credit Intelligence, início"
          onClick={() => setMenu(false)}
        >
          <span className="brand-icon">
            <Network size={24} strokeWidth={2.25} />
          </span>
          <span>
            <strong>NEXUS</strong>
            <small>CREDIT INTELLIGENCE</small>
          </span>
        </a>
        <nav aria-label="Módulos da plataforma">
          {[...new Set(pages.map((p) => p.group))].map((group) => (
            <div className="nav-group" key={group}>
              <p>{group}</p>
              {pages
                .filter((p) => p.group === group)
                .map(({ id, label, icon: Icon }) => (
                  <a
                    key={id}
                    href={"#" + id}
                    aria-current={page.id === id ? "page" : undefined}
                    onClick={() => setMenu(false)}
                  >
                    <Icon size={16} strokeWidth={1.85} />
                    <span>{label}</span>
                    {page.id === id && (
                      <ChevronRight className="nav-caret" size={13} />
                    )}
                  </a>
                ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="data-source">
            <Database size={15} />
            <div>
              <strong>
                {m?.data.synthetic ? "Fixture sintética" : "UCI Credit Card"}
              </strong>
              <span>
                {m?.data.synthetic ? "Ambiente demonstrativo" : "Taiwan · 2005"}
              </span>
            </div>
            <a
              href="https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients"
              target="_blank"
              rel="noreferrer"
              aria-label="Abrir fonte UCI"
            >
              <ArrowUpRight size={13} />
            </a>
          </div>
          <div className="educational">
            <span /> Uso educacional
          </div>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <button
            className="icon-button menu-toggle"
            aria-controls="navigation"
            aria-expanded={menu}
            aria-label={menu ? "Fechar menu" : "Abrir menu"}
            onClick={() => setMenu(!menu)}
          >
            {menu ? <X size={20} /> : <Menu size={20} />}
          </button>
          <div className="breadcrumb">
            <span>Nexus</span>
            <ChevronRight size={13} />
            <strong>{page.label}</strong>
          </div>
          <div className="workspace-meta">
            <span className="data-label">
              <i className={m ? "ready" : ""} />
              {m?.data.synthetic
                ? "Dados sintéticos"
                : m
                  ? "Dados históricos"
                  : "Verificando dados"}
            </span>
            <span className="top-divider" />
            <span className="source-period">
              <CalendarDays size={14} /> Abr – Set 2005
            </span>
          </div>
        </header>
        <main id="conteudo" tabIndex={-1}>
          {page.id !== "executivo" && (
            <div className="page-head">
              <div>
                <div className="eyebrow">
                  <span /> {page.group}
                </div>
                <h1>{page.label}</h1>
                <p>{page.description}</p>
              </div>
            </div>
          )}
          {m?.data.synthetic && (
            <Note>
              Execução DEMO com registros sintéticos. Os indicadores se referem
              à fixture.
            </Note>
          )}
          {!m || !d ? (
            <Status
              error={meta.error || summary.error}
              retry={() => {
                meta.retry();
                summary.retry();
              }}
            />
          ) : (
            <div className="content" key={page.id}>
              {page.id === "executivo" && <Executive data={d} meta={m} />}
              {page.id === "carteira" && <Portfolio data={d} />}
              {page.id === "risco" && <RiskIntelligence data={d} />}
              {page.id === "scoring" && <Scoring />}
              {page.id === "modelos" && <ModelLab meta={m} />}
              {page.id === "explicabilidade" && <Explainability />}
              {page.id === "politica" && <PolicyLab />}
              {page.id === "monitoramento" && <Monitoring />}
            </div>
          )}
          <footer className="footer">
            <span>Nexus Credit Intelligence · Pesquisa aplicada</span>
            <span>TWD · Horizonte de 1 mês</span>
          </footer>
        </main>
      </div>
    </>
  );
}
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);

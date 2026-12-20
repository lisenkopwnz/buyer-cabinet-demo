import { useEffect, useState } from "react";
import { DEFAULT_DEMO_STATE, demoStateFromUrl, fetchOrder } from "./api";
import CustomerDetails from "./components/CustomerDetails";
import DemoSwitcher from "./components/DemoSwitcher";
import ItemsTable from "./components/ItemsTable";
import StatusSection from "./components/StatusSection";
import SummaryCards from "./components/SummaryCards";
import type { DemoState, OrderData } from "./types";

export default function App() {
  const [demoState, setDemoState] = useState<DemoState>(demoStateFromUrl);
  const [order, setOrder] = useState<OrderData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    const onPopState = () => setDemoState(demoStateFromUrl());
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError(null);
    fetchOrder(demoState, controller.signal)
      .then(setOrder)
      .catch((cause: unknown) => {
        if (cause instanceof Error && cause.name === "AbortError") return;
        setError(cause instanceof Error ? cause.message : "Не удалось загрузить заявку.");
        setOrder(null);
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, [demoState, reloadKey]);

  function changeDemoState(next: DemoState) {
    const url = new URL(window.location.href);
    if (next === DEFAULT_DEMO_STATE) {
      url.searchParams.delete("demo");
    } else {
      url.searchParams.set("demo", next);
    }
    window.history.pushState(null, "", url);
    setDemoState(next);
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="site-header__inner">
          <div className="brand">
            <span className="brand__mark" aria-hidden="true">Т</span>
            <span className="brand__name">Торговая компания <small>Кабинет покупателя</small></span>
          </div>
          <span className="site-header__support">Учебный прототип</span>
        </div>
      </header>

      <main className="page-container">
        <div className="page-topline">
          <div className="breadcrumbs">Кабинет покупателя <span>/</span> Заявка № 853933</div>
          <DemoSwitcher value={demoState} onChange={changeDemoState} />
        </div>

        <div className="page-title">
          <div>
            <div className="eyebrow">Ваша заявка</div>
            <h1>Заявка № 853933</h1>
            <p>Следите за подбором товаров, предложением и счётом в одном месте.</p>
          </div>
          <span className="page-title__tag">Учебные данные</span>
        </div>

        {loading && <div className="state-message" role="status">Загружаем заявку…</div>}
        {error && (
          <div className="state-message state-message--error" role="alert">
            <strong>Не удалось открыть заявку</strong>
            <p>{error}</p>
            <button type="button" onClick={() => setReloadKey((value) => value + 1)}>
              Повторить
            </button>
          </div>
        )}
        {!loading && order && (
          <>
            <StatusSection order={order} />
            <SummaryCards order={order} />
            <ItemsTable order={order} />
            <CustomerDetails customer={order.customer} />
          </>
        )}
      </main>

      <footer className="site-footer">
        <div className="page-container">
          <span>Кабинет покупателя · Учебный прототип</span>
          <span>Документы и реквизиты не предназначены для реальных платежей</span>
        </div>
      </footer>
    </div>
  );
}

import type { DemoState, OrderData } from "./types";

export const DEFAULT_DEMO_STATE: DemoState = "matching";

export function demoStateFromUrl(): DemoState {
  const value = new URLSearchParams(window.location.search).get("demo");
  return value === "received" || value === "matching" || value === "offer_ready"
    ? value
    : DEFAULT_DEMO_STATE;
}

export async function fetchOrder(
  demoState: DemoState,
  signal: AbortSignal,
): Promise<OrderData> {
  const params = new URLSearchParams({ demo: demoState });
  const response = await fetch(`/api/orders/853933/?${params}`, { signal });
  if (!response.ok) {
    throw new Error("Не удалось загрузить заявку. Попробуйте обновить страницу.");
  }
  return (await response.json()) as OrderData;
}

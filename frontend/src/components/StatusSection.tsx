import type { OrderData } from "../types";

interface Props {
  order: OrderData;
}

const steps = [
  { key: "received", label: "Заявка получена" },
  { key: "matching", label: "Подбор товаров" },
  { key: "offer_ready", label: "Предложение готово" },
];

export default function StatusSection({ order }: Props) {
  const activeStep =
    order.processing.status === "received"
      ? 0
      : order.processing.status === "offer_ready"
        ? 2
        : 1;

  return (
    <section className="status-panel" aria-labelledby="status-title">
      <div className="status-panel__head">
        <div>
          <div className="eyebrow">Обработка заявки</div>
          <h2 id="status-title">{order.processing.label}</h2>
          <p>{order.processing.message}</p>
        </div>
        <span className="progress-badge">
          {order.summary.pricedCount} из {order.summary.totalCount} подобрано
        </span>
      </div>

      <ol className="timeline" aria-label="Этапы обработки">
        {steps.map((step, index) => (
          <li
            key={step.key}
            className={`timeline__step ${
              index < activeStep
                ? "timeline__step--done"
                : index === activeStep
                  ? "timeline__step--current"
                  : ""
            }`}
            aria-current={index === activeStep ? "step" : undefined}
          >
            <span className="timeline__marker" aria-hidden="true">
              {index < activeStep ? "✓" : String(index + 1)}
            </span>
            <span>{step.label}</span>
          </li>
        ))}
      </ol>

      <div className="status-panel__next">
        <span className="status-panel__next-icon" aria-hidden="true">↗</span>
        <div>
          <strong>Что дальше</strong>
          <p>{order.processing.nextStep}</p>
        </div>
        <div className="action-note">
          <span>Ваше действие</span>
          <strong>{order.processing.customerActionRequired ? "Требуется" : "Пока не требуется"}</strong>
        </div>
      </div>
    </section>
  );
}

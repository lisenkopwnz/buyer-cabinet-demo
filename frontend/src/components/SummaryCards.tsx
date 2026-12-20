import { formatMoney } from "../format";
import type { OrderData } from "../types";

interface Props {
  order: OrderData;
}

export default function SummaryCards({ order }: Props) {
  return (
    <section className="summary-grid" aria-label="Сумма и счёт">
      <div className="summary-card summary-card--amount">
        <div className="eyebrow">Сумма предложения</div>
        <div className="summary-card__amount">
          {order.summary.amountRubles
            ? formatMoney(order.summary.amountRubles)
            : "Пока неизвестна"}
        </div>
        <div className="summary-card__meta">
          {order.summary.pricedCount} из {order.summary.totalCount} позиций оценено
        </div>
        <p>{order.summary.notice}</p>
      </div>

      <div className="summary-card summary-card--invoice">
        <div className="summary-card__topline">
          <div className="eyebrow">Документы и оплата</div>
          <span className="payment-badge">Оплата: {order.payment.label.toLowerCase()}</span>
        </div>
        <h3>{order.invoice.available ? "Счёт доступен" : "Счёт после подбора товаров"}</h3>
        {order.invoice.available ? (
          <>
            <p className="invoice-number">№ {order.invoice.number}</p>
            <a className="download-button" href={order.invoice.downloadUrl!} download>
              <span aria-hidden="true">↓</span> Скачать PDF-счёт
            </a>
            <p className="invoice-note">{order.invoice.notice}</p>
          </>
        ) : (
          <div className="disabled-download" tabIndex={0} aria-describedby="invoice-tip">
            <button type="button" className="download-button download-button--disabled" disabled>
              <span aria-hidden="true">↓</span> Скачать PDF-счёт
            </button>
            <span className="disabled-download__tip" id="invoice-tip" role="tooltip">
              Счёт будет доступен, когда подберём все товары в заявке.
            </span>
          </div>
        )}
      </div>
    </section>
  );
}

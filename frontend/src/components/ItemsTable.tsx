import { formatMoney } from "../format";
import type { OrderData } from "../types";
import MobileItems from "./MobileItems";

interface Props {
  order: OrderData;
}

export default function ItemsTable({ order }: Props) {
  return (
    <section className="items-section" aria-labelledby="items-title">
      <div className="section-heading">
        <div>
          <div className="eyebrow">Состав заявки</div>
          <h2 id="items-title">Товарные позиции</h2>
        </div>
        <span className="section-count">{order.items.length} позиций</span>
      </div>

      <div className="table-wrap">
        <table className="items-table">
          <thead>
            <tr>
              <th scope="col">№</th>
              <th scope="col">Запрос и предложение</th>
              <th scope="col">Кол-во</th>
              <th scope="col">Цена</th>
              <th scope="col">Сумма</th>
              <th scope="col">Отгрузка</th>
            </tr>
          </thead>
          <tbody>
            {order.items.map((item) => (
              <tr key={item.id} className={item.offer ? "" : "items-table__pending"}>
                <td className="position-number">{String(item.position).padStart(2, "0")}</td>
                <td className="item-description">
                  <div className="item-description__label">Вы запросили</div>
                  <div className="item-description__requested">{item.requestedName}</div>
                  {item.offer ? (
                    <div className="item-description__offer">
                      <span className="item-description__arrow" aria-hidden="true">↳</span>
                      <span>
                        <span className="item-description__label">Предлагаем</span>
                        <span className="item-description__product">{item.offer.productName}</span>
                        <span className="item-description__sku">Арт. {item.offer.supplierSku}</span>
                        {item.offer.isDemoCompletion && (
                          <span className="item-description__demo">Демо-предложение</span>
                        )}
                      </span>
                    </div>
                  ) : (
                    <div className="pending-label">
                      <span className="pending-label__dot" /> Подбираем предложение
                    </div>
                  )}
                </td>
                <td className="numeric-cell">{item.quantity} {item.unit}</td>
                <td className="numeric-cell">
                  {item.offer ? formatMoney(item.offer.unitPriceRubles) : "—"}
                </td>
                <td className="numeric-cell numeric-cell--strong">
                  {item.offer ? formatMoney(item.offer.lineTotalRubles) : "—"}
                </td>
                <td className="shipping-cell">
                  {item.offer?.shippingEta ?? "Уточним после подбора"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <MobileItems items={order.items} />

      <div className="items-footer">
        <div>
          <strong>Итого по оценённым позициям</strong>
          <span>
            {order.summary.isFinal
              ? "Все позиции включены в итог"
              : "Оставшиеся позиции в сумму не включены"}
          </span>
        </div>
        <strong>{formatMoney(order.summary.amountRubles)}</strong>
      </div>
    </section>
  );
}

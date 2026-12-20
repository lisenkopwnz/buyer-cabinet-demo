import { formatMoney } from "../format";
import type { OrderItem } from "../types";

interface Props {
  items: OrderItem[];
}

export default function MobileItems({ items }: Props) {
  return (
    <div className="mobile-items">
      {items.map((item) => (
        <article className="mobile-item" key={item.id}>
          <div className="mobile-item__head">
            <span>Позиция {String(item.position).padStart(2, "0")}</span>
            <span className={item.offer ? "mobile-item__state" : "mobile-item__state mobile-item__state--pending"}>
              {item.offer ? "Подобрано" : "Ищем товар"}
            </span>
          </div>

          <div className="mobile-item__names">
            <div className="item-description__label">Вы запросили</div>
            <strong>{item.requestedName}</strong>
            {item.offer ? (
              <div className="mobile-item__offer">
                <div className="item-description__label">Предлагаем</div>
                <strong>{item.offer.productName}</strong>
                <span>Арт. {item.offer.supplierSku}</span>
                {item.offer.isDemoCompletion && (
                  <em className="item-description__demo">Демо-предложение</em>
                )}
              </div>
            ) : (
              <div className="pending-label">
                <span className="pending-label__dot" /> Подбираем предложение
              </div>
            )}
          </div>

          <div className="mobile-item__facts">
            <div>
              <span>Количество</span>
              <strong>{item.quantity} {item.unit}</strong>
            </div>
            {item.offer ? (
              <>
                <div>
                  <span>Цена за единицу</span>
                  <strong>{formatMoney(item.offer.unitPriceRubles)}</strong>
                </div>
                <div>
                  <span>Сумма</span>
                  <strong>{formatMoney(item.offer.lineTotalRubles)}</strong>
                </div>
                <div>
                  <span>Отгрузка</span>
                  <strong>{item.offer.shippingEta ?? "Уточняется"}</strong>
                </div>
              </>
            ) : (
              <div>
                <span>Стоимость и отгрузка</span>
                <strong>Уточним после подбора</strong>
              </div>
            )}
          </div>
        </article>
      ))}
    </div>
  );
}

import type { OrderData } from "../types";

interface Props {
  customer: OrderData["customer"];
}

export default function CustomerDetails({ customer }: Props) {
  return (
    <section className="customer-section" aria-labelledby="customer-title">
      <div className="section-heading">
        <div>
          <div className="eyebrow">Данные заявки</div>
          <h2 id="customer-title">Покупатель и плательщик</h2>
        </div>
      </div>
      <div className="customer-grid">
        <div>
          <span>Организация</span>
          <strong>{customer.name}</strong>
        </div>
        <div>
          <span>ИНН / КПП</span>
          <strong>{customer.inn} / {customer.kpp}</strong>
        </div>
        <div>
          <span>Адрес</span>
          <strong>{customer.address}</strong>
        </div>
        <div>
          <span>Электронная почта</span>
          <strong>{customer.email}</strong>
        </div>
      </div>
      {customer.isFictional && (
        <p className="training-note">Учебные реквизиты. Счёт не предназначен для реальной оплаты.</p>
      )}
    </section>
  );
}

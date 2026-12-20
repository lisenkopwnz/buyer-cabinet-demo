import type { DemoState } from "../types";

interface Props {
  value: DemoState;
  onChange: (value: DemoState) => void;
}

export default function DemoSwitcher({ value, onChange }: Props) {
  return (
    <div className="demo-switcher">
      <label htmlFor="demo-state">Демонстрация состояний</label>
      <select
        id="demo-state"
        value={value}
        onChange={(event) => onChange(event.target.value as DemoState)}
      >
        <option value="received">Заявка получена</option>
        <option value="matching">Подбираем товары</option>
        <option value="offer_ready">Предложение готово</option>
      </select>
      <span>Переключение не меняет заявку</span>
    </div>
  );
}

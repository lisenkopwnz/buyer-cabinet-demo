"""Regenerate the fictional final invoice from the committed demo fixtures."""
import json
from decimal import Decimal
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "orders" / "fixtures"
ASSETS = ROOT / "orders" / "demo_assets"
OUTPUT = ASSETS / "invoice-complete.pdf"


def load_records(filename):
    return json.loads((FIXTURES / filename).read_text(encoding="utf-8"))


def rubles(value):
    return f"{value:,.2f}".replace(",", " ") + " ₽"


def main():
    records = load_records("demo_order.json") + load_records("demo_completion.json")
    by_model = lambda name: [record for record in records if record["model"] == name]
    customer = by_model("orders.customer")[0]["fields"]
    order = by_model("orders.order")[0]["fields"]
    items = sorted(by_model("orders.orderitem"), key=lambda record: record["fields"]["position"])
    products = {record["pk"]: record["fields"] for record in by_model("orders.product")}
    offers = {record["fields"]["order_item"]: record["fields"] for record in by_model("orders.offeritem")}

    pdfmetrics.registerFont(TTFont("DejaVu", str(ASSETS / "DejaVuSans.ttf")))
    body = ParagraphStyle("body", fontName="DejaVu", fontSize=8, leading=12)
    small = ParagraphStyle("small", parent=body, fontSize=7, leading=10)
    title = ParagraphStyle("title", parent=body, fontSize=17, leading=23, spaceAfter=12)
    note = ParagraphStyle("note", parent=body, textColor=colors.HexColor("#667b80"), spaceBefore=8)
    right = ParagraphStyle("right", parent=body, alignment=TA_RIGHT)

    document = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36
    )
    story = [
        Paragraph("УЧЕБНЫЙ СЧЁТ № DEMO-853933-FINAL", title),
        Paragraph("Демонстрационный документ. Не предназначен для реальной оплаты.", note),
        Spacer(1, 16),
        Paragraph(f"Заявка № {escape(order['number'])}", body),
        Paragraph(f"Покупатель и плательщик: {escape(customer['name'])}", body),
        Paragraph(f"ИНН {escape(customer['inn'])} · КПП {escape(customer['kpp'])}", body),
        Paragraph(escape(customer["address"]), body),
        Spacer(1, 18),
    ]

    rows = [["№", "Предложенный товар / исходная позиция", "Кол-во", "Цена", "Сумма"]]
    total = Decimal("0.00")
    for item in items:
        item_id = item["pk"]
        offer = offers[item_id]
        product = products[offer["product"]]
        quantity = Decimal(item["fields"]["quantity"])
        price = Decimal(offer["unit_price"])
        line_total = quantity * price
        total += line_total
        description = (
            f"<b>{escape(product['name'])}</b><br/>"
            f"<font color='#647b7e'>По запросу: {escape(item['fields']['requested_name'])}</font><br/>"
            f"<font color='#647b7e'>Отгрузка: {escape(offer['shipping_eta'])}</font>"
        )
        rows.append(
            [
                str(item["fields"]["position"]),
                Paragraph(description, small),
                f"{format(quantity.normalize(), 'f')} {item['fields']['unit']}",
                Paragraph(rubles(price), right),
                Paragraph(rubles(line_total), right),
            ]
        )
    rows.append(["", Paragraph("<b>Итого</b>", body), "", "", Paragraph(f"<b>{rubles(total)}</b>", right)])

    table = Table(rows, colWidths=[25, 250, 67, 83, 88], repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "DejaVu"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8f2ef")),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e8f2ef")),
                ("LINEBELOW", (0, 0), (-1, -2), 0.3, colors.HexColor("#dbe6e2")),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.extend([table, Spacer(1, 10), Paragraph("Все реквизиты и товары в документе учебные.", note)])
    document.build(story)
    print(f"Created {OUTPUT}: {len(items)} positions, {total:.2f} RUB")


if __name__ == "__main__":
    main()

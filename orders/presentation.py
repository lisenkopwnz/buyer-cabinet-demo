"""Buyer-facing representation of the training order and its demo states."""
from decimal import Decimal

from django.http import Http404
from django.urls import reverse


DEMO_STATES = {"received", "matching", "offer_ready"}


def money(value):
    return f"{value:.2f}"


def serialize_item(item, demo_state):
    offer = getattr(item, "offer", None) if demo_state != "received" else None
    if offer is not None and offer.is_demo_completion and demo_state != "offer_ready":
        offer = None
    offer_data = None
    if offer is not None:
        offer_data = {
            "productName": offer.product.name,
            "supplierSku": offer.product.sku,
            "unitPriceRubles": money(offer.unit_price),
            "lineTotalRubles": money(offer.line_total),
            "shippingEta": offer.shipping_eta or None,
            "isDemoCompletion": offer.is_demo_completion,
        }

    return {
        "id": item.id,
        "position": item.position,
        "requestedName": item.requested_name,
        "quantity": format(item.quantity.normalize(), "f"),
        "unit": item.unit,
        "status": "matched" if offer_data else "pending",
        "offer": offer_data,
    }


def build_summary(items):
    priced_items = [item for item in items if item["offer"] is not None]
    total = sum(
        (Decimal(item["offer"]["lineTotalRubles"]) for item in priced_items),
        Decimal("0.00"),
    )
    priced_count = len(priced_items)
    total_count = len(items)
    return {
        "pricedCount": priced_count,
        "totalCount": total_count,
        "amountRubles": money(total) if priced_count else None,
        "isFinal": total_count > 0 and priced_count == total_count,
        "notice": (
            "Стоимость пока неизвестна: товары ещё не подобраны."
            if priced_count == 0
            else "Все позиции оценены. Десятая позиция и новый итог добавлены для демонстрации."
            if priced_count == total_count
            else "Сумма рассчитана по оценённым позициям и может измениться после подбора остальных."
        ),
    }


def build_processing(demo_state, summary):
    if demo_state == "received":
        return {
            "status": "received",
            "label": "Заявка получена",
            "message": "Мы получили заявку и скоро начнём подбирать товары.",
            "nextStep": "Подберём товары поставщиков и сообщим цены и сроки.",
            "customerActionRequired": False,
        }
    if demo_state == "offer_ready":
        return {
            "status": "offer_ready",
            "label": "Предложение готово",
            "message": (
                f"Все {summary['totalCount']} позиций подобраны и оценены. Счёт готов."
            ),
            "nextStep": "Вы можете скачать учебный счёт и ознакомиться с предложением.",
            "customerActionRequired": False,
        }
    return {
        "status": "matching",
        "label": "Подбираем товары",
        "message": (
            f"Подобрано {summary['pricedCount']} из {summary['totalCount']} позиций."
        ),
        "nextStep": "Подберём оставшуюся позицию и обновим предложение.",
        "customerActionRequired": False,
    }


def build_invoice(order, demo_state, priced_count):
    available = demo_state == "offer_ready"
    invoice = getattr(order, "invoice", None) if available else None
    if available and invoice is None:
        raise Http404("Счёт для заявки не найден.")
    return {
        "available": available,
        "number": invoice.number if invoice else None,
        "amountRubles": money(invoice.amount) if invoice else None,
        "downloadUrl": (
            reverse("order-invoice-download", kwargs={"number": order.number})
            + "?demo=offer_ready"
            if invoice
            else None
        ),
        "isTraining": True,
        "notice": (
            f"Учебный счёт на {priced_count} оценённых позиций. Не для реальной оплаты."
            if invoice
            else None
        ),
    }


def build_order_payload(order, demo_state):
    items = [
        serialize_item(item, demo_state)
        for item in order.items.all()
    ]
    summary = build_summary(items)
    customer = order.customer
    return {
        "number": order.number,
        "demoState": demo_state,
        "customer": {
            "name": customer.name,
            "inn": customer.inn,
            "kpp": customer.kpp,
            "address": customer.address,
            "email": customer.email,
            "isFictional": True,
        },
        "processing": build_processing(demo_state, summary),
        "payment": {
            "status": order.payment_status,
            "label": order.get_payment_status_display(),
        },
        "items": items,
        "summary": summary,
        "invoice": build_invoice(order, demo_state, summary["pricedCount"]),
    }

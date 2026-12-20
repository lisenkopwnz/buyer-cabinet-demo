from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Customer(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="customer",
        verbose_name="Пользователь",
    )
    name = models.CharField("Наименование", max_length=255)
    inn = models.CharField("ИНН", max_length=12)
    kpp = models.CharField("КПП", max_length=9, blank=True)
    address = models.TextField("Адрес", blank=True)
    email = models.EmailField("Email", blank=True)

    class Meta:
        verbose_name = "Покупатель"
        verbose_name_plural = "Покупатели"

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField("Наименование", max_length=500)
    sku = models.CharField("Артикул", max_length=100, unique=True)
    supplier_name = models.CharField("Поставщик", max_length=255, blank=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    def __str__(self):
        return f"{self.sku} — {self.name}"


class Order(models.Model):
    class ProcessingStatus(models.TextChoices):
        RECEIVED = "received", "Получена"
        MATCHING = "matching", "Подбираем товары"
        OFFER_READY = "offer_ready", "Предложение готово"
        INVOICE_PREPARING = "invoice_preparing", "Готовим счёт"
        INVOICE_READY = "invoice_ready", "Счёт готов"

    class PaymentStatus(models.TextChoices):
        UNPAID = "unpaid", "Не оплачено"
        PAID = "paid", "Оплачено"

    number = models.CharField("Номер заявки", max_length=50, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="Покупатель",
    )
    processing_status = models.CharField(
        "Статус обработки",
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.RECEIVED,
    )
    payment_status = models.CharField(
        "Статус оплаты",
        max_length=10,
        choices=PaymentStatus.choices,
        default=PaymentStatus.UNPAID,
    )
    created_at = models.DateTimeField("Создана", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлена", auto_now=True)

    class Meta:
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"

    def __str__(self):
        return f"Заявка № {self.number}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заявка",
    )
    position = models.PositiveIntegerField("Номер позиции")
    requested_name = models.CharField("Запрошенный товар", max_length=500)
    quantity = models.DecimalField(
        "Количество",
        max_digits=12,
        decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )
    unit = models.CharField("Единица измерения", max_length=30)

    class Meta:
        verbose_name = "Позиция заявки"
        verbose_name_plural = "Позиции заявки"
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["order", "position"], name="unique_order_item_position"
            )
        ]

    def __str__(self):
        return f"{self.order.number} / {self.position}: {self.requested_name}"


class OfferItem(models.Model):
    order_item = models.OneToOneField(
        OrderItem,
        on_delete=models.CASCADE,
        related_name="offer",
        verbose_name="Позиция заявки",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="offers",
        verbose_name="Предложенный товар",
    )
    unit_price = models.DecimalField(
        "Цена за единицу, ₽",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    shipping_eta = models.CharField("Срок отгрузки", max_length=255, blank=True)
    is_demo_completion = models.BooleanField("Дополнение для финального демо", default=False)

    class Meta:
        verbose_name = "Предложение по позиции"
        verbose_name_plural = "Предложения по позициям"

    @property
    def line_total(self):
        return self.order_item.quantity * self.unit_price

    def __str__(self):
        return f"Предложение для {self.order_item}"


class Invoice(models.Model):
    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name="invoice",
        verbose_name="Заявка",
    )
    number = models.CharField("Номер счёта", max_length=50, unique=True)
    amount = models.DecimalField(
        "Сумма, ₽",
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    pdf = models.FileField("PDF-счёт", upload_to="invoices/")
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        verbose_name = "Счёт"
        verbose_name_plural = "Счета"

    def __str__(self):
        return f"Счёт № {self.number}"

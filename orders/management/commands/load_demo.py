"""Load the training order and its optional final demo offer once."""
from decimal import Decimal
from pathlib import Path
from shutil import copyfile

from django.conf import settings
from django.core.management import BaseCommand, call_command
from django.db import transaction

from orders.models import Invoice, OfferItem, Order


class Command(BaseCommand):
    help = "Ensure the training order and final demo offer are present"

    def handle(self, *args, **options):
        order_dir = Path(__file__).resolve().parents[2]
        order_fixture = order_dir / "fixtures" / "demo_order.json"
        completion_fixture = order_dir / "fixtures" / "demo_completion.json"
        source_pdf = order_dir / "demo_assets" / "invoice-complete.pdf"
        target_pdf = Path(settings.MEDIA_ROOT) / "invoices" / "invoice-complete.pdf"

        with transaction.atomic():
            if not Order.objects.filter(number="853933").exists():
                call_command("loaddata", str(order_fixture), verbosity=0)
                self.stdout.write(self.style.SUCCESS("Учебная заявка 853933 загружена."))
            else:
                self.stdout.write("Учебная заявка 853933 уже существует; загрузка пропущена.")

            if not OfferItem.objects.filter(
                order_item__order__number="853933", is_demo_completion=True
            ).exists():
                call_command("loaddata", str(completion_fixture), verbosity=0)
                self.stdout.write(self.style.SUCCESS("Финальное демо-предложение загружено."))

            invoice = Invoice.objects.get(order__number="853933")
            amount = sum(
                (
                    offer.line_total
                    for offer in OfferItem.objects.select_related("order_item").filter(
                        order_item__order__number="853933"
                    )
                ),
                Decimal("0.00"),
            )
            if (
                invoice.number != "DEMO-853933-FINAL"
                or invoice.amount != amount
                or invoice.pdf.name != "invoices/invoice-complete.pdf"
            ):
                invoice.number = "DEMO-853933-FINAL"
                invoice.amount = amount
                invoice.pdf.name = "invoices/invoice-complete.pdf"
                invoice.save(update_fields=["number", "amount", "pdf"])

        if not target_pdf.exists():
            target_pdf.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source_pdf, target_pdf)
            self.stdout.write("Финальный учебный PDF-счёт скопирован в media.")

"""Read-only API for the public training order."""
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order
from .presentation import DEMO_STATES, build_order_payload


class OrderDetailView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, number):
        demo_state = request.query_params.get("demo", "matching")
        if demo_state not in DEMO_STATES:
            return Response(
                {"detail": "Неизвестное состояние демо."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order = get_object_or_404(
            Order.objects.select_related("customer", "invoice").prefetch_related(
                "items__offer__product"
            ),
            number=number,
        )
        return Response(build_order_payload(order, demo_state))


class OrderInvoiceDownloadView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, number):
        if request.query_params.get("demo") != "offer_ready":
            raise Http404("Счёт доступен после завершения подбора.")
        order = get_object_or_404(Order.objects.select_related("invoice"), number=number)
        invoice = getattr(order, "invoice", None)
        if invoice is None or not invoice.pdf:
            raise Http404("Счёт не найден.")
        try:
            pdf_file = invoice.pdf.open("rb")
        except FileNotFoundError as exc:
            raise Http404("PDF-файл счёта не найден.") from exc
        return FileResponse(
            pdf_file,
            as_attachment=True,
            filename=f"invoice-{invoice.number}.pdf",
            content_type="application/pdf",
        )

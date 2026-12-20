from django.urls import path

from .views import OrderDetailView, OrderInvoiceDownloadView

urlpatterns = [
    path("orders/<str:number>/", OrderDetailView.as_view(), name="order-detail"),
    path(
        "orders/<str:number>/invoice/",
        OrderInvoiceDownloadView.as_view(),
        name="order-invoice-download",
    ),
]

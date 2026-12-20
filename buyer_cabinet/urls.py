"""URL configuration for buyer_cabinet."""
from django.urls import include, path

urlpatterns = [
    path("api/", include("orders.urls")),
]

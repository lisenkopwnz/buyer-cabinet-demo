"""ASGI config for buyer_cabinet."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "buyer_cabinet.settings")

application = get_asgi_application()

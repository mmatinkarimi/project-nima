from django.urls import path
from .consumers import OrderBookConsumer

websocket_urlpatterns = [
    path("ws/orderbook/", OrderBookConsumer.as_asgi()),
]
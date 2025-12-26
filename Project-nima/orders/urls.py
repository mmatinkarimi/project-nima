from django.urls import path
from .views import BuyOrderView, SellOrderView, OrderBookView

urlpatterns = [
    path('buy/', BuyOrderView.as_view(), name='buy-order'),
    path('sell/', SellOrderView.as_view(), name='sell-order'),
    path('orderbook/', OrderBookView.as_view(), name='order-book'),
]
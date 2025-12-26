from django.conf import settings
from django.db import models

User = settings.AUTH_USER_MODEL

class Order(models.Model):
    BUY = 'BUY'
    SELL = 'SELL'

    TYPES = [(BUY, 'Buy'), (SELL, 'Sell')]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order_type = models.CharField(max_length=4, choices=TYPES)

    price = models.DecimalField(max_digits=20, decimal_places=8)
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    remaining_amount = models.DecimalField(max_digits=20, decimal_places=8)

    is_filled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class Trade(models.Model):
    buy_order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='buy_trades')
    sell_order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='sell_trades')

    price = models.DecimalField(max_digits=20, decimal_places=8)
    amount = models.DecimalField(max_digits=20, decimal_places=8)

    created_at = models.DateTimeField(auto_now_add=True)
from orders.models import Order
from wallets.models import Wallet
from django.db import transaction
from .matching_engine import match_order

@transaction.atomic
def place_buy(user, price, amount):
    wallet = Wallet.objects.get(user=user)
    cost = price * amount

    if wallet.balance < cost:
        raise ValueError("Insufficient balance")

    wallet.balance -= cost
    wallet.save()

    order = Order.objects.create(
        user=user,
        order_type='BUY',
        price=price,
        amount=amount,
        remaining_amount=amount
    )

    match_order(order)
    return order


@transaction.atomic
def place_sell(user, price, amount):
    wallet = Wallet.objects.get(user=user)

    if wallet.balance < amount:
        raise ValueError("Insufficient asset")

    wallet.balance -= amount
    wallet.save()

    order = Order.objects.create(
        user=user,
        order_type='SELL',
        price=price,
        amount=amount,
        remaining_amount=amount
    )

    match_order(order)
    return order
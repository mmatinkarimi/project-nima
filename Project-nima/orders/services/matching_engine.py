from django.db import transaction
from orders.models import Order, Trade
from wallets.models import Wallet
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

@transaction.atomic
def match_order(new_order):

    if new_order.order_type == Order.BUY:
        matches = Order.objects.filter(
            order_type=Order.SELL,
            price__lte=new_order.price,
            is_filled=False
        ).order_by('price', 'created_at')
    else:
        matches = Order.objects.filter(
            order_type=Order.BUY,
            price__gte=new_order.price,
            is_filled=False
        ).order_by('-price', 'created_at')

    for order in matches:
        if new_order.remaining_amount <= 0:
            break

        traded = min(new_order.remaining_amount, order.remaining_amount)

        new_order.remaining_amount -= traded
        order.remaining_amount -= traded

        if order.remaining_amount == 0:
            order.is_filled = True
        if new_order.remaining_amount == 0:
            new_order.is_filled = True

        order.save()
        new_order.save()

        buyer = new_order.user if new_order.order_type == Order.BUY else order.user
        seller = order.user if new_order.order_type == Order.BUY else new_order.user

        buyer_wallet = Wallet.objects.get(user=buyer)
        seller_wallet = Wallet.objects.get(user=seller)

        buyer_wallet.balance += traded
        seller_wallet.balance += traded * order.price

        buyer_wallet.save()
        seller_wallet.save()

        Trade.objects.create(
            buy_order=new_order if new_order.order_type == Order.BUY else order,
            sell_order=new_order if new_order.order_type == Order.SELL else order,
            price=order.price,
            amount=traded
        )

    broadcast_orderbook()


def broadcast_orderbook():
    buys = Order.objects.filter(order_type='BUY', is_filled=False).order_by('-price')
    sells = Order.objects.filter(order_type='SELL', is_filled=False).order_by('price')

    data = {
        "buys": [{"price": str(o.price), "amount": str(o.remaining_amount)} for o in buys],
        "sells": [{"price": str(o.price), "amount": str(o.remaining_amount)} for o in sells],
    }

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "order_book",
        {"type": "send_orderbook", "data": data}
    )
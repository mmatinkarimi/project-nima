import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Order

class OrderBookConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        await self.channel_layer.group_add("order_book", self.channel_name)
        await self.accept()
        await self.send_orderbook_snapshot()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("order_book", self.channel_name)

    async def send_orderbook_snapshot(self):
        buys = Order.objects.filter(order_type='BUY', is_filled=False).order_by('-price')
        sells = Order.objects.filter(order_type='SELL', is_filled=False).order_by('price')

        await self.send(text_data=json.dumps({
            "buys": [{"price": str(o.price), "amount": str(o.remaining_amount)} for o in buys],
            "sells": [{"price": str(o.price), "amount": str(o.remaining_amount)} for o in sells],
        }))

    async def orderbook_update(self, event):
        await self.send(text_data=json.dumps(event["data"]))
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .serializers import OrderSerializer
from .models import Order
from .services.order_service import place_buy, place_sell


class BuyOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = OrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            order = place_buy(
                user=request.user,
                price=serializer.validated_data['price'],
                amount=serializer.validated_data['amount']
            )
        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "message": "Buy order placed",
            "order_id": order.id
        }, status=status.HTTP_201_CREATED)


class SellOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = OrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            order = place_sell(
                user=request.user,
                price=serializer.validated_data['price'],
                amount=serializer.validated_data['amount']
            )
        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "message": "Sell order placed",
            "order_id": order.id
        }, status=status.HTTP_201_CREATED)


class OrderBookView(APIView):
    """
    HTTP version of OrderBook (برای تست یا REST client)
    """
    def get(self, request):
        buys = Order.objects.filter(
            order_type='BUY',
            is_filled=False
        ).order_by('-price')

        sells = Order.objects.filter(
            order_type='SELL',
            is_filled=False
        ).order_by('price')

        return Response({
            "buys": [
                {"price": str(o.price), "amount": str(o.remaining_amount)}
                for o in buys
            ],
            "sells": [
                {"price": str(o.price), "amount": str(o.remaining_amount)}
                for o in sells
            ]
        })
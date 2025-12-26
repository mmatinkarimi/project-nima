from rest_framework import serializers

class OrderSerializer(serializers.Serializer):
    price = serializers.DecimalField(max_digits=20, decimal_places=8)
    amount = serializers.DecimalField(max_digits=20, decimal_places=8)
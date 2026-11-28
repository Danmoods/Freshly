from accounts.serializers import CustomerSerializer
from orders.serializers import OrderSerializer
from rest_framework import serializers
from orders.models import Order


class AdminOrderSerializer(OrderSerializer):

    customer = CustomerSerializer(read_only=True)

    class Meta(OrderSerializer.Meta):

        fields = [
            *OrderSerializer.Meta.fields,
            "customer"
        ]

        read_only_fields = fields

class AdminOrderStatusSerializer(serializers.Serializer):

    status = serializers.ChoiceField(
        choices=Order.Status.choices
    )
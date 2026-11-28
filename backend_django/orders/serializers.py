from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from rest_framework import serializers

from products.models import Product
from .models import Order, OrderItem


# Serialize individual order items

class OrderItemSerializer(serializers.ModelSerializer):

    product_id = serializers.IntegerField(read_only=True)

    class Meta:
        model = OrderItem

        fields = [
            "id",
            "product_id",
            "product_name",
            "quantity",
            "unit_price",
            "subtotal"
        ]


# Serialize complete orders

class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(
        many=True,
        read_only=True
    )

    has_feedback = serializers.SerializerMethodField()

    def get_has_feedback(self, obj):

        return hasattr(obj, "feedback")

    class Meta:

        model = Order

        fields = [
            "id",
            "event_date",
            "event_time",
            "delivery_date",
            "delivery_time",
            "delivery_address",
            "special_instructions",
            "total_amount",
            "status",
            "created_at",
            "items",
            "has_feedback"
        ]

        read_only_fields = fields


# Validate incoming shopping cart items

class OrderItemInputSerializer(serializers.Serializer):

    product_id = serializers.IntegerField(min_value=1)

    quantity = serializers.IntegerField(
        min_value=1,
        max_value=1000
    )


# Create customer orders

class OrderCreateSerializer(serializers.Serializer):

    event_date = serializers.DateField()

    event_time = serializers.TimeField(
        required=False,
        allow_null=True
    )

    delivery_date = serializers.DateField(
        required=False,
        allow_null=True
    )

    delivery_time = serializers.TimeField(
        required=False,
        allow_null=True
    )

    special_instructions = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=1000,
        default=""
    )

    delivery_address = serializers.CharField(
        min_length=5,
        max_length=1000
    )

    items = OrderItemInputSerializer(
        many=True,
        allow_empty=False,
        max_length=50
    )


    def validate_event_date(self, value):

        earliest_date = (
            timezone.localdate() + timedelta(days=2)
        )

        if value < earliest_date:

            raise serializers.ValidationError(
                "Orders must be placed at least "
                "two days before the event."
            )

        return value


    def validate_items(self, items):

        product_ids = [
            item["product_id"] for item in items
        ]

        if len(product_ids) != len(set(product_ids)):

            raise serializers.ValidationError(
                "Duplicate products are not allowed."
            )

        return items

    def validate(self, attrs):

        event_date = attrs["event_date"]

        event_time = attrs.get("event_time")

        delivery_date = (
            attrs.get("delivery_date") or event_date
        )

        delivery_time = attrs.get("delivery_time")

        earliest_date = (
            timezone.localdate() + timedelta(days=2)
        )

        errors = {}

        # Delivery must be booked in advance

        if delivery_date < earliest_date:

            errors["delivery_date"] = (
                "Delivery must be booked at least "
                "two days in advance."
            )

        # Delivery cannot happen after the event

        elif delivery_date > event_date:

            errors["delivery_date"] = (
                "Delivery cannot take place after the event date."
            )

        # Compare times when delivery and event
        # occur on the same day

        if (
            delivery_date == event_date
            and delivery_time is not None
            and event_time is not None
            and delivery_time > event_time
        ):

            errors["delivery_time"] = (
                "Delivery cannot take place after "
                "the event start time."
            )

        if errors:

            raise serializers.ValidationError(errors)

        attrs["delivery_date"] = delivery_date

        return attrs


    @transaction.atomic
    def create(self, validated_data):

        items = validated_data.pop("items")

        product_ids = [
            item["product_id"] for item in items
        ]

        products = {
            product.id: product
            for product in Product.objects
                .select_for_update()
                .filter(id__in=product_ids)
                .order_by("id")
        }

        total_amount = Decimal("0.00")

        order_items = []

        for item in items:

            product = products.get(item["product_id"])

            if product is None:

                raise serializers.ValidationError({
                    "items": "One of the products does not exist."
                })

            if not product.is_available:

                raise serializers.ValidationError({
                    "items": f"{product.name} is unavailable."
                })

            quantity = item["quantity"]

            subtotal = product.price * quantity

            total_amount += subtotal

            order_items.append(
                OrderItem(
                    product=product,
                    product_name=product.name,
                    quantity=quantity,
                    unit_price=product.price,
                    subtotal=subtotal
                )
            )

        if total_amount > Decimal("9999999999.99"):

            raise serializers.ValidationError({
                "items": "The order total exceeds the allowed limit."
            })

        order = Order.objects.create(
            total_amount=total_amount,
            **validated_data
        )

        for item in order_items:

            item.order = order

        OrderItem.objects.bulk_create(order_items)

        return order
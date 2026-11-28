from django.db import IntegrityError, transaction

from rest_framework import serializers

from orders.models import Order

from .models import Feedback

from accounts.serializers import CustomerSerializer


class FeedbackSerializer(serializers.ModelSerializer):

    order_id = serializers.IntegerField(read_only=True)

    customer_name = serializers.CharField(
        source="order.customer.full_name",
        read_only=True
    )

    class Meta:

        model = Feedback

        fields = [
            "id",
            "order_id",
            "customer_name",
            "rating",
            "comment",
            "created_at"
        ]

        read_only_fields = fields


class FeedbackCreateSerializer(serializers.Serializer):

    order_id = serializers.IntegerField(min_value=1)

    rating = serializers.IntegerField(
        min_value=1,
        max_value=5
    )

    comment = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=1000,
        default=""
    )

    def validate_order_id(self, value):

        customer = self.context["request"].user

        order = Order.objects.filter(
            pk=value,
            customer=customer
        ).first()

        if order is None:

            raise serializers.ValidationError(
                "Order not found."
            )

        if order.status != Order.Status.DELIVERED:

            raise serializers.ValidationError(
                "Only delivered orders can be reviewed."
            )

        if Feedback.objects.filter(order=order).exists():

            raise serializers.ValidationError(
                "You have already reviewed this order."
            )

        return value

    def create(self, validated_data):

        try:

            with transaction.atomic():

                return Feedback.objects.create(
                    **validated_data
                )

        except IntegrityError:

            if Feedback.objects.filter(
                order_id=validated_data["order_id"]
            ).exists():

                raise serializers.ValidationError({
                    "order_id": "This order already has feedback."
                })

            raise

class AdminFeedbackSerializer(FeedbackSerializer):

    customer = CustomerSerializer(
        source="order.customer",
        read_only=True
    )

    class Meta(FeedbackSerializer.Meta):

        fields = [
            *FeedbackSerializer.Meta.fields,
            "customer"
        ]

        read_only_fields = fields
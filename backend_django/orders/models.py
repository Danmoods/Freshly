from decimal import Decimal

from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator

from products.models import Product


class Order(models.Model):

    class Status(models.TextChoices):

        PENDING = "pending", "Pending"

        CONFIRMED = "confirmed", "Confirmed"

        PREPARING = "preparing", "Preparing"

        OUT_FOR_DELIVERY = "out_for_delivery", "Out for delivery"

        DELIVERED = "delivered", "Delivered"

        CANCELLED = "cancelled", "Cancelled"

        REJECTED = "rejected", "Rejected"


    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders"
    )

    event_date = models.DateField()

    event_time = models.TimeField(
        null=True,
        blank=True
    )

    delivery_date = models.DateField(
        null=True,
        blank=True
    )

    delivery_time = models.TimeField(
        null=True,
        blank=True
    )

    special_instructions = models.TextField(
        blank=True,
        default=""
    )

    delivery_address = models.TextField()

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[
            MinValueValidator(Decimal("0.00"))
        ]
    )

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )


    class Meta:

        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_amount__gte=0),
                name="order_total_non_negative"
            )
        ]


    def __str__(self):

        return f"Order #{self.pk}"


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items"
    )

    product_name = models.CharField(
        max_length=100
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ]
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ]
    )


    class Meta:

        ordering = ["id"]

        constraints = [

            models.CheckConstraint(
                condition=models.Q(quantity__gte=1),
                name="order_item_quantity_positive"
            ),

            models.CheckConstraint(
                condition=models.Q(unit_price__gt=0),
                name="order_item_price_positive"
            ),

            models.CheckConstraint(
                condition=models.Q(subtotal__gt=0),
                name="order_item_subtotal_positive"
            )

        ]


    def __str__(self):

        return f"{self.product_name} x {self.quantity}"
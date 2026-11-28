from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Product(models.Model):

    name = models.CharField(max_length=100)

    description = models.TextField(
        blank=True,
        null=True
    )

    category = models.CharField(max_length=50)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ]
    )

    size = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    image_url = models.CharField(
        max_length=500,
        blank=True,
        null=True
    )

    is_available = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )


    class Meta:

        ordering = ["id"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gt=0),
                name="product_price_positive"
            )
        ]


    def __str__(self):

        return self.name
from django.db import models
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator
)

from orders.models import Order


class Feedback(models.Model):

    order = models.OneToOneField(
        Order,
        on_delete=models.PROTECT,
        related_name="feedback"
    )

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    comment = models.TextField(
        blank=True,
        default=""
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    rating__gte=1,
                    rating__lte=5
                ),
                name="feedback_rating_valid"
            )
        ]

    def __str__(self):

        return f"Order #{self.order_id} - {self.rating}/5"
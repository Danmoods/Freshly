import re

from django.core.validators import URLValidator
from django.core.exceptions import ValidationError

from rest_framework import serializers

from .models import Product


class ProductSerializer(serializers.ModelSerializer):

    class Meta:

        model = Product

        fields = [
            "id",
            "name",
            "description",
            "category",
            "price",
            "size",
            "image_url",
            "is_available",
            "created_at"
        ]

        read_only_fields = [
            "id",
            "created_at"
        ]


    def validate_name(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                "Product name is required."
            )

        return value


    def validate_category(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                "Product category is required."
            )

        return value


    def validate_image_url(self, value):

        if not value:
            return None

        value = value.strip()

        # Accept our React product images

        if re.fullmatch(
            r"/images/[a-zA-Z0-9_-]+\.(jpg|jpeg|png|webp)",
            value,
            flags=re.IGNORECASE
        ):

            return value


        # Accept external HTTPS image URLs

        validator = URLValidator(schemes=["https"])

        try:

            validator(value)

        except ValidationError:

            raise serializers.ValidationError(
                "Use a valid HTTPS URL or a local /images/ path."
            )

        return value
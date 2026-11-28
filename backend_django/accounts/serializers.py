from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.contrib.auth import authenticate

from rest_framework import serializers

from .models import Customer
from .utils import normalize_phone_number


class CustomerSerializer(serializers.ModelSerializer):

    role = serializers.CharField(read_only=True)

    created_at = serializers.DateTimeField(
        source="date_joined",
        read_only=True
    )

    class Meta:

        model = Customer

        fields = [
            "id",
            "full_name",
            "phone_number",
            "role",
            "is_active",
            "created_at"
        ]

        read_only_fields = fields


class CustomerRegistrationSerializer(serializers.Serializer):

    full_name = serializers.CharField(
        max_length=150
    )

    phone_number = serializers.CharField(
        max_length=40
    )

    password = serializers.CharField(
        write_only=True,
        min_length=12,
        max_length=128,
        trim_whitespace=False
    )


    def validate_full_name(self, value):

        value = value.strip()

        if not value:

            raise serializers.ValidationError(
                "Full name is required."
            )

        return value


    def validate_phone_number(self, value):

        try:

            phone_number = normalize_phone_number(value)

        except ValidationError as error:

            raise serializers.ValidationError(
                error.messages
            )

        if Customer.objects.filter(
            phone_number=phone_number
        ).exists():

            raise serializers.ValidationError(
                "An account with this phone number already exists."
            )

        return phone_number


    def validate(self, attrs):

        customer = Customer(
            full_name=attrs["full_name"],
            phone_number=attrs["phone_number"]
        )

        try:

            validate_password(
                attrs["password"],
                user=customer
            )

        except ValidationError as error:

            raise serializers.ValidationError({
                "password": error.messages
            })

        return attrs


    def create(self, validated_data):

        try:

            with transaction.atomic():

                return Customer.objects.create_user(
                    full_name=validated_data["full_name"],
                    phone_number=validated_data["phone_number"],
                    password=validated_data["password"],
                    is_staff=False,
                    is_superuser=False
                )

        except IntegrityError:

            if Customer.objects.filter(
                phone_number=validated_data["phone_number"]
            ).exists():

                raise serializers.ValidationError({
                    "phone_number":
                        "An account with this phone number already exists."
                })

            raise


class LoginSerializer(serializers.Serializer):

    phone_number = serializers.CharField(
        max_length=40
    )

    password = serializers.CharField(
        write_only=True,
        max_length=128,
        trim_whitespace=False
    )

    def validate_phone_number(self, value):

        try:

            return normalize_phone_number(value)

        except ValidationError as error:

            raise serializers.ValidationError(
                error.messages
            )

    def validate(self, attrs):

        customer = authenticate(
            request=self.context.get("request"),
            phone_number=attrs["phone_number"],
            password=attrs["password"]
        )

        if customer is None:

            raise serializers.ValidationError({
                "error": "Invalid phone number or password."
            })

        attrs["customer"] = customer

        return attrs
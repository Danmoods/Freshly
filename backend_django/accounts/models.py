import hashlib
import secrets

from datetime import timedelta

from django.conf import settings
from django.utils import timezone


from django.db import models

from django.contrib.auth.models import AbstractUser

from .managers import CustomerManager
from .utils import normalize_phone_number


class Customer(AbstractUser):

    # Remove unnecessary default fields

    username = None

    email = None

    first_name = None

    last_name = None


    # FRESHLY customer fields

    full_name = models.CharField(
        max_length=150
    )

    phone_number = models.CharField(
        max_length=13,
        unique=True
    )


    # Custom authentication configuration

    USERNAME_FIELD = "phone_number"

    REQUIRED_FIELDS = ["full_name"]

    objects = CustomerManager()


    @property
    def role(self):

        return "admin" if self.is_staff else "customer"


    @property
    def created_at(self):

        return self.date_joined


    def get_full_name(self):

        return self.full_name


    def get_short_name(self):

        return self.full_name.split()[0]


    def save(self, *args, **kwargs):

        self.phone_number = normalize_phone_number(
            self.phone_number
        )

        super().save(*args, **kwargs)


    def __str__(self):

        return self.full_name

def hash_token(raw_token):

    return hashlib.sha256(
    raw_token.encode("utf-8")
    ).hexdigest()


class AuthToken(models.Model):

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="auth_tokens"
    )

    token_hash = models.CharField(
        max_length=64,
        unique=True
    )

    auth_hash = models.CharField(
        max_length=64
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    expires_at = models.DateTimeField()

    revoked_at = models.DateTimeField(
        null=True,
        blank=True
    )


    @classmethod
    def issue(cls, customer):

        raw_token = secrets.token_urlsafe(32)

        token = cls.objects.create(
            customer=customer,
            token_hash=hash_token(raw_token),
            auth_hash=customer.get_session_auth_hash(),
            expires_at=timezone.now() + timedelta(hours=24)
        )

        return raw_token, token


    @property
    def is_valid(self):

        return (
            self.revoked_at is None
            and self.expires_at > timezone.now()
            and self.customer.is_active
            and secrets.compare_digest(
                self.auth_hash,
                self.customer.get_session_auth_hash()
            )
        )


    def revoke(self):

        self.revoked_at = timezone.now()

        self.save(
            update_fields=["revoked_at"]
        )


    def __str__(self):

        return f"Authentication token #{self.pk}"
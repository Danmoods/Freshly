from django.contrib.auth.models import BaseUserManager

from .utils import normalize_phone_number


class CustomerManager(BaseUserManager):

    use_in_migrations = True

    def create_user(
        self,
        phone_number,
        full_name,
        password=None,
        **extra_fields
    ):

        phone_number = normalize_phone_number(
            phone_number
        )

        if not full_name or not full_name.strip():

            raise ValueError("Full name is required.")

        if not password:

            raise ValueError("Password is required.")

        customer = self.model(
            phone_number=phone_number,
            full_name=full_name.strip(),
            **extra_fields
        )

        customer.set_password(password)

        customer.save(using=self._db)

        return customer


    def create_superuser(
        self,
        phone_number,
        full_name,
        password=None,
        **extra_fields
    ):

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:

            raise ValueError(
                "Superuser must have is_staff=True."
            )

        if extra_fields.get("is_superuser") is not True:

            raise ValueError(
                "Superuser must have is_superuser=True."
            )

        return self.create_user(
            phone_number,
            full_name,
            password,
            **extra_fields
        )
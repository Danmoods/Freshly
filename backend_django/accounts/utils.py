import re

from django.core.exceptions import ValidationError


def normalize_phone_number(phone_number):

    if not isinstance(phone_number, str):
        raise ValidationError("A phone number is required.")

    phone_number = re.sub(
        r"[\s-]",
        "",
        phone_number.strip()
    )

    if phone_number.startswith("+"):
        phone_number = phone_number[1:]

    if re.fullmatch(r"0[17]\d{8}", phone_number):

        phone_number = "254" + phone_number[1:]

    if not re.fullmatch(r"254[17][0-9]{8}", phone_number):

        raise ValidationError(
            "Enter a valid Kenyan phone number."
        )

    return "+" + phone_number
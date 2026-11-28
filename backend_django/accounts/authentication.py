from rest_framework.authentication import (
    BaseAuthentication,
    get_authorization_header
)

from rest_framework.exceptions import AuthenticationFailed

from .models import AuthToken, hash_token


class BearerAuthentication(BaseAuthentication):

    def authenticate(self, request):

        header = get_authorization_header(request).split()

        if not header:

            return None

        if header[0].lower() != b"bearer":

            return None

        if len(header) != 2:

            raise AuthenticationFailed(
                "Invalid authorization header."
            )

        try:

            raw_token = header[1].decode("ascii")

        except UnicodeError:

            raise AuthenticationFailed(
                "Invalid authentication token."
            )

        if len(raw_token) != 43:

            raise AuthenticationFailed(
                "Invalid authentication token."
            )

        token = AuthToken.objects.select_related(
            "customer"
        ).filter(
            token_hash=hash_token(raw_token)
        ).first()

        if token is None or not token.is_valid:

            raise AuthenticationFailed(
                "Invalid, expired or revoked authentication token."
            )

        return token.customer, token


    def authenticate_header(self, request):

        return "Bearer"
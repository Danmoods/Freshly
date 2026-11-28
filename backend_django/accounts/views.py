from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import AuthToken
from .authentication import BearerAuthentication

from .serializers import (
    CustomerSerializer,
    CustomerRegistrationSerializer,
    LoginSerializer
)


# Customer registration

class CustomerRegistrationView(generics.CreateAPIView):

    serializer_class = CustomerRegistrationSerializer

    permission_classes = [AllowAny]

    authentication_classes = []

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        customer = serializer.save()

        return Response(
            {
                "message": "Customer registered successfully",
                "customer": CustomerSerializer(customer).data
            },
            status=status.HTTP_201_CREATED
        )


# Customer and administrator login

class LoginView(APIView):

    permission_classes = [AllowAny]

    authentication_classes = []

    def post(self, request):

        serializer = LoginSerializer(
            data=request.data,
            context={"request": request}
        )

        if not serializer.is_valid():

            if "error" in serializer.errors:

                return Response(
                    {
                        "error": "Invalid phone number or password."
                    },
                    status=status.HTTP_401_UNAUTHORIZED,
                    headers={"WWW-Authenticate": "Bearer"}
                )

            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        customer = serializer.validated_data["customer"]

        raw_token, token = AuthToken.issue(customer)

        return Response(
            {
                "message": "Login successful",
                "token": raw_token,
                "expires_at": token.expires_at.isoformat(),
                "customer": CustomerSerializer(customer).data
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": "no-store"}
        )


# Retrieve the currently authenticated customer

class CurrentCustomerView(APIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAuthenticated]

    def get(self, request):

        return Response(
            {
                "customer": CustomerSerializer(
                    request.user
                ).data
            },
            status=status.HTTP_200_OK,
            headers={"Cache-Control": "no-store"}
        )


# Logout and revoke authentication token

class LogoutView(APIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAuthenticated]

    def post(self, request):

        request.auth.revoke()

        return Response(
            {
                "message": "Logged out successfully"
            },
            status=status.HTTP_200_OK
        )
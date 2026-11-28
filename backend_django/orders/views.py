from rest_framework import generics, status

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import NotFound

from accounts.authentication import BearerAuthentication
from accounts.permissions import IsCustomer

from .models import Order

from .serializers import (
    OrderSerializer,
    OrderCreateSerializer
)

from datetime import timedelta
from django.utils import timezone
from rest_framework.permissions import AllowAny


# Create orders and retrieve customer order history

class OrderListView(generics.ListCreateAPIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsCustomer]

    pagination_class = None


    def get_queryset(self):

        return Order.objects.filter(
            customer=self.request.user
        ).prefetch_related("items")


    def get_serializer_class(self):

        if self.request.method == "POST":

            return OrderCreateSerializer

        return OrderSerializer


    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        order = serializer.save(
            customer=request.user
        )

        return Response(
            {
                "message": "Order placed successfully",
                "order": OrderSerializer(order).data
            },
            status=status.HTTP_201_CREATED
        )


# Retrieve a specific customer order

class OrderDetailView(generics.RetrieveAPIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsCustomer]

    serializer_class = OrderSerializer


    def get_queryset(self):

        return Order.objects.filter(
            customer=self.request.user
        ).prefetch_related("items")


# Cancel a pending order

class OrderCancelView(APIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsCustomer]


    def patch(self, request, pk):

        orders = Order.objects.filter(
            pk=pk,
            customer=request.user
        )

        if not orders.exists():

            raise NotFound("Order not found.")

        updated = orders.filter(
            status=Order.Status.PENDING
        ).update(
            status=Order.Status.CANCELLED
        )

        if not updated:

            return Response(
                {
                    "error": "Only pending orders can be cancelled"
                },
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            {
                "message": "Order cancelled successfully",
                "order_id": pk,
                "status": Order.Status.CANCELLED
            },
            status=status.HTTP_200_OK
        )

class BookingInfoView(APIView):

    authentication_classes = []

    permission_classes = [AllowAny]

    def get(self, request):

        today = timezone.localdate()

        minimum_date = today + timedelta(days=2)

        return Response({
            "current_date": today.isoformat(),

            "minimum_delivery_date": minimum_date.isoformat(),

            "advance_booking_days": 2,

            "timezone": "Africa/Nairobi"
        })
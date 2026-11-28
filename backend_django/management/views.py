from decimal import Decimal

from django.db.models import Count, Sum, Q

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics, serializers, status

from accounts.models import Customer
from accounts.authentication import BearerAuthentication
from accounts.permissions import IsAdministrator

from products.models import Product
from orders.models import Order

from .serializers import AdminOrderSerializer

from django.shortcuts import get_object_or_404
from django.db.models.functions import Coalesce

from accounts.serializers import CustomerSerializer
from orders.services import can_transition

from .serializers import AdminOrderStatusSerializer

from django.db.models import Avg

from feedback.models import Feedback
from feedback.serializers import FeedbackSerializer

from feedback.serializers import AdminFeedbackSerializer


class AdminDashboardView(APIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]


    def get(self, request):

        order_stats = Order.objects.aggregate(

            total_orders=Count("id"),

            pending_orders=Count(
                "id",
                filter=Q(status=Order.Status.PENDING)
            ),

            confirmed_orders=Count(
                "id",
                filter=Q(status=Order.Status.CONFIRMED)
            ),

            preparing_orders=Count(
                "id",
                filter=Q(status=Order.Status.PREPARING)
            ),

            out_for_delivery=Count(
                "id",
                filter=Q(
                    status=Order.Status.OUT_FOR_DELIVERY
                )
            ),

            delivered_orders=Count(
                "id",
                filter=Q(status=Order.Status.DELIVERED)
            ),

            cancelled_orders=Count(
                "id",
                filter=Q(status=Order.Status.CANCELLED)
            ),

            rejected_orders=Count(
                "id",
                filter=Q(status=Order.Status.REJECTED)
            ),

            delivered_order_value=Sum(
                "total_amount",
                filter=Q(status=Order.Status.DELIVERED)
            )
        )

        delivered_value = (
            order_stats["delivered_order_value"]
            or Decimal("0.00")
        )

        order_stats["delivered_order_value"] = format(
            delivered_value,
            ".2f"
        )

        dashboard = {

            "total_customers": Customer.objects.filter(
                is_staff=False
            ).count(),

            "total_products": Product.objects.count(),

            "available_products": Product.objects.filter(
                is_available=True
            ).count(),

            **order_stats
        }

        return Response(
            dashboard,
            status=status.HTTP_200_OK
        )


class AdminOrderListView(generics.ListAPIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]

    serializer_class = AdminOrderSerializer

    pagination_class = None


    def get_queryset(self):

        queryset = Order.objects.select_related(
            "customer"
        ).prefetch_related(
            "items"
        )

        order_status = self.request.query_params.get(
            "status"
        )

        search = self.request.query_params.get(
            "search", ""
        ).strip()


        # Filter orders by status

        if order_status:

            if order_status not in Order.Status.values:

                raise serializers.ValidationError({
                    "status": "Invalid order status."
                })

            queryset = queryset.filter(
                status=order_status
            )


        # Search customer and delivery information

        if search:

            condition = (

                Q(customer__full_name__icontains=search)

                | Q(customer__phone_number__icontains=search)

                | Q(delivery_address__icontains=search)
            )

            if search.isascii() and search.isdecimal() and len(search) <= 18:

                condition |= Q(pk=int(search))

            queryset = queryset.filter(condition)


        return queryset.order_by(
            "-created_at", "-id"
        )


class AdminOrderDetailView(generics.RetrieveAPIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]

    serializer_class = AdminOrderSerializer

    queryset = Order.objects.select_related(
        "customer"
    ).prefetch_related(
        "items"
    )  

class AdminOrderStatusView(APIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]

    def patch(self, request, pk):

        order = get_object_or_404(
            Order, pk=pk
        )

        serializer = AdminOrderStatusSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data["status"]

        current_status = order.status

        if not can_transition(
            current_status, new_status
        ):

            return Response(
                {
                    "error": (
                        f"Cannot change order status from "
                        f"{current_status} to {new_status}."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        updated = Order.objects.filter(
            pk=pk,
            status=current_status
        ).update(
            status=new_status
        )

        if not updated:

            return Response(
                {
                    "error": (
                        "The order status has changed. "
                        "Refresh and try again."
                    )
                },
                status=status.HTTP_409_CONFLICT
            )

        order.refresh_from_db()

        return Response(
            {
                "message": "Order status updated successfully",
                "order": AdminOrderSerializer(order).data
            },
            status=status.HTTP_200_OK
        )

class AdminCustomerListView(generics.ListAPIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]

    serializer_class = CustomerSerializer

    pagination_class = None

    def get_queryset(self):

        queryset = Customer.objects.filter(
            is_staff=False
        )

        search = self.request.query_params.get(
            "search", ""
        ).strip()

        if search:

            queryset = queryset.filter(

                Q(full_name__icontains=search)

                | Q(phone_number__icontains=search)
            )

        return queryset.order_by("-date_joined")

class AdminCustomerDetailView(generics.RetrieveAPIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]

    serializer_class = CustomerSerializer

    queryset = Customer.objects.filter(
        is_staff=False
    )

class AdminDeliveryListView(generics.ListAPIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]

    serializer_class = AdminOrderSerializer

    pagination_class = None

    def get_queryset(self):

        queryset = Order.objects.filter(
            status__in=[
                Order.Status.PENDING,
                Order.Status.CONFIRMED,
                Order.Status.PREPARING,
                Order.Status.OUT_FOR_DELIVERY
            ]
        ).select_related(
            "customer"
        ).prefetch_related(
            "items"
        ).annotate(
            scheduled_date=Coalesce(
                "delivery_date",
                "event_date"
            )
        )

        delivery_date = self.request.query_params.get(
            "date"
        )

        if delivery_date:

            parsed_date = serializers.DateField().run_validation(
                delivery_date
            )

            queryset = queryset.filter(
                scheduled_date=parsed_date
            )

        return queryset.order_by(
            "scheduled_date",
            "delivery_time",
            "id"
        )

class AdminFeedbackView(APIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]

    def get(self, request):

        reviews = Feedback.objects.select_related(
            "order__customer"
        ).order_by("-created_at")

        return Response(
            AdminFeedbackSerializer(
                reviews,
                many=True
            ).data
        )


class AdminFeedbackStatsView(APIView):

    authentication_classes = [BearerAuthentication]

    permission_classes = [IsAdministrator]

    def get(self, request):

        stats = Feedback.objects.aggregate(
            total_reviews=Count("id"),
            average_rating=Avg("rating")
        )

        total_reviews = stats["total_reviews"]

        average_rating = stats["average_rating"]

        rating_counts = (
            Feedback.objects.order_by()
            .values("rating")
            .annotate(count=Count("id"))
        )

        distribution = {
            str(rating): 0
            for rating in range(1, 6)
        }

        for row in rating_counts:

            distribution[str(row["rating"])] = row["count"]

        positive_reviews = (
            distribution["4"] +
            distribution["5"]
        )

        positive_percentage = (
            round(
                positive_reviews / total_reviews * 100,
                2
            )
            if total_reviews else None
        )

        return Response({

            "total_reviews": total_reviews,

            "average_rating": (
                round(float(average_rating), 2)
                if average_rating is not None
                else None
            ),

            "rating_distribution": distribution,

            "positive_feedback_percentage": positive_percentage
        })
from django.urls import path

from .views import (
    AdminDashboardView,
    AdminOrderListView,
    AdminOrderDetailView,
    AdminOrderStatusView,
    AdminCustomerListView,
    AdminCustomerDetailView,
    AdminDeliveryListView,
    AdminFeedbackView,
    AdminFeedbackStatsView,
)


urlpatterns = [

    path(
        "dashboard",
        AdminDashboardView.as_view(),
        name="admin-dashboard"
    ),

    path(
        "orders",
        AdminOrderListView.as_view(),
        name="admin-orders"
    ),

    path(
        "orders/<int:pk>",
        AdminOrderDetailView.as_view(),
        name="admin-order-detail"
    ),

    path(
        "orders/<int:pk>/status",
        AdminOrderStatusView.as_view(),
        name="admin-order-status"
    ),

    path(
        "customers",
        AdminCustomerListView.as_view(),
        name="admin-customers"
    ),

    path(
        "customers/<int:pk>",
        AdminCustomerDetailView.as_view(),
        name="admin-customer-detail"
    ),

    path(
        "deliveries",
        AdminDeliveryListView.as_view(),
        name="admin-deliveries"
    ),

    path(
        "feedback",
        AdminFeedbackView.as_view(),
        name="admin-feedback"
    ),

    path(
        "feedback/stats",
        AdminFeedbackStatsView.as_view(),
        name="admin-feedback-stats"
    ),

]
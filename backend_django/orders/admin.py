from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):

    model = OrderItem

    extra = 0

    can_delete = False

    readonly_fields = [
        "product",
        "product_name",
        "quantity",
        "unit_price",
        "subtotal"
    ]

    def has_add_permission(self, request, obj=None):

        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = [
    "id",
    "customer",
    "event_date",
    "event_time",
    "delivery_date",
    "delivery_time",
    "total_amount",
    "status",
    "created_at"
   ]

    list_filter = [
        "status",
        "event_date",
        "delivery_date",
        "created_at"
    ]

    search_fields = [
        "customer__full_name",
        "customer__phone_number",
        "delivery_address",
        "=id"
    ]

    readonly_fields = [
    "customer",
    "event_date",
    "event_time",
    "delivery_date",
    "delivery_time",
    "delivery_address",
    "special_instructions",
    "total_amount",
    "status",
    "created_at"
    ]

    inlines = [OrderItemInline]

    ordering = ["-created_at"]

    list_per_page = 20

    actions = None

    def has_add_permission(self, request):

        return False

    def has_delete_permission(self, request, obj=None):

        return False
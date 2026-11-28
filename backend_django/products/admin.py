from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "name",
        "category",
        "price",
        "size",
        "is_available",
        "created_at"
    ]

    list_filter = [
        "category",
        "is_available"
    ]

    search_fields = [
        "name",
        "description",
        "category"
    ]

    list_editable = [
        "price",
        "is_available"
    ]

    readonly_fields = [
        "created_at"
    ]

    ordering = ["id"]

    list_per_page = 20

    actions = None

    def has_delete_permission(self, request, obj=None):

        return False
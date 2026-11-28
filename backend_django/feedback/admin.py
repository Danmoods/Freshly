from django.contrib import admin

from .models import Feedback


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "order",
        "rating",
        "created_at"
    ]

    list_filter = [
        "rating",
        "created_at"
    ]

    search_fields = [
        "order__customer__full_name",
        "comment"
    ]

    readonly_fields = [
        "order",
        "rating",
        "comment",
        "created_at"
    ]

    actions = None

    def has_add_permission(self, request):

        return False

    def has_delete_permission(self, request, obj=None):

        return False
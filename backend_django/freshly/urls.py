from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse


def home(request):

    return JsonResponse({
        "message": "Welcome to Juice Merchant Django API",
        "status": "success",
        "version": "2.0"
    })


urlpatterns = [

    path("", home),

    path("django-admin/", admin.site.urls),

    path("products/", include("products.urls")),

    path("customers/", include("accounts.urls")),

    path("auth/", include("accounts.auth_urls")),

    path("orders/", include("orders.urls")),

    path("admin/", include("management.urls")),
    path("feedback/", include("feedback.urls")),

]
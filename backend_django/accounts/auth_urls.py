from django.urls import path

from .views import (
    LoginView,
    CurrentCustomerView,
    LogoutView
)


urlpatterns = [

    path(
        "login",
        LoginView.as_view(),
        name="login"
    ),

    path(
        "me",
        CurrentCustomerView.as_view(),
        name="current-customer"
    ),

    path(
        "logout",
        LogoutView.as_view(),
        name="logout"
    ),

]
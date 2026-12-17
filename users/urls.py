"""Defines URL patterns for users."""

from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "users"
urlpatterns = [
    # Login page
    path("login/", auth_views.LoginView.as_view(
        template_name="users/login.html",
        redirect_authenticated_user=True,
    ), name="login"),
    # Logout page (POST only)
    path("logout/", auth_views.LogoutView.as_view(
        http_method_names=["post"],
    ), name="logout"),
    # Registration page
    path("register/", views.register, name="register"),
]

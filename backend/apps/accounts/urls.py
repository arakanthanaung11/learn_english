from django.urls import path

from .views import (
    DeviceDetailView,
    DeviceListCreateView,
    EmailResendView,
    EmailVerifyView,
    LoginView,
    LogoutView,
    MeProfileView,
    MeSettingsView,
    MeView,
    PasswordChangeView,
    PasswordResetConfirmView,
    PasswordResetView,
    RegisterView,
    TokenRefreshView,
)

app_name = "accounts"

urlpatterns = [
    # Day 6 auth
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path(
        "password/change/",
        PasswordChangeView.as_view(),
        name="password-change",
    ),
    path(
        "password/reset/",
        PasswordResetView.as_view(),
        name="password-reset",
    ),
    path(
        "password/reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="password-reset-confirm",
    ),
    path("email/verify/", EmailVerifyView.as_view(), name="email-verify"),
    path(
        "email/verification/resend/",
        EmailResendView.as_view(),
        name="email-verification-resend",
    ),
    # Day 5 user management
    path("me/", MeView.as_view(), name="me"),
    path("me/profile/", MeProfileView.as_view(), name="me-profile"),
    path("me/settings/", MeSettingsView.as_view(), name="me-settings"),
    path("devices/", DeviceListCreateView.as_view(), name="devices"),
    path(
        "devices/<uuid:device_pk>/",
        DeviceDetailView.as_view(),
        name="device-detail",
    ),
]

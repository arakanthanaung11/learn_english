from django.urls import path

from .views import (
    DeviceDetailView,
    DeviceListCreateView,
    MeProfileView,
    MeSettingsView,
    MeView,
)

app_name = "accounts"

urlpatterns = [
    path("me/", MeView.as_view(), name="me"),
    path("me/profile/", MeProfileView.as_view(), name="me-profile"),
    path("me/settings/", MeSettingsView.as_view(), name="me-settings"),
    path("devices/", DeviceListCreateView.as_view(), name="devices"),
    path("devices/<uuid:device_pk>/", DeviceDetailView.as_view(), name="device-detail"),
]

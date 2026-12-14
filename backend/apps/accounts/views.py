"""Authenticated user-management API foundation (/api/v1/accounts/).

Session authentication from Day 4; JWT arrives Day 6. Every endpoint
requires an active account and only ever touches request.user's rows.
"""

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from rest_framework.views import APIView

from . import services
from .models import UserDevice
from .permissions import IsActiveAccount
from .serializers import (
    UserDeviceSerializer,
    UserProfileSerializer,
    UserSerializer,
    UserSettingsSerializer,
)

PERMISSIONS = [IsAuthenticated, IsActiveAccount]


@extend_schema(summary="Current user", responses={200: UserSerializer})
class MeView(APIView):
    permission_classes = PERMISSIONS

    def get(self, request):
        services.ensure_user_defaults(request.user)
        return Response(UserSerializer(request.user).data)


@extend_schema(summary="Update current user profile",
               request=UserProfileSerializer, responses={200: UserProfileSerializer})
class MeProfileView(APIView):
    permission_classes = PERMISSIONS

    def patch(self, request):
        services.ensure_user_defaults(request.user)
        serializer = UserProfileSerializer(
            request.user.profile, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


@extend_schema(summary="Current user settings",
               responses={200: UserSettingsSerializer})
class MeSettingsView(APIView):
    permission_classes = PERMISSIONS

    def get(self, request):
        services.ensure_user_defaults(request.user)
        return Response(UserSettingsSerializer(request.user.settings).data)

    def patch(self, request):
        services.ensure_user_defaults(request.user)
        serializer = UserSettingsSerializer(
            request.user.settings, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


@extend_schema(summary="Own devices", responses={200: UserDeviceSerializer(many=True)})
class DeviceListCreateView(GenericAPIView):
    permission_classes = PERMISSIONS

    def get(self, request):
        devices = UserDevice.objects.filter(user=request.user)
        page = self.paginate_queryset(devices)
        if page is not None:
            return self.get_paginated_response(
                UserDeviceSerializer(page, many=True).data
            )
        return Response(UserDeviceSerializer(devices, many=True).data)

    def post(self, request):
        serializer = UserDeviceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        device, created = services.register_device(
            user=request.user,
            device_id=data["device_id"],
            platform=data["platform"],
            device_name=data.get("device_name", ""),
            app_version=data.get("app_version", ""),
            os_version=data.get("os_version", ""),
            push_notification_token=data.get("push_notification_token", ""),
        )
        return Response(
            UserDeviceSerializer(device).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


@extend_schema(summary="Deactivate own device", responses={204: None})
class DeviceDetailView(APIView):
    permission_classes = PERMISSIONS

    def delete(self, request, device_pk):
        # Ownership-scoped: another user's device is indistinguishable
        # from a missing one (404), never 403-with-details.
        if not services.deactivate_device(user=request.user, device_id=device_pk):
            return Response(
                {"error": {"code": "not_found", "message": "Device not found.", "details": {}}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

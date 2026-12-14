"""Accounts API (/api/v1/accounts/): Day 5 user management + Day 6 auth.

JWT Bearer is the primary authentication; SessionAuthentication is
retained for admin/browsable development. Public auth endpoints are
explicitly AllowAny with no authentication classes (a stale/invalid
Bearer header must not block login/refresh) and scoped throttling.
Protected endpoints require an active account and only ever touch
request.user's rows. Logic lives in services.py; views stay thin.

Responses return resource/token payloads directly; errors use the
Day 4 envelope {"error": {"code", "message", "details"}}.
"""

import uuid

from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import UserDevice
from .permissions import IsActiveAccount
from .serializers import (
    DetailSerializer,
    EmailResendSerializer,
    EmailVerifySerializer,
    LoginResponseSerializer,
    LoginSerializer,
    LogoutSerializer,
    MeUpdateSerializer,
    PasswordChangeSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RefreshTokenRequestSerializer,
    RegisterSerializer,
    TokenPairSerializer,
    UserDeviceSerializer,
    UserProfileSerializer,
    UserSerializer,
    UserSettingsSerializer,
)
from .throttling import (
    EmailResendThrottle,
    LoginThrottle,
    PasswordResetThrottle,
    RefreshThrottle,
    RegisterThrottle,
)

PERMISSIONS = [IsAuthenticated, IsActiveAccount]

GENERIC_RESET_DETAIL = (
    "If an account with this email exists, a password reset link "
    "has been sent."
)
GENERIC_RESEND_DETAIL = (
    "If an unverified account with this email exists, a verification "
    "link has been sent."
)


def _raise_as_validation_error(exc):
    """Convert a Django ValidationError from services to DRF's, so the
    Day 4 envelope renders field details consistently."""
    if hasattr(exc, "message_dict"):
        raise ValidationError(exc.message_dict)
    raise ValidationError(list(exc.messages))


@extend_schema(
    tags=["Accounts"],
    summary="Register a new account",
    description=(
        "Creates an active account (email_verified_at=null) with "
        "profile, settings, and the student role, and sends a "
        "verification email. No JWT is issued; sign in via login/. "
        "Privileged fields (role, is_staff, ...) are rejected."
    ),
    request=RegisterSerializer,
    responses={201: UserSerializer, 400: DetailSerializer,
               429: DetailSerializer},
    auth=[],
)
class RegisterView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [RegisterThrottle]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            user = services.register_user(
                email=data["email"],
                password=data["password"],
                first_name=data["first_name"],
                last_name=data["last_name"],
            )
        except DjangoValidationError as exc:
            _raise_as_validation_error(exc)
        return Response(
            UserSerializer(user).data, status=status.HTTP_201_CREATED
        )


@extend_schema(
    tags=["Accounts"],
    summary="Log in with email and password",
    description=(
        "Returns an access token (15 min), a rotating refresh token "
        "(7 days), and the safe user payload. Invalid credentials "
        "return a generic 401 that does not reveal account existence."
    ),
    request=LoginSerializer,
    responses={200: LoginResponseSerializer, 400: DetailSerializer,
               401: DetailSerializer, 403: DetailSerializer,
               429: DetailSerializer},
    auth=[],
)
class LoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottle]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ip, user_agent = services.extract_request_metadata(request)
        user, access, refresh = services.login_user(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            ip_address=ip,
            user_agent=user_agent,
        )
        return Response(
            {
                "access": access,
                "refresh": refresh,
                "user": UserSerializer(user).data,
            }
        )


@extend_schema(
    tags=["Accounts"],
    summary="Refresh access token (rotates refresh token)",
    description=(
        "Blacklists the presented refresh token and returns a new "
        "access+refresh pair in the same session family. Reusing a "
        "rotated/revoked token revokes the whole family."
    ),
    request=RefreshTokenRequestSerializer,
    responses={200: TokenPairSerializer, 400: DetailSerializer,
               401: DetailSerializer, 403: DetailSerializer,
               429: DetailSerializer},
    auth=[],
)
class TokenRefreshView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [RefreshThrottle]

    def post(self, request):
        serializer = RefreshTokenRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ip, user_agent = services.extract_request_metadata(request)
        _user, access, refresh = services.rotate_refresh_token(
            serializer.validated_data["refresh"],
            ip_address=ip,
            user_agent=user_agent,
        )
        return Response({"access": access, "refresh": refresh})


@extend_schema(
    tags=["Accounts"],
    summary="Log out (blacklist refresh token)",
    description=(
        "Blacklists the presented refresh token and revokes its "
        "session. Idempotent: invalid/expired/already-blacklisted "
        "tokens still return 200. The access token remains valid "
        "until its short expiry (no instant revocation)."
    ),
    request=LogoutSerializer,
    responses={200: DetailSerializer, 400: DetailSerializer,
               401: DetailSerializer},
)
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.logout_user(
            user=request.user,
            raw_token=serializer.validated_data["refresh"],
        )
        return Response({"detail": "Logged out."})


@extend_schema(
    tags=["Accounts"],
    summary="Current user",
    responses={200: UserSerializer, 401: DetailSerializer},
)
class MeView(APIView):
    permission_classes = PERMISSIONS
    serializer_class = UserSerializer

    def get(self, request):
        services.ensure_user_defaults(request.user)
        return Response(UserSerializer(request.user).data)

    @extend_schema(
        summary="Update current user names",
        description=(
            "Only first_name/last_name are editable. Email change is "
            "not supported today; role/status/staff fields are "
            "rejected."
        ),
        request=MeUpdateSerializer,
        responses={200: UserSerializer, 400: DetailSerializer,
                   401: DetailSerializer},
    )
    def patch(self, request):
        serializer = MeUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        for field, value in serializer.validated_data.items():
            setattr(user, field, value)
        user.save(update_fields=[*serializer.validated_data, "updated_at"])
        return Response(UserSerializer(user).data)


@extend_schema(
    tags=["Accounts"],
    summary="Change password",
    description=(
        "Revokes refresh sessions of all other devices/families; the "
        "current session keeps its refresh token. Access tokens stay "
        "valid until expiry."
    ),
    request=PasswordChangeSerializer,
    responses={200: DetailSerializer, 400: DetailSerializer,
               401: DetailSerializer},
)
class PasswordChangeView(APIView):
    permission_classes = PERMISSIONS

    def post(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        family_id = None
        if request.auth is not None:
            try:
                family_id = uuid.UUID(str(request.auth.get("family_id")))
            except (ValueError, TypeError, AttributeError):
                family_id = None
        try:
            services.change_password(
                user=request.user,
                old_password=serializer.validated_data["old_password"],
                new_password=serializer.validated_data["new_password"],
                current_family_id=family_id,
            )
        except DjangoValidationError as exc:
            _raise_as_validation_error(exc)
        return Response({"detail": "Password changed."})


@extend_schema(
    tags=["Accounts"],
    summary="Request password reset email",
    description=(
        "Always returns the same generic 200 response whether or not "
        "the account exists."
    ),
    request=PasswordResetRequestSerializer,
    responses={200: DetailSerializer, 400: DetailSerializer,
               429: DetailSerializer},
    auth=[],
)
class PasswordResetView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetThrottle]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.request_password_reset(serializer.validated_data["email"])
        return Response({"detail": GENERIC_RESET_DETAIL})


@extend_schema(
    tags=["Accounts"],
    summary="Confirm password reset",
    description=(
        "Validates the uid+token from the reset email, sets the new "
        "password, and revokes all refresh sessions. The token is "
        "time-limited and single-use."
    ),
    request=PasswordResetConfirmSerializer,
    responses={200: DetailSerializer, 400: DetailSerializer},
    auth=[],
)
class PasswordResetConfirmView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetThrottle]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        services.confirm_password_reset(
            uid=data["uid"],
            token=data["token"],
            new_password=data["new_password"],
        )
        return Response(
            {"detail": "Password has been reset. Sign in again."}
        )


@extend_schema(
    tags=["Accounts"],
    summary="Verify email address",
    description=(
        "Validates the uid+token from the verification email and "
        "sets email_verified_at. Time-limited and single-use."
    ),
    request=EmailVerifySerializer,
    responses={200: UserSerializer, 400: DetailSerializer},
    auth=[],
)
class EmailVerifyView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = EmailVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.verify_email(
            uid=serializer.validated_data["uid"],
            token=serializer.validated_data["token"],
        )
        return Response(UserSerializer(user).data)


@extend_schema(
    tags=["Accounts"],
    summary="Resend verification email",
    description=(
        "Always returns the same generic 200 response whether or not "
        "an unverified account with this email exists."
    ),
    request=EmailResendSerializer,
    responses={200: DetailSerializer, 400: DetailSerializer,
               429: DetailSerializer},
    auth=[],
)
class EmailResendView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [EmailResendThrottle]

    def post(self, request):
        serializer = EmailResendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.resend_verification_email(
            serializer.validated_data["email"]
        )
        return Response({"detail": GENERIC_RESEND_DETAIL})


@extend_schema(
    tags=["Accounts"],
    summary="Update current user profile",
    request=UserProfileSerializer,
    responses={200: UserProfileSerializer},
)
class MeProfileView(APIView):
    permission_classes = PERMISSIONS
    serializer_class = UserProfileSerializer

    def patch(self, request):
        services.ensure_user_defaults(request.user)
        serializer = UserProfileSerializer(
            request.user.profile, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


@extend_schema(
    tags=["Accounts"],
    summary="Current user settings",
    responses={200: UserSettingsSerializer},
)
class MeSettingsView(APIView):
    permission_classes = PERMISSIONS
    serializer_class = UserSettingsSerializer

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


@extend_schema(
    tags=["Accounts"],
    summary="Own devices",
    responses={200: UserDeviceSerializer(many=True)},
)
class DeviceListCreateView(GenericAPIView):
    permission_classes = PERMISSIONS
    serializer_class = UserDeviceSerializer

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


@extend_schema(
    tags=["Accounts"],
    summary="Deactivate own device",
    responses={204: None},
)
class DeviceDetailView(APIView):
    permission_classes = PERMISSIONS

    def delete(self, request, device_pk):
        # Ownership-scoped: another user's device is indistinguishable
        # from a missing one (404), never 403-with-details.
        if not services.deactivate_device(
            user=request.user, device_id=device_pk
        ):
            return Response(
                {
                    "error": {
                        "code": "not_found",
                        "message": "Device not found.",
                        "details": {},
                    }
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

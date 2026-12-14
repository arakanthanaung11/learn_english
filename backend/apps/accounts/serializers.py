"""Accounts serializers. Sensitive fields are never exposed:
no password hash, no push tokens in output, is_staff/is_superuser
omitted, roles/account_status read-only."""

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import User, UserDevice, UserProfile, UserSettings
from .validators import validate_cefr_target


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            "id", "display_name", "avatar", "bio", "country_code",
            "native_language", "learning_language", "current_cefr_level",
            "target_cefr_level", "placement_completed_at", "timezone",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "placement_completed_at", "created_at", "updated_at"]
        # date_of_birth is intentionally never serialized (minimization).

    def validate(self, attrs):
        current = attrs.get(
            "current_cefr_level",
            getattr(self.instance, "current_cefr_level", "A0"),
        )
        target = attrs.get(
            "target_cefr_level",
            getattr(self.instance, "target_cefr_level", ""),
        )
        validate_cefr_target(current, target)
        return attrs


class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSettings
        fields = [
            "id", "app_language", "conversation_language", "theme_mode",
            "notification_enabled", "daily_reminder_enabled",
            "sound_enabled", "haptics_enabled", "auto_play_audio",
            "audio_speed", "daily_goal_minutes", "gamification_opt_in",
            "reduced_motion", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    profile = UserProfileSerializer(read_only=True)
    settings = UserSettingsSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "email", "first_name", "last_name", "roles",
            "account_status", "email_verified_at", "date_joined",
            "last_login", "profile", "settings",
        ]
        read_only_fields = fields

    @extend_schema_field(serializers.ListField(child=serializers.CharField()))
    def get_roles(self, obj):
        return obj.active_roles()


class UserDeviceSerializer(serializers.ModelSerializer):
    push_notification_token = serializers.CharField(
        write_only=True, required=False, allow_blank=True, max_length=512
    )

    class Meta:
        model = UserDevice
        fields = [
            "id", "device_id", "platform", "device_name", "app_version",
            "os_version", "push_notification_token", "is_active",
            "last_seen_at", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "is_active", "last_seen_at", "created_at", "updated_at"]


# ---------------------------------------------------------------------------
# Day 6: auth serializers. Email is the login identifier (no username
# field exists). Privileged fields (role/is_staff/is_superuser/
# account_status) are rejected outright if sent, never silently applied.
# ---------------------------------------------------------------------------

PRIVILEGED_FIELDS = {
    "role", "roles", "is_staff", "is_superuser", "account_status",
    "is_active", "email_verified_at", "groups", "user_permissions",
}


def _reject_privileged_fields(data, extra=()):
    sent = PRIVILEGED_FIELDS.union(extra).intersection(data.keys())
    if sent:
        raise serializers.ValidationError(
            {field: "This field cannot be set." for field in sorted(sent)}
        )


def _validate_password_pair(attrs, *, user=None):
    if attrs["password"] != attrs["password_confirm"]:
        raise serializers.ValidationError(
            {"password_confirm": "Passwords do not match."}
        )
    try:
        validate_password(attrs["password"], user=user)
    except DjangoValidationError as exc:
        raise serializers.ValidationError({"password": list(exc.messages)})
    return attrs


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirm = serializers.CharField(
        write_only=True, trim_whitespace=False
    )
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)

    def validate_email(self, value):
        return User.objects.normalize_email(value)

    def validate(self, attrs):
        _reject_privileged_fields(self.initial_data)
        candidate = User(
            email=attrs["email"],
            first_name=attrs["first_name"],
            last_name=attrs["last_name"],
        )
        return _validate_password_pair(attrs, user=candidate)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_email(self, value):
        return User.objects.normalize_email(value)


class RefreshTokenRequestSerializer(serializers.Serializer):
    refresh = serializers.CharField(trim_whitespace=True)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(trim_whitespace=True)


class MeUpdateSerializer(serializers.Serializer):
    """Only names are editable via PATCH me/. Email change is not
    supported today (documented); privileged fields are rejected."""

    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)

    def validate(self, attrs):
        _reject_privileged_fields(self.initial_data, extra={"email"})
        if not attrs:
            raise serializers.ValidationError(
                "Provide first_name and/or last_name."
            )
        return attrs


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )
    new_password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )
    new_password_confirm = serializers.CharField(
        write_only=True, trim_whitespace=False
    )

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError(
                {"new_password_confirm": "Passwords do not match."}
            )
        try:
            validate_password(
                attrs["new_password"], user=self.context["request"].user
            )
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                {"new_password": list(exc.messages)}
            )
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)

    def validate_email(self, value):
        return User.objects.normalize_email(value)


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField(trim_whitespace=True)
    new_password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )
    new_password_confirm = serializers.CharField(
        write_only=True, trim_whitespace=False
    )

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError(
                {"new_password_confirm": "Passwords do not match."}
            )
        # User-specific similarity validation happens implicitly via
        # Django validators that need a user only when available; the
        # token's user is resolved in the service, so validate the
        # generic rules (length/common/numeric) here.
        try:
            validate_password(attrs["new_password"])
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                {"new_password": list(exc.messages)}
            )
        return attrs


class EmailVerifySerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField(trim_whitespace=True)


class EmailResendSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)

    def validate_email(self, value):
        return User.objects.normalize_email(value)


# Response serializers (OpenAPI contract; payloads are returned
# directly, no success/message/data wrapper — Day 4/5 convention).


class TokenPairSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()


class LoginResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()


class DetailSerializer(serializers.Serializer):
    detail = serializers.CharField()

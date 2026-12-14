"""Accounts serializers. Sensitive fields are never exposed:
no password hash, no push tokens in output, is_staff/is_superuser
omitted, roles/account_status read-only."""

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

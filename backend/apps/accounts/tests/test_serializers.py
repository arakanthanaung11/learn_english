import uuid

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounts import services
from apps.accounts.serializers import (
    UserDeviceSerializer,
    UserProfileSerializer,
    UserSerializer,
    UserSettingsSerializer,
)

User = get_user_model()
PASSWORD = "Str0ng-Test-Password!"


class SerializerPrivacyTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a@example.com", PASSWORD)

    def test_user_serializer_hides_sensitive_fields(self):
        data = UserSerializer(self.user).data
        for field in ("password", "is_staff", "is_superuser", "groups",
                      "user_permissions", "deleted_at"):
            self.assertNotIn(field, data)
        self.assertEqual(data["email"], "a@example.com")
        self.assertEqual(data["roles"], ["student"])
        self.assertEqual(data["account_status"], "active")
        self.assertNotIn("date_of_birth", data["profile"])

    def test_profile_serializer_has_no_date_of_birth(self):
        self.assertNotIn(
            "date_of_birth", UserProfileSerializer(self.user.profile).data
        )

    def test_profile_serializer_rejects_target_below_current(self):
        serializer = UserProfileSerializer(
            self.user.profile,
            data={"current_cefr_level": "B2", "target_cefr_level": "A1"},
            partial=True,
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("target_cefr_level", serializer.errors)

    def test_settings_serializer_validation(self):
        serializer = UserSettingsSerializer(
            self.user.settings,
            data={"app_language": "my", "daily_goal_minutes": 9999},
            partial=True,
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn("daily_goal_minutes", serializer.errors)

    def test_device_serializer_token_write_only(self):
        device, _ = services.register_device(
            user=self.user, device_id=uuid.uuid4(), platform="android",
            push_notification_token="super-secret-token",
        )
        data = UserDeviceSerializer(device).data
        self.assertNotIn("push_notification_token", data)
        self.assertNotIn("super-secret-token", str(data))

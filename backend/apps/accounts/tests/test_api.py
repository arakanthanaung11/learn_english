import uuid

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts import services
from apps.accounts.models import UserDevice

User = get_user_model()
PASSWORD = "Str0ng-Test-Password!"


class AccountsApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a@example.com", PASSWORD)
        self.other = User.objects.create_user("b@example.com", PASSWORD)
        self.client = APIClient()

    def auth(self, user=None):
        self.client.force_authenticate(user=user or self.user)

    def test_unauthenticated_rejected(self):
        for url in ("/api/v1/accounts/me/", "/api/v1/accounts/me/settings/",
                    "/api/v1/accounts/devices/"):
            response = self.client.get(url)
            self.assertIn(response.status_code, (401, 403), url)

    def test_me_returns_safe_current_user(self):
        self.auth()
        response = self.client.get("/api/v1/accounts/me/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "a@example.com")
        self.assertEqual(response.data["roles"], ["student"])
        self.assertNotIn("password", response.data)
        self.assertNotIn("is_superuser", response.data)

    def test_profile_patch(self):
        self.auth()
        response = self.client.patch(
            "/api/v1/accounts/me/profile/",
            {"display_name": "Than", "current_cefr_level": "A1",
             "target_cefr_level": "B1", "native_language": "my"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["display_name"], "Than")
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.current_cefr_level, "A1")

    def test_profile_patch_validation_error_envelope(self):
        self.auth()
        response = self.client.patch(
            "/api/v1/accounts/me/profile/",
            {"current_cefr_level": "C2", "target_cefr_level": "A0"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.data)

    def test_settings_get_and_patch(self):
        self.auth()
        response = self.client.get("/api/v1/accounts/me/settings/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["app_language"], "en")
        response = self.client.patch(
            "/api/v1/accounts/me/settings/",
            {"app_language": "my", "daily_goal_minutes": 25,
             "theme_mode": "dark"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["app_language"], "my")
        self.assertEqual(response.data["daily_goal_minutes"], 25)

    def test_privilege_escalation_attempts_ignored(self):
        self.auth()
        response = self.client.patch(
            "/api/v1/accounts/me/profile/",
            {"display_name": "X", "is_superuser": True, "is_staff": True,
             "role": "admin", "account_status": "active"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_superuser)
        self.assertFalse(self.user.is_staff)
        self.assertEqual(self.user.active_roles(), ["student"])

    def test_device_register_list_deactivate(self):
        self.auth()
        device_id = str(uuid.uuid4())
        response = self.client.post(
            "/api/v1/accounts/devices/",
            {"device_id": device_id, "platform": "android",
             "device_name": "Pixel", "app_version": "1.0.0",
             "push_notification_token": "secret-token"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("push_notification_token", response.data)
        self.assertNotIn("secret-token", str(response.data))
        pk = response.data["id"]

        # Re-registering the same device reactivates (200, no duplicate).
        response = self.client.post(
            "/api/v1/accounts/devices/",
            {"device_id": device_id, "platform": "android"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(UserDevice.objects.filter(user=self.user).count(), 1)

        response = self.client.get("/api/v1/accounts/devices/")
        self.assertEqual(response.status_code, 200)
        results = response.data.get("results", response.data)
        self.assertEqual(len(results), 1)

        response = self.client.delete(f"/api/v1/accounts/devices/{pk}/")
        self.assertEqual(response.status_code, 204)
        device = UserDevice.objects.get(id=pk)
        self.assertFalse(device.is_active)
        self.assertEqual(device.push_notification_token, "")

    def test_cross_user_device_isolation(self):
        device, _ = services.register_device(
            user=self.other, device_id=uuid.uuid4(), platform="ios"
        )
        self.auth()
        response = self.client.get("/api/v1/accounts/devices/")
        results = response.data.get("results", response.data)
        self.assertEqual(len(results), 0)
        response = self.client.delete(f"/api/v1/accounts/devices/{device.id}/")
        self.assertEqual(response.status_code, 404)
        device.refresh_from_db()
        self.assertTrue(device.is_active)

    def test_suspended_user_blocked(self):
        services.set_account_status(
            user=self.user, status=User.AccountStatus.SUSPENDED
        )
        self.auth()
        for url in ("/api/v1/accounts/me/", "/api/v1/accounts/devices/"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 403, url)

    def test_pending_verification_user_blocked(self):
        services.set_account_status(
            user=self.user, status=User.AccountStatus.PENDING_VERIFICATION
        )
        self.auth()
        response = self.client.get("/api/v1/accounts/me/")
        self.assertEqual(response.status_code, 403)

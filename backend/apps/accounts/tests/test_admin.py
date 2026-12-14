import uuid

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounts import services
from apps.accounts.admin import UserAdmin, UserDeviceAdmin
from apps.accounts.models import UserDevice, UserProfile, UserRole, UserSettings

User = get_user_model()
PASSWORD = "Str0ng-Test-Password!"


class AdminRegistrationTests(TestCase):
    def test_models_registered(self):
        for model in (User, UserProfile, UserSettings, UserRole, UserDevice):
            self.assertIn(model, admin.site._registry)

    def test_user_admin_config(self):
        model_admin = admin.site._registry[User]
        self.assertIsInstance(model_admin, UserAdmin)
        self.assertIn("email", model_admin.list_display)
        self.assertIn("account_status", model_admin.list_filter)
        self.assertIn("email", model_admin.search_fields)
        # Password hash field uses Django's secure change form; the
        # raw hash is not a list column.
        self.assertNotIn("password", model_admin.list_display)

    def test_device_admin_hides_push_token(self):
        model_admin = admin.site._registry[UserDevice]
        self.assertIsInstance(model_admin, UserDeviceAdmin)
        self.assertIn("push_notification_token", model_admin.exclude)
        self.assertNotIn("push_notification_token", model_admin.list_display)
        user = User.objects.create_user("a@example.com", PASSWORD)
        device, _ = services.register_device(
            user=user, device_id=uuid.uuid4(), platform="android",
            push_notification_token="secret-token",
        )
        self.assertEqual(model_admin.token_status(device), "set")
        self.assertNotIn("secret-token", model_admin.token_status(device))

    def test_admin_login_page_loads(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)

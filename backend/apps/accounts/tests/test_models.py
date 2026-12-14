import uuid

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError
from django.test import TestCase

from apps.accounts import services
from apps.accounts.models import UserDevice, UserProfile, UserRole, UserSettings

User = get_user_model()
PASSWORD = "Str0ng-Test-Password!"


class ProvisioningTests(TestCase):
    def test_defaults_auto_created(self):
        user = User.objects.create_user("a@example.com", PASSWORD)
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertTrue(UserSettings.objects.filter(user=user).exists())
        self.assertEqual(user.active_roles(), ["student"])
        self.assertEqual(user.profile.current_cefr_level, "A0")
        self.assertEqual(user.settings.app_language, "en")
        self.assertEqual(user.settings.daily_goal_minutes, 10)

    def test_ensure_defaults_idempotent(self):
        user = User.objects.create_user("a@example.com", PASSWORD)
        services.ensure_user_defaults(user)
        services.ensure_user_defaults(user)
        self.assertEqual(UserProfile.objects.filter(user=user).count(), 1)
        self.assertEqual(user.role_assignments.count(), 1)

    def test_profile_one_to_one(self):
        user = User.objects.create_user("a@example.com", PASSWORD)
        with self.assertRaises(IntegrityError):
            UserProfile.objects.create(user=user)


class ProfileValidationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a@example.com", PASSWORD)

    def test_cefr_choices_and_target_order(self):
        profile = self.user.profile
        profile.current_cefr_level = "B1"
        profile.target_cefr_level = "A2"
        with self.assertRaises(ValidationError):
            profile.full_clean()
        profile.target_cefr_level = "C1"
        profile.full_clean()

    def test_invalid_country_and_language_codes(self):
        profile = self.user.profile
        profile.country_code = "MMR"
        with self.assertRaises(ValidationError):
            profile.full_clean()
        profile.country_code = "MM"
        profile.native_language = "not a code!"
        with self.assertRaises(ValidationError):
            profile.full_clean()


class SettingsValidationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a@example.com", PASSWORD)

    def test_defaults(self):
        s = self.user.settings
        self.assertEqual(s.theme_mode, "system")
        self.assertTrue(s.notification_enabled)
        self.assertTrue(s.daily_reminder_enabled)

    def test_daily_goal_range(self):
        s = self.user.settings
        for bad in (0, 241):
            s.daily_goal_minutes = bad
            with self.assertRaises(ValidationError):
                s.full_clean()
        s.daily_goal_minutes = 30
        s.full_clean()

    def test_language_choices(self):
        s = self.user.settings
        s.app_language = "my"
        s.full_clean()
        s.app_language = "fr"
        with self.assertRaises(ValidationError):
            s.full_clean()


class RoleServiceTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user("s@example.com", PASSWORD)
        self.staff = User.objects.create_superuser("admin@example.com", PASSWORD)

    def test_user_cannot_grant_self_teacher_role(self):
        with self.assertRaises(PermissionDenied):
            services.assign_role(
                actor=self.student, user=self.student, role=UserRole.Role.TEACHER
            )
        self.assertFalse(self.student.has_role("teacher"))

    def test_staff_can_grant_and_revoke_teacher(self):
        services.assign_role(
            actor=self.staff, user=self.student, role=UserRole.Role.TEACHER
        )
        self.assertTrue(self.student.has_role("teacher"))
        # Re-granting an active role does not duplicate it.
        services.assign_role(
            actor=self.staff, user=self.student, role=UserRole.Role.TEACHER
        )
        self.assertEqual(
            self.student.role_assignments.filter(
                role="teacher", revoked_at__isnull=True
            ).count(),
            1,
        )
        services.revoke_role(
            actor=self.staff, user=self.student, role=UserRole.Role.TEACHER
        )
        self.assertFalse(self.student.has_role("teacher"))


class AccountStatusTests(TestCase):
    def test_status_transition_keeps_is_active_coherent(self):
        user = User.objects.create_user("a@example.com", PASSWORD)
        services.set_account_status(user=user, status=User.AccountStatus.SUSPENDED)
        user.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertFalse(user.is_account_active)
        services.set_account_status(user=user, status=User.AccountStatus.ACTIVE)
        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertTrue(user.is_account_active)

    def test_incoherent_status_rejected(self):
        user = User.objects.create_user("a@example.com", PASSWORD)
        user.is_active = False  # status still active
        with self.assertRaises(ValidationError):
            user.full_clean(exclude=["password"])


class DeviceServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a@example.com", PASSWORD)
        self.other = User.objects.create_user("b@example.com", PASSWORD)
        self.device_id = uuid.uuid4()

    def test_register_upsert_and_reactivate(self):
        device, created = services.register_device(
            user=self.user, device_id=self.device_id, platform="android",
            push_notification_token="token-1",
        )
        self.assertTrue(created)
        again, created = services.register_device(
            user=self.user, device_id=self.device_id, platform="android",
            app_version="1.0.1",
        )
        self.assertFalse(created)
        self.assertEqual(device.id, again.id)
        self.assertEqual(UserDevice.objects.filter(user=self.user).count(), 1)
        self.assertEqual(again.push_notification_token, "token-1")

    def test_same_device_id_allowed_for_different_user(self):
        services.register_device(user=self.user, device_id=self.device_id, platform="ios")
        services.register_device(user=self.other, device_id=self.device_id, platform="ios")
        self.assertEqual(UserDevice.objects.count(), 2)

    def test_deactivate_own_only_and_clears_token(self):
        device, _ = services.register_device(
            user=self.user, device_id=self.device_id, platform="android",
            push_notification_token="secret-token",
        )
        self.assertFalse(
            services.deactivate_device(user=self.other, device_id=device.id)
        )
        device.refresh_from_db()
        self.assertTrue(device.is_active)
        self.assertTrue(
            services.deactivate_device(user=self.user, device_id=device.id)
        )
        device.refresh_from_db()
        self.assertFalse(device.is_active)
        self.assertEqual(device.push_notification_token, "")

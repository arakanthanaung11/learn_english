from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

User = get_user_model()
PASSWORD = "Str0ng-Test-Password!"


class UserManagerTests(TestCase):
    def test_create_user_normalizes_email_and_hashes_password(self):
        user = User.objects.create_user("  Learner@Example.COM ", PASSWORD)
        self.assertEqual(user.email, "learner@example.com")
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.is_active)
        self.assertEqual(user.account_status, User.AccountStatus.ACTIVE)

    def test_create_user_requires_email(self):
        with self.assertRaises(ValidationError):
            User.objects.create_user("", PASSWORD)
        with self.assertRaises(ValidationError):
            User.objects.create_user(None, PASSWORD)

    def test_email_unique_case_insensitive(self):
        User.objects.create_user("a@example.com", PASSWORD)
        with self.assertRaises((IntegrityError, ValidationError)):
            User.objects.create_user("A@EXAMPLE.COM", PASSWORD)

    def test_create_superuser(self):
        admin = User.objects.create_superuser("admin@example.com", PASSWORD)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_active)
        self.assertTrue(admin.check_password(PASSWORD))

    def test_create_superuser_rejects_invalid_flags(self):
        with self.assertRaises(ValidationError):
            User.objects.create_superuser(
                "x@example.com", PASSWORD, is_staff=False
            )
        with self.assertRaises(ValidationError):
            User.objects.create_superuser(
                "y@example.com", PASSWORD, is_superuser=False
            )

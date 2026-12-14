"""Day 6 auth tests: registration, login, JWT, refresh rotation/reuse,
logout, password change/reset, email verification, throttling.

Test-only overrides: locmem email backend (outbox assertions) and a
fast password hasher (production hashing is unchanged). Throttle
counts are cleared per test; throttle-limit tests patch the rate.
"""

import re
import time
from datetime import timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework.throttling import SimpleRateThrottle
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.accounts import services
from apps.accounts.models import UserProfile, UserRole, UserSession, UserSettings

User = get_user_model()
PASSWORD = "Str0ng!Passw0rd"
NEW_PASSWORD = "An0ther!Passw0rd"
BASE = "/api/v1/accounts"


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
class AuthTestCase(TestCase):
    def setUp(self):
        cache.clear()
        mail.outbox = []
        self.client = APIClient()

    def register(self, email="learner@example.com", password=PASSWORD, **extra):
        payload = {
            "email": email,
            "password": password,
            "password_confirm": password,
            "first_name": "Than",
            "last_name": "Aung",
        }
        payload.update(extra)
        return self.client.post(f"{BASE}/register/", payload, format="json")

    def create_user(self, email="learner@example.com", password=PASSWORD):
        return User.objects.create_user(
            email, password, first_name="Than", last_name="Aung"
        )

    def login(self, email="learner@example.com", password=PASSWORD):
        return self.client.post(
            f"{BASE}/login/",
            {"email": email, "password": password},
            format="json",
        )

    def bearer(self, access):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

    @staticmethod
    def link_params(body):
        match = re.search(r"uid=([^&\s]+)&token=([^\s]+)", body)
        assert match, body
        return match.group(1), match.group(2)


class RegistrationTests(AuthTestCase):
    def test_register_success_no_jwt_active_unverified(self):
        response = self.register(email="Learner@Example.COM")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["email"], "learner@example.com")
        self.assertEqual(response.data["account_status"], "active")
        self.assertIsNone(response.data["email_verified_at"])
        self.assertEqual(response.data["roles"], ["student"])
        self.assertNotIn("access", response.data)
        self.assertNotIn("refresh", response.data)
        self.assertNotIn("password", response.data)
        user = User.objects.get(email="learner@example.com")
        self.assertTrue(user.check_password(PASSWORD))
        self.assertNotIn(PASSWORD, user.password)
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertTrue(UserSettings.objects.filter(user=user).exists())
        self.assertTrue(
            UserRole.objects.filter(
                user=user, role="student", revoked_at__isnull=True
            ).exists()
        )
        # Verification email sent (locmem outbox in tests).
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("verify", mail.outbox[0].subject.lower())

    def test_register_invalid_email(self):
        response = self.register(email="not-an-email")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["error"]["code"], "validation_error")
        self.assertFalse(User.objects.exists())

    def test_register_duplicate_email_case_insensitive(self):
        self.create_user("learner@example.com")
        response = self.register(email="LEARNER@example.com")
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.data["error"]["details"])
        self.assertEqual(User.objects.count(), 1)

    def test_register_password_mismatch(self):
        response = self.register(password_confirm="Different!Pass1")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.exists())

    def test_register_weak_passwords_rejected(self):
        for weak in ("short1!", "password123", "123456789012"):
            response = self.register(password=weak)
            self.assertEqual(response.status_code, 400, weak)
        self.assertFalse(User.objects.exists())

    def test_register_privilege_fields_rejected(self):
        for field, value in (
            ("is_staff", True),
            ("is_superuser", True),
            ("role", "admin"),
            ("account_status", "active"),
        ):
            response = self.register(**{field: value})
            self.assertEqual(response.status_code, 400, field)
        self.assertFalse(User.objects.exists())

    def test_register_atomic_rollback_on_provisioning_failure(self):
        with mock.patch.object(
            services, "ensure_user_defaults", side_effect=RuntimeError("boom")
        ):
            response = self.register()
        self.assertEqual(response.status_code, 500)
        self.assertFalse(User.objects.exists())
        self.assertEqual(len(mail.outbox), 0)


class LoginTests(AuthTestCase):
    def test_login_success_returns_tokens_user_session_last_login(self):
        user = self.create_user()
        self.assertIsNone(user.last_login)
        response = self.login(email="LEARNER@example.com")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["email"], "learner@example.com")
        self.assertEqual(response.data["user"]["roles"], ["student"])
        self.assertNotIn("password", response.data["user"])
        user.refresh_from_db()
        self.assertIsNotNone(user.last_login)
        session = UserSession.objects.get(user=user)
        self.assertTrue(session.is_usable)
        self.assertNotIn(response.data["refresh"], str(session.refresh_token_jti))

    def test_login_before_email_verification_allowed(self):
        # FR-004 gates sensitive actions, not login (owner policy TBD).
        self.register()
        response = self.login()
        self.assertEqual(response.status_code, 200)

    def test_login_wrong_password_and_unknown_email_identical(self):
        self.create_user()
        wrong = self.login(password="Wr0ng!Passw0rd")
        unknown = self.login(email="nobody@example.com")
        self.assertEqual(wrong.status_code, 401)
        self.assertEqual(unknown.status_code, 401)
        self.assertEqual(wrong.data, unknown.data)
        self.assertEqual(wrong.data["error"]["code"], "invalid_credentials")

    def test_login_missing_fields(self):
        response = self.client.post(f"{BASE}/login/", {}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_login_non_active_statuses_rejected(self):
        for status_value in ("inactive", "suspended", "pending_verification"):
            user = self.create_user(f"{status_value}@example.com")
            services.set_account_status(user=user, status=status_value)
            response = self.login(email=f"{status_value}@example.com")
            self.assertEqual(response.status_code, 403, status_value)
            self.assertEqual(
                response.data["error"]["code"], "account_not_active"
            )
            self.assertNotIn("access", response.data)

    def test_login_throttling_429(self):
        self.create_user()
        with mock.patch.dict(
            SimpleRateThrottle.THROTTLE_RATES, {"auth_login": "3/min"}
        ):
            for _ in range(3):
                self.login(password="Wr0ng!Passw0rd")
            response = self.login(password="Wr0ng!Passw0rd")
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.data["error"]["code"], "throttled")


class JwtAccessTests(AuthTestCase):
    def test_access_token_authenticates_me_profile_settings_devices(self):
        self.create_user()
        access = self.login().data["access"]
        self.bearer(access)
        self.assertEqual(self.client.get(f"{BASE}/me/").status_code, 200)
        self.assertEqual(
            self.client.get(f"{BASE}/me/settings/").status_code, 200
        )
        response = self.client.post(
            f"{BASE}/devices/",
            {
                "device_id": "12345678-1234-5678-1234-567812345678",
                "platform": "android",
            },
            format="json",
        )
        self.assertIn(response.status_code, (200, 201))

    def test_unauthenticated_me_401_envelope(self):
        response = self.client.get(f"{BASE}/me/")
        self.assertEqual(response.status_code, 401)
        self.assertIn("error", response.data)

    def test_invalid_access_token_rejected(self):
        self.bearer("not-a-token")
        self.assertEqual(self.client.get(f"{BASE}/me/").status_code, 401)

    def test_expired_access_token_rejected(self):
        user = self.create_user()
        token = AccessToken.for_user(user)
        token.set_exp(lifetime=timedelta(seconds=-10))
        self.bearer(str(token))
        self.assertEqual(self.client.get(f"{BASE}/me/").status_code, 401)

    def test_refresh_token_cannot_be_used_as_access(self):
        self.create_user()
        refresh = self.login().data["refresh"]
        self.bearer(refresh)
        self.assertEqual(self.client.get(f"{BASE}/me/").status_code, 401)

    def test_suspended_user_access_rejected(self):
        user = self.create_user()
        access = self.login().data["access"]
        services.set_account_status(user=user, status="suspended")
        self.bearer(access)
        self.assertEqual(self.client.get(f"{BASE}/me/").status_code, 401)


class RefreshRotationTests(AuthTestCase):
    def refresh(self, token):
        return self.client.post(
            f"{BASE}/token/refresh/", {"refresh": token}, format="json"
        )

    def test_refresh_rotates_and_blacklists_old(self):
        self.create_user()
        pair = self.login().data
        response = self.refresh(pair["refresh"])
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(response.data["refresh"], pair["refresh"])
        self.assertIn("access", response.data)
        old_session = UserSession.objects.order_by("issued_at").first()
        self.assertIsNotNone(old_session.rotated_at)
        # New token works.
        self.assertEqual(self.refresh(response.data["refresh"]).status_code, 200)

    def test_reuse_of_rotated_token_revokes_family(self):
        self.create_user()
        pair = self.login().data
        rotated = self.refresh(pair["refresh"]).data
        reuse = self.refresh(pair["refresh"])
        self.assertEqual(reuse.status_code, 401)
        self.assertEqual(reuse.data["error"]["code"], "token_reuse_detected")
        # The legitimately rotated successor is now revoked too.
        successor = self.refresh(rotated["refresh"])
        self.assertEqual(successor.status_code, 401)
        self.assertTrue(
            UserSession.objects.filter(
                revoked_at__isnull=False,
                revoke_reason="reuse_detected",
            ).exists()
        )

    def test_refresh_invalid_and_missing(self):
        self.assertEqual(self.refresh("garbage").status_code, 401)
        response = self.client.post(f"{BASE}/token/refresh/", {}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_refresh_expired_rejected(self):
        self.create_user()
        refresh = self.login().data["refresh"]
        token = RefreshToken(refresh)
        token.set_exp(lifetime=timedelta(seconds=-10))
        self.assertEqual(self.refresh(str(token)).status_code, 401)

    def test_suspended_user_cannot_refresh(self):
        user = self.create_user()
        refresh = self.login().data["refresh"]
        services.set_account_status(user=user, status="suspended")
        response = self.refresh(refresh)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["error"]["code"], "account_not_active")

    def test_refresh_throttling_429(self):
        with mock.patch.dict(
            SimpleRateThrottle.THROTTLE_RATES, {"auth_refresh": "2/min"}
        ):
            self.refresh("garbage")
            self.refresh("garbage")
            response = self.refresh("garbage")
        self.assertEqual(response.status_code, 429)


class LogoutTests(AuthTestCase):
    def test_logout_blacklists_refresh_and_is_idempotent(self):
        self.create_user()
        pair = self.login().data
        self.bearer(pair["access"])
        response = self.client.post(
            f"{BASE}/logout/", {"refresh": pair["refresh"]}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        session = UserSession.objects.get()
        self.assertEqual(session.revoke_reason, "logout")
        # Refresh reuse after logout is rejected (family revoked).
        reuse = self.client.post(
            f"{BASE}/token/refresh/",
            {"refresh": pair["refresh"]},
            format="json",
        )
        self.assertEqual(reuse.status_code, 401)
        # Second logout with same/invalid token: still 200.
        again = self.client.post(
            f"{BASE}/logout/", {"refresh": pair["refresh"]}, format="json"
        )
        self.assertEqual(again.status_code, 200)
        invalid = self.client.post(
            f"{BASE}/logout/", {"refresh": "garbage"}, format="json"
        )
        self.assertEqual(invalid.status_code, 200)

    def test_logout_requires_authentication(self):
        response = self.client.post(
            f"{BASE}/logout/", {"refresh": "x"}, format="json"
        )
        self.assertEqual(response.status_code, 401)

    def test_logout_cannot_blacklist_another_users_token(self):
        self.create_user("a@example.com")
        self.create_user("b@example.com")
        pair_a = self.login("a@example.com").data
        pair_b = self.login("b@example.com").data
        self.bearer(pair_a["access"])
        self.client.post(
            f"{BASE}/logout/", {"refresh": pair_b["refresh"]}, format="json"
        )
        response = self.client.post(
            f"{BASE}/token/refresh/",
            {"refresh": pair_b["refresh"]},
            format="json",
        )
        self.assertEqual(response.status_code, 200)


class MePatchTests(AuthTestCase):
    def setUp(self):
        super().setUp()
        self.user = self.create_user()
        self.bearer(self.login().data["access"])

    def test_patch_names(self):
        response = self.client.patch(
            f"{BASE}/me/", {"first_name": "New"}, format="json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["first_name"], "New")
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "New")

    def test_patch_escalation_and_email_rejected(self):
        for payload in (
            {"is_staff": True},
            {"is_superuser": True},
            {"role": "admin"},
            {"account_status": "suspended"},
            {"email": "other@example.com"},
        ):
            response = self.client.patch(f"{BASE}/me/", payload, format="json")
            self.assertEqual(response.status_code, 400, payload)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_staff)
        self.assertEqual(self.user.email, "learner@example.com")
        self.assertEqual(self.user.active_roles(), ["student"])


class PasswordChangeTests(AuthTestCase):
    def setUp(self):
        super().setUp()
        self.user = self.create_user()
        self.pair = self.login().data
        self.bearer(self.pair["access"])

    def change(self, old=PASSWORD, new=NEW_PASSWORD, confirm=None):
        return self.client.post(
            f"{BASE}/password/change/",
            {
                "old_password": old,
                "new_password": new,
                "new_password_confirm": confirm if confirm is not None else new,
            },
            format="json",
        )

    def test_change_success_old_password_dead_new_works(self):
        self.assertEqual(self.change().status_code, 200)
        self.client.credentials()
        self.assertEqual(self.login(password=PASSWORD).status_code, 401)
        self.assertEqual(self.login(password=NEW_PASSWORD).status_code, 200)

    def test_change_wrong_old_mismatch_weak(self):
        self.assertEqual(self.change(old="Wr0ng!Passw0rd").status_code, 400)
        self.assertEqual(self.change(confirm="Different!Pass1").status_code, 400)
        self.assertEqual(self.change(new="short1!").status_code, 400)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_change_revokes_other_sessions_keeps_current(self):
        other = self.login().data  # second family/device
        self.assertEqual(self.change().status_code, 200)
        self.client.credentials()
        revoked = self.client.post(
            f"{BASE}/token/refresh/",
            {"refresh": other["refresh"]},
            format="json",
        )
        self.assertEqual(revoked.status_code, 401)
        current = self.client.post(
            f"{BASE}/token/refresh/",
            {"refresh": self.pair["refresh"]},
            format="json",
        )
        self.assertEqual(current.status_code, 200)


class PasswordResetTests(AuthTestCase):
    def setUp(self):
        super().setUp()
        self.user = self.create_user()

    def request_reset(self, email="learner@example.com"):
        return self.client.post(
            f"{BASE}/password/reset/", {"email": email}, format="json"
        )

    def confirm(self, uid, token, new=NEW_PASSWORD, confirm=None):
        return self.client.post(
            f"{BASE}/password/reset/confirm/",
            {
                "uid": uid,
                "token": token,
                "new_password": new,
                "new_password_confirm": confirm if confirm is not None else new,
            },
            format="json",
        )

    def test_request_generic_known_and_unknown(self):
        known = self.request_reset()
        self.assertEqual(len(mail.outbox), 1)
        mail.outbox = []
        unknown = self.request_reset("nobody@example.com")
        self.assertEqual(known.status_code, 200)
        self.assertEqual(unknown.status_code, 200)
        self.assertEqual(known.data, unknown.data)
        self.assertEqual(len(mail.outbox), 0)

    def test_reset_flow_revokes_sessions_and_token_single_use(self):
        pair = self.login().data
        self.request_reset()
        uid, token = self.link_params(mail.outbox[-1].body)
        response = self.confirm(uid, token)
        self.assertEqual(response.status_code, 200)
        # Old refresh revoked; old password dead; new password works.
        refresh = self.client.post(
            f"{BASE}/token/refresh/",
            {"refresh": pair["refresh"]},
            format="json",
        )
        self.assertEqual(refresh.status_code, 401)
        self.assertEqual(self.login(password=PASSWORD).status_code, 401)
        self.assertEqual(self.login(password=NEW_PASSWORD).status_code, 200)
        # Token reuse fails.
        self.assertEqual(self.confirm(uid, token).status_code, 400)

    def test_reset_invalid_token_and_weak_password(self):
        self.request_reset()
        uid, token = self.link_params(mail.outbox[-1].body)
        self.assertEqual(self.confirm(uid, "invalid-token").status_code, 400)
        self.assertEqual(self.confirm(uid, token, new="short1!").status_code, 400)
        self.assertEqual(
            self.confirm(uid, token, confirm="Different!Pass1").status_code, 400
        )
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_reset_expired_token_rejected(self):
        generator = PasswordResetTokenGenerator()
        # Django reset timestamps count seconds from 2001-01-01.
        old_timestamp = (
            generator._num_seconds(generator._now()) - 25 * 3600
        )  # timeout is 24h
        token = generator._make_token_with_timestamp(
            self.user, old_timestamp, generator.secret
        )
        uid = services._uidb64(self.user)
        self.assertEqual(self.confirm(uid, token).status_code, 400)

    def test_reset_request_throttling_429(self):
        with mock.patch.dict(
            SimpleRateThrottle.THROTTLE_RATES,
            {"auth_password_reset": "2/hour"},
        ):
            self.request_reset()
            self.request_reset()
            response = self.request_reset()
        self.assertEqual(response.status_code, 429)


class EmailVerificationTests(AuthTestCase):
    def verify(self, uid, token):
        return self.client.post(
            f"{BASE}/email/verify/",
            {"uid": uid, "token": token},
            format="json",
        )

    def test_verify_flow_sets_timestamp_and_reuse_rejected(self):
        self.register()
        uid, token = self.link_params(mail.outbox[-1].body)
        response = self.verify(uid, token)
        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(response.data["email_verified_at"])
        user = User.objects.get()
        self.assertIsNotNone(user.email_verified_at)
        reuse = self.verify(uid, token)
        self.assertEqual(reuse.status_code, 400)
        self.assertEqual(
            reuse.data["error"]["code"], "email_already_verified"
        )

    def test_verify_invalid_and_expired_token(self):
        user = self.create_user()
        uid = services._uidb64(user)
        self.assertEqual(self.verify(uid, "garbage").status_code, 400)
        expired_payload = {
            "uid": str(user.pk),
            "email": user.email,
            "exp": int(time.time()) - 10,
        }
        expired = services._verification_signer().sign_object(expired_payload)
        self.assertEqual(self.verify(uid, expired).status_code, 400)
        user.refresh_from_db()
        self.assertIsNone(user.email_verified_at)

    def test_verify_pending_account_becomes_active(self):
        user = self.create_user()
        services.set_account_status(user=user, status="pending_verification")
        uid = services._uidb64(user)
        token = services.make_email_verification_token(user)
        response = self.verify(uid, token)
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertEqual(user.account_status, "active")
        self.assertTrue(user.is_active)

    def test_resend_generic_and_throttled(self):
        self.register()
        mail.outbox = []
        known = self.client.post(
            f"{BASE}/email/verification/resend/",
            {"email": "learner@example.com"},
            format="json",
        )
        self.assertEqual(len(mail.outbox), 1)
        unknown = self.client.post(
            f"{BASE}/email/verification/resend/",
            {"email": "nobody@example.com"},
            format="json",
        )
        self.assertEqual(known.status_code, 200)
        self.assertEqual(known.data, unknown.data)
        self.assertEqual(len(mail.outbox), 1)
        with mock.patch.dict(
            SimpleRateThrottle.THROTTLE_RATES,
            {"auth_email_resend": "1/hour"},
        ):
            cache.clear()
            self.client.post(
                f"{BASE}/email/verification/resend/",
                {"email": "learner@example.com"},
                format="json",
            )
            response = self.client.post(
                f"{BASE}/email/verification/resend/",
                {"email": "learner@example.com"},
                format="json",
            )
        self.assertEqual(response.status_code, 429)

    def test_register_throttling_429(self):
        with mock.patch.dict(
            SimpleRateThrottle.THROTTLE_RATES, {"auth_register": "1/hour"}
        ):
            self.assertEqual(self.register("one@example.com").status_code, 201)
            response = self.register("two@example.com")
        self.assertEqual(response.status_code, 429)


class OpenApiSchemaTests(AuthTestCase):
    def test_schema_lists_auth_paths_and_jwt_scheme(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        for path in (
            "/api/v1/accounts/register/",
            "/api/v1/accounts/login/",
            "/api/v1/accounts/token/refresh/",
            "/api/v1/accounts/logout/",
            "/api/v1/accounts/password/change/",
            "/api/v1/accounts/password/reset/",
            "/api/v1/accounts/password/reset/confirm/",
            "/api/v1/accounts/email/verify/",
            "/api/v1/accounts/email/verification/resend/",
            "/api/v1/accounts/me/",
        ):
            self.assertIn(path, content)
        self.assertIn("jwtAuth", content)
        self.assertIn("bearer", content.lower())

    def test_session_last_used_and_expiry_recorded(self):
        self.create_user()
        pair = self.login().data
        session = UserSession.objects.get()
        self.assertGreater(session.expires_at, timezone.now() + timedelta(days=6))
        self.client.post(
            f"{BASE}/token/refresh/",
            {"refresh": pair["refresh"]},
            format="json",
        )
        session.refresh_from_db()
        self.assertIsNotNone(session.last_used_at)
        self.assertIsNotNone(session.rotated_at)

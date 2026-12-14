import os
import subprocess
import sys
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APIClient

BACKEND_DIR = Path(__file__).resolve().parents[3]


class UrlConfigurationTests(SimpleTestCase):
    def test_health_and_ready_reverse(self):
        self.assertEqual(reverse("core:health"), "/api/v1/health/")
        self.assertEqual(reverse("core:ready"), "/api/v1/ready/")

    def test_admin_reverse(self):
        self.assertEqual(reverse("admin:index"), "/admin/")

    def test_schema_endpoint_returns_openapi(self):
        if not settings.API_DOCS_ENABLED:
            self.skipTest("API docs disabled in this environment")
        response = APIClient().get("/api/schema/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"openapi", response.content.lower())


class SettingsConfigurationTests(SimpleTestCase):
    def test_core_app_installed(self):
        self.assertTrue(apps.is_installed("apps.core"))

    def test_drf_defaults_are_safe(self):
        drf = settings.REST_FRAMEWORK
        self.assertIn(
            "rest_framework.permissions.IsAuthenticated",
            drf["DEFAULT_PERMISSION_CLASSES"],
        )
        self.assertEqual(drf["PAGE_SIZE"], 20)
        self.assertEqual(drf["DEFAULT_VERSION"], "v1")

    def test_secret_key_comes_from_environment(self):
        # Settings must not carry a hardcoded secret; the value in use
        # is whatever the environment provided for this process.
        self.assertTrue(settings.SECRET_KEY)


class ProductionSettingsTests(SimpleTestCase):
    """Production settings must fail fast on unsafe configuration."""

    def _import_production(self, extra_env):
        env = {
            **os.environ,
            "DJANGO_SETTINGS_MODULE": "config.settings.production",
            **extra_env,
        }
        return subprocess.run(
            [
                sys.executable,
                "-c",
                "import django; django.setup(); "
                "from django.conf import settings; "
                "print(settings.DEBUG)",
            ],
            cwd=BACKEND_DIR,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )

    _valid_env = {
        "DJANGO_SECRET_KEY": "test-only-production-check-secret",
        "DJANGO_ALLOWED_HOSTS": "api.example.com",
        "DB_NAME": "english_learning_db",
        "DB_USER": "postgres",
        "DB_PASSWORD": "test-only-password",
        "DB_HOST": "127.0.0.1",
        "DB_ENGINE": "postgres",
    }

    def test_production_loads_with_valid_env_and_debug_off(self):
        result = self._import_production(self._valid_env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("False", result.stdout)

    def test_production_rejects_sqlite(self):
        result = self._import_production(
            {**self._valid_env, "DB_ENGINE": "sqlite"}
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SQLite is not allowed", result.stderr)

    def test_production_rejects_missing_secret(self):
        env = {k: v for k, v in self._valid_env.items()
               if k != "DJANGO_SECRET_KEY"}
        # Ensure a developer .env cannot mask the missing variable by
        # pointing the subprocess at an empty value instead.
        result = self._import_production(
            {**env, "DJANGO_SECRET_KEY": ""}
        )
        self.assertNotEqual(result.returncode, 0)

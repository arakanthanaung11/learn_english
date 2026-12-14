from unittest import mock

from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from rest_framework.test import APIClient


class HealthEndpointTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health_returns_200(self):
        response = self.client.get("/api/v1/health/")
        self.assertEqual(response.status_code, 200)

    def test_health_response_body(self):
        response = self.client.get(reverse("core:health"))
        self.assertEqual(response.data["status"], "ok")
        self.assertEqual(response.data["service"], "english-learning-api")

    def test_health_is_public(self):
        # No authentication supplied; endpoint must still answer.
        response = APIClient().get("/api/v1/health/")
        self.assertEqual(response.status_code, 200)


class ReadinessEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_ready_returns_200_when_database_available(self):
        response = self.client.get("/api/v1/ready/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "ready")
        self.assertEqual(response.data["service"], "english-learning-api")

    def test_ready_returns_safe_503_when_database_unavailable(self):
        with mock.patch(
            "apps.core.views.connection.cursor",
            side_effect=Exception("secret db detail"),
        ):
            response = self.client.get("/api/v1/ready/")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["status"], "not_ready")
        # Internal error details must never leak to clients.
        self.assertNotIn("secret db detail", str(response.data))

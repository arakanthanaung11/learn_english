"""Health and readiness endpoints.

Public by design (load balancers / uptime checks), but they expose no
secrets and no internal infrastructure details.
"""

import logging

from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger("apps.core")

SERVICE_NAME = "english-learning-api"


@extend_schema(
    summary="Health check",
    description="Returns ok when the API process is serving requests.",
    responses={200: {"type": "object"}},
    auth=[],
)
class HealthView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = []

    def get(self, request):
        return Response(
            {"status": "ok", "service": SERVICE_NAME},
            status=status.HTTP_200_OK,
        )


@extend_schema(
    summary="Readiness check",
    description=(
        "Returns ready when essential dependencies (database) are "
        "reachable; otherwise a safe generic 503."
    ),
    responses={200: {"type": "object"}, 503: {"type": "object"}},
    auth=[],
)
class ReadinessView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            # Log without exposing database error details to clients.
            logger.warning("Readiness check failed: database unreachable")
            return Response(
                {"status": "not_ready", "service": SERVICE_NAME},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(
            {"status": "ready", "service": SERVICE_NAME},
            status=status.HTTP_200_OK,
        )

"""Shared API error envelope (Day 2 API architecture).

Every API error is returned as:
    {"error": {"code": "...", "message": "...", "details": {...}}}
Internal exception details are never exposed to clients.
"""

import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger("apps.core")


def custom_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)

    if response is None:
        # Unhandled exception: log server-side, return a safe generic body.
        logger.exception("Unhandled API exception")
        return Response(
            {
                "error": {
                    "code": "internal_error",
                    "message": "An unexpected error occurred.",
                    "details": {},
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    detail = response.data
    code = getattr(exc, "default_code", "error")
    if isinstance(detail, dict) and "detail" in detail:
        message = str(detail["detail"])
        details = {}
    elif isinstance(detail, dict):
        message = "Validation failed."
        details = detail
        code = "validation_error"
    elif isinstance(detail, list):
        message = "; ".join(str(item) for item in detail)
        details = {}
    else:
        message = str(detail)
        details = {}

    response.data = {
        "error": {"code": code, "message": message, "details": details}
    }
    return response

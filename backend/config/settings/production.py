"""Production settings.

Fail-fast: required environment variables must be present, DEBUG is
forced off, SQLite and wildcard CORS are rejected. No deployment is
performed by Day 4; this module only defines the production posture.
"""

import os

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403
from .base import env

ENVIRONMENT = "production"

DEBUG = False

_required = [
    "DJANGO_SECRET_KEY",
    "DJANGO_ALLOWED_HOSTS",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD",
    "DB_HOST",
]
_missing = [name for name in _required if not os.getenv(name)]
if _missing:
    raise ImproperlyConfigured(
        "Missing required production environment variables: "
        + ", ".join(_missing)
    )

if DB_ENGINE == "sqlite":  # noqa: F405
    raise ImproperlyConfigured(
        "SQLite is not allowed in production; PostgreSQL is required."
    )

if CORS_ALLOW_ALL_ORIGINS or "*" in CORS_ALLOWED_ORIGINS:  # noqa: F405
    raise ImproperlyConfigured(
        "Wildcard CORS is not allowed in production; set explicit "
        "CORS_ALLOWED_ORIGINS."
    )

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

# API documentation is off in production unless explicitly enabled.
API_DOCS_ENABLED = env.bool("API_DOCS_ENABLED", default=False)

# Production email: SMTP via environment (EMAIL_HOST, EMAIL_PORT,
# EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, EMAIL_USE_TLS). No provider is
# provisioned yet — deployment must supply real values before launch;
# the console backend must never be used in production.
EMAIL_BACKEND = env(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.smtp.EmailBackend",
)

# HTTPS / secure cookies / headers (TLS terminates at Nginx in the
# Day 2 deployment design; Django trusts the forwarded proto header).
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SECURE_HSTS_SECONDS = env.int("SECURE_HSTS_SECONDS", default=31536000)
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

LOG_LEVEL = env("LOG_LEVEL", default="INFO")
LOGGING["root"]["level"] = LOG_LEVEL  # noqa: F405
LOGGING["loggers"]["django"]["level"] = LOG_LEVEL  # noqa: F405
LOGGING["loggers"]["apps"]["level"] = LOG_LEVEL  # noqa: F405

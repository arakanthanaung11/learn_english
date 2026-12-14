"""Development settings.

Safe local defaults only. The secret key still comes from the environment:
copy backend/.env.example to backend/.env (the example contains a clearly
marked development-only placeholder) or export DJANGO_SECRET_KEY.
"""

import os

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403
from .base import env

ENVIRONMENT = "development"

DEBUG = env.bool("DJANGO_DEBUG", default=True)

if not SECRET_KEY:  # noqa: F405
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY is not set. Copy backend/.env.example to "
        "backend/.env or export DJANGO_SECRET_KEY for local development."
    )

# Local hosts: desktop browser, Android emulator host alias (10.0.2.2),
# iOS simulator (127.0.0.1). For a physical device, add your machine's LAN
# IP via DJANGO_ALLOWED_HOSTS in backend/.env — never hardcode it here.
ALLOWED_HOSTS = env.list(
    "DJANGO_ALLOWED_HOSTS",
    default=["localhost", "127.0.0.1", "10.0.2.2"],
)

API_DOCS_ENABLED = env.bool("API_DOCS_ENABLED", default=True)

# Development email: console backend — verification/reset mail is printed
# to the runserver console, never actually delivered. Set EMAIL_BACKEND
# in .env only if you deliberately wire a real provider locally.
EMAIL_BACKEND = env(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend",
)

# Development-only: allow the local web origins from the environment.
# CORS_ALLOW_ALL_ORIGINS stays False unless explicitly enabled locally;
# production settings reject wildcard CORS outright.
CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=False)

LOG_LEVEL = env("LOG_LEVEL", default="DEBUG")
LOGGING["root"]["level"] = LOG_LEVEL  # noqa: F405
LOGGING["loggers"]["django"]["level"] = LOG_LEVEL  # noqa: F405
LOGGING["loggers"]["apps"]["level"] = LOG_LEVEL  # noqa: F405

# Make the active environment discoverable without leaking values.
os.environ.setdefault("DJANGO_ENVIRONMENT", "development")

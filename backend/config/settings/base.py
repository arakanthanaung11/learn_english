"""Base settings shared by development and production.

All environment-specific values and every secret come from environment
variables (optionally loaded from backend/.env, which is never committed).
See backend/.env.example and docs/backend_setup.md.
"""

import os
from datetime import timedelta
from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured
from django.utils.translation import gettext_lazy as _

# backend/ directory (this file is backend/config/settings/base.py)
BASE_DIR = Path(__file__).resolve().parents[2]

env = environ.Env()
_env_file = BASE_DIR / ".env"
if _env_file.exists():
    environ.Env.read_env(str(_env_file))

# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------
# No hardcoded fallback: development/production modules validate presence.
SECRET_KEY = env("DJANGO_SECRET_KEY", default="")
DEBUG = env.bool("DJANGO_DEBUG", default=False)
ALLOWED_HOSTS = env.list(
    "DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1"]
)

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third party
    "rest_framework",
    # Refresh-token blacklist for JWT rotation/revocation (Day 6).
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "drf_spectacular",
    # Local apps (future apps are added per Day 2 plan)
    "apps.core",
    "apps.accounts",
]

AUTH_USER_MODEL = "accounts.User"

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation."
        "UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation."
        "MinimumLengthValidator",
        "OPTIONS": {"min_length": 10},
    },
    {
        "NAME": "django.contrib.auth.password_validation."
        "CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation."
        "NumericPasswordValidator",
    },
]

# ---------------------------------------------------------------------------
# Database — PostgreSQL is the primary database (Day 2/Day 3).
# DB_ENGINE=sqlite exists ONLY as an explicit development/test override for
# environments without PostgreSQL; production settings reject it.
# ---------------------------------------------------------------------------
DB_ENGINE = env("DB_ENGINE", default="postgres").lower()
if DB_ENGINE == "sqlite":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": env(
                "SQLITE_PATH", default=str(BASE_DIR / "db.sqlite3")
            ),
        }
    }
elif DB_ENGINE == "postgres":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env("DB_NAME", default="english_learning_db"),
            "USER": env("DB_USER", default="postgres"),
            "PASSWORD": env("DB_PASSWORD", default=""),
            "HOST": env("DB_HOST", default="127.0.0.1"),
            "PORT": env("DB_PORT", default="5432"),
            "CONN_MAX_AGE": env.int("DB_CONN_MAX_AGE", default=60),
            "CONN_HEALTH_CHECKS": True,
        }
    }
else:
    raise ImproperlyConfigured(
        f"Unsupported DB_ENGINE={DB_ENGINE!r}; use 'postgres' or 'sqlite'."
    )

# ---------------------------------------------------------------------------
# Internationalization / time
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
LANGUAGES = [
    ("en", _("English")),
    ("my", _("Myanmar")),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Static / media (media files live in object storage in production;
# only references/metadata are stored in PostgreSQL — Day 3 rule)
# ---------------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = Path(env("STATIC_ROOT", default=str(BASE_DIR / "staticfiles")))
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(env("MEDIA_ROOT", default=str(BASE_DIR / "media")))

# ---------------------------------------------------------------------------
# CORS / CSRF — explicit origins only, never allow-all in production
# (production settings enforce this). Mobile apps are not CORS-bound;
# these origins serve web/admin-adjacent clients.
# ---------------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env.list(
    "CORS_ALLOWED_ORIGINS",
    default=["http://localhost:3000", "http://127.0.0.1:3000"],
)
CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=False)
CORS_ALLOW_CREDENTIALS = False
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

# ---------------------------------------------------------------------------
# Django REST Framework
# JWT (Bearer) is the primary API authentication (Day 6, ADR-007).
# SessionAuthentication is retained for Django Admin-adjacent/browsable-API
# development use; the mobile API must use Bearer tokens, never cookies.
# Protected endpoints default to IsAuthenticated so nothing future is
# anonymous by accident; public auth endpoints opt out explicitly.
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": (
        "rest_framework.pagination.PageNumberPagination"
    ),
    # Day 2/3 note: high-volume lists (attempts, events, review queue)
    # will override with keyset/cursor pagination per view.
    "PAGE_SIZE": 20,
    "DEFAULT_VERSIONING_CLASS": (
        "rest_framework.versioning.URLPathVersioning"
    ),
    "DEFAULT_VERSION": "v1",
    "ALLOWED_VERSIONS": ["v1"],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": env("THROTTLE_ANON_RATE", default="60/hour"),
        "user": env("THROTTLE_USER_RATE", default="1000/hour"),
        # Scoped auth throttles (Day 6), per client IP for anonymous
        # endpoints. Env-configurable; see docs/authentication_module.md.
        "auth_register": env("THROTTLE_AUTH_REGISTER_RATE", default="10/hour"),
        "auth_login": env("THROTTLE_AUTH_LOGIN_RATE", default="10/min"),
        "auth_refresh": env("THROTTLE_AUTH_REFRESH_RATE", default="30/min"),
        "auth_password_reset": env(
            "THROTTLE_AUTH_PASSWORD_RESET_RATE", default="5/hour"
        ),
        "auth_email_resend": env(
            "THROTTLE_AUTH_EMAIL_RESEND_RATE", default="5/hour"
        ),
    },
    # No trusted proxy yet: throttle identity is REMOTE_ADDR, and
    # X-Forwarded-For cannot be spoofed to evade auth rate limits.
    # Revisit when Nginx/a load balancer is deployed (future day).
    "NUM_PROXIES": 0,
    "EXCEPTION_HANDLER": "apps.core.exceptions.custom_exception_handler",
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "English Learning Platform API",
    "DESCRIPTION": (
        "API for the English Learning Platform (Flutter + Django). "
        "HomeScreen never displays advertisements (BR-ADS-01)."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "ENUM_NAME_OVERRIDES": {
        "AppLanguageEnum": "apps.accounts.validators.APP_LANGUAGE_CHOICES",
        "CefrLevelEnum": "apps.accounts.validators.CEFR_CHOICES",
    },
}

# API docs (schema/Swagger/ReDoc): on in development, off in production
# unless API_DOCS_ENABLED=True is set explicitly. See config/urls.py.
API_DOCS_ENABLED = env.bool("API_DOCS_ENABLED", default=False)

# ---------------------------------------------------------------------------
# JWT authentication (Day 6, ADR-007 with Day 6 lifetime instruction)
# Access 15 minutes, refresh 7 days (Day 2 ADR said ~30 days for refresh;
# the explicit Day 6 instruction wins). Both env-configurable. Refresh
# tokens rotate on every use and the presented token is blacklisted;
# reuse of a rotated token revokes its whole token family (see
# apps.accounts.services). Signing key comes from the environment only:
# JWT_SIGNING_KEY if set, otherwise DJANGO_SECRET_KEY. Never hardcode or
# expose either value.
# ---------------------------------------------------------------------------
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(
        minutes=env.int("JWT_ACCESS_TOKEN_LIFETIME_MINUTES", default=15)
    ),
    "REFRESH_TOKEN_LIFETIME": timedelta(
        days=env.int("JWT_REFRESH_TOKEN_LIFETIME_DAYS", default=7)
    ),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    # Login service updates last_login itself (single, explicit write).
    "UPDATE_LAST_LOGIN": False,
    "ALGORITHM": "HS256",
    "SIGNING_KEY": env("JWT_SIGNING_KEY", default="") or SECRET_KEY,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
    "TOKEN_TYPE_CLAIM": "token_type",
    "JTI_CLAIM": "jti",
    # Inactive/suspended/pending accounts are rejected at authentication
    # time even with an unexpired access token.
    "CHECK_USER_IS_ACTIVE": True,
    # Password change/reset revokes refresh sessions server-side; access
    # tokens remain valid until their short expiry (documented limit).
    "CHECK_REVOKE_TOKEN": False,
}

# ---------------------------------------------------------------------------
# Email (Day 6): no real provider is configured yet. Development uses
# the console backend (mail printed to the server console, NOT delivered);
# production defaults to SMTP with credentials from the environment only.
# Never claim real delivery works until a provider is provisioned.
# ---------------------------------------------------------------------------
EMAIL_BACKEND = env(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.console.EmailBackend",
)
EMAIL_HOST = env("EMAIL_HOST", default="localhost")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
EMAIL_USE_SSL = env.bool("EMAIL_USE_SSL", default=False)
EMAIL_TIMEOUT = env.int("EMAIL_TIMEOUT_SECONDS", default=10)
DEFAULT_FROM_EMAIL = env(
    "DEFAULT_FROM_EMAIL", default="no-reply@example.com"
)

# Frontend deep-link templates for auth emails. Must contain {uid} and
# {token} placeholders; the app/web frontend owns these routes.
FRONTEND_PASSWORD_RESET_URL = env(
    "FRONTEND_PASSWORD_RESET_URL",
    default="http://localhost:3000/reset-password?uid={uid}&token={token}",
)
FRONTEND_EMAIL_VERIFY_URL = env(
    "FRONTEND_EMAIL_VERIFY_URL",
    default="http://localhost:3000/verify-email?uid={uid}&token={token}",
)
# Password-reset token lifetime (Django PasswordResetTokenGenerator).
PASSWORD_RESET_TIMEOUT = env.int(
    "PASSWORD_RESET_TIMEOUT_HOURS", default=24
) * 3600
# Email-verification token lifetime (signed token, see accounts services).
EMAIL_VERIFICATION_TIMEOUT_HOURS = env.int(
    "EMAIL_VERIFICATION_TIMEOUT_HOURS", default=48
)

# ---------------------------------------------------------------------------
# Cache — locmem for now. DRF throttling counts live here, so with
# multiple API workers the effective limit is per-process until Redis
# (Day 2 design, future day) backs the cache.
# ---------------------------------------------------------------------------
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}

# ---------------------------------------------------------------------------
# Logging — console, consistent format. Never log passwords, tokens,
# secret keys, payment credentials, or sensitive user data.
# ---------------------------------------------------------------------------
LOG_LEVEL = env("LOG_LEVEL", default="INFO")
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": (
                "%(asctime)s %(levelname)s %(name)s %(message)s"
            ),
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
        },
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
        "django.request": {
            "handlers": ["console"],
            "level": "ERROR",
            "propagate": False,
        },
        # Query logs can contain parameter values; keep them out of
        # normal logs even when LOG_LEVEL=DEBUG.
        "django.db.backends": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
        "apps": {
            "handlers": ["console"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
    },
}

# Exposed for settings tests / diagnostics (no secret values).
ENVIRONMENT = os.getenv("DJANGO_ENVIRONMENT", "base")

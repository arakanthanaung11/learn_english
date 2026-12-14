"""Scoped rate throttles for public auth endpoints (Day 6).

Rates come from REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"] and are
env-configurable (THROTTLE_AUTH_*_RATE). Anonymous endpoints are keyed
by client IP (REMOTE_ADDR; NUM_PROXIES=0 so X-Forwarded-For cannot be
spoofed to evade limits until a trusted proxy is configured). Counts
live in the Django cache: locmem today (per process), Redis in the
future multi-worker deployment (Day 2 design).

Note: these subclass SimpleRateThrottle directly because DRF's
ScopedRateThrottle overwrites ``scope`` from ``view.throttle_scope``
and silently allows everything when the view does not set it.
"""

from rest_framework.throttling import SimpleRateThrottle


class _AuthThrottle(SimpleRateThrottle):
    scope = None

    def get_cache_key(self, request, view):
        if request.user and request.user.is_authenticated:
            ident = request.user.pk
        else:
            ident = self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class RegisterThrottle(_AuthThrottle):
    scope = "auth_register"


class LoginThrottle(_AuthThrottle):
    scope = "auth_login"


class RefreshThrottle(_AuthThrottle):
    scope = "auth_refresh"


class PasswordResetThrottle(_AuthThrottle):
    scope = "auth_password_reset"


class EmailResendThrottle(_AuthThrottle):
    scope = "auth_email_resend"

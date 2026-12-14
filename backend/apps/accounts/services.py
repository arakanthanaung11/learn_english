"""Service layer for accounts: provisioning, roles, status, devices,
and (Day 6) registration, login, JWT sessions, password change/reset,
and email verification. Views stay thin; all auth logic lives here.

Security rules enforced here:
- Raw refresh/reset/verification tokens are never stored or logged.
- Login/reset/resend responses never reveal whether an account exists.
- Refresh tokens rotate; reuse of a rotated/revoked token revokes the
  whole token family.
"""

import logging
import time
import uuid
from datetime import datetime, timezone as dt_timezone

import jwt as pyjwt
from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework_simplejwt.settings import api_settings as jwt_settings
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken

from .exceptions import (
    AccountNotActive,
    EmailAlreadyVerified,
    InvalidCredentials,
    InvalidEmailVerificationToken,
    InvalidPasswordResetToken,
    InvalidToken,
    TokenReuseDetected,
)
from .models import (
    User,
    UserDevice,
    UserProfile,
    UserRole,
    UserSession,
    UserSettings,
)

logger = logging.getLogger("apps.accounts")


@transaction.atomic
def ensure_user_defaults(user):
    """Idempotently create profile, settings, and default student role."""
    UserProfile.objects.get_or_create(user=user)
    UserSettings.objects.get_or_create(user=user)
    if not UserRole.objects.filter(
        user=user, role=UserRole.Role.STUDENT, revoked_at__isnull=True
    ).exists():
        UserRole.objects.create(user=user, role=UserRole.Role.STUDENT)
    if user.is_superuser and not UserRole.objects.filter(
        user=user, role=UserRole.Role.ADMIN, revoked_at__isnull=True
    ).exists():
        UserRole.objects.create(user=user, role=UserRole.Role.ADMIN)


@transaction.atomic
def create_user_with_defaults(email, password=None, **extra_fields):
    user = User.objects.create_user(email=email, password=password, **extra_fields)
    ensure_user_defaults(user)
    return user


@transaction.atomic
def assign_role(*, actor, user, role):
    """Grant a product role. Only staff/superusers may grant roles;
    users can never grant themselves teacher/admin (or any) roles."""
    if not (actor and actor.is_authenticated and (actor.is_staff or actor.is_superuser)):
        raise PermissionDenied("Only authorized staff may assign roles.")
    if role not in UserRole.Role.values:
        raise ValidationError(f"Unknown role: {role}")
    assignment = UserRole.objects.filter(
        user=user, role=role, revoked_at__isnull=True
    ).first()
    if assignment is None:
        assignment = UserRole.objects.create(
            user=user, role=role, granted_by=actor
        )
    return assignment


@transaction.atomic
def revoke_role(*, actor, user, role):
    if not (actor and actor.is_authenticated and (actor.is_staff or actor.is_superuser)):
        raise PermissionDenied("Only authorized staff may revoke roles.")
    return UserRole.objects.filter(
        user=user, role=role, revoked_at__isnull=True
    ).update(revoked_at=timezone.now())


@transaction.atomic
def set_account_status(*, user, status):
    """Transition account status, keeping is_active coherent."""
    if status not in User.AccountStatus.values:
        raise ValidationError(f"Unknown account status: {status}")
    user.account_status = status
    user.is_active = status == User.AccountStatus.ACTIVE
    user.full_clean(exclude=["password"])
    user.save(update_fields=["account_status", "is_active", "updated_at"])
    return user


@transaction.atomic
def register_device(*, user, device_id, platform, device_name="",
                    app_version="", os_version="", push_notification_token=""):
    """Register or reactivate a device. Returns (device, created)."""
    device, created = UserDevice.objects.get_or_create(
        user=user,
        device_id=device_id,
        defaults={"platform": platform},
    )
    device.platform = platform
    device.device_name = device_name
    device.app_version = app_version
    device.os_version = os_version
    if push_notification_token:
        device.push_notification_token = push_notification_token
    device.is_active = True
    device.last_seen_at = timezone.now()
    device.full_clean()
    device.save()
    return device, created


@transaction.atomic
def deactivate_device(*, user, device_id):
    """Deactivate one of the user's own devices; clears its push token.
    Returns True if a device was deactivated."""
    updated = UserDevice.objects.filter(user=user, id=device_id).update(
        is_active=False, push_notification_token="", updated_at=timezone.now()
    )
    return bool(updated)


# ---------------------------------------------------------------------------
# Day 6: registration, login, JWT sessions, password, email verification
# ---------------------------------------------------------------------------

# Dummy hash so login timing does not reveal whether an email exists.
_DUMMY_PASSWORD_HASH = make_password(None)


def extract_request_metadata(request):
    """(ip_address, user_agent) for session records, minimized.

    Only REMOTE_ADDR is trusted; X-Forwarded-For is ignored until a
    trusted-proxy configuration exists (spoofable otherwise).
    """
    ip = request.META.get("REMOTE_ADDR") or None
    user_agent = (request.META.get("HTTP_USER_AGENT") or "")[:255]
    return ip, user_agent


def _blacklist_session(session):
    """Blacklist a session's refresh token by jti only.

    Deliberately does NOT use RefreshToken.blacklist(), which stores
    the raw token in OutstandingToken.token; raw refresh tokens are
    never stored anywhere in this system.
    """
    outstanding, _ = OutstandingToken.objects.get_or_create(
        jti=session.refresh_token_jti.hex,
        defaults={
            "user": session.user,
            "token": "",
            "created_at": session.issued_at,
            "expires_at": session.expires_at,
        },
    )
    BlacklistedToken.objects.get_or_create(token=outstanding)


def _is_blacklisted(jti):
    return BlacklistedToken.objects.filter(token__jti=jti.hex).exists()


def revoke_sessions(queryset, *, reason):
    """Revoke + blacklist every not-yet-revoked session in queryset."""
    now = timezone.now()
    count = 0
    for session in queryset.filter(revoked_at__isnull=True):
        _blacklist_session(session)
        session.revoked_at = now
        session.revoke_reason = reason
        session.save(update_fields=["revoked_at", "revoke_reason", "updated_at"])
        count += 1
    return count


def revoke_all_sessions(user, *, reason, exclude_family_id=None):
    queryset = UserSession.objects.filter(user=user)
    if exclude_family_id is not None:
        queryset = queryset.exclude(token_family_id=exclude_family_id)
    return revoke_sessions(queryset, reason=reason)


def _issue_token_pair(user, *, family_id=None, device=None,
                      ip_address=None, user_agent=""):
    """Issue access+refresh pair and record the refresh session.

    Claims are minimal: user_id, token_type, jti, exp/iat, family_id.
    No personal data or entitlement claims (Day 2 ADR-007).
    """
    family_id = family_id or uuid.uuid4()
    refresh = RefreshToken.for_user(user)
    refresh["family_id"] = str(family_id)
    access = refresh.access_token
    access["family_id"] = str(family_id)
    issued_at = datetime.fromtimestamp(refresh["iat"], tz=dt_timezone.utc)
    expires_at = datetime.fromtimestamp(refresh["exp"], tz=dt_timezone.utc)
    session = UserSession.objects.create(
        user=user,
        device=device,
        refresh_token_jti=uuid.UUID(refresh["jti"]),
        token_family_id=family_id,
        issued_at=issued_at,
        expires_at=expires_at,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    return str(access), str(refresh), session


def _decode_refresh_claims(raw_token):
    """Verify signature (not expiry) and return claims, or raise.

    Expiry is checked by the caller after reuse detection, so an
    expired-but-rotated token still triggers family revocation.
    """
    try:
        claims = pyjwt.decode(
            raw_token,
            jwt_settings.SIGNING_KEY,
            algorithms=[jwt_settings.ALGORITHM],
            options={"verify_exp": False, "verify_aud": False},
        )
    except pyjwt.PyJWTError:
        raise InvalidToken()
    if claims.get("token_type") != "refresh":
        raise InvalidToken()
    try:
        claims["_jti_uuid"] = uuid.UUID(str(claims["jti"]))
        claims["_family_uuid"] = uuid.UUID(str(claims["family_id"]))
        claims["_user_uuid"] = uuid.UUID(str(claims["user_id"]))
        claims["_exp"] = int(claims["exp"])
    except (KeyError, TypeError, ValueError):
        raise InvalidToken()
    return claims


def register_user(*, email, password, first_name, last_name):
    """Create an account atomically with profile/settings/student role.

    Account status decision (docs/authentication_module.md): FR-004
    requires email verification before sensitive actions, with strict
    gating left as an owner-policy TBD, so new accounts start ACTIVE
    with email_verified_at=null and may sign in; a verification email
    is sent immediately. No JWT is issued on registration.
    """
    email = User.objects.normalize_email(email)
    if User.objects.filter(email__iexact=email).exists():
        raise ValidationError(
            {"email": "An account with this email already exists."}
        )
    try:
        with transaction.atomic():
            user = User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                account_status=User.AccountStatus.ACTIVE,
                is_active=True,
            )
            ensure_user_defaults(user)
    except IntegrityError:
        # Concurrent registration race on the unique email constraint.
        raise ValidationError(
            {"email": "An account with this email already exists."}
        )
    send_verification_email(user)
    return user


def login_user(*, email, password, ip_address=None, user_agent=""):
    """Authenticate by email+password; return (user, access, refresh).

    Unknown email and wrong password produce the identical generic
    error. Correct password on a non-active account produces a safe
    account_not_active error (no token issued).
    """
    email = User.objects.normalize_email(email or "")
    user = User.objects.filter(email__iexact=email).first()
    if user is None:
        check_password(password or "", _DUMMY_PASSWORD_HASH)
        raise InvalidCredentials()
    if not user.check_password(password or ""):
        raise InvalidCredentials()
    if not user.is_account_active:
        raise AccountNotActive()
    ensure_user_defaults(user)
    with transaction.atomic():
        access, refresh, _session = _issue_token_pair(
            user, ip_address=ip_address, user_agent=user_agent
        )
        user.last_login = timezone.now()
        user.save(update_fields=["last_login", "updated_at"])
    return user, access, refresh


def rotate_refresh_token(raw_token, *, ip_address=None, user_agent=""):
    """Rotate a refresh token; return (user, access, refresh).

    The presented token is blacklisted and its session marked rotated;
    a new pair is issued in the same family. Presenting an already
    rotated/revoked token is reuse: the whole family is revoked and
    blacklisted. Suspended/inactive/pending users cannot refresh.
    """
    claims = _decode_refresh_claims(raw_token)
    # Writes that must survive the error response (family revocation on
    # reuse) are committed first; the exception is raised afterwards,
    # never inside the atomic block that performed them.
    pending_error = None
    result = None
    with transaction.atomic():
        session = (
            UserSession.objects.select_for_update()
            .select_related("user")
            .filter(refresh_token_jti=claims["_jti_uuid"])
            .first()
        )
        if session is None or session.user_id != claims["_user_uuid"]:
            # Validly signed but unknown session (e.g. issued outside
            # the login flow): not trusted.
            pending_error = InvalidToken()
        elif session.rotated_at is not None or session.revoked_at is not None:
            revoke_sessions(
                UserSession.objects.filter(
                    token_family_id=session.token_family_id
                ),
                reason=UserSession.RevokeReason.REUSE_DETECTED,
            )
            logger.warning(
                "Refresh-token reuse detected; family revoked for user %s",
                session.user_id,
            )
            pending_error = TokenReuseDetected()
        elif _is_blacklisted(claims["_jti_uuid"]):
            revoke_sessions(
                UserSession.objects.filter(pk=session.pk),
                reason=UserSession.RevokeReason.ADMIN,
            )
            pending_error = InvalidToken()
        elif claims["_exp"] <= int(time.time()):
            pending_error = InvalidToken()
        elif not session.user.is_account_active:
            pending_error = AccountNotActive()
        else:
            user = session.user
            now = timezone.now()
            _blacklist_session(session)
            session.rotated_at = now
            session.last_used_at = now
            session.save(
                update_fields=["rotated_at", "last_used_at", "updated_at"]
            )
            access, refresh, _new_session = _issue_token_pair(
                user,
                family_id=session.token_family_id,
                device=session.device,
                ip_address=ip_address,
                user_agent=user_agent,
            )
            result = (user, access, refresh)
    if pending_error is not None:
        raise pending_error
    return result


def logout_user(*, user, raw_token):
    """Blacklist the presented refresh token and revoke its session.

    Idempotent and safe: invalid, expired, already-blacklisted, or
    another user's token is a no-op (still reported as logged out by
    the view). The access token remains valid until its short expiry;
    there is no instant access-token revocation (documented limit).
    """
    try:
        claims = _decode_refresh_claims(raw_token)
    except InvalidToken:
        return False
    if claims["_user_uuid"] != user.id:
        return False
    with transaction.atomic():
        session = UserSession.objects.filter(
            refresh_token_jti=claims["_jti_uuid"], user=user
        ).first()
        if session is None:
            return False
        revoke_sessions(
            UserSession.objects.filter(pk=session.pk),
            reason=UserSession.RevokeReason.LOGOUT,
        )
    return True


def change_password(*, user, old_password, new_password,
                    current_family_id=None):
    """Change password; revoke other sessions' refresh tokens.

    The current session (identified by the access token's family_id,
    when present) keeps its refresh token; all other families are
    revoked. Already-issued access tokens stay valid until expiry.
    """
    if not user.check_password(old_password or ""):
        raise ValidationError(
            {"old_password": "Current password is incorrect."}
        )
    with transaction.atomic():
        user.set_password(new_password)
        user.save(update_fields=["password", "updated_at"])
        revoke_all_sessions(
            user,
            reason=UserSession.RevokeReason.PASSWORD_CHANGE,
            exclude_family_id=current_family_id,
        )
    return user


def _uidb64(user):
    return urlsafe_base64_encode(force_bytes(user.pk))


def _user_from_uidb64(uid):
    try:
        pk = force_str(urlsafe_base64_decode(uid))
        return User.objects.filter(pk=pk).first()
    except (ValueError, TypeError, OverflowError):
        return None


def _build_frontend_link(template, *, uid, token):
    if "{uid}" in template and "{token}" in template:
        return template.format(uid=uid, token=token)
    separator = "&" if "?" in template else "?"
    return f"{template}{separator}uid={uid}&token={token}"


def _send_auth_email(*, subject, body, recipient):
    """Send auth mail; failures are logged (without tokens) and never
    fail the request or leak account existence. Development uses the
    console backend: mail is printed, not delivered."""
    try:
        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [recipient],
            fail_silently=False,
        )
    except Exception:
        logger.exception("Auth email could not be sent")


def request_password_reset(email):
    """Send a reset email if the account exists. Always silent about
    existence; the view returns the same generic response either way."""
    email = User.objects.normalize_email(email or "")
    user = User.objects.filter(email__iexact=email).first()
    if user is None or user.deleted_at is not None:
        return
    token = PasswordResetTokenGenerator().make_token(user)
    link = _build_frontend_link(
        settings.FRONTEND_PASSWORD_RESET_URL, uid=_uidb64(user), token=token
    )
    _send_auth_email(
        subject="Reset your password",
        body=(
            "We received a request to reset your password.\n\n"
            f"Reset it here: {link}\n\n"
            "This link expires soon and can be used once. "
            "If you did not request this, ignore this email."
        ),
        recipient=user.email,
    )


def confirm_password_reset(*, uid, token, new_password):
    """Validate the reset token, set the password, revoke all refresh
    sessions. Single-use in practice: the token hash covers the
    password hash and last_login, so it dies when either changes."""
    user = _user_from_uidb64(uid)
    if user is None or not PasswordResetTokenGenerator().check_token(
        user, token
    ):
        raise InvalidPasswordResetToken()
    with transaction.atomic():
        user.set_password(new_password)
        user.save(update_fields=["password", "updated_at"])
        revoke_all_sessions(
            user, reason=UserSession.RevokeReason.PASSWORD_RESET
        )
    return user


# Email verification: HMAC-signed token (Django signing, SECRET_KEY)
# carrying uid/email/expiry. Single-use via the email_verified_at
# state transition: once verified, the same token is rejected.
_VERIFICATION_SALT = "accounts.email-verification"


def _verification_signer():
    return signing.Signer(salt=_VERIFICATION_SALT)


def make_email_verification_token(user):
    payload = {
        "uid": str(user.pk),
        "email": user.email,
        "exp": int(time.time())
        + settings.EMAIL_VERIFICATION_TIMEOUT_HOURS * 3600,
    }
    return _verification_signer().sign_object(payload)


def send_verification_email(user):
    if user.email_verified_at is not None:
        return
    token = make_email_verification_token(user)
    link = _build_frontend_link(
        settings.FRONTEND_EMAIL_VERIFY_URL, uid=_uidb64(user), token=token
    )
    _send_auth_email(
        subject="Verify your email address",
        body=(
            "Welcome! Please verify your email address.\n\n"
            f"Verify here: {link}\n\n"
            "This link expires soon. If you did not create this "
            "account, ignore this email."
        ),
        recipient=user.email,
    )


def resend_verification_email(email):
    """Generic/silent like password reset: no existence leak, and no
    mail for unknown or already-verified addresses."""
    email = User.objects.normalize_email(email or "")
    user = User.objects.filter(email__iexact=email).first()
    if user is None or user.deleted_at is not None:
        return
    send_verification_email(user)


def verify_email(*, uid, token):
    """Verify email from uid+token. Sets email_verified_at; a
    pending_verification account becomes active. Suspended/inactive
    accounts record verification but are NOT reactivated."""
    user = _user_from_uidb64(uid)
    if user is None:
        raise InvalidEmailVerificationToken()
    try:
        payload = _verification_signer().unsign_object(token)
    except signing.BadSignature:
        raise InvalidEmailVerificationToken()
    if (
        payload.get("uid") != str(user.pk)
        or payload.get("email") != user.email
        or int(payload.get("exp", 0)) <= int(time.time())
    ):
        raise InvalidEmailVerificationToken()
    if user.email_verified_at is not None:
        raise EmailAlreadyVerified()
    with transaction.atomic():
        user.email_verified_at = timezone.now()
        update_fields = ["email_verified_at", "updated_at"]
        if user.account_status == User.AccountStatus.PENDING_VERIFICATION:
            user.account_status = User.AccountStatus.ACTIVE
            user.is_active = True
            update_fields += ["account_status", "is_active"]
        user.save(update_fields=update_fields)
    return user

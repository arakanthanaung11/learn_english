"""Service layer for accounts: provisioning, roles, status, devices."""

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from .models import User, UserDevice, UserProfile, UserRole, UserSettings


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

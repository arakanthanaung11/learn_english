"""Accounts permissions: account-status gate and product-role checks."""

from rest_framework.permissions import BasePermission

from .models import User, UserRole


class IsActiveAccount(BasePermission):
    """Authenticated AND account_status=active (and is_active).

    Suspended/inactive/pending-verification users are blocked from
    protected endpoints server-side, whatever credential they present.
    Day 6 JWT login/refresh apply the same rule, and
    JWTAuthentication rejects inactive users at authentication time.
    """

    message = "This account is not active."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.account_status == User.AccountStatus.ACTIVE
        )


def has_role(role):
    """Permission class factory for a single product role."""

    class HasRole(BasePermission):
        message = f"The '{role}' role is required."

        def has_permission(self, request, view):
            user = request.user
            if not (user and user.is_authenticated):
                return False
            if user.is_superuser:
                return True
            return user.has_role(role)

    HasRole.__name__ = f"HasRole_{role}"
    return HasRole


class IsTeacherOrAdmin(BasePermission):
    """Teacher/admin product role, or staff/superuser.

    Authoritative replacement for the Day 4 core group placeholder:
    teacher-only resources must never be readable by students.
    """

    message = "Teacher or administrator access is required."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_staff or user.is_superuser:
            return True
        return user.role_assignments.filter(
            role__in=[UserRole.Role.TEACHER, UserRole.Role.ADMIN],
            revoked_at__isnull=True,
        ).exists()


class IsEmailVerified(BasePermission):
    """Authenticated, active, and email-verified (FR-004).

    For future sensitive actions (purchases, recovery changes). Not
    applied to Day 6 endpoints: verification does not gate login or
    basic account use under current owner policy (TBD).
    """

    message = "Email verification is required for this action."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_account_active
            and user.email_verified_at is not None
        )

"""Accounts permissions: account-status gate and product-role checks."""

from rest_framework.permissions import BasePermission

from .models import User, UserRole


class IsActiveAccount(BasePermission):
    """Authenticated AND account_status=active (and is_active).

    Suspended/inactive/pending-verification users are blocked from
    protected endpoints server-side, whatever credential they present.
    Day 6 JWT issuance must apply the same rule at login/refresh.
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

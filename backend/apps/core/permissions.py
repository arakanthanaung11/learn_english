"""Shared permission conventions (foundation only).

Full role-based access control (student/teacher/admin per Day 1/Day 3)
arrives with the accounts app and JWT authentication on a later day.
These classes define the naming/convention future apps should reuse;
they intentionally rely only on Django's built-in staff flag and group
membership so no product role tables are assumed yet.
"""

from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """Allow staff/superuser accounts (platform administrators)."""

    message = "Administrator access is required."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and user.is_authenticated and (user.is_staff or user.is_superuser)
        )


class IsTeacherOrAdminRole(BasePermission):
    """Allow staff or users in the 'teacher'/'admin' groups.

    Placeholder convention for teacher-resource protection (Day 3):
    teacher-only materials must never be readable by students. The
    authoritative role model is designed in Day 3 (UserRole) and will
    replace the group check when accounts land.
    """

    message = "Teacher or administrator access is required."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_staff or user.is_superuser:
            return True
        return user.groups.filter(name__in=["teacher", "admin"]).exists()

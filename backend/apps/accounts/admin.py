"""Admin for accounts. Password changes use Django's secure forms;
hashes and push tokens are never displayed."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import (
    User,
    UserDevice,
    UserProfile,
    UserRole,
    UserSession,
    UserSettings,
)


class UserRoleInline(admin.TabularInline):
    model = UserRole
    fk_name = "user"
    extra = 0
    readonly_fields = ["id", "granted_at", "created_at", "updated_at"]
    fields = ["role", "granted_by", "granted_at", "revoked_at"]


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    extra = 0
    can_delete = False
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ["-date_joined"]
    list_display = [
        "email", "display_name", "roles_display", "account_status",
        "is_staff", "is_active", "date_joined",
    ]
    list_filter = ["account_status", "is_staff", "is_superuser", "is_active"]
    search_fields = ["email", "first_name", "last_name", "profile__display_name"]
    readonly_fields = [
        "id", "date_joined", "last_login", "email_verified_at",
        "deleted_at", "anonymized_at", "created_at", "updated_at",
    ]
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Personal info"), {"fields": ("first_name", "last_name")}),
        (_("Account status"), {"fields": ("account_status", "is_active", "email_verified_at")}),
        (_("Permissions"), {"fields": ("is_staff", "is_superuser", "groups", "user_permissions")}),
        (_("Important dates"), {"fields": ("last_login", "date_joined", "created_at", "updated_at")}),
        (_("Deletion"), {"fields": ("deleted_at", "anonymized_at")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "first_name", "last_name", "password1", "password2"),
        }),
    )
    inlines = [UserProfileInline, UserRoleInline]

    @admin.display(description="Display name")
    def display_name(self, obj):
        profile = getattr(obj, "profile", None)
        return profile.display_name if profile else ""

    @admin.display(description="Roles")
    def roles_display(self, obj):
        return ", ".join(obj.active_roles())


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "display_name", "current_cefr_level", "target_cefr_level", "country_code"]
    list_filter = ["current_cefr_level", "target_cefr_level"]
    search_fields = ["user__email", "display_name"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(UserSettings)
class UserSettingsAdmin(admin.ModelAdmin):
    list_display = ["user", "app_language", "theme_mode", "daily_goal_minutes"]
    list_filter = ["app_language", "theme_mode"]
    search_fields = ["user__email"]
    readonly_fields = ["id", "created_at", "updated_at"]


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ["user", "role", "granted_by", "granted_at", "revoked_at"]
    list_filter = ["role"]
    search_fields = ["user__email"]
    readonly_fields = ["id", "granted_at", "created_at", "updated_at"]


@admin.register(UserDevice)
class UserDeviceAdmin(admin.ModelAdmin):
    list_display = ["user", "platform", "device_name", "app_version", "is_active", "last_seen_at", "token_status"]
    list_filter = ["platform", "is_active"]
    search_fields = ["user__email", "device_name"]
    readonly_fields = ["id", "token_status", "created_at", "updated_at"]
    exclude = ["push_notification_token"]

    @admin.display(description="Push token")
    def token_status(self, obj):
        return "set" if obj.push_notification_token else "—"


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    """Refresh sessions: jti/family only — raw tokens are never stored."""

    list_display = [
        "user", "token_family_id", "issued_at", "expires_at",
        "rotated_at", "revoked_at", "revoke_reason",
    ]
    list_filter = ["revoke_reason"]
    search_fields = ["user__email", "refresh_token_jti", "token_family_id"]
    readonly_fields = [
        "id", "user", "device", "refresh_token_jti", "token_family_id",
        "issued_at", "expires_at", "last_used_at", "rotated_at",
        "ip_address", "user_agent", "created_at", "updated_at",
    ]

    def has_add_permission(self, request):
        return False

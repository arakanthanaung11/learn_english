"""Accounts models (Day 3 Domain A subset implemented on Day 5).

Implemented: User, UserRole, UserProfile, UserSettings, UserDevice
(Day 5), UserSession (Day 6).
Pending (later, designed in Day 3): UserLanguagePreference,
UserPrivacySettings, Language, MediaAsset.
Until Language/MediaAsset exist, language fields store codes and the
avatar stores an object-storage key/URL reference — never media blobs.
"""

import uuid
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin

from .managers import UserManager
from .validators import (
    APP_LANGUAGE_CHOICES,
    CEFR_CHOICES,
    validate_cefr_target,
    validate_country_code,
    validate_language_code,
)


class TimeStampedModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user: email login, UUID PK (AbstractBaseUser per Day 3)."""

    class AccountStatus(models.TextChoices):
        ACTIVE = "active", _("Active")
        INACTIVE = "inactive", _("Inactive")
        SUSPENDED = "suspended", _("Suspended")
        PENDING_VERIFICATION = "pending_verification", _("Pending verification")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(_("email address"), unique=True)
    first_name = models.CharField(_("first name"), max_length=150, blank=True)
    last_name = models.CharField(_("last name"), max_length=150, blank=True)
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_("False blocks login without deleting data. Kept coherent with account_status."),
    )
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Django Admin access gate; not a product role by itself."),
    )
    account_status = models.CharField(
        max_length=32,
        choices=AccountStatus.choices,
        default=AccountStatus.ACTIVE,
        db_index=True,
    )
    email_verified_at = models.DateTimeField(null=True, blank=True)
    date_joined = models.DateTimeField(default=timezone.now, db_index=True)
    # AbstractBaseUser provides last_login (Day 3 "last_login_at" semantics).
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)
    anonymized_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
        ordering = ["-date_joined"]
        constraints = [
            models.UniqueConstraint(
                Lower("email"), name="accounts_user_email_lower_unique"
            ),
        ]

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        # account_status is authoritative; is_active mirrors it so
        # Django's built-in login checks stay coherent.
        if self.account_status == self.AccountStatus.ACTIVE and not self.is_active:
            raise ValidationError(
                {"is_active": _("An active account must have is_active=True; change account_status instead.")}
            )
        if self.account_status != self.AccountStatus.ACTIVE and self.is_active:
            raise ValidationError(
                {"is_active": _("Non-active account_status requires is_active=False.")}
            )

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.email

    def get_short_name(self):
        return self.first_name or self.email

    @property
    def is_account_active(self):
        return self.is_active and self.account_status == self.AccountStatus.ACTIVE

    def active_roles(self):
        return list(
            self.role_assignments.filter(revoked_at__isnull=True)
            .values_list("role", flat=True)
        )

    def has_role(self, role):
        return self.role_assignments.filter(
            role=role, revoked_at__isnull=True
        ).exists()


class UserRole(TimeStampedModel):
    """Product role assignment; many per user, revocation is audited."""

    class Role(models.TextChoices):
        STUDENT = "student", _("Student")
        TEACHER = "teacher", _("Teacher")
        ADMIN = "admin", _("Admin")
        CONTENT_EDITOR = "content_editor", _("Content editor")
        CONTENT_REVIEWER = "content_reviewer", _("Content reviewer")
        SUPPORT = "support", _("Support")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="role_assignments",
    )
    role = models.CharField(max_length=32, choices=Role.choices, db_index=True)
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_roles",
        help_text=_("Admin who granted; null for the default student role."),
    )
    granted_at = models.DateTimeField(default=timezone.now)
    revoked_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["-granted_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role"],
                condition=models.Q(revoked_at__isnull=True),
                name="accounts_userrole_active_unique",
            )
        ]
        indexes = [models.Index(fields=["user", "revoked_at"])]

    def __str__(self):
        return f"{self.user.email}: {self.role}"


class UserProfile(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    display_name = models.CharField(max_length=80, blank=True)
    # Object-storage key or URL reference only (MediaAsset FK arrives
    # with the media/content apps); never a media blob in PostgreSQL.
    avatar = models.CharField(max_length=512, blank=True)
    bio = models.TextField(blank=True)
    # Optional, private, never exposed via API serializers. Collected
    # only if the age-gate decision requires it (Day 3 minimization).
    date_of_birth = models.DateField(null=True, blank=True)
    country_code = models.CharField(
        max_length=2, blank=True, validators=[validate_country_code]
    )
    native_language = models.CharField(
        max_length=8, blank=True, validators=[validate_language_code]
    )
    learning_language = models.CharField(
        max_length=8, default="en", validators=[validate_language_code]
    )
    current_cefr_level = models.CharField(
        max_length=8, choices=CEFR_CHOICES, default="A0", db_index=True
    )
    target_cefr_level = models.CharField(
        max_length=8, choices=CEFR_CHOICES, blank=True
    )
    placement_completed_at = models.DateTimeField(null=True, blank=True)
    timezone = models.CharField(max_length=64, default="UTC")

    def __str__(self):
        return f"Profile of {self.user.email}"

    def clean(self):
        super().clean()
        validate_cefr_target(self.current_cefr_level, self.target_cefr_level)


class UserSettings(TimeStampedModel):
    """App preferences 1:1 with User (Day 3 fields + Day 5 language/
    notification preferences until UserLanguagePreference lands)."""

    class ThemeMode(models.TextChoices):
        SYSTEM = "system", _("System")
        LIGHT = "light", _("Light")
        DARK = "dark", _("Dark")

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="settings",
    )
    # Stored preference only: the Flutter UI switches language locally
    # from bundled translations, with no internet required.
    app_language = models.CharField(
        max_length=8, choices=APP_LANGUAGE_CHOICES, default="en"
    )
    conversation_language = models.CharField(
        max_length=8, choices=APP_LANGUAGE_CHOICES, default="en"
    )
    theme_mode = models.CharField(
        max_length=16, choices=ThemeMode.choices, default=ThemeMode.SYSTEM
    )
    notification_enabled = models.BooleanField(default=True)
    daily_reminder_enabled = models.BooleanField(default=True)
    sound_enabled = models.BooleanField(default=True)
    haptics_enabled = models.BooleanField(default=True)
    auto_play_audio = models.BooleanField(default=True)
    audio_speed = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=Decimal("1.00"),
        validators=[MinValueValidator(Decimal("0.50")), MaxValueValidator(Decimal("2.00"))],
    )
    daily_goal_minutes = models.PositiveIntegerField(
        default=10,
        validators=[MinValueValidator(1), MaxValueValidator(240)],
    )
    gamification_opt_in = models.BooleanField(default=True)
    reduced_motion = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "user settings"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(daily_goal_minutes__gte=1, daily_goal_minutes__lte=240),
                name="accounts_settings_daily_goal_range",
            ),
            models.CheckConstraint(
                condition=models.Q(audio_speed__gte=Decimal("0.50"), audio_speed__lte=Decimal("2.00")),
                name="accounts_settings_audio_speed_range",
            ),
        ]

    def __str__(self):
        return f"Settings of {self.user.email}"


class UserDevice(TimeStampedModel):
    """Known client device for sessions/push/sync identity."""

    class Platform(models.TextChoices):
        ANDROID = "android", _("Android")
        IOS = "ios", _("iOS")
        WEB = "web", _("Web")
        DESKTOP = "desktop", _("Desktop")
        OTHER = "other", _("Other")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="devices",
    )
    # Client-generated stable install id (Day 3: device_uuid).
    device_id = models.UUIDField(db_index=True)
    platform = models.CharField(max_length=16, choices=Platform.choices, db_index=True)
    device_name = models.CharField(max_length=120, blank=True)
    app_version = models.CharField(max_length=32, blank=True)
    os_version = models.CharField(max_length=32, blank=True)
    # Write-only via API, never returned; cleared on deactivation.
    # Encryption at rest is a future hardening item.
    push_notification_token = models.CharField(max_length=512, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    last_seen_at = models.DateTimeField(default=timezone.now, db_index=True)
    trusted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-last_seen_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "device_id"],
                name="accounts_userdevice_user_device_unique",
            )
        ]
        indexes = [models.Index(fields=["user", "is_active"])]

    def __str__(self):
        return f"{self.user.email} · {self.platform} · {self.device_id}"


class UserSession(TimeStampedModel):
    """Refresh-token session tracking (Day 3 spec, implemented Day 6).

    One row per issued refresh token, identified by its ``jti`` claim.
    The raw refresh token is NEVER stored. ``token_family_id`` groups a
    login session across rotations: presenting an already-rotated or
    revoked token is treated as reuse (possible theft) and revokes the
    whole family. IP/user-agent are minimized, retention-limited
    security metadata (Day 3).
    """

    class RevokeReason(models.TextChoices):
        LOGOUT = "logout", _("Logout")
        PASSWORD_CHANGE = "password_change", _("Password change")
        PASSWORD_RESET = "password_reset", _("Password reset")
        REUSE_DETECTED = "reuse_detected", _("Refresh-token reuse detected")
        ADMIN = "admin", _("Admin action")
        EXPIRED = "expired", _("Expired")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    device = models.ForeignKey(
        UserDevice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sessions",
        help_text=_("Device that created the session, if known."),
    )
    refresh_token_jti = models.UUIDField(unique=True, db_index=True)
    token_family_id = models.UUIDField(db_index=True)
    issued_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(db_index=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    rotated_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True, db_index=True)
    revoke_reason = models.CharField(
        max_length=32, choices=RevokeReason.choices, blank=True
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-issued_at"]
        indexes = [
            models.Index(fields=["user", "revoked_at"]),
            models.Index(fields=["token_family_id", "revoked_at"]),
        ]

    def __str__(self):
        return f"Session {self.refresh_token_jti} for {self.user.email}"

    @property
    def is_usable(self):
        return (
            self.rotated_at is None
            and self.revoked_at is None
            and self.expires_at > timezone.now()
        )

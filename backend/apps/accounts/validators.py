"""Shared validators and choice helpers for the accounts app."""

import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

# CEFR levels; A0 is the Pre-A1 foundation track (Day 2 decision).
CEFR_LEVELS = ["A0", "A1", "A2", "B1", "B2", "C1", "C2"]
CEFR_CHOICES = [(level, level) for level in CEFR_LEVELS]
CEFR_ORDER = {level: index for index, level in enumerate(CEFR_LEVELS)}

# UI/app languages available initially. Adding a language is a code +
# migration change for the choice list; stored values are plain codes.
APP_LANGUAGE_CHOICES = [("en", _("English")), ("my", _("Myanmar"))]

_LANGUAGE_CODE_RE = re.compile(r"^[a-z]{2,3}(-[A-Z]{2})?$")
_COUNTRY_CODE_RE = re.compile(r"^[A-Z]{2}$")


def validate_language_code(value):
    """Accept ISO-style codes (en, my, pt-BR) for future languages."""
    if value and not _LANGUAGE_CODE_RE.match(value):
        raise ValidationError(
            _("%(value)r is not a valid language code."),
            params={"value": value},
        )


def validate_country_code(value):
    if value and not _COUNTRY_CODE_RE.match(value):
        raise ValidationError(
            _("%(value)r is not an ISO 3166-1 alpha-2 country code."),
            params={"value": value},
        )


def validate_cefr_target(current, target):
    """Target level must not be below the current level."""
    if current and target:
        if CEFR_ORDER.get(target, -1) < CEFR_ORDER.get(current, 99):
            raise ValidationError(
                {"target_cefr_level": _("Target level must be at or above the current level.")}
            )

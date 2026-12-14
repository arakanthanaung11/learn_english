"""Provision default profile/settings/role for every new user."""

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def provision_user_defaults(sender, instance, created, **kwargs):
    if created and not kwargs.get("raw"):
        from .services import ensure_user_defaults

        ensure_user_defaults(instance)

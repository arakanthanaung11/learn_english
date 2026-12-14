from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Shared foundation app: health, errors, permission conventions.

    No business logic and no models live here (Day 2/Day 3: core stays
    small and dependency-free).
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
    label = "core"
    verbose_name = "Core"

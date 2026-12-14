from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
    label = "accounts"
    verbose_name = "Accounts"

    def ready(self):
        # Register the post_save receiver that provisions default
        # profile/settings/student-role rows for every new user,
        # however the user was created (manager, admin, shell).
        from . import signals  # noqa: F401

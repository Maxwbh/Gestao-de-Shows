from django.apps import AppConfig


class ComumConfig(AppConfig):
    name = "comum"

    def ready(self):
        from . import checks  # noqa: F401

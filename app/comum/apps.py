from django.apps import AppConfig


class ComumConfig(AppConfig):
    name = "comum"

    def ready(self):
        from django.db.backends.signals import connection_created

        from . import checks  # noqa: F401
        from .banco import fixar_search_path

        connection_created.connect(fixar_search_path, dispatch_uid="comum.fixar_search_path")

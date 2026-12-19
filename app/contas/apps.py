from django.apps import AppConfig


class ContasConfig(AppConfig):
    name = "contas"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        from django.contrib.auth.signals import user_logged_in

        from .equipe import registrar_acesso

        def ao_entrar(sender, request, user, **kwargs):
            registrar_acesso(user)  # Último acesso na lista da equipe (HU-004)

        user_logged_in.connect(ao_entrar, weak=False, dispatch_uid="contas.ultimo_acesso")

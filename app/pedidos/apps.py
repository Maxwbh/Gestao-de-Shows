from django.apps import AppConfig


class PedidosConfig(AppConfig):
    name = "pedidos"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        from django.contrib.auth.signals import user_logged_in

        from .carrinho import juntar_ao_entrar

        def ao_entrar(sender, request, user, **kwargs):
            if request is not None and hasattr(request, "session"):
                juntar_ao_entrar(request, user)

        user_logged_in.connect(ao_entrar, weak=False, dispatch_uid="pedidos.juntar_carrinho")

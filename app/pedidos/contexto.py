def carrinho(request):
    """Quantidade no carrinho para o menu do comprador (B10)."""
    from .carrinho import quantidade

    if request.path.startswith(("/painel/", "/suporte/", "/static/", "/media/")):
        return {}
    return {"no_carrinho": quantidade(request)}

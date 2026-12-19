def marca(request):
    """Nome da produtora ao lado de "Gestão de Shows" no cabeçalho (revisão de UX, 4ª rodada).
    Lido só quando o template usa: a consulta é preguiçosa."""
    from django.utils.functional import SimpleLazyObject

    def _nome():
        from configuracoes.models import Produtora

        p = Produtora.objects.filter(pk=1).only("nome_fantasia").first()
        return p.nome_fantasia if p else ""

    return {"nome_produtora": SimpleLazyObject(_nome)}

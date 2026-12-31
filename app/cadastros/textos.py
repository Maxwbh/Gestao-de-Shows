"""Políticas e textos legais com versões (HU-172) e política própria do evento (HU-019).

Cada texto tem versões. A publicada é somente leitura; para mudar, cria-se um rascunho a
partir da vigente, pré-visualiza e publica. Publicar substitui a vigente sem apagá-la. O
pedido e a conta guardam a versão aceita (AceitePolitica, Consentimento).
"""
from django.db import transaction
from django.db.models import Max

from contas.equipe import auditar

from .models import TextoLegal, VersaoTextoLegal

V = VersaoTextoLegal.Situacao
TIPOS = [TextoLegal.TERMOS_DE_USO, TextoLegal.PRIVACIDADE, TextoLegal.POLITICA_EVENTO]
SLUGS = {"termos": TextoLegal.TERMOS_DE_USO, "privacidade": TextoLegal.PRIVACIDADE, "politica": TextoLegal.POLITICA_EVENTO}
NOMES = {TextoLegal.TERMOS_DE_USO: "Termos de Uso", TextoLegal.PRIVACIDADE: "Política de Privacidade",
         TextoLegal.POLITICA_EVENTO: "Política padrão dos eventos"}
AJUDA = {
    TextoLegal.TERMOS_DE_USO: "O comprador aceita ao criar a conta. Aparece em /termos/.",
    TextoLegal.PRIVACIDADE: "O comprador aceita ao criar a conta. Aparece em /privacidade/.",
    TextoLegal.POLITICA_EVENTO: ("Cancelamento e reembolso, transferência, meia-entrada e crianças. Aparece na página de cada "
                                 "evento que usa a padrão; o comprador aceita na etapa Participantes."),
}
PADRAO = {
    TextoLegal.TERMOS_DE_USO: ("Termos de Uso", "Escreva aqui os Termos de Uso do site de venda de ingressos."),
    TextoLegal.PRIVACIDADE: ("Política de Privacidade", "Escreva aqui como os dados pessoais são tratados (LGPD)."),
    TextoLegal.POLITICA_EVENTO: ("Política do evento", (
        "Cancelamento e reembolso: até 7 dias depois da compra (arrependimento, CDC art. 49), com devolução integral pelo "
        "mesmo meio de pagamento.\nTransferência: o ingresso não pode ser transferido.\n"
        "Meia-entrada: apresente na entrada o documento que comprova o direito.\n"
        "Crianças até 2 anos não pagam e entram no colo do responsável.")),
}


class TextoRecusado(Exception):
    """Motivo para a tela."""


def vigente(tipo, evento=None):
    return VersaoTextoLegal.objects.filter(tipo=tipo, evento=evento, situacao=V.PUBLICADA).first()


def rascunho(tipo, evento=None):
    return VersaoTextoLegal.objects.filter(tipo=tipo, evento=evento, situacao=V.RASCUNHO).order_by("-versao").first()


def historico(tipo, evento=None):
    return (VersaoTextoLegal.objects.filter(tipo=tipo, evento=evento).select_related("publicada_por")
            .order_by("-versao"))


def _objeto(versao):
    return f"{versao.tipo}{':' + str(versao.evento_id) if versao.evento_id else ''}"


def novo_rascunho(tipo, usuario, evento=None):
    """Rascunho com base na vigente (no evento, na vigente própria ou na padrão). Se já existe, volta o mesmo."""
    with transaction.atomic():
        atual = rascunho(tipo, evento)
        if atual:
            return atual
        base = vigente(tipo, evento) or (vigente(tipo) if evento else None)
        titulo, texto = (base.titulo, base.texto) if base else PADRAO[tipo]
        if evento and not vigente(tipo, evento):
            titulo = f"Política do evento {evento.nome}"[:160]
        n = (VersaoTextoLegal.objects.filter(tipo=tipo, evento=evento).aggregate(n=Max("versao"))["n"] or 0) + 1
        r = VersaoTextoLegal.objects.create(tipo=tipo, evento=evento, versao=n, titulo=titulo, texto=texto)
        auditar(usuario, "texto.rascunho", "texto_legal", _objeto(r), depois={"versao": n})
        return r


def validar(tipo, titulo, texto):
    erros = {}
    if not (titulo or "").strip():
        erros["titulo"] = "Informe o título."
    if not (texto or "").strip():
        erros["texto"] = "Escreva o texto."
    elif tipo == TextoLegal.POLITICA_EVENTO and "7 dias" not in " ".join(texto.lower().split()):
        erros["texto"] = ("A política precisa manter o arrependimento de 7 dias depois da compra (CDC art. 49). "
                          "Escreva \"7 dias\" no texto.")
    return erros


def salvar(versao, titulo, texto, usuario):
    """Grava o rascunho. Devolve os erros por campo (vazio = salvo)."""
    erros = validar(versao.tipo, titulo, texto)
    if erros:
        return erros
    with transaction.atomic():
        r = VersaoTextoLegal.objects.select_for_update().get(pk=versao.pk)
        if r.situacao != V.RASCUNHO:
            raise TextoRecusado("Versão publicada não muda. Crie um rascunho a partir dela.")
        r.titulo, r.texto = titulo.strip()[:160], texto.strip()
        r.save(update_fields=["titulo", "texto", "atualizado_em"])
        auditar(usuario, "texto.salvar", "texto_legal", _objeto(r), depois={"versao": r.versao})
    versao.titulo, versao.texto = r.titulo, r.texto
    return {}


def publicar(versao, usuario, agora):
    """O rascunho vira a versão vigente; a anterior fica substituída (não é apagada)."""
    with transaction.atomic():
        r = VersaoTextoLegal.objects.select_for_update().get(pk=versao.pk)
        if r.situacao != V.RASCUNHO:
            raise TextoRecusado("Só um rascunho pode ser publicado.")
        erros = validar(r.tipo, r.titulo, r.texto)
        if erros:
            raise TextoRecusado(" ".join(erros.values()))
        anterior = vigente(r.tipo, r.evento)
        if anterior:
            anterior.situacao = V.SUBSTITUIDA
            anterior.save(update_fields=["situacao", "atualizado_em"])
        r.situacao, r.publicada_em, r.publicada_por = V.PUBLICADA, agora, usuario
        r.save(update_fields=["situacao", "publicada_em", "publicada_por", "atualizado_em"])
        auditar(usuario, "texto.publicar", "texto_legal", _objeto(r), depois={"versao": r.versao},
                antes={"versao": anterior.versao} if anterior else None)
    return r


def descartar(versao, usuario):
    with transaction.atomic():
        apagados, _ = VersaoTextoLegal.objects.filter(pk=versao.pk, situacao=V.RASCUNHO).delete()
        if apagados:
            auditar(usuario, "texto.descartar", "texto_legal", _objeto(versao), antes={"versao": versao.versao})
    return bool(apagados)


def usar_padrao(evento, padrao, usuario):
    """Política do evento: a padrão da produtora ou o texto próprio (só com versão própria publicada)."""
    if not padrao and not vigente(TextoLegal.POLITICA_EVENTO, evento):
        raise TextoRecusado("Publique o texto próprio antes de usá-lo no evento.")
    if evento.usa_politica_padrao == padrao:
        return
    antes = evento.usa_politica_padrao
    evento.usa_politica_padrao = padrao
    evento.save(update_fields=["usa_politica_padrao", "atualizado_em"])
    auditar(usuario, "evento.politica", "evento", evento.pk, depois={"usa_padrao": padrao}, antes={"usa_padrao": antes})

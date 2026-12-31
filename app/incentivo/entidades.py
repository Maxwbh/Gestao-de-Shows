"""Entidades e lotes de cortesia (HU-193).

O lote vira um pedido sem cobrança com os ingressos da sessão (R$ 0,00), no nome da
entidade: reserva os lugares na hora e cada ingresso tem QR Code para a portaria. A
entidade recebe um link (ou o PDF) e o responsável pode preencher o nome de cada
beneficiário. Os ingressos não são enviados um a um por e-mail.
"""
import re
from dataclasses import dataclass, field

from django.core import signing
from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone

from comum import cnpj as busca_cnpj
from comum.models import normalizar
from pedidos.models import Ingresso, ItemPedido, Pedido

from .models import Entidade, LoteCortesia

SAL_LINK = "incentivo.lote"
PREFIXO_BENEFICIARIO = "Beneficiário "
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CAMPOS = ("nome", "cnpj", "tipo", "responsavel", "email", "telefone")


class LoteRecusado(Exception):
    pass


# --- Entidades ---

def dados_de(entidade=None):
    if entidade is None:
        return {k: "" for k in CAMPOS} | {"tipo": Entidade.Tipo.ESCOLA_PUBLICA}
    d = {k: getattr(entidade, k) for k in CAMPOS}
    d["cnpj"] = busca_cnpj.formatar(entidade.cnpj) if entidade.cnpj else ""
    return d


def ler(post):
    return {k: post.get(k, "").strip() for k in CAMPOS}


def preencher_pelo_cnpj(d):
    """Nome (fantasia ou razão social), e-mail e telefone pela Receita, só nos campos vazios."""
    if not busca_cnpj.valido(d["cnpj"]):
        return d, "CNPJ inválido: confira os 14 caracteres e os 2 dígitos finais", ""
    try:
        r = busca_cnpj.buscar(d["cnpj"])
    except busca_cnpj.CnpjNaoEncontrado:
        return d, "CNPJ não encontrado na Receita. Confira o número ou preencha à mão", ""
    except busca_cnpj.CnpjIndisponivel:
        return d, "", "A busca do CNPJ está indisponível agora. Preencha os dados à mão."
    novos = {"cnpj": busca_cnpj.formatar(r.cnpj)}
    for campo, valor in (("nome", r.nome_fantasia or r.razao_social), ("email", r.email), ("telefone", r.telefone)):
        if not d[campo] and valor:
            novos[campo] = valor
    return d | novos, "", "Dados preenchidos pelo CNPJ (Receita Federal, via BrasilAPI). Confira antes de salvar."


def validar(d, entidade=None):
    e = {}
    if not d["nome"]:
        e["nome"] = "Informe o nome da entidade"
    elif Entidade.objects.filter(nome_normalizado=normalizar(d["nome"])).exclude(pk=getattr(entidade, "pk", None)).exists():
        e["nome"] = "Já existe uma entidade com este nome"
    if d["cnpj"] and not busca_cnpj.valido(d["cnpj"]):
        e["cnpj"] = "CNPJ inválido"
    elif d["cnpj"]:
        outra = Entidade.objects.filter(cnpj=busca_cnpj.normalizar(d["cnpj"])).exclude(pk=getattr(entidade, "pk", None)).first()
        if outra:
            situacao = "" if outra.ativo else " (inativa)"
            e["cnpj"] = f"Este CNPJ já está na entidade “{outra.nome}”{situacao}. Abra aquela entidade em vez de criar outra"
    if d["tipo"] not in Entidade.Tipo.values:
        e["tipo"] = "Escolha o tipo"
    if d["email"] and not EMAIL.match(d["email"]):
        e["email"] = "E-mail inválido"
    return e


def mudar_situacao(entidade, ativo, usuario):
    """Ativar ou inativar, com auditoria (plano de UX, B3)."""
    from privacidade.models import RegistroAuditoria

    antes = entidade.ativo
    entidade.ativo = ativo
    entidade.save(update_fields=["ativo", "atualizado_em"])
    RegistroAuditoria.objects.create(usuario=usuario, acao="incentivo.entidade_" + ("ativar" if ativo else "inativar"),
                                     objeto_tipo="entidade", objeto_id=str(entidade.pk),
                                     antes={"ativo": antes}, depois={"ativo": ativo, "nome": entidade.nome})


def salvar(d, usuario, entidade=None):
    from privacidade.models import RegistroAuditoria

    novo = entidade is None
    entidade = entidade or Entidade()
    for k in CAMPOS:
        setattr(entidade, k, d[k])
    entidade.cnpj = busca_cnpj.normalizar(d["cnpj"]) if d["cnpj"] else ""
    entidade.save()
    RegistroAuditoria.objects.create(usuario=usuario, acao="incentivo.entidade_" + ("criar" if novo else "alterar"),
                                     objeto_tipo="entidade", objeto_id=str(entidade.pk), depois={"nome": entidade.nome})
    return entidade


# --- Lotes ---

def _tipo_e_entrada(evento):
    from ingressos.models import TipoIngresso

    for tipo in TipoIngresso.objects.filter(evento=evento, ativo=True).order_by("-visivel", "ordem", "pk"):
        entrada = tipo.tipos_entrada.filter(eh_meia_entrada=False).first()
        if entrada:
            return tipo, entrada
    raise LoteRecusado("O evento precisa de um ingresso com Inteira para emitir as cortesias.")


@dataclass
class LeituraLote:
    dados: dict
    erros: dict = field(default_factory=dict)
    entidade: Entidade | None = None
    sessao: object = None
    quantidade: int = 0


def ler_lote(evento, post, cotas, sessoes):
    d = {k: post.get(k, "").strip() for k in ("entidade", "sessao", "quantidade", "cota", "redistribuir")}
    r = LeituraLote(dados=d)
    r.entidade = Entidade.objects.filter(pk=d["entidade"], ativo=True).first() if d["entidade"].isdecimal() else None
    if r.entidade is None:
        r.erros["entidade"] = "Escolha a entidade"
    r.sessao = next((s for s in sessoes if str(s.pk) == d["sessao"]), None)
    if r.sessao is None:
        r.erros["sessao"] = "Escolha a sessão"
    r.quantidade = int(d["quantidade"]) if d["quantidade"].isdecimal() else 0
    if not 1 <= r.quantidade <= 500:
        r.erros["quantidade"] = "Informe de 1 a 500 ingressos"
    if d["cota"] and d["cota"] not in {c["chave"] for c in cotas}:
        r.erros["cota"] = "Escolha uma cota da regra"
    if d["redistribuir"]:
        origem = LoteCortesia.objects.filter(pk=d["redistribuir"], evento=evento).first() if d["redistribuir"].isdecimal() else None
        if origem is None or origem.liberados < 1:
            r.erros["quantidade"] = "Não há ingressos liberados para redistribuir neste lote"
        else:
            if r.quantidade > origem.liberados:
                r.erros["quantidade"] = f"Redistribua até {origem.liberados} ingressos"
            if d["cota"] != origem.cota:
                r.erros["cota"] = "A redistribuição vai para a mesma cota do lote de origem"
        r.dados["origem"] = origem
    return r


def gerar(evento, leitura, usuario, agora=None):
    """Cria o pedido sem cobrança com os ingressos do lote. Levanta LoteRecusado sem lugares."""
    from eventos import publicacao
    from eventos.models import Sessao
    from pedidos import emissao
    from pedidos.compra import _novo_numero

    agora = agora or timezone.now()
    tipo, entrada = _tipo_e_entrada(evento)
    origem = leitura.dados.get("origem")
    with transaction.atomic():
        if origem is not None:
            if LoteCortesia.objects.filter(pk=origem.pk, liberados__gte=leitura.quantidade).update(
                    liberados=F("liberados") - leitura.quantidade) != 1:
                raise LoteRecusado("Os ingressos liberados deste lote já foram redistribuídos.")
        if not Sessao.objects.reservar_lugares(leitura.sessao.pk, leitura.quantidade):
            raise LoteRecusado(f"A sessão não tem {leitura.quantidade} lugares livres.")
        for _ in range(3):
            try:
                with transaction.atomic():
                    pedido = Pedido.objects.create(
                        numero=_novo_numero(), tipo=Pedido.Tipo.INGRESSOS, origem=Pedido.Origem.SEM_COBRANCA, comprador=usuario,
                        situacao=Pedido.Situacao.CONFIRMADO, reserva_expira_em=agora, confirmado_em=agora, emitido_por=usuario,
                        subtotal=tipo.preco_inteira * leitura.quantidade, desconto=tipo.preco_inteira * leitura.quantidade, total=0)
                break
            except IntegrityError:
                continue
        else:
            raise LoteRecusado("Não foi possível gerar o pedido. Tente de novo.")
        email = leitura.entidade.email or usuario.email
        for n in range(1, leitura.quantidade + 1):
            nome = f"{PREFIXO_BENEFICIARIO}{n} · {leitura.entidade.nome}"[:150]
            item = ItemPedido.objects.create(
                pedido=pedido, tipo=ItemPedido.Tipo.INGRESSO, sessao=leitura.sessao, tipo_ingresso=tipo, tipo_entrada=entrada,
                participante_nome=nome, participante_email=email, preco_unitario=tipo.preco_inteira,
                desconto=tipo.preco_inteira, valor_final=0)
            Ingresso.objects.create(item=item, sessao=leitura.sessao, participante_nome=nome, participante_email=email,
                                    **emissao.dados_novo_ingresso())
        lote = LoteCortesia.objects.create(evento=evento, entidade=leitura.entidade, sessao=leitura.sessao,
                                           quantidade=leitura.quantidade, cota=leitura.dados["cota"], pedido=pedido,
                                           redistribuido_de=origem, criado_por=usuario)
        publicacao.auditar(usuario, "incentivo.lote_gerar", evento,
                           {"lote": lote.pk, "entidade": lote.entidade.nome, "quantidade": lote.quantidade, "cota": lote.cota,
                            **({"redistribuido_de": origem.pk} if origem else {})})
    for pk in Ingresso.objects.filter(item__pedido=pedido).values_list("pk", flat=True):
        emissao.emitir(pk)
    return lote


def ingressos(lote):
    return Ingresso.objects.filter(item__pedido=lote.pedido).select_related("item").order_by("pk")


def resgatado(ingresso):
    return not ingresso.participante_nome.startswith(PREFIXO_BENEFICIARIO)


def numeros(lote):
    """Emitidos, resgatados (nome do beneficiário preenchido), presentes (check-in) e cancelados."""
    lista = list(ingressos(lote))
    validos = [i for i in lista if i.situacao != Ingresso.Situacao.CANCELADO]
    return {"emitidos": len(validos), "resgatados": sum(1 for i in validos if resgatado(i)),
            "presentes": sum(1 for i in validos if i.situacao == Ingresso.Situacao.USADO),
            "cancelados": len(lista) - len(validos)}


def liberar_nao_usados(lote, usuario, cancelar=False):
    """Cancela os ingressos sem check-in e devolve os lugares; ficam liberados para redistribuir na mesma cota."""
    from eventos import publicacao
    from eventos.models import Sessao

    with transaction.atomic():
        lote = LoteCortesia.objects.select_for_update().get(pk=lote.pk)
        sobras = list(Ingresso.objects.filter(item__pedido=lote.pedido, situacao__in=[
            Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.EMITINDO, Ingresso.Situacao.FALHA_EMISSAO]))
        agora = timezone.now()
        for ing in sobras:
            Ingresso.objects.filter(pk=ing.pk).update(situacao=Ingresso.Situacao.CANCELADO, cancelado_em=agora, atualizado_em=agora)
            ItemPedido.objects.filter(pk=ing.item_id).update(situacao=ItemPedido.Situacao.CANCELADO, atualizado_em=agora)
        if sobras:
            Sessao.objects.liberar_lugares(lote.sessao_id, len(sobras))
        lote.liberados += len(sobras)
        if cancelar:
            lote.situacao = LoteCortesia.Situacao.CANCELADO
        lote.save(update_fields=["liberados", "situacao", "atualizado_em"])
        publicacao.auditar(usuario, "incentivo.lote_" + ("cancelar" if cancelar else "liberar"), lote.evento,
                           {"lote": lote.pk, "entidade": lote.entidade.nome, "liberados": len(sobras)})
    return len(sobras)


def link(lote):
    from django.conf import settings
    from django.urls import reverse

    return f"{settings.SITE_URL}{reverse('incentivo_pub:lote', args=[signing.dumps(lote.pk, salt=SAL_LINK)])}"


def lote_do_link(chave):
    try:
        pk = signing.loads(chave, salt=SAL_LINK)
    except signing.BadSignature:
        return None
    return LoteCortesia.objects.select_related("entidade", "sessao", "evento").filter(pk=pk).first()


def nomear(lote, post):
    """O responsável preenche o nome dos beneficiários (opcional). Devolve quantos mudaram."""
    mudou = 0
    for ing in ingressos(lote).filter(situacao__in=[Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.USADO]):
        nome = " ".join(post.get(f"nome-{ing.pk}", "").split())[:150]
        if nome and nome != ing.participante_nome:
            Ingresso.objects.filter(pk=ing.pk).update(participante_nome=nome, atualizado_em=timezone.now())
            ItemPedido.objects.filter(pk=ing.item_id).update(participante_nome=nome)
            mudou += 1
    return mudou


def pdf_ingressos(lote):
    """Um PDF com todos os ingressos válidos do lote, um por página."""
    from pedidos import emissao

    return emissao.pdf_varios(list(ingressos(lote).exclude(situacao=Ingresso.Situacao.CANCELADO)))


def comprovante_pdf(lote, gerado_em):
    """Comprovante do lote para a prestação de contas."""
    from fpdf import FPDF

    from comum import datas
    from pedidos.emissao import _latin1

    fuso = lote.evento.fuso_horario
    n = numeros(lote)
    doc = FPDF(format="A4", unit="mm")
    doc.set_title(_latin1(f"Comprovante do lote de cortesias - {lote.entidade.nome}"))
    doc.add_page()
    doc.set_font("Helvetica", "B", 16)
    doc.multi_cell(0, 8, _latin1("Comprovante de cortesias para entidade"), new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "", 11)
    linhas = [("Evento", lote.evento.nome), ("Sessão", datas.exibir(lote.sessao.inicio, fuso)),
              ("Entidade", f"{lote.entidade.nome} ({lote.entidade.get_tipo_display()})"),
              ("CNPJ", busca_cnpj.formatar(lote.entidade.cnpj) if lote.entidade.cnpj else "-"),
              ("Responsável", lote.entidade.responsavel or "-"), ("Contato", " · ".join(
                  x for x in (lote.entidade.email, lote.entidade.telefone) if x) or "-"),
              ("Cota", lote.cota or "-"), ("Quantidade", str(lote.quantidade)),
              ("Emitido em", datas.exibir(lote.criado_em, fuso)),
              ("Emitidos / resgatados / presentes", f"{n['emitidos']} / {n['resgatados']} / {n['presentes']}"),
              ("Situação", lote.get_situacao_display() + (f" · {lote.liberados} liberados" if lote.liberados else ""))]
    for rotulo, valor in linhas:
        doc.set_font("Helvetica", "B", 10)
        doc.cell(60, 6, _latin1(rotulo))
        doc.set_font("Helvetica", "", 10)
        doc.multi_cell(0, 6, _latin1(valor), new_x="LMARGIN", new_y="NEXT")
    doc.ln(4)
    doc.set_font("Helvetica", "B", 10)
    doc.cell(30, 6, _latin1("Código"))
    doc.cell(110, 6, _latin1("Beneficiário"))
    doc.cell(0, 6, _latin1("Situação"), new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "", 9)
    for ing in ingressos(lote):
        doc.cell(30, 5, ing.codigo_curto)
        doc.cell(110, 5, _latin1(ing.participante_nome[:70]))
        doc.cell(0, 5, _latin1("Presente" if ing.situacao == Ingresso.Situacao.USADO else ing.get_situacao_display()),
                 new_x="LMARGIN", new_y="NEXT")
    doc.ln(4)
    doc.set_font("Helvetica", "", 8)
    doc.multi_cell(0, 4, _latin1(f"Gerado em {datas.exibir(gerado_em, fuso)}."), new_x="LMARGIN", new_y="NEXT")
    return bytes(doc.output())


def cota_dos_lotes(evento):
    """{pedido_id: cota} dos lotes do evento, para o plano (HU-192) contar as cortesias das entidades."""
    return dict(LoteCortesia.objects.filter(evento=evento).values_list("pedido_id", "cota"))

"""Carrinho do comprador (HU-050, HU-052, HU-165, B02/B03/B10).

Um carrinho por conta; o visitante tem um carrinho guardado na sessão do
navegador, que passa para a conta ao entrar. O carrinho não reserva lugar: a
reserva começa ao continuar (``compra.continuar``). Cada linha é 1 ingresso.
O desconto do cupom mostrado aqui é previsto; o uso só é reservado no pedido.
"""
import secrets
from collections import OrderedDict
from dataclasses import dataclass, field
from decimal import Decimal

from django.db import transaction
from django.db.models import Q

from cupons.models import Cupom, UsoCupom
from cupons.servicos import CupomRecusado, calcular_desconto, usos_do_comprador, validar_para
from eventos import publicacao
from eventos.models import Evento, JanelaVenda, Sessao
from ingressos.servicos import preco_da_meia

from .models import Carrinho, ItemCarrinho

CHAVE = "carrinho_id"


def brl(valor):
    texto = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}"


# --- Carrinho da sessão ou da conta ---

def obter(request, criar=False):
    """Carrinho da conta (logado) ou do visitante (sessão do navegador)."""
    if request.user.is_authenticated:
        carrinho = Carrinho.objects.filter(usuario=request.user).first()
        if carrinho is None and criar:
            carrinho, _ = Carrinho.objects.get_or_create(usuario=request.user)
        return carrinho
    carrinho = Carrinho.objects.filter(pk=request.session.get(CHAVE), usuario=None).first()
    if carrinho is None and criar:
        carrinho = Carrinho.objects.create(chave_sessao=secrets.token_hex(16))
        request.session[CHAVE] = carrinho.pk
    return carrinho


def juntar_ao_entrar(request, usuario):
    """Ao entrar, os ingressos do visitante passam para o carrinho da conta (HU-001)."""
    visitante = Carrinho.objects.filter(pk=request.session.get(CHAVE), usuario=None).first()
    if visitante is None:
        return
    with transaction.atomic():
        conta, _ = Carrinho.objects.get_or_create(usuario=usuario)
        visitante.itens.update(carrinho=conta)
        visitante.delete()
    request.session.pop(CHAVE, None)


def quantidade(request):
    carrinho = obter(request)
    return carrinho.itens.count() if carrinho else 0


# --- Preço e venda aberta ---

def preco(tipo_ingresso, tipo_entrada):
    # Tipo de entrada gratuito sai a R$ 0,00 em qualquer ingresso (decisão do usuário, 30/12/2026): antes valia o
    # preço do ingresso, e "Criança até 5 anos" (gratuito) aparecia a R$ 50,00 no carrinho.
    if tipo_entrada.regra_preco == "gratuito":
        return Decimal("0.00")
    if tipo_entrada.eh_meia_entrada:
        return preco_da_meia(tipo_ingresso.preco_inteira, tipo_ingresso.meia_regra,
                             tipo_ingresso.meia_percentual, tipo_ingresso.meia_valor)
    return tipo_ingresso.preco_inteira


def codigos_liberados(request, evento):
    """Códigos de ingresso oculto que esta visita já digitou para o evento (HU-034)."""
    return set(request.session.get("acessos", {}).get(str(evento.pk), []))


def liberar_codigo(request, evento, texto):
    """Confere o código de acesso; se abre algum ingresso oculto do evento, guarda na sessão e devolve os ingressos."""
    from ingressos.models import TipoIngresso
    from ingressos.servicos import normalizar_codigo_acesso

    codigo = normalizar_codigo_acesso(texto)
    tipos = list(TipoIngresso.objects.filter(evento=evento, ativo=True, visivel=False, codigo_acesso=codigo)) if codigo else []
    if tipos:
        acessos = request.session.get("acessos", {})
        acessos[str(evento.pk)] = sorted(set(acessos.get(str(evento.pk), [])) | {codigo})
        request.session["acessos"] = acessos
    return tipos


def motivo_fora_de_venda(sessao, tipo_ingresso, tipo_entrada, agora, codigos=()):
    """None se pode vender; senão o motivo em texto. Oculto só com o código de acesso (HU-034)."""
    evento = sessao.evento
    if evento.status != Evento.Status.PUBLICADO:
        return "Evento indisponível"
    if not sessao.ativa or sessao.inicio <= agora:
        return "Sessão encerrada"
    liberado = tipo_ingresso.visivel or (tipo_ingresso.codigo_acesso and tipo_ingresso.codigo_acesso in codigos)
    if tipo_ingresso.evento_id != evento.pk or not (tipo_ingresso.ativo and liberado):
        return "Ingresso indisponível"
    if not tipo_ingresso.tipos_entrada.filter(pk=tipo_entrada.pk).exists():
        return "Tipo de entrada indisponível"
    j = publicacao.janela(evento, JanelaVenda.Tipo.INGRESSOS)
    if tipo_ingresso.venda_inicio or tipo_ingresso.venda_fim:
        # Período próprio troca só as datas: Fechar venda e os requisitos valem igual (HU-181).
        if publicacao.requisitos_venda(evento, JanelaVenda.Tipo.INGRESSOS) or (
                j and j.estado_manual == JanelaVenda.Manual.FECHADA):
            return "Vendas fechadas"
        if (tipo_ingresso.venda_inicio and agora < tipo_ingresso.venda_inicio) or (
                tipo_ingresso.venda_fim and agora >= tipo_ingresso.venda_fim):
            return "Fora do período de venda deste ingresso"
    elif not publicacao.aberta(evento, j, agora):
        return "Vendas fechadas"
    return None


def fim_das_vendas(evento):
    """Data de fim da venda de ingressos do evento, ou None se não tem fim marcado.

    Ingresso com período próprio usa o dele; os outros seguem a janela de ingressos
    (só por data e sem estado manual). Com vários, vale o fim mais tarde; um sem fim
    vende até a sessão começar.
    """
    from ingressos.models import TipoIngresso

    tipos = list(TipoIngresso.objects.filter(evento=evento, ativo=True, visivel=True))
    if not tipos:
        return None
    fins = []
    j = publicacao.janela(evento, JanelaVenda.Tipo.INGRESSOS)
    fim_janela = j.fim if j and j.modo == JanelaVenda.Modo.POR_DATA and not j.estado_manual else None
    for t in tipos:
        fins.append(t.venda_fim if (t.venda_inicio or t.venda_fim) else fim_janela)
    return None if None in fins else max(fins)


def marcar_vendas_ate(evento, sessoes):
    """Põe ``vendas_ate`` ("12/03 às 18:00") nas sessões cuja venda acaba antes do início."""
    fim = fim_das_vendas(evento)
    for s in sessoes:
        s.vendas_ate = publicacao._dmh(fim, evento) if fim and fim < s.inicio else ""
    return sessoes


def opcoes_de_compra(evento, agora, codigos=()):
    """Quadro de ingressos da página do evento: sessões à venda e preços por tipo de entrada (B02)."""
    from ingressos.models import TipoIngresso

    sessoes = [s for s in Sessao.objects.filter(evento_local__evento=evento, ativa=True, inicio__gt=agora)
               .select_related("evento_local__local").order_by("inicio")]
    for s in sessoes:
        s.disponiveis = max(s.evento_local.capacidade - s.ocupados, 0)
        s.situacao = "Esgotado" if s.disponiveis == 0 else ("Últimos ingressos" if s.disponiveis <= 20 else "Disponível")
    marcar_vendas_ate(evento, sessoes)
    linhas = []
    tipos = list(TipoIngresso.objects.filter(evento=evento, ativo=True).filter(
        Q(visivel=True) | Q(codigo_acesso__in=list(codigos))).order_by("ordem"))
    for t in tipos:
        for e in t.tipos_entrada.order_by("eh_meia_entrada", "nome"):
            valor = preco(t, e)
            if valor is None:
                continue
            linhas.append({"campo": f"q-{t.pk}-{e.pk}", "ingresso": t, "entrada": e, "preco": valor,
                           "preco_brl": brl(valor), "limite": t.limite_por_pedido,
                           "com_nome": len(tipos) > 1, "exclusivo": not t.visivel})
    return sessoes, linhas


# --- Alterações ---

class ForaDeVenda(Exception):
    pass


def adicionar(carrinho, sessao, escolhas, agora, codigos=()):
    """``escolhas``: [(tipo_ingresso, tipo_entrada, quantidade)]. Levanta ForaDeVenda com o motivo."""
    total = 0
    with transaction.atomic():
        for tipo, entrada, n in escolhas:
            if n <= 0:
                continue
            motivo = motivo_fora_de_venda(sessao, tipo, entrada, agora, codigos)
            if motivo:
                raise ForaDeVenda(motivo)
            ja = carrinho.itens.filter(tipo_ingresso=tipo).count()
            if ja + n > tipo.limite_por_pedido:
                raise ForaDeVenda(f"Até {tipo.limite_por_pedido} ingressos “{tipo.nome}” por pedido")
            ItemCarrinho.objects.bulk_create(
                [ItemCarrinho(carrinho=carrinho, sessao=sessao, tipo_ingresso=tipo, tipo_entrada=entrada) for _ in range(n)]
            )
            total += n
    if not total:
        raise ForaDeVenda("Escolha ao menos 1 ingresso")
    return total


def _cupom(codigo):
    return Cupom.objects.filter(codigo_normalizado=codigo.strip().upper()).first()


def motivo_do_cupom(cupom, item, usuario, agora):
    """Mesma regra do pedido, sem reservar uso (HU-052). None = vale."""
    if cupom is None:
        return "Cupom não encontrado"
    if cupom.situacao == Cupom.Situacao.SUSPENSO:
        return "Cupom suspenso: há parcela do Pix Automático do kit em atraso"
    if cupom.situacao != Cupom.Situacao.ATIVO:
        return "Cupom indisponível"
    if cupom.limite_usos is not None and cupom.usos_feitos >= cupom.limite_usos:
        return "Cupom esgotado"
    try:
        validar_para(cupom, item, usuario, agora)
    except CupomRecusado as erro:
        return str(erro)
    if cupom.usos_por_cpf and usos_do_comprador(cupom, usuario) >= cupom.usos_por_cpf:
        return "Você já usou este cupom o máximo de vezes"
    return None


def _regra_prevista(cupom):
    """Faixa com vaga agora, ou o próprio cupom (HU-132). O pedido confirma a faixa ao reservar."""
    for faixa in cupom.faixas.order_by("ordem"):
        if UsoCupom.objects.filter(faixa=faixa).exclude(situacao="devolvido").count() < faixa.quantidade:
            return faixa
    return cupom


def _restantes(cupom, carrinho, exceto=()):
    """Usos que ainda cabem neste carrinho: limite − usados − já aplicados em outros ingressos dele (None = sem limite)."""
    if cupom is None or cupom.limite_usos is None:
        return None
    no_carrinho = carrinho.itens.filter(codigo_cupom__iexact=cupom.codigo).exclude(pk__in=exceto).count()
    return cupom.limite_usos - cupom.usos_feitos - no_carrinho


def aplicar_codigo(carrinho, codigo, usuario, agora, item_pk=None):
    """Aplica o código num ingresso escolhido (item_pk) ou em todos os elegíveis sem cupom (D3, HU-052, HU-165).

    Um cupom por ingresso. "Todos" pula os ingressos de onde o comprador tirou o cupom; aplicar
    num ingresso escolhido vale mesmo assim. O mesmo código entra em vários ingressos até o saldo.
    Devolve (quantos receberam, motivo de recusa ou None)."""
    cupom = _cupom(codigo)
    itens = carrinho.itens.select_related("sessao__evento_local__evento", "tipo_entrada")
    if item_pk is not None:
        item = itens.filter(pk=item_pk).first() if str(item_pk).isdecimal() else None
        if item is None:
            return 0, "Este ingresso não está mais no carrinho"
        if item.codigo_cupom:
            return 0, f"Cupom não disponível para esta compra: este ingresso já tem o cupom {item.codigo_cupom}"
        candidatos, pulados = [item], 0
    else:
        livres = list(itens.filter(codigo_cupom="").order_by("pk"))  # na ordem do carrinho
        candidatos = [i for i in livres if not i.sem_cupom]
        pulados = len(livres) - len(candidatos)
        if not candidatos:
            return 0, ("Os ingressos sem cupom ficaram sem desconto porque você tirou o cupom deles. "
                       "Use Aplicar neste ingresso" if pulados else
                       "Todos os ingressos já têm cupom. Remova um para usar outro código")
    aplicados, motivo = [], None
    restante = _restantes(cupom, carrinho)
    if cupom is not None and cupom.tipo_desconto == "valor_pedido" and carrinho.itens.filter(
            codigo_cupom__iexact=cupom.codigo).exists():
        restante = None  # R$ por pedido gasta 1 uso para o pedido inteiro (HU-131): já está contado
    for item in candidatos:
        motivo_item = motivo_do_cupom(cupom, item, usuario, agora)
        if motivo_item:
            motivo = motivo or motivo_item
            continue
        if restante is not None and (restante < 1 if cupom.tipo_desconto == "valor_pedido" else len(aplicados) >= restante):
            motivo = motivo or (f"O cupom não tem mais usos para este ingresso (restam {max(restante, 0)})" if item_pk
                                else "O cupom não tem usos para todos os ingressos")
            continue
        aplicados.append(item.pk)
    if aplicados:
        ItemCarrinho.objects.filter(pk__in=aplicados).update(codigo_cupom=cupom.codigo, sem_cupom=False)
    return len(aplicados), (None if aplicados else motivo)


def remover_cupom(carrinho, codigo):
    """Remover do pedido: tira o código de todos os ingressos (sem marcar nenhum como "sem cupom")."""
    return carrinho.itens.filter(codigo_cupom__iexact=codigo).update(codigo_cupom="")


def remover_cupom_do_ingresso(carrinho, item_pk):
    """Remover deste ingresso: o código sai só dele, e "Aplicar a todos" não o devolve (D3)."""
    if not str(item_pk).isdecimal():
        return 0
    return carrinho.itens.filter(pk=item_pk).exclude(codigo_cupom="").update(codigo_cupom="", sem_cupom=True)


def remover_item(carrinho, item_pk):
    if not str(item_pk).isdecimal():
        return 0
    return carrinho.itens.filter(pk=item_pk).delete()[0]


# --- Leitura para a tela ---

@dataclass
class Linha:
    item: ItemCarrinho
    preco: Decimal
    desconto: Decimal = Decimal("0")
    motivo_cupom: str = ""
    fora_de_venda: str = ""
    sugestoes: list = field(default_factory=list)  # códigos do carrinho que valem neste ingresso sem cupom

    @property
    def valor(self):
        return self.preco - self.desconto


@dataclass
class CupomAplicado:
    """Um código no carrinho: em quantos ingressos, quanto desconta e o saldo de usos (D3)."""

    codigo: str
    n: int = 0
    desconto: Decimal = Decimal("0")
    restantes: int | None = None  # usos livres antes desta compra; None = sem limite
    por_pedido: bool = False  # R$ por pedido: 1 uso para todos os ingressos

    @property
    def usa(self):
        return 1 if self.por_pedido else self.n

    @property
    def saldo_depois(self):
        return None if self.restantes is None else max(self.restantes - self.usa, 0)


@dataclass
class Resumo:
    grupos: list = field(default_factory=list)  # [(evento, sessão, [Linha])]
    cupons: list = field(default_factory=list)  # [(código, n, desconto)]
    subtotal: Decimal = Decimal("0")
    desconto: Decimal = Decimal("0")
    problemas: list = field(default_factory=list)

    @property
    def total(self):
        return self.subtotal - self.desconto

    @property
    def quantidade(self):
        return sum(len(linhas) for _, _, linhas in self.grupos)

    @property
    def meias(self):
        """Tipos de meia-entrada do carrinho, para um só ⓘ do documento no Resumo (pedido do usuário, 30/12/2026)."""
        vistos = {}
        for _, _, linhas in self.grupos:
            for linha in linhas:
                if linha.item.tipo_entrada.eh_meia_entrada:
                    vistos.setdefault(linha.item.tipo_entrada.pk, linha.item.tipo_entrada)
        return list(vistos.values())

    @property
    def com_desconto(self):
        """Quantos ingressos têm desconto, mostrado junto ao total (revisão de UX, 4ª rodada)."""
        return sum(1 for _, _, linhas in self.grupos for linha in linhas if linha.desconto)

    @property
    def escolhas(self):
        """Ingressos sem cupom para "Escolher os ingressos" junto de Aplicar (UX-017): marcados os que "todos" pega."""
        from comum import datas

        linhas = [linha for _, _, ls in self.grupos for linha in ls]
        varias_sessoes = len(self.grupos) > 1
        saida = []
        for n, linha in enumerate(linhas, 1):
            if linha.item.codigo_cupom or getattr(linha, "preco", None) == 0:  # o de R$ 0,00 não recebe cupom (30/12/2026)
                continue
            rotulo = f"{n}º · {linha.item.tipo_entrada.nome}"
            if varias_sessoes:  # no fuso do evento, como no resto da compra (dd/mm hh:mm)
                quando = datas.exibir(linha.item.sessao.inicio, linha.item.sessao.evento.fuso_horario)
                rotulo += f" · {quando[:5]} {quando[-5:]}"
            saida.append({"pk": linha.item.pk, "marcado": not linha.item.sem_cupom, "rotulo": rotulo})
        return saida


def resumo(carrinho, usuario, agora, limpar_cupons_invalidos=False):
    """Linhas do carrinho com preço atual, desconto previsto e o que impede continuar (HU-050)."""
    r = Resumo()
    if carrinho is None:
        return r
    itens = list(carrinho.itens.select_related(
        "sessao__evento_local__evento", "sessao__evento_local__local", "tipo_ingresso", "tipo_entrada"
    ).order_by("sessao__inicio", "sessao_id", "tipo_ingresso__ordem", "tipo_entrada__eh_meia_entrada", "pk"))
    grupos = OrderedDict()
    cupons = OrderedDict()
    for item in itens:
        valor = preco(item.tipo_ingresso, item.tipo_entrada) or Decimal("0")
        linha = Linha(item, valor, fora_de_venda=motivo_fora_de_venda(
            item.sessao, item.tipo_ingresso, item.tipo_entrada, agora, {item.tipo_ingresso.codigo_acesso}) or "")
        if item.codigo_cupom:
            logado = usuario is not None and usuario.is_authenticated
            cupom = _cupom(item.codigo_cupom)
            motivo = motivo_do_cupom(cupom, item, usuario, agora) if logado else ""
            if motivo:
                linha.motivo_cupom = motivo
                if limpar_cupons_invalidos:
                    ItemCarrinho.objects.filter(pk=item.pk).update(codigo_cupom="")
            elif logado:
                regra = _regra_prevista(cupom)
                c = cupons.setdefault(cupom.codigo, CupomAplicado(
                    cupom.codigo, por_pedido=cupom.tipo_desconto == "valor_pedido",
                    restantes=None if cupom.limite_usos is None else cupom.limite_usos - cupom.usos_feitos))
                if regra.tipo_desconto == "valor_pedido":
                    linha.desconto = min(valor, max(regra.valor_desconto - c.desconto, Decimal("0")))
                else:
                    linha.desconto = calcular_desconto(regra.tipo_desconto, regra.valor_desconto, valor)
                c.n += 1
                c.desconto += linha.desconto
        grupos.setdefault((item.sessao.evento.pk, item.sessao_id), []).append(linha)
        r.subtotal += linha.preco
        r.desconto += linha.desconto
        if linha.fora_de_venda:
            r.problemas.append(f"{item.tipo_ingresso.nome} ({item.tipo_entrada.nome}): {linha.fora_de_venda}")
    r.grupos = [(linhas[0].item.sessao.evento, linhas[0].item.sessao, linhas) for linhas in grupos.values()]
    r.cupons = list(cupons.values())
    # "Usar CÓDIGO neste ingresso" só onde o cupom vale: o teste como comprador (30/12/2026) achou a sugestão
    # do cupom de kit (só Inteira) na linha da Meia, que ao clicar respondia "vale só na Inteira".
    com_saldo = [c for c in r.cupons if c.saldo_depois is None or c.saldo_depois > 0]
    if com_saldo:
        objetos = {c.codigo: _cupom(c.codigo) for c in com_saldo}
        for _, _, linhas in r.grupos:
            for linha in linhas:
                if not linha.item.codigo_cupom:
                    linha.sugestoes = [c.codigo for c in com_saldo
                                       if not motivo_do_cupom(objetos[c.codigo], linha.item, usuario, agora)]
    return r


def eventos(carrinho):
    return Evento.objects.filter(pk__in=carrinho.itens.values("sessao__evento_local__evento")).order_by("nome") if carrinho else []


def contexto_da_compra(request):
    """Evento, sessão e quantidade do carrinho do visitante, para a tela de acesso (APP-22, APP-30).

    Devolve None se o carrinho do visitante está vazio (a seleção pode ter expirado).
    """

    from comum import datas

    carrinho = Carrinho.objects.filter(pk=request.session.get(CHAVE), usuario=None).first()
    if carrinho is None:
        return None
    itens = list(carrinho.itens.select_related("sessao__evento_local__evento", "sessao__evento_local__local").order_by("sessao__inicio"))
    if not itens:
        return None
    sessoes = OrderedDict((i.sessao_id, i.sessao) for i in itens)
    eventos = {s.evento.pk for s in sessoes.values()}
    primeira = next(iter(sessoes.values()))
    if len(eventos) > 1:
        evento, sessao = f"{len(eventos)} eventos", f"{len(sessoes)} sessões"
    else:
        evento = primeira.evento.nome
        quando = datas.exibir(primeira.inicio, primeira.evento.fuso_horario)
        sessao = f"{quando} · {primeira.local.nome}" if len(sessoes) == 1 else f"{len(sessoes)} sessões"
    return {"evento": evento, "sessao": sessao, "quantidade": len(itens), "codigo": request.session.get("codigo_cupom", "")}

"""Finalização da compra de ingressos (HU-050, 051, 053, 120, B05/B06/B07).

Ingressos → Participantes → Pagamento. ``continuar`` transforma o carrinho do
comprador logado num pedido reservado (``servicos.reservar_pedido``); os
ingressos saem do carrinho e voltam para ele se o comprador desistir ou se a
reserva vencer. Prazos: reserva de 5 min e 15 min para pagar, ou o que estiver
nas regras de venda (HU-112), gravados no pedido.
"""
import secrets
from collections import Counter
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.db import IntegrityError, transaction
from django.db.models import Count, F, Sum
from django.utils import timezone

from cadastros.models import TextoLegal, VersaoTextoLegal
from configuracoes.models import ContaRecebimento, RegrasVenda
from cupons.models import UsoCupom
from cupons.servicos import CupomRecusado, aplicar_cupom, devolver_usos
from pagamentos import servicos as pagamentos
from pagamentos.models import Cobranca

from . import carrinho as cart
from . import participantes
from .models import AceitePolitica, Carrinho, ItemCarrinho, Pedido
from .servicos import ItemCompra, LimitePorPedido, MeiasEsgotadas, SemLugar, reservar_pedido

RESERVA_PADRAO = 5
PAGAMENTO_PADRAO = 15
ABERTOS = (Pedido.Situacao.RESERVADO, Pedido.Situacao.AGUARDANDO_PAGAMENTO)


class NaoPodeContinuar(Exception):
    """Motivo em texto para a tela do carrinho."""


def prazos():
    regras = RegrasVenda.objects.filter(pk=1).first()
    reserva = regras.reserva_minutos if regras else RESERVA_PADRAO
    pagamento = regras.prazo_pagamento_minutos if regras else PAGAMENTO_PADRAO
    return timedelta(minutes=reserva), timedelta(minutes=pagamento)


def _novo_numero():
    return 10000 + secrets.randbelow(90000000)


def _recem_criado(usuario, agora):
    """Carrinho vazio logo depois de Continuar (clique duplo): segue no pedido que acabou de ser criado."""
    recente = Pedido.objects.filter(comprador=usuario, situacao__in=ABERTOS,
                                    criado_em__gte=agora - timedelta(minutes=2)).order_by("-pk").first()
    if recente is None:
        raise NaoPodeContinuar("Seu carrinho está vazio.")
    return recente


def continuar(usuario, carrinho, agora):
    """Reserva todos os ingressos do carrinho num pedido (HU-050). Levanta NaoPodeContinuar."""
    if usuario.email_confirmado_em is None:
        raise NaoPodeContinuar(f"Confirme seu e-mail para continuar. Enviamos o link para {usuario.email}.")
    r = cart.resumo(carrinho, usuario, agora)
    if not r.quantidade:
        return _recem_criado(usuario, agora)
    if r.problemas:
        raise NaoPodeContinuar("Remova do carrinho o que não está mais à venda: " + "; ".join(r.problemas))
    invalidos = [linha.motivo_cupom for _, _, linhas in r.grupos for linha in linhas if linha.motivo_cupom]
    if invalidos:
        cart.resumo(carrinho, usuario, agora, limpar_cupons_invalidos=True)
        raise NaoPodeContinuar(f"{invalidos[0]}. O cupom saiu do carrinho; confira o novo total.")
    itens = [
        ItemCompra(sessao=linha.item.sessao, tipo_ingresso=linha.item.tipo_ingresso, tipo_entrada=linha.item.tipo_entrada,
                   preco=linha.preco, codigo_cupom=linha.item.codigo_cupom, sem_cupom=linha.item.sem_cupom)
        for _, _, linhas in r.grupos for linha in linhas
    ]
    reserva, _ = prazos()
    for tentativa in range(3):
        try:
            with transaction.atomic():
                # Clique duplo em Continuar: o segundo espera o primeiro e segue no pedido que ele criou.
                list(Carrinho.objects.select_for_update().filter(pk=carrinho.pk).values_list("pk", flat=True))
                if not carrinho.itens.exists():
                    return _recem_criado(usuario, agora)
                pedido = reservar_pedido(usuario, itens, _novo_numero(), agora, prazo_reserva=reserva)
                carrinho.itens.all().delete()
            return pedido
        except IntegrityError:
            if tentativa == 2:
                raise
        except MeiasEsgotadas:
            raise NaoPodeContinuar("As Meias desta sessão esgotaram. Troque por Inteira ou escolha outra sessão.") from None
        except SemLugar:
            raise NaoPodeContinuar("Não há lugares para todos os ingressos escolhidos nesta sessão.") from None
        except LimitePorPedido as erro:
            raise NaoPodeContinuar(str(erro)) from None
        except CupomRecusado as erro:
            cart.resumo(carrinho, usuario, agora, limpar_cupons_invalidos=True)
            raise NaoPodeContinuar(f"{erro}. Confira o novo total antes de continuar.") from None


def devolver_ao_carrinho(pedido, itens=None):
    """Os ingressos do pedido voltam ao carrinho da conta, com os cupons (desistência ou reserva vencida)."""
    carrinho, _ = Carrinho.objects.get_or_create(usuario=pedido.comprador)
    usos = {u.item_id: u.cupom.codigo for u in pedido.usos_cupom.select_related("cupom")}
    ItemCarrinho.objects.bulk_create([
        ItemCarrinho(carrinho=carrinho, sessao_id=i.sessao_id, tipo_ingresso_id=i.tipo_ingresso_id,
                     tipo_entrada_id=i.tipo_entrada_id, codigo_cupom=usos.get(i.pk, ""), sem_cupom=i.sem_cupom)
        for i in (itens if itens is not None else pedido.itens.filter(tipo="ingresso").order_by("pk"))
    ])
    return carrinho


def cabem_agora(pedido, agora=None):
    """Ingressos do pedido que ainda têm lugar hoje (na sessão e no limite do tipo), na ordem do pedido.

    Ex.: pedido de 10 pago depois do prazo e só 9 lugares livres: volta a lista com 9.
    """
    from eventos.models import Sessao
    from ingressos.models import EstoqueSessao

    agora = agora or timezone.now()
    itens = list(pedido.itens.filter(tipo="ingresso").select_related("tipo_ingresso").order_by("pk"))
    sessoes = {s.pk: s for s in Sessao.objects.filter(pk__in={i.sessao_id for i in itens}).select_related("evento_local")}
    livres = {pk: (max(s.evento_local.capacidade - s.ocupados, 0) if s.ativa and s.inicio > agora else 0)
              for pk, s in sessoes.items()}
    por_tipo, cabem = {}, []
    for i in itens:
        chave = (i.sessao_id, i.tipo_ingresso_id)
        if chave not in por_tipo:
            limite = i.tipo_ingresso.quantidade_por_sessao
            ocupados = EstoqueSessao.objects.filter(tipo_ingresso_id=i.tipo_ingresso_id, sessao_id=i.sessao_id) \
                .values_list("ocupados", flat=True).first() or 0
            por_tipo[chave] = None if limite is None else max(limite - ocupados, 0)
        if livres[i.sessao_id] <= 0 or por_tipo[chave] == 0:
            continue
        cabem.append(i)
        livres[i.sessao_id] -= 1
        if por_tipo[chave] is not None:
            por_tipo[chave] -= 1
    return cabem


def voltar(pedido, api=None):
    """B05/B06 Voltar: desfaz a reserva e devolve os ingressos ao carrinho."""
    with transaction.atomic():
        if pagamentos.desistir(pedido.pk, api):
            devolver_ao_carrinho(pedido)
            return True
    return False


def atualizar(pedido, agora, api=None):
    """Expira na hora, se o prazo gravado venceu (a tarefa periódica faz o mesmo)."""
    if pedido.situacao in ABERTOS and pagamentos.expirar_pedido(pedido.pk, agora, api):
        pedido.refresh_from_db()
    return pedido


def refazer(pedido):
    """Reserva vencida (ou paga depois do prazo e devolvida, sem lugar): os mesmos ingressos voltam
    ao carrinho para tentar de novo, com os preços e os lugares de agora."""
    if pedido.itens.filter(tipo="ingresso").count() == 0:
        return None
    if pedido.situacao != Pedido.Situacao.EXPIRADO and not (
            pedido.situacao == Pedido.Situacao.REEMBOLSADO
            and pedido.reembolsos.filter(origem="pago_apos_expirar").exists()):
        return None
    with transaction.atomic():
        carrinho, _ = Carrinho.objects.get_or_create(usuario=pedido.comprador)
        list(Carrinho.objects.select_for_update().filter(pk=carrinho.pk).values_list("pk", flat=True))
        # Refazer de novo não duplica: se o carrinho já tem esses ingressos, fica como está.
        chave = ("sessao_id", "tipo_ingresso_id", "tipo_entrada_id")
        no_carrinho = Counter(carrinho.itens.values_list(*chave))
        do_pedido = Counter(pedido.itens.filter(tipo="ingresso").values_list(*chave))
        if pedido.situacao == Pedido.Situacao.REEMBOLSADO:
            # Pago depois do prazo e devolvido: volta só o que tem lugar hoje (10 pedidos, 9 lugares: 9).
            itens = cabem_agora(pedido)
            do_pedido = Counter((i.sessao_id, i.tipo_ingresso_id, i.tipo_entrada_id) for i in itens)
            if not itens or all(no_carrinho[k] >= n for k, n in do_pedido.items()):
                return carrinho if itens else None
            return devolver_ao_carrinho(pedido, itens)
        if all(no_carrinho[k] >= n for k, n in do_pedido.items()):
            return carrinho
        return devolver_ao_carrinho(pedido)


# --- Participantes e políticas (B05) ---

def politica_vigente(evento):
    """Política própria do evento ou a padrão da produtora, a versão publicada (HU-019)."""
    base = VersaoTextoLegal.objects.filter(tipo=TextoLegal.POLITICA_EVENTO, situacao="publicada")
    if not evento.usa_politica_padrao:
        propria = base.filter(evento=evento).first()
        if propria:
            return propria
    return base.filter(evento=None).first()


def politicas(pedido):
    """[(evento, versão)] dos eventos do pedido que têm política publicada."""
    vistos, saida = set(), []
    for item in pedido.itens.filter(tipo="ingresso").select_related("sessao__evento_local__evento").order_by("sessao__inicio"):
        evento = item.sessao.evento
        if evento.pk in vistos:
            continue
        vistos.add(evento.pk)
        versao = politica_vigente(evento)
        if versao:
            saida.append((evento, versao))
    return saida


def ler_participantes(pedido, dados):
    """Valida nome e e-mail de cada ingresso e o aceite de cada política (HU-051, HU-019).

    Devolve (valores {item_pk: (nome, email)}, erros {campo: texto}).
    """
    from django.core.exceptions import ValidationError
    from django.core.validators import validate_email

    valores, erros = {}, {}
    itens = participantes.ordenar(pedido.itens.filter(tipo="ingresso").select_related("sessao__evento_local"))
    for item in itens:
        nome = " ".join(dados.get(f"nome-{item.pk}", "").split())
        email = dados.get(f"email-{item.pk}", "").strip().lower()
        if not nome:
            erros[f"nome-{item.pk}"] = "Informe o nome do participante."
        elif participantes.letras(nome) < 2:
            erros[f"nome-{item.pk}"] = "Informe pelo menos 2 letras no nome."
        if not email:
            erros[f"email-{item.pk}"] = "Informe o e-mail do participante."
        else:
            try:
                validate_email(email)
            except ValidationError:
                erros[f"email-{item.pk}"] = "E-mail inválido."
        valores[item.pk] = (nome, email)
    # Mesmo nome e e-mail em dois ingressos da mesma sessão: provável erro de digitação; segue com a confirmação (HU-059).
    _mesmo_email, iguais = participantes.repetidos(list(valores.values()), [i.sessao_id for i in itens])
    if iguais and not erros and not dados.get("confirmar-repetidos"):
        erros["repetidos"] = participantes.texto_iguais(iguais)
    # Um aceite só, no fim da tela, para as políticas de todos os eventos do pedido;
    # o registro continua por versão de política (AceitePolitica).
    if politicas(pedido) and not dados.get("aceite-politicas"):
        erros["aceite_politicas"] = "Marque o aceite das políticas para continuar."
    return valores, erros


def salvar_participantes(pedido, valores, aceites, ip, agora):
    with transaction.atomic():
        for item in pedido.itens.filter(tipo="ingresso"):
            nome, email = valores[item.pk]
            item.participante_nome, item.participante_email = nome, email
            item.save(update_fields=["participante_nome", "participante_email", "atualizado_em"])
        for versao in aceites:
            AceitePolitica.objects.get_or_create(pedido=pedido, versao=versao, defaults={"aceito_em": agora, "ip": ip})


def participantes_completos(pedido):
    return not pedido.itens.filter(tipo="ingresso").filter(participante_nome="").exists() and not (
        {v.pk for _, v in politicas(pedido)} - set(pedido.aceites.values_list("versao_id", flat=True))
    )


# --- Pagamento (B06) ---

def pix_disponivel():
    conta = ContaRecebimento.objects.filter(pk=1).first()
    return bool(conta and conta.situacao == ContaRecebimento.Situacao.CONECTADA and conta.ingressos_pix)


def cobranca_aberta(pedido):
    return pedido.cobrancas.filter(situacao__in=[Cobranca.Situacao.CRIANDO, Cobranca.Situacao.CRIADA]).first()


def gerar_pix(pedido, api, agora):
    """Devolve (cobrança ou None, erro ou None). ``erro``: "recusa" ou "falha" (HU-053)."""
    _, prazo = prazos()
    Pedido.objects.filter(pk=pedido.pk).update(meio_pagamento="pix")
    try:
        return pagamentos.gerar_pix(pedido, api, agora, prazo_para_pagar=prazo), None
    except pagamentos.RecusaDaApi:
        return None, "recusa"
    except pagamentos.FalhaTemporaria:
        return None, "falha"


def gerar_pix_automatico(pedido, api, agora, n):
    """Pix Automático do kit (HU-184): 1ª parcela no QR que autoriza as próximas. Erros como ``gerar_pix``."""
    from pagamentos import pix_automatico

    _, prazo = prazos()
    try:
        cobranca = pix_automatico.gerar(pedido, api, agora, n, prazo)
    except ValueError:
        return None, "parcelas"
    except pagamentos.RecusaDaApi:
        return None, "recusa"
    except pagamentos.FalhaTemporaria:
        return None, "falha"
    Pedido.objects.filter(pk=pedido.pk).update(meio_pagamento="pix_auto")
    return cobranca, None


# --- Cartão pelo link do C6 (HU-054) ---

def conta_cartao(venda="ingressos"):
    """A conta de recebimento, se o cartão estiver ativo para a venda (só no C6, HU-007); senão None."""
    conta = ContaRecebimento.objects.filter(pk=1).first()
    ativo = conta and conta.situacao == ContaRecebimento.Situacao.CONECTADA and conta.banco == "c6" \
        and getattr(conta, f"{venda}_cartao")
    return conta if ativo else None


def _brl(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def opcoes_parcelas(valor, conta):
    """1x até o máximo: "6× de R$ 13,33 sem juros" ou "7× de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)" (CDC).

    Acima do "sem juros até", o total vem das taxas do contrato C6 (``configuracoes.conta.calcular``).
    """
    from configuracoes.conta import calcular

    centavo = Decimal("0.01")
    opcoes = []
    for n in range(1, conta.cartao_parcelas_max + 1):
        if n <= conta.cartao_sem_juros_ate:
            parcela = (valor / n).quantize(centavo, ROUND_HALF_UP)
            opcoes.append({"n": n, "total": valor, "acrescimo": Decimal("0"), "parcela": parcela, "sem_juros": True,
                           "texto": f"{n}× de {_brl(parcela)} sem juros" if n > 1 else f"1× de {_brl(valor)} (à vista)"})
            continue
        taxas = [Decimal(str(t)) for t in (conta.cartao_taxa_base, conta.cartao_adicional_por_parcela, conta.cartao_tarifa_por_venda)]
        c = calcular(valor, n, *taxas, conta.cartao_repassar_tarifa)
        if c is None:
            continue
        pct = f"{c.acrescimo:.2f}".replace(".", ",")
        opcoes.append({"n": n, "total": c.total, "acrescimo": c.total - valor, "parcela": c.parcela, "sem_juros": False,
                       "texto": f"{n}× de {_brl(c.parcela)} · total {_brl(c.total)} (acréscimo de {pct}%)"})
    return opcoes


def ler_parcelas(texto, opcoes):
    try:
        n = int(texto)
    except (TypeError, ValueError):
        return None
    return next((o for o in opcoes if o["n"] == n), None)


def contexto_meios(pedido, venda, pix_ok):
    """O que ``_meios.html`` precisa: parcelas do cartão (ou None), textos e o prazo para pagar."""
    from configuracoes.conta import texto_parcelamento

    conta = conta_cartao(venda) if pedido.total else None
    opcoes = opcoes_parcelas(pedido.total, conta) if conta else None
    contexto = {"pix_disponivel": pix_ok, "cartao": opcoes, "total": pedido.total,
                "minutos_pagar": int(prazos()[1].total_seconds() // 60), "parcelas_escolhidas": 1}
    if venda == "kits":
        from pagamentos import pix_automatico

        planos = pix_automatico.opcoes(pedido, timezone.now())
        contexto["pix_automatico"] = planos
        contexto["pix_automatico_sem_cpf"] = not planos and pix_automatico.motivo_sem_cpf(pedido)
        contexto["parcelas_pa_escolhidas"] = contexto["pix_automatico_max"] = planos[-1].n if planos else 0
    if conta:
        maximo, sem_juros = conta.cartao_parcelas_max, min(conta.cartao_sem_juros_ate, conta.cartao_parcelas_max)
        contexto["parcelamento"] = texto_parcelamento(maximo)
        partes = []
        if sem_juros:
            partes.append("à vista sem juros" if sem_juros == 1 else f"até {sem_juros}x sem juros")
        if maximo > sem_juros:
            partes.append(f"até {maximo}x")
        contexto["resumo_cartao"] = " · ".join(partes)
        faixas = []
        if sem_juros:
            faixas.append("1x sem juros" if sem_juros == 1 else f"1x a {sem_juros}x sem juros")
        if maximo > sem_juros:
            de = sem_juros + 1
            faixas.append(f"{de}x com acréscimo" if de == maximo else f"{de}x a {maximo}x com acréscimo")
        contexto["resumo_parcelas"] = "; ".join(faixas)
    return contexto


def numero_parcelas(post):
    texto = post.get("parcelas") or "1"
    return int(texto) if texto.isdecimal() else 1


def pagar(pedido, post, venda, pix_ok, api, agora, retorno):
    """Botão de pagar (B06, K04). Devolve (cobrança, erro, meio).

    ``erro``: "recusa" ou "falha" da API, "indisponivel" (meio desligado) ou "parcelas" (número inválido).
    """
    meio = "pix" if post.get("acao") == "pix" else post.get("meio") or ("pix" if pix_ok else "cartao")
    if api is None:
        # Conta de recebimento sem token ou chave Pix (obter_api_opcional): avisa, sem erro 500.
        return None, "indisponivel", meio
    if meio == "pix_auto":
        if venda != "kits":
            return None, "indisponivel", meio
        texto = post.get("parcelas_pa") or ""
        cobranca, erro = gerar_pix_automatico(pedido, api, agora, int(texto) if texto.isdecimal() else 0)
        return cobranca, erro, meio
    if meio == "cartao":
        conta = conta_cartao(venda)
        if conta is None or not pedido.total:
            return None, "indisponivel", meio
        opcao = ler_parcelas(post.get("parcelas") or "1", opcoes_parcelas(pedido.total, conta))
        if opcao is None:
            return None, "parcelas", meio
        cobranca, erro = gerar_cartao(pedido, api, agora, opcao, retorno, venda)
        return cobranca, erro, meio
    if not pix_ok:
        return None, "indisponivel", "pix"
    cobranca, erro = gerar_pix(pedido, api, agora)
    return cobranca, erro, "pix"


def gerar_cartao(pedido, api, agora, opcao, retorno, venda="ingressos"):
    """Devolve (cobrança ou None, erro ou None), como ``gerar_pix``. ``opcao`` vem de ``opcoes_parcelas``."""
    _, prazo = prazos()
    if pedido.cobrancas.filter(situacao="criada").exclude(meio="cartao").exists():
        return pedido.cobrancas.filter(situacao="criada").first(), None  # já há um Pix gerado: continua nele
    Pedido.objects.filter(pk=pedido.pk).update(meio_pagamento="cartao")
    descricao = f"Pedido {pedido.numero} · {'kits' if venda == 'kits' else 'ingressos'}"
    try:
        return pagamentos.gerar_cartao(pedido, api, agora, opcao["n"], opcao["acrescimo"], retorno,
                                       prazo_para_pagar=prazo, descricao=descricao), None
    except pagamentos.RecusaDaApi:
        return None, "recusa"
    except pagamentos.FalhaTemporaria:
        return None, "falha"


def confirmar_gratuito(pedido, agora):
    """HU-120: total R$ 0,00, recalculado no servidor (o gravado na reserva, com os cupons)."""
    pedido.refresh_from_db()
    if pedido.total != 0:
        return False
    return pagamentos.confirmar_gratuito(pedido.pk, agora)


def simular_pagamento(pedido, agora):
    """Só desenvolvimento: o aviso do banco, sem banco (``cobranca_api.simulacao_ligada``)."""
    from pagamentos.cobranca_api import chave_simulada

    cobranca = pedido.cobrancas.filter(situacao=Cobranca.Situacao.CRIADA).first()
    if cobranca is None:
        return None
    return pagamentos.processar_aviso(chave_simulada(), cobranca.id_externo, cobranca.valor_cobrado,
                                      {"simulado": True}, agora)


# --- Tenho um cupom no Pagamento (HU-052) ---

def pode_mudar_cupom(pedido, agora):
    """Só com a reserva vigente e antes de gerar o Pix (o valor da cobrança não muda depois)."""
    return (pedido.tipo == Pedido.Tipo.INGRESSOS and pedido.situacao == Pedido.Situacao.RESERVADO
            and pedido.reserva_expira_em > agora and not pedido.cobrancas.exists())


def _recalcular(pedido_id):
    pedido = Pedido.objects.get(pk=pedido_id)
    desconto = UsoCupom.objects.filter(pedido_id=pedido_id).exclude(situacao="devolvido").aggregate(
        s=Sum("valor_desconto"))["s"] or 0
    Pedido.objects.filter(pk=pedido_id).update(desconto=desconto, total=pedido.subtotal - desconto)


def cupons_do_pedido(pedido):
    """[(código, ingressos, desconto)] dos cupons aplicados ao pedido."""
    return [(u["cupom__codigo"], u["n"], u["s"]) for u in
            UsoCupom.objects.filter(pedido=pedido).exclude(situacao="devolvido").values("cupom__codigo")
            .annotate(n=Count("pk"), s=Sum("valor_desconto")).order_by("cupom__codigo")]


def aplicar_cupom_no_pedido(pedido, codigo, usuario, agora, item_pk=None):
    """Aplica o código em cada ingresso elegível ainda sem cupom, reservando os usos (D3).

    Com item_pk, só naquele ingresso (escolha do comprador). Sem ele ("Aplicar a todos os ingressos
    elegíveis"), pula os ingressos de onde o comprador tirou o cupom.
    Devolve (quantos receberam, motivo de recusa ou None)."""
    if not pode_mudar_cupom(pedido, agora):
        return 0, "Não é possível mudar o cupom: o Pix já foi gerado ou a reserva venceu"
    cupom = cart._cupom(codigo)
    if cupom is None:
        return 0, "Cupom não encontrado"
    com_cupom = UsoCupom.objects.filter(pedido=pedido).exclude(situacao="devolvido").values_list("item_id", flat=True)
    ingressos = pedido.itens.filter(tipo="ingresso").select_related("sessao__evento_local__evento", "tipo_entrada").order_by("pk")
    if item_pk is not None:
        alvo = ingressos.filter(pk=item_pk).first()
        if alvo is None:
            return 0, "Ingresso não encontrado neste pedido"
        if alvo.pk in set(com_cupom):
            return 0, "Este ingresso já tem cupom. Remova o desconto dele para usar outro código"
        sem_cupom = [alvo]
    else:
        livres = list(ingressos.exclude(pk__in=com_cupom))
        if not livres:
            return 0, "Todos os ingressos já têm cupom. Remova um para usar outro código"
        sem_cupom = [i for i in livres if not i.sem_cupom]
        if not sem_cupom:
            return 0, ("Os ingressos sem cupom ficaram sem desconto porque você tirou o cupom deles. "
                       "Use Aplicar neste ingresso")
    n, motivo = 0, None
    with transaction.atomic():
        # Trava o pedido: gerar o Pix ao mesmo tempo espera, e o valor da cobrança sai com o total novo.
        if not pode_mudar_cupom(Pedido.objects.select_for_update().get(pk=pedido.pk), agora):
            return 0, "Não é possível mudar o cupom: o Pix já foi gerado ou a reserva venceu"
        for item in sem_cupom:
            motivo_item = cart.motivo_do_cupom(cupom, item, usuario, agora)
            if motivo_item:
                motivo = motivo or motivo_item
                continue
            try:
                with transaction.atomic():
                    uso = aplicar_cupom(cupom.pk, item, usuario, agora)
            except CupomRecusado as erro:
                motivo = motivo or str(erro)
                continue
            item.desconto, item.valor_final = uso.valor_desconto, item.preco_unitario - uso.valor_desconto
            item.sem_cupom = False
            item.save(update_fields=["desconto", "valor_final", "sem_cupom", "atualizado_em"])
            n += 1
        if n:
            _recalcular(pedido.pk)
    return n, (None if n else motivo)


def tirar_cupom_do_pedido(pedido, codigo, agora):
    """Devolve os usos do código no pedido e o preço cheio aos ingressos."""
    if not pode_mudar_cupom(pedido, agora):
        return 0
    with transaction.atomic():
        if not pode_mudar_cupom(Pedido.objects.select_for_update().get(pk=pedido.pk), agora):
            return 0
        usos = list(UsoCupom.objects.select_for_update().filter(
            pedido=pedido, situacao="reservado", cupom__codigo_normalizado=codigo.strip().upper()))
        devolver_usos(usos)
        for uso in usos:
            pedido.itens.filter(pk=uso.item_id).update(desconto=0, valor_final=F("preco_unitario"))
        if usos:
            _recalcular(pedido.pk)
    return len(usos)


def tirar_cupom_do_ingresso(pedido, item_pk, agora):
    """Devolve o uso do cupom de um só ingresso; ele fica sem cupom até o comprador aplicar de novo nele (D3)."""
    if not pode_mudar_cupom(pedido, agora):
        return 0
    with transaction.atomic():
        if not pode_mudar_cupom(Pedido.objects.select_for_update().get(pk=pedido.pk), agora):
            return 0
        usos = list(UsoCupom.objects.select_for_update().filter(pedido=pedido, situacao="reservado", item_id=item_pk))
        if not usos:
            return 0
        devolver_usos(usos)
        pedido.itens.filter(pk=item_pk).update(desconto=0, valor_final=F("preco_unitario"), sem_cupom=True)
        _recalcular(pedido.pk)
    return len(usos)

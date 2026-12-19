"""Buscar cupom de kit e regerar o código vazado (HU-183, K08).

Regerar troca o código e mantém o saldo do titular:
- o cupom antigo fica **Finalizado** (``reservar_uso`` só aceita cupom ativo) e o
  limite dele passa a ser os usos feitos, contando os reservados em pedido aguardando
  pagamento. Os usos já feitos e os ingressos emitidos continuam valendo;
- o cupom novo copia desconto, validade, eventos e titular, com os usos restantes;
- se um uso reservado no código antigo voltar (Pix expirado, cancelamento), o uso
  passa para o código atual da corrente: o antigo perde 1 de limite e o atual ganha 1
  (``devolver_uso_substituido``, chamado por ``cupons.servicos.devolver_usos``).

Assim, a soma dos limites dos cupons do item continua igual à do kit vendido.
"""
from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone

from comum import datas
from comunicacao.models import ModeloEmail
from contas.clientes import mascarar_email
from cupons.models import Cupom, UsoCupom
from eventos import publicacao

from . import servicos as sv

MODELO = {
    "nome": "Cupom de kit substituído",
    "assunto": "{evento}: seu cupom {codigo_antigo} foi substituído",
    "corpo": ("Olá, {nome}.\n\nPor segurança, o cupom {codigo_antigo} do {kit} foi substituído e não aceita novos usos. "
              "Os ingressos que você já comprou com ele continuam valendo.\n\nSeu código novo: {codigo} ({desconto} · {usos}).\n"
              "Ele também aparece em Meus kits.\n\nComprar com o cupom: {link}\n"),
}
REGERAVEIS = (Cupom.Situacao.ATIVO, Cupom.Situacao.DESCONTO_A_DEFINIR)


class RegeracaoRecusada(Exception):
    pass


def buscar(evento, codigo):
    codigo = (codigo or "").strip().upper()
    if not codigo:
        return None
    return (Cupom.objects.filter(eventos=evento, origem=Cupom.Origem.KIT, codigo_normalizado=codigo)
            .select_related("titular", "item_kit__kit", "kit_vendido__pedido", "substituido_por", "regerado_por").first())


def restantes(cupom):
    return None if cupom.limite_usos is None else max(cupom.limite_usos - cupom.usos_feitos, 0)


def pode_regerar(cupom):
    return cupom.situacao in REGERAVEIS and (cupom.limite_usos is None or restantes(cupom) > 0)


def _texto_usos(n):
    return "usos ilimitados" if n is None else f"{n} uso{'s' if n != 1 else ''}"


def situacao(cupom):
    from .compra import situacao_cupom

    if cupom.situacao == Cupom.Situacao.FINALIZADO and cupom.substituido_por_id:
        quem = cupom.regerado_por.nome if cupom.regerado_por_id else ""
        return (f"Finalizado · substituído por {cupom.substituido_por.codigo} em "
                f"{datas.exibir(cupom.regerado_em, cupom.item_kit.kit.evento.fuso_horario)}" + (f" por {quem}" if quem else ""))
    return situacao_cupom(cupom)


def ficha(cupom):
    """Dados da busca (K08): kit, titular mascarado, desconto, usos, situação e a lista de usos."""
    from .compra import desconto_cupom

    evento = cupom.item_kit.kit.evento
    usos = (UsoCupom.objects.filter(cupom=cupom).select_related("pedido", "usuario", "item__sessao")
            .order_by("-criado_em"))
    linhas = [{"quando": datas.exibir(u.criado_em, evento.fuso_horario), "quem": u.usuario.nome or mascarar_email(u.usuario.email),
               "sessao": datas.exibir(u.item.sessao.inicio, evento.fuso_horario) if u.item_id and u.item.sessao_id else "—",
               "pedido": u.pedido.numero, "situacao": u.get_situacao_display().split(" (")[0]} for u in usos]
    resta = restantes(cupom)
    usos_txt = (f"{cupom.usos_feitos} de {cupom.limite_usos} usados · restam {resta}" if cupom.limite_usos is not None
                else f"{cupom.usos_feitos} usados · ilimitado")
    anterior = Cupom.objects.filter(substituido_por=cupom).only("codigo").first()
    return {"cupom": cupom, "kit": cupom.item_kit.kit, "titular": cupom.titular.nome,
            "email": mascarar_email(cupom.titular.email), "desconto": desconto_cupom(cupom), "usos": usos_txt,
            "situacao": situacao(cupom), "linhas": linhas, "pode_regerar": pode_regerar(cupom),
            "novo_usos": _texto_usos(resta), "anterior": anterior.codigo if anterior else ""}


def regerar(cupom_id, motivo, usuario):
    """Finaliza o cupom e cria o código novo com os usos restantes; avisa o titular por e-mail."""
    motivo = (motivo or "").strip()
    if not motivo:
        raise RegeracaoRecusada("Informe o motivo.")
    with transaction.atomic():
        antigo = Cupom.objects.select_for_update(of=("self",)).select_related("item_kit__kit__evento", "titular").get(pk=cupom_id)
        if antigo.origem != Cupom.Origem.KIT or not pode_regerar(antigo):
            raise RegeracaoRecusada("Este cupom não pode ser regerado: só cupom de kit disponível e com usos restantes.")
        kit = antigo.item_kit.kit
        resta = restantes(antigo)
        novo = None
        for _ in range(10):
            try:
                with transaction.atomic():
                    novo = Cupom.objects.create(
                        codigo=sv._codigo(kit.prefixo_codigo), origem=Cupom.Origem.KIT, situacao=antigo.situacao,
                        tipo_desconto=antigo.tipo_desconto, valor_desconto=antigo.valor_desconto, vale_para=antigo.vale_para,
                        limite_usos=resta, usos_por_cpf=antigo.usos_por_cpf, min_ingressos_pedido=antigo.min_ingressos_pedido,
                        max_ingressos_pedido=antigo.max_ingressos_pedido, valido_de=antigo.valido_de, valido_ate=antigo.valido_ate,
                        kit_vendido_id=antigo.kit_vendido_id, item_kit=antigo.item_kit, titular=antigo.titular, criado_por=usuario,
                    )
                break
            except IntegrityError:
                continue
        if novo is None:
            raise RegeracaoRecusada("Não foi possível gerar um código livre. Tente de novo.")
        novo.eventos.set(antigo.eventos.all())
        novo.tipos_ingresso.set(antigo.tipos_ingresso.all())
        agora = timezone.now()
        Cupom.objects.filter(pk=antigo.pk).update(
            situacao=Cupom.Situacao.FINALIZADO, substituido_por=novo, motivo_regeracao=motivo, regerado_por=usuario,
            regerado_em=agora, limite_usos=F("usos_feitos"), atualizado_em=agora)
        publicacao.auditar(usuario, "kit.regerar_cupom", kit.evento,
                           {"antigo": antigo.codigo, "novo": novo.codigo, "usos_novo": resta, "motivo": motivo},
                           {"codigo": antigo.codigo, "situacao": antigo.situacao, "usos_feitos": antigo.usos_feitos,
                            "limite_usos": antigo.limite_usos})
        transaction.on_commit(lambda: avisar(novo.pk, antigo.codigo))
    return novo


def avisar(novo_id, codigo_antigo):
    from .compra import desconto_cupom

    novo = Cupom.objects.select_related("titular", "item_kit__kit__evento", "kit_vendido__pedido").get(pk=novo_id)
    kit, titular = novo.item_kit.kit, novo.titular
    valores = {"nome": titular.nome, "evento": kit.evento.nome, "kit": kit.nome, "codigo_antigo": codigo_antigo,
               "codigo": novo.codigo, "desconto": desconto_cupom(novo), "usos": _texto_usos(novo.limite_usos),
               "link": sv._link(kit.evento, novo.codigo)}
    return sv._enviar(sv._modelo(ModeloEmail.Codigo.CUPOM_REGERADO, MODELO), f"kit:regerado:{novo.pk}", titular.email, valores,
                      kit.evento, pedido=novo.kit_vendido.pedido if novo.kit_vendido_id else None, usuario=titular)


def atual(cupom_id):
    """Último código da corrente de substituições."""
    cupom = Cupom.objects.get(pk=cupom_id)
    vistos = set()
    while cupom.substituido_por_id and cupom.pk not in vistos:
        vistos.add(cupom.pk)
        cupom = Cupom.objects.get(pk=cupom.substituido_por_id)
    return cupom


def devolver_uso_substituido(cupom_id):
    """Uso devolvido em cupom Finalizado: o limite sai do antigo e vai para o código atual."""
    if not Cupom.objects.filter(pk=cupom_id, situacao=Cupom.Situacao.FINALIZADO, substituido_por__isnull=False,
                                limite_usos__isnull=False).exists():
        return False
    destino = atual(cupom_id)
    Cupom.objects.filter(pk=cupom_id, limite_usos__gt=F("usos_feitos")).update(limite_usos=F("limite_usos") - 1)
    if destino.limite_usos is not None:
        Cupom.objects.filter(pk=destino.pk).update(limite_usos=F("limite_usos") + 1)
    return True

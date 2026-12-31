"""Check-in na portaria — P01 a P04 (HU-070, 071, 074, 176).

Regras:
- Um ingresso = uma pessoa = uma entrada. ``Entrada.ingresso`` é OneToOne: com
  duas leituras ao mesmo tempo, o banco aceita só a primeira; a outra vira
  "Já utilizado" com o leitor e a hora da primeira.
- Cada leitura carrega uma ``chave_leitura`` gerada na tela. Se a conexão cair
  durante o envio, a consulta pela mesma chave devolve "Entrada confirmada"
  (o resultado pendente, não uma nova leitura); reenviar a mesma chave também.
- Recusas (outra sessão, outro evento, já utilizado, cancelado, inválido, meia
  recusada) vão para Ocorrências e não mudam a presença.
- Meia-entrada: nada é gravado antes de o operador confirmar "Documento conferido".
- Acesso: Administrador e Produtor em qualquer evento visível; Portaria só com
  acesso ativo ao evento (HU-176), conferido a cada requisição.
"""
import uuid
from dataclasses import dataclass, field

from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.formats import date_format

from contas.clientes import mascarar_email
from contas.cpf import mascarar, so_digitos
from contas.models import AcessoEspetaculo, Perfil
from contas.permissoes import atua_no_sistema, perfis_de
from pedidos.emissao import verificar_qr
from pedidos.models import Ingresso

from .models import AcessoPortaria, Entrada, Leitor, Ocorrencia, Origem

COOKIE_LEITOR = "leitor_portaria"


# --- Acesso ---

def acesso_do_operador(usuario, evento, agora):
    """None = pode; senão o texto do bloqueio."""
    if atua_no_sistema(usuario, "checkin"):
        return None
    if Perfil.PORTARIA not in perfis_de(usuario):
        return "Seu perfil não tem acesso à portaria."
    if not AcessoEspetaculo.objects.filter(membro__usuario=usuario, evento=evento, perfil=Perfil.PORTARIA).exists():
        return "Você não está vinculado a este espetáculo. Fale com o administrador."
    from .equipe import completar_pelas_permissoes

    completar_pelas_permissoes(usuario, agora, evento)
    acesso = AcessoPortaria.objects.filter(evento=evento, usuario=usuario).first()
    if acesso is None:
        return "Você não está na equipe da portaria deste evento. Fale com o responsável."
    if acesso.revogado_em:
        return "Seu acesso foi revogado. Fale com o responsável."
    if acesso.valido_ate <= agora:
        return "Seu acesso a este evento terminou (24 h depois da última sessão)."
    return None


def acesso_portaria(usuario, evento):
    return AcessoPortaria.objects.filter(evento=evento, usuario=usuario, revogado_em__isnull=True).first()


# --- Leitor (aparelho) ---

def novo_identificador():
    return uuid.uuid4().hex


def leitor_do_aparelho(evento, identificador):
    """Leitor do aparelho neste evento; o 1º uso cria "Leitor N"."""
    leitor = Leitor.objects.filter(evento=evento, identificador_aparelho=identificador).first()
    if leitor:
        return leitor
    for _ in range(5):
        n = Leitor.objects.filter(evento=evento).count() + 1
        try:
            with transaction.atomic():
                return Leitor.objects.create(evento=evento, nome=f"Leitor {n}", identificador_aparelho=identificador)
        except IntegrityError:  # outro aparelho pegou o mesmo número ao mesmo tempo
            existente = Leitor.objects.filter(evento=evento, identificador_aparelho=identificador).first()
            if existente:
                return existente
    raise RuntimeError("Não foi possível registrar o leitor")


# --- Leitura ---

@dataclass
class Resultado:
    tipo: str  # liberado · confirmado · meia · recusado
    titulo: str
    detalhe: str = ""
    ingresso: Ingresso | None = None
    entrada: Entrada | None = None
    motivo: str = ""
    linhas: list = field(default_factory=list)

    @property
    def verde(self):
        return self.tipo in ("liberado", "confirmado")

    # Recusas distintas na tela (revisão de UX, 4ª rodada): selo, ícone e orientação por motivo.
    _RECUSAS = {
        "ja_utilizado": ("Recusado · já utilizado", "circle-x",
                         "Não libere: um ingresso vale uma entrada. Se a pessoa contestar, chame o responsável com o nº do pedido."),
        "outra_sessao": ("Recusado · outra sessão", "calendar-x",
                         "Não libere. Oriente a voltar na sessão do ingresso, com este mesmo ingresso; nada foi registrado."),
        "outro_evento": ("Recusado · outro evento", "circle-x", "Não libere: o ingresso é de outro evento."),
        "cancelado": ("Recusado · cancelado", "circle-x", "Não libere: o pedido foi cancelado."),
        "invalido": ("Recusado · código inválido", "circle-x", "Se o QR não ler, digite o código impresso abaixo dele."),
    }

    @property
    def selo(self):
        return self._RECUSAS.get(self.motivo, ("", "", ""))[0]

    @property
    def icone(self):
        """Ícone do padrão (configuracoes/icones.py), sempre ao lado do título."""
        if self.verde:
            return "circle-check"
        if self.tipo == "meia":
            return "circle-alert"
        return self._RECUSAS.get(self.motivo, ("", "circle-x", ""))[1]

    @property
    def orientacao(self):
        return self._RECUSAS.get(self.motivo, ("", "", ""))[2]


def _hora(dt):
    return date_format(timezone.localtime(dt), "H:i")


def _sessao_texto(sessao):
    return date_format(timezone.localtime(sessao.inicio), "d/m/Y H:i")


def _carregar(codigo):
    return (Ingresso.objects.select_related("sessao__evento_local__evento", "sessao__evento_local__local", "item__pedido",
                                            "item__tipo_entrada", "entrada__leitor", "entrada__operador")
            .filter(codigo_curto=codigo).first())


def localizar(lido):
    """Conteúdo lido (QR assinado ou código curto digitado) → (ingresso ou None, origem)."""
    lido = (lido or "").strip()
    codigo = verificar_qr(lido)
    if codigo:
        return _carregar(codigo), Origem.QR
    curto = lido.upper().replace(" ", "").replace("-", "")
    if curto and "." not in curto and len(curto) <= 12:
        return _carregar(curto), Origem.BUSCA_MANUAL
    return None, Origem.QR


def _linhas(ingresso, entrada=None):
    linhas = [("Sessão", _sessao_texto(ingresso.sessao)), ("Tipo", ingresso.item.tipo_entrada.nome),
              ("Pedido", f"#{ingresso.item.pedido.numero}")]
    if entrada:
        linhas.append(("Registro", f"{entrada.leitor.nome} · {entrada.operador.nome} · {_hora(entrada.registrada_em)} · "
                                   f"{'QR' if entrada.origem == Origem.QR else 'busca manual'}"))
    return linhas


def _recusa(sessao, leitor, operador, origem, motivo, titulo, detalhe="", ingresso=None, codigo_lido=""):
    Ocorrencia.objects.create(sessao=sessao, ingresso=ingresso, codigo_lido=codigo_lido[:200], motivo=motivo,
                              detalhe=detalhe[:200], leitor=leitor, operador=operador, origem=origem)
    return Resultado("recusado", titulo, detalhe, ingresso=ingresso, motivo=motivo,
                     linhas=_linhas(ingresso) if ingresso else [])


def _ja_utilizado(sessao, leitor, operador, origem, ingresso):
    entrada = Entrada.objects.select_related("leitor", "operador").get(ingresso=ingresso)
    onde = "neste leitor" if entrada.leitor_id == leitor.pk else f"no {entrada.leitor.nome} ({entrada.operador.nome})"
    if entrada.leitor_id == leitor.pk:
        detalhe = f"Entrada às {_hora(entrada.registrada_em)} ({entrada.leitor.nome} · {entrada.operador.nome})"
        titulo = "Já utilizado neste leitor"
    else:
        detalhe = f"Entrada às {_hora(entrada.registrada_em)} {onde}"
        titulo = "Já utilizado"
    return _recusa(sessao, leitor, operador, origem, Ocorrencia.Motivo.JA_UTILIZADO, titulo, detalhe, ingresso=ingresso)


def confirmada(chave):
    """Entrada já registrada com esta chave de leitura (consulta após falha de conexão)."""
    entrada = Entrada.objects.select_related("ingresso__item__tipo_entrada", "ingresso__item__pedido", "ingresso__sessao",
                                             "leitor", "operador").filter(chave_leitura=chave).first()
    if entrada is None:
        return None
    return Resultado("confirmado", "Entrada confirmada", entrada.ingresso.participante_nome, ingresso=entrada.ingresso,
                     entrada=entrada, linhas=_linhas(entrada.ingresso, entrada))


def ler(sessao, leitor, operador, ingresso, origem, chave, documento_conferido=False, codigo_lido=""):
    """Valida e registra uma leitura. Devolve o Resultado para a tela."""
    if chave and (ja := confirmada(chave)):
        return ja
    evento = sessao.evento_local.evento
    if ingresso is None:
        return _recusa(sessao, leitor, operador, origem, Ocorrencia.Motivo.INVALIDO, "Código inválido",
                       "QR ou código não reconhecido. Não libere a entrada.", codigo_lido=codigo_lido)
    if ingresso.sessao.evento_local.evento_id != evento.pk:
        return _recusa(sessao, leitor, operador, origem, Ocorrencia.Motivo.OUTRO_EVENTO, "Ingresso de outro evento",
                       ingresso.sessao.evento_local.evento.nome, ingresso=ingresso)
    if ingresso.sessao_id != sessao.pk:
        return _recusa(sessao, leitor, operador, origem, Ocorrencia.Motivo.OUTRA_SESSAO, "Ingresso de outra sessão",
                       _sessao_texto(ingresso.sessao), ingresso=ingresso)
    if ingresso.situacao == Ingresso.Situacao.CANCELADO:
        return _recusa(sessao, leitor, operador, origem, Ocorrencia.Motivo.CANCELADO, "Ingresso cancelado",
                       "Não libere a entrada.", ingresso=ingresso)
    if Entrada.objects.filter(ingresso=ingresso).exists():
        return _ja_utilizado(sessao, leitor, operador, origem, ingresso)
    if ingresso.situacao != Ingresso.Situacao.DISPONIVEL:
        return _recusa(sessao, leitor, operador, origem, Ocorrencia.Motivo.INVALIDO, "Ingresso ainda não emitido",
                       "Peça para o participante procurar o atendimento.", ingresso=ingresso)
    if ingresso.eh_meia and not documento_conferido:
        return Resultado("meia", "Meia-entrada · confira o documento", ingresso.participante_nome, ingresso=ingresso,
                         linhas=_linhas(ingresso))
    try:
        with transaction.atomic():
            entrada = Entrada.objects.create(
                ingresso=ingresso, sessao=sessao, leitor=leitor, operador=operador, origem=origem,
                documento_conferido=bool(ingresso.eh_meia and documento_conferido), chave_leitura=chave or novo_identificador(),
            )
            Ingresso.objects.filter(pk=ingresso.pk).update(situacao=Ingresso.Situacao.USADO, atualizado_em=timezone.now())
    except IntegrityError:
        # Outra leitura registrou este ingresso no mesmo instante (ou a chave já foi usada).
        if chave and (ja := confirmada(chave)):
            return ja
        return _ja_utilizado(sessao, leitor, operador, origem, ingresso)
    entrada = Entrada.objects.select_related("leitor", "operador").get(pk=entrada.pk)
    return Resultado("liberado", "Entrada liberada", ingresso.participante_nome, ingresso=ingresso, entrada=entrada,
                     linhas=_linhas(ingresso, entrada))


def recusar_meia(sessao, leitor, operador, ingresso, origem):
    return _recusa(sessao, leitor, operador, origem, Ocorrencia.Motivo.MEIA_RECUSADA, "Meia recusada",
                   "Documento não apresentado ou não confere. Oriente a pagar a diferença na bilheteria.", ingresso=ingresso)


# --- Busca manual (HU-071) ---

BUSCA_PAGINA = 20
BUSCA_MAXIMO = 200


def buscar(sessao, termo, limite=BUSCA_PAGINA):
    """Nome, CPF ou nº do pedido, só na sessão confirmada."""
    return buscar_com_mais(sessao, termo, limite)[0]


def buscar_com_mais(sessao, termo, limite=BUSCA_PAGINA):
    """(achados, tem_mais): busca um registro a mais para avisar que a lista foi cortada (2ª revisão de UX: com 50
    correspondências, a tela mostrava 20 sem dizer que havia outras)."""
    termo = (termo or "").strip().lstrip("#")
    if len(termo) < 2:
        return [], False
    # Nome sem diferença de maiúsculas nem de acentos: "maria" acha Maria e Maria João (HU-059).
    filtro = Q(participante_nome__unaccent__icontains=termo) | Q(codigo_curto__iexact=termo.replace("-", ""))
    digitos = so_digitos(termo)
    if digitos and digitos == termo.replace(".", "").replace("-", ""):
        if len(digitos) < 11:
            filtro |= Q(item__pedido__numero=int(digitos))
        if len(digitos) >= 3:
            filtro |= Q(item__pedido__comprador__cpf__contains=digitos)
    qs = (Ingresso.objects.filter(filtro, sessao=sessao)
          .exclude(situacao__in=[Ingresso.Situacao.EMITINDO, Ingresso.Situacao.FALHA_EMISSAO])
          .select_related("item__tipo_entrada", "item__pedido__comprador", "entrada")
          .order_by("participante_nome", "pk")[:limite + 1])
    qs = list(qs)
    achados = [{"ingresso": i, "cpf": mascarar(i.item.pedido.comprador.cpf or ""), "email": mascarar_email(i.participante_email),
                "situacao": situacao_curta(i)} for i in qs[:limite]]
    return achados, len(qs) > limite


def situacao_curta(ingresso):
    if ingresso.situacao == Ingresso.Situacao.CANCELADO:
        return "Cancelado"
    if hasattr(ingresso, "entrada"):
        return f"Já entrou às {_hora(ingresso.entrada.registrada_em)}"
    if ingresso.eh_meia:
        return "Apto · conferir documento"
    return "Apto"


# --- Painel do operador ---

def ultimas_leituras(sessao, limite=6):
    entradas = [(e.registrada_em, e.ingresso.participante_nome, e.get_origem_display(), "Liberado")
                for e in Entrada.objects.filter(sessao=sessao).select_related("ingresso").order_by("-registrada_em")[:limite]]
    recusas = [(o.ocorrida_em, o.ingresso.participante_nome if o.ingresso else (o.codigo_lido[:12] or "—"),
                o.get_origem_display(), o.get_motivo_display())
               for o in Ocorrencia.objects.filter(sessao=sessao).select_related("ingresso").order_by("-ocorrida_em")[:limite]]
    return sorted(entradas + recusas, key=lambda li: li[0], reverse=True)[:limite]

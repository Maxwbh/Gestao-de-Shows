"""Etapa 4 do assistente: checklist, publicação e janelas de venda
(HU-012, 143, 147, 148, 181).

Publicar a página e abrir as vendas são controles separados. Evento só idealizado
(sem sessão: data e local a definir) publica só com o nome, para vender os kits que
financiam a produção. Com sessões, nome e categoria, ao menos 1 imagem e sessões
válidas bloqueiam a publicação. Conta de recebimento, kit, ingresso, data e local e
imagem só impedem a venda correspondente de abrir.
"""
from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.db import transaction
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone

from comum import datas
from configuracoes.models import ContaRecebimento
from ingressos.models import TipoIngresso
from kits.models import Kit
from privacidade.models import RegistroAuditoria

from .models import Evento, HistoricoStatusEvento, ImagemEvento, JanelaVenda, Sessao
from .servicos import nome_curto

DESCRICAO_RECOMENDADA = 200
# Padrão da Expressar (HU-147), editável no assistente.
KITS_DIAS_ANTES, KITS_DIAS_ABERTA, INGRESSOS_DIAS_ANTES = 90, 30, 39


def _fuso(evento):
    return ZoneInfo(evento.fuso_horario)


def _dm(dt, evento):
    return datas.exibir_data(dt, _fuso(evento))


def _dmh(dt, evento):
    return datas.exibir(dt, _fuso(evento))


def auditar(usuario, acao, evento, depois=None, antes=None):
    RegistroAuditoria.objects.create(
        usuario=usuario, acao=acao, objeto_tipo="evento", objeto_id=str(evento.pk), evento=evento,
        antes=antes, depois=depois,
    )


# --- Checklist (HU-143) ---


@dataclass
class Item:
    texto: str
    ok: bool
    falta: str = ""
    etapa: str = ""  # rota do assistente que corrige ("basico", "data_e_local", "ingresso"); vazio = fora do assistente
    corrigir: str = ""
    link: str = ""  # nome de rota fora do assistente (ex.: a conta de recebimento)
    url: str = ""  # endereço pronto de uma tela do evento fora do assistente (ex.: a aba Incentivo)


def _sessoes(evento):
    return list(Sessao.objects.filter(evento_local__evento=evento).select_related("evento_local__local").order_by("inicio"))


TEXTO_A_DEFINIR = "Data e local a definir"
TEXTO_A_DEFINIR_PUBLICO = "A data e o local serão anunciados depois da venda dos kits."
TEXTO_DEFINIR_DEPOIS = ("A página pode ser publicada e vender kits; a venda de ingressos só abre depois de "
                        "informar data, local e capacidade.")


def tem_data_e_local(evento):
    """Ao menos 1 sessão cadastrada. Sem sessão o evento está só idealizado (data e local a definir)."""
    return Sessao.objects.filter(evento_local__evento=evento).exists()


def problemas_de_sessoes(evento, agora):
    """Pendências das sessões cadastradas: {chave do campo: texto}. Sem sessão não há pendência
    (data e local a definir): a falta de sessão só fecha a venda de ingressos."""
    sessoes = _sessoes(evento)
    if not sessoes:
        return {}
    erros = {}
    for n, s in enumerate(sessoes, start=1):
        if s.inicio <= agora:
            erros[f"sessao-{n}-data"] = f"A Sessão {n} ({_dmh(s.inicio, evento)}) já passou"
    for el in evento.locais.select_related("local"):
        if not el.capacidade or el.capacidade > el.local.capacidade_maxima:
            erros[f"capacidade-{el.local_id}"] = (
                f"Capacidade do evento no {nome_curto(el.local)} acima da capacidade do local "
                f"({el.local.capacidade_maxima} lugares)"
            )
    return erros


def conta_pronta():
    return ContaRecebimento.objects.filter(situacao=ContaRecebimento.Situacao.CONECTADA).exists()


def kits_a_definir(evento):
    return list(Kit.objects.filter(evento=evento, ativo=True, itens__tipo_desconto="a_definir").distinct())


def checklist(evento, agora):
    imagens = list(ImagemEvento.objects.filter(evento=evento))
    sessoes = problemas_de_sessoes(evento, agora)
    tem_kit = Kit.objects.filter(evento=evento, ativo=True).exists()
    tem_ingresso = TipoIngresso.objects.filter(evento=evento, ativo=True).exists()
    definido = tem_data_e_local(evento)
    item_imagem = Item("Ao menos 1 imagem", bool(imagens), "Envie ao menos 1 imagem do evento", "basico", "Corrigir em Básico")
    if definido:
        publicar = [
            Item("Nome e categoria", bool(evento.nome.strip() and evento.categoria_id),
                 "Nome do evento: falta preencher", "basico", "Corrigir em Básico"),
            item_imagem,
            Item("Sessões e local", not sessoes, "; ".join(sessoes.values()), "data_e_local", "Corrigir em Data e local"),
        ]
    else:
        # Evento só idealizado: basta o nome; a categoria Base vem do sistema e a capa pode vir depois.
        publicar = [Item("Nome do evento", bool(evento.nome.strip()), "Nome do evento: falta preencher", "basico",
                         "Corrigir em Básico")]
    if evento.status == Evento.Status.PUBLICADO:
        # Evento já no ar continua no ar: imagem que falte só fecha a venda de ingressos (HU-012).
        publicar = [i for i in publicar if i is not item_imagem]
    # Pendências por ação (HU-143): kit é opcional e ingresso gratuito não precisa de conta.
    kits = [
        Item("Ao menos 1 kit", tem_kit, "Sem kit, só a venda de kits fica fechada; cadastre o kit na aba Kits e cupons do evento"),
        Item("Conta de recebimento configurada e testada", conta_pronta(),
             "Configure e teste a conta de recebimento", corrigir="Configurar conta de recebimento",
             link="configuracoes:conta_recebimento"),
    ]
    ingressos = [
        Item("Data, local e capacidade", definido, f"{TEXTO_A_DEFINIR}: informe data, local e capacidade",
             "data_e_local", "Informar em Data e local"),
        Item("Ao menos 1 ingresso", tem_ingresso, "Sem ingresso, a venda de ingressos fica fechada", "ingresso",
             "Criar em Ingresso"),
    ]
    if item_imagem not in publicar:
        ingressos.insert(1, item_imagem)
    if TipoIngresso.objects.filter(evento=evento, ativo=True, preco_inteira__gt=0).exists():
        ingressos.append(Item("Conta de recebimento configurada e testada", conta_pronta(),
                              "Ingresso pago: configure e teste a conta de recebimento",
                              corrigir="Configurar conta de recebimento", link="configuracoes:conta_recebimento"))
    if tem_kit:
        a_definir = kits_a_definir(evento)
        ingressos.append(Item("Nenhum kit com desconto a definir", not a_definir,
                              ", ".join(f"{k.nome} com desconto a definir" for k in a_definir)))
    sem_texto = sum(1 for im in imagens if not im.texto_alternativo.strip())
    recomendados = [
        Item("Descrição com mais de 200 caracteres", len(evento.descricao.strip()) > DESCRICAO_RECOMENDADA,
             "Adicione uma descrição com mais de 200 caracteres", "basico", "Ajustar em Básico"),
        Item("Texto alternativo em todas as imagens", not sem_texto,
             f"{sem_texto} imagem(ns) sem texto alternativo", "basico", "Ajustar em Básico"),
    ]
    from incentivo.servicos import pendencias

    url_incentivo = reverse("incentivo:evento", args=[evento.pk])
    recomendados += [Item(falta, False, falta, corrigir="Ajustar em Incentivo", url=url_incentivo) for falta in pendencias(evento)]
    return {
        "publicar": publicar,
        "data_e_local_definidos": definido,
        "kits": kits,
        "ingressos": ingressos,
        "recomendados": recomendados,
        "pode_publicar": all(i.ok for i in publicar),
    }


def erros_para_corrigir(evento, agora):
    """Erros de campo para a etapa aberta pelo botão de correção do checklist (HU-143)."""
    erros = dict(problemas_de_sessoes(evento, agora))
    if not evento.nome.strip():
        erros["nome"] = "Informe o nome do evento"
    if not ImagemEvento.objects.filter(evento=evento).exists():
        erros["imagens"] = ("Envie ao menos 1 imagem para publicar" if tem_data_e_local(evento)
                            else "Envie ao menos 1 imagem para abrir a venda de ingressos")
    return erros


# --- Janelas de venda (HU-181, HU-147) ---


def requisitos_venda(evento, tipo):
    """Motivos que impedem a venda de abrir; vazio = pode abrir."""
    motivos = []
    if tipo == JanelaVenda.Tipo.KITS:
        if not Kit.objects.filter(evento=evento, ativo=True).exists():
            motivos.append("nenhum kit cadastrado")
        if not conta_pronta():
            motivos.append("conta de recebimento não testada")
        return motivos
    ingressos = TipoIngresso.objects.filter(evento=evento, ativo=True)
    if not tem_data_e_local(evento):
        motivos.append("data e local a definir")
    if not ImagemEvento.objects.filter(evento=evento).exists():
        motivos.append("nenhuma imagem do evento")
    if not ingressos.exists():
        motivos.append("nenhum ingresso cadastrado")
    motivos += [f"{k.nome} com desconto a definir" for k in kits_a_definir(evento)]
    if ingressos.filter(preco_inteira__gt=0).exists() and not conta_pronta():
        motivos.append("conta de recebimento não testada")
    return motivos


def janela(evento, tipo):
    return JanelaVenda.objects.filter(evento=evento, tipo=tipo).first()


def aberta(evento, j, agora, publicado=None):
    """Venda aberta agora. ``publicado`` força o estado da página (prévia)."""
    if j is None or not (evento.status == Evento.Status.PUBLICADO if publicado is None else publicado):
        return False
    if requisitos_venda(evento, j.tipo):
        return False
    if j.estado_manual:
        return j.estado_manual == JanelaVenda.Manual.ABERTA
    return j.modo == JanelaVenda.Modo.POR_DATA and j.inicio and j.inicio <= agora and (j.fim is None or agora < j.fim)


def estado(evento, j, agora, publicado=None, tipo=JanelaVenda.Tipo.INGRESSOS):
    """Selo e linha em texto do cartão de cada venda (HU-181): Aberta, Agendada ou Fechada."""
    motivos = requisitos_venda(evento, j.tipo if j else tipo)
    if aberta(evento, j, agora, publicado):
        ate = f" até {_dmh(j.fim, evento)}" if j.fim and not j.estado_manual else ""
        return {"selo": "Aberta", "linha": f"Aberta{ate}", "motivos": motivos}
    if j and not j.estado_manual and j.modo == JanelaVenda.Modo.POR_DATA and j.inicio and j.inicio > agora:
        return {"selo": "Agendada", "linha": f"Fechada · abre em {_dmh(j.inicio, evento)} (agendada)", "motivos": motivos}
    return {"selo": "Fechada", "linha": "Fechada", "motivos": motivos}


def situacao_vendas(evento, agora, publicado=None):
    """Textos da página do evento sobre as vendas (HU-181, HU-147)."""
    kits, ingressos = janela(evento, JanelaVenda.Tipo.KITS), janela(evento, JanelaVenda.Tipo.INGRESSOS)
    linhas = []
    if aberta(evento, kits, agora, publicado):
        linhas.append(f"Kits à venda até {_dm(kits.fim, evento)}" if kits.fim and not kits.estado_manual else "Kits à venda")
    elif kits and not kits.estado_manual and kits.modo == JanelaVenda.Modo.POR_DATA and kits.inicio and kits.inicio > agora:
        linhas.append(f"Kits à venda de {_dm(kits.inicio, evento)} a {_dm(kits.fim, evento)}")
    ingressos_abertos = aberta(evento, ingressos, agora, publicado)
    if ingressos_abertos:
        linhas.append("Ingressos à venda")
    elif (ingressos and not ingressos.estado_manual and ingressos.modo == JanelaVenda.Modo.POR_DATA
          and ingressos.inicio and ingressos.inicio > agora):
        linhas.append(f"Ingressos a partir de {_dmh(ingressos.inicio, evento)}")
    sessoes = _sessoes(evento)
    if not linhas and sessoes and all(s.inicio <= agora for s in sessoes):
        linhas.append("Vendas encerradas")
    return {"linhas": linhas or ["Vendas em breve"], "ingressos_abertos": ingressos_abertos}


def sugestao(evento):
    """Datas sugeridas a partir da 1ª sessão (HU-147): kits 90 dias antes por 30 dias; ingressos 39 dias antes."""
    sessoes = _sessoes(evento)
    if not sessoes:
        return {}
    fuso = _fuso(evento)
    dia = sessoes[0].inicio.astimezone(fuso).date()
    kits_ini = datetime.combine(dia - timedelta(days=KITS_DIAS_ANTES), time(10, 0), fuso)
    kits_fim = datetime.combine(kits_ini.date() + timedelta(days=KITS_DIAS_ABERTA), time(23, 59), fuso)
    ingressos_ini = datetime.combine(dia - timedelta(days=INGRESSOS_DIAS_ANTES), time(10, 0), fuso)
    return {"kits": (kits_ini, kits_fim), "ingressos": (ingressos_ini, None)}


# --- Formulário da etapa 4 ---

ESCOLHAS_VENDA = ("fechada", "abrir", "por_data")


def _local(dt, evento):
    return datas.exibir(dt, _fuso(evento))


def _ler_data_hora(texto, evento):
    return datas.ler_data_hora(texto, _fuso(evento))


def formulario(evento):
    """Valores iniciais: o que está gravado ou a sugestão."""
    sug = sugestao(evento)
    dados = {
        "publicacao": "agendar" if evento.publicar_em else "agora",
        "publicar_em": _local(evento.publicar_em, evento),
        "visibilidade": evento.visibilidade,
    }
    for tipo in ("kits", "ingressos"):
        j = janela(evento, tipo)
        if j is None:
            ini, fim = sug.get(tipo, (None, None))
            escolha = "por_data" if tipo == "ingressos" and ini else "fechada"
        else:
            ini, fim = j.inicio, j.fim
            escolha = "por_data" if j.modo == JanelaVenda.Modo.POR_DATA else (
                "abrir" if j.estado_manual == JanelaVenda.Manual.ABERTA else "fechada")
            if not ini and tipo in sug:
                ini, fim = sug[tipo]
        dados.update({f"{tipo}_escolha": escolha, f"{tipo}_inicio": _local(ini, evento), f"{tipo}_fim": _local(fim, evento)})
    return dados


@dataclass
class Configuracao:
    erros: dict
    publicar_em: datetime | None = None
    visibilidade: str = Evento.Visibilidade.PUBLICO
    janelas: dict | None = None  # tipo -> (modo, estado_manual, inicio, fim)

    @property
    def ok(self):
        return not self.erros


def validar(evento, dados, agora):
    erros = {}
    publicar_em = None
    if dados.get("publicacao") == "agendar" and evento.status != Evento.Status.PUBLICADO:
        publicar_em = _ler_data_hora(dados.get("publicar_em", ""), evento)
        if publicar_em is None:
            erros["publicar_em"] = "Informe a data e a hora da publicação"
        elif publicar_em <= agora:
            erros["publicar_em"] = "Escolha uma data no futuro"
    visibilidade = dados.get("visibilidade")
    if visibilidade not in Evento.Visibilidade.values:
        visibilidade = Evento.Visibilidade.PUBLICO
    janelas = {}
    for tipo in ("kits", "ingressos"):
        escolha = dados.get(f"{tipo}_escolha", "fechada")
        if escolha not in ESCOLHAS_VENDA:
            escolha = "fechada"
        if escolha == "fechada":
            janelas[tipo] = (JanelaVenda.Modo.MANUAL, "", None, None)
        elif escolha == "abrir":
            motivos = requisitos_venda(evento, tipo)
            if motivos:
                erros[f"{tipo}_escolha"] = "Não pode abrir: " + "; ".join(motivos)
            janelas[tipo] = (JanelaVenda.Modo.MANUAL, JanelaVenda.Manual.ABERTA, None, None)
        else:
            ini = _ler_data_hora(dados.get(f"{tipo}_inicio", ""), evento)
            fim = _ler_data_hora(dados.get(f"{tipo}_fim", ""), evento)
            if tipo == "ingressos" and not tem_data_e_local(evento):
                erros[f"{tipo}_escolha"] = "Informe data e local para agendar a venda de ingressos"
            elif ini is None:
                erros[f"{tipo}_inicio"] = "Informe quando a venda abre"
            if tipo == "kits" and fim is None:
                erros[f"{tipo}_fim"] = "Informe quando a venda de kits fecha"
            elif ini and fim and fim <= ini:
                erros[f"{tipo}_fim"] = "O fim precisa ser depois do início"
            elif fim and fim <= agora:
                erros[f"{tipo}_fim"] = "Essa data já passou"
            janelas[tipo] = (JanelaVenda.Modo.POR_DATA, "", ini, fim)
    return Configuracao(erros, publicar_em, visibilidade, janelas)


def _descrever(j):
    def iso(dt):
        return dt.astimezone(UTC).isoformat() if dt else None

    return {"modo": j.modo, "estado_manual": j.estado_manual, "inicio": iso(j.inicio), "fim": iso(j.fim)}


@transaction.atomic
def salvar(evento, cfg, usuario, agora=None):
    """Grava visibilidade e janelas; cada mudança de venda vai para a auditoria (HU-113, HU-181)."""
    if evento.visibilidade != cfg.visibilidade:
        auditar(usuario, "evento.visibilidade", evento, {"visibilidade": cfg.visibilidade}, {"visibilidade": evento.visibilidade})
        evento.visibilidade = cfg.visibilidade
    evento.etapa_assistente = max(evento.etapa_assistente, 4)
    evento.save()
    for tipo, (modo, manual, ini, fim) in cfg.janelas.items():
        j, criada = JanelaVenda.objects.select_for_update().get_or_create(evento=evento, tipo=tipo)
        antes = None if criada else _descrever(j)
        j.modo, j.estado_manual, j.inicio, j.fim = modo, manual, ini, fim
        j.bloqueio_motivo = ""
        j.save()
        if antes != _descrever(j):
            acao = "venda.abrir" if manual == JanelaVenda.Manual.ABERTA else (
                "venda.agendar" if modo == JanelaVenda.Modo.POR_DATA else "venda.fechar")
            auditar(usuario, acao, evento, {"tipo": tipo, **_descrever(j)}, antes)
    registrar_abertura(evento, agora or timezone.now())


def registrar_abertura(evento, agora):
    """1ª abertura da venda de ingressos (por botão, ao publicar ou na data): marca a janela uma vez
    e avisa os titulares de kit com usos restantes (HU-164, HU-181). Devolve True se marcou agora."""
    from comunicacao.avisos import agendar_venda_ingressos_aberta

    j = janela(evento, JanelaVenda.Tipo.INGRESSOS)
    if j is None or j.primeira_abertura_em is not None or not aberta(evento, j, agora):
        return False
    if not JanelaVenda.objects.filter(pk=j.pk, primeira_abertura_em__isnull=True).update(primeira_abertura_em=agora):
        return False
    agendar_venda_ingressos_aberta(evento.pk)
    return True


def abrir_vendas_agendadas(agora):
    """Worker (HU-147, HU-181): vendas de ingressos que abriram pela data (ou depois de resolver um
    requisito) e ainda não tiveram a 1ª abertura registrada."""
    pendentes = JanelaVenda.objects.filter(
        Q(estado_manual=JanelaVenda.Manual.ABERTA) | Q(estado_manual="", modo=JanelaVenda.Modo.POR_DATA, inicio__lte=agora),
        tipo=JanelaVenda.Tipo.INGRESSOS, primeira_abertura_em__isnull=True, evento__status=Evento.Status.PUBLICADO,
    ).select_related("evento")
    return [j.evento_id for j in pendentes if registrar_abertura(j.evento, agora)]


@transaction.atomic
def publicar(evento, usuario, agora):
    """Publica agora, se o checklist deixar. Devolve a lista de pendências (vazia = publicado)."""
    evento = Evento.objects.select_for_update().get(pk=evento.pk)
    pendencias = [i for i in checklist(evento, agora)["publicar"] if not i.ok]
    if pendencias or evento.status == Evento.Status.PUBLICADO:
        return pendencias
    de = evento.status
    evento.status, evento.publicado_em, evento.publicar_em = Evento.Status.PUBLICADO, agora, None
    if tem_data_e_local(evento):
        evento.data_local_definidos_em = agora  # publicado já com data e local: não há aviso a mandar
    evento.save()
    HistoricoStatusEvento.objects.create(evento=evento, de=de, para=evento.status, usuario=usuario)
    auditar(usuario, "evento.publicar", evento, {"status": evento.status}, {"status": de})
    registrar_abertura(evento, agora)
    return []


@transaction.atomic
def agendar(evento, usuario, quando, agora):
    pendencias = [i for i in checklist(evento, agora)["publicar"] if not i.ok]
    if pendencias:
        return pendencias
    evento.publicar_em = quando
    evento.save(update_fields=["publicar_em", "atualizado_em"])
    auditar(usuario, "evento.agendar_publicacao", evento, {"publicar_em": quando.isoformat()})
    return []


def cancelar_agendamento(evento, usuario):
    if evento.publicar_em:
        auditar(usuario, "evento.cancelar_agendamento", evento, None, {"publicar_em": evento.publicar_em.isoformat()})
        evento.publicar_em = None
        evento.save(update_fields=["publicar_em", "atualizado_em"])


def publicar_agendados(agora):
    """Worker (HU-147): publica os eventos com data chegada; os que ainda têm pendência ficam como estão."""
    publicados, pendentes = [], []
    for evento in Evento.objects.filter(status=Evento.Status.RASCUNHO, publicar_em__lte=agora):
        (pendentes if publicar(evento, None, agora) else publicados).append(evento.pk)
    return {"publicados": publicados, "pendentes": pendentes}


# --- Efeito da publicação (HU-012): o que o público verá e poderá comprar ---


def efeito(evento, dados, agora):
    """Frases ao lado do botão, calculadas com o que está na tela (salvo ou não)."""
    publicado = evento.status == Evento.Status.PUBLICADO
    cfg = validar(evento, dados, agora)
    no_ar = cfg.publicar_em or agora
    linhas = []
    if not publicado:
        onde = ("na vitrine e para quem tiver o link" if cfg.visibilidade == Evento.Visibilidade.PUBLICO
                else "só para quem tiver o link")
        quando = f"Em {_dmh(cfg.publicar_em, evento)}, a página" if cfg.publicar_em else "A página"
        linhas.append(f"{quando} ficará visível {onde}.")
    compra = []
    for tipo in ("kits", "ingressos"):
        modo, manual, ini, fim = cfg.janelas[tipo]
        rotulo = f"A venda de {tipo}"
        motivos = requisitos_venda(evento, tipo)
        if modo == JanelaVenda.Modo.MANUAL and manual != JanelaVenda.Manual.ABERTA:
            linhas.append(f"{rotulo} fica fechada.")
        elif motivos:
            linhas.append(f"{rotulo} fica fechada até resolver: {'; '.join(motivos)}.")
        elif modo == JanelaVenda.Modo.MANUAL:
            linhas.append(f"{rotulo} {'está aberta' if publicado else 'abre junto com a página'}.")
            compra.append(tipo)
        elif ini is None or (fim and fim <= no_ar):
            linhas.append(f"{rotulo} fica fechada.")
        elif ini <= no_ar:
            linhas.append(f"{rotulo} {'está aberta' if publicado else 'abre junto com a página'}"
                          f"{f' e fecha em {_dmh(fim, evento)}' if fim else ''}.")
            compra.append(tipo)
        else:
            linhas.append(f"{rotulo} abre em {_dmh(ini, evento)}.")
    if compra:
        final = f"O público já poderá comprar {' e '.join(compra)}."
    else:
        final = "Ninguém poderá comprar ainda: a página só informa o evento."
    titulo = "Ao salvar" if publicado else ("Ao agendar" if cfg.publicar_em else "Se publicar agora")
    return {"titulo": titulo, "linhas": linhas, "final": final}

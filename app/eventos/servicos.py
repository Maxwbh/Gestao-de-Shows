"""Criação do evento pelo assistente: Básico e Data e local (HU-010, 015, 020, 140).

As telas chamam estas funções; as regras e as mensagens ficam aqui, para valerem
igual no assistente, na edição posterior e no checklist de publicação (HU-143).
"""
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.db import transaction
from django.db.models import ProtectedError
from django.utils.text import slugify

from cadastros.models import CategoriaEvento, Local
from comum.models import normalizar

from .models import Evento, EventoLocal, Sessao


def categoria_padrao():
    """No MVP o assistente traz a categoria "Base" escolhida (HU-179)."""
    categoria, _ = CategoriaEvento.objects.get_or_create(nome_normalizado="base", defaults={"nome": CategoriaEvento.BASE})
    return categoria


def _slug_livre(nome, ignorar_pk=None):
    base = slugify(nome)[:170] or "evento"
    slug, n = base, 2
    while Evento.objects.filter(slug=slug).exclude(pk=ignorar_pk).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


def validar_basico(nome):
    erros = {}
    if not (nome or "").strip():
        erros["nome"] = "Informe o nome do evento"
    elif len(nome.strip()) > 160:
        erros["nome"] = "Use até 160 caracteres"
    return erros


def chave_rascunho(texto):
    """Chave do formulário de um evento novo (uuid em hex); vazia se inválida."""
    texto = (texto or "").strip().lower()
    return texto if len(texto) == 32 and all(c in "0123456789abcdef" for c in texto) else ""


def criar_ou_retomar(usuario, chave, **dados):
    """Cria o rascunho uma vez por formulário (plano de UX, C1).

    Se a resposta do primeiro salvamento se perdeu (queda de conexão) ou o botão foi clicado duas vezes,
    o novo envio com a mesma chave atualiza o evento já criado. Devolve (evento, retomado)."""
    from django.db import connection, transaction

    from eventos.publicacao import auditar
    from privacidade.models import RegistroAuditoria

    chave = chave_rascunho(chave)
    if not chave:
        return criar_evento(usuario, **dados), False
    with transaction.atomic():
        with connection.cursor() as cursor:  # dois envios simultâneos com a mesma chave esperam um pelo outro
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [int(chave[:15], 16)])
        registro = RegistroAuditoria.objects.filter(acao="evento.criar", usuario=usuario, depois__chave=chave).first()
        evento = Evento.objects.filter(pk=registro.objeto_id).first() if registro else None
        if evento is not None:
            if evento.status == Evento.Status.RASCUNHO:
                atualizar_basico(evento, **dados)
            return evento, True
        evento = criar_evento(usuario, **dados)
        auditar(usuario, "evento.criar", evento, {"nome": evento.nome, "chave": chave})
        return evento, False


def criar_evento(usuario, nome, classificacao=Evento.Classificacao.LIVRE, descricao=""):
    """Etapa 1: só o nome é obrigatório para salvar o rascunho (HU-010, HU-140)."""
    from contas.permissoes import liberar_criador

    nome = nome.strip()
    evento = Evento.objects.create(
        nome=nome,
        slug=_slug_livre(nome),
        classificacao=classificacao,
        descricao=descricao,
        categoria=categoria_padrao(),
        criado_por=usuario,
        etapa_assistente=2,
    )
    liberar_criador(usuario, evento)
    return evento


def atualizar_basico(evento, nome, classificacao, descricao):
    evento.nome = nome.strip()
    evento.classificacao = classificacao
    evento.descricao = descricao
    if evento.status == Evento.Status.RASCUNHO:
        evento.slug = _slug_livre(evento.nome, ignorar_pk=evento.pk)
    evento.etapa_assistente = max(evento.etapa_assistente, 2)
    evento.save()


# --- Local cadastrado no próprio assistente (HU-020) ---


def criar_local_rapido(nome, endereco, cidade_uf, capacidade):
    """Nome, endereço, cidade/UF e capacidade; o resto se completa depois em A01.

    Devolve (local, erros).
    """
    erros = {}
    nome, endereco, cidade_uf = (nome or "").strip(), (endereco or "").strip(), (cidade_uf or "").strip()
    if not nome:
        erros["nome"] = "Informe o nome do local"
    elif Local.objects.filter(nome_normalizado=normalizar(nome)).exists():
        erros["nome"] = "Já existe um local com este nome"
    if not endereco:
        erros["endereco"] = "Informe o endereço"
    cidade, _, uf = cidade_uf.rpartition("/")
    if not cidade.strip() or len(uf.strip()) != 2:
        erros["cidade_uf"] = "Informe cidade e UF, ex.: Sete Lagoas/MG"
    cap = _inteiro_positivo(capacidade)
    if cap is None:
        erros["capacidade"] = "Informe a capacidade em lugares (número inteiro positivo)"
    if erros:
        return None, erros
    local = Local.objects.create(
        nome=nome, cep="", logradouro=endereco, cidade=cidade.strip(), uf=uf.strip().upper(), capacidade_maxima=cap
    )
    return local, {}


def _inteiro_positivo(valor):
    try:
        n = int(str(valor).strip())
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def nome_curto(local):
    """'UNIFEMM — Auditório principal' → 'UNIFEMM', como nas mensagens da HU-015."""
    return local.nome.split(" — ")[0].strip()


# --- Etapa 2: sessões e capacidade do evento em cada local (HU-015) ---


@dataclass
class SessaoInformada:
    data: date | None
    inicio: time | None
    local_id: int | None
    termino: time | None = None
    abertura_portoes: time | None = None
    id: int | None = None


@dataclass
class Resultado:
    erros: dict = field(default_factory=dict)
    avisos: list = field(default_factory=list)  # (texto, importante)
    ids: list = field(default_factory=list)  # id de cada sessão gravada, na ordem recebida

    @property
    def ok(self):
        return not self.erros


def _quando(evento, dia, hora):
    return datetime.combine(dia, hora, tzinfo=ZoneInfo(evento.fuso_horario))


def validar_data_e_local(evento, sessoes, capacidades, agora):
    """Confere as sessões e as capacidades sem gravar. Chaves dos erros:
    ``sessao-<n>-<campo>`` (n começa em 1), ``capacidade-<local_id>`` e ``sessoes``."""
    erros = {}
    if not sessoes:
        erros["sessoes"] = "Cadastre ao menos uma sessão"
    vistas = {}
    salvas = dict(Sessao.objects.filter(evento_local__evento=evento).values_list("pk", "inicio")) if evento.pk else {}
    for n, s in enumerate(sessoes, start=1):
        if s.data is None:
            erros[f"sessao-{n}-data"] = "Informe a data"
        if s.inicio is None:
            erros[f"sessao-{n}-inicio"] = "Informe o horário de início"
        if s.local_id is None:
            erros[f"sessao-{n}-local"] = "Escolha o local da sessão"
        if s.data is None or s.inicio is None:
            continue
        inicio = _quando(evento, s.data, s.inicio)
        if inicio <= agora and salvas.get(s.id) != inicio:  # sessão que já aconteceu e não mudou pode ficar
            erros[f"sessao-{n}-data"] = "A data precisa estar no futuro"
        if (s.data, s.inicio) in vistas:
            erros[f"sessao-{n}-inicio"] = f"Mesma data e horário da Sessão {vistas[(s.data, s.inicio)]}"
        else:
            vistas[(s.data, s.inicio)] = n
        if s.termino is not None and s.termino <= s.inicio:
            erros[f"sessao-{n}-termino"] = "O término precisa ser depois do início"
        if s.abertura_portoes is not None and s.abertura_portoes >= s.inicio:
            erros[f"sessao-{n}-abertura_portoes"] = "A abertura dos portões precisa ser antes do início"

    locais = Local.objects.in_bulk({s.local_id for s in sessoes if s.local_id})
    for local_id, local in locais.items():
        cap = _inteiro_positivo(capacidades.get(local_id))
        if cap is None:
            erros[f"capacidade-{local_id}"] = "Informe a capacidade do evento neste local (número inteiro positivo)"
        elif cap > local.capacidade_maxima:
            m = local.capacidade_maxima
            erros[f"capacidade-{local_id}"] = (
                f"Capacidade {cap} acima do limite do local ({m} lugares no {nome_curto(local)}). Reduza para até {m}."
            )
    for s in sessoes:
        if s.local_id and s.local_id not in locais:
            erros["sessoes"] = "Local não encontrado"
    return erros


def salvar_data_e_local(evento, sessoes, capacidades, agora):
    """Grava as sessões e a capacidade do evento em cada local, se tudo estiver válido.

    Sessão com vendas não é removida. Mudanças depois de vendas geram aviso;
    capacidade abaixo dos ingressos comprados gera aviso importante (HU-015).
    O sistema não remaneja nem reembolsa sozinho.
    """
    r = Resultado(erros=validar_data_e_local(evento, sessoes, capacidades, agora))
    if not r.ok:
        return r
    with transaction.atomic():
        existentes = {s.pk: s for s in Sessao.objects.select_for_update().filter(evento_local__evento=evento)}
        manter = {s.id for s in sessoes if s.id in existentes}
        for pk, sessao in existentes.items():
            if pk not in manter and sessao.ocupados:
                r.erros["sessoes"] = "Uma sessão com ingressos vendidos não pode ser removida"
                transaction.set_rollback(True)
                return r

        por_local = {}
        for local_id in {s.local_id for s in sessoes}:
            cap = int(capacidades[local_id])
            el, criado = EventoLocal.objects.get_or_create(evento=evento, local_id=local_id, defaults={"capacidade": cap})
            if not criado and el.capacidade != cap:
                vendidos = max((x.ocupados for x in existentes.values() if x.evento_local_id == el.pk), default=0)
                if vendidos > cap:
                    r.avisos.append((f"{vendidos - cap} ingressos já comprados excedem a nova capacidade", True))
                elif vendidos:
                    r.avisos.append((f"Capacidade do evento no {nome_curto(el.local)} mudou com ingressos vendidos", False))
                el.capacidade = cap
                el.save(update_fields=["capacidade", "atualizado_em"])
            por_local[local_id] = el

        try:
            with transaction.atomic():
                Sessao.objects.filter(pk__in=set(existentes) - manter).delete()
        except ProtectedError:  # pedido expirado, reembolsado ou adiamento ainda apontam para ela
            r.erros["sessoes"] = "Uma sessão com pedidos (mesmo cancelados ou reembolsados) não pode ser removida"
            transaction.set_rollback(True)
            return r
        # Sessões que ficam trocam de horário entre si sem bater na unicidade.
        for pk in manter:
            Sessao.objects.filter(pk=pk).update(inicio=_quando(evento, date(1000, 1, 1), time(0)) + timedelta(minutes=pk))
        for n, s in enumerate(sessoes, start=1):
            inicio = _quando(evento, s.data, s.inicio)
            campos = {
                "evento_local": por_local[s.local_id],
                "inicio": inicio,
                "termino": _quando(evento, s.data, s.termino) if s.termino else None,
                "abertura_portoes": _quando(evento, s.data, s.abertura_portoes) if s.abertura_portoes else None,
            }
            if s.id in existentes:
                antes = existentes[s.id]
                if antes.ocupados and (antes.inicio != inicio or antes.evento_local.local_id != s.local_id):
                    r.avisos.append((f"A Sessão {n} tem ingressos vendidos: avise os compradores da mudança", False))
                Sessao.objects.filter(pk=s.id).update(**campos)
                r.ids.append(s.id)
            else:
                r.ids.append(Sessao.objects.create(**campos).pk)

        try:
            with transaction.atomic():
                EventoLocal.objects.filter(evento=evento).exclude(pk__in=[el.pk for el in por_local.values()]).delete()
        except ProtectedError:
            r.erros["sessoes"] = "Um local com pedidos neste evento não pode ser removido"
            transaction.set_rollback(True)
            return r
        if evento.etapa_assistente < 3:
            evento.etapa_assistente = 3
        avisar = evento.status == Evento.Status.PUBLICADO and evento.data_local_definidos_em is None
        if avisar:
            # Evento publicado só idealizado ganhou data e local: avisa uma vez os titulares de kit (HU-015).
            evento.data_local_definidos_em = agora
        evento.save()
        if avisar:
            from comunicacao.avisos import agendar_data_local_definidos, titulares_de_kit

            agendar_data_local_definidos(evento.pk)
            if titulares_de_kit(evento).exists():
                r.avisos.append(("Data e local definidos: os titulares de kit recebem um e-mail com a novidade", False))
    return r

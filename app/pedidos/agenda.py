"""Adicionar ao calendário (HU-045): convite .ics e links do Google Agenda e do Outlook.

Um convite por sessão, com identificador fixo (``sessao-<pk>@<site>``): o .ics do adiamento
troca a data e o do cancelamento apaga o compromisso. O convite leva nome do evento, início e
fim, local com endereço e a página pública do evento. Nunca leva o link pessoal do ingresso, o código,
QR Code, CPF ou valor: a agenda pode ser compartilhada ou repassada ao serviço de calendário.
Alarmes: 1 dia e 2 horas antes.
"""
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode, urlsplit
from zoneinfo import ZoneInfo

from django.conf import settings
from django.urls import reverse
from django.utils import timezone

DURACAO_PADRAO = timedelta(hours=2)  # sessão sem término informado
ORIGEM_SEQUENCIA = datetime(2024, 1, 1, tzinfo=UTC)


def fim(sessao):
    return sessao.termino or sessao.inicio + DURACAO_PADRAO


def uid(sessao):
    return f"sessao-{sessao.pk}@{urlsplit(settings.SITE_URL).hostname or 'gestaodeshows'}"


def endereco(sessao):
    lo = sessao.local
    rua = f"{lo.logradouro}{', ' + lo.numero if lo.numero else ''}" if lo.logradouro else ""
    return " — ".join(p for p in (lo.nome, rua, f"{lo.cidade}/{lo.uf}" if lo.cidade else "") if p)


def _descricao(sessao, link_ingresso=""):  # noqa: ARG001 — o link pessoal nunca entra na agenda
    fuso = ZoneInfo(sessao.evento.fuso_horario)
    linhas = [f"Abertura dos portões: {sessao.abertura_portoes.astimezone(fuso).strftime('%H:%M')}"] \
        if sessao.abertura_portoes else []
    linhas.append(f"Página do evento: {settings.SITE_URL}{reverse('pagina_evento', args=[sessao.evento.slug])}")
    return "\n".join(linhas)


def _utc(dt):
    return dt.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")


def _escapar(texto):
    return texto.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _dobrar(linha):
    """Linhas de no máximo 75 octetos (RFC 5545, 3.1), sem partir caracteres UTF-8."""
    saida, atual, tamanho = [], "", 0
    for c in linha:
        n = len(c.encode())
        if tamanho + n > (75 if not saida else 74):
            saida.append(atual)
            atual, tamanho = "", 0
        atual += c
        tamanho += n
    saida.append(atual)
    return "\r\n ".join(saida)


def ics(sessoes, link_ingresso="", cancelar=False):
    """Texto do .ics: um VEVENT por sessão. ``cancelar`` apaga os compromissos (METHOD:CANCEL)."""
    agora = _utc(timezone.now())
    linhas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//M&S do Brasil//Gestao de Shows//PT-BR",
              "CALSCALE:GREGORIAN", f"METHOD:{'CANCEL' if cancelar else 'PUBLISH'}"]
    for s in sessoes:
        linhas += [
            "BEGIN:VEVENT", f"UID:{uid(s)}", f"DTSTAMP:{agora}",
            f"SEQUENCE:{max(int((s.atualizado_em - ORIGEM_SEQUENCIA).total_seconds()), 0)}",
            f"DTSTART:{_utc(s.inicio)}", f"DTEND:{_utc(fim(s))}",
            f"SUMMARY:{_escapar(s.evento.nome)}", f"LOCATION:{_escapar(endereco(s))}",
            f"DESCRIPTION:{_escapar(_descricao(s, link_ingresso))}",
            f"STATUS:{'CANCELLED' if cancelar else 'CONFIRMED'}",
        ]
        if not cancelar:
            for antes, texto in (("-P1D", "amanhã"), ("-PT2H", "em 2 horas")):
                linhas += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{_escapar(s.evento.nome)} {texto}",
                           f"TRIGGER:{antes}", "END:VALARM"]
        linhas.append("END:VEVENT")
    linhas.append("END:VCALENDAR")
    return "\r\n".join(_dobrar(x) for x in linhas) + "\r\n"


def google(sessao, link_ingresso=""):
    q = {"action": "TEMPLATE", "text": sessao.evento.nome, "dates": f"{_utc(sessao.inicio)}/{_utc(fim(sessao))}",
         "details": _descricao(sessao, link_ingresso), "location": endereco(sessao), "ctz": sessao.evento.fuso_horario}
    return f"https://calendar.google.com/calendar/render?{urlencode(q)}"


def outlook(sessao, link_ingresso=""):
    q = {"path": "/calendar/action/compose", "rru": "addevent", "subject": sessao.evento.nome,
         "startdt": sessao.inicio.astimezone(UTC).isoformat().replace("+00:00", "Z"),
         "enddt": fim(sessao).astimezone(UTC).isoformat().replace("+00:00", "Z"),
         "body": _descricao(sessao, link_ingresso), "location": endereco(sessao)}
    return f"https://outlook.live.com/calendar/0/deeplink/compose?{urlencode(q)}"


def arquivo(sessao):
    return reverse("pedidos:agenda_sessao", args=[sessao.pk])


def links(sessao, link_ingresso=""):
    return {"google": google(sessao, link_ingresso), "outlook": outlook(sessao, link_ingresso), "ics": arquivo(sessao)}


def texto_email(sessao, link_ingresso=""):  # noqa: ARG001
    """Trecho do e-mail do ingresso: a agenda vai só pelo .ics anexo (sem links longos nem o link pessoal)."""
    return "\nPara adicionar a sessão ao calendário, abra o arquivo agenda.ics anexo.\n"

"""E-mail pela API HTTPS da Brevo (homologação no Render: o plano grátis bloqueia as portas de SMTP).

Liga com BREVO_API_KEY. Anexos (PDF do ingresso, agenda .ics) vão em base64. Erros vão para o log
sem destinatário nem conteúdo (sem dados pessoais).
"""
import base64
import json
import logging
import urllib.error
import urllib.request
from email.utils import parseaddr

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

log = logging.getLogger(__name__)
URL = "https://api.brevo.com/v3/smtp/email"


def _contato(endereco):
    nome, email = parseaddr(endereco)
    return {"email": email, **({"name": nome} if nome else {})}


class BrevoBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        enviados = 0
        for mensagem in email_messages or []:
            if self._enviar(mensagem):
                enviados += 1
        return enviados

    def _corpo(self, mensagem):
        corpo = {
            "sender": _contato(mensagem.from_email or settings.DEFAULT_FROM_EMAIL),
            "to": [_contato(e) for e in mensagem.to],
            "subject": mensagem.subject,
            "textContent": mensagem.body or " ",
        }
        if mensagem.cc:
            corpo["cc"] = [_contato(e) for e in mensagem.cc]
        if mensagem.bcc:
            corpo["bcc"] = [_contato(e) for e in mensagem.bcc]
        if mensagem.reply_to:
            corpo["replyTo"] = _contato(mensagem.reply_to[0])
        for conteudo, tipo in getattr(mensagem, "alternatives", []) or []:
            if tipo == "text/html":
                corpo["htmlContent"] = conteudo
        anexos = []
        for anexo in mensagem.attachments:
            nome, conteudo = (anexo.filename, anexo.content) if hasattr(anexo, "filename") else anexo[:2]
            if isinstance(conteudo, str):
                conteudo = conteudo.encode()
            anexos.append({"name": nome, "content": base64.b64encode(conteudo).decode()})
        if anexos:
            corpo["attachment"] = anexos
        return corpo

    def _enviar(self, mensagem):
        if not mensagem.recipients():
            return False
        pedido = urllib.request.Request(URL, data=json.dumps(self._corpo(mensagem)).encode(), method="POST", headers={
            "api-key": settings.BREVO_API_KEY, "Content-Type": "application/json", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(pedido, timeout=settings.EMAIL_TIMEOUT or 20) as resposta:
                return 200 <= resposta.status < 300
        except (urllib.error.URLError, TimeoutError) as erro:
            codigo = getattr(erro, "code", erro.__class__.__name__)
            log.warning("brevo: envio recusado (%s)", codigo)
            if not self.fail_silently:
                raise OSError(f"Brevo recusou o envio ({codigo}).") from erro
            return False

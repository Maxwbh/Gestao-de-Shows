"""Arquivos enviados no Supabase Storage (homologação no Render, que não tem disco permanente no plano grátis).

Um bucket PRIVADO guarda tudo (imagens, ingressos, comprovantes, exportações da LGPD). Só o servidor fala
com o Storage, com a chave de serviço; o navegador nunca recebe link do bucket. As pastas públicas
(eventos, incentivo, locais, produtora) saem por /media/ pela view comum.views.midia_publica, como o
Caddy faz na VPS; as demais continuam só pelas views que conferem o acesso.

Configuração: SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY e SUPABASE_STORAGE_BUCKET (padrão: gestao-shows).
"""
import json
import logging
import mimetypes
import urllib.error
import urllib.request
from io import BytesIO
from urllib.parse import quote

from django.conf import settings
from django.core.exceptions import SuspiciousFileOperation
from django.core.files.base import File
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

log = logging.getLogger(__name__)
TIMEOUT = 30


class ErroStorage(Exception):
    pass


@deconstructible
class SupabaseStorage(Storage):
    def __init__(self, url=None, chave=None, bucket=None):
        self.url_base = (url or settings.SUPABASE_URL).rstrip("/") + "/storage/v1"
        self.chave = chave or settings.SUPABASE_SERVICE_ROLE_KEY
        self.bucket = bucket or settings.SUPABASE_STORAGE_BUCKET

    # --- HTTP -----------------------------------------------------------------------------------
    def _cabecalhos(self, extra=None):
        cabecalhos = {"apikey": self.chave}
        # Chave legada (JWT) também vai no Authorization; as novas (sb_secret_...) só no apikey.
        if self.chave.startswith("eyJ"):
            cabecalhos["Authorization"] = f"Bearer {self.chave}"
        cabecalhos.update(extra or {})
        return cabecalhos

    def _pedido(self, metodo, caminho, corpo=None, cabecalhos=None):
        pedido = urllib.request.Request(f"{self.url_base}{caminho}", data=corpo, method=metodo,
                                        headers=self._cabecalhos(cabecalhos))
        try:
            with urllib.request.urlopen(pedido, timeout=TIMEOUT) as resposta:
                return resposta.status, resposta.read()
        except urllib.error.HTTPError as erro:
            return erro.code, erro.read()
        except (urllib.error.URLError, TimeoutError) as erro:
            raise ErroStorage(f"Storage indisponível: {erro.__class__.__name__}") from erro

    def _objeto(self, nome):
        return f"/object/{quote(self.bucket)}/{quote(self._limpo(nome))}"

    @staticmethod
    def _limpo(nome):
        nome = str(nome).replace("\\", "/").lstrip("/")
        if not nome or any(parte in ("", ".", "..") for parte in nome.split("/")):
            raise SuspiciousFileOperation("Caminho de arquivo inválido.")
        return nome

    # --- API do Storage do Django ---------------------------------------------------------------
    def _save(self, name, content):
        name = self._limpo(name)
        if hasattr(content, "seek"):
            content.seek(0)
        dados = content.read()
        if isinstance(dados, str):
            dados = dados.encode()
        tipo = getattr(content, "content_type", None) or mimetypes.guess_type(name)[0] or "application/octet-stream"
        status, corpo = self._pedido("POST", self._objeto(name), dados, {"Content-Type": tipo, "x-upsert": "false"})
        if status not in (200, 201):
            log.error("storage: envio recusado (%s)", status)
            raise ErroStorage(f"Envio recusado pelo Storage ({status}).")
        return name

    def _open(self, name, mode="rb"):
        if "w" in mode or "a" in mode:
            raise ErroStorage("Arquivo do Storage é só leitura; use save().")
        status, corpo = self._pedido("GET", self._objeto(name))
        if status != 200:
            raise FileNotFoundError(name)
        arquivo = File(BytesIO(corpo), name=name)
        arquivo.mode = mode
        return arquivo

    def exists(self, name):
        try:
            status, _ = self._pedido("HEAD", self._objeto(name))
        except SuspiciousFileOperation:
            return False
        return status == 200

    def delete(self, name):
        if not name:
            return
        corpo = json.dumps({"prefixes": [self._limpo(name)]}).encode()
        status, _ = self._pedido("DELETE", f"/object/{quote(self.bucket)}", corpo, {"Content-Type": "application/json"})
        if status not in (200, 204, 404):
            raise ErroStorage(f"Exclusão recusada pelo Storage ({status}).")

    def size(self, name):
        pedido = urllib.request.Request(f"{self.url_base}{self._objeto(name)}", method="HEAD", headers=self._cabecalhos())
        try:
            with urllib.request.urlopen(pedido, timeout=TIMEOUT) as resposta:
                return int(resposta.headers.get("Content-Length") or 0)
        except urllib.error.HTTPError as erro:
            raise FileNotFoundError(name) from erro

    def url(self, name):
        # Sempre pelo próprio site: as pastas públicas pela view de mídia, as privadas dão 404 ali.
        return "/" + settings.MEDIA_URL.strip("/") + "/" + quote(self._limpo(name))

    def garantir_bucket(self):
        """Cria o bucket privado se ainda não existir (comando preparar_storage)."""
        corpo = json.dumps({"id": self.bucket, "name": self.bucket, "public": False}).encode()
        status, resposta = self._pedido("POST", "/bucket", corpo, {"Content-Type": "application/json"})
        if status in (200, 201):
            return "criado"
        if status in (400, 409) and b"exist" in resposta.lower():
            return "existente"
        raise ErroStorage(f"Bucket não criado ({status}).")

"""Healthcheck do contêiner web: chama /saude/ como se viesse do Caddy (HTTPS e host público).

Uso: python config/saude.py — sai com 0 se o banco responde.
"""
import os
import sys
import urllib.request

host = (os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost").split(",")[0] or "localhost").strip()
pedido = urllib.request.Request("http://127.0.0.1:8000/saude/", headers={"Host": host, "X-Forwarded-Proto": "https"})
try:
    with urllib.request.urlopen(pedido, timeout=5) as resposta:
        sys.exit(0 if resposta.status == 200 else 1)
except Exception as erro:
    print(f"saude: {erro}", file=sys.stderr)
    sys.exit(1)

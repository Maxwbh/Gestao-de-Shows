"""Gunicorn em produção (atrás do Caddy). Ajuste pelo .env sem reconstruir a imagem."""
import os

bind = "0.0.0.0:8000"
workers = int(os.environ.get("WEB_CONCURRENCY", "3"))
threads = int(os.environ.get("WEB_THREADS", "2"))
timeout = int(os.environ.get("WEB_TIMEOUT", "60"))
graceful_timeout = 30
# Reinicia cada processo de tempos em tempos; evita acúmulo de memória.
max_requests = 1000
max_requests_jitter = 100
# O Caddy é o único que fala com o gunicorn, pela rede interna do Compose.
forwarded_allow_ips = "*"
# Sem IP e sem query string (a busca de clientes leva e-mail e CPF): log sem dados pessoais.
accesslog = "-"
access_log_format = '%(m)s %(U)s %(s)s %(b)s %(M)sms'
errorlog = "-"

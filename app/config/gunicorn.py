"""Gunicorn em produção (atrás do Caddy). Ajuste pelo .env sem reconstruir a imagem."""
import os

# O Render informa a porta em PORT; na VPS é 8000.
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"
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
# Sem o socket de controle do gunicornc (gunicorn 25.1+): ele seria criado em $HOME/.gunicorn, e o usuário app do
# contêiner não tem pasta pessoal ("Control server error: Permission denied: '/home/app'"). Não usamos o gunicornc.
control_socket_disable = True

"""Evento de pagamento da Cobranca-API (HU-121).

O gateway envia o evento normalizado do banco num POST com o cabeçalho
``X-Signature: sha256=<hex>`` = HMAC-SHA256 do corpo bruto com o segredo
combinado (``COBRANCA_AVISO_SEGREDO``; no gateway, ``EVENT_WEBHOOK_SECRET``).
Corpo: ``{"event": "pix.atualizada", "id": txid, "status": "liquidado",
"valor": "80.00", "confirmado": true, ...}``.

Cartão (HU-054): ``{"event": "checkout.atualizado", "id": <id do link no
banco>, "status": "liquidado", "valor": "91.12", ...}``; o id é o ``id_link``
da cobrança.

Sem assinatura válida, nada é gravado. Só ``pix.*`` ou ``checkout.*`` com status
``liquidado`` confirma pedido; o resto responde 200 "ignorado" (para o gateway não reenviar).
Erro no processamento responde 500 para o gateway reenviar; o reenvio é
idempotente pela chave ``evento:txid:status``.
"""
import hashlib
import hmac
import json
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Cobranca
from .servicos import processar_aviso


def assinar(corpo, segredo):
    return "sha256=" + hmac.new(segredo.encode(), corpo, hashlib.sha256).hexdigest()


@csrf_exempt
@require_POST
def aviso_pix(request):
    segredo = settings.COBRANCA_AVISO_SEGREDO
    if not segredo:
        return JsonResponse({"erro": "aviso não configurado"}, status=503)
    if not hmac.compare_digest(assinar(request.body, segredo), request.headers.get("X-Signature", "")):
        return JsonResponse({"erro": "assinatura inválida"}, status=401)
    try:
        dados = json.loads(request.body)
        evento, txid, situacao = str(dados["event"]), str(dados.get("id") or ""), str(dados.get("status") or "")
    except (ValueError, KeyError, TypeError, AttributeError):
        return JsonResponse({"erro": "corpo inválido"}, status=400)
    # O gateway reconsulta o banco: confirmado=false quer dizer que o banco discordou do corpo.
    if not evento.startswith(("pix.", "checkout.")) or situacao != "liquidado" or dados.get("confirmado") is False:
        return JsonResponse({"resultado": "ignorado"})
    try:
        valor = Decimal(str(dados["valor"]))
    except (KeyError, InvalidOperation):
        return JsonResponse({"erro": "corpo inválido"}, status=400)
    if evento.startswith("checkout."):
        referencia = Cobranca.objects.filter(meio="cartao", id_link=txid).values_list("id_externo", flat=True).first() if txid else None
    else:
        referencia = txid if Cobranca.objects.filter(id_externo=txid).exists() else None
    if not referencia:
        return JsonResponse({"erro": "cobrança desconhecida"}, status=404)
    resultado = processar_aviso(f"{evento}:{txid}:{situacao}", referencia, valor, dados, timezone.now())
    return JsonResponse({"resultado": resultado})

"""Aviso de pagamento da Cobranca-API (HU-121).

O banco envia um POST com JSON ``{"chave_evento", "txid", "valor"}`` e o
cabeçalho ``X-Assinatura`` = HMAC-SHA256 do corpo com o segredo combinado
(``COBRANCA_AVISO_SEGREDO``). Sem assinatura válida, nada é gravado. Erro no
processamento responde 500 para o banco reenviar; o reenvio é idempotente.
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
    return hmac.new(segredo.encode(), corpo, hashlib.sha256).hexdigest()


@csrf_exempt
@require_POST
def aviso_pix(request):
    segredo = settings.COBRANCA_AVISO_SEGREDO
    if not segredo:
        return JsonResponse({"erro": "aviso não configurado"}, status=503)
    if not hmac.compare_digest(assinar(request.body, segredo), request.headers.get("X-Assinatura", "")):
        return JsonResponse({"erro": "assinatura inválida"}, status=401)
    try:
        dados = json.loads(request.body)
        chave, txid, valor = str(dados["chave_evento"]), str(dados["txid"]), Decimal(str(dados["valor"]))
    except (ValueError, KeyError, TypeError, InvalidOperation):
        return JsonResponse({"erro": "corpo inválido"}, status=400)
    if not Cobranca.objects.filter(id_externo=txid).exists():
        return JsonResponse({"erro": "cobrança desconhecida"}, status=404)
    resultado = processar_aviso(chave, txid, valor, dados, timezone.now())
    return JsonResponse({"resultado": resultado})

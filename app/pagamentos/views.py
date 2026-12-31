"""Evento de pagamento da Cobranca-API (HU-121).

O gateway envia o evento normalizado do banco num POST com o cabeçalho
``X-Signature: sha256=<hex>`` = HMAC-SHA256 do corpo bruto com o segredo
combinado (``COBRANCA_AVISO_SEGREDO``; no gateway, ``EVENT_WEBHOOK_SECRET``).
Corpo: ``{"event": "pix.atualizada", "id": txid, "status": "liquidado",
"valor": "80.00", "confirmado": true, ...}``.

Cartão (HU-054): ``{"event": "checkout.atualizado", "id": <id do link no
banco>, "status": "liquidado", "valor": "91.12", ...}``; o id é o ``id_link``
da cobrança.

Pix Automático (HU-184): ``{"event": "pix_automatico.cobranca", "id": txid da
parcela, "status": "liquidado" | "baixado" | "expirado" | "erro", "valor": ...}`` e
``{"event": "pix_automatico.recorrencia", "id": idRec, "status": "baixado"}``
(o comprador cancelou a autorização). O Pix avulso de parcela em atraso chega como
``pix.*`` com o ``txid_avulso`` da parcela.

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

from . import pix_automatico
from .models import Cobranca
from .servicos import processar_aviso

FALHAS = ("baixado", "expirado", "erro")


def assinar(corpo, segredo):
    return "sha256=" + hmac.new(segredo.encode(), corpo, hashlib.sha256).hexdigest()


@csrf_exempt
@require_POST
def aviso_pix(request):
    segredo = settings.COBRANCA_AVISO_SEGREDO
    if not segredo:
        return JsonResponse({"erro": "aviso não configurado"}, status=503)
    if not hmac.compare_digest(assinar(request.body, segredo).encode(), request.headers.get("X-Signature", "").encode("utf-8", "replace")):
        return JsonResponse({"erro": "assinatura inválida"}, status=401)
    try:
        dados = json.loads(request.body)
        evento, txid, situacao = str(dados["event"]), str(dados.get("id") or ""), str(dados.get("status") or "")
    except (ValueError, KeyError, TypeError, AttributeError):
        return JsonResponse({"erro": "corpo inválido"}, status=400)
    if evento.startswith("pix_automatico."):
        return _pix_automatico(evento, txid, situacao, dados)
    # O gateway reconsulta o banco: confirmado=false quer dizer que o banco discordou do corpo.
    if not evento.startswith(("pix.", "checkout.")) or situacao != "liquidado" or dados.get("confirmado") is False:
        return JsonResponse({"resultado": "ignorado"})
    try:
        valor = Decimal(str(dados["valor"]))
    except (KeyError, InvalidOperation):
        return JsonResponse({"erro": "corpo inválido"}, status=400)
    parcela = pix_automatico.parcela_do_txid(txid) if evento.startswith("pix.") else None
    if parcela is not None:
        resultado = pix_automatico.processar_aviso_parcela(f"{evento}:{txid}:{situacao}", parcela, True, valor, dados,
                                                           timezone.now())
        return JsonResponse({"resultado": resultado})
    if evento.startswith("checkout."):
        referencia = Cobranca.objects.filter(meio="cartao", id_link=txid).values_list("id_externo", flat=True).first() if txid else None
    else:
        referencia = txid if Cobranca.objects.filter(id_externo=txid).exists() else None
    if not referencia:
        return JsonResponse({"erro": "cobrança desconhecida"}, status=404)
    resultado = processar_aviso(f"{evento}:{txid}:{situacao}", referencia, valor, dados, timezone.now())
    return JsonResponse({"resultado": resultado})


def _pix_automatico(evento, ident, situacao, dados):
    if evento == "pix_automatico.recorrencia":
        return JsonResponse({"resultado": pix_automatico.processar_aviso_recorrencia(ident, situacao)})
    parcela = pix_automatico.parcela_do_txid(ident)
    if parcela is None:
        # 1ª parcela (o Pix imediato da adesão) vem pelo pix.*; aqui só as do ciclo.
        return JsonResponse({"resultado": "ignorado"})
    liquidada = situacao == "liquidado" and dados.get("confirmado") is not False
    if not liquidada and situacao not in FALHAS:
        return JsonResponse({"resultado": "ignorado"})
    try:
        valor = Decimal(str(dados["valor"])) if liquidada and dados.get("valor") is not None else None
    except InvalidOperation:
        return JsonResponse({"erro": "corpo inválido"}, status=400)
    resultado = pix_automatico.processar_aviso_parcela(f"{evento}:{ident}:{situacao}", parcela, liquidada, valor, dados,
                                                       timezone.now())
    return JsonResponse({"resultado": resultado})

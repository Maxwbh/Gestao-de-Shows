"""Configurações › Carteira digital (HU-064): credenciais da Carteira do Google e da Apple Wallet.

As chaves privadas nunca voltam para a tela: em branco mantém a guardada. A auditoria registra
o que mudou sem segredos. Cada lado é conferido antes de gravar (chave e certificado legíveis;
a chave da Apple tem de ser a do certificado).
"""
import json

from cryptography import x509
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.db import transaction

from contas.equipe import auditar

from .models import CarteiraDigital

GOOGLE = ("google_emissor_id", "google_conta_servico", "google_chave_privada")
APPLE = ("apple_pass_type_id", "apple_team_id", "apple_certificado", "apple_chave_privada", "apple_wwdr")


def atual():
    return CarteiraDigital.objects.get_or_create(pk=1)[0]


def _chave(pem):
    try:
        return serialization.load_pem_private_key(pem.encode(), password=None)
    except (ValueError, TypeError, UnsupportedAlgorithm):
        return None


def _certificado(pem):
    try:
        return x509.load_pem_x509_certificate(pem.encode())
    except ValueError:
        return None


def resumo(cfg):
    """O que a tela mostra de cada lado, sem segredo."""
    cert = _certificado(cfg.apple_certificado) if cfg.apple_certificado else None
    return {
        "google": {"pronta": cfg.google_pronta, "emissor": cfg.google_emissor_id, "conta": cfg.google_conta_servico},
        "apple": {"pronta": cfg.apple_pronta, "pass_type_id": cfg.apple_pass_type_id, "team_id": cfg.apple_team_id,
                  "validade": cert.not_valid_after_utc if cert else None,
                  "vencida": cfg.apple_vencida, "completa": cfg.apple_pronta or cfg.apple_vencida},
    }


def salvar_google(post, usuario):
    emissor = "".join((post.get("google_emissor_id") or "").split())[:30]
    bruto = (post.get("google_json") or "").strip()
    erros, cfg = {}, atual()
    if not emissor.isdecimal():
        erros["google_emissor_id"] = "Informe o Issuer ID (só números), do Google Pay & Wallet Console."
    conta, chave = cfg.google_conta_servico, cfg.google_chave_privada
    if bruto:
        try:
            dados = json.loads(bruto)
            conta, chave = dados["client_email"], dados["private_key"]
        except (ValueError, KeyError, TypeError):
            erros["google_json"] = "Cole o arquivo JSON da conta de serviço inteiro (com client_email e private_key)."
        else:
            if not isinstance(_chave(chave), rsa.RSAPrivateKey):
                erros["google_json"] = "A private_key do JSON não é uma chave RSA legível."
    elif not chave:
        erros["google_json"] = "Cole o arquivo JSON da conta de serviço."
    if erros:
        return erros
    with transaction.atomic():
        cfg = CarteiraDigital.objects.select_for_update().get_or_create(pk=1)[0]
        antes = {"emissor": cfg.google_emissor_id, "conta": cfg.google_conta_servico}
        cfg.google_emissor_id, cfg.google_conta_servico, cfg.google_chave_privada = emissor, conta, chave
        cfg.save()
        auditar(usuario, "carteira.google", "carteira", 1, antes=antes,
                depois={"emissor": emissor, "conta": conta, "chave_trocada": bool(bruto)})
    return {}


def salvar_apple(post, usuario):
    cfg = atual()
    pass_type = (post.get("apple_pass_type_id") or "").strip()[:120]
    team = (post.get("apple_team_id") or "").strip().upper()[:20]
    cert_pem = (post.get("apple_certificado") or "").strip() or cfg.apple_certificado
    chave_pem = (post.get("apple_chave_privada") or "").strip() or cfg.apple_chave_privada
    wwdr_pem = (post.get("apple_wwdr") or "").strip() or cfg.apple_wwdr
    erros = {}
    if not pass_type.startswith("pass."):
        erros["apple_pass_type_id"] = "Informe o Pass Type ID, como pass.br.com.exemplo.ingressos."
    if not team.isalnum():
        erros["apple_team_id"] = "Informe o Team ID da conta Apple Developer."
    cert = _certificado(cert_pem) if cert_pem else None
    if cert is None:
        erros["apple_certificado"] = "Cole o certificado do Pass Type ID em PEM (-----BEGIN CERTIFICATE-----)."
    chave = _chave(chave_pem) if chave_pem else None
    if chave is None:
        erros["apple_chave_privada"] = "Cole a chave privada em PEM, sem senha."
    elif cert is not None and chave.public_key().public_numbers() != cert.public_key().public_numbers():
        erros["apple_chave_privada"] = "Esta chave não é a do certificado informado."
    if (_certificado(wwdr_pem) if wwdr_pem else None) is None:
        erros["apple_wwdr"] = "Cole o certificado intermediário WWDR da Apple em PEM."
    if erros:
        return erros
    with transaction.atomic():
        cfg = CarteiraDigital.objects.select_for_update().get_or_create(pk=1)[0]
        antes = {"pass_type_id": cfg.apple_pass_type_id, "team_id": cfg.apple_team_id}
        cfg.apple_pass_type_id, cfg.apple_team_id = pass_type, team
        cfg.apple_certificado, cfg.apple_chave_privada, cfg.apple_wwdr = cert_pem, chave_pem, wwdr_pem
        cfg.save()
        auditar(usuario, "carteira.apple", "carteira", 1, antes=antes,
                depois={"pass_type_id": pass_type, "team_id": team, "chave_trocada": bool(post.get("apple_chave_privada"))})
    return {}


def remover(lado, usuario):
    with transaction.atomic():
        cfg = CarteiraDigital.objects.select_for_update().get_or_create(pk=1)[0]
        for campo in GOOGLE if lado == "google" else APPLE:
            setattr(cfg, campo, "")
        cfg.save()
        auditar(usuario, f"carteira.{lado}.remover", "carteira", 1)

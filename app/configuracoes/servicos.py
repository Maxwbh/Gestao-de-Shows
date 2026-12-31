"""Dados da produtora (S01, HU-003), com busca pelo CNPJ e pelo CEP.

A instalação tem uma única produtora (linha id = 1). As buscas só preenchem o
formulário; nada é salvo até "Salvar", e salvar nunca depende dos serviços.
"""
import re

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator, validate_email
from django.db import transaction

from cadastros.servicos import UFS
from comum import cep as busca_cep
from comum import cnpj as busca_cnpj
from privacidade.models import RegistroAuditoria

from .models import Produtora

CAMPOS = ["razao_social", "nome_fantasia", "cnpj", "inscricao_municipal", "email_contato", "telefone", "cep",
          "logradouro", "numero", "complemento", "bairro", "cidade", "uf", "site", "cor_destaque"]


def atual():
    return Produtora.objects.filter(pk=1).first()


def dados_de(produtora):
    dados = {c: str(getattr(produtora, c, "") or "") for c in CAMPOS}
    if produtora:
        dados["cnpj"] = busca_cnpj.formatar(produtora.cnpj)
    return dados


def ler(post):
    dados = {c: (post.get(c) or "").strip() for c in CAMPOS}
    dados["uf"] = dados["uf"].upper()
    dados["email_contato"] = dados["email_contato"].lower()
    return dados


def _cep(valor):
    d = busca_cep.digitos(valor)
    return f"{d[:5]}-{d[5:]}" if d else None


def validar(dados):
    erros = {}
    for campo, texto in (("razao_social", "Informe a razão social"), ("nome_fantasia", "Informe o nome fantasia"),
                         ("logradouro", "Informe o endereço"), ("cidade", "Informe a cidade")):
        if not dados[campo]:
            erros[campo] = texto
    if not busca_cnpj.valido(dados["cnpj"]):
        erros["cnpj"] = "CNPJ inválido: confira os 14 caracteres e os 2 dígitos finais"
    try:
        validate_email(dados["email_contato"])
    except ValidationError:
        erros["email_contato"] = "Informe um e-mail válido"
    if not _cep(dados["cep"]):
        erros["cep"] = "Informe o CEP com 8 dígitos, ex.: 35700-000"
    if dados["uf"] not in UFS:
        erros["uf"] = "Escolha a UF"
    if dados["site"]:
        try:
            URLValidator(schemes=["http", "https"])(dados["site"])
        except ValidationError:
            erros["site"] = "Informe o endereço completo, ex.: https://expressar.com.br"
    if dados["cor_destaque"] and not re.fullmatch(r"#[0-9A-Fa-f]{6}", dados["cor_destaque"]):
        erros["cor_destaque"] = "Use o formato #RRGGBB"
    return erros


def preencher_pelo_cnpj(dados):
    """Razão social e endereço da Receita; nome fantasia, telefone e e-mail só se vazios.

    Devolve (dados, erro do CNPJ ou "", avisos).
    """
    if not busca_cnpj.valido(dados["cnpj"]):
        return dados, "CNPJ inválido: confira os 14 caracteres e os 2 dígitos finais", []
    try:
        r = busca_cnpj.buscar(dados["cnpj"])
    except busca_cnpj.CnpjNaoEncontrado:
        return dados, "CNPJ não encontrado na Receita. Confira o número ou preencha à mão", []
    except busca_cnpj.CnpjIndisponivel:
        return dados, "", ["A busca do CNPJ está indisponível agora. Preencha os dados à mão."]
    novos = {"cnpj": busca_cnpj.formatar(r.cnpj), "razao_social": r.razao_social or dados["razao_social"]}
    for campo in ("nome_fantasia", "telefone", "email_contato"):
        valor = r.email if campo == "email_contato" else getattr(r, campo)
        if not dados[campo] and valor:
            novos[campo] = valor
    if r.cep:
        novos |= {"cep": _cep(r.cep), "logradouro": r.logradouro, "numero": r.numero, "complemento": r.complemento,
                  "bairro": r.bairro, "cidade": r.cidade, "uf": r.uf}
    avisos = ["Dados preenchidos pelo CNPJ (Receita Federal, via BrasilAPI). Confira antes de salvar."]
    if r.situacao and r.situacao != "ATIVA":
        avisos.append(f"Situação cadastral na Receita: {r.situacao}. Confira com a contabilidade.")
    return dados | novos, "", avisos


def preencher_pelo_cep(dados):
    try:
        e = busca_cep.buscar(dados["cep"])
    except busca_cep.CepNaoEncontrado:
        return dados, "CEP não encontrado. Confira o número ou preencha o endereço à mão", ""
    except busca_cep.CepIndisponivel:
        return dados, "", "A busca do CEP está indisponível agora. Preencha o endereço à mão."
    dados = dados | {"cep": _cep(e.cep), "logradouro": e.logradouro or dados["logradouro"],
                     "bairro": e.bairro or dados["bairro"], "cidade": e.cidade or dados["cidade"],
                     "uf": e.uf or dados["uf"]}
    return dados, "", f"Endereço preenchido pelo CEP ({e.fonte}). Confira e informe o número."


def _foto(p):
    return {c: str(getattr(p, c)) for c in CAMPOS}


@transaction.atomic
def salvar(dados, usuario):
    """Grava a linha única e registra na auditoria (HU-113). Chame ``validar`` antes."""
    produtora = atual()
    antes = _foto(produtora) if produtora else None
    produtora = produtora or Produtora(pk=1)
    for c in CAMPOS:
        setattr(produtora, c, dados[c])
    produtora.cnpj = busca_cnpj.normalizar(dados["cnpj"])
    produtora.cep = _cep(dados["cep"])
    produtora.cor_destaque = dados["cor_destaque"].upper()
    produtora.save()
    RegistroAuditoria.objects.create(usuario=usuario, acao="produtora.alterar" if antes else "produtora.criar",
                                     objeto_tipo="produtora", objeto_id="1", antes=antes, depois=_foto(produtora))
    return produtora


def link_whatsapp(telefone, texto=""):
    """Link wa.me para o Telefone/WhatsApp da produtora (HU-116), ou "" se o número não serve.

    Aceita o número com DDD (10 ou 11 dígitos, recebe o 55) ou já com o 55 (12 ou 13 dígitos).
    """
    from urllib.parse import quote

    digitos = "".join(c for c in telefone or "" if c.isdecimal()).lstrip("0")
    if len(digitos) in (10, 11):
        digitos = "55" + digitos
    if not (len(digitos) in (12, 13) and digitos.startswith("55")):
        return ""
    return f"https://wa.me/{digitos}" + (f"?text={quote(texto)}" if texto else "")

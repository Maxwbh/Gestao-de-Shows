"""Conta de recebimento e meios de pagamento (S02, HU-007).

Banco único pela Cobranca-API, caminho On. As credenciais do banco (client ID,
client secret, certificado) vão uma única vez para a Cobranca-API
(``POST /credenciais``) e voltam como um token ``bapi_``: só o token e os
metadados do certificado ficam aqui. "Testar conexão" cria um Pix de R$ 0,01
e o cancela em seguida.
"""
import base64
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone

from pagamentos import cobranca_api
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi, novo_txid
from privacidade.models import RegistroAuditoria

from .models import ContaRecebimento

BANCOS = ContaRecebimento.Banco.choices
AMBIENTES = ContaRecebimento.Ambiente.choices
CONTA = ["banco", "agencia", "conta", "convenio", "carteira", "chave_pix", "ambiente"]
MEIOS = ["kits_pix", "kits_cartao", "kits_pix_automatico", "ingressos_pix", "ingressos_cartao"]
CARTAO = ["cartao_parcelas_max", "cartao_sem_juros_ate", "cartao_taxa_base", "cartao_adicional_por_parcela",
          "cartao_tarifa_por_venda"]
CAMPOS = CONTA + MEIOS + CARTAO + ["cartao_repassar_tarifa", "pix_automatico_parcelas_max"]
CREDENCIAIS = ["client_id", "client_secret", "pfx_senha"]
EXEMPLO = Decimal("80.00")  # Inteira do exemplo da tela (HU-007)
AVISO_CERTIFICADO_DIAS = 30


def atual():
    return ContaRecebimento.objects.filter(pk=1).first()


def _decimal_br(valor):
    return f"{valor}".replace(".", ",")


def dados_de(conta):
    conta = conta or ContaRecebimento()
    dados = {c: getattr(conta, c) for c in CAMPOS}
    for c in ("cartao_taxa_base", "cartao_adicional_por_parcela", "cartao_tarifa_por_venda"):
        dados[c] = _decimal_br(Decimal(str(dados[c])).quantize(Decimal("0.01")))
    for c in ("cartao_parcelas_max", "cartao_sem_juros_ate", "pix_automatico_parcelas_max"):
        dados[c] = str(dados[c])
    return dados | {c: "" for c in CREDENCIAIS} | {"certificado_tipo": "pem"}


def ler(post, arquivos):
    dados = {c: (post.get(c) or "").strip() for c in CONTA + CARTAO + CREDENCIAIS + ["pix_automatico_parcelas_max"]}
    dados |= {c: post.get(c) == "on" for c in MEIOS + ["cartao_repassar_tarifa"]}
    dados["certificado_tipo"] = "pfx" if post.get("certificado_tipo") == "pfx" else "pem"
    dados["arquivos"] = {n: arquivos.get(n) for n in ("crt", "key", "pfx") if arquivos.get(n)}
    return dados


def _numero(texto):
    try:
        valor = Decimal(texto.replace(".", "").replace(",", ".") if "," in texto else texto)
    except (InvalidOperation, AttributeError):
        return None
    return valor if valor.is_finite() and abs(valor) < 10**8 else None


def _inteiro(texto):
    return int(texto) if str(texto).isdecimal() else None


# --- Cartão: acréscimo para a produtora receber o valor cheio (HU-007) ---


@dataclass
class Parcela:
    n: int
    taxa: Decimal
    total: Decimal
    parcela: Decimal
    ultima: Decimal
    acrescimo: Decimal


def calcular(valor, n, taxa_base, adicional, tarifa, repassar):
    """taxa(N) = base + adicional × N; total = (pedido + tarifa) ÷ (1 − taxa); parcela com ajuste na última."""
    taxa = taxa_base + adicional * n
    if taxa >= 100:
        return None
    centavo = Decimal("0.01")
    total = ((valor + (tarifa if repassar else 0)) / (1 - taxa / 100)).quantize(centavo, ROUND_HALF_UP)
    parcela = (total / n).quantize(centavo, ROUND_HALF_UP)
    ultima = total - parcela * (n - 1)
    return Parcela(n, taxa, total, parcela, ultima, ((total / valor - 1) * 100).quantize(centavo, ROUND_HALF_UP))


def grade(dados):
    """Linhas da tela: 1x ao máximo com "sem juros" ou o cálculo com acréscimo, e "—" acima do máximo."""
    maximo, sem_juros = _inteiro(dados["cartao_parcelas_max"]), _inteiro(dados["cartao_sem_juros_ate"])
    numeros = [_numero(dados[c]) for c in ("cartao_taxa_base", "cartao_adicional_por_parcela", "cartao_tarifa_por_venda")]
    if maximo is None or sem_juros is None or None in numeros:
        return [], []
    situacoes = [(n, "sem juros" if n <= sem_juros else "com acréscimo" if n <= maximo else "—") for n in range(1, 13)]
    linhas = [calcular(EXEMPLO, n, *numeros, dados["cartao_repassar_tarifa"]) for n in range(sem_juros + 1, maximo + 1)]
    return situacoes, [linha for linha in linhas if linha]


# --- Validação ---


def _credenciais(dados):
    """Monta o dicionário que vai para a Cobranca-API, ou None se nada foi informado."""
    arq = dados["arquivos"]
    informou = dados["client_id"] or dados["client_secret"] or arq or dados["pfx_senha"]
    if not informou:
        return None
    credenciais = {"client_id": dados["client_id"], "client_secret": dados["client_secret"]}
    if dados["certificado_tipo"] == "pfx":
        if "pfx" in arq:
            credenciais |= {"pfx_base64": base64.b64encode(arq["pfx"].read()).decode(), "pfx_password": dados["pfx_senha"]}
    elif "crt" in arq and "key" in arq:
        credenciais |= {"cert_pem": arq["crt"].read().decode("utf-8", "replace"),
                        "key_pem": arq["key"].read().decode("utf-8", "replace")}
    return credenciais


def validar(dados, conta):
    erros = {}
    for campo, texto in (("agencia", "Informe a agência"), ("conta", "Informe a conta com o dígito"),
                         ("convenio", "Informe o convênio (código de cobrança do banco)"),
                         ("chave_pix", "Informe a chave Pix do recebedor")):
        if not dados[campo]:
            erros[campo] = texto
    if dados["banco"] not in dict(BANCOS):
        erros["banco"] = "Escolha o banco"
    if dados["ambiente"] not in dict(AMBIENTES):
        erros["ambiente"] = "Escolha o ambiente"

    arq = dados["arquivos"]
    informou = dados["client_id"] or dados["client_secret"] or arq or dados["pfx_senha"]
    tem_token = bool(conta and conta.token_cobranca_api)
    if informou or not tem_token:
        if not dados["client_id"]:
            erros["client_id"] = "Informe o client ID"
        if not dados["client_secret"]:
            erros["client_secret"] = "Informe o client secret"
        if dados["certificado_tipo"] == "pfx":
            if "pfx" not in arq:
                erros["certificado"] = "Envie o arquivo .pfx"
            elif not dados["pfx_senha"]:
                erros["certificado"] = "Informe a senha do .pfx"
        elif not ("crt" in arq and "key" in arq):
            erros["certificado"] = "Envie os dois arquivos: .crt e .key"

    if dados["banco"] != ContaRecebimento.Banco.C6 and (dados["kits_cartao"] or dados["ingressos_cartao"]):
        erros["meios"] = "Cartão só disponível no C6: desligue o cartão ou escolha o C6"
    if dados["banco"] != ContaRecebimento.Banco.C6 and dados["kits_pix_automatico"]:
        erros["pix_automatico"] = "Pix Automático só disponível no C6: desligue o Pix Automático ou escolha o C6"
    if dados["kits_pix_automatico"] and _inteiro(dados["pix_automatico_parcelas_max"]) not in range(2, 7):
        erros["pix_automatico_parcelas_max"] = "Escolha de 2 a 6 parcelas"
    if not (dados["kits_pix"] or dados["kits_cartao"]):
        erros["meios_kits"] = "Ative ao menos um meio para a venda de kits"
    if not (dados["ingressos_pix"] or dados["ingressos_cartao"]):
        erros["meios_ingressos"] = "Ative ao menos um meio para a venda de ingressos"

    maximo, sem_juros = _inteiro(dados["cartao_parcelas_max"]), _inteiro(dados["cartao_sem_juros_ate"])
    if maximo is None or not 1 <= maximo <= 12:
        erros["cartao_parcelas_max"] = "Escolha de 1 a 12 parcelas"
    elif sem_juros is None or sem_juros > maximo:
        erros["cartao_sem_juros_ate"] = "O \"sem juros até\" não pode passar do máximo de parcelas"
    taxas = {c: _numero(dados[c]) for c in ("cartao_taxa_base", "cartao_adicional_por_parcela", "cartao_tarifa_por_venda")}
    for campo, valor in taxas.items():
        if valor is None or not 0 <= valor <= 100:
            erros[campo] = "Use um número de 0 a 100, com vírgula para os decimais"
    if (maximo and "cartao_taxa_base" not in erros and "cartao_adicional_por_parcela" not in erros
            and taxas["cartao_taxa_base"] + taxas["cartao_adicional_por_parcela"] * maximo >= 100):
        erros["cartao_adicional_por_parcela"] = f"A taxa de {maximo}x passa de 100%: confira as taxas do contrato"
    return erros


# --- Gravação ---


def _foto(conta):
    return {c: str(getattr(conta, c)) for c in CAMPOS + ["situacao"]}


def _data(texto):
    try:
        return date.fromisoformat(str(texto)[:10])
    except ValueError:
        return None


@transaction.atomic
def salvar(dados, usuario):
    """Envia as credenciais novas (se houver), grava a linha única e registra na auditoria.

    Chame ``validar`` antes. Levanta ``RecusaDaApi``/``FalhaTemporaria``/``RuntimeError``
    se a Cobranca-API recusar as credenciais: nada é gravado.
    """
    conta = atual()
    antes = _foto(conta) if conta else None
    conta = conta or ContaRecebimento(pk=1)
    mudou_conexao = antes is None or any(str(dados[c]) != antes[c] for c in CONTA)
    credenciais = _credenciais(dados)
    if credenciais:
        r = cobranca_api.registrar_credenciais(dados["banco"], credenciais)
        cert = r["certificado"]
        conta.token_cobranca_api = r["token"]
        conta.certificado_cn = (cert.get("titular") or "")[:160]
        conta.certificado_cnpj = (cert.get("cnpj") or "")[:14]
        conta.certificado_valido_ate = _data(cert.get("valido_ate") or "")
        mudou_conexao = True
        RegistroAuditoria.objects.create(usuario=usuario, acao="conta_recebimento.credenciais",
                                         objeto_tipo="conta_recebimento", objeto_id="1",
                                         depois={"banco": dados["banco"], "certificado": conta.certificado_cn})
    for c in CONTA + MEIOS + ["cartao_repassar_tarifa"]:
        setattr(conta, c, dados[c])
    conta.cartao_parcelas_max = int(dados["cartao_parcelas_max"])
    if _inteiro(dados["pix_automatico_parcelas_max"]) in range(2, 7):
        conta.pix_automatico_parcelas_max = int(dados["pix_automatico_parcelas_max"])
    conta.cartao_sem_juros_ate = int(dados["cartao_sem_juros_ate"])
    for c in ("cartao_taxa_base", "cartao_adicional_por_parcela", "cartao_tarifa_por_venda"):
        setattr(conta, c, _numero(dados[c]))
    conta.kits_boleto = conta.ingressos_boleto = False  # boleto: Release 2 (HU-057)
    if not conta.token_cobranca_api:
        conta.situacao = ContaRecebimento.Situacao.NAO_CONFIGURADA
    elif mudou_conexao:
        conta.situacao, conta.testado_em, conta.ultimo_erro = ContaRecebimento.Situacao.NAO_TESTADA, None, ""
    conta.save()
    RegistroAuditoria.objects.create(usuario=usuario, acao="conta_recebimento.alterar" if antes else "conta_recebimento.criar",
                                     objeto_tipo="conta_recebimento", objeto_id="1", antes=antes, depois=_foto(conta))
    return conta


def testar(usuario, agora=None):
    """Pix de teste de R$ 0,01 criado e cancelado. Devolve (conta, erro ou "")."""
    agora = agora or timezone.now()
    conta = atual()
    if conta is None or not conta.token_cobranca_api:
        return conta, "Salve a conta com as credenciais antes de testar"
    erro = ""
    if conta.certificado_valido_ate and conta.certificado_valido_ate < timezone.localdate(agora):
        erro = f"Certificado vencido em {conta.certificado_valido_ate:%d/%m/%Y}: envie um certificado novo"
    else:
        try:
            api = cobranca_api.obter_api()
            txid = novo_txid()
            api.criar_pix(txid=txid, valor=Decimal("0.01"), expira_em=agora + timedelta(minutes=5))
            api.cancelar(txid)
        except RecusaDaApi as e:
            erro = f"O banco recusou o teste: {e}"
        except (FalhaTemporaria, RuntimeError) as e:
            erro = f"Não foi possível falar com o banco: {e}"
    antes = conta.situacao
    if erro:
        conta.situacao, conta.ultimo_erro = ContaRecebimento.Situacao.COM_ERRO, erro[:500]
    else:
        conta.situacao, conta.ultimo_erro = ContaRecebimento.Situacao.CONECTADA, ""
    conta.testado_em = agora
    conta.save(update_fields=["situacao", "ultimo_erro", "testado_em"])
    RegistroAuditoria.objects.create(usuario=usuario, acao="conta_recebimento.testar", objeto_tipo="conta_recebimento",
                                     objeto_id="1", antes={"situacao": antes},
                                     depois={"situacao": conta.situacao, "erro": conta.ultimo_erro})
    return conta, erro


REPETIR_TESTE_DIAS = 30


def orientacao(conta, hoje=None):
    """O que fazer agora, a partir da situação e do último erro (plano de UX, B6)."""
    if not conta or conta.situacao == ContaRecebimento.Situacao.NAO_CONFIGURADA:
        return "Preencha o banco, a conta e as credenciais, salve e depois teste a conexão."
    if conta.situacao == ContaRecebimento.Situacao.NAO_TESTADA:
        return "Dados novos ou alterados: clique em Testar conexão."
    erro = (conta.ultimo_erro or "").lower()
    if conta.situacao == ContaRecebimento.Situacao.COM_ERRO:
        if "certificado" in erro:
            return "Envie o certificado novo em Credenciais, salve e teste de novo."
        if "recusou" in erro:
            return "Confira client ID, client secret, certificado e ambiente com o banco, salve e teste de novo."
        return "O banco não respondeu. Tente o teste de novo em alguns minutos."
    hoje = hoje or timezone.localdate()
    if conta.testado_em and (hoje - timezone.localdate(conta.testado_em)).days > REPETIR_TESTE_DIAS:
        return f"O último teste tem mais de {REPETIR_TESTE_DIAS} dias: repita antes de abrir uma venda."
    return ""


def certificado(conta, hoje=None):
    """Linha do certificado e se ele pede atenção (vence em até 30 dias ou já venceu)."""
    if not conta or not conta.certificado_valido_ate:
        return "", False
    hoje = hoje or timezone.localdate()
    dias = (conta.certificado_valido_ate - hoje).days
    data = f"{conta.certificado_valido_ate:%d/%m/%Y}"
    if dias < 0:
        return f"Certificado vencido em {data}", True
    return f"Certificado válido até {data} ({dias} dia{'s' if dias != 1 else ''})", dias <= AVISO_CERTIFICADO_DIAS


# --- Página do evento (HU-042): meios e parcelamento vêm deste cadastro ---


def texto_parcelamento(maximo):
    """Só o maior número de parcelas, sem dizer com ou sem juros (usuário, 15/12/2026)."""
    return f"em até {maximo}x" if maximo > 1 else "à vista"


def pagamento_da_venda(conta, venda="ingressos"):
    """Meios ativos para a venda (kits ou ingressos) e o parcelamento do cartão, para mostrar ao comprador."""
    if conta is None:
        return None
    meios = [nome for campo, nome in (("pix", "Pix"), ("pix_automatico", f"Pix Automático em até {conta.pix_automatico_parcelas_max}x"),
                                      ("cartao", "Cartão de crédito"), ("boleto", "Boleto"))
             if getattr(conta, f"{venda}_{campo}", False) and (campo != "pix_automatico" or conta.banco == "c6")]
    cartao = getattr(conta, f"{venda}_cartao")
    return {
        "meios": meios,
        "parcelamento": texto_parcelamento(conta.cartao_parcelas_max) if cartao else "",
    }


def resumos(conta):
    """Uma linha por seção recolhida da conta conectada (MS-UX03): o que está salvo, sem abrir a seção."""
    if not conta:
        return {}

    def meios(prefixo, nomes):
        ligados = [rotulo for campo, rotulo in nomes if getattr(conta, f"{prefixo}_{campo}")]
        return ", ".join(ligados) or "nenhum"

    kits = meios("kits", [("pix", "Pix"), ("cartao", "cartão"), ("pix_automatico", "Pix Automático")])
    ingressos = meios("ingressos", [("pix", "Pix"), ("cartao", "cartão")])
    sem_juros = f"sem juros até {conta.cartao_sem_juros_ate}x" if conta.cartao_sem_juros_ate else "todas com acréscimo"
    return {
        "banco": f"{conta.get_banco_display()} · agência {conta.agencia} · conta {conta.conta}",
        "credenciais": f"Token guardado · {conta.get_ambiente_display()}" if conta.token_cobranca_api else "Não enviadas",
        "meios": f"Kits: {kits} · Ingressos: {ingressos}",
        "cartao": f"Até {conta.cartao_parcelas_max}x · {sem_juros}",
    }

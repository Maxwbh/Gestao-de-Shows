"""Cadastro de locais da administração (HU-020, regras gerais da HU-177).

O evento só escolhe o local e informa a sua capacidade nele (``EventoLocal``);
endereço, fuso e capacidade máxima ficam aqui, digitados uma vez.
"""
import re
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.db.models import Count, Max, Q

from comum import cep as busca_cep
from comum.models import normalizar
from privacidade.models import RegistroAuditoria

from .models import Local

FUSOS = [
    ("America/Sao_Paulo", "Brasília (UTC−03)"),
    ("America/Manaus", "Manaus (UTC−04)"),
    ("America/Rio_Branco", "Rio Branco (UTC−05)"),
    ("America/Noronha", "Fernando de Noronha (UTC−02)"),
]
UFS = ("AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO").split()
CAMPOS = ["nome", "cep", "logradouro", "numero", "complemento", "bairro", "cidade", "uf", "fuso_horario",
          "capacidade_maxima", "estacionamento", "observacoes"]
MARCAS = ["tem_rampa", "tem_banheiro_adaptado"]
# Coordenadas vêm da busca do CEP e valem só para o CEP buscado (campos ocultos).
COORDENADAS = ["latitude", "longitude", "cep_coordenadas"]


def dados_de(local=None):
    """Valores do formulário a partir do local (ou em branco para um novo)."""
    dados = {c: str(getattr(local, c, "") or "") for c in CAMPOS}
    dados.update({m: bool(getattr(local, m, False)) for m in MARCAS})
    dados.update(latitude=str(getattr(local, "latitude", "") or ""), longitude=str(getattr(local, "longitude", "") or ""),
                 cep_coordenadas=str(getattr(local, "cep", "") or ""))
    if not local:
        dados["fuso_horario"] = "America/Sao_Paulo"
    return dados


def ler(post):
    dados = {c: (post.get(c) or "").strip() for c in CAMPOS}
    dados["uf"] = dados["uf"].upper()
    dados.update({m: post.get(m) == "on" for m in MARCAS})
    dados.update({c: (post.get(c) or "").strip() for c in COORDENADAS})
    return dados


def preencher_pelo_cep(dados):
    """Preenche endereço, bairro, cidade, UF e fuso pelo CEP (HU-020).

    Número e complemento ficam como estão. Devolve (dados, erro do CEP ou "", aviso).
    """
    try:
        e = busca_cep.buscar(dados["cep"])
    except busca_cep.CepNaoEncontrado:
        return dados, "CEP não encontrado. Confira o número", ""
    except busca_cep.CepIndisponivel:
        return dados, "", "A busca do CEP está indisponível agora. Preencha o endereço abaixo; o CEP fica como digitado."
    dados = dados | {"cep": _cep(e.cep), "logradouro": e.logradouro or dados["logradouro"],
                     "bairro": e.bairro or dados["bairro"], "cidade": e.cidade or dados["cidade"],
                     "uf": e.uf or dados["uf"], "fuso_horario": e.fuso_horario or dados["fuso_horario"],
                     "latitude": e.latitude, "longitude": e.longitude, "cep_coordenadas": _cep(e.cep)}
    if not e.logradouro:
        return dados, "", f"Cidade preenchida. Este CEP é da cidade toda: informe o endereço e o número. Fonte: {e.fonte}."
    return dados, "", f"Endereço preenchido. Confira os dados e informe o número. Fonte: {e.fonte}."


def _coordenada(valor):
    try:
        return Decimal(valor).quantize(Decimal("0.000001")) if valor else None
    except InvalidOperation:
        return None


def _cep(valor):
    digitos = re.sub(r"\D", "", valor)
    return f"{digitos[:5]}-{digitos[5:]}" if len(digitos) == 8 else None


def capacidade_em_uso(local):
    """Maior capacidade que um evento usa neste local (0 se nenhum)."""
    if not (local and local.pk):
        return 0
    return local.eventos.aggregate(m=Max("capacidade"))["m"] or 0


def validar(dados, local=None):
    """Erros por campo; vazio = pode salvar. Mensagem junto ao campo (HU-177)."""
    erros = {}
    if not dados["nome"]:
        erros["nome"] = "Informe o nome do local"
    else:
        iguais = Local.objects.filter(nome_normalizado=normalizar(dados["nome"]))
        if local and local.pk:
            iguais = iguais.exclude(pk=local.pk)
        if iguais.exists():
            erros["nome"] = "Já existe um local com este nome"
    if not _cep(dados["cep"]):
        erros["cep"] = "Informe o CEP com 8 dígitos, ex.: 35701-242"
    if not dados["logradouro"]:
        erros["logradouro"] = "Informe o endereço"
    if not dados["cidade"]:
        erros["cidade"] = "Informe a cidade"
    if dados["uf"] not in UFS:
        erros["uf"] = "Escolha a UF"
    if dados["fuso_horario"] not in dict(FUSOS):
        erros["fuso_horario"] = "Escolha o fuso horário"
    try:
        cap = int(dados["capacidade_maxima"])
    except ValueError:
        cap = 0
    if cap > 1_000_000:
        erros["capacidade_maxima"] = "Use até 1.000.000 lugares"
    elif cap <= 0:
        erros["capacidade_maxima"] = "Informe a capacidade máxima em lugares (número inteiro positivo)"
    elif cap < capacidade_em_uso(local):
        maior = local.eventos.select_related("evento").order_by("-capacidade").first()
        erros["capacidade_maxima"] = (f"O evento “{maior.evento.nome}” usa {maior.capacidade} lugares neste local; "
                                      "reduza a capacidade do evento antes")
    return erros


def _foto(local):
    return {c: str(getattr(local, c)) for c in CAMPOS + MARCAS} | {"ativo": local.ativo}


def _auditar(usuario, acao, local, antes=None, depois=None):
    RegistroAuditoria.objects.create(usuario=usuario, acao=f"local.{acao}", objeto_tipo="local",
                                     objeto_id=str(local.pk), antes=antes, depois=depois)


@transaction.atomic
def salvar(dados, usuario, local=None):
    """Cria ou altera; chame ``validar`` antes. Registra na auditoria (HU-113)."""
    antes = _foto(local) if local else None
    local = local or Local()
    for c in CAMPOS:
        if c != "capacidade_maxima":
            setattr(local, c, dados[c])
    local.cep = _cep(dados["cep"])
    local.capacidade_maxima = int(dados["capacidade_maxima"])
    for m in MARCAS:
        setattr(local, m, dados[m])
    mesmo_cep = _cep(dados.get("cep_coordenadas", "")) == local.cep
    local.latitude = _coordenada(dados.get("latitude")) if mesmo_cep else None
    local.longitude = _coordenada(dados.get("longitude")) if mesmo_cep else None
    local.save()
    _auditar(usuario, "alterar" if antes else "criar", local, antes, _foto(local))
    return local


SENSIVEIS = ["cep", "logradouro", "numero", "bairro", "cidade", "uf", "fuso_horario"]


def sessoes_futuras(local):
    from django.utils import timezone

    from eventos.models import Sessao

    return list(Sessao.objects.filter(evento_local__local=local, inicio__gte=timezone.now())
                .select_related("evento_local__evento").order_by("inicio")[:50])


def mudancas_sensiveis(local, dados):
    """Campos de endereço e fuso que mudam e afetam sessões já marcadas (plano de UX, B2)."""
    atual = dados_de(local)
    return [c for c in SENSIVEIS if (dados.get(c) or "").strip() != (atual.get(c) or "").strip()]


def vinculos(local):
    """Eventos que usam o local, para a confirmação de inativar (HU-177)."""
    return [el.evento.nome for el in local.eventos.select_related("evento").order_by("evento__nome")]


@transaction.atomic
def mudar_situacao(local, ativo, usuario):
    """Inativar tira o local das novas escolhas; os eventos continuam com ele.

    Reativar revalida as regras atuais (HU-177). Devolve os erros, se houver.
    """
    if ativo:
        erros = validar(dados_de(local), local)
        if erros:
            return erros
    local.ativo = ativo
    local.save(update_fields=["ativo", "atualizado_em"])
    _auditar(usuario, "reativar" if ativo else "inativar", local, {"ativo": not ativo}, {"ativo": ativo})
    return {}


@transaction.atomic
def excluir(local, usuario):
    """Só exclui local sem evento; em uso, só inativa (HU-177)."""
    if local.eventos.exists():
        return False
    _auditar(usuario, "excluir", local, _foto(local))
    local.delete()
    return True


def listar(q="", situacao="ativos"):
    locais = Local.objects.annotate(n_eventos=Count("eventos__evento", distinct=True))
    if situacao == "ativos":
        locais = locais.filter(ativo=True)
    elif situacao == "inativos":
        locais = locais.filter(ativo=False)
    for termo in q.split():
        locais = locais.filter(Q(nome_normalizado__contains=normalizar(termo)) | Q(cidade__icontains=termo))
    return locais.order_by("nome_normalizado")

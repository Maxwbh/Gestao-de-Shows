"""Duplicar evento (HU-014) e modelos de evento (HU-013). Funciona sem JavaScript."""
from django.contrib import messages
from django.db import IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from contas.permissoes import eventos_visiveis, exige

from . import copia, publicacao, servicos
from .models import Evento, ModeloEvento
from .views import _evento

NAO_VAI = "Sessões e datas, períodos de venda, vendas, participantes, cupons, cortesias, kits e portaria não são copiados."


def _modelos(usuario):
    """Modelos de eventos que o membro vê; o de evento apagado fica para todos (HU-005)."""
    return ModeloEvento.objects.filter(Q(evento_origem__isnull=True) | Q(evento_origem__in=eventos_visiveis(usuario, Evento.objects.all())))


def _nome(request, padrao, maximo=160):
    nome = request.POST.get("nome", padrao).strip()
    erro = servicos.validar_basico(nome).get("nome", "") if maximo == 160 else (
        "Informe o nome do modelo" if not nome else ("Use até 120 caracteres" if len(nome) > maximo else ""))
    return nome, erro


@exige("eventos")
def duplicar(request, pk):
    """HU-014: nova edição em rascunho com as configurações; datas em branco."""
    evento = _evento(request, pk)
    nome, erro = (f"{evento.nome} (cópia)", "")
    if request.method == "POST":
        nome, erro = _nome(request, nome)
        if not erro:
            novo = copia.duplicar(evento, request.user, nome)
            publicacao.auditar(request.user, "evento.duplicar", novo, depois={"origem": evento.pk, "nome": novo.nome})
            messages.success(request, f"“{novo.nome}” criado em rascunho a partir de “{evento.nome}”. "
                                      "Agora cadastre as sessões: as datas ficaram em branco.")
            return redirect("eventos:data_e_local", pk=novo.pk)
    return render(request, "eventos/copia.html", {
        "titulo": "Duplicar evento", "evento": evento, "nome": nome, "erro": erro, "rotulo": "Nome da nova edição",
        "vai": copia.resumo(copia.fotografar(evento)), "nao_vai": NAO_VAI, "botao": "Duplicar evento",
        "texto": "A nova edição nasce em rascunho, com as configurações deste evento.", "menu": "eventos",
    })


@exige("eventos")
def salvar_modelo(request, pk):
    """HU-013: guarda as configurações do evento como modelo para os próximos."""
    evento = _evento(request, pk)
    nome, erro = (evento.nome, "")
    if request.method == "POST":
        nome, erro = _nome(request, nome, 120)
        if not erro and ModeloEvento.objects.filter(nome__iexact=nome).exists():
            erro = "Já existe um modelo com este nome"
        if not erro:
            try:
                modelo = ModeloEvento.objects.create(nome=nome, dados=copia.fotografar(evento, pasta_imagens="modelos"),
                                                     evento_origem=evento, criado_por=request.user)
            except IntegrityError:
                erro = "Já existe um modelo com este nome"
            else:
                publicacao.auditar(request.user, "evento.salvar_modelo", evento, depois={"modelo": modelo.pk, "nome": nome})
                messages.success(request, f"Modelo “{nome}” salvo. Use em Meus eventos › Criar a partir de modelo.")
                return redirect("eventos:modelos")
    return render(request, "eventos/copia.html", {
        "titulo": "Salvar como modelo", "evento": evento, "nome": nome, "erro": erro, "rotulo": "Nome do modelo",
        "vai": copia.resumo(copia.fotografar(evento)), "nao_vai": NAO_VAI, "botao": "Salvar modelo",
        "texto": "O modelo guarda as configurações de hoje. Mudar o evento depois não muda o modelo.", "menu": "eventos",
    })


@exige("eventos")
def modelos(request):
    lista = list(_modelos(request.user).select_related("criado_por", "evento_origem"))
    for m in lista:
        m.resumo = copia.resumo(m.dados)
    return render(request, "eventos/modelos.html", {"modelos": lista, "menu": "eventos"})


@exige("eventos")
def usar_modelo(request, modelo):
    """HU-013: evento novo em rascunho com o que o modelo guarda; segue para a etapa 1 do assistente."""
    m = get_object_or_404(_modelos(request.user), pk=modelo)
    nome, erro = ("", "")
    if request.method == "POST":
        nome, erro = _nome(request, "")
        if not erro:
            novo = copia.criar(m.dados, nome, request.user)
            publicacao.auditar(request.user, "evento.criar_de_modelo", novo, depois={"modelo": m.pk, "nome": novo.nome})
            messages.success(request, f"“{novo.nome}” criado a partir do modelo “{m.nome}”. Revise e cadastre as sessões.")
            return redirect("eventos:basico", pk=novo.pk)
    return render(request, "eventos/copia.html", {
        "titulo": f"Criar evento do modelo “{m.nome}”", "nome": nome, "erro": erro, "rotulo": "Nome do evento",
        "vai": copia.resumo(m.dados), "nao_vai": NAO_VAI, "botao": "Criar evento",
        "texto": "O evento nasce em rascunho, com as configurações do modelo.", "menu": "eventos", "voltar_modelos": True,
    })


@exige("eventos")
@require_POST
def excluir_modelo(request, modelo):
    m = get_object_or_404(_modelos(request.user), pk=modelo)
    nome = m.nome
    m.delete()
    messages.success(request, f"Modelo “{nome}” excluído. Os eventos criados com ele não mudam.")
    return redirect("eventos:modelos")

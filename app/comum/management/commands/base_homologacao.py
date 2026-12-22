"""Base de teste da homologação: Expressar e Festival, com dados fictícios e datas a partir de hoje.

Uso (no servidor de homologação, com AMBIENTE=homologacao no .env):

    docker compose run --rm web python manage.py base_homologacao \\
        --admin ana@... --produtor paulo@... --financeiro fabiana@... --portaria eva@... --bilheteria caio@...

Cria um membro de cada perfil com senha aleatória (mostrada uma vez), a produtora e os locais fictícios,
os textos legais e o Festival publicado, com ingressos, cupom de lançamento e o kit da Expressar.
Não cria pedidos, cobranças nem a conta de recebimento: essas vêm do sandbox do banco (roteiro de homologação).
Não roda em produção.
"""
import secrets
from datetime import time, timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from cadastros.models import Local, TextoLegal, VersaoTextoLegal
from configuracoes.models import Produtora
from contas.models import AcessoEspetaculo, MembroEquipe, Perfil, Usuario
from contas.permissoes import OPERACIONAIS
from cupons import rapido
from eventos import imagens, publicacao
from eventos import servicos as ev
from eventos.models import Evento, JanelaVenda
from ingressos import servicos as ing
from kits import servicos as kits

from .dados_demo import cartaz

PERFIS = [("admin", Perfil.ADMINISTRADOR, "Administrador"), ("produtor", Perfil.PRODUTOR, "Produtor"),
          ("financeiro", Perfil.FINANCEIRO, "Financeiro"), ("portaria", Perfil.PORTARIA, "Portaria"),
          ("bilheteria", Perfil.BILHETERIA, "Bilheteria")]
DIAS_ATE_O_FESTIVAL = 45


def permitido():
    return settings.DEBUG or getattr(settings, "AMBIENTE", "") == "homologacao"


class Command(BaseCommand):
    help = "Base de teste da homologação (Expressar e Festival, dados fictícios). Não roda em produção."

    def add_arguments(self, parser):
        for chave, _, rotulo in PERFIS:
            parser.add_argument(f"--{chave}", required=True, metavar="EMAIL", help=f"E-mail do perfil {rotulo}")

    def handle(self, *args, **opcoes):
        if not permitido():
            raise CommandError("Só na homologação (AMBIENTE=homologacao no .env) ou em desenvolvimento.")
        emails = {}
        for chave, _, rotulo in PERFIS:
            email = opcoes[chave].strip().lower()
            try:
                validate_email(email)
            except ValidationError:
                raise CommandError(f"E-mail inválido para {rotulo}: {email}") from None
            emails[chave] = email
        if len(set(emails.values())) != len(emails):
            raise CommandError("Use um e-mail diferente para cada perfil.")
        if Evento.objects.exists():
            raise CommandError("O banco já tem eventos; use um banco vazio.")
        with transaction.atomic():
            senhas, admin = self.equipe(emails)
            festival = criar_base(admin)
            # Portaria e Bilheteria só atuam nos espetáculos vinculados (A1); os outros perfis, em todos.
            for chave in ("portaria", "bilheteria"):
                for m in MembroEquipe.objects.filter(usuario__email__iexact=emails[chave], perfis__overlap=list(OPERACIONAIS)):
                    for perfil in [p for p in m.perfis if Perfil(p) in OPERACIONAIS]:
                        AcessoEspetaculo.objects.get_or_create(membro=m, evento=festival, perfil=perfil)
        self.relatorio(emails, senhas, festival)

    def equipe(self, emails):
        senhas, admin = {}, None
        for chave, perfil, rotulo in PERFIS:
            usuario = Usuario.objects.filter(email__iexact=emails[chave]).first()
            if usuario is None:
                senhas[chave] = secrets.token_urlsafe(12)
                usuario = Usuario.objects.create_user(emails[chave], senhas[chave], nome=f"{rotulo} (homologação)",
                                                      email_confirmado_em=timezone.now())
            if not usuario.is_superuser:
                MembroEquipe.objects.update_or_create(usuario=usuario, defaults={"perfis": [perfil],
                                                                                 "situacao": MembroEquipe.Situacao.ATIVO})
            if chave == "admin":
                admin = usuario
        return senhas, admin

    def relatorio(self, emails, senhas, festival):
        out = self.stdout.write
        out(self.style.SUCCESS("Base de homologação criada (dados fictícios)."))
        out("\nEquipe (anote as senhas: não são mostradas de novo; troque no primeiro acesso):")
        for chave, _, rotulo in PERFIS:
            out(f"  {rotulo:<14} {emails[chave]:<40} {senhas.get(chave, '(já existia: senha mantida)')}")
        sessoes = ", ".join(timezone.localtime(s.inicio).strftime("%d/%m/%Y %H:%M") for s in publicacao._sessoes(festival))
        out(f"\nFestival: {settings.SITE_URL}{reverse('pagina_evento', args=[festival.slug])} · sessões {sessoes}")
        out("Ingresso oculto: código ALUNOS2026 · cupom de lançamento: EXPR10-K7P2 · kit: Kit Expressar")
        out("\nFalta: Conta de recebimento no sandbox e Testar conexão (caso B3). As vendas abrem depois disso.")


def criar_base(admin):
    """Produtora, locais, textos e o Festival publicado, com vendas de kits e ingressos marcadas para abrir."""
    agora = timezone.now()
    Produtora.objects.update_or_create(pk=1, defaults=dict(
        razao_social="Escola de Dança Expressar Ltda. (fictícia)", nome_fantasia="Expressar Sete Lagoas",
        cnpj="12345678000195", email_contato="contato@expressar.test", telefone="(31) 3771-0000",
        cep="35700-000", logradouro="Rua das Acácias", numero="120", bairro="Centro", cidade="Sete Lagoas",
        uf="MG", cor_destaque="#0891B2"))
    unifemm = Local.objects.create(
        nome="UNIFEMM — Auditório principal", cep="35701-242", logradouro="Av. Marechal Castelo Branco, 2765",
        bairro="Santo Antônio", cidade="Sete Lagoas", uf="MG", capacidade_maxima=600,
        tem_rampa=True, tem_banheiro_adaptado=True, estacionamento="Estacionamento gratuito no campus (fictício)")
    Local.objects.create(
        nome="Sede da Expressar — Sala de espetáculos", cep="35700-000", logradouro="Rua das Acácias, 120",
        bairro="Centro", cidade="Sete Lagoas", uf="MG", capacidade_maxima=120, tem_rampa=True,
        estacionamento="Rua em frente, sem estacionamento próprio (fictício)")
    for tipo, titulo, texto in [
        (TextoLegal.POLITICA_EVENTO, "Política dos eventos da Expressar",
         "Cancelamento: até 7 dias após a compra e até 48 horas antes da sessão, com devolução integral.\n"
         "Meia-entrada: apresente o documento que comprova o direito na entrada.\n"
         "Texto fictício da homologação: valide com o jurídico antes da produção."),
        (TextoLegal.TERMOS_DE_USO, "Termos de Uso",
         "Este site vende ingressos dos eventos da Escola de Dança Expressar.\n\nTexto fictício da homologação."),
        (TextoLegal.PRIVACIDADE, "Política de Privacidade",
         "Usamos nome, e-mail, CPF e celular só para emitir e validar os ingressos (LGPD).\n\n"
         "Texto fictício da homologação."),
    ]:
        VersaoTextoLegal.objects.create(tipo=tipo, versao=1, titulo=titulo, situacao="publicada", publicada_em=agora,
                                        publicada_por=admin, texto=texto)

    festival = ev.criar_evento(admin, "Festival Expressar — Além da Terra do Nunca", descricao=(
        "Espetáculo de fim de ano da Escola de Dança Expressar, inspirado em Peter Pan. "
        "Balé, jazz, contemporâneo e danças urbanas. Duração aproximada de 2 horas, com intervalo. "
        "Dados fictícios da homologação."))
    dia = timezone.localdate() + timedelta(days=DIAS_ATE_O_FESTIVAL)
    r = ev.salvar_data_e_local(festival, [
        ev.SessaoInformada(dia, time(16, 30), unifemm.pk, termino=time(18, 30), abertura_portoes=time(15, 45)),
        ev.SessaoInformada(dia + timedelta(days=1), time(16, 30), unifemm.pk, termino=time(18, 30), abertura_portoes=time(15, 45)),
    ], {unifemm.pk: 520}, agora)
    _ok(r.erros, "sessões")
    for extra in ({"preco_inteira": "80,00", "descricao": "Acesso a uma sessão, em qualquer lugar da plateia"},
                  {"nome": "Pré-venda famílias de alunos", "preco_inteira": "60,00", "visivel": "0",
                   "codigo_acesso": "ALUNOS2026", "descricao": "Exclusivo para as famílias dos alunos da Expressar"}):
        leitura = ing.validar(festival, {**ing.formulario_do_modelo(festival, "inteira_meia"), **extra})
        _ok(getattr(leitura, "erros", {}), "ingresso")
        ing.salvar(festival, leitura)
    imagens.enviar(festival, [cartaz("capa.png", "Terra do Nunca", (24, 40, 92), (88, 60, 140), 1),
                              cartaz("palco.png", "Festival Expressar", (12, 70, 90), (30, 130, 140), 2)])
    cupom = rapido.validar(festival, {"codigo": "EXPR10-K7P2", "valor": "10", "tipo_desconto": "percentual",
                                      "vale_para": "so_inteira"})
    rapido.salvar(festival, cupom, admin)
    # Kit da Expressar: 5 ingressos gratuitos e 10 com desconto, em cupons de uso por Inteira (HU-164).
    f = kits.formulario_do_post({"nome": "Kit Expressar", "prefixo": "EXPR", "preco": "250,00", "quantidade": "40",
                                 "descricao": "5 ingressos gratuitos e 10 com 20% de desconto (valores fictícios)",
                                 "uso": "sem_prazo", "n_itens": "2", "usos-0": "5", "tipo-0": "percentual", "valor-0": "100",
                                 "usos-1": "10", "tipo-1": "percentual", "valor-1": "20"})
    valido, erros = kits.validar(festival, f, agora)
    _ok(erros, "kit")
    kits.salvar(festival, valido, admin)
    festival.etapa_assistente = 4
    festival.save()
    _ok([i.falta or i.texto for i in publicacao.publicar(festival, admin, agora)], "publicação")
    for tipo in (JanelaVenda.Tipo.KITS, JanelaVenda.Tipo.INGRESSOS):
        JanelaVenda.objects.update_or_create(evento=festival, tipo=tipo, defaults={"estado_manual": JanelaVenda.Manual.ABERTA})
    return festival


def _ok(erros, parte):
    if erros:
        raise CommandError(f"Não deu para criar {parte}: {'; '.join(map(str, erros))}")

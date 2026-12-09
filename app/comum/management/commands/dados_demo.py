"""Dados fictícios para homologação e para os prints da documentação.

Uso: python manage.py dados_demo   (não roda em produção)
"""
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cadastros.models import Local
from contas.models import MembroEquipe, Perfil, Usuario
from eventos import servicos as ev
from eventos.models import Evento
from ingressos import servicos as ing

SENHA = "senha-demo-123"


class Command(BaseCommand):
    help = "Cria dados fictícios de demonstração (Escola de Dança Expressar)."

    @transaction.atomic
    def handle(self, *args, **opcoes):
        if not settings.DEBUG:
            raise CommandError("Só em desenvolvimento (DEBUG=True).")
        if Evento.objects.exists():
            raise CommandError("O banco já tem eventos; use um banco vazio.")
        ana = Usuario.objects.create_user("ana@expressar.test", SENHA, nome="Ana (Administradora)")
        MembroEquipe.objects.create(usuario=ana, perfil=Perfil.ADMINISTRADOR)
        unifemm = Local.objects.create(
            nome="UNIFEMM — Auditório principal", cep="35701-242", logradouro="Av. Marechal Castelo Branco, 2765",
            bairro="Santo Antônio", cidade="Sete Lagoas", uf="MG", capacidade_maxima=600,
        )
        sede = Local.objects.create(
            nome="Sede da Expressar — Sala de espetáculos", cep="35700-000", logradouro="Rua das Acácias, 120",
            bairro="Centro", cidade="Sete Lagoas", uf="MG", capacidade_maxima=120,
        )
        agora = datetime(2026, 12, 1, tzinfo=ZoneInfo("America/Sao_Paulo"))

        festival = ev.criar_evento(ana, "Festival Expressar 2026 — Além da Terra do Nunca",
                                   descricao="Espetáculo de fim de ano da Expressar, inspirado em Peter Pan.")
        ev.salvar_data_e_local(
            festival,
            [ev.SessaoInformada(date(2026, 12, 19), time(16, 30), unifemm.pk, termino=time(18, 30), abertura_portoes=time(15, 45)),
             ev.SessaoInformada(date(2026, 12, 20), time(16, 30), unifemm.pk, termino=time(18, 30), abertura_portoes=time(15, 45))],
            {unifemm.pk: 520}, agora,
        )
        form = {**ing.formulario_do_modelo(festival, "inteira_meia"), "preco_inteira": "80,00",
                "descricao": "Acesso a uma sessão, em qualquer lugar da plateia"}
        ing.salvar(festival, ing.validar(festival, form))

        recital = ev.criar_evento(ana, "Recital Infantil Expressar 2026")
        ev.salvar_data_e_local(recital, [ev.SessaoInformada(date(2026, 12, 18), time(19, 0), sede.pk)], {sede.pk: 100}, agora)

        ev.criar_evento(ana, "Festival Expressar 2027")
        self.stdout.write(self.style.SUCCESS(f"Pronto. Entre com ana@expressar.test / {SENHA}"))

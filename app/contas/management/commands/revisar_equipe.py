"""Revisa os usuários da equipe pela regra do cadastro direto (A1).

Sem opções, só lista o que muda. Com --aplicar, corrige e registra na auditoria:
perfis de sistema perdem vínculos antigos, a Portaria recebe os vínculos da equipe
da portaria dos eventos, convites pendentes são encerrados. Operadores sem espetáculo
válido são apenas listados: o Administrador decide os vínculos na ficha.
"""
from django.core.management.base import BaseCommand

from contas import equipe


class Command(BaseCommand):
    help = "Revisa a abrangência dos usuários da equipe (cadastro direto). Use --aplicar para corrigir."

    def add_arguments(self, parser):
        parser.add_argument("--aplicar", action="store_true", help="Aplica as correções (sem isso, só lista).")

    def handle(self, *args, aplicar=False, **opcoes):
        achados = equipe.revisar(aplicar=aplicar)
        if not achados:
            self.stdout.write(self.style.SUCCESS("Nada a revisar: os usuários já seguem a regra de abrangência."))
            return
        self.stdout.write("Correções aplicadas:" if aplicar else "O que muda (nada foi alterado; use --aplicar):")
        for linha in achados:
            self.stdout.write(f"  - {linha}")

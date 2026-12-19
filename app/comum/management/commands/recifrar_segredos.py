"""Cifra de novo os segredos do banco com a primeira chave de DJANGO_CHAVES_CIFRA.

Rotação: ponha a chave nova na frente (nova,antiga), rode este comando e depois
tire a antiga da lista. Também cifra um token gravado antes da cifra existir.
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from configuracoes.models import ContaRecebimento


class Command(BaseCommand):
    help = "Cifra de novo o token da Cobranca-API com a primeira chave de DJANGO_CHAVES_CIFRA."

    def handle(self, *args, **opcoes):
        n = 0
        with transaction.atomic():
            # A leitura decifra com qualquer chave da lista; a gravação cifra com a primeira.
            for pk, token in ContaRecebimento.objects.exclude(token_cobranca_api="").values_list("pk", "token_cobranca_api"):
                ContaRecebimento.objects.filter(pk=pk).update(token_cobranca_api=token)
                n += 1
        self.stdout.write(f"{n} segredo(s) cifrado(s) com a chave atual.")

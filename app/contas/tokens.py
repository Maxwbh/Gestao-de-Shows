"""Link de primeiro acesso da equipe: o mesmo mecanismo da redefinição de senha, com prazo maior.

O token deixa de valer assim que a pessoa cria a senha (a senha entra no hash) ou entra no
sistema. O link de "Esqueci minha senha" continua com o prazo curto de PASSWORD_RESET_TIMEOUT.
"""
from datetime import timedelta

from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.crypto import constant_time_compare
from django.utils.http import base36_to_int

VALIDADE_PRIMEIRO_ACESSO = timedelta(days=7)


class PrimeiroAcesso(PasswordResetTokenGenerator):
    key_salt = "contas.tokens.PrimeiroAcesso"

    def check_token(self, user, token):
        if not (user and token):
            return False
        try:
            ts = base36_to_int(token.split("-")[0])
        except ValueError:
            return False
        if self._num_seconds(self._now()) - ts > VALIDADE_PRIMEIRO_ACESSO.total_seconds():
            return False
        return any(constant_time_compare(self._make_token_with_timestamp(user, ts, segredo), token)
                   for segredo in [self.secret, *self.secret_fallbacks])


primeiro_acesso = PrimeiroAcesso()

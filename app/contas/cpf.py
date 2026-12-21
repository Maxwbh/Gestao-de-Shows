"""CPF e celular: guardados planos, só os dígitos (HU-001, usuário 09/12/2026)."""
import re


def so_digitos(texto):
    return re.sub(r"\D", "", texto or "")


def cpf_valido(texto):
    """Confere os dois dígitos verificadores. Rejeita sequências repetidas (111.111.111-11)."""
    cpf = so_digitos(texto)
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for tamanho in (9, 10):
        soma = sum(int(cpf[i]) * (tamanho + 1 - i) for i in range(tamanho))
        digito = (soma * 10) % 11 % 10
        if digito != int(cpf[tamanho]):
            return False
    return True


def mascarar(cpf):
    """***.456.789-** na tela; o Financeiro vê o CPF completo (HU-081)."""
    cpf = so_digitos(cpf)
    return f"***.{cpf[3:6]}.{cpf[6:9]}-**" if len(cpf) == 11 else ""

"""Cadastros › Locais (HU-020, HU-177): o evento só escolhe o local e informa a capacidade."""
from datetime import date, time

from django.urls import reverse

from cadastros import servicos
from cadastros.models import Local
from contas.models import Perfil
from eventos import servicos as ev
from eventos.servicos import SessaoInformada
from privacidade.models import RegistroAuditoria
from tests.test_eventos import AGORA, Base, membro

DADOS = {"nome": "Teatro Municipal", "cep": "35700000", "logradouro": "Praça Tiradentes, 10", "numero": "",
         "complemento": "", "bairro": "Centro", "cidade": "Sete Lagoas", "uf": "mg",
         "fuso_horario": "America/Sao_Paulo", "capacidade_maxima": "300", "estacionamento": "", "observacoes": "",
         "tem_rampa": "on"}


class TelaDeLocais(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def test_lista_busca_por_nome_e_cidade(self):
        r = self.client.get(reverse("cadastros:locais"), {"q": "unifemm"})
        self.assertContains(r, "UNIFEMM — Auditório principal")
        self.assertNotContains(r, "Sede da Expressar")
        r = self.client.get(reverse("cadastros:locais"), {"q": "sete lagoas"})
        self.assertContains(r, "Sede da Expressar")

    def test_cadastrar_local_completo(self):
        r = self.client.post(reverse("cadastros:novo_local"), DADOS)
        self.assertRedirects(r, reverse("cadastros:locais"))
        local = Local.objects.get(nome="Teatro Municipal")
        self.assertEqual((local.cep, local.uf, local.capacidade_maxima, local.tem_rampa), ("35700-000", "MG", 300, True))
        self.assertTrue(RegistroAuditoria.objects.filter(acao="local.criar", objeto_id=str(local.pk)).exists())

    def test_erros_junto_ao_campo_e_nome_unico_sem_acento(self):
        dados = DADOS | {"nome": "unifemm — auditorio principal", "cep": "123", "capacidade_maxima": "0", "uf": ""}
        r = self.client.post(reverse("cadastros:novo_local"), dados)
        self.assertEqual(r.status_code, 200)
        for texto in ("Já existe um local com este nome", "CEP com 8 dígitos", "número inteiro positivo", "Escolha a UF"):
            self.assertContains(r, texto)
        self.assertContains(r, 'value="unifemm — auditorio principal"')

    def test_produtor_acessa_e_comprador_nao(self):
        produtor = membro("pedro@expressar.test", Perfil.PRODUTOR)
        self.client.force_login(produtor)
        self.assertEqual(self.client.get(reverse("cadastros:locais")).status_code, 200)
        self.client.force_login(membro("caixa@expressar.test", Perfil.FINANCEIRO))
        self.assertEqual(self.client.get(reverse("cadastros:locais")).status_code, 403)


class LocalEmUso(Base):
    def setUp(self):
        self.client.force_login(self.adm)
        self.e = self.evento()
        ev.salvar_data_e_local(self.e, [SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk)],
                               {self.unifemm.pk: 520}, AGORA)

    def test_nao_reduz_abaixo_da_capacidade_do_evento(self):
        erros = servicos.validar(servicos.dados_de(self.unifemm) | {"capacidade_maxima": "500"}, self.unifemm)
        self.assertIn("usa 520 lugares", erros["capacidade_maxima"])
        self.assertEqual(servicos.validar(servicos.dados_de(self.unifemm) | {"capacidade_maxima": "520"}, self.unifemm), {})

    def test_em_uso_nao_exclui_so_inativa_com_confirmacao(self):
        url = reverse("cadastros:situacao_local", args=[self.unifemm.pk])
        r = self.client.post(url, {"acao": "inativar"})
        self.assertRedirects(r, reverse("cadastros:local", args=[self.unifemm.pk]) + "?confirmar=inativar")
        self.unifemm.refresh_from_db()
        self.assertTrue(self.unifemm.ativo)
        r = self.client.get(r.url)
        self.assertContains(r, "Festival Expressar 2026")
        self.assertContains(r, "Confirmar inativação")
        self.assertNotContains(r, "Excluir local")
        self.client.post(url, {"acao": "excluir", "confirmar": "1"})
        self.assertTrue(Local.objects.filter(pk=self.unifemm.pk).exists())
        self.client.post(url, {"acao": "inativar", "confirmar": "1"})
        self.unifemm.refresh_from_db()
        self.assertFalse(self.unifemm.ativo)
        # Some das novas escolhas do assistente; o evento continua com ele.
        r = self.client.get(reverse("eventos:data_e_local", args=[self.e.pk]))
        self.assertNotContains(r, f'<option value="{self.unifemm.pk}"')
        self.assertEqual(self.e.locais.get().local, self.unifemm)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="local.inativar").exists())

    def test_reativar_revalida(self):
        Local.objects.filter(pk=self.sede.pk).update(ativo=False, cep="")
        self.client.post(reverse("cadastros:situacao_local", args=[self.sede.pk]), {"acao": "reativar"})
        self.sede.refresh_from_db()
        self.assertFalse(self.sede.ativo)

    def test_sem_evento_exclui(self):
        self.client.post(reverse("cadastros:situacao_local", args=[self.sede.pk]), {"acao": "excluir", "confirmar": "1"})
        self.assertFalse(Local.objects.filter(pk=self.sede.pk).exists())
        self.assertTrue(RegistroAuditoria.objects.filter(acao="local.excluir").exists())

"""Dados da produtora com busca pelo CNPJ (HU-003) e pelo CEP."""
import urllib.error
from unittest import mock

from django.core.cache import cache
from django.urls import reverse

from comum import cnpj
from configuracoes.models import Produtora
from contas.models import Perfil
from privacidade.models import RegistroAuditoria
from tests.test_eventos import Base, membro

RECEITA = {"cnpj": "12345678000195", "razao_social": "ESCOLA DE DANCA EXPRESSAR LTDA", "nome_fantasia": "EXPRESSAR",
           "descricao_situacao_cadastral": "ATIVA", "cep": "35700000", "descricao_tipo_de_logradouro": "RUA",
           "logradouro": "DAS ACACIAS", "numero": "120", "complemento": "SALA 2", "bairro": "CENTRO",
           "municipio": "SETE LAGOAS", "uf": "MG", "ddd_telefone_1": "3137710000", "email": None,
           "qsa": [{"nome_socio": "SÓCIA FICTÍCIA"}]}
CEP = {"cep": "35700000", "state": "MG", "city": "Sete Lagoas", "neighborhood": "Centro", "street": "Rua das Acácias",
       "timezoneName": "America/Sao_Paulo"}
DADOS = {"razao_social": "Escola de Dança Expressar Ltda.", "nome_fantasia": "Expressar Sete Lagoas",
         "cnpj": "12.345.678/0001-95", "inscricao_municipal": "", "email_contato": "Contato@Expressar.test",
         "telefone": "", "cep": "35700000", "logradouro": "Rua das Acácias", "numero": "120", "complemento": "",
         "bairro": "Centro", "cidade": "Sete Lagoas", "uf": "MG", "site": "https://expressar.test",
         "cor_destaque": "#0891b2"}


def erro_http(codigo):
    return urllib.error.HTTPError("https://exemplo.test", codigo, "erro", {}, None)


class ValidarCnpj(Base):
    def test_digitos_verificadores(self):
        self.assertTrue(cnpj.valido("00.000.000/0001-91"))
        self.assertTrue(cnpj.valido("12345678000195"))
        self.assertFalse(cnpj.valido("12345678000196"))
        self.assertFalse(cnpj.valido("11.111.111/1111-11"))
        self.assertFalse(cnpj.valido("123"))

    def test_alfanumerico(self):
        """Exemplo oficial da Receita (IN RFB 2.229/2024): letras valem ASCII − 48."""
        self.assertTrue(cnpj.valido("12.ABC.345/01DE-35"))
        self.assertTrue(cnpj.valido("12abc34501de35"))
        self.assertFalse(cnpj.valido("12.ABC.345/01DE-36"))
        self.assertFalse(cnpj.valido("12.ABC.345/01DE-3A"))  # dígitos verificadores são números
        self.assertEqual(cnpj.normalizar("12.abc.345/01de-35"), "12ABC34501DE35")
        self.assertEqual(cnpj.formatar("12abc34501de35"), "12.ABC.345/01DE-35")


class TelaDaProdutora(Base):
    def setUp(self):
        cache.clear()
        self.client.force_login(self.adm)
        self.url = reverse("configuracoes:produtora")

    def test_so_administrador(self):
        self.assertContains(self.client.get(reverse("eventos:lista")), "Produtora")
        produtor = membro("pedro@expressar.test", Perfil.PRODUTOR)
        self.client.force_login(produtor)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertNotContains(self.client.get(reverse("eventos:lista")), "Dados da produtora")

    def test_salvar_com_auditoria(self):
        r = self.client.post(self.url, DADOS)
        self.assertRedirects(r, self.url)
        p = Produtora.objects.get(pk=1)
        self.assertEqual((p.cnpj, p.cep, p.email_contato, p.cor_destaque),
                         ("12345678000195", "35700-000", "contato@expressar.test", "#0891B2"))
        self.assertContains(self.client.get(self.url), 'value="12.345.678/0001-95"')
        self.client.post(self.url, DADOS | {"nome_fantasia": "Expressar"})
        self.assertEqual(list(RegistroAuditoria.objects.filter(objeto_tipo="produtora").values_list("acao", flat=True)
                              .order_by("em")), ["produtora.criar", "produtora.alterar"])

    def test_grupos_publico_e_previa(self):
        """Plano de UX, B5: grupos, o que é público e prévia do bloco da página do evento."""
        self.client.post(self.url, DADOS)
        r = self.client.get(self.url)
        for texto in ("Identificação <button", "<legend>Contato com o público</legend>",  # ajuda ⓘ na legenda (MS-UX02)
                      "Como aparece na página do evento", "não aparecem para o público", "Use um e-mail de atendimento"):
            self.assertContains(r, texto, html=False)
        self.assertContains(r, "Contato: contato@expressar.test")

    def test_salvar_cnpj_alfanumerico(self):
        self.assertRedirects(self.client.post(self.url, DADOS | {"cnpj": "12.abc.345/01de-35"}), self.url)
        self.assertEqual(Produtora.objects.get(pk=1).cnpj, "12ABC34501DE35")
        self.assertContains(self.client.get(self.url), 'value="12.ABC.345/01DE-35"')

    def test_banco_recusa_cnpj_fora_do_formato(self):
        from django.db import IntegrityError, transaction

        with self.assertRaises(IntegrityError), transaction.atomic():
            Produtora.objects.create(razao_social="X", nome_fantasia="X", cnpj="12abc34501de35",
                                     email_contato="x@x.test", cep="35700-000", logradouro="R", cidade="C", uf="MG")

    def test_erros_junto_ao_campo(self):
        r = self.client.post(self.url, DADOS | {"cnpj": "12.345.678/0001-96", "email_contato": "x", "site": "expressar",
                                                "cor_destaque": "azul", "razao_social": ""})
        for texto in ("CNPJ inválido", "e-mail válido", "endereço completo", "#RRGGBB", "Informe a razão social"):
            self.assertContains(r, texto)
        self.assertFalse(Produtora.objects.exists())

    def test_busca_do_cnpj_preenche_sem_salvar(self):
        def resposta(url):
            return RECEITA if "/cnpj/" in url else CEP
        with mock.patch("comum.cnpj._get", side_effect=resposta) as get_cnpj, \
                mock.patch("comum.cep._get", side_effect=resposta):
            r = self.client.post(self.url, {"cnpj": "12345678000195", "acao": "buscar-cnpj",
                                            "nome_fantasia": "Expressar Sete Lagoas"})
        self.assertIn("/api/cnpj/v1/12345678000195", get_cnpj.call_args[0][0])
        self.assertContains(r, 'value="ESCOLA DE DANCA EXPRESSAR LTDA"')
        self.assertContains(r, 'value="Expressar Sete Lagoas"')  # nome fantasia digitado fica
        self.assertContains(r, 'value="Rua das Acácias"')  # grafia da busca do CEP
        self.assertContains(r, 'value="Sala 2"')
        self.assertContains(r, 'value="(31) 3771-0000"')
        self.assertContains(r, 'value="12.345.678/0001-95"')
        self.assertContains(r, "Dados preenchidos pelo CNPJ")
        self.assertNotContains(r, "SÓCIA")
        self.assertFalse(Produtora.objects.exists())

    def test_situacao_diferente_de_ativa_avisa(self):
        with mock.patch("comum.cnpj._get", return_value=RECEITA | {"descricao_situacao_cadastral": "BAIXADA", "cep": ""}):
            r = self.client.post(self.url, {"cnpj": "12345678000195", "acao": "buscar-cnpj"})
        self.assertContains(r, "Situação cadastral na Receita: BAIXADA")

    def test_cnpj_invalido_nao_consulta(self):
        with mock.patch("comum.cnpj._get", side_effect=AssertionError("não deve consultar")):
            r = self.client.post(self.url, {"cnpj": "12345678000196", "acao": "buscar-cnpj"})
        self.assertContains(r, "CNPJ inválido")

    def test_nao_encontrado_e_indisponivel(self):
        with mock.patch("comum.cnpj._get", side_effect=erro_http(404)):
            r = self.client.post(self.url, {"cnpj": "00000000000191", "acao": "buscar-cnpj"})
        self.assertContains(r, "CNPJ não encontrado na Receita")
        with mock.patch("comum.cnpj._get", side_effect=urllib.error.URLError("sem rede")):
            r = self.client.post(self.url, {"cnpj": "00000000000191", "acao": "buscar-cnpj"})
        self.assertContains(r, "indisponível agora")

    def test_busca_do_cep(self):
        with mock.patch("comum.cep._get", return_value=CEP):
            r = self.client.post(self.url, {"cep": "35700-000", "acao": "buscar-cep", "numero": "120"})
        self.assertContains(r, 'value="Rua das Acácias"')
        self.assertContains(r, 'value="120"')

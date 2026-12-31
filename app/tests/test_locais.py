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

    def test_mudar_fuso_ou_endereco_mostra_as_sessoes_afetadas(self):
        """Plano de UX, B2: endereço ou fuso pedem confirmação com as sessões futuras à vista."""
        futuro = self.evento("Mostra futura")
        ev.salvar_data_e_local(futuro, [SessaoInformada(date(2027, 3, 20), time(16, 30), self.unifemm.pk)],
                               {self.unifemm.pk: 300}, AGORA)
        url = reverse("cadastros:local", args=[self.unifemm.pk])
        self.assertContains(self.client.get(url), "sessão futura")
        dados = servicos.dados_de(self.unifemm) | {"fuso_horario": "America/Manaus"}
        dados = {k: ("on" if v is True else v) for k, v in dados.items() if v is not False}
        r = self.client.post(url, dados)
        self.assertContains(r, "Esta mudança vale para 1 sessão já marcada")
        self.assertContains(r, "Mostra futura · 20/03/2027")
        self.assertContains(r, "o horário mostrado das sessões muda")
        self.unifemm.refresh_from_db()
        self.assertEqual(self.unifemm.fuso_horario, "America/Sao_Paulo")
        self.assertRedirects(self.client.post(url, dados | {"confirmar_sessoes": "1"}), reverse("cadastros:locais"))
        self.unifemm.refresh_from_db()
        self.assertEqual(self.unifemm.fuso_horario, "America/Manaus")
        # Mudar só o estacionamento não pergunta.
        self.assertEqual(self.client.post(url, dados | {"estacionamento": "Gratuito"}).status_code, 302)

    def test_cadastro_rapido_avisa_na_ficha(self):
        rapido = Local.objects.create(nome="Quadra do bairro", cidade="Sete Lagoas", uf="MG", capacidade_maxima=100)
        self.assertContains(self.client.get(reverse("cadastros:local", args=[rapido.pk])), "Cadastro rápido: faltam o CEP")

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


BRASILAPI = {"cep": "35701242", "state": "MG", "city": "Sete Lagoas", "neighborhood": "Santo Antônio",
             "street": "Avenida Castelo Branco", "service": "open-cep", "timezoneName": "America/Sao_Paulo",
             "location": {"type": "Point", "coordinates": {"longitude": "-44.24667", "latitude": "-19.46583"}}}
VIACEP = {"cep": "69005-010", "logradouro": "Rua Teste", "bairro": "Centro", "localidade": "Manaus", "uf": "AM"}


def http_erro(codigo):
    import urllib.error

    return urllib.error.HTTPError("https://exemplo.test", codigo, "erro", {}, None)


class BuscaDoCep(Base):
    """Endereço pelo CEP (HU-020): BrasilAPI, com ViaCEP de reserva; nunca bloqueia o cadastro."""

    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        self.client.force_login(self.adm)

    def buscar(self, **dados):
        return self.client.post(reverse("cadastros:novo_local"), DADOS | {
            "nome": "Teatro", "cep": "35701-242", "logradouro": "", "bairro": "", "cidade": "", "uf": "",
            "numero": "2765", "acao": "buscar-cep"} | dados)

    def test_preenche_endereco_fuso_e_coordenadas_sem_salvar(self):
        from unittest import mock

        with mock.patch("comum.cep._get", return_value=BRASILAPI) as get:
            r = self.buscar(fuso_horario="America/Manaus")
        self.assertIn("/api/cep/v2/35701242", get.call_args[0][0])
        self.assertContains(r, 'value="Avenida Castelo Branco"')
        self.assertContains(r, 'value="Santo Antônio"')
        self.assertContains(r, '<option selected>MG</option>', html=True)
        self.assertContains(r, 'value="America/Sao_Paulo" selected')
        self.assertContains(r, 'value="2765"')  # número fica como estava
        # Retorno junto ao CEP, foco no número (HU-020, 3ª rodada de UX).
        self.assertContains(r, "Endereço preenchido. Confira os dados e informe o número. Fonte: BrasilAPI.")
        self.assertContains(r, 'class="cep-ok"')
        self.assertRegex(r.content.decode(), r'id="numero"[^>]*autofocus')
        self.assertFalse(Local.objects.filter(nome="Teatro").exists())
        # Salvar guarda as coordenadas do CEP buscado.
        dados = DADOS | {"nome": "Teatro", "cep": "35701-242", "logradouro": "Avenida Castelo Branco",
                         "latitude": "-19.46583", "longitude": "-44.24667", "cep_coordenadas": "35701-242"}
        self.client.post(reverse("cadastros:novo_local"), dados)
        local = Local.objects.get(nome="Teatro")
        self.assertEqual(str(local.latitude), "-19.465830")

    def test_coordenadas_de_outro_cep_nao_salvam(self):
        dados = DADOS | {"nome": "Teatro", "latitude": "-19.46583", "longitude": "-44.24667",
                         "cep_coordenadas": "35701-242"}
        self.client.post(reverse("cadastros:novo_local"), dados)
        self.assertIsNone(Local.objects.get(nome="Teatro").latitude)

    def test_brasilapi_fora_do_ar_usa_viacep(self):
        from unittest import mock

        with mock.patch("comum.cep._get", side_effect=[http_erro(503), VIACEP]):
            r = self.buscar(cep="69005-010")
        self.assertContains(r, 'value="Rua Teste"')
        self.assertContains(r, "Fonte: ViaCEP.")

    def test_cep_inexistente_mostra_erro_no_campo(self):
        from unittest import mock

        with mock.patch("comum.cep._get", side_effect=http_erro(404)) as get:
            r = self.buscar(cep="00000-000")
        self.assertEqual(get.call_count, 1)  # CEP inexistente não vai para a reserva
        self.assertContains(r, "CEP não encontrado")
        self.assertContains(r, '<a href="#logradouro">Preencher o endereço à mão</a>', html=True)

    def test_servicos_indisponiveis_deixam_preencher_a_mao(self):
        import urllib.error
        from unittest import mock

        with mock.patch("comum.cep._get", side_effect=urllib.error.URLError("sem rede")):
            r = self.buscar()
        self.assertContains(r, "indisponível agora")
        # Segue para o preenchimento à mão no próprio formulário.
        self.assertContains(r, 'class="cep-falha"')
        self.assertRegex(r.content.decode(), r'id="logradouro"[^>]*autofocus')
        with mock.patch("comum.cep._get", side_effect=AssertionError("não deve buscar")):
            r = self.client.post(reverse("cadastros:novo_local"), DADOS | {"nome": "Teatro"})
        self.assertRedirects(r, reverse("cadastros:locais"))

    def test_resultado_fica_em_cache(self):
        from unittest import mock

        from comum import cep

        with mock.patch("comum.cep._get", return_value=BRASILAPI) as get:
            cep.buscar("35701242")
            cep.buscar("35701-242")
        self.assertEqual(get.call_count, 1)

    def test_fuso_de_outra_cidade_vira_o_equivalente(self):
        from unittest import mock

        from comum import cep

        with mock.patch("comum.cep._get", return_value=BRASILAPI | {"timezoneName": "America/Cuiaba"}):
            self.assertEqual(cep.buscar("78005000").fuso_horario, "America/Manaus")

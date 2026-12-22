"""Conta de recebimento (HU-007, S02): credenciais, meios, cartão e teste de conexão."""
from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from configuracoes import conta
from configuracoes.models import ContaRecebimento
from contas.models import Perfil
from pagamentos.servicos import RecusaDaApi
from privacidade.models import RegistroAuditoria
from tests.test_eventos import Base, membro

URL = reverse("configuracoes:conta_recebimento")
SENHA = "senha-forte-123"


def formulario(**kw):
    dados = {"banco": "c6", "agencia": "0001", "conta": "1234567-8", "convenio": "229385", "carteira": "",
             "chave_pix": "pix@expressar.test", "ambiente": "sandbox", "kits_pix": "on", "ingressos_pix": "on",
             "cartao_parcelas_max": "12", "cartao_sem_juros_ate": "6", "cartao_taxa_base": "2,79",
             "cartao_adicional_por_parcela": "1,29", "cartao_tarifa_por_venda": "0,35", "cartao_repassar_tarifa": "on",
             "client_id": "id-c6", "client_secret": "segredo-c6", "certificado_tipo": "pem",
             "crt": SimpleUploadedFile("c6.crt", b"-----BEGIN CERTIFICATE-----"),
             "key": SimpleUploadedFile("c6.key", b"-----BEGIN PRIVATE KEY-----"),
             "senha_atual": SENHA, "acao": "salvar"}
    dados.update(kw)
    return {k: v for k, v in dados.items() if v is not None}


class Tela(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def salvar(self, **kw):
        return self.client.post(URL, formulario(**kw))

    def test_so_administrador(self):
        self.client.force_login(membro("fin@expressar.test", Perfil.FINANCEIRO))
        self.assertEqual(self.client.get(URL).status_code, 403)

    def test_abre_vazia(self):
        r = self.client.get(URL)
        self.assertContains(r, "Conta de recebimento")
        self.assertContains(r, "Não configurada")
        self.assertNotContains(r, "Testar conexão")

    def test_salvar_pede_a_senha(self):
        r = self.salvar(senha_atual="errada")
        self.assertContains(r, "Senha incorreta")
        self.assertFalse(ContaRecebimento.objects.exists())

    def test_primeiro_salvar_guarda_token_e_certificado_sem_segredo(self):
        r = self.salvar()
        self.assertRedirects(r, URL)
        c = ContaRecebimento.objects.get()
        self.assertTrue(c.token_cobranca_api.startswith("bapi_simulado_"))
        self.assertEqual(c.situacao, ContaRecebimento.Situacao.NAO_TESTADA)
        self.assertEqual(c.certificado_cn, "SIMULADO-baas-api-sandbox.c6.test")
        self.assertGreater(c.certificado_valido_ate, timezone.localdate())
        campos = {f.name: str(getattr(c, f.name)) for f in c._meta.fields}
        self.assertNotIn("segredo-c6", str(campos))
        self.assertNotIn("BEGIN PRIVATE KEY", str(campos))
        acoes = list(RegistroAuditoria.objects.values_list("acao", flat=True).order_by("id"))
        self.assertEqual(acoes, ["conta_recebimento.credenciais", "conta_recebimento.criar"])
        self.assertNotIn("segredo-c6", str(RegistroAuditoria.objects.values_list("depois", flat=True)))

    def test_campos_obrigatorios_e_credenciais_no_primeiro_salvar(self):
        r = self.salvar(agencia="", chave_pix="", client_id="", client_secret="", crt=None, key=None)
        for texto in ("Informe a agência", "Informe a chave Pix", "Informe o client ID", "Informe o client secret",
                      "Envie os dois arquivos"):
            self.assertContains(r, texto)
        self.assertFalse(ContaRecebimento.objects.exists())

    def test_pfx_com_senha(self):
        pfx = SimpleUploadedFile("c6.pfx", b"\x30\x82")
        r = self.salvar(certificado_tipo="pfx", crt=None, key=None, pfx=pfx)
        self.assertContains(r, "Informe a senha do .pfx")
        pfx.seek(0)
        with mock.patch("pagamentos.cobranca_api.registrar_credenciais", wraps=conta.cobranca_api.registrar_credenciais) as reg:
            self.assertRedirects(self.salvar(certificado_tipo="pfx", crt=None, key=None, pfx=pfx, pfx_senha="1234"), URL)
        enviado = reg.call_args.args[1]
        self.assertEqual((enviado["pfx_base64"], enviado["pfx_password"]), ("MII=", "1234"))

    def test_alterar_sem_credenciais_mantem_token(self):
        self.salvar()
        token = ContaRecebimento.objects.get().token_cobranca_api
        ContaRecebimento.objects.update(situacao=ContaRecebimento.Situacao.CONECTADA)
        r = self.salvar(client_id="", client_secret="", crt=None, key=None, cartao_sem_juros_ate="3")
        self.assertRedirects(r, URL)
        c = ContaRecebimento.objects.get()
        self.assertEqual((c.token_cobranca_api, c.cartao_sem_juros_ate), (token, 3))
        self.assertEqual(c.situacao, ContaRecebimento.Situacao.CONECTADA)  # parcelas não mexem na conexão
        self.salvar(client_id="", client_secret="", crt=None, key=None, agencia="0002")
        self.assertEqual(ContaRecebimento.objects.get().situacao, ContaRecebimento.Situacao.NAO_TESTADA)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="conta_recebimento.alterar").exists())

    def test_cartao_so_no_c6_e_um_meio_por_venda(self):
        r = self.salvar(banco="sicoob", kits_cartao="on")
        self.assertContains(r, "Cartão só disponível no C6")
        r = self.salvar(kits_pix=None, ingressos_pix=None)
        self.assertContains(r, "Ative ao menos um meio para a venda de kits")
        self.assertContains(r, "Ative ao menos um meio para a venda de ingressos")

    def test_parcelas_e_taxas(self):
        r = self.salvar(cartao_sem_juros_ate="8", cartao_parcelas_max="6")
        self.assertContains(r, "não pode passar do máximo")
        r = self.salvar(cartao_taxa_base="150")
        self.assertContains(r, "Use um número de 0 a 100")
        r = self.salvar(cartao_taxa_base="50", cartao_adicional_por_parcela="5")
        self.assertContains(r, "A taxa de 12x passa de 100%")

    def test_boleto_fica_desligado(self):
        self.salvar(kits_boleto="on", ingressos_boleto="on")
        c = ContaRecebimento.objects.get()
        self.assertFalse(c.kits_boleto or c.ingressos_boleto)

    def test_recalcular_mostra_o_exemplo(self):
        r = self.client.post(URL, formulario(acao="calcular", cartao_sem_juros_ate="6"))
        self.assertContains(r, "91,12")
        self.assertContains(r, "98,31")
        self.assertFalse(ContaRecebimento.objects.exists())

    def test_testar_conexao(self):
        self.salvar()
        r = self.client.post(URL, {"acao": "testar"}, follow=True)
        self.assertContains(r, "Conta conectada")
        c = ContaRecebimento.objects.get()
        self.assertEqual(c.situacao, ContaRecebimento.Situacao.CONECTADA)
        self.assertIsNotNone(c.testado_em)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="conta_recebimento.testar").exists())

    def test_testar_com_recusa_fica_com_erro(self):
        self.salvar()
        with mock.patch("pagamentos.cobranca_api.ApiSimulada.criar_pix", side_effect=RecusaDaApi("credencial inválida")):
            r = self.client.post(URL, {"acao": "testar"}, follow=True)
        self.assertContains(r, "credencial inválida")
        c = ContaRecebimento.objects.get()
        self.assertEqual(c.situacao, ContaRecebimento.Situacao.COM_ERRO)
        self.assertIn("credencial inválida", c.ultimo_erro)

    def test_resumo_proximo_passo_e_teste_em_formulario_proprio(self):
        """Plano de UX, B6: ambiente, banco, situação, certificado e teste em evidência; o teste usa os dados salvos."""
        self.salvar()
        tela = self.client.get(URL)
        for texto in ("Resumo da conta salva", "Sandbox", "Teste: não recebe dinheiro de verdade", "Nunca testada",
                      "Próximo passo:</strong> Dados novos ou alterados: clique em Testar conexão.", "O teste usa os dados",
                      "data-avisa-pendente", "Há alterações não salvas"):
            self.assertContains(tela, texto, html=False)
        with mock.patch("pagamentos.cobranca_api.ApiSimulada.criar_pix", side_effect=RecusaDaApi("credencial inválida")):
            self.client.post(URL, {"acao": "testar"})
        self.assertContains(self.client.get(URL), "Confira client ID, client secret, certificado e ambiente")
        self.client.post(URL, {"acao": "testar"})
        c = ContaRecebimento.objects.get()
        self.assertEqual(conta.orientacao(c), "")
        antigo = timezone.localdate() + timedelta(days=conta.REPETIR_TESTE_DIAS + 1)
        self.assertIn("repita antes de abrir uma venda", conta.orientacao(c, hoje=antigo))
        ContaRecebimento.objects.update(certificado_valido_ate=timezone.localdate() - timedelta(days=1),
                                        situacao=ContaRecebimento.Situacao.COM_ERRO, ultimo_erro="Certificado vencido em x")
        self.assertIn("Envie o certificado novo", conta.orientacao(ContaRecebimento.objects.get()))

    def test_certificado_vencido(self):
        self.salvar()
        ontem = timezone.localdate() - timedelta(days=1)
        ContaRecebimento.objects.update(certificado_valido_ate=ontem)
        c, erro = conta.testar(self.adm)
        self.assertIn("Certificado vencido", erro)
        self.assertEqual(c.situacao, ContaRecebimento.Situacao.COM_ERRO)
        self.assertContains(self.client.get(URL), "Certificado vencido")

    def test_aviso_de_vencimento_proximo(self):
        c = ContaRecebimento(certificado_valido_ate=timezone.localdate() + timedelta(days=20))
        linha, atencao = conta.certificado(c)
        self.assertIn("(20 dias)", linha)
        self.assertTrue(atencao)
        c.certificado_valido_ate += timedelta(days=60)
        self.assertFalse(conta.certificado(c)[1])


class Calculo(Base):
    def test_valores_da_hu(self):
        base, adicional, tarifa = Decimal("2.79"), Decimal("1.29"), Decimal("0.35")
        p7 = conta.calcular(Decimal("80.00"), 7, base, adicional, tarifa, True)
        self.assertEqual((p7.taxa, p7.total, p7.acrescimo, p7.parcela, p7.ultima),
                         (Decimal("11.82"), Decimal("91.12"), Decimal("13.90"), Decimal("13.02"), Decimal("13.00")))
        p12 = conta.calcular(Decimal("80.00"), 12, base, adicional, tarifa, True)
        self.assertEqual((p12.taxa, p12.total, p12.acrescimo, p12.parcela, p12.ultima),
                         (Decimal("18.27"), Decimal("98.31"), Decimal("22.89"), Decimal("8.19"), Decimal("8.22")))
        self.assertEqual([conta.calcular(Decimal("80.00"), n, base, adicional, tarifa, True).total for n in (8, 9, 10, 11)],
                         [Decimal("92.47"), Decimal("93.87"), Decimal("95.30"), Decimal("96.78")])

    def test_grade(self):
        situacoes, linhas = conta.grade(conta.dados_de(None))
        self.assertEqual(situacoes[5], (6, "sem juros"))
        self.assertEqual(situacoes[6], (7, "com acréscimo"))
        self.assertEqual([linha.n for linha in linhas], list(range(7, 13)))


class Checklist(Base):
    def test_link_para_configurar_a_conta(self):
        from eventos import servicos as ev
        self.client.force_login(self.adm)
        evento = ev.criar_evento(self.adm, "Mostra")
        r = self.client.get(reverse("eventos:revisar", args=[evento.pk]))
        self.assertContains(r, "Configurar conta de recebimento")
        self.assertContains(r, URL)

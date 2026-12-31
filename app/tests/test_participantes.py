"""Participantes do evento (E02, HU-101): situação, origem, busca, filtros, reenvio, CSV e perfis."""
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil
from cupons.models import Cupom, UsoCupom
from eventos import participantes as pt
from pedidos.models import Ingresso, ItemPedido, Pedido
from portaria.models import Entrada, Leitor
from privacidade.models import RegistroAuditoria
from tests.test_eventos import membro
from tests.test_painel_evento import ComVendas


class ComParticipantes(ComVendas):
    def setUp(self):
        super().setUp()
        self.pago = self.pedido(1, 1)
        for n, item in enumerate(self.pago.itens.order_by("pk")):
            item.participante_nome, item.participante_email = ["Carlos Silva", "Ana Souza"][n], f"p{n}@exemplo.test"
            item.save()
        self.espera = self.pedido(1, situacao=Pedido.Situacao.AGUARDANDO_PAGAMENTO)
        self.espera.itens.update(participante_nome="Pedro Lima", participante_email="pedro@exemplo.test")
        self.cancelado = self.pedido(1, situacao=Pedido.Situacao.CANCELADO)
        self.cancelado.itens.update(participante_nome="Luís Prado", participante_email="luis@exemplo.test")
        self.pedido(1, situacao=Pedido.Situacao.EXPIRADO)
        self.carlos = self.pago.itens.get(participante_nome="Carlos Silva")
        self.ingresso = Ingresso.objects.create(item=self.carlos, sessao=self.sessao, codigo_curto="CAR001", qr_token="t-car",
                                                participante_nome="Carlos Silva", participante_email="p0@exemplo.test",
                                                situacao=Ingresso.Situacao.DISPONIVEL, emitido_em=timezone.now())

    def url(self, **params):
        return reverse("eventos:participantes", args=[self.e.pk]), params

    def abrir(self, **params):
        self.client.force_login(self.adm)
        url, params = self.url(**params)
        return self.client.get(url, params)


class Consulta(ComParticipantes):
    def nomes(self, **filtros):
        return [li.participante_nome for li in pt.filtrar(pt.consulta([self.sessao]), **filtros)]

    def test_situacoes_sem_reserva_nunca_paga(self):
        situacao = {i.participante_nome: i.situacao_lista for i in pt.consulta([self.sessao])}
        self.assertEqual(situacao, {"Carlos Silva": "pago", "Ana Souza": "pago", "Pedro Lima": "aguardando",
                                    "Luís Prado": "cancelado"})
        leitor = Leitor.objects.create(evento=self.e, nome="Portão 1", identificador_aparelho="cel-1")
        Entrada.objects.create(ingresso=self.ingresso, sessao=self.sessao, leitor=leitor, operador=self.adm, origem="qr",
                               chave_leitura="k-1")
        self.assertEqual(self.nomes(situacao="presente"), ["Carlos Silva"])

    def test_origem_pelo_cupom_do_ingresso(self):
        cupom = Cupom.objects.create(codigo="CORT-1", origem=Cupom.Origem.CORTESIA, tipo_desconto="gratuito", limite_usos=1,
                                     destinatario_nome="Ana", destinatario_email="p1@exemplo.test")
        ana = self.pago.itens.get(participante_nome="Ana Souza")
        UsoCupom.objects.create(cupom=cupom, pedido=self.pago, item=ana, usuario=self.u, situacao=UsoCupom.Situacao.CONFIRMADO,
                                valor_desconto=40)
        self.assertEqual(self.nomes(origem="cortesia"), ["Ana Souza"])
        self.assertEqual(self.nomes(origem="venda"), ["Carlos Silva", "Luís Prado", "Pedro Lima"])
        self.assertIn("cupom de cortesia CORT-1", pt.linha(pt.consulta([self.sessao]).get(pk=ana.pk))["tipo"])

    def test_busca_por_nome_email_pedido_e_cpf(self):
        self.assertEqual(self.nomes(q="pedro"), ["Pedro Lima"])
        self.assertEqual(self.nomes(q="luis@"), ["Luís Prado"])
        self.assertEqual(self.nomes(q=f"#{self.espera.numero}"), ["Pedro Lima"])
        self.assertEqual(len(self.nomes(q="529.982")), 4)
        self.assertEqual(self.nomes(entrada=str(self.meia.pk)), ["Ana Souza"])


class Tela(ComParticipantes):
    def test_lista_com_cpf_mascarado_e_abas(self):
        r = self.abrir()
        self.assertContains(r, "Carlos Silva")
        self.assertContains(r, "CPF ***.982.247-**")
        self.assertNotContains(r, "52998224725")
        self.assertContains(r, 'aria-current="page">Participantes')
        self.assertContains(r, "Visão geral")
        self.assertContains(r, "4 participantes")
        r = self.abrir(situacao="aguardando")
        self.assertContains(r, "Pedro Lima")
        self.assertNotContains(r, "Carlos Silva")

    def test_reenviar_ingresso_com_auditoria(self):
        r = self.abrir()
        self.assertContains(r, f'value="reenviar-{self.carlos.pk}"')
        self.assertContains(r, ">Reenviar</button>", count=1)
        url, _ = self.url()
        r = self.client.post(url, {"acao": f"reenviar-{self.carlos.pk}", "volta": "situacao=pago"})
        self.assertRedirects(r, f"{url}?situacao=pago", fetch_redirect_response=False)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["p0@exemplo.test"])
        self.assertTrue(RegistroAuditoria.objects.filter(evento=self.e, acao="ingresso.reenviar").exists())
        # Cada reenvio pedido pela equipe é um novo e-mail.
        self.client.post(url, {"acao": f"reenviar-{self.carlos.pk}"})
        self.assertEqual(len(mail.outbox), 2)

    def test_aguardando_nao_reenvia(self):
        item = self.espera.itens.get()
        self.client.force_login(self.adm)
        url, _ = self.url()
        r = self.client.post(url, {"acao": f"reenviar-{item.pk}"}, follow=True)
        self.assertContains(r, "Este ingresso não pode ser reenviado.")
        self.assertEqual(len(mail.outbox), 0)

    def test_csv_com_filtro_e_auditoria(self):
        # Plano de UX, C5: o botão diz quantos participantes e de qual alcance vão no arquivo.
        tela = self.abrir(situacao="pago")
        self.assertContains(tela, "Exportar CSV (2 participantes)")
        self.assertContains(tela, "com os filtros aplicados")
        r = self.abrir(situacao="pago", exportar="csv")
        self.assertEqual(r["Content-Type"], "text/csv; charset=utf-8")
        texto = r.content.decode("utf-8-sig")
        linhas = texto.strip().splitlines()
        self.assertEqual(linhas[0].split(";")[0], "Participante")
        self.assertEqual(len(linhas), 3)
        self.assertIn("***.982.247-**", texto)
        log = RegistroAuditoria.objects.get(evento=self.e, acao="participantes.exportar")
        self.assertEqual(log.depois["linhas"], 2)

    def test_perfis(self):
        financeiro = membro("fin@expressar.test", Perfil.FINANCEIRO)
        self.client.force_login(financeiro)
        url, _ = self.url()
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "Reenviar")
        self.assertNotContains(r, "Editar evento")
        self.assertEqual(self.client.post(url, {"acao": f"reenviar-{self.carlos.pk}"}).status_code, 403)
        self.assertEqual(self.client.get(url, {"exportar": "csv"}).status_code, 200)
        portaria = membro("portao@expressar.test", Perfil.PORTARIA)
        self.client.force_login(portaria)
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_rascunho_nao_tem_participantes(self):
        rascunho = self.evento("Recital de inverno")
        self.client.force_login(self.adm)
        # Aba do painel em rascunho volta à revisão (antes dava 404).
        r = self.client.get(reverse("eventos:participantes", args=[rascunho.pk]))
        self.assertRedirects(r, reverse("eventos:revisar", args=[rascunho.pk]), fetch_redirect_response=False)

    def test_item_nao_listado_nao_e_alvo(self):
        expirado = ItemPedido.objects.filter(pedido__situacao="expirado").get()
        self.client.force_login(self.adm)
        url, _ = self.url()
        self.assertEqual(self.client.post(url, {"acao": f"reenviar-{expirado.pk}"}).status_code, 404)

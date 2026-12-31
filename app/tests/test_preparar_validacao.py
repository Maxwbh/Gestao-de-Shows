"""Estado de cada sessão da validação com pessoas (comando preparar_validacao) e o retorno à compra após confirmar o e-mail."""
import io
import re
import tempfile
from pathlib import Path

from django.core import mail
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse

from comum.management.commands.preparar_validacao import cpf_ficticio, participante
from contas.cpf import cpf_valido
from contas.models import AcessoEspetaculo, MembroEquipe, Perfil, Usuario
from eventos.models import Evento, JanelaVenda
from kits.models import Kit
from pedidos.models import Ingresso, Pedido
from portaria.models import Entrada


def rodar(*args):
    saida = io.StringIO()
    call_command("preparar_validacao", *args, stdout=saida)
    return saida.getvalue()


class Participante(TestCase):
    def test_cpf_ficticio_valido_e_estavel(self):
        for codigo in ("P1", "P2", "p10"):
            p = participante(codigo)
            self.assertTrue(cpf_valido(p["cpf"]), p["cpf"])
            self.assertEqual(p, participante(codigo))
        self.assertEqual(participante("p3")["email"], "p3@validacao.test")
        self.assertNotEqual(cpf_ficticio("validacao-P1"), cpf_ficticio("validacao-P2"))
        with self.assertRaisesMessage(CommandError, "formato P1"):
            participante("Maria")


class Guardas(TestCase):
    @override_settings(DEBUG=False)
    def test_so_em_desenvolvimento(self):
        with self.assertRaisesMessage(CommandError, "Só em desenvolvimento"):
            rodar("--sessao", "produtor")
        self.assertFalse(Evento.objects.exists())

    @override_settings(DEBUG=True)
    def test_portaria_pede_pasta_dos_cartoes(self):
        with self.assertRaisesMessage(CommandError, "--saida"):
            rodar("--sessao", "portaria")

    @override_settings(DEBUG=True)
    def test_sem_recriar_nao_mistura_com_dados_existentes(self):
        rodar("--sessao", "financeiro")
        with self.assertRaisesMessage(CommandError, "--recriar"):
            rodar("--sessao", "financeiro")


@override_settings(DEBUG=True)
class EstadoDasSessoes(TestCase):
    def acessos(self, email):
        return set(AcessoEspetaculo.objects.filter(membro__usuario__email=email)
                   .values_list("evento__nome", "perfil"))

    def test_base_comum_festival_publicado_e_equipe_so_na_mostra(self):
        saida = rodar("--sessao", "financeiro", "--participante", "P2")
        self.assertIn("Sessão de financeiro pronta para P2", saida)
        self.assertIn("marina@expressar.test", saida)
        festival = Evento.objects.get(nome__startswith="Festival Expressar 2026")
        self.assertEqual(festival.status, Evento.Status.PUBLICADO)
        self.assertTrue(Kit.objects.filter(evento=festival, nome="Kit Expressar").exists())
        abertas = set(JanelaVenda.objects.filter(evento=festival, estado_manual=JanelaVenda.Manual.ABERTA)
                      .values_list("tipo", flat=True))
        self.assertEqual(abertas, {JanelaVenda.Tipo.KITS, JanelaVenda.Tipo.INGRESSOS})
        self.assertEqual(Pedido.objects.filter(numero__in=[48301, 48302], situacao=Pedido.Situacao.CONFIRMADO).count(), 2)
        mostra = "Mostra de Dança Contemporânea Expressar"
        self.assertEqual({n for n, _ in self.acessos("bruno@expressar.test")}, {mostra})
        self.assertEqual({n for n, _ in self.acessos("eva@expressar.test")}, {mostra})
        self.assertEqual(self.acessos("caio@expressar.test"), {(mostra, Perfil.PORTARIA), (mostra, Perfil.BILHETERIA)})
        self.assertTrue(Usuario.objects.filter(email="marina@expressar.test").exists())
        self.assertEqual(len(mail.outbox), 0)  # os avisos da montagem não saem

    def test_administrador_sem_a_marina(self):
        rodar("--sessao", "administrador")
        self.assertFalse(Usuario.objects.filter(email="marina@expressar.test").exists())
        self.assertFalse(MembroEquipe.objects.filter(usuario__email="marina@expressar.test").exists())

    def test_produtor_com_venda_de_ingressos_do_festival_fechada(self):
        rodar("--sessao", "produtor")
        janela = JanelaVenda.objects.get(evento__nome__startswith="Festival", tipo=JanelaVenda.Tipo.INGRESSOS)
        self.assertEqual(janela.estado_manual, JanelaVenda.Manual.FECHADA)
        from kits import servicos as kits
        from kits.models import Kit
        self.assertTrue(kits.tem_vendas(Kit.objects.get(nome="Kit Expressar")))  # PR7: só o nome muda

    def test_comprador_recebe_email_e_cpf_ficticios_livres(self):
        saida = rodar("--sessao", "comprador", "--participante", "P4")
        p = participante("P4")
        self.assertIn(p["email"], saida)
        self.assertIn(p["cpf"], saida)
        self.assertFalse(Usuario.objects.filter(email=p["email"]).exists())
        self.assertFalse(Usuario.objects.filter(cpf=re.sub(r"\D", "", p["cpf"])).exists())

    def test_portaria_cartoes_e_ingresso_ja_usado(self):
        with tempfile.TemporaryDirectory() as pasta:
            saida = rodar("--sessao", "portaria", "--saida", pasta)
            pagina = (Path(pasta) / "cartoes-portaria.html").read_text(encoding="utf-8")
        ingressos = {i.participante_nome: i for i in Ingresso.objects.filter(item__pedido__numero=48401)}
        self.assertEqual(set(ingressos), {"Joana Teixeira", "Pedro Teixeira", "Luísa Teixeira", "Helena Prates"})
        self.assertTrue(ingressos["Pedro Teixeira"].item.tipo_entrada.eh_meia_entrada)
        self.assertEqual(list(Entrada.objects.filter(ingresso__item__pedido__numero=48401)
                              .values_list("ingresso__participante_nome", flat=True)), ["Luísa Teixeira"])
        self.assertEqual(pagina.count("<svg"), 3)  # A, B e C; a Helena é buscada pelo nome
        for nome in ("Joana Teixeira", "Pedro Teixeira", "Luísa Teixeira"):
            self.assertIn(ingressos[nome].codigo_curto, pagina)
            self.assertIn(ingressos[nome].codigo_curto, saida)
        self.assertIn("Só para o facilitador", pagina)


class VoltarAposConfirmarEmail(TestCase):
    """Validação com pessoas (CO1): quem cria a conta no meio da compra volta para ela ao confirmar o e-mail."""

    def test_confirmar_no_mesmo_navegador_volta_ao_destino(self):
        destino = "/e/qualquer-evento/kit/1/comprar/"
        dados = {"nome": "Pessoa Teste", "email": "p9@validacao.test", "cpf": participante("P9")["cpf"],
                 "celular": "(31) 98765-4321", "senha": "senha-teste-2026", "aceite": "on", "next": destino}
        self.assertRedirects(self.client.post(reverse("criar_conta"), dados), destino, fetch_redirect_response=False)
        link = re.search(r"http://testserver(/conta/confirmar/\S+/)", mail.outbox[0].body).group(1)
        self.assertRedirects(self.client.get(link), destino, fetch_redirect_response=False)
        # Uma segunda abertura do link (ou em outro navegador) cai no carrinho, como antes.
        self.assertRedirects(self.client.get(link), reverse("pedidos:carrinho"))

    def test_link_externo_no_next_nao_vira_destino(self):
        dados = {"nome": "Pessoa Teste", "email": "p8@validacao.test", "cpf": participante("P8")["cpf"],
                 "celular": "(31) 98765-4321", "senha": "senha-teste-2026", "aceite": "on", "next": "https://exemplo.invalid/"}
        self.client.post(reverse("criar_conta"), dados)
        link = re.search(r"http://testserver(/conta/confirmar/\S+/)", mail.outbox[0].body).group(1)
        self.assertRedirects(self.client.get(link), reverse("pedidos:carrinho"))

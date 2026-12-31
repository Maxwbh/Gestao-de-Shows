"""Marco 1, compra com Pix: conta do comprador, carrinho, participantes, cupom,
Pix e pedido gratuito (HU-001, 002, 040, 042, 050, 051, 052, 053, 060, 120, 121)."""
import hashlib
import hmac
import json
import re
from datetime import time, timedelta
from decimal import Decimal
from unittest import mock

from django.conf import settings
from django.core import mail
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from cadastros.models import TextoLegal, VersaoTextoLegal
from contas.cpf import cpf_valido, mascarar
from contas.models import Usuario
from cupons.models import Cupom
from eventos import publicacao
from eventos import servicos as ev
from eventos.models import Evento, JanelaVenda, Sessao
from eventos.servicos import SessaoInformada
from pagamentos import cobranca_api
from pagamentos.models import AvisoPagamento, Cobranca
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi, processar_aviso
from pedidos.models import AceitePolitica, Carrinho, Ingresso, ItemCarrinho, Pedido
from pedidos.tasks import expirar_vencidos
from privacidade.models import Consentimento
from tests.test_eventos import SP
from tests.test_publicacao import ComEvento

CPF = "52998224725"
SENHA = "senha-forte-123"


class Comprador(ComEvento):
    """Festival publicado, sessão 60 dias à frente (relógio real), Inteira R$ 80 e Meia R$ 40, vendas abertas."""

    def setUp(self):
        self.e = self.evento()
        dia = (timezone.now() + timedelta(days=60)).astimezone(SP).date()
        r = ev.salvar_data_e_local(self.e, [SessaoInformada(dia, time(16, 30), self.unifemm.pk)], {self.unifemm.pk: 520},
                                   timezone.now())
        assert r.ok, r.erros
        self.sessao = Sessao.objects.get(evento_local__evento=self.e)
        self.tipo = self.ingresso()
        self.inteira = self.tipo.tipos_entrada.get(eh_meia_entrada=False)
        self.meia = self.tipo.tipos_entrada.filter(eh_meia_entrada=True).first()
        self.imagem()
        self.conta()
        self.publicar(self.e)

    def publicar(self, evento):
        assert publicacao.publicar(evento, self.adm, timezone.now()) == []
        JanelaVenda.objects.update_or_create(evento=evento, tipo=JanelaVenda.Tipo.INGRESSOS,
                                             defaults={"estado_manual": JanelaVenda.Manual.ABERTA})
        evento.refresh_from_db()

    def comprador(self, email="maria@exemplo.test", confirmado=True, cpf=CPF):
        u = Usuario.objects.create_user(email, SENHA, nome="Maria Souza", cpf=cpf, celular="31987654321")
        if confirmado:
            Usuario.objects.filter(pk=u.pk).update(email_confirmado_em=timezone.now())
            u.refresh_from_db()
        return u

    def adicionar(self, inteiras=2, meias=1, sessao=None):
        return self.client.post(reverse("pedidos:adicionar", args=[self.e.slug]), {
            "sessao": (sessao or self.sessao).pk,
            f"q-{self.tipo.pk}-{self.inteira.pk}": inteiras,
            f"q-{self.tipo.pk}-{self.meia.pk}": meias,
        })

    def carrinho(self, **dados):
        return self.client.post(reverse("pedidos:carrinho"), dados)

    def continuar(self):
        r = self.carrinho(acao="continuar")
        pedido = Pedido.objects.filter(comprador__email="maria@exemplo.test").order_by("-criado_em").first()
        return r, pedido

    def participantes(self, pedido, **extra):
        dados = {}
        for n, item in enumerate(pedido.itens.order_by("pk")):
            dados[f"nome-{item.pk}"] = f"Participante {n + 1}"
            dados[f"email-{item.pk}"] = f"p{n + 1}@exemplo.test"
        dados.update(extra)
        return self.client.post(reverse("pedidos:participantes", args=[pedido.numero]), dados)

    def ocupados(self):
        return Sessao.objects.values_list("ocupados", flat=True).get(pk=self.sessao.pk)

    def ate_pagamento(self, inteiras=2, meias=1, **cupom):
        self.u = self.comprador()
        self.client.force_login(self.u)
        self.adicionar(inteiras, meias)
        if cupom:
            self.carrinho(acao="cupom", **cupom)
        _, pedido = self.continuar()
        self.participantes(pedido)
        return pedido


class CpfECelular(ComEvento):
    def test_digitos_verificadores(self):
        self.assertTrue(cpf_valido("529.982.247-25"))
        self.assertFalse(cpf_valido("529.982.247-24"))
        self.assertFalse(cpf_valido("111.111.111-11"))
        self.assertFalse(cpf_valido("1234"))
        self.assertEqual(mascarar(CPF), "***.982.247-**")


class CriarContaETela(ComEvento):
    def dados(self, **kw):
        return {"nome": "Maria Souza", "email": "Maria@Exemplo.test", "cpf": "529.982.247-25", "celular": "(31) 98765-4321",
                "senha": SENHA, "aceite": "on", **kw}

    def test_cria_conta_com_aceites_entra_e_envia_confirmacao(self):
        r = self.client.post(reverse("criar_conta") + "?next=/carrinho/", {**self.dados(), "next": "/carrinho/"})
        self.assertRedirects(r, "/carrinho/")
        u = Usuario.objects.get(email="maria@exemplo.test")
        self.assertEqual((u.cpf, u.celular, u.email_confirmado_em), (CPF, "31987654321", None))
        self.assertEqual(int(self.client.session["_auth_user_id"]), u.pk)
        tipos = dict(Consentimento.objects.filter(usuario=u).values_list("tipo", "concedido"))
        self.assertEqual(tipos, {"termos": True, "privacidade": True, "marketing_email": False})
        self.assertEqual(len(mail.outbox), 1)
        link = re.search(r"http://testserver(/conta/confirmar/\S+/)", mail.outbox[0].body).group(1)
        self.assertRedirects(self.client.get(link), reverse("pedidos:carrinho"))
        u.refresh_from_db()
        self.assertIsNotNone(u.email_confirmado_em)

    def test_cpf_invalido_ou_repetido_e_aceite_obrigatorio(self):
        r = self.client.post(reverse("criar_conta"), self.dados(cpf="529.982.247-24", aceite=""))
        self.assertContains(r, "CPF inválido. Confira os números.")
        self.assertContains(r, "Marque o aceite para criar a conta.")
        Usuario.objects.create_user("outra@exemplo.test", SENHA, nome="Outra", cpf=CPF)
        r = self.client.post(reverse("criar_conta"), self.dados())
        self.assertContains(r, "Este CPF já tem uma conta.")
        self.assertFalse(Usuario.objects.filter(email="maria@exemplo.test").exists())

    def test_cpf_explicado_no_campo_novidades_opcional_e_dados_mantidos_no_erro(self):
        tela = self.client.get(reverse("criar_conta"))
        self.assertContains(tela, 'aria-describedby="cpf-ajuda"')
        self.assertContains(tela, "Nenhuma tela de compra pede o CPF de novo.")
        self.assertContains(tela, "Quero receber novidades por e-mail (opcional)")
        self.assertContains(tela, 'aria-label="Mostrar senha"')
        self.assertContains(tela, "<legend>Obrigatório</legend>")
        self.assertContains(tela, ">Criar conta</button>")
        r = self.client.post(reverse("criar_conta"), self.dados(cpf="529.982.247-24"))
        self.assertContains(r, 'value="Maria Souza"')
        self.assertContains(r, 'value="(31) 98765-4321"')
        self.assertContains(r, "digite a senha de novo")
        self.assertNotContains(r, SENHA)

    def test_link_de_confirmacao_adulterado(self):
        r = self.client.get(reverse("confirmar_email", args=["abc:def"]))
        self.assertContains(r, "Link inválido.", status_code=400)


class EntrarComBloqueio(ComEvento):
    def setUp(self):
        self.u = Usuario.objects.create_user("maria@exemplo.test", SENHA, nome="Maria")

    def entrar(self, senha):
        return self.client.post(reverse("login"), {"username": "maria@exemplo.test", "password": senha})

    def test_cinco_erros_bloqueiam_por_15_minutos(self):
        for _ in range(4):
            self.assertContains(self.entrar("errada"), "E-mail ou senha incorretos.")
        self.assertContains(self.entrar("errada"), "Muitas tentativas. Tente de novo em 15 minutos")
        self.assertContains(self.entrar(SENHA), "Muitas tentativas.")
        self.u.refresh_from_db()
        self.assertGreater(self.u.bloqueado_ate, timezone.now() + timedelta(minutes=14))
        Usuario.objects.filter(pk=self.u.pk).update(bloqueado_ate=timezone.now() - timedelta(seconds=1))
        self.assertRedirects(self.entrar(SENHA), reverse("inicio"), fetch_redirect_response=False)
        self.u.refresh_from_db()
        self.assertEqual((self.u.tentativas_login_invalidas, self.u.bloqueado_ate), (0, None))

    def test_redefinir_senha_com_link_de_uma_hora(self):
        self.assertEqual(settings.PASSWORD_RESET_TIMEOUT, 3600)
        self.client.post(reverse("password_reset"), {"email": "maria@exemplo.test"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("vale por 1 hora", mail.outbox[0].body)
        link = re.search(r"http://testserver(/senha/\S+/)", mail.outbox[0].body).group(1)
        form = self.client.get(link, follow=True)
        self.assertContains(form, "Nova senha")
        nova = "outra-senha-forte-456"
        r = self.client.post(form.redirect_chain[-1][0], {"new_password1": nova, "new_password2": nova})
        self.assertRedirects(r, reverse("password_reset_complete"))
        self.assertContains(self.client.get(link, follow=True), "expirou ou já foi usado")


class Vitrine(Comprador):
    def test_lista_publicos_com_sessao_futura(self):
        oculto = self.evento("Ensaio aberto")
        Evento.objects.filter(pk=oculto.pk).update(status=Evento.Status.PUBLICADO, visibilidade=Evento.Visibilidade.PRIVADO)
        r = self.client.get(reverse("inicio"))
        self.assertContains(r, "Festival Expressar 2026")
        self.assertNotContains(r, "Ensaio aberto")

    def test_busca_por_evento_local_ou_cidade(self):
        """Revisão de UX, lote 4: busca na vitrine, com contagem e Limpar busca."""
        r = self.client.get(reverse("inicio"))
        self.assertContains(r, 'id="busca" name="q"')
        self.assertContains(r, "UNIFEMM")
        for termo in ("festival", "unifemm", "sete lagoas"):
            r = self.client.get(reverse("inicio"), {"q": termo})
            self.assertContains(r, "Festival Expressar 2026")
            self.assertContains(r, "1 evento para")
            self.assertContains(r, "Limpar busca")
        r = self.client.get(reverse("inicio"), {"q": "rock"})
        self.assertNotContains(r, "Festival Expressar 2026")
        self.assertContains(r, "0 eventos para “rock”")
        self.assertContains(r, "Nenhum evento encontrado.")

    def test_cartao_mostra_preco_e_disponibilidade(self):
        """Plano de UX, D1: a vitrine diz quanto custa e se está acabando, só com a venda aberta."""
        self.assertContains(self.client.get(reverse("inicio")), "A partir de R$ 40,00")
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=510)
        self.assertContains(self.client.get(reverse("inicio")), "Últimos ingressos")
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=520)
        self.assertContains(self.client.get(reverse("inicio")), "Esgotado")
        JanelaVenda.objects.filter(evento=self.e).update(estado_manual=JanelaVenda.Manual.FECHADA)
        r = self.client.get(reverse("inicio"))
        self.assertNotContains(r, "A partir de R$")
        self.assertContains(r, "Vendas em breve")


class PaginaECarrinho(Comprador):
    def test_pagina_com_quadro_de_compra(self):
        r = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertContains(r, "Adicionar ao carrinho")
        self.assertContains(r, "R$ 80,00")
        self.assertContains(r, "R$ 40,00")
        # Celular: Escolher ingressos logo abaixo do título, com o menor preço (lote 4).
        self.assertContains(r, '<a class="botao" href="#ingressos-titulo">Escolher ingressos</a>')
        self.assertContains(r, "a partir de R$ 40,00")
        self.assertLess(r.content.index(b"atalho-ingressos"), r.content.index(b"sessoes-linhas"))
        self.assertFalse(r.context["venda_varios_locais"])

    def test_sessoes_em_locais_diferentes_mostram_o_local(self):
        """Plano de UX, D1: com dois locais, a escolha da sessão diz onde é cada uma."""
        dia = (timezone.now() + timedelta(days=61)).astimezone(SP).date()
        atual = SessaoInformada(self.sessao.inicio.astimezone(SP).date(), time(16, 30), self.unifemm.pk, id=self.sessao.pk)
        r = ev.salvar_data_e_local(self.e, [atual, SessaoInformada(dia, time(19, 0), self.sede.pk)],
                                   {self.unifemm.pk: 520, self.sede.pk: 100}, timezone.now())
        assert r.ok, r.erros
        r = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertContains(r, " · UNIFEMM — Auditório principal, Sete Lagoas")
        self.assertContains(r, " · Sede da Expressar")

    def test_vendas_fechadas_sem_compra(self):
        JanelaVenda.objects.filter(evento=self.e).update(estado_manual=JanelaVenda.Manual.FECHADA)
        r = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertNotContains(r, "Adicionar ao carrinho")
        self.assertContains(r, "A compra abre quando as vendas de ingressos começarem.")
        self.assertRedirects(self.adicionar(), reverse("pagina_evento", args=[self.e.slug]))
        self.assertFalse(ItemCarrinho.objects.exists())

    def test_visitante_monta_o_carrinho_sem_reservar(self):
        self.assertRedirects(self.adicionar(2, 1), reverse("pedidos:carrinho"))
        r = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(r, "3 ingressos")
        self.assertContains(r, "R$ 200,00")
        self.assertContains(r, "Os lugares só ficam reservados ao continuar, por 5 min.")
        self.assertEqual(self.ocupados(), 0)

    def test_limite_por_pedido(self):
        self.adicionar(5, 1)
        r = self.adicionar(1, 0)
        self.assertRedirects(r, reverse("pagina_evento", args=[self.e.slug]))
        self.assertEqual(ItemCarrinho.objects.count(), 6)

    def test_continuar_pede_login_e_o_carrinho_vai_para_a_conta(self):
        self.adicionar(2, 1)
        r = self.carrinho(acao="continuar")
        self.assertRedirects(r, reverse("login") + "?next=%2Fcarrinho%2F&motivo=continuar", fetch_redirect_response=False)
        self.assertContains(self.client.get(r.url), "Entre para continuar a compra")
        self.comprador()
        r = self.client.post(r.url, {"username": "maria@exemplo.test", "password": SENHA, "next": "/carrinho/"})
        self.assertRedirects(r, "/carrinho/", fetch_redirect_response=False)
        carrinho = Carrinho.objects.get(usuario__email="maria@exemplo.test")
        self.assertEqual(carrinho.itens.count(), 3)
        self.assertEqual(Carrinho.objects.count(), 1)

    def test_cupom_do_visitante_volta_preenchido(self):
        self.adicionar(1, 0)
        r = self.carrinho(acao="cupom", codigo="EXPR10")
        self.assertIn("motivo=cupom", r.url)
        self.client.force_login(self.comprador())
        tela = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(tela, 'value="EXPR10"')
        self.assertContains(tela, "ainda não foi aplicado")

    def test_entrar_pelo_cupom_mostra_a_compra_e_aplica_o_cupom_ao_voltar(self):
        Cupom.objects.create(codigo="EXPR10", origem="promocional", tipo_desconto="percentual",
                             valor_desconto=Decimal("10"), vale_para=Cupom.ValePara.SO_INTEIRA).eventos.add(self.e)
        self.adicionar(2, 1)
        r = self.carrinho(acao="cupom", codigo="expr10")
        tela = self.client.get(r.url)
        self.assertContains(tela, "Entre para continuar a compra")
        self.assertContains(tela, f"<strong>{self.e.nome}</strong>")
        self.assertContains(tela, "3 ingressos")
        self.assertContains(tela, "Cupom <strong>EXPR10</strong> guardado")
        self.assertContains(tela, "Entrar e voltar à compra")
        self.assertContains(tela, "/senha/?motivo=cupom&amp;next=/carrinho/")
        self.assertContains(tela, "/criar-conta/?motivo=cupom&amp;next=/carrinho/")
        self.comprador()
        r = self.client.post(r.url, {"username": "maria@exemplo.test", "password": SENHA, "next": "/carrinho/"}, follow=True)
        self.assertContains(r, "Cupom EXPR10 aplicado a 2 ingressos.")
        self.assertEqual(ItemCarrinho.objects.filter(codigo_cupom="EXPR10").count(), 2)
        self.assertContains(r, '<strong>EXPR10</strong><small class="apoio">')  # só o saldo; o resto está nas linhas
        self.assertContains(r, "ingressos com desconto")

    def test_cupom_que_nao_vale_fica_no_campo_e_diz_que_nao_foi_aplicado(self):
        self.adicionar(1, 0)
        self.carrinho(acao="cupom", codigo="NAOEXISTE")
        self.client.force_login(self.comprador())
        tela = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(tela, "O cupom NAOEXISTE ainda não foi aplicado")
        self.assertContains(tela, 'value="NAOEXISTE"')

    def test_carrinho_vazio_explica_antes_de_entrar(self):
        tela = self.client.get(reverse("login") + "?next=/carrinho/&motivo=continuar")
        self.assertContains(tela, "Seu carrinho está vazio: a seleção deste navegador expirou")

    def test_criar_conta_e_recuperar_senha_mantem_a_compra(self):
        self.adicionar(1, 0)
        tela = self.client.get(reverse("criar_conta") + "?next=/carrinho/&motivo=continuar")
        self.assertContains(tela, "Criar conta e voltar à compra")
        self.assertContains(tela, f"<strong>{self.e.nome}</strong>")
        self.client.get(reverse("password_reset") + "?next=/carrinho/&motivo=continuar")
        tela = self.client.get(reverse("password_reset_complete"))
        self.assertContains(tela, "Entrar e voltar à compra")
        self.assertContains(tela, "next=/carrinho/")

    def test_email_nao_confirmado_nao_continua(self):
        self.client.force_login(self.comprador(confirmado=False))
        self.adicionar(1, 0)
        r = self.carrinho(acao="continuar")
        self.assertContains(self.client.get(r.url), "Confirme seu e-mail para continuar.")
        self.assertFalse(Pedido.objects.exists())


class CupomNoCarrinho(Comprador):
    def setUp(self):
        super().setUp()
        self.cupom = Cupom.objects.create(codigo="EXPR10", origem="promocional", tipo_desconto="percentual",
                                          valor_desconto=Decimal("10"), vale_para=Cupom.ValePara.SO_INTEIRA)
        self.cupom.eventos.add(self.e)
        self.client.force_login(self.comprador())
        self.adicionar(2, 1)

    def test_um_cupom_por_ingresso_so_nos_elegiveis(self):
        r = self.carrinho(acao="cupom", codigo="expr10")
        tela = self.client.get(r.url)
        self.assertContains(tela, "Cupom EXPR10 aplicado a 2 ingressos.")
        self.assertContains(tela, "R$ 184,00")
        _, pedido = self.continuar()
        self.assertEqual((pedido.subtotal, pedido.desconto, pedido.total), (Decimal("200"), Decimal("16"), Decimal("184")))
        self.cupom.refresh_from_db()
        self.assertEqual(self.cupom.usos_feitos, 2)

    def test_codigo_do_link_aplicado_a_mao_nao_repete_aviso(self):
        """3.1ª revisão de UX: o link de Meus kits guarda o código; aplicar à mão antes de abrir o carrinho
        dava "aplicado" e "não aplicado" juntos."""
        sessao = self.client.session
        sessao["codigo_cupom"] = "EXPR10"
        sessao.save()
        r = self.carrinho(acao="cupom", codigo="expr10")
        self.assertNotIn("codigo_cupom", self.client.session)
        tela = self.client.get(r.url)
        self.assertContains(tela, "Cupom EXPR10 aplicado a 2 ingressos.")
        self.assertNotContains(tela, "ainda não foi aplicado")

    def test_codigo_inexistente(self):
        r = self.carrinho(acao="cupom", codigo="NADA")
        tela = self.client.get(r.url)
        # O erro fica junto do campo, no resumo, com o código digitado (lote 4).
        self.assertContains(tela, '<p class="erro" id="cupom-erro" role="alert">Cupom não encontrado.</p>')
        self.assertContains(tela, 'value="NADA"')
        self.assertContains(tela, '<details class="cupom-resumo" id="cupom" open>')
        self.assertNotContains(self.client.get(r.url), "cupom-erro")

    def test_cupom_dentro_do_resumo_antes_do_total(self):
        tela = self.client.get(reverse("pedidos:carrinho"))
        html = tela.content.decode()
        self.assertContains(tela, '<details class="cupom-resumo" id="cupom">')
        self.assertLess(html.index('id="resumo-titulo"'), html.index("Tenho um cupom"))
        self.assertLess(html.index("Tenho um cupom"), html.index('<dt class="total">'))

    def test_cupom_esgotado_ao_continuar_sai_e_mostra_o_total(self):
        Cupom.objects.filter(pk=self.cupom.pk).update(limite_usos=5)
        self.carrinho(acao="cupom", codigo="EXPR10")
        Cupom.objects.filter(pk=self.cupom.pk).update(usos_feitos=5)
        r, pedido = self.continuar()
        self.assertIsNone(pedido)
        tela = self.client.get(r.url)
        self.assertContains(tela, "Cupom esgotado. O cupom saiu do carrinho; confira o novo total.")
        self.assertContains(tela, "R$ 200,00")
        self.assertFalse(ItemCarrinho.objects.exclude(codigo_cupom="").exists())
        self.assertEqual(self.ocupados(), 0)


class ReservaEParticipantes(Comprador):
    def setUp(self):
        super().setUp()
        self.u = self.comprador()
        self.client.force_login(self.u)
        self.adicionar(2, 1)

    def test_continuar_reserva_e_esvazia_o_carrinho(self):
        r, pedido = self.continuar()
        self.assertRedirects(r, reverse("pedidos:participantes", args=[pedido.numero]))
        self.assertEqual(pedido.situacao, Pedido.Situacao.RESERVADO)
        self.assertAlmostEqual(pedido.reserva_expira_em, timezone.now() + timedelta(minutes=5), delta=timedelta(seconds=30))
        self.assertEqual(self.ocupados(), 3)
        self.assertFalse(ItemCarrinho.objects.exists())
        tela = self.client.get(r.url)
        self.assertContains(tela, "Seus ingressos estão reservados")
        self.assertContains(tela, 'value="Maria Souza"')
        self.assertContains(tela, 'value="maria@exemplo.test"')
        self.assertContains(tela, f"{self.meia.nome}: leve o documento")

    def test_nome_e_email_obrigatorios_e_politica_aceita(self):
        politica = VersaoTextoLegal.objects.create(tipo=TextoLegal.POLITICA_EVENTO, versao=1, titulo="Política do evento",
                                                   texto="Sem reembolso após 7 dias.", situacao="publicada")
        _, pedido = self.continuar()
        url = reverse("pedidos:participantes", args=[pedido.numero])
        primeiro = pedido.itens.order_by("pk").first()
        r = self.client.post(url, {f"nome-{primeiro.pk}": "Maria", f"email-{primeiro.pk}": "maria@"})
        self.assertContains(r, "Informe o nome do participante.")
        self.assertContains(r, "E-mail inválido.")
        self.assertContains(r, "Marque o aceite das políticas para continuar.")
        # Resumo no alto aponta o ingresso e o campo; o que foi digitado continua na tela.
        self.assertContains(r, 'class="resumo-erros"')
        self.assertContains(r, f'<a href="#email-{primeiro.pk}">Confira o e-mail do participante do ingresso 1</a>', html=True)
        self.assertContains(r, "Informe o nome do participante do ingresso 2")
        self.assertContains(r, '<a href="#aceite-politicas">')
        self.assertContains(r, 'value="maria@"')
        corpo = r.content.decode()
        self.assertLess(corpo.index("Li e aceito a política"), corpo.index("Ir para pagamento"))
        r = self.participantes(pedido, **{"aceite-politicas": "1"})
        self.assertRedirects(r, reverse("pedidos:pagamento", args=[pedido.numero]))
        self.assertEqual(list(pedido.itens.order_by("pk").values_list("participante_nome", flat=True)),
                         ["Participante 1", "Participante 2", "Participante 3"])
        self.assertTrue(AceitePolitica.objects.filter(pedido=pedido, versao=politica).exists())

    def test_pagamento_sem_participantes_volta(self):
        _, pedido = self.continuar()
        r = self.client.get(reverse("pedidos:pagamento", args=[pedido.numero]))
        self.assertRedirects(r, reverse("pedidos:participantes", args=[pedido.numero]))

    def test_voltar_desfaz_a_reserva_e_devolve_ao_carrinho(self):
        _, pedido = self.continuar()
        r = self.client.post(reverse("pedidos:participantes", args=[pedido.numero]), {"acao": "voltar"})
        self.assertRedirects(r, reverse("pedidos:carrinho"))
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CANCELADO)
        self.assertEqual(self.ocupados(), 0)
        self.assertEqual(ItemCarrinho.objects.filter(carrinho__usuario=self.u).count(), 3)

    def test_reserva_vencida_devolve_lugares_e_pode_refazer(self):
        _, pedido = self.continuar()
        Pedido.objects.filter(pk=pedido.pk).update(reserva_expira_em=timezone.now() - timedelta(seconds=1))
        r = self.client.get(reverse("pedidos:participantes", args=[pedido.numero]))
        self.assertContains(r, "Sua reserva expirou")
        self.assertEqual(self.ocupados(), 0)
        r = self.client.post(reverse("pedidos:pedido", args=[pedido.numero]), {"acao": "refazer"})
        self.assertRedirects(r, reverse("pedidos:carrinho"))
        self.assertEqual(ItemCarrinho.objects.filter(carrinho__usuario=self.u).count(), 3)

    def test_tarefa_expira_os_vencidos(self):
        _, pedido = self.continuar()
        Pedido.objects.filter(pk=pedido.pk).update(reserva_expira_em=timezone.now() - timedelta(seconds=1))
        self.assertEqual(expirar_vencidos(), 1)
        self.assertEqual(self.ocupados(), 0)
        self.assertEqual(expirar_vencidos(), 0)

    @override_settings(COBRANCA_API="on", COBRANCA_API_URL="https://cobranca.invalid", COBRANCA_API_TOKEN="",
                       COBRANCA_CHAVE_PIX="")
    def test_sem_conta_de_recebimento_a_reserva_vence_sem_erro(self):
        """Produção sem token nem chave Pix: a tarefa de 1 em 1 min e as telas do comprador não quebram."""
        _, pedido = self.continuar()
        self.assertEqual(self.client.get(reverse("pedidos:meus_ingressos")).status_code, 200)
        resp = self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Cobranca.objects.filter(pedido=pedido).exists())
        Pedido.objects.filter(pk=pedido.pk).update(reserva_expira_em=timezone.now() - timedelta(seconds=1))
        with self.assertLogs("pagamentos.cobranca_api", "WARNING"):
            self.assertEqual(expirar_vencidos(), 1)
        self.assertEqual(self.ocupados(), 0)

    def test_pedido_de_outra_pessoa_nao_abre(self):
        _, pedido = self.continuar()
        self.client.force_login(self.comprador("outra@exemplo.test", cpf="11144477735"))
        self.assertEqual(self.client.get(reverse("pedidos:participantes", args=[pedido.numero])).status_code, 404)


class ApiQueRecusa(cobranca_api.ApiSimulada):
    def criar_pix(self, txid, valor, expira_em):
        raise RecusaDaApi("400 chave inválida")


class ApiQueDemora(cobranca_api.ApiSimulada):
    def criar_pix(self, txid, valor, expira_em):
        raise FalhaTemporaria("timeout")


class PagarComPix(Comprador):
    def test_gera_o_pix_com_qr_e_copia_e_cola(self):
        pedido = self.ate_pagamento()
        url = reverse("pedidos:pagamento", args=[pedido.numero])
        tela = self.client.get(url)
        self.assertContains(tela, "Gerar Pix")
        self.assertContains(tela, "R$ 200,00")
        r = self.client.post(url, {"acao": "pix"})
        self.assertRedirects(r, url)
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.AGUARDANDO_PAGAMENTO)
        self.assertAlmostEqual(pedido.pagamento_expira_em, timezone.now() + timedelta(minutes=15), delta=timedelta(seconds=30))
        cobranca = Cobranca.objects.get(pedido=pedido)
        self.assertEqual((cobranca.situacao, cobranca.valor_cobrado), ("criada", Decimal("200")))
        self.assertTrue(cobranca.pix_copia_e_cola.startswith("000201"))
        self.assertIn("5406200.00", cobranca.pix_copia_e_cola)
        tela = self.client.get(url)
        self.assertContains(tela, "Aguardando pagamento")
        self.assertContains(tela, "QR Code do Pix")
        self.assertContains(tela, "Copiar código Pix")
        self.assertContains(tela, "icone-copiado")  # copy vira check ao copiar (30/12/2026)
        self.assertContains(tela, 'title="Atualizar a situação do pagamento"')
        self.assertContains(tela, cobranca.pix_copia_e_cola)
        self.assertNotContains(tela, "Simular pagamento")

    def test_aviso_do_banco_confirma_e_a_tela_muda_sozinha(self):
        pedido = self.ate_pagamento()
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        situacao = reverse("pedidos:situacao", args=[pedido.numero])
        self.assertContains(self.client.get(situacao), "Aguardando pagamento")
        cobranca = Cobranca.objects.get(pedido=pedido)
        self.assertEqual(processar_aviso("ev-1", cobranca.id_externo, Decimal("200"), {}, timezone.now()), "processado")
        r = self.client.get(situacao)
        self.assertEqual((r.status_code, r["HX-Redirect"]), (204, reverse("pedidos:pedido", args=[pedido.numero])))
        tela = self.client.get(r["HX-Redirect"])
        self.assertContains(tela, "Compra confirmada")
        self.assertContains(tela, f"Pedido #{pedido.numero}")
        self.assertContains(tela, "<strong>Participante 3</strong>")
        # A mensagem segue a situação real: aqui os 3 ainda estão em emissão.
        self.assertContains(tela, "Os 3 ingressos estão sendo emitidos.")
        self.assertContains(tela, "Ver meus ingressos")
        self.assertContains(tela, "icone-titulo icone-ok")  # circle-check do padrão no título (30/12/2026)
        self.assertNotContains(tela, "sinal-ok")
        # Com parte emitida, a tela diz quantos estão prontos; com todos, que estão prontos.
        ingressos = list(Ingresso.objects.filter(item__pedido=pedido).order_by("pk"))
        Ingresso.objects.filter(pk=ingressos[0].pk).update(situacao="disponivel")
        self.assertContains(self.client.get(r["HX-Redirect"]), "1 de 3 ingressos prontos; os outros 2 estão sendo emitidos")
        Ingresso.objects.filter(item__pedido=pedido).update(situacao="disponivel")
        tela_pronta = self.client.get(r["HX-Redirect"])
        self.assertContains(tela_pronta, "Seus 3 ingressos estão prontos.")
        self.assertNotContains(tela_pronta, "sendo emitido")
        self.assertEqual(Ingresso.objects.filter(item__pedido=pedido).count(), 3)
        self.assertEqual(Ingresso.objects.filter(item__pedido=pedido, eh_meia=True).count(), 1)
        meus = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(meus, f"Ver pedido #{pedido.numero}")  # no menu ⋮ de cada ingresso
        self.assertContains(meus, "3 ingressos disponíveis")

    def test_recusa_do_banco_mostra_tentar_de_novo(self):
        pedido = self.ate_pagamento()
        with mock.patch("pedidos.views.obter_api_opcional", ApiQueRecusa):
            r = self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        self.assertContains(r, "Não foi possível gerar o Pix.")
        self.assertContains(r, "Tentar de novo")
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.RESERVADO)
        self.assertEqual(Cobranca.objects.get(pedido=pedido).situacao, "falhou")

    def test_banco_sem_resposta_repete_o_mesmo_txid(self):
        pedido = self.ate_pagamento()
        url = reverse("pedidos:pagamento", args=[pedido.numero])
        with mock.patch("pedidos.views.obter_api_opcional", ApiQueDemora):
            r = self.client.post(url, {"acao": "pix"})
        self.assertContains(r, "Gerando o Pix…")
        txid = Cobranca.objects.get(pedido=pedido).id_externo
        self.client.post(url, {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        self.assertEqual((cobranca.id_externo, cobranca.situacao, cobranca.tentativas), (txid, "criada", 2))

    def test_sem_conta_de_recebimento_nao_gera(self):
        pedido = self.ate_pagamento()
        type(self).conta_off()
        r = self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"}, follow=True)
        self.assertContains(r, "Pagamento indisponível no momento.")
        self.assertFalse(Cobranca.objects.exists())

    @staticmethod
    def conta_off():
        from configuracoes.models import ContaRecebimento
        ContaRecebimento.objects.update(situacao=ContaRecebimento.Situacao.NAO_CONFIGURADA)

    def test_pix_na_tela_sem_comentario_e_com_copiar_antes_do_qr(self):
        pedido = self.ate_pagamento()
        url = reverse("pedidos:pagamento", args=[pedido.numero])
        self.client.post(url, {"acao": "pix"})
        tela = self.client.get(url).content.decode()
        self.assertNotIn("comment", tela)
        self.assertNotIn("HX-Redirect", tela)
        self.assertLess(tela.index("data-copiar"), tela.index('class="qr-pix"'))
        self.assertIn("compra-grade pagar-primeiro", tela)

    def test_pix_vencido_expira_e_devolve(self):
        pedido = self.ate_pagamento()
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        Pedido.objects.filter(pk=pedido.pk).update(pagamento_expira_em=timezone.now() - timedelta(seconds=1))
        self.assertContains(self.client.get(reverse("pedidos:pagamento", args=[pedido.numero])), "Sua reserva expirou")
        self.assertEqual(self.ocupados(), 0)
        self.assertEqual(Cobranca.objects.get(pedido=pedido).situacao, "expirada")

    @override_settings(DEBUG=True)
    def test_simular_pagamento_em_desenvolvimento(self):
        pedido = self.ate_pagamento(1, 0)
        url = reverse("pedidos:pagamento", args=[pedido.numero])
        self.client.post(url, {"acao": "pix"})
        self.assertContains(self.client.get(url), "Simular pagamento")
        r = self.client.post(url, {"acao": "simular"})
        self.assertRedirects(r, reverse("pedidos:pedido", args=[pedido.numero]))
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CONFIRMADO)


@override_settings(COBRANCA_AVISO_SEGREDO="segredo-de-teste")
class AvisoAssinado(Comprador):
    """Evento no formato do gateway Cobranca-API (X-Signature: sha256=…)."""

    def enviar(self, corpo, assinatura=None):
        bruto = json.dumps(corpo, separators=(",", ":")).encode()
        assinatura = assinatura or "sha256=" + hmac.new(b"segredo-de-teste", bruto, hashlib.sha256).hexdigest()
        return self.client.post(reverse("aviso_pix"), bruto, content_type="application/json", HTTP_X_SIGNATURE=assinatura)

    def liquidado(self, txid, **extra):
        return {"event": "pix.atualizada", "id": txid, "status": "liquidado", "valor": "80.00", "confirmado": True} | extra

    def com_pix(self):
        pedido = self.ate_pagamento(1, 0)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        return pedido, Cobranca.objects.get(pedido=pedido).id_externo

    def test_confirma_com_assinatura_e_ignora_repetido(self):
        pedido, txid = self.com_pix()
        self.assertEqual(self.enviar(self.liquidado(txid)).json(), {"resultado": "processado"})
        self.assertEqual(self.enviar(self.liquidado(txid)).json(), {"resultado": "processado"})
        self.assertEqual(AvisoPagamento.objects.count(), 1)
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CONFIRMADO)

    def test_nao_liquidado_ou_banco_discorda_e_ignorado(self):
        pedido, txid = self.com_pix()
        for corpo in (self.liquidado(txid, status="pendente"), self.liquidado(txid, confirmado=False),
                      self.liquidado(txid, event="cobranca.atualizada"), {"event": "duplicado", "raw": {"banco": "c6"}}):
            self.assertEqual(self.enviar(corpo).json(), {"resultado": "ignorado"})
        # checkout.* procura o id do link do cartão (HU-054): o txid de um Pix não é link.
        self.assertEqual(self.enviar(self.liquidado(txid, event="checkout.atualizado")).status_code, 404)
        self.assertFalse(AvisoPagamento.objects.exists())
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.AGUARDANDO_PAGAMENTO)

    def test_valor_diferente_fica_divergente(self):
        pedido, txid = self.com_pix()
        self.assertEqual(self.enviar(self.liquidado(txid, valor="8.00")).json(), {"resultado": "divergente"})
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.AGUARDANDO_PAGAMENTO)

    def test_assinatura_invalida_nao_grava(self):
        r = self.enviar(self.liquidado("x"), assinatura="sha256=00")
        self.assertEqual(r.status_code, 401)
        self.assertFalse(AvisoPagamento.objects.exists())

    @override_settings(COBRANCA_AVISO_SEGREDO="")
    def test_sem_segredo_recusa(self):
        self.assertEqual(self.enviar(self.liquidado("x"), assinatura="sha256=00").status_code, 503)


class PedidoGratuito(Comprador):
    def test_cupom_de_100_confirma_sem_pagamento(self):
        cupom = Cupom.objects.create(codigo="CORTESIA", origem="promocional", tipo_desconto="gratuito")
        cupom.eventos.add(self.e)
        pedido = self.ate_pagamento(1, 0, codigo="CORTESIA")
        url = reverse("pedidos:pagamento", args=[pedido.numero])
        tela = self.client.get(url)
        self.assertContains(tela, "Total de R$ 0,00: não é preciso pagar.")
        self.assertNotContains(tela, "Gerar Pix")
        self.assertContains(tela, "<h1>Confirmação</h1>", html=False)
        self.assertContains(tela, 'aria-current="step">\n    <span class="passo-n" aria-hidden="true">3</span>'
                                  '<span class="passo-nome">Confirmação</span>', html=False)
        r = self.client.post(url, {"acao": "confirmar"})
        self.assertRedirects(r, reverse("pedidos:pedido", args=[pedido.numero]))
        self.assertContains(self.client.get(r.url), "pedido gratuito")
        pedido.refresh_from_db()
        self.assertEqual((pedido.situacao, pedido.total), (Pedido.Situacao.CONFIRMADO, Decimal("0")))
        self.assertEqual(Ingresso.objects.filter(item__pedido=pedido).count(), 1)
        self.assertEqual(cupom.usos.get().situacao, "confirmado")
        # Repetir a confirmação devolve o mesmo pedido, sem novos ingressos (HU-120).
        self.assertRedirects(self.client.post(url, {"acao": "confirmar"}), reverse("pedidos:pedido", args=[pedido.numero]))
        self.assertEqual(Ingresso.objects.filter(item__pedido=pedido).count(), 1)

    def test_pago_nao_confirma_como_gratuito(self):
        pedido = self.ate_pagamento(1, 0)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "confirmar"})
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.RESERVADO)


class CodigoPix(ComEvento):
    def test_crc_do_br_code(self):
        self.assertEqual(cobranca_api._crc16("123456789"), "29B1")
        codigo = cobranca_api.br_code("pix@expressar.test", Decimal("80"), "abc123")
        self.assertEqual(codigo[-4:], cobranca_api._crc16(codigo[:-4]))


class CupomNoPagamento(Comprador):
    """Tenho um cupom também na etapa Pagamento, antes de gerar o Pix (HU-052)."""

    def setUp(self):
        super().setUp()
        self.cupom = Cupom.objects.create(codigo="EXPR10", origem="promocional", tipo_desconto="percentual",
                                          valor_desconto=Decimal("10"), vale_para=Cupom.ValePara.SO_INTEIRA)
        self.cupom.eventos.add(self.e)
        self.pedido = self.ate_pagamento(2, 1)
        self.url = reverse("pedidos:pagamento", args=[self.pedido.numero])

    def test_aplicar_e_remover_atualiza_o_total(self):
        self.assertContains(self.client.get(self.url), "Tenho um cupom")
        tela = self.client.post(self.url, {"acao": "cupom", "codigo": "expr10"}, follow=True)
        self.assertContains(tela, "Cupom EXPR10 aplicado a 2 ingressos.")
        self.assertContains(tela, "−R$ 16,00")
        self.pedido.refresh_from_db()
        self.assertEqual((self.pedido.subtotal, self.pedido.desconto, self.pedido.total),
                         (Decimal("200"), Decimal("16"), Decimal("184")))
        self.cupom.refresh_from_db()
        self.assertEqual(self.cupom.usos_feitos, 2)
        tela = self.client.post(self.url, {"acao": "cupom", "codigo": "EXPR10"}, follow=True)
        self.assertContains(tela, "Cupom não disponível para esta compra: vale só na Inteira.")
        tela = self.client.post(self.url, {"acao": "tirar-cupom-EXPR10"}, follow=True)
        self.assertContains(tela, "Cupom EXPR10 removido do pedido (2 ingressos).")
        self.pedido.refresh_from_db()
        self.cupom.refresh_from_db()
        self.assertEqual((self.pedido.desconto, self.pedido.total, self.cupom.usos_feitos), (0, Decimal("200"), 0))
        self.assertEqual(self.pedido.itens.filter(desconto__gt=0).count(), 0)

    def test_codigo_errado_mantem_a_escolha_dos_ingressos(self):
        """5ª revisão de UX (HU-165): marcar só um, errar o código e voltar com a mesma escolha."""
        inteira1, inteira2, _ = self.pedido.itens.order_by("pk")
        tela = self.client.post(self.url, {"acao": "cupom", "codigo": "NAOEXISTE", "escolher": "1",
                                           "itens": [str(inteira2.pk)]}, follow=True).content.decode()
        self.assertIn("A sua escolha foi mantida. Confira antes de aplicar.", tela)
        self.assertIn(f'value="{inteira2.pk}" checked', tela)
        self.assertNotIn(f'value="{inteira1.pk}" checked', tela)
        self.assertIn("<details class=\"escolher-ingressos\" data-escolher-ingressos open>", tela)
        tela = self.client.get(self.url).content.decode()  # a escolha guardada vale uma vez só
        self.assertNotIn("A sua escolha foi mantida", tela)

    def test_escolher_o_ingresso_do_cupom_no_pagamento(self):
        """Plano de UX, D3: no Pagamento, também um cupom por ingresso, com remoção individual."""
        inteira1, inteira2, meia = self.pedido.itens.order_by("pk")
        tela = self.client.post(self.url, {"acao": "cupom", "codigo": "EXPR10"}, follow=True)
        self.assertContains(tela, "Aplicar a todos os ingressos elegíveis")
        self.assertContains(tela, "2 de 3 ingressos com desconto")
        tela = self.client.post(self.url, {"acao": f"tirar-do-ingresso-{inteira1.pk}"}, follow=True)
        self.assertContains(tela, "Desconto removido deste ingresso")
        self.assertContains(tela, "1 de 3 ingressos com desconto")
        self.assertContains(tela, "Sem cupom: você tirou o desconto deste ingresso")
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.total, Decimal("192"))
        self.cupom.refresh_from_db()
        self.assertEqual(self.cupom.usos_feitos, 1)
        # Aplicar a todos não devolve o cupom ao ingresso de onde ele saiu.
        self.client.post(self.url, {"acao": "cupom", "codigo": "EXPR10"}, follow=True)
        inteira1.refresh_from_db()
        self.assertEqual((inteira1.desconto, inteira1.sem_cupom), (0, True))
        tela = self.client.post(self.url, {"acao": f"cupom-no-{inteira1.pk}", f"codigo-{inteira1.pk}": "EXPR10"}, follow=True)
        self.assertContains(tela, "Cupom EXPR10 aplicado neste ingresso.")
        self.assertContains(tela, "2 de 3 ingressos com desconto")
        tela = self.client.post(self.url, {"acao": f"cupom-no-{inteira2.pk}", f"codigo-{inteira2.pk}": "EXPR10"}, follow=True)
        self.assertContains(tela, "Este ingresso já tem cupom")
        self.pedido.refresh_from_db()
        inteira1.refresh_from_db()
        self.assertEqual((self.pedido.total, inteira1.sem_cupom), (Decimal("184"), False))
        tela = self.client.post(self.url, {"acao": f"cupom-no-{meia.pk}", f"codigo-{meia.pk}": "EXPR10"}, follow=True)
        self.assertContains(tela, "vale só na Inteira")

    def test_codigo_invalido_e_vazio(self):
        self.assertContains(self.client.post(self.url, {"acao": "cupom", "codigo": "NADA"}, follow=True), "Cupom não encontrado.")
        self.assertContains(self.client.post(self.url, {"acao": "cupom", "codigo": ""}, follow=True), "Informe o código do cupom.")

    def test_pagamento_confirmado_confirma_os_usos(self):
        self.client.post(self.url, {"acao": "cupom", "codigo": "EXPR10"})
        self.client.post(self.url, {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=self.pedido)
        self.assertEqual(cobranca.valor_cobrado, Decimal("184"))
        processar_aviso("ev-c", cobranca.id_externo, Decimal("184"), {}, timezone.now())
        self.assertEqual(set(self.pedido.usos_cupom.values_list("situacao", flat=True)), {"confirmado"})

    def test_depois_do_pix_nao_muda(self):
        self.client.post(self.url, {"acao": "pix"})
        self.assertNotContains(self.client.get(self.url), "Tenho um cupom")
        tela = self.client.post(self.url, {"acao": "cupom", "codigo": "EXPR10"}, follow=True)
        self.assertContains(tela, "o Pix já foi gerado")
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.total, Decimal("200"))

    def test_cupom_de_100_vira_confirmar_ingresso(self):
        gratis = Cupom.objects.create(codigo="CORTESIA", origem="promocional", tipo_desconto="gratuito")
        gratis.eventos.add(self.e)
        tela = self.client.post(self.url, {"acao": "cupom", "codigo": "CORTESIA"}, follow=True)
        self.assertContains(tela, "Total de R$ 0,00: não é preciso pagar.")

    def test_reserva_vencida_devolve_os_usos(self):
        self.client.post(self.url, {"acao": "cupom", "codigo": "EXPR10"})
        Pedido.objects.filter(pk=self.pedido.pk).update(reserva_expira_em=timezone.now() - timedelta(seconds=1))
        self.client.get(self.url)
        self.cupom.refresh_from_db()
        self.assertEqual(self.cupom.usos_feitos, 0)

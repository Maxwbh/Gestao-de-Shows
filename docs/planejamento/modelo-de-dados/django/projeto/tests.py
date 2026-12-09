"""Testes das regras que o banco garante (constraints e baixa atômica).

Rodar com PostgreSQL: python manage.py test projeto
"""
from datetime import timedelta
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import F
from django.test import TestCase
from django.utils import timezone

from cadastros.models import CategoriaEvento, Local, TipoEntrada, VersaoTextoLegal
from contas.models import Usuario
from cupons.models import Cupom, UsoCupom
from eventos.models import Evento, EventoLocal, Sessao
from ingressos.models import TipoIngresso
from kits.models import ItemKit, Kit
from pedidos.models import Ingresso, ItemPedido, Pedido
from portaria.models import Entrada, Leitor


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.agora = timezone.now()
        cls.adm = Usuario.objects.create(nome="Ana", email="ana@expressar.test")
        cls.comprador = Usuario.objects.create(nome="Maria", email="maria@email.test", cpf="12345678909")
        cls.local = Local.objects.create(
            nome="UNIFEMM — Auditório", cep="35700-000", logradouro="Av. Marechal", cidade="Sete Lagoas",
            uf="MG", capacidade_maxima=600,
        )
        cls.categoria = CategoriaEvento.objects.create(nome="Dança")
        cls.evento = Evento.objects.create(
            nome="Festival Expressar 2026", slug="festival-expressar-2026", categoria=cls.categoria,
            criado_por=cls.adm,
        )
        cls.evento_local = EventoLocal.objects.create(evento=cls.evento, local=cls.local, capacidade=600)
        cls.sessao = Sessao.objects.create(evento_local=cls.evento_local, inicio=cls.agora + timedelta(days=10))
        cls.inteira = TipoEntrada.objects.create(nome="Inteira", regra_preco="percentual", percentual_inteira=100)
        cls.tipo = TipoIngresso.objects.create(
            evento=cls.evento, nome="Ingresso do espetáculo", preco_inteira=Decimal("80"), quantidade_por_sessao=600
        )
        cls.kit = Kit.objects.create(
            evento=cls.evento, nome="Kit Expressar 2026", preco=Decimal("400"), quantidade_disponivel=2,
            prefixo_codigo="EXPR26",
        )
        cls.item_kit = ItemKit.objects.create(kit=cls.kit, usos=5, tipo_desconto="percentual", valor_desconto=100)

    def pedido(self, **kw):
        dados = dict(
            numero=Pedido.objects.count() + 48000, tipo="ingressos", comprador=self.comprador, evento=self.evento,
            reserva_expira_em=self.agora + timedelta(minutes=5), subtotal=Decimal("80"), total=Decimal("80"),
        )
        dados.update(kw)
        return Pedido.objects.create(**dados)

    def item_ingresso(self, pedido):
        return ItemPedido.objects.create(
            pedido=pedido, tipo="ingresso", sessao=self.sessao, tipo_ingresso=self.tipo, tipo_entrada=self.inteira,
            participante_nome="Maria", participante_email="maria@email.test",
            preco_unitario=Decimal("80"), valor_final=Decimal("80"),
        )


class RegrasDoBanco(Base):
    def assertRecusa(self, func):
        with self.assertRaises(IntegrityError), transaction.atomic():
            func()

    def test_baixa_atomica_nao_vende_acima_da_capacidade(self):
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=599)
        # Pedido de 2 com 1 lugar livre: a baixa condicional não altera nada.
        self.assertFalse(Sessao.objects.reservar_lugares(self.sessao.pk, 2))
        self.assertTrue(Sessao.objects.reservar_lugares(self.sessao.pk, 1))
        self.assertFalse(Sessao.objects.reservar_lugares(self.sessao.pk, 1))

    def test_capacidade_e_do_evento_no_local(self):
        # Local com 600 lugares; o evento usa 520 ali. Vale para todas as sessões do evento no local.
        EventoLocal.objects.filter(pk=self.evento_local.pk).update(capacidade=520)
        outra_data = Sessao.objects.create(evento_local=self.evento_local, inicio=self.agora + timedelta(days=11))
        for sessao in (self.sessao, outra_data):
            self.assertTrue(Sessao.objects.reservar_lugares(sessao.pk, 520))
            self.assertFalse(Sessao.objects.reservar_lugares(sessao.pk, 1))

    def test_mesmo_evento_em_outro_local_tem_outra_capacidade(self):
        sede = Local.objects.create(
            nome="Sede da Expressar", cep="35700-000", logradouro="Rua A", cidade="Sete Lagoas", uf="MG",
            capacidade_maxima=120,
        )
        na_sede = EventoLocal.objects.create(evento=self.evento, local=sede, capacidade=100)
        sessao_sede = Sessao.objects.create(evento_local=na_sede, inicio=self.agora + timedelta(days=12))
        self.assertEqual(sessao_sede.evento, self.sessao.evento)
        self.assertTrue(Sessao.objects.reservar_lugares(sessao_sede.pk, 100))
        self.assertFalse(Sessao.objects.reservar_lugares(sessao_sede.pk, 1))

    def test_capacidade_do_evento_no_local(self):
        self.assertRecusa(lambda: EventoLocal.objects.filter(pk=self.evento_local.pk).update(capacidade=0))
        self.assertRecusa(lambda: EventoLocal.objects.create(evento=self.evento, local=self.local, capacidade=10))

    def test_sessao_sempre_tem_evento_e_local(self):
        # Sem EventoLocal não há sessão: o banco exige a capacidade do evento no local.
        self.assertRecusa(lambda: Sessao.objects.create(evento_local_id=None, inicio=self.agora + timedelta(days=13)))
        self.assertRecusa(lambda: Sessao.objects.create(evento_local=self.evento_local, inicio=self.sessao.inicio))

    def test_kit_nao_vende_acima_do_estoque(self):
        self.assertRecusa(lambda: Kit.objects.filter(pk=self.kit.pk).update(ocupados=3))

    def test_cupom_nao_passa_do_limite_de_usos(self):
        cupom = Cupom.objects.create(codigo="SHOW10-K7P2", origem="promocional", tipo_desconto="percentual",
                                     valor_desconto=10, limite_usos=1)
        Cupom.objects.filter(pk=cupom.pk).update(usos_feitos=1)
        self.assertRecusa(lambda: Cupom.objects.filter(pk=cupom.pk).update(usos_feitos=F("usos_feitos") + 1))

    def test_reserva_de_uso_trata_cupom_ilimitado(self):
        ilimitado = Cupom.objects.create(codigo="AMIGOS", origem="promocional", tipo_desconto="percentual",
                                         valor_desconto=10)
        self.assertIsNone(ilimitado.limite_usos)
        for _ in range(3):
            self.assertTrue(Cupom.objects.reservar_uso(ilimitado.pk))
        limitado = Cupom.objects.create(codigo="UM-SO", origem="promocional", tipo_desconto="percentual",
                                        valor_desconto=10, limite_usos=1)
        self.assertTrue(Cupom.objects.reservar_uso(limitado.pk))
        self.assertFalse(Cupom.objects.reservar_uso(limitado.pk))
        Cupom.objects.filter(pk=ilimitado.pk).update(situacao="pausado")
        self.assertFalse(Cupom.objects.reservar_uso(ilimitado.pk))

    def test_codigo_de_cupom_unico_sem_diferenciar_maiusculas(self):
        Cupom.objects.create(codigo="VIP20", origem="promocional", tipo_desconto="percentual", valor_desconto=20)
        self.assertRecusa(lambda: Cupom.objects.create(
            codigo="vip20", origem="promocional", tipo_desconto="percentual", valor_desconto=20))

    def test_cupom_de_kit_so_na_inteira(self):
        venda = ItemPedido.objects.create(
            pedido=self.pedido(tipo="kits", subtotal=400, total=400), tipo="kit", kit=self.kit,
            preco_unitario=400, valor_final=400,
        )
        self.assertRecusa(lambda: Cupom.objects.create(
            codigo="EXPR26-A3F8L", origem="kit", tipo_desconto="percentual", valor_desconto=100, limite_usos=5,
            vale_para="inteira_e_meia", kit_vendido=venda, item_kit=self.item_kit, titular=self.comprador))

    def test_desconto_a_definir_so_em_kit(self):
        self.assertRecusa(lambda: Cupom.objects.create(codigo="X", origem="promocional", tipo_desconto="a_definir"))

    def test_um_cupom_por_ingresso(self):
        pedido = self.pedido()
        item = self.item_ingresso(pedido)
        c1 = Cupom.objects.create(codigo="A1", origem="promocional", tipo_desconto="percentual", valor_desconto=10)
        c2 = Cupom.objects.create(codigo="A2", origem="promocional", tipo_desconto="percentual", valor_desconto=10)
        UsoCupom.objects.create(cupom=c1, pedido=pedido, item=item, usuario=self.comprador, valor_desconto=8)
        self.assertRecusa(lambda: UsoCupom.objects.create(
            cupom=c2, pedido=pedido, item=item, usuario=self.comprador, valor_desconto=8))

    def test_total_do_pedido_coerente(self):
        self.assertRecusa(lambda: self.pedido(subtotal=Decimal("80"), desconto=Decimal("10"), total=Decimal("80")))

    def test_kit_sem_taxa_de_conveniencia(self):
        self.assertRecusa(lambda: self.pedido(tipo="kits", subtotal=400, taxa_conveniencia=5, total=405))

    def test_uma_entrada_por_ingresso(self):
        item = self.item_ingresso(self.pedido())
        ingresso = Ingresso.objects.create(item=item, sessao=self.sessao, codigo_curto="K7P2Q", qr_token="tok",
                                           participante_nome="Maria", participante_email="maria@email.test")
        l1 = Leitor.objects.create(evento=self.evento, nome="Leitor 1", identificador_aparelho="a1")
        l2 = Leitor.objects.create(evento=self.evento, nome="Leitor 2", identificador_aparelho="a2")
        Entrada.objects.create(ingresso=ingresso, sessao=self.sessao, leitor=l1, operador=self.adm, origem="qr",
                               chave_leitura="l1-1")
        self.assertRecusa(lambda: Entrada.objects.create(
            ingresso=ingresso, sessao=self.sessao, leitor=l2, operador=self.adm, origem="qr", chave_leitura="l2-1"))

    def test_cpf_plano_so_digitos_e_unico(self):
        self.assertRecusa(lambda: Usuario.objects.create(nome="X", email="x@t.test", cpf="123456789-0"))
        self.assertRecusa(lambda: Usuario.objects.create(nome="Y", email="y@t.test", cpf="12345678909"))

    def test_uma_versao_vigente_por_texto(self):
        VersaoTextoLegal.objects.create(tipo="termos", versao=1, titulo="Termos", texto="v1", situacao="publicada")
        self.assertRecusa(lambda: VersaoTextoLegal.objects.create(
            tipo="termos", versao=2, titulo="Termos", texto="v2", situacao="publicada"))

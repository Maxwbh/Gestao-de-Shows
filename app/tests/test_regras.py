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
from cupons.models import Cupom, FaixaCupom, UsoCupom
from cupons.servicos import CupomRecusado, aplicar_cupom
from eventos.models import Evento, EventoLocal, Sessao
from ingressos.models import EstoqueSessao, TipoIngresso
from kits.models import ItemKit, Kit
from pagamentos.servicos import expirar_pedido
from pedidos.models import AceitePolitica, Ingresso, ItemPedido, Pedido
from pedidos.servicos import IngressoEsgotado, ItemCompra, LimitePorPedido, MeiasEsgotadas, SemLugar, reservar_pedido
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
        # Criada na instalação; os testes com transação real limpam o banco, então recria se faltar.
        cls.inteira = TipoEntrada.objects.get_or_create(
            nome_normalizado="inteira", defaults={"nome": "Inteira", "regra_preco": "percentual", "percentual_inteira": 100}
        )[0]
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
            numero=Pedido.objects.count() + 48000, tipo="ingressos", comprador=self.comprador,
            reserva_expira_em=self.agora + timedelta(minutes=5), subtotal=Decimal("80"), total=Decimal("80"),
        )
        dados.update(kw)
        return Pedido.objects.create(**dados)

    def item_ingresso(self, pedido, sessao=None, tipo=None):
        return ItemPedido.objects.create(
            pedido=pedido, tipo="ingresso", sessao=sessao or self.sessao, tipo_ingresso=tipo or self.tipo,
            tipo_entrada=self.inteira,
            participante_nome="Maria", participante_email="maria@email.test",
            preco_unitario=Decimal("80"), valor_final=Decimal("80"),
        )

    def cupom(self, codigo, tipo="percentual", valor=20, faixas=()):
        c = Cupom.objects.create(codigo=codigo, origem="promocional", tipo_desconto=tipo, valor_desconto=valor)
        c.eventos.add(self.evento)
        for ordem, (qtd, t, v) in enumerate(faixas, 1):
            FaixaCupom.objects.create(cupom=c, ordem=ordem, quantidade=qtd, tipo_desconto=t, valor_desconto=v)
        return c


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


class CompraComVariosCupons(Base):
    """Ingressos de sessões e eventos diferentes num pedido; um cupom por
    ingresso, com faixas que contam no total do cupom (usuário, 09/12/2026)."""

    def comprar(self, cupom, n):
        pedido = self.pedido()
        return [aplicar_cupom(cupom.pk, self.item_ingresso(pedido), self.comprador, self.agora).valor_desconto for _ in range(n)]

    def test_faixas_contam_no_total_do_cupom(self):
        # DESCONTO100: 100% nos 2 primeiros usos, 20% nos demais.
        cupom = self.cupom("DESCONTO100", faixas=[(2, "gratuito", None)])
        self.assertEqual(self.comprar(cupom, 4), [80, 80, 16, 16])
        # Outra compra não renova as vagas de 100%.
        self.assertEqual(self.comprar(cupom, 1), [16])

    def test_faixas_em_compras_diferentes(self):
        cupom = self.cupom("DESCONTO100", faixas=[(2, "gratuito", None)])
        self.assertEqual(self.comprar(cupom, 1), [80])
        self.assertEqual(self.comprar(cupom, 3), [80, 16, 16])

    def test_uso_devolvido_libera_a_vaga_da_faixa(self):
        cupom = self.cupom("DESCONTO100", faixas=[(2, "gratuito", None)])
        self.comprar(cupom, 2)
        primeiro = UsoCupom.objects.filter(cupom=cupom).order_by("id").first()
        UsoCupom.objects.filter(pk=primeiro.pk).update(situacao="devolvido")
        Cupom.objects.devolver_uso(cupom.pk)
        self.assertEqual(self.comprar(cupom, 2), [80, 16])

    def test_cupons_diferentes_em_ingressos_do_mesmo_pedido(self):
        d100 = self.cupom("DESCONTO100", tipo="gratuito", valor=None)
        Cupom.objects.filter(pk=d100.pk).update(limite_usos=3)
        d20 = self.cupom("DESCONTO20")
        pedido = self.pedido()
        primeiro, segundo = self.item_ingresso(pedido), self.item_ingresso(pedido)
        self.assertEqual(aplicar_cupom(d100.pk, primeiro, self.comprador, self.agora).valor_desconto, 80)
        self.assertEqual(aplicar_cupom(d20.pk, segundo, self.comprador, self.agora).valor_desconto, 16)
        # O mesmo ingresso não recebe um segundo cupom.
        with self.assertRaises(IntegrityError), transaction.atomic():
            aplicar_cupom(d20.pk, primeiro, self.comprador, self.agora)

    def test_cupom_de_outro_evento_e_recusado(self):
        outro = Evento.objects.create(nome="Mostra 2027", slug="mostra-2027", categoria=self.categoria,
                                      criado_por=self.adm)
        cupom = Cupom.objects.create(codigo="MOSTRA", origem="promocional", tipo_desconto="percentual",
                                     valor_desconto=10)
        cupom.eventos.add(outro)
        with self.assertRaises(CupomRecusado):
            aplicar_cupom(cupom.pk, self.item_ingresso(self.pedido()), self.comprador, self.agora)
        self.assertEqual(Cupom.objects.get(pk=cupom.pk).usos_feitos, 0)

    def test_pedido_com_sessoes_de_eventos_diferentes(self):
        outro = Evento.objects.create(nome="Mostra 2027", slug="mostra-2027", categoria=self.categoria,
                                      criado_por=self.adm)
        na_mostra = Sessao.objects.create(
            evento_local=EventoLocal.objects.create(evento=outro, local=self.local, capacidade=300),
            inicio=self.agora + timedelta(days=40),
        )
        tipo_mostra = TipoIngresso.objects.create(evento=outro, nome="Ingresso", preco_inteira=Decimal("50"))
        outra_data = Sessao.objects.create(evento_local=self.evento_local, inicio=self.agora + timedelta(days=11))
        pedido = self.pedido()
        for sessao, tipo in ((self.sessao, None), (outra_data, None), (na_mostra, tipo_mostra)):
            self.item_ingresso(pedido, sessao, tipo)
        self.assertEqual({i.sessao.evento for i in pedido.itens.all()}, {self.evento, outro})
        # Uma política aceita por evento do pedido.
        for ev in (self.evento, outro):
            versao = VersaoTextoLegal.objects.create(tipo="politica_evento", evento=ev, versao=1, titulo="Política",
                                                     texto="…", situacao="publicada")
            AceitePolitica.objects.create(pedido=pedido, versao=versao, aceito_em=self.agora)
        self.assertEqual(pedido.aceites.count(), 2)


class ReservaDoPedido(Base):
    """Reserva de várias sessões e eventos com cupons numa transação (HU-050);
    regras do cupom conferidas com a linha bloqueada (HU-052, HU-132, HU-164)."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.meia = TipoEntrada.objects.create(nome="Meia", regra_preco="percentual", percentual_inteira=50,
                                              eh_meia_entrada=True)
        cls.recital = Evento.objects.create(nome="Recital Infantil 2026", slug="recital-2026", categoria=cls.categoria,
                                            criado_por=cls.adm)
        cls.sessao_recital = Sessao.objects.create(
            evento_local=EventoLocal.objects.create(evento=cls.recital, local=cls.local, capacidade=100),
            inicio=cls.agora + timedelta(days=8),
        )
        cls.tipo_recital = TipoIngresso.objects.create(evento=cls.recital, nome="Ingresso", preco_inteira=Decimal("30"))
        cls.outra_data = Sessao.objects.create(evento_local=cls.evento_local, inicio=cls.agora + timedelta(days=11))

    def ingresso(self, sessao=None, codigo="", entrada=None, preco="80", tipo=None):
        return ItemCompra(sessao=sessao or self.sessao, tipo_ingresso=tipo or self.tipo, tipo_entrada=entrada or self.inteira,
                          preco=Decimal(preco), codigo_cupom=codigo)

    def ocupados(self, *sessoes):
        return [Sessao.objects.get(pk=s.pk).ocupados for s in sessoes]

    def test_pedido_com_varias_sessoes_eventos_e_cupons(self):
        self.cupom("DESCONTO100", faixas=[(1, "gratuito", None)])
        d20 = self.cupom("DESCONTO20")
        d20.eventos.add(self.recital)
        pedido = reservar_pedido(self.comprador, [
            self.ingresso(codigo="desconto100"), self.ingresso(codigo="DESCONTO100"),
            self.ingresso(self.outra_data, entrada=self.meia, preco="40"),
            self.ingresso(self.sessao_recital, codigo="DESCONTO20", preco="30", tipo=self.tipo_recital),
        ], numero=50001, agora=self.agora)
        self.assertEqual((pedido.subtotal, pedido.desconto, pedido.total), (230, 102, 128))  # 80 + 16 + 6
        self.assertEqual(self.ocupados(self.sessao, self.outra_data, self.sessao_recital), [2, 1, 1])
        self.assertEqual(sorted(pedido.itens.values_list("valor_final", flat=True)), [0, 24, 40, 64])

    def test_sessao_esgotada_desfaz_tudo(self):
        cupom = self.cupom("DESCONTO20")
        Sessao.objects.filter(pk=self.sessao_recital.pk).update(ocupados=100)
        with self.assertRaises(SemLugar):
            reservar_pedido(self.comprador, [
                self.ingresso(codigo="DESCONTO20"),
                self.ingresso(self.sessao_recital, preco="30", tipo=self.tipo_recital),
            ], numero=50002, agora=self.agora)
        self.assertEqual(self.ocupados(self.sessao), [0])
        self.assertFalse(Pedido.objects.filter(numero=50002).exists())
        self.assertEqual(Cupom.objects.get(pk=cupom.pk).usos_feitos, 0)

    def test_cupom_recusado_desfaz_tudo(self):
        self.cupom("DESCONTO20")  # vale só no Festival
        for codigo in ("DESCONTO20", "NAOEXISTE"):
            with self.assertRaises(CupomRecusado):
                reservar_pedido(self.comprador, [
                    self.ingresso(),
                    self.ingresso(self.sessao_recital, codigo=codigo, preco="30", tipo=self.tipo_recital),
                ], numero=50003, agora=self.agora)
        self.assertEqual(self.ocupados(self.sessao, self.sessao_recital), [0, 0])
        self.assertFalse(Pedido.objects.filter(numero=50003).exists())

    def recusa(self, cupom, item_compra, motivo):
        with self.assertRaisesMessage(CupomRecusado, motivo):
            reservar_pedido(self.comprador, [item_compra], numero=50010, agora=self.agora)
        self.assertEqual(Cupom.objects.get(pk=cupom.pk).usos_feitos, 0)

    def test_cupom_so_inteira_recusado_na_meia(self):
        cupom = self.cupom("INTEIRA20")
        Cupom.objects.filter(pk=cupom.pk).update(vale_para="so_inteira")
        self.recusa(cupom, self.ingresso(codigo="INTEIRA20", entrada=self.meia, preco="40"), "vale só na Inteira")

    def test_cupom_fora_da_validade(self):
        cupom = self.cupom("NATAL")
        Cupom.objects.filter(pk=cupom.pk).update(valido_ate=self.agora)
        self.recusa(cupom, self.ingresso(codigo="NATAL"), "expirado")
        Cupom.objects.filter(pk=cupom.pk).update(valido_de=self.agora + timedelta(days=1), valido_ate=None)
        self.recusa(cupom, self.ingresso(codigo="NATAL"), "ainda não está válido")

    def test_cupom_restrito_a_tipos_de_ingresso(self):
        cupom = self.cupom("SO-RECITAL")
        cupom.tipos_ingresso.add(self.tipo_recital)
        self.recusa(cupom, self.ingresso(codigo="SO-RECITAL"), "não vale para este ingresso")

    def test_usos_por_cpf(self):
        cupom = self.cupom("UMAVEZ")
        Cupom.objects.filter(pk=cupom.pk).update(usos_por_cpf=1)
        with self.assertRaisesMessage(CupomRecusado, "máximo de vezes"):
            reservar_pedido(self.comprador, [self.ingresso(codigo="UMAVEZ"), self.ingresso(codigo="UMAVEZ")],
                            numero=50020, agora=self.agora)
        self.assertEqual(reservar_pedido(self.comprador, [self.ingresso(codigo="UMAVEZ")], numero=50021,
                                         agora=self.agora).desconto, 16)


class EstoqueDoIngresso(ReservaDoPedido):
    """Limite do tipo de ingresso por sessão, máximo de Meias e limite por pedido
    (HU-030, HU-032), na mesma transação da reserva."""

    def test_pedido_com_varias_sessoes_eventos_e_cupons(self):
        pass  # já coberto em ReservaDoPedido

    def configurar(self, **campos):
        TipoIngresso.objects.filter(pk=self.tipo.pk).update(**campos)
        self.tipo.refresh_from_db()

    def comprar(self, inteiras=0, meias=0, entrada_meia=None, numero=None):
        itens = [self.ingresso() for _ in range(inteiras)]
        itens += [self.ingresso(entrada=entrada_meia or self.meia, preco="40") for _ in range(meias)]
        return reservar_pedido(self.comprador, itens, numero=numero or 51000 + Pedido.objects.count(), agora=self.agora)

    def estoque(self):
        e = EstoqueSessao.objects.filter(tipo_ingresso=self.tipo, sessao=self.sessao).first()
        return (e.ocupados, e.meias_ocupadas) if e else (0, 0)

    def test_limite_do_ingresso_na_sessao(self):
        self.configurar(quantidade_por_sessao=2)
        with self.assertRaises(IngressoEsgotado):
            self.comprar(inteiras=3)
        self.assertEqual(self.ocupados(self.sessao), [0])  # os lugares da sessão voltaram
        self.comprar(inteiras=2)
        with self.assertRaises(IngressoEsgotado):
            self.comprar(inteiras=1)
        self.assertEqual(self.estoque(), (2, 0))

    def test_maximo_de_meias_na_sessao(self):
        self.configurar(max_meias_por_sessao=2)
        self.comprar(inteiras=1, meias=2)
        with self.assertRaises(MeiasEsgotadas):
            self.comprar(meias=1)
        self.comprar(inteiras=1)  # a Inteira ainda tem lugar
        self.assertEqual(self.estoque(), (4, 2))
        self.assertEqual(self.ocupados(self.sessao), [4])

    def test_meia_de_idoso_fica_fora_do_maximo(self):
        idoso = TipoEntrada.objects.create(nome="Meia idoso", regra_preco="percentual", percentual_inteira=50,
                                           eh_meia_entrada=True, conta_no_maximo_meias=False)
        self.configurar(max_meias_por_sessao=1)
        self.comprar(meias=1)
        self.comprar(meias=2, entrada_meia=idoso)
        self.assertEqual(self.estoque(), (3, 1))

    def test_limite_por_pedido(self):
        with self.assertRaises(LimitePorPedido):
            self.comprar(inteiras=7)
        self.assertEqual(self.ocupados(self.sessao), [0])

    def test_expirar_devolve_estoque_e_meias(self):
        self.configurar(max_meias_por_sessao=1)
        pedido = self.comprar(inteiras=1, meias=1)
        self.assertEqual(self.estoque(), (2, 1))
        self.assertTrue(expirar_pedido(pedido.pk, self.agora + timedelta(minutes=6)))
        self.assertEqual(self.estoque(), (0, 0))
        self.assertEqual(self.ocupados(self.sessao), [0])
        self.comprar(meias=1)  # a vaga de Meia voltou

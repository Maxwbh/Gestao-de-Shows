"""Confirmação × expiração, aviso de pagamento e criação do Pix (HU-050, HU-053, HU-121).

As classes ``Concorrencia`` usam duas conexões reais ao PostgreSQL ao mesmo tempo
(threads), para provar que só uma transição do pedido vence.
"""
import threading
import time
from datetime import timedelta
from decimal import Decimal

from django.db import connection, transaction
from django.test import TransactionTestCase

from cadastros.models import TipoEntrada
from cupons.models import Cupom, FaixaCupom
from cupons.servicos import aplicar_cupom
from eventos.models import Sessao
from ingressos.models import TipoIngresso
from kits.models import Kit
from pagamentos.models import AvisoPagamento, Cobranca
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi, expirar_pedido, gerar_pix, processar_aviso
from pedidos.models import Ingresso, ItemPedido, Pedido
from pedidos.servicos import ItemCompra, MeiasEsgotadas, reservar_pedido

from .test_regras import Base


class ApiFalsa:
    def __init__(self, *respostas):
        self.respostas = list(respostas)
        self.txids = []
        self.cancelados = []

    def criar_pix(self, txid, valor, expira_em):
        self.txids.append(txid)
        r = self.respostas.pop(0)
        if isinstance(r, Exception):
            raise r
        return {"copia_e_cola": "000201..." + txid}

    def cancelar(self, txid):
        self.cancelados.append(txid)


class Cenario:
    """Pedido de 1 Inteira com o lugar reservado na sessão."""

    def montar(self):
        Base.setUpTestData.__func__(self)
        self.pedido_ = Base.pedido(self)
        Base.item_ingresso(self, self.pedido_)
        self.assertTrue(Sessao.objects.reservar_lugares(self.sessao.pk, 1))

    def aguardando(self, vence_em):
        Pedido.objects.filter(pk=self.pedido_.pk).update(situacao="aguardando", pagamento_expira_em=vence_em)
        return Cobranca.objects.create(
            pedido=self.pedido_, meio="pix", valor=Decimal("80"), valor_cobrado=Decimal("80"),
            id_externo="TX" + str(self.pedido_.pk).zfill(26), expira_em=vence_em, situacao="criada",
        )

    def situacao(self):
        return Pedido.objects.values_list("situacao", flat=True).get(pk=self.pedido_.pk)

    def ocupados(self):
        return Sessao.objects.values_list("ocupados", flat=True).get(pk=self.sessao.pk)


def em_paralelo(primeiro, segundo, pausa=0.3):
    """Roda ``primeiro`` numa transação que segura o bloqueio; ``segundo`` tenta
    ao mesmo tempo noutra conexão e só termina depois do commit do primeiro."""
    resultados, erros = {}, []
    segurando, pode_commitar = threading.Event(), threading.Event()

    def a():
        try:
            with transaction.atomic():
                resultados["primeiro"] = primeiro()
                segurando.set()
                pode_commitar.wait(5)
        except Exception as e:  # pragma: no cover
            erros.append(e)
            segurando.set()
        finally:
            connection.close()

    def b():
        try:
            segurando.wait(5)
            resultados["segundo"] = segundo()
        except Exception as e:  # pragma: no cover
            erros.append(e)
        finally:
            connection.close()

    ta, tb = threading.Thread(target=a), threading.Thread(target=b)
    ta.start()
    tb.start()
    segurando.wait(5)
    time.sleep(pausa)
    resultados["segundo_esperou"] = tb.is_alive()  # bloqueado pela linha do pedido
    pode_commitar.set()
    ta.join(10)
    tb.join(10)
    if erros:
        raise erros[0]
    return resultados


class Concorrencia(Cenario, TransactionTestCase):
    def setUp(self):
        self.montar()

    def test_duas_compras_nao_pegam_a_mesma_vaga_da_faixa(self):
        # DESCONTO100 com 1 vaga de 100% e 20% depois; duas compras ao mesmo tempo.
        cupom = Cupom.objects.create(codigo="DESCONTO100", origem="promocional", tipo_desconto="percentual",
                                     valor_desconto=20)
        cupom.eventos.add(self.evento)
        FaixaCupom.objects.create(cupom=cupom, ordem=1, quantidade=1, tipo_desconto="gratuito")
        a = Base.item_ingresso(self, self.pedido_)
        b = Base.item_ingresso(self, Base.pedido(self))
        r = em_paralelo(
            lambda: aplicar_cupom(cupom.pk, a, self.comprador, self.agora).valor_desconto,
            lambda: aplicar_cupom(cupom.pk, b, self.comprador, self.agora).valor_desconto,
        )
        self.assertTrue(r["segundo_esperou"])  # bloqueado pela linha do cupom
        self.assertEqual((r["primeiro"], r["segundo"]), (80, 16))
        self.assertEqual(Cupom.objects.get(pk=cupom.pk).usos_feitos, 2)

    def test_duas_reservas_com_as_mesmas_sessoes_e_cupons(self):
        # Ordem diferente no carrinho; o serviço bloqueia por id, então a segunda só espera.
        outra = Sessao.objects.create(evento_local=self.evento_local, inicio=self.agora + timedelta(days=11))
        cupom = Cupom.objects.create(codigo="DESCONTO100", origem="promocional", tipo_desconto="percentual",
                                     valor_desconto=20)
        cupom.eventos.add(self.evento)
        FaixaCupom.objects.create(cupom=cupom, ordem=1, quantidade=1, tipo_desconto="gratuito")
        def item(s, c=""):
            return ItemCompra(sessao=s, tipo_ingresso=self.tipo, tipo_entrada=self.inteira,
                                                  preco=Decimal("80"), codigo_cupom=c)
        r = em_paralelo(
            lambda: reservar_pedido(self.comprador, [item(self.sessao, "DESCONTO100"), item(outra)], 60001, self.agora).total,
            lambda: reservar_pedido(self.comprador, [item(outra), item(self.sessao, "DESCONTO100")], 60002, self.agora).total,
        )
        self.assertTrue(r["segundo_esperou"])
        self.assertEqual((r["primeiro"], r["segundo"]), (80, 144))  # 100% na vaga da faixa; depois 20%
        self.assertEqual(Sessao.objects.get(pk=outra.pk).ocupados, 2)

    def test_duas_compras_disputam_a_ultima_meia(self):
        TipoIngresso.objects.filter(pk=self.tipo.pk).update(max_meias_por_sessao=1)
        self.tipo.refresh_from_db()
        meia = TipoEntrada.objects.create(nome="Meia", regra_preco="percentual", percentual_inteira=50,
                                          eh_meia_entrada=True)
        def compra(numero):
            return ItemCompra(sessao=self.sessao, tipo_ingresso=self.tipo, tipo_entrada=meia,
                                                   preco=Decimal("40"))

        def tentar(numero):
            try:
                return reservar_pedido(self.comprador, [compra(numero)], numero, self.agora).total
            except MeiasEsgotadas:
                return "meias esgotadas"

        r = em_paralelo(lambda: tentar(70001), lambda: tentar(70002))
        self.assertTrue(r["segundo_esperou"])
        self.assertEqual((r["primeiro"], r["segundo"]), (40, "meias esgotadas"))
        self.assertEqual(Pedido.objects.filter(numero=70002).count(), 0)

    def test_pagamento_vence_a_expiracao_concorrente(self):
        cobranca = self.aguardando(self.agora - timedelta(seconds=1))  # prazo acabou de vencer
        r = em_paralelo(
            lambda: processar_aviso("evt-1", cobranca.id_externo, Decimal("80"), {}, self.agora),
            lambda: expirar_pedido(self.pedido_.pk, self.agora),
        )
        self.assertEqual(r["primeiro"], "processado")
        self.assertTrue(r["segundo_esperou"])
        self.assertFalse(r["segundo"])  # a expiração reavaliou o estado e não mexeu em nada
        self.assertEqual(self.situacao(), "confirmado")
        self.assertEqual(self.ocupados(), 1)  # o lugar continua com o comprador
        self.assertEqual(Ingresso.objects.filter(item__pedido=self.pedido_).count(), 1)

    def test_expiracao_vence_o_pagamento_concorrente(self):
        cobranca = self.aguardando(self.agora - timedelta(seconds=1))
        r = em_paralelo(
            lambda: expirar_pedido(self.pedido_.pk, self.agora),
            lambda: processar_aviso("evt-2", cobranca.id_externo, Decimal("80"), {}, self.agora),
        )
        self.assertTrue(r["primeiro"])
        self.assertTrue(r["segundo_esperou"])
        self.assertEqual(r["segundo"], "apos_expirar")
        # Pago depois do prazo e ainda com lugar: a reserva é refeita e a venda concluída (sem lugar dobrado).
        self.assertEqual(self.situacao(), "confirmado")
        self.assertEqual(self.ocupados(), 1)
        self.assertEqual(Ingresso.objects.filter(item__pedido=self.pedido_).count(), 1)

    def test_mesmo_aviso_ao_mesmo_tempo_processa_uma_vez(self):
        cobranca = self.aguardando(self.agora + timedelta(minutes=10))
        r = em_paralelo(
            lambda: processar_aviso("evt-3", cobranca.id_externo, Decimal("80"), {}, self.agora),
            lambda: processar_aviso("evt-3", cobranca.id_externo, Decimal("80"), {}, self.agora),
        )
        self.assertEqual(r["primeiro"], "processado")
        self.assertEqual(r["segundo"], "processado")  # devolve o resultado já gravado
        self.assertEqual(AvisoPagamento.objects.filter(chave_evento="evt-3").count(), 1)
        self.assertEqual(Ingresso.objects.filter(item__pedido=self.pedido_).count(), 1)


class AvisoEPix(Cenario, TransactionTestCase):
    def setUp(self):
        self.montar()

    def test_falha_no_meio_nao_grava_o_aviso_e_permite_nova_tentativa(self):
        cobranca = self.aguardando(self.agora + timedelta(minutes=10))
        original = Ingresso.objects.create

        def quebra(**kw):
            raise RuntimeError("falha ao gravar o ingresso")

        Ingresso.objects.create = quebra
        try:
            with self.assertRaises(RuntimeError):
                processar_aviso("evt-4", cobranca.id_externo, Decimal("80"), {}, self.agora)
        finally:
            Ingresso.objects.create = original
        self.assertFalse(AvisoPagamento.objects.filter(chave_evento="evt-4").exists())
        self.assertEqual(self.situacao(), "aguardando")
        # Reenvio da Cobranca-API: agora processa.
        self.assertEqual(processar_aviso("evt-4", cobranca.id_externo, Decimal("80"), {}, self.agora), "processado")
        self.assertEqual(processar_aviso("evt-4", cobranca.id_externo, Decimal("80"), {}, self.agora), "processado")
        self.assertEqual(Ingresso.objects.filter(item__pedido=self.pedido_).count(), 1)

    def test_segundo_aviso_diferente_depois_de_confirmar_nao_emite_de_novo(self):
        cobranca = self.aguardando(self.agora + timedelta(minutes=10))
        self.assertEqual(processar_aviso("evt-5", cobranca.id_externo, Decimal("80"), {}, self.agora), "processado")
        self.assertEqual(processar_aviso("evt-6", cobranca.id_externo, Decimal("80"), {}, self.agora), "duplicado")
        self.assertEqual(Ingresso.objects.filter(item__pedido=self.pedido_).count(), 1)

    def test_pix_com_timeout_repete_o_mesmo_txid(self):
        api = ApiFalsa(FalhaTemporaria("timeout"), {"ok": True})
        with self.assertRaises(FalhaTemporaria):
            gerar_pix(self.pedido_, api, self.agora)
        self.assertEqual(self.situacao(), "reservado")  # sem QR, vale o prazo da reserva
        cobranca = gerar_pix(self.pedido_, api, self.agora)
        self.assertEqual(api.txids[0], api.txids[1])
        self.assertEqual(Cobranca.objects.filter(pedido=self.pedido_).count(), 1)
        self.assertEqual(cobranca.situacao, "criada")
        self.assertEqual(cobranca.tentativas, 2)
        self.assertEqual(self.situacao(), "aguardando")
        # Clique repetido depois do QR: devolve a mesma cobrança, sem chamar a API.
        self.assertEqual(gerar_pix(self.pedido_, api, self.agora).pk, cobranca.pk)
        self.assertEqual(len(api.txids), 2)

    def test_pix_recusado_mantem_a_reserva_e_permite_nova_cobranca(self):
        api = ApiFalsa(RecusaDaApi("chave Pix inválida"), {"ok": True})
        with self.assertRaises(RecusaDaApi):
            gerar_pix(self.pedido_, api, self.agora)
        self.assertEqual(self.situacao(), "reservado")
        self.assertEqual(Cobranca.objects.get(pedido=self.pedido_).situacao, "falhou")
        gerar_pix(self.pedido_, api, self.agora)
        self.assertNotEqual(api.txids[0], api.txids[1])  # nova cobrança, novo txid
        self.assertEqual(self.situacao(), "aguardando")

    def test_qr_que_chega_depois_da_reserva_vencida_e_cancelado(self):
        Pedido.objects.filter(pk=self.pedido_.pk).update(reserva_expira_em=self.agora - timedelta(seconds=1))
        api = ApiFalsa({"ok": True})
        cobranca = gerar_pix(self.pedido_, api, self.agora)
        self.assertEqual(cobranca.situacao, "cancelada")
        self.assertEqual(api.cancelados, [cobranca.id_externo])
        self.assertEqual(self.situacao(), "reservado")  # o worker expira e devolve o lugar
        self.assertTrue(expirar_pedido(self.pedido_.pk, self.agora))
        self.assertEqual(self.ocupados(), 0)

    def test_pedido_de_kit_expirado_devolve_o_kit(self):
        pedido = Base.pedido(self, tipo="kits", subtotal=Decimal("400"), total=Decimal("400"),
                             reserva_expira_em=self.agora - timedelta(seconds=1))
        ItemPedido.objects.create(pedido=pedido, tipo="kit", kit=self.kit, preco_unitario=Decimal("400"),
                                  valor_final=Decimal("400"))
        Kit.objects.filter(pk=self.kit.pk).update(ocupados=1)
        self.assertTrue(expirar_pedido(pedido.pk, self.agora))
        self.assertEqual(Kit.objects.get(pk=self.kit.pk).ocupados, 0)
        self.assertFalse(expirar_pedido(pedido.pk, self.agora))  # segunda vez não devolve de novo

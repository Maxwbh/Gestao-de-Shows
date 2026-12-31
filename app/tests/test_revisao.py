"""Revisão profunda (21/12/2026): correções de permissão, dinheiro e entradas que davam erro 500."""
import re
from datetime import time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from contas.models import AcessoEspetaculo, Perfil, Usuario
from eventos import copia
from eventos import servicos as ev
from eventos.models import Evento, JanelaVenda, ModeloEvento, Sessao
from eventos.servicos import SessaoInformada
from financeiro import painel
from financeiro import reembolsos as rb
from financeiro.models import Chargeback, Reembolso
from ingressos.models import TipoIngresso
from ingressos.servicos import duplicar as duplicar_ingresso
from ingressos.servicos import ler_dinheiro
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos import compra
from pedidos.carrinho import motivo_fora_de_venda
from pedidos.models import Carrinho, Ingresso, Pedido
from tests.test_chargeback import Base as ComCartaoPago
from tests.test_compra import SENHA, Comprador
from tests.test_eventos import SP, membro
from tests.test_incentivo_b import ComEntidade
from tests.test_kits_compra import ComKitAVenda


class Dinheiro(ComCartaoPago):
    def test_valores_absurdos_sao_recusados_sem_erro(self):
        for texto in ("Infinity", "NaN", "1e30", "-inf", "99999999999", "sNaN"):
            self.assertIsNone(ler_dinheiro(texto), texto)
        self.assertEqual(str(ler_dinheiro("1.234,56")), "1234.56")
        self.assertEqual(str(ler_dinheiro("80.5")), "80.50")

    def test_chargeback_com_valor_invalido_nao_quebra(self):
        r = self.registrar(valor="NaN")
        self.assertContains(r, "Informe o valor contestado")
        self.assertFalse(Chargeback.objects.exists())


class ChargebackEReembolso(ComCartaoPago):
    def test_chargeback_recusado_com_reembolso_em_andamento(self):
        item = self.pedido.itens.first()
        rb.solicitar(self.pedido, [item.pk], self.u, "Desisti", timezone.now())
        r = self.registrar()
        self.assertContains(r, "tem reembolso em andamento")
        self.assertFalse(Chargeback.objects.exists())

    def test_reembolso_aberto_antes_nao_e_aprovado_em_chargeback(self):
        item = self.pedido.itens.first()
        reembolso = rb.solicitar(self.pedido, [item.pk], self.u, "Desisti", timezone.now())
        Pedido.objects.filter(pk=self.pedido.pk).update(situacao=Pedido.Situacao.CHARGEBACK)  # registrado antes da correção
        reembolso.refresh_from_db()
        if reembolso.situacao == Reembolso.Situacao.SOLICITADO:
            with self.assertRaisesMessage(rb.ReembolsoRecusado, "chargeback"):
                rb.aprovar(reembolso, self.adm, timezone.now())

    def test_painel_nao_desconta_reembolso_de_pedido_em_chargeback(self):
        dois = self.pedido
        item = dois.itens.first()
        r = rb.manual(dois, [item.pk], self.adm, "Pedido da cliente", timezone.now())
        Reembolso.objects.filter(pk=r.pk).update(situacao=Reembolso.Situacao.CONCLUIDO, concluido_em=timezone.now())
        Pedido.objects.filter(pk=dois.pk).update(situacao=Pedido.Situacao.CHARGEBACK)
        resultado = painel.resultado(self.e, painel.Periodo())
        self.assertGreaterEqual(resultado.pagos - resultado.reembolsos, 0)
        self.assertEqual(resultado.reembolsos, 0)

    def test_tentar_de_novo_sem_pix_pago_vai_para_o_banco(self):
        item = self.pedido.itens.first()
        r = rb.manual(self.pedido, [item.pk], self.adm, "Pedido da cliente", timezone.now())
        Reembolso.objects.filter(pk=r.pk).update(situacao=Reembolso.Situacao.FALHOU)
        r.refresh_from_db()
        rb.tentar_de_novo(r, self.adm, timezone.now())
        r.refresh_from_db()
        self.assertEqual(r.situacao, Reembolso.Situacao.FAZER_NO_BANCO)


class EventosLiberados(ComCartaoPago):
    def test_financeiro_tem_abrangencia_de_sistema(self):
        """Plano de UX A1: Financeiro vê reembolsos de todos os espetáculos, mesmo com vínculo antigo."""
        item = self.pedido.itens.first()
        reembolso = rb.solicitar(self.pedido, [item.pk], self.u, "Desisti", timezone.now())
        fabi = membro("fabiana@expressar.test", Perfil.FINANCEIRO)
        AcessoEspetaculo.objects.create(membro=fabi.membro_equipe, evento=self.evento("Outro evento"), perfil=Perfil.PORTARIA)
        self.client.force_login(fabi)
        self.assertEqual(self.client.get(reverse("financeiro:reembolso", args=[reembolso.pk])).status_code, 200)
        self.assertContains(self.client.get(reverse("financeiro:reembolsos") + "?f=todos"), f"#{self.pedido.numero}")
        r = self.client.get(reverse("financeiro:chargeback_novo") + f"?pedido={self.pedido.numero}")
        self.assertNotContains(r, "não encontrado")


class Login(ComCartaoPago):
    def test_suporte_tem_o_mesmo_bloqueio(self):
        tecnico = Usuario.objects.create_user("suporte@expressar.test", SENHA, nome="Suporte", is_staff=True)
        url = reverse("admin:login")
        for _ in range(5):
            self.client.post(url, {"username": tecnico.email, "password": "errada"})
        tecnico.refresh_from_db()
        self.assertIsNotNone(tecnico.bloqueado_ate)
        r = self.client.post(url, {"username": tecnico.email, "password": SENHA})
        self.assertContains(r, "Muitas tentativas")

    def test_redefinir_a_senha_tira_o_bloqueio(self):
        maria = Usuario.objects.create_user("bloqueada@exemplo.test", SENHA, nome="Bia",
                                            bloqueado_ate=timezone.now() + timedelta(minutes=15))
        self.client.logout()
        self.client.post(reverse("password_reset"), {"email": maria.email})
        link = re.search(r"http://testserver(/senha/\S+/)", mail.outbox[-1].body).group(1)
        form = self.client.get(link, follow=True)
        nova = "outra-senha-forte-456"
        self.client.post(form.redirect_chain[-1][0], {"new_password1": nova, "new_password2": nova})
        maria.refresh_from_db()
        self.assertIsNone(maria.bloqueado_ate)
        r = self.client.post(reverse("login"), {"username": maria.email, "password": nova})
        self.assertEqual(r.status_code, 302)


class EntradasForjadas(ComCartaoPago):
    def test_acoes_sem_alvo_ou_fora_da_lista_nao_dao_500(self):
        url = reverse("eventos:data_e_local", args=[self.e.pk])
        for acao in ("duplicar-99", "remover-0", "duplicar-x"):
            self.assertLess(self.client.post(url, {"acao": acao, "n_sessoes": "abc"}).status_code, 500, acao)
        url = reverse("eventos:ingresso", args=[self.e.pk])
        for dados in ({"acao": "editar"}, {"acao": "excluir"}, {"acao": "subir"}, {"acao": "salvar", "editando": "x"}):
            self.assertLess(self.client.post(url, dados).status_code, 500, dados)

    def test_numero_com_digito_especial(self):
        for url in (reverse("financeiro:chargeback_novo") + "?pedido=²", reverse("financeiro:reembolso_novo") + "?pedido=²",
                    reverse("financeiro:reembolsos") + "?evento=²"):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_assinatura_com_caractere_especial(self):
        with self.settings(COBRANCA_AVISO_SEGREDO="segredo"):
            r = self.client.post(reverse("aviso_pix"), b"{}", content_type="application/json", HTTP_X_SIGNATURE="sha256=ção")
        self.assertEqual(r.status_code, 401)


# --- Lote 2: cupons e kits ---


from cupons.models import Cupom, FaixaCupom, UsoCupom  # noqa: E402
from tests.test_cupons_gestao import ComCupons  # noqa: E402


class CuponsRevisao(ComCupons):
    def usar(self, c):
        pedido = self.ate_pagamento(1, 0)
        self.client.force_login(self.u)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "cupom", "codigo": c.codigo})
        self.client.force_login(self.adm)
        return pedido

    def dados(self, c, **extra):
        return {"eventos": [self.e.pk], "codigo": c.codigo, "tipo_desconto": "percentual", "valor": "10",
                "vale_para": "inteira_e_meia", "acao": "salvar", "confirmar_desconto": "1"} | extra

    def test_com_usos_nao_troca_desconto_por_pedido_e_por_ingresso(self):
        c = self.cupom("MOSTRA10")
        self.usar(c)
        tela = self.client.post(reverse("cupons:editar", args=[c.pk]), self.dados(c, tipo_desconto="valor_pedido", valor="20"))
        self.assertContains(tela, "não pode virar por ingresso")
        c.refresh_from_db()
        self.assertEqual(c.tipo_desconto, "percentual")

    def test_editar_nao_sobrescreve_os_usos_feitos(self):
        c = self.cupom("MOSTRA10")
        # Uso reservado no checkout depois de a tela de edição ter carregado o cupom.
        Cupom.objects.filter(pk=c.pk).update(usos_feitos=7, situacao=Cupom.Situacao.PAUSADO)
        from cupons import gestao
        from eventos.models import Evento

        leitura = gestao.validar(gestao.ler_post(_post(self.dados(c, valor="15"))), Evento.objects.all(), c)
        gestao.salvar(leitura, self.adm, c)  # c ainda tem usos_feitos=0 e situação ativa em memória
        c.refresh_from_db()
        self.assertEqual((c.usos_feitos, c.situacao, c.valor_desconto), (7, Cupom.Situacao.PAUSADO, Decimal("15")))

    def test_editar_cupom_com_faixa_depois_de_uso_devolvido(self):
        c = self.cupom("MOSTRA10")
        faixa = FaixaCupom.objects.create(cupom=c, ordem=1, quantidade=2, tipo_desconto="percentual", valor_desconto=Decimal("50"))
        pedido = self.usar(c)
        UsoCupom.objects.filter(cupom=c).update(situacao=UsoCupom.Situacao.DEVOLVIDO, faixa=faixa)
        Cupom.objects.filter(pk=c.pk).update(usos_feitos=0)
        r = self.client.post(reverse("cupons:editar", args=[c.pk]), self.dados(c, valor="12"))
        self.assertLess(r.status_code, 500)
        self.assertTrue(pedido.pk)

    def test_produtor_tem_abrangencia_de_sistema_nos_cupons(self):
        """Plano de UX A1: Produtor atua em todos os espetáculos; um vínculo antigo não restringe."""
        outro = self.evento("Outro evento")
        c = self.cupom("DOISEVENTOS")
        c.eventos.add(outro)
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        AcessoEspetaculo.objects.create(membro=paulo.membro_equipe, evento=self.e, perfil=Perfil.PORTARIA)
        self.client.force_login(paulo)
        r = self.client.post(reverse("cupons:editar", args=[c.pk]), self.dados(c, valor="50", eventos=[self.e.pk, outro.pk]), follow=True)
        self.assertNotContains(r, "não estão liberados para você")
        c.refresh_from_db()
        self.assertEqual(set(c.eventos.all()), {self.e, outro})
        self.assertEqual(c.valor_desconto, Decimal("50"))


def _post(dados):
    from django.http import QueryDict

    q = QueryDict(mutable=True)
    for k, v in dados.items():
        q.setlist(k, [str(x) for x in v]) if isinstance(v, list) else q.__setitem__(k, v)
    return q


class EventosRevisao(ComCartaoPago):
    def test_cupom_da_pagina_e_o_de_lancamento_valendo(self):
        from cupons import rapido
        from cupons.models import Cupom

        agora = timezone.now()
        form = {**rapido.formulario(self.e), "codigo": "LANCA10"}
        lanca, _ = rapido.salvar(self.e, rapido.validar(self.e, form), self.adm)
        self.assertEqual(rapido.da_pagina(self.e, agora), lanca)
        Cupom.objects.filter(pk=lanca.pk).update(valido_ate=agora - timedelta(hours=1))
        self.assertIsNone(rapido.da_pagina(self.e, agora))
        Cupom.objects.filter(pk=lanca.pk).update(valido_ate=None, na_pagina=False)  # promocional comum não aparece
        self.assertIsNone(rapido.da_pagina(self.e, agora))

    def _informar(self, sessao, **mudar):
        local = timezone.localtime(sessao.inicio, SP)
        return SessaoInformada(mudar.get("data", local.date()), mudar.get("inicio", local.time().replace(second=0, microsecond=0)),
                               self.unifemm.pk, id=sessao.pk)

    def test_sessao_passada_sem_mudanca_nao_bloqueia_editar(self):
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=(timezone.now() - timedelta(days=2)).replace(second=0, microsecond=0))
        self.sessao.refresh_from_db()
        outra = SessaoInformada((timezone.now() + timedelta(days=90)).astimezone(SP).date(), time(20, 0), self.unifemm.pk)
        r = ev.salvar_data_e_local(self.e, [self._informar(self.sessao), outra], {self.unifemm.pk: 520}, timezone.now())
        self.assertTrue(r.ok, r.erros)
        # Mudar a passada para outro horário no passado continua recusado (outro de verdade: às 9h, 9h seria igual).
        outro_horario = time(10, 0) if timezone.localtime(self.sessao.inicio, SP).hour == 9 else time(9, 0)
        r = ev.salvar_data_e_local(self.e, [self._informar(self.sessao, inicio=outro_horario), outra], {self.unifemm.pk: 520},
                                   timezone.now())
        self.assertIn("sessao-1-data", r.erros)

    def test_sessao_com_pedido_reembolsado_nao_e_removida_sem_erro(self):
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=0)  # como depois de reembolsar tudo
        nova = SessaoInformada((timezone.now() + timedelta(days=90)).astimezone(SP).date(), time(20, 0), self.unifemm.pk)
        r = ev.salvar_data_e_local(self.e, [nova], {self.unifemm.pk: 520}, timezone.now())
        self.assertIn("não pode ser removida", r.erros["sessoes"])
        self.assertTrue(Sessao.objects.filter(pk=self.sessao.pk).exists())

    def test_produtor_ve_o_evento_que_criou_sem_vinculo(self):
        """Plano de UX A1: Produtor tem abrangência de sistema; criar ou duplicar não cria vínculo."""
        from contas.permissoes import eventos_visiveis

        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        criado = ev.criar_evento(paulo, "Mostra de inverno")
        copia_ = copia.duplicar(self.e, paulo)
        self.assertFalse(paulo.membro_equipe.acessos.exists())
        self.assertTrue({self.e, criado, copia_} <= set(eventos_visiveis(paulo, Evento.objects.all())))

    def test_periodo_proprio_respeita_fechar_venda(self):
        agora = timezone.now()
        TipoIngresso.objects.filter(pk=self.tipo.pk).update(venda_inicio=agora - timedelta(days=1),
                                                            venda_fim=agora + timedelta(days=5))
        self.tipo.refresh_from_db()
        self.assertIsNone(motivo_fora_de_venda(self.sessao, self.tipo, self.inteira, agora))
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(
            estado_manual=JanelaVenda.Manual.FECHADA)
        self.assertEqual(motivo_fora_de_venda(self.sessao, self.tipo, self.inteira, agora), "Vendas fechadas")

    def test_duplicar_ingresso_oculto_gera_outro_link(self):
        TipoIngresso.objects.filter(pk=self.tipo.pk).update(visivel=False, codigo_acesso="ABCD1234")
        self.tipo.refresh_from_db()
        novo = duplicar_ingresso(self.tipo)
        self.assertTrue(novo.codigo_acesso)
        self.assertNotEqual(novo.codigo_acesso, "ABCD1234")

    def test_modelo_de_evento_aparece_para_o_produtor(self):
        """Plano de UX A1: Produtor vê os modelos de todos os espetáculos, mesmo com vínculo antigo."""
        modelo = ModeloEvento.objects.create(nome="Festival", dados=copia.fotografar(self.e), evento_origem=self.e,
                                             criado_por=self.adm)
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        AcessoEspetaculo.objects.create(membro=paulo.membro_equipe, evento=self.evento("Outro evento"), perfil=Perfil.PORTARIA)
        self.client.force_login(paulo)
        self.assertNotEqual(self.client.get(reverse("eventos:usar_modelo", args=[modelo.pk])).status_code, 404)
        self.assertContains(self.client.get(reverse("eventos:modelos")), "Festival")

    def test_modelo_com_email_ou_entrada_apagados_ainda_cria(self):
        dados = copia.fotografar(self.e)
        dados["comunicacoes"] = [{"modelo_id": 999999, "gatilho": "antes", "deslocamento": 1, "ativa": True}]
        dados["ingressos"][0]["entradas"].append(999999)
        novo = copia.criar(dados, "Edição nova", self.adm)
        self.assertFalse(novo.comunicacoes.exists())
        self.assertEqual(TipoIngresso.objects.filter(evento=novo).count(), 1)


class IncentivoRevisao(ComEntidade):
    def test_comunicacao_agendada_nao_vai_por_ingresso_de_lote(self):
        from comunicacao import agendadas
        from comunicacao.models import ComunicacaoAgendada, ModeloEmail

        _, lote = self.lote(3)
        c = ComunicacaoAgendada.objects.create(evento=self.e, modelo=ModeloEmail.objects.first(),
                                               gatilho=ComunicacaoAgendada.Gatilho.DIAS_ANTES, deslocamento=400)
        ids = set(agendadas._ingressos(c, timezone.now()).values_list("pk", flat=True))
        self.assertFalse(ids & set(Ingresso.objects.filter(item__pedido=lote.pedido).values_list("pk", flat=True)))

    def test_ingresso_conta_numa_cota_de_preco_so(self):
        from types import SimpleNamespace

        from incentivo import servicos as inc

        barata = inc.LinhaCota("popular", "Popular", "preco_maximo", "", Decimal(10), Decimal("20.00"), meta=1)
        media = inc.LinhaCota("media", "Média", "preco_maximo", "", Decimal(10), Decimal("50.00"), meta=5)
        item = SimpleNamespace(sessao_id=None, valor_final=Decimal("15.00"), pedido_id=1, tipo_entrada_id=None,
                               preco_unitario=Decimal("15.00"), ingresso=None)
        inc._contar([item, item, item], [], [media, barata], {})
        self.assertEqual((barata.realizado, media.realizado), (1, 2))  # enche a mais barata e passa para a próxima


class Planilhas(ComCartaoPago):
    def test_celula_que_vira_formula_ganha_apostrofo(self):
        from comum.planilha import celula

        self.assertEqual(celula('=HYPERLINK("x")'), "'=HYPERLINK(\"x\")")
        self.assertEqual(celula("@SUM(A1)"), "'@SUM(A1)")
        self.assertEqual(celula("-10,00"), "-10,00")
        self.assertEqual(celula("Maria"), "Maria")
        self.assertEqual(celula(-5), -5)

    def test_limites_que_davam_erro_500(self):
        from cadastros import servicos as cad
        from incentivo import regras

        dados = dict.fromkeys(cad.CAMPOS, "") | {"nome": "Teatro novo", "uf": "MG", "fuso_horario": "America/Sao_Paulo",
                                                 "capacidade_maxima": "99999999999"}
        self.assertEqual(cad.validar(dados)["capacidade_maxima"], "Use até 1.000.000 lugares")
        d, _, _ = regras.formulario()
        d.update({"prazo_prestacao_dias": "99999", "guarda_anos": "5"})
        _, erros = regras.validar(d, [], [])
        self.assertEqual(erros["prazo_prestacao_dias"], "Use um número até 32.767")
        self.assertNotIn("guarda_anos", erros)


class PedidosRevisao(Comprador):
    def test_clique_duplo_em_continuar_fica_num_pedido_so(self):
        self.u = self.comprador()
        self.client.force_login(self.u)
        self.adicionar(1, 0)
        carrinho = Carrinho.objects.get(usuario=self.u)
        agora = timezone.now()
        primeiro = compra.continuar(self.u, carrinho, agora)
        self.assertEqual(compra.continuar(self.u, carrinho, agora), primeiro)  # o 2º chega com o carrinho já vazio
        self.assertEqual(Pedido.objects.filter(comprador=self.u).count(), 1)

    def test_refazer_duas_vezes_nao_duplica_o_carrinho(self):
        pedido = self.ate_pagamento(1, 0)
        Pedido.objects.filter(pk=pedido.pk).update(situacao=Pedido.Situacao.EXPIRADO)
        pedido.refresh_from_db()
        compra.refazer(pedido)
        compra.refazer(pedido)
        self.assertEqual(Carrinho.objects.get(usuario=self.u).itens.count(), 1)

    def test_pix_pago_de_pedido_desistido_vai_para_o_financeiro(self):
        pedido = self.ate_pagamento(1, 0)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        Pedido.objects.filter(pk=pedido.pk).update(situacao=Pedido.Situacao.CANCELADO)
        r = processar_aviso("ev-desistiu", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        self.assertEqual(r, "apos_expirar")
        pedido.refresh_from_db()
        cobranca.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.PAGO_APOS_EXPIRAR)
        self.assertEqual(cobranca.valor_pago, cobranca.valor_cobrado)

    def test_cupom_nao_muda_com_pix_ja_gerado(self):
        pedido = self.ate_pagamento(1, 0)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        n, motivo = compra.aplicar_cupom_no_pedido(pedido, "QUALQUER", self.u, timezone.now())
        self.assertEqual(n, 0)
        self.assertIn("Pix já foi gerado", motivo)


class FusoDoEvento(ComCartaoPago):
    def test_ingresso_mostra_o_horario_no_fuso_do_evento(self):
        from pedidos.emissao import detalhes

        Evento.objects.filter(pk=self.e.pk).update(fuso_horario="America/Manaus")
        ingresso = Ingresso.objects.filter(item__pedido=self.pedido).select_related("sessao__evento_local__evento").first()
        manaus = timezone.localtime(ingresso.sessao.inicio, ZoneInfo("America/Manaus"))
        self.assertEqual(detalhes(ingresso)["sessao"], manaus.strftime("%d/%m/%Y %H:%M"))


class KitCliqueDuplo(ComKitAVenda):
    def test_clique_duplo_em_pagar_fica_num_pedido_so(self):
        from kits.models import Kit

        primeiro = self.reservar(2)
        self.assertEqual(self.reservar(2), primeiro)
        self.assertEqual(Pedido.objects.filter(tipo=Pedido.Tipo.KITS).count(), 1)
        self.assertEqual(Kit.objects.get(pk=self.kit.pk).ocupados, 2)
        self.reservar(1)  # outra quantidade é outro pedido
        self.assertEqual(Pedido.objects.filter(tipo=Pedido.Tipo.KITS).count(), 2)

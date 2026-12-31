"""Tela de check-in (P01–P04, HU-070, HU-071, HU-074, HU-176)."""
from datetime import timedelta

from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from contas.models import AcessoEspetaculo, Perfil
from eventos.models import Sessao
from pedidos.emissao import token_qr
from pedidos.models import Ingresso, ItemPedido
from portaria import checkin as ck
from portaria.models import AcessoPortaria, Entrada, Leitor, Ocorrencia, Origem
from tests.test_eventos import membro
from tests.test_portaria_equipe import ComEquipe


class ComIngressos(ComEquipe):
    def setUp(self):
        super().setUp()
        p = self.pedido(2, 1)
        self.ingressos = []
        for n, item in enumerate(p.itens.order_by("pk")):
            self.ingressos.append(Ingresso.objects.create(
                item=item, sessao=self.sessao, codigo_curto=f"ABC{n}DEF", qr_token=token_qr(f"ABC{n}DEF"),
                participante_nome=f"Participante {n}", participante_email=f"p{n}@exemplo.test",
                eh_meia=item.tipo_entrada_id == self.meia.pk, situacao=Ingresso.Situacao.DISPONIVEL,
            ))
        self.inteira1, self.inteira2, self.meia1 = self.ingressos
        self.outra = Sessao.objects.create(evento_local=self.sessao.evento_local, inicio=self.sessao.inicio + timedelta(days=1))
        AcessoPortaria.objects.create(evento=self.e, usuario=self.eva, valido_ate=self.sessao.inicio + timedelta(days=2))
        # Portaria só no espetáculo liberado (A1)
        AcessoEspetaculo.objects.create(membro=self.eva.membro_equipe, evento=self.e, perfil=Perfil.PORTARIA)

    def entrar(self, usuario=None, sessao=None):
        self.client.force_login(usuario or self.eva)
        return self.client.post(reverse("portaria:sessao", args=[self.e.pk]), {"sessao": (sessao or self.sessao).pk})

    def ler(self, codigo, chave="", **extra):
        return self.client.post(reverse("portaria:ler", args=[self.e.pk]), {"codigo": codigo, "chave": chave, **extra})


class Leitura(ComIngressos):
    def test_confirmar_sessao_antes_da_primeira_leitura(self):
        self.client.force_login(self.eva)
        r = self.client.get(reverse("portaria:ler", args=[self.e.pk]))
        self.assertRedirects(r, reverse("portaria:sessao", args=[self.e.pk]))
        r = self.entrar()
        self.assertRedirects(r, reverse("portaria:ler", args=[self.e.pk]))
        r = self.client.get(reverse("portaria:ler", args=[self.e.pk]))
        self.assertContains(r, "0</strong> presentes de 3 válidos")
        self.assertContains(r, "Leitor 1")
        self.assertIn(ck.COOKIE_LEITOR, self.client.cookies)

    def test_qr_valido_libera_e_segunda_leitura_e_ja_utilizado(self):
        self.entrar()
        r = self.ler(self.inteira1.qr_token, chave="k-1")
        self.assertContains(r, "Entrada liberada")
        self.assertContains(r, "Participante 0")
        self.assertContains(r, "Leitor 1 · Eva Martins")
        self.assertContains(r, "1</strong> presente de 3 válidos")
        e = Entrada.objects.get(ingresso=self.inteira1)
        self.assertEqual((e.origem, e.operador, e.sessao), (Origem.QR, self.eva, self.sessao))
        self.inteira1.refresh_from_db()
        self.assertEqual(self.inteira1.situacao, Ingresso.Situacao.USADO)

        r = self.ler(self.inteira1.qr_token, chave="k-2")
        self.assertContains(r, "Já utilizado neste leitor")
        self.assertEqual(Entrada.objects.count(), 1)
        self.assertTrue(Ocorrencia.objects.filter(motivo=Ocorrencia.Motivo.JA_UTILIZADO).exists())

    def test_ja_utilizado_em_outro_leitor_mostra_onde(self):
        self.entrar()
        self.ler(self.inteira1.qr_token, chave="k-1")
        self.client.cookies.pop(ck.COOKIE_LEITOR)
        r = self.ler(self.inteira1.qr_token, chave="k-2")
        self.assertContains(r, "Já utilizado")
        self.assertContains(r, "no Leitor 1 (Eva Martins)")
        self.assertContains(r, "leitura-ja_utilizado")
        self.assertContains(r, "Recusado · já utilizado")
        self.assertContains(r, "Ler próximo QR Code")
        self.assertEqual(Leitor.objects.filter(evento=self.e).count(), 2)

    def test_mesma_chave_reenviada_devolve_entrada_confirmada(self):
        """Conexão caiu depois do envio: reenviar ou consultar a chave não vira 'Já utilizado'."""
        self.entrar()
        self.ler(self.inteira1.qr_token, chave="k-1")
        r = self.ler(self.inteira1.qr_token, chave="k-1")
        self.assertContains(r, "Entrada confirmada")
        r = self.client.get(reverse("portaria:consultar", args=[self.e.pk, "k-1"]))
        self.assertContains(r, "Entrada confirmada")
        r = self.client.get(reverse("portaria:consultar", args=[self.e.pk, "nao-existe"]), follow=True)
        self.assertContains(r, "Essa leitura não foi registrada")
        self.assertFalse(Ocorrencia.objects.exists())

    def test_recusas_outra_sessao_cancelado_invalido_e_codigo_digitado(self):
        self.entrar()
        Ingresso.objects.filter(pk=self.inteira2.pk).update(sessao=self.outra)
        r = self.ler(self.inteira2.qr_token)
        self.assertContains(r, "Ingresso de outra sessão")
        self.assertContains(r, "leitura-outra_sessao")
        self.assertContains(r, "Oriente a voltar na sessão do ingresso")
        Ingresso.objects.filter(pk=self.inteira2.pk).update(sessao=self.sessao, situacao=Ingresso.Situacao.CANCELADO)
        self.assertContains(self.ler(self.inteira2.qr_token), "Ingresso cancelado")
        self.assertContains(self.ler("GS1.ABC0DEF.assinatura-falsa"), "Código inválido")
        motivos = set(Ocorrencia.objects.values_list("motivo", flat=True))
        self.assertEqual(motivos, {"outra_sessao", "cancelado", "invalido"})
        self.assertFalse(Entrada.objects.exists())
        # Código curto digitado (leitor quebrado): vale, com origem busca.
        r = self.ler("abc0-def")
        self.assertContains(r, "Entrada liberada")
        self.assertEqual(Entrada.objects.get().origem, Origem.BUSCA_MANUAL)

    def test_meia_pede_documento_e_pode_ser_recusada(self):
        self.entrar()
        r = self.ler(self.meia1.qr_token)
        self.assertContains(r, "Meia-entrada · confira o documento")
        self.assertFalse(Entrada.objects.exists())
        url = reverse("portaria:ler", args=[self.e.pk])
        r = self.client.post(url, {"acao": f"recusar-meia-{self.meia1.pk}", "origem": "qr"})
        self.assertContains(r, "Meia recusada")
        self.assertTrue(Ocorrencia.objects.filter(motivo=Ocorrencia.Motivo.MEIA_RECUSADA).exists())
        r = self.client.post(url, {"acao": f"ingresso-{self.meia1.pk}", "origem": "qr", "documento": "1", "chave": "m-1"})
        self.assertContains(r, "Entrada liberada")
        e = Entrada.objects.get()
        self.assertTrue(e.documento_conferido)
        self.assertEqual(e.origem, Origem.QR)


class Busca(ComIngressos):
    def test_busca_por_nome_pedido_e_cpf_so_na_sessao(self):
        self.entrar()
        Ingresso.objects.filter(pk=self.inteira2.pk).update(sessao=self.outra)
        url = reverse("portaria:buscar", args=[self.e.pk])
        r = self.client.get(url, {"q": "participante"})
        self.assertContains(r, "Participante 0")
        self.assertNotContains(r, "Participante 1")
        numero = self.inteira1.item.pedido.numero
        self.assertContains(self.client.get(url, {"q": f"#{numero}"}), "Participante 0")
        self.assertContains(self.client.get(url, {"q": "x"}), "Digite pelo menos 2 caracteres")
        self.assertContains(self.client.get(url, {"q": "ninguém"}), "Nada encontrado nesta sessão")

        r = self.client.get(url, {"q": "participante", "ingresso": self.meia1.pk})
        self.assertContains(r, "Documento da meia-entrada conferido")
        r = self.client.post(reverse("portaria:ler", args=[self.e.pk]),
                             {"acao": f"ingresso-{self.meia1.pk}", "origem": "busca", "documento": "1", "chave": "b-1"})
        self.assertContains(r, "Entrada liberada")
        self.assertEqual(Entrada.objects.get().origem, Origem.BUSCA_MANUAL)
        r = self.client.get(url, {"q": "participante"})
        self.assertContains(r, "Já entrou às")
        # Ingresso de outra sessão não abre pela busca.
        self.assertEqual(self.client.get(url, {"ingresso": self.inteira2.pk}).status_code, 404)


class Acesso(ComIngressos):
    def test_revogado_e_bloqueado_na_proxima_leitura(self):
        self.entrar()
        AcessoPortaria.objects.filter(usuario=self.eva).update(revogado_em=timezone.now())
        r = self.ler(self.inteira1.qr_token)
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "Seu acesso foi revogado. Fale com o responsável.", status_code=403)
        self.assertFalse(Entrada.objects.exists())

    def test_expirado_sem_equipe_e_perfis(self):
        AcessoPortaria.objects.filter(usuario=self.eva).update(valido_ate=timezone.now() - timedelta(minutes=1))
        self.client.force_login(self.eva)
        r = self.client.get(reverse("portaria:sessao", args=[self.e.pk]))
        self.assertContains(r, "Seu acesso a este evento terminou", status_code=403)
        self.assertContains(self.client.get(reverse("portaria:lista")), "nenhum evento agora")

        bruno = membro("bruno@expressar.test", Perfil.PORTARIA)
        self.client.force_login(bruno)
        self.assertEqual(self.client.get(reverse("portaria:sessao", args=[self.e.pk])).status_code, 403)
        self.client.force_login(membro("fin2@expressar.test", Perfil.FINANCEIRO))
        self.assertEqual(self.client.get(reverse("portaria:lista")).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("portaria:lista")).status_code, 302)

    def test_administrador_opera_sem_acesso_e_lista_leva_direto(self):
        self.entrar(self.adm)
        self.assertContains(self.ler(self.inteira1.qr_token), "Entrada liberada")
        self.client.force_login(self.eva)
        self.assertRedirects(self.client.get(reverse("portaria:lista")), reverse("portaria:sessao", args=[self.e.pk]))

    def test_login_da_portaria_vai_para_o_check_in(self):
        self.eva.set_password("senha-teste-123")
        self.eva.save()
        r = self.client.post(reverse("login"), {"username": self.eva.email, "password": "senha-teste-123"})
        self.assertRedirects(r, reverse("portaria:lista"), fetch_redirect_response=False)

    def test_aba_portaria_do_painel_tem_link_e_qr(self):
        self.client.force_login(self.adm)
        r = self.client.get(reverse("eventos:portaria", args=[self.e.pk]))
        self.assertContains(r, "Abrir a tela de check-in")
        self.assertContains(r, reverse("portaria:sessao", args=[self.e.pk]))
        self.assertContains(r, "QR Code da tela de check-in")


class Teste(ComIngressos):
    def test_modo_teste_nao_grava_nada(self):
        self.entrar()
        url = reverse("portaria:teste", args=[self.e.pk])
        r = self.client.get(url, {"caso": "ja"})
        self.assertContains(r, "Modo de teste")
        self.assertContains(r, "Já utilizado")
        r = self.client.post(url, {"codigo": self.inteira1.qr_token})
        self.assertContains(r, "Leitura OK")
        self.assertContains(self.client.post(url, {"codigo": "lixo.qualquer"}), "Código inválido")
        self.assertFalse(Entrada.objects.exists())
        self.assertFalse(Ocorrencia.objects.exists())


class Concorrencia(TestCase):
    """Duas leituras do mesmo ingresso: o OneToOne garante uma entrada só (o serviço trata o IntegrityError)."""

    def test_unico_por_ingresso(self):
        self.assertTrue(Entrada._meta.get_field("ingresso").one_to_one)


class LeituraSimultanea(TransactionTestCase):
    """Plano de UX, E3: dois aparelhos leem o mesmo QR ao mesmo tempo, em duas conexões reais ao PostgreSQL.

    O primeiro grava a entrada e segura a transação; o segundo fica esperando o índice único e,
    quando o primeiro confirma, recebe "Já utilizado". Fica uma entrada só.
    """

    def test_dois_aparelhos_mesmo_ingresso(self):
        from tests.test_pagamento import Cenario, em_paralelo

        cenario = Cenario()
        cenario.assertTrue = self.assertTrue
        cenario.montar()
        item = ItemPedido.objects.get(pedido=cenario.pedido_)
        ingresso = Ingresso.objects.create(item=item, sessao=cenario.sessao, codigo_curto="SIM001", qr_token=token_qr("SIM001"),
                                           participante_nome="Maria", participante_email="maria@email.test",
                                           situacao=Ingresso.Situacao.DISPONIVEL)
        a = Leitor.objects.create(evento=cenario.evento, nome="Portão A", identificador_aparelho="aparelho-a")
        b = Leitor.objects.create(evento=cenario.evento, nome="Portão B", identificador_aparelho="aparelho-b")

        def ler(leitor, chave):
            return ck.ler(cenario.sessao, leitor, cenario.adm, Ingresso.objects.get(pk=ingresso.pk), Origem.QR, chave).titulo

        r = em_paralelo(lambda: ler(a, "chave-a"), lambda: ler(b, "chave-b"))
        self.assertTrue(r["segundo_esperou"])
        self.assertEqual((r["primeiro"], r["segundo"]), ("Entrada liberada", "Já utilizado"))
        self.assertEqual(Entrada.objects.filter(ingresso=ingresso).count(), 1)


class BuscaComMuitos(ComIngressos):
    """2ª revisão de UX: 50 correspondências e só 20 na tela, sem aviso. Agora avisa, mostra mais e volta ao lugar."""

    def setUp(self):
        super().setUp()
        for n in range(25):
            item = ItemPedido.objects.get(pk=self.inteira1.item_id)
            item.pk = None
            item.save()
            Ingresso.objects.create(item=item, sessao=self.sessao, codigo_curto=f"MUI{n:02d}X", qr_token=token_qr(f"MUI{n:02d}X"),
                                    participante_nome=f"Comprador {n:02d}", participante_email=f"c{n}@exemplo.test",
                                    situacao=Ingresso.Situacao.DISPONIVEL)

    def test_avisa_o_corte_e_mostra_mais(self):
        achados, mais = ck.buscar_com_mais(self.sessao, "comprador")
        self.assertEqual((len(achados), mais), (20, True))
        self.assertEqual(ck.buscar_com_mais(self.sessao, "comprador", 40)[1], False)
        self.entrar()
        url = reverse("portaria:buscar", args=[self.e.pk])
        r = self.client.get(url, {"q": "comprador"})
        self.assertContains(r, "Mostrando os primeiros 20. Refine a busca ou veja mais.")
        self.assertContains(r, "Comprador 19")
        self.assertNotContains(r, "Comprador 20")
        self.assertContains(r, "&amp;n=40#a-")
        r = self.client.get(url, {"q": "comprador", "n": "40"})
        self.assertContains(r, "Comprador 24")
        self.assertContains(r, "25 encontrados nesta sessão.")
        self.assertNotContains(r, "Ver mais resultados")
        # Lista curta: sem e-mail nem pedido; no detalhe, e-mail mascarado e volta ao mesmo item.
        self.assertNotContains(r, "c0@exemplo.test")
        self.assertNotContains(r, "pedido #")
        ing = Ingresso.objects.get(codigo_curto="MUI22X")
        r = self.client.get(url, {"q": "comprador", "n": "40", "ingresso": ing.pk})
        self.assertContains(r, "c***@exemplo.test")
        self.assertContains(r, f"?q=comprador&amp;n=40#a-{ing.pk}")
        # Valores fora da faixa caem no padrão ou no máximo.
        self.assertEqual(self.client.get(url, {"q": "comprador", "n": "abc"}).status_code, 200)
        self.assertContains(self.client.get(url, {"q": "comprador", "n": "9999"}), "Comprador 24")


class BuscaNoLimite(BuscaComMuitos):
    """3ª revisão de UX: com mais resultados que o teto, "Ver mais" repetia a mesma lista. Teto reduzido a 24, 25 e 26
    para cobrir, com 25 correspondências, os casos 201, 200 e 199 do relatório."""

    def buscar(self, teto):
        from unittest import mock

        self.entrar()
        with mock.patch.object(ck, "BUSCA_MAXIMO", teto):
            return self.client.get(reverse("portaria:buscar", args=[self.e.pk]), {"q": "comprador", "n": "999"})

    def test_acima_do_teto_pede_para_refinar_sem_ver_mais(self):
        r = self.buscar(24)
        self.assertContains(r, "Há mais de 24 resultados. Refine pelo nome, código do ingresso ou número do pedido.")
        self.assertNotContains(r, "Ver mais resultados")

    def test_no_teto_ou_abaixo_mostra_todos(self):
        for teto in (25, 26):
            r = self.buscar(teto)
            self.assertContains(r, "25 encontrados nesta sessão.")
            self.assertNotContains(r, "Ver mais resultados")
            self.assertNotContains(r, "Há mais de")

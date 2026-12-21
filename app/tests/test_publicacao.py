"""Marco 1, assistente etapa 4 Revisar e publicar e imagens do Básico
(HU-012, 130, 142, 143, 145, 147, 148, 181)."""
import io
import re
from datetime import date, datetime, time, timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from configuracoes.models import ContaRecebimento
from contas.models import Perfil
from cupons import rapido
from cupons.models import Cupom
from eventos import imagens, publicacao
from eventos import servicos as ev
from eventos.models import Evento, HistoricoStatusEvento, ImagemEvento, JanelaVenda
from eventos.servicos import SessaoInformada
from eventos.tasks import publicar_agendados
from ingressos import servicos as ing
from privacidade.models import RegistroAuditoria
from tests.test_eventos import AGORA, SP, Base, membro


def foto(largura=1600, altura=800, formato="PNG", nome=None):
    buf = io.BytesIO()
    Image.new("RGB", (largura, altura), (30, 60, 120)).save(buf, formato)
    return SimpleUploadedFile(nome or f"foto.{formato.lower()}", buf.getvalue(), content_type=f"image/{formato.lower()}")


class ComEvento(Base):
    """Festival com 2 sessões em 19 e 20/12/2026 no UNIFEMM (520 lugares); relógio em AGORA (01/12/2026)."""

    def setUp(self):
        self.e = self.evento()
        r = ev.salvar_data_e_local(
            self.e,
            [SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk),
             SessaoInformada(date(2026, 12, 20), time(16, 30), self.unifemm.pk)],
            {self.unifemm.pk: 520},
            AGORA,
        )
        assert r.ok, r.erros
        self.e.refresh_from_db()

    def ingresso(self, preco="80,00", evento=None):
        evento = evento or self.e
        dados = ing.formulario_do_modelo(evento, "inteira_meia")
        dados.update(preco_inteira=preco)
        if preco == "0,00":
            dados["tem_meia"] = ""
        leitura = ing.validar(evento, dados)
        assert leitura.ok, leitura.erros
        return ing.salvar(evento, leitura)

    def imagem(self, evento=None):
        enviadas, recusadas = imagens.enviar(evento or self.e, [foto()])
        assert not recusadas, recusadas
        return enviadas[0]

    def conta(self):
        ContaRecebimento.objects.create(situacao=ContaRecebimento.Situacao.CONECTADA)


class ImagensDoCarrossel(ComEvento):
    def test_aceita_e_comprime_em_webp(self):
        enviadas, recusadas = imagens.enviar(self.e, [foto(3200, 1600, "JPEG")])
        self.assertEqual(recusadas, [])
        im = enviadas[0]
        self.assertEqual(im.ordem, 0)
        self.assertTrue(im.arquivo.name.endswith(".webp"))
        with Image.open(im.arquivo) as gravada:
            self.assertEqual(gravada.size, (2400, 1200))

    def test_recusa_com_motivo_e_aceita_as_outras(self):
        grande = SimpleUploadedFile("cartaz.png", b"\0" * int(8.4 * 1024 * 1024), content_type="image/png")
        enviadas, recusadas = imagens.enviar(
            self.e, [grande, foto(800, 400, nome="pequena.png"), SimpleUploadedFile("texto.png", b"oi"), foto()]
        )
        self.assertEqual(len(enviadas), 1)
        self.assertEqual(recusadas, [
            ("cartaz.png", "8,4 MB, acima de 5 MB"),
            ("pequena.png", "800×400 px, abaixo do mínimo de 1200×600"),
            ("texto.png", "Não é uma imagem JPG, PNG ou WebP"),
        ])

    def test_maximo_de_10(self):
        imagens.enviar(self.e, [foto() for _ in range(9)])
        enviadas, recusadas = imagens.enviar(self.e, [foto(), foto(nome="a-mais.png")])
        self.assertEqual(len(enviadas), 1)
        self.assertEqual(recusadas, [("a-mais.png", "O evento já tem 10 imagens (máximo)")])

    def test_capa_mover_excluir_e_texto_alternativo(self):
        a, b, c = (self.imagem() for _ in range(3))
        imagens.definir_capa(c)
        self.assertEqual(list(ImagemEvento.objects.filter(evento=self.e).values_list("pk", flat=True)), [c.pk, a.pk, b.pk])
        imagens.mover(b, -1)
        self.assertEqual(list(ImagemEvento.objects.filter(evento=self.e).values_list("pk", flat=True)), [c.pk, b.pk, a.pk])
        imagens.excluir(c)
        self.assertEqual(list(ImagemEvento.objects.filter(evento=self.e).values_list("ordem", "pk")), [(0, b.pk), (1, a.pk)])
        imagens.salvar_textos(self.e, {a.pk: "  Bailarinas no palco  "})
        a.refresh_from_db()
        self.assertEqual(a.texto_alternativo, "Bailarinas no palco")


class Checklist(ComEvento):
    def itens(self, grupo):
        return {i.texto: i for i in publicacao.checklist(self.e, AGORA)[grupo]}

    def test_sem_imagem_nao_publica(self):
        check = publicacao.checklist(self.e, AGORA)
        self.assertFalse(check["pode_publicar"])
        self.assertFalse(self.itens("publicar")["Ao menos 1 imagem"].ok)
        self.assertTrue(self.itens("publicar")["Sessões e local"].ok)

    def test_publicar_nao_exige_ingresso_nem_conta(self):
        self.imagem()
        self.assertTrue(publicacao.checklist(self.e, AGORA)["pode_publicar"])
        kits, ingressos = self.itens("kits"), self.itens("ingressos")
        self.assertFalse(kits["Ao menos 1 kit"].ok)
        self.assertFalse(kits["Conta de recebimento configurada e testada"].ok)
        self.assertEqual(list(ingressos), ["Data, local e capacidade", "Ao menos 1 ingresso"])
        self.assertTrue(ingressos["Data, local e capacidade"].ok)
        self.assertFalse(ingressos["Ao menos 1 ingresso"].ok)

    def test_pendencias_por_acao_gratuito_nao_pede_conta(self):
        self.ingresso("0,00")
        self.imagem()
        self.assertEqual({k: i.ok for k, i in self.itens("ingressos").items()},
                         {"Data, local e capacidade": True, "Ao menos 1 ingresso": True})
        self.assertEqual(publicacao.requisitos_venda(self.e, JanelaVenda.Tipo.INGRESSOS), [])

    def test_pendencias_por_acao_pago_pede_conta(self):
        self.ingresso()
        self.assertFalse(self.itens("ingressos")["Conta de recebimento configurada e testada"].ok)
        self.conta()
        self.assertTrue(self.itens("ingressos")["Conta de recebimento configurada e testada"].ok)


    def test_sessao_que_ja_passou_bloqueia(self):
        self.imagem()
        depois = datetime(2026, 12, 19, 17, 0, tzinfo=SP)
        item = {i.texto: i for i in publicacao.checklist(self.e, depois)["publicar"]}["Sessões e local"]
        self.assertFalse(item.ok)
        self.assertEqual(item.falta, "A Sessão 1 (19/12/2026 16:30) já passou")
        self.assertEqual(item.etapa, "data_e_local")

    def test_sem_sessao_publica_so_com_o_nome(self):
        """Evento só idealizado na venda dos kits: data e local a definir não bloqueiam a publicação."""
        outro = self.evento("Festival Expressar 2027")
        self.assertEqual(publicacao.problemas_de_sessoes(outro, AGORA), {})
        check = publicacao.checklist(outro, AGORA)
        self.assertTrue(check["pode_publicar"])
        self.assertFalse(check["data_e_local_definidos"])
        self.assertEqual([i.texto for i in check["publicar"]], ["Nome do evento"])
        ingressos = {i.texto: i for i in check["ingressos"]}
        self.assertEqual(list(ingressos), ["Data, local e capacidade", "Ao menos 1 imagem", "Ao menos 1 ingresso"])
        self.assertEqual(ingressos["Data, local e capacidade"].falta, "Data e local a definir: informe data, local e capacidade")
        self.assertEqual(ingressos["Data, local e capacidade"].etapa, "data_e_local")
        self.assertEqual(publicacao.requisitos_venda(outro, "ingressos"),
                         ["data e local a definir", "nenhuma imagem do evento", "nenhum ingresso cadastrado"])
        self.assertEqual(publicacao.publicar(outro, self.adm, AGORA), [])
        outro.refresh_from_db()
        self.assertEqual(outro.status, Evento.Status.PUBLICADO)
        self.assertIsNone(outro.data_local_definidos_em)

    def test_sem_nome_nao_publica_mesmo_sem_sessao(self):
        outro = self.evento("Recital")
        Evento.objects.filter(pk=outro.pk).update(nome=" ")
        outro.refresh_from_db()
        self.assertFalse(publicacao.checklist(outro, AGORA)["pode_publicar"])

    def test_publicado_sem_imagem_continua_no_ar_ao_receber_sessoes(self):
        """HU-012: a imagem que falta só fecha a venda de ingressos de um evento já no ar."""
        outro = self.evento("Festival Expressar 2027")
        publicacao.publicar(outro, self.adm, AGORA)
        outro.refresh_from_db()
        ev.salvar_data_e_local(outro, [SessaoInformada(date(2027, 3, 20), time(19, 0), self.unifemm.pk)],
                               {self.unifemm.pk: 520}, AGORA)
        outro.refresh_from_db()
        check = publicacao.checklist(outro, AGORA)
        self.assertNotIn("Ao menos 1 imagem", [i.texto for i in check["publicar"]])
        self.assertFalse({i.texto: i for i in check["ingressos"]}["Ao menos 1 imagem"].ok)
        self.assertIn("nenhuma imagem do evento", publicacao.requisitos_venda(outro, "ingressos"))

    def test_com_sessao_publicar_marca_data_e_local_definidos(self):
        self.imagem()
        publicacao.publicar(self.e, self.adm, AGORA)
        self.e.refresh_from_db()
        self.assertEqual(self.e.data_local_definidos_em, AGORA)

    def test_sem_sessao_nao_agenda_venda_de_ingressos(self):
        outro = self.evento("Festival Expressar 2027")
        dados = {**publicacao.formulario(outro), "ingressos_escolha": "por_data", "ingressos_inicio": "2027-01-10T10:00"}
        self.assertEqual(publicacao.validar(outro, dados, AGORA).erros,
                         {"ingressos_escolha": "Informe data e local para agendar a venda de ingressos"})
        self.assertEqual(publicacao.formulario(outro)["ingressos_escolha"], "fechada")

    def test_recomendados(self):
        self.imagem()
        rec = self.itens("recomendados")
        self.assertEqual(rec["Descrição com mais de 200 caracteres"].falta, "Adicione uma descrição com mais de 200 caracteres")
        self.assertEqual(rec["Texto alternativo em todas as imagens"].falta, "1 imagem(ns) sem texto alternativo")
        self.assertTrue(publicacao.checklist(self.e, AGORA)["pode_publicar"])


class EfeitoDaPublicacao(ComEvento):
    """Frases junto ao botão: o que o público verá e poderá comprar (HU-012)."""

    def setUp(self):
        super().setUp()
        self.imagem()

    def efeito(self, **mudancas):
        return publicacao.efeito(self.e, {**publicacao.formulario(self.e), **mudancas}, AGORA)

    def test_sem_ingresso_ninguem_compra(self):
        ef = self.efeito()
        self.assertEqual(ef["titulo"], "Se publicar agora")
        self.assertEqual(ef["linhas"], [
            "A página ficará visível na vitrine e para quem tiver o link.",
            "A venda de kits fica fechada.",
            "A venda de ingressos fica fechada até resolver: nenhum ingresso cadastrado.",
        ])
        self.assertEqual(ef["final"], "Ninguém poderá comprar ainda: a página só informa o evento.")

    def test_gratuito_abre_junto_com_a_pagina(self):
        self.ingresso("0,00")
        ef = self.efeito(ingressos_escolha="abrir")
        self.assertIn("A venda de ingressos abre junto com a página.", ef["linhas"])
        self.assertEqual(ef["final"], "O público já poderá comprar ingressos.")

    def test_pago_sem_conta_avisa_o_motivo(self):
        self.ingresso()
        ef = self.efeito(ingressos_escolha="abrir")
        self.assertIn("A venda de ingressos fica fechada até resolver: conta de recebimento não testada.", ef["linhas"])

    def test_agendado_so_por_link_e_venda_por_data(self):
        self.ingresso("0,00")
        ef = self.efeito(publicacao="agendar", publicar_em="2026-12-03T10:00", visibilidade="privado",
                         ingressos_escolha="por_data", ingressos_inicio="2026-12-05T10:00", ingressos_fim="")
        self.assertEqual(ef["titulo"], "Ao agendar")
        self.assertEqual(ef["linhas"][0], "Em 03/12/2026 10:00, a página ficará visível só para quem tiver o link.")
        self.assertIn("A venda de ingressos abre em 05/12/2026 10:00.", ef["linhas"])
        self.assertEqual(ef["final"], "Ninguém poderá comprar ainda: a página só informa o evento.")


class Publicar(ComEvento):
    def test_publicar_agora_registra_historico_e_auditoria(self):
        self.imagem()
        self.assertEqual(publicacao.publicar(self.e, self.adm, AGORA), [])
        self.e.refresh_from_db()
        self.assertEqual(self.e.status, Evento.Status.PUBLICADO)
        self.assertEqual(self.e.publicado_em, AGORA)
        h = HistoricoStatusEvento.objects.get(evento=self.e)
        self.assertEqual((h.de, h.para, h.usuario), ("rascunho", "publicado", self.adm))
        self.assertTrue(RegistroAuditoria.objects.filter(evento=self.e, acao="evento.publicar", usuario=self.adm).exists())

    def test_servidor_revalida_ao_publicar(self):
        pendencias = publicacao.publicar(self.e, self.adm, AGORA)
        self.assertEqual([i.texto for i in pendencias], ["Ao menos 1 imagem"])
        self.e.refresh_from_db()
        self.assertEqual(self.e.status, Evento.Status.RASCUNHO)

    def test_agendar_e_o_worker_publica_na_hora(self):
        self.imagem()
        quando = datetime(2026, 12, 2, 10, 0, tzinfo=SP)
        self.assertEqual(publicacao.agendar(self.e, self.adm, quando, AGORA), [])
        self.assertEqual(publicacao.publicar_agendados(AGORA), {"publicados": [], "pendentes": []})
        self.assertEqual(publicacao.publicar_agendados(quando), {"publicados": [self.e.pk], "pendentes": []})
        self.e.refresh_from_db()
        self.assertEqual((self.e.status, self.e.publicar_em), (Evento.Status.PUBLICADO, None))
        self.assertIsNone(HistoricoStatusEvento.objects.get(evento=self.e).usuario)

    def test_agendado_com_pendencia_fica_como_esta(self):
        self.imagem()
        publicacao.agendar(self.e, self.adm, datetime(2026, 12, 2, 10, 0, tzinfo=SP), AGORA)
        ImagemEvento.objects.all().delete()
        self.assertEqual(publicacao.publicar_agendados(datetime(2026, 12, 3, tzinfo=SP))["pendentes"], [self.e.pk])
        self.e.refresh_from_db()
        self.assertEqual(self.e.status, Evento.Status.RASCUNHO)

    def test_cancelar_agendamento(self):
        self.imagem()
        publicacao.agendar(self.e, self.adm, datetime(2026, 12, 2, 10, 0, tzinfo=SP), AGORA)
        publicacao.cancelar_agendamento(self.e, self.adm)
        self.e.refresh_from_db()
        self.assertIsNone(self.e.publicar_em)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="evento.cancelar_agendamento").exists())

    def test_tarefa_do_beat(self):
        self.assertEqual(publicar_agendados.delay().get(), {"publicados": [], "pendentes": []})


class JanelasDeVenda(ComEvento):
    def dados(self, **kw):
        return {**publicacao.formulario(self.e), **kw}

    def configurar(self, **kw):
        cfg = publicacao.validar(self.e, self.dados(**kw), AGORA)
        self.assertEqual(cfg.erros, {})
        publicacao.salvar(self.e, cfg, self.adm)

    def test_sugestao_a_partir_da_primeira_sessao(self):
        kits_ini, kits_fim = publicacao.sugestao(self.e)["kits"]
        self.assertEqual((kits_ini, kits_fim), (datetime(2026, 9, 20, 10, 0, tzinfo=SP), datetime(2026, 10, 20, 23, 59, tzinfo=SP)))
        self.assertEqual(publicacao.sugestao(self.e)["ingressos"], (datetime(2026, 11, 10, 10, 0, tzinfo=SP), None))
        dados = publicacao.formulario(self.e)
        self.assertEqual((dados["kits_escolha"], dados["ingressos_escolha"]), ("fechada", "por_data"))
        self.assertEqual(dados["ingressos_inicio"], "10/11/2026 10:00")

    def test_abrir_exige_ingresso_e_conta_para_ingresso_pago(self):
        self.imagem()
        cfg = publicacao.validar(self.e, self.dados(ingressos_escolha="abrir"), AGORA)
        self.assertEqual(cfg.erros, {"ingressos_escolha": "Não pode abrir: nenhum ingresso cadastrado"})
        self.ingresso()
        cfg = publicacao.validar(self.e, self.dados(ingressos_escolha="abrir"), AGORA)
        self.assertEqual(cfg.erros, {"ingressos_escolha": "Não pode abrir: conta de recebimento não testada"})
        self.conta()
        self.assertEqual(publicacao.validar(self.e, self.dados(ingressos_escolha="abrir"), AGORA).erros, {})

    def test_ingresso_gratuito_abre_sem_conta(self):
        self.ingresso("0,00")
        self.imagem()
        self.assertEqual(publicacao.requisitos_venda(self.e, "ingressos"), [])

    def test_kits_precisam_de_kit_e_conta(self):
        self.assertEqual(publicacao.requisitos_venda(self.e, "kits"), ["nenhum kit cadastrado", "conta de recebimento não testada"])

    def test_por_data_agendada_e_abre_so_publicado(self):
        self.ingresso()
        self.conta()
        self.imagem()
        self.configurar(ingressos_escolha="por_data", ingressos_inicio="10/11/2026 10:00", ingressos_fim="")
        j = publicacao.janela(self.e, "ingressos")
        antes = datetime(2026, 11, 1, tzinfo=SP)
        self.assertEqual(publicacao.estado(self.e, j, antes, publicado=True)["linha"],
                         "Fechada · abre em 10/11/2026 10:00 (agendada)")
        self.assertEqual(publicacao.situacao_vendas(self.e, antes, publicado=True)["linhas"], ["Ingressos a partir de 10/11/2026 10:00"])
        # Data chegou com o evento ainda em rascunho: só abre quando publicar (HU-147).
        self.assertFalse(publicacao.aberta(self.e, j, AGORA))
        publicacao.publicar(self.e, self.adm, AGORA)
        self.e.refresh_from_db()
        self.assertTrue(publicacao.aberta(self.e, j, AGORA))
        self.assertEqual(publicacao.situacao_vendas(self.e, AGORA)["linhas"], ["Ingressos à venda"])
        j.refresh_from_db()
        self.assertEqual(j.primeira_abertura_em, AGORA)

    def test_fechar_manual_dentro_do_periodo(self):
        self.ingresso("0,00")
        self.imagem()
        publicacao.publicar(self.e, self.adm, AGORA)
        self.e.refresh_from_db()
        self.configurar(ingressos_escolha="por_data", ingressos_inicio="10/11/2026 10:00", ingressos_fim="")
        j = publicacao.janela(self.e, "ingressos")
        self.assertTrue(publicacao.aberta(self.e, j, AGORA))
        j.estado_manual = JanelaVenda.Manual.FECHADA
        j.save()
        self.assertFalse(publicacao.aberta(self.e, j, AGORA))
        self.assertEqual(publicacao.situacao_vendas(self.e, AGORA)["linhas"], ["Vendas em breve"])

    def test_validacao_das_datas(self):
        cfg = publicacao.validar(self.e, self.dados(
            kits_escolha="por_data", kits_inicio="2026-12-10T10:00", kits_fim="",
            ingressos_escolha="por_data", ingressos_inicio="2026-12-10T10:00", ingressos_fim="2026-12-05T10:00",
            publicacao="agendar", publicar_em="2026-11-30T10:00",
        ), AGORA)
        self.assertEqual(cfg.erros, {
            "publicar_em": "Escolha uma data no futuro",
            "kits_fim": "Informe quando a venda de kits fecha",
            "ingressos_fim": "O fim precisa ser depois do início",
        })

    def test_mudancas_vao_para_a_auditoria(self):
        self.configurar(ingressos_escolha="por_data", ingressos_inicio="10/11/2026 10:00", ingressos_fim="")
        self.configurar(ingressos_escolha="por_data", ingressos_inicio="10/11/2026 10:00", ingressos_fim="")
        acoes = list(RegistroAuditoria.objects.filter(evento=self.e).values_list("acao", flat=True))
        self.assertEqual(acoes, ["venda.fechar", "venda.agendar"])

    def test_vendas_em_breve_sem_datas(self):
        self.assertEqual(publicacao.situacao_vendas(self.e, AGORA, publicado=True)["linhas"], ["Vendas em breve"])


class CupomDeLancamento(ComEvento):
    def test_gerar_codigo_legivel(self):
        self.assertRegex(rapido.gerar_codigo(self.e, "10"), r"^FESTIVAL10-[A-Z2-9]{4}$")

    def test_efeito_so_no_tipo_escolhido(self):
        self.ingresso()
        efeito = rapido.efeito(self.e, "percentual", rapido.ing.ler_dinheiro("10"), Cupom.ValePara.SO_INTEIRA)
        self.assertEqual(efeito[0]["texto"], "Inteira R$ 80,00 → R$ 72,00 · Meia R$ 40,00 sem desconto")
        efeito = rapido.efeito(self.e, "valor_ingresso", rapido.ing.ler_dinheiro("50,00"), Cupom.ValePara.INTEIRA_E_MEIA)
        self.assertEqual(efeito[0]["texto"], "Inteira R$ 80,00 → R$ 30,00 · Meia R$ 40,00 → R$ 0,00")

    def test_codigo_unico_sem_diferenciar_maiusculas(self):
        form = {**rapido.formulario(self.e), "codigo": "expr10-k7p2"}
        cupom, erros = rapido.salvar(self.e, rapido.validar(self.e, form), self.adm)
        self.assertEqual((cupom.codigo, erros), ("EXPR10-K7P2", {}))
        self.assertEqual(list(cupom.eventos.all()), [self.e])
        leitura = rapido.validar(self.e, {**form, "codigo": "Expr10-K7P2"})
        self.assertEqual(leitura.erros, {"codigo": "O código EXPR10-K7P2 já existe. Corrija ou gere outro."})

    def test_obrigatorios_e_limites(self):
        leitura = rapido.validar(self.e, {"codigo": "", "valor": "150", "tipo_desconto": "percentual", "limite_usos": "zero"})
        self.assertEqual(leitura.erros, {
            "codigo": "Informe o código ou clique em Gerar código",
            "valor": "O percentual vai até 100%",
            "limite_usos": "Informe um número inteiro positivo ou deixe vazio (sem limite)",
        })


class EtapaRevisarNaTela(ComEvento):
    """Telas com o relógio de verdade: as sessões ficam 60 dias à frente."""

    def setUp(self):
        self.e = self.evento()
        dia = (timezone.now() + timedelta(days=60)).astimezone(SP).date()
        r = ev.salvar_data_e_local(
            self.e, [SessaoInformada(dia, time(16, 30), self.unifemm.pk)], {self.unifemm.pk: 520}, timezone.now()
        )
        assert r.ok, r.erros
        self.client.force_login(self.adm)
        self.url = reverse("eventos:revisar", args=[self.e.pk])

    def test_sem_imagem_botao_publicar_desativado(self):
        r = self.client.get(self.url)
        self.assertContains(r, "Envie ao menos 1 imagem do evento")
        self.assertContains(r, 'value="publicar" disabled')
        self.assertContains(r, f'{reverse("eventos:basico", args=[self.e.pk])}?revisao=1')

    def test_efeito_junto_ao_botao_e_atualizado_pelo_htmx(self):
        tela = self.client.get(self.url)
        self.assertContains(tela, "Se publicar agora:")
        self.assertContains(tela, "Para abrir a venda de kits")
        self.assertContains(tela, "Para abrir a venda de ingressos")
        self.assertContains(tela, f'hx-post="{reverse("eventos:efeito", args=[self.e.pk])}"')
        self.ingresso("0,00")
        self.imagem()
        r = self.client.post(reverse("eventos:efeito", args=[self.e.pk]),
                             {**publicacao.formulario(self.e), "ingressos_escolha": "abrir"})
        self.assertContains(r, "A venda de ingressos abre junto com a página.")
        self.assertContains(r, "O público já poderá comprar ingressos.")
        self.assertEqual(self.client.get(reverse("eventos:efeito", args=[self.e.pk])).status_code, 405)

    def test_estado_agora_e_ao_publicar_e_botao_que_diz_o_que_faz(self):
        tela = self.client.get(self.url)
        self.assertContains(tela, "Agora: fechada · Ao publicar:", count=2)
        self.assertContains(tela, 'data-mostrar-se="ingressos_escolha=por_data"')
        self.assertContains(tela, 'data-mostrar-se="publicacao=agendar"')
        self.assertContains(tela, "revisar.js")
        self.assertContains(tela, ">Publicar evento</button>")
        self.imagem()
        self.ingresso("0,00")
        dados = {**publicacao.formulario(self.e), "acao": "salvar", "ingressos_escolha": "abrir"}
        self.assertContains(self.client.post(self.url, dados, follow=True), ">Publicar e abrir venda de ingressos</button>")
        # Sem kit cadastrado a venda de kits não abre: o botão não promete "as vendas".
        as_duas = {**dados, "kits_escolha": "abrir"}
        self.assertContains(self.client.post(self.url, as_duas, follow=True), ">Publicar e abrir venda de ingressos</button>")
        agendar = {**dados, "publicacao": "agendar", "publicar_em": ""}
        self.assertContains(self.client.post(self.url, agendar, follow=True), ">Agendar publicação</button>")
        # Abertura agendada: o botão diz que agenda a venda, e a opção se chama "Agendar abertura" (4ª rodada).
        por_data = {**dados, "ingressos_escolha": "por_data", "ingressos_inicio": "10/11/2030 10:00", "ingressos_fim": ""}
        tela = self.client.post(self.url, por_data, follow=True)
        self.assertContains(tela, ">Publicar e agendar venda de ingressos</button>")
        self.assertContains(tela, "> Agendar abertura</label>", count=2)

    def test_publicar_pela_tela(self):
        self.imagem()
        self.ingresso()
        r = self.client.post(self.url, {**publicacao.formulario(self.e), "acao": "publicar", "visibilidade": "privado"})
        self.assertRedirects(r, reverse("eventos:publicado", args=[self.e.pk]))
        tela = self.client.get(r.url)
        self.assertContains(tela, "Seu evento está no ar!")
        self.assertContains(tela, "só por link")
        self.e.refresh_from_db()
        self.assertEqual((self.e.status, self.e.visibilidade), (Evento.Status.PUBLICADO, Evento.Visibilidade.PRIVADO))
        pagina = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertContains(pagina, "Festival Expressar 2026")
        self.assertContains(pagina, "Inteira R$ 80,00")
        self.assertNotContains(pagina, "Pré-visualização")

    def test_agendar_pela_tela(self):
        self.imagem()
        quando = (timezone.now() + timedelta(days=2)).astimezone(SP).strftime("%Y-%m-%dT%H:%M")
        dados = {**publicacao.formulario(self.e), "acao": "publicar", "publicacao": "agendar", "publicar_em": quando}
        r = self.client.post(self.url, dados)
        self.assertContains(self.client.get(r.url), "Seu evento será publicado em")
        self.e.refresh_from_db()
        self.assertEqual(self.e.status, Evento.Status.RASCUNHO)
        self.client.post(r.url, {"acao": "cancelar-agendamento"})
        self.e.refresh_from_db()
        self.assertIsNone(self.e.publicar_em)

    def test_pagina_publica_so_de_evento_publicado(self):
        self.assertEqual(self.client.get(reverse("pagina_evento", args=[self.e.slug])).status_code, 404)

    def test_previa_so_para_a_equipe(self):
        self.imagem()
        r = self.client.get(reverse("eventos:previa", args=[self.e.pk]) + "?modo=celular")
        self.assertContains(r, "Pré-visualização — não publicado")
        self.assertContains(r, "moldura-celular")
        self.assertContains(r, "A prévia não permite compra.")
        self.client.logout()
        r = self.client.get(reverse("eventos:previa", args=[self.e.pk]))
        self.assertEqual(r.status_code, 302)

    def test_corrigir_a_partir_da_revisao_volta_direto(self):
        url = reverse("eventos:basico", args=[self.e.pk]) + "?revisao=1"
        r = self.client.get(url)
        self.assertContains(r, "Corrigindo a partir da revisão")
        self.assertContains(r, "Envie ao menos 1 imagem para publicar")
        r = self.client.post(url, {"nome": "Festival Expressar 2026", "classificacao": "L", "descricao": "",
                                   "acao": "revisao", "imagens": [foto()]})
        self.assertRedirects(r, self.url)
        self.assertEqual(ImagemEvento.objects.filter(evento=self.e).count(), 1)

    def test_imagem_recusada_aparece_na_lista(self):
        url = reverse("eventos:basico", args=[self.e.pk])
        r = self.client.post(url, {"nome": "Festival Expressar 2026", "classificacao": "L", "acao": "enviar-imagens",
                                   "imagens": [foto(800, 400, nome="pequena.png"), foto()]})
        self.assertContains(r, "pequena.png")
        self.assertContains(r, "800×400 px, abaixo do mínimo de 1200×600")
        self.assertContains(r, "Enviar outra versão")
        self.assertContains(r, "Capa do evento")

    def test_cupom_pela_tela_volta_a_revisao(self):
        self.ingresso()
        url = reverse("eventos:cupom", args=[self.e.pk])
        r = self.client.get(url)
        codigo = re.search(r'id="codigo" name="codigo" value="([^"]+)"', r.content.decode()).group(1)
        self.assertContains(r, "Inteira R$ 80,00 → R$ 72,00 · Meia R$ 40,00 → R$ 36,00")
        r = self.client.post(url, {"acao": "salvar", "codigo": codigo, "valor": "10", "tipo_desconto": "percentual",
                                   "vale_para": "so_inteira", "limite_usos": "", "valido_ate": ""})
        self.assertRedirects(r, self.url)
        tela = self.client.get(self.url)
        self.assertContains(tela, f"{codigo}</strong> · 10% · Só Inteira")
        self.assertContains(tela, "<s>R$ 80,00</s> → R$ 72,00")

    def test_financeiro_nao_publica(self):
        fin = membro("fin@expressar.test", Perfil.FINANCEIRO)
        self.client.force_login(fin)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.get(reverse("eventos:cupom", args=[self.e.pk])).status_code, 403)


class IngressoDoModeloVisivel(ComEvento):
    def test_formulario_do_modelo_grava_ingresso_visivel(self):
        """O modelo traz ``visivel=True`` (booleano); o ingresso não pode sair oculto."""
        self.assertTrue(self.ingresso().visivel)

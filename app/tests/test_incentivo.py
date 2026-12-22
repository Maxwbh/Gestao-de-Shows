"""Incentivo à cultura: regras (HU-190), evento incentivado (HU-191) e plano por cotas (HU-192)."""
from decimal import Decimal

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from cupons.models import Cupom
from eventos import publicacao
from incentivo import regras as rg
from incentivo import servicos as sv
from incentivo.models import CotaIncentivo, EventoIncentivado, RegraIncentivo
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Pedido
from privacidade.models import RegistroAuditoria
from tests.test_compra import Comprador

ROUANET = "Lei Rouanet (IN MinC nº 29/2026)"


class Base(Comprador):
    def setUp(self):
        super().setUp()
        self.regra = RegraIncentivo.objects.get(nome=ROUANET)
        self.client.force_login(self.adm)

    def marcar(self, **extra):
        dados = {"acao": "salvar", "regra": self.regra.pk, "numero_projeto": "PRONAC 26-1234", "proponente": "Escola Expressar",
                 "pat-nome-0": "Mineradora Alfa", "pat-cnpj-0": "11.222.333/0001-81", "pat-valor-0": "30.000,00",
                 "pat-nome-1": "Banco Beta", "pat-valor-1": "10.000,00", **extra}
        return self.client.post(reverse("incentivo:evento", args=[self.e.pk]), dados)

    def pagar(self, pedido):
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso(f"ev-{pedido.pk}", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())


class Regras(Base):
    def test_rouanet_pre_carregada_e_editavel(self):
        self.assertEqual(set(self.regra.cotas.values_list("chave", flat=True)), {"patrocinador", "proponente", "social", "popular"})
        self.assertEqual(self.regra.marcas.count(), 3)
        tela = self.client.get(reverse("incentivo:regras"))
        self.assertContains(tela, ROUANET)
        self.assertContains(tela, sv.AVISO_NORMA)
        tela = self.client.get(reverse("incentivo:regra", args=[self.regra.pk]))
        self.assertContains(tela, 'name="cota-0-percentual"')
        self.assertContains(tela, "Sem imagem")

    def test_so_o_admin_edita(self):
        self.client.force_login(self.comprador())
        self.assertEqual(self.client.get(reverse("incentivo:regras")).status_code, 403)

    def test_nova_regra_com_cota_e_validacao(self):
        url = reverse("incentivo:nova_regra")
        base = {"nome": "Lei Estadual MG", "orgao": "Secult-MG", "cota": ["0"], "cota-0-nome": "Escolas", "cota-0-tipo": "gratuita",
                "cota-0-limite": "minimo", "cota-0-ativa": "1", "marca": ["0"], "marca-0-nome": "Governo de Minas",
                "marca-0-na_pagina": "1"}
        r = self.client.post(url, {**base, "cota-0-percentual": "150"})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(RegraIncentivo.objects.filter(nome="Lei Estadual MG").exists())
        r = self.client.post(url, {**base, "cota-0-percentual": "15"})
        nova = RegraIncentivo.objects.get(nome="Lei Estadual MG")
        self.assertRedirects(r, reverse("incentivo:regra", args=[nova.pk]))
        self.assertEqual(nova.cotas.get().percentual, Decimal("15"))
        self.assertTrue(RegistroAuditoria.objects.filter(acao="incentivo.regra_criar", objeto_id=str(nova.pk)).exists())
        # Plano de UX, B8: histórico da regra na própria tela, com os campos mudados.
        cota = nova.cotas.get()
        self.client.post(reverse("incentivo:regra", args=[nova.pk]), {**base, "cota-0-pk": str(cota.pk), "cota-0-chave": cota.chave,
                                                                       "cota-0-percentual": "20", "orgao": "Secult-MG 2"})
        self.client.post(reverse("incentivo:regra", args=[nova.pk]), {"acao": "publicar"})
        tela = self.client.get(reverse("incentivo:regra", args=[nova.pk]))
        self.assertContains(tela, "Histórico da regra")
        self.assertContains(tela, "Criada a versão 1 por")
        self.assertContains(tela, "Rascunho salvo por")
        self.assertContains(tela, "Publicada a versão 2 por")
        self.assertContains(tela, "órgão")

    def test_rascunho_previa_e_publicacao(self):
        """Plano de UX, B8: a edição vira rascunho; a prévia mostra o que muda; publicar cria a versão seguinte."""
        self.marcar()
        url = reverse("incentivo:regra", args=[self.regra.pk])
        d, cotas, marcas = rg.formulario(self.regra)
        dados = {k: v for k, v in d.items() if k != "exige_classificacao"}
        dados["exige_classificacao"] = "1"
        dados["cota"] = [str(c["i"]) for c in cotas]
        for c in cotas:
            for k in ("pk", "chave", "nome", "tipo", "limite", "percentual", "preco_maximo", "sobra_para"):
                dados[f"cota-{c['i']}-{k}"] = str(c[k])
            if c["ativa"]:
                dados[f"cota-{c['i']}-ativa"] = "1"
        dados["marca"] = [str(m["i"]) for m in marcas]
        for m in marcas:
            dados[f"marca-{m['i']}-pk"], dados[f"marca-{m['i']}-nome"] = str(m["pk"]), m["nome"]
            for k in ("na_pagina", "no_ingresso", "nos_emails"):
                if m[k]:
                    dados[f"marca-{m['i']}-{k}"] = "1"
        social = next(c for c in cotas if c["chave"] == "social")
        dados[f"cota-{social['i']}-percentual"] = "25"
        dados["prazo_prestacao_dias"] = "45"
        r = self.client.post(url, {**dados, "acao": "salvar"}, follow=True)
        self.assertContains(r, "Rascunho salvo. A versão 1 publicada continua valendo")
        self.assertContains(r, "Prévia do rascunho")
        self.assertContains(r, "Prazo da prestação")
        self.assertContains(r, "Cota Social")
        self.assertContains(r, "25%")
        self.assertContains(r, "1 evento já marcado continua com a versão em que foi marcado")
        self.assertContains(r, "Publicar versão 2")
        self.assertContains(r, 'value="25"')  # o formulário mostra o rascunho
        # Enquanto é rascunho, a regra publicada e um evento marcado agora não mudam.
        self.regra.refresh_from_db()
        self.assertEqual((self.regra.versao, self.regra.cotas.get(chave="social").percentual), (1, Decimal("10")))
        self.assertContains(self.client.get(reverse("incentivo:regras")), "Rascunho")
        # Publicar: versão 2; o evento continua na versão 1.
        r = self.client.post(url, {"acao": "publicar"}, follow=True)
        self.assertContains(r, "Versão 2 da regra")
        self.assertContains(r, "1 evento já marcado continua com a versão em que foi marcado")
        self.regra.refresh_from_db()
        self.assertEqual((self.regra.versao, self.regra.prazo_prestacao_dias, self.regra.rascunho), (2, 45, None))
        self.assertEqual(self.regra.cotas.get(chave="social").percentual, Decimal("25"))
        inc = EventoIncentivado.objects.get(evento=self.e)
        self.assertEqual((inc.regra_copia["versao"], next(c for c in inc.regra_copia["cotas"] if c["chave"] == "social")["percentual"]),
                         (1, "10.00"))
        tela = self.client.get(reverse("incentivo:evento", args=[self.e.pk]))
        self.assertContains(tela, "versão 1. A regra já está na versão 2")
        self.assertTrue(RegistroAuditoria.objects.filter(acao="incentivo.regra_publicar", objeto_id=str(self.regra.pk)).exists())
        # Descartar um rascunho não muda a versão publicada.
        dados["prazo_prestacao_dias"] = "60"
        d2, cotas2, _ = rg.formulario(self.regra)
        for c in cotas2:
            if c["pk"]:
                dados[f"cota-{c['i']}-pk"] = str(c["pk"])
        self.client.post(url, {**dados, "acao": "salvar"})
        r = self.client.post(url, {"acao": "descartar"}, follow=True)
        self.assertContains(r, "Rascunho descartado. A versão 2 publicada continua valendo.")
        self.regra.refresh_from_db()
        self.assertEqual((self.regra.versao, self.regra.prazo_prestacao_dias, self.regra.rascunho), (2, 45, None))
        self.assertContains(r, "Rascunho descartado por")

    def test_imagem_de_marca_no_rascunho_so_vale_ao_publicar(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        from tests.test_incentivo_b import PNG

        url = reverse("incentivo:regra", args=[self.regra.pk])
        d, cotas, marcas = rg.formulario(self.regra)
        dados = {**{k: v for k, v in d.items() if k != "exige_classificacao"}, "cota": [], "marca": [str(m["i"]) for m in marcas]}
        for c in cotas:
            if c["pk"]:
                dados["cota"].append(str(c["i"]))
                for k in ("pk", "chave", "nome", "tipo", "limite", "percentual", "preco_maximo", "sobra_para"):
                    dados[f"cota-{c['i']}-{k}"] = str(c[k])
                dados[f"cota-{c['i']}-ativa"] = "1"
        for m in marcas:
            dados[f"marca-{m['i']}-pk"], dados[f"marca-{m['i']}-nome"] = str(m["pk"]), m["nome"]
            dados[f"marca-{m['i']}-na_pagina"] = "1"
        primeira = marcas[0]
        dados[f"marca-{primeira['i']}-imagem"] = SimpleUploadedFile("marca.png", PNG, content_type="image/png")
        r = self.client.post(url, {**dados, "acao": "salvar"}, follow=True)
        self.assertContains(r, f"Marca {primeira['nome']}")
        self.assertContains(r, "Imagem nova no rascunho")
        marca = self.regra.marcas.get(pk=primeira["pk"])
        self.assertFalse(marca.imagem)  # a versão publicada ainda não tem a imagem
        self.client.post(url, {"acao": "publicar"})
        marca.refresh_from_db()
        self.assertTrue(marca.imagem.name.startswith(rg.PASTA_RASCUNHO))
        # O campo oculto não aceita caminho fora da pasta de rascunho.
        self.assertEqual(rg._imagem_de_rascunho("../config/settings/base.py"), "")

    def test_rascunho_invalido_nao_e_salvo(self):
        url = reverse("incentivo:regra", args=[self.regra.pk])
        r = self.client.post(url, {"nome": "", "acao": "salvar"})
        self.assertEqual(r.status_code, 200)
        self.regra.refresh_from_db()
        self.assertIsNone(self.regra.rascunho)
        self.assertContains(self.client.post(url, {"acao": "publicar"}, follow=True), "Não há rascunho para publicar")

    def test_evento_guarda_copia_da_regra(self):
        self.marcar()
        self.assertEqual([(r.n_cotas, r.n_eventos) for r in rg.listar() if r.pk == self.regra.pk], [(4, 1)])
        social = self.regra.cotas.get(chave="social")
        social.percentual = Decimal("25")
        social.save()
        inc = EventoIncentivado.objects.get(evento=self.e)
        self.assertEqual(next(c for c in inc.regra_copia["cotas"] if c["chave"] == "social")["percentual"], "10.00")


class Evento(Base):
    def test_marcar_mostra_marcas_e_credito(self):
        r = self.marcar()
        self.assertRedirects(r, reverse("incentivo:evento", args=[self.e.pk]))
        inc = EventoIncentivado.objects.get(evento=self.e)
        self.assertEqual(inc.patrocinadores.count(), 2)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="incentivo.marcar").exists())
        pagina = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertContains(pagina, "Apoio cultural")
        self.assertContains(pagina, "Lei Federal de Incentivo à Cultura")
        self.assertContains(pagina, "Ministério da Cultura")
        self.assertContains(pagina, "PRONAC 26-1234")

    def test_cnpj_invalido_e_regra_obrigatoria(self):
        r = self.marcar(regra="", **{"pat-cnpj-0": "11.111.111/1111-11"})
        self.assertContains(r, "Escolha a regra de incentivo")
        self.assertContains(r, "CNPJ inválido")
        self.assertFalse(EventoIncentivado.objects.exists())

    def test_checklist_avisa_pendencias(self):
        self.marcar(numero_projeto="")
        check = publicacao.checklist(self.e, timezone.now())
        faltas = [i.falta for i in check["recomendados"] if not i.ok]
        self.assertIn("Incentivo: falta o número do projeto", faltas)
        self.assertTrue(any("marca sem imagem" in f for f in faltas))

    def test_email_e_pdf_do_ingresso_levam_o_credito(self):
        self.marcar()
        pedido = self.ate_pagamento(inteiras=1, meias=0)
        self.pagar(pedido)
        corpo = "\n".join(m.body for m in mail.outbox)
        self.assertIn("Lei Federal de Incentivo à Cultura", corpo)
        self.assertIn("Projeto PRONAC 26-1234", corpo)

    def test_desmarcar_com_vendas_pede_confirmacao(self):
        self.marcar()
        self.pagar(self.ate_pagamento(inteiras=1, meias=0))
        self.client.force_login(self.adm)
        url = reverse("incentivo:evento", args=[self.e.pk])
        r = self.client.post(url, {"acao": "desmarcar"})
        self.assertContains(r, "Desmarcar mesmo assim")
        self.assertTrue(EventoIncentivado.objects.exists())
        self.client.post(url, {"acao": "desmarcar", "confirmar": "1"})
        self.assertFalse(EventoIncentivado.objects.exists())
        self.assertTrue(RegistroAuditoria.objects.filter(acao="incentivo.desmarcar").exists())
        self.assertNotContains(self.client.get(reverse("pagina_evento", args=[self.e.slug])), "Apoio cultural")


class PlanoDeDistribuicao(Base):
    def test_metas_pela_capacidade_e_patrocinadores_proporcionais(self):
        self.marcar()
        p = sv.plano(self.e)
        self.assertEqual(p.capacidade, 520)
        metas = {x.chave: x.meta for x in p.cotas}
        self.assertEqual(metas, {"patrocinador": 52, "proponente": 52, "social": 52, "popular": 104})
        self.assertEqual([(x["nome"], x["ate"]) for x in p.patrocinadores], [("Mineradora Alfa", 39), ("Banco Beta", 13)])

    def test_cortesia_com_cota_e_sessao_exclusiva_contam(self):
        self.marcar()
        tela = self.client.get(reverse("eventos:cortesias", args=[self.e.pk]))
        self.assertContains(tela, "Cota do plano de distribuição")
        self.client.post(reverse("eventos:cortesias", args=[self.e.pk]),
                         {"acao": "emitir", "nome": "Maria Souza", "email": "maria@exemplo.test", "cota": "social"})
        cupom = Cupom.objects.get(origem=Cupom.Origem.CORTESIA)
        self.assertEqual(cupom.cota_incentivo, "social")
        pedido = self.ate_pagamento(inteiras=1, meias=0, codigo=cupom.codigo)
        if pedido.situacao != Pedido.Situacao.CONFIRMADO:
            self.pagar(pedido)
        p = sv.plano(self.e)
        self.assertEqual({x.chave: x.realizado for x in p.cotas}["social"], 1)
        self.client.force_login(self.adm)
        self.client.post(reverse("incentivo:evento", args=[self.e.pk]), {"acao": "sessoes", f"sessao-{self.sessao.pk}": "popular"})
        self.sessao.refresh_from_db()
        self.assertEqual(self.sessao.cota_exclusiva, "popular")
        self.assertEqual({x.chave: x.realizado for x in sv.plano(self.e).cotas}["popular"], 1)

    def test_avisos_sem_bloquear_e_exportacoes(self):
        self.marcar()
        tela = self.client.get(reverse("incentivo:evento", args=[self.e.pk]))
        self.assertContains(tela, "Plano de distribuição")
        self.assertContains(tela, "Fora da regra")
        self.assertContains(tela, "Mineradora Alfa: 75,0% · até 39 ingressos")
        self.assertContains(tela, "≥ 52")
        csv = self.client.get(reverse("incentivo:evento", args=[self.e.pk]) + "?exportar=csv")
        self.assertEqual(csv["Content-Type"], "text/csv; charset=utf-8")
        self.assertIn("Social ou educativa", csv.content.decode("utf-8-sig"))
        pdf = self.client.get(reverse("incentivo:evento", args=[self.e.pk]) + "?exportar=pdf")
        self.assertTrue(pdf.content.startswith(b"%PDF"))
        self.assertEqual(RegistroAuditoria.objects.filter(acao="incentivo.plano_exportar").count(), 2)
        self.assertEqual(CotaIncentivo.objects.filter(regra=self.regra).count(), 4)

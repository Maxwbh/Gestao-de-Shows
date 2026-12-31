"""3.3ª revisão de UX: Pix no celular pequeno, abas das sessões em Participantes e resumo de erros do kit."""
from pathlib import Path

from django.conf import settings
from django.urls import reverse

from tests.test_compra import Comprador
from tests.test_kits_tela import FORM, ComKits

CSS = (Path(settings.BASE_DIR) / "static" / "app.css").read_text(encoding="utf-8")
JS_KIT = (Path(settings.BASE_DIR) / "static" / "kit_form.js").read_text(encoding="utf-8")
JS_PART = (Path(settings.BASE_DIR) / "static" / "participantes.js").read_text(encoding="utf-8")


class EtapasCompactas(Comprador):
    """Pix em 320 × 640: as etapas cabem numa linha; o nome de cada etapa segue no HTML para leitores de tela."""

    def test_nome_de_cada_etapa_fica_no_html(self):
        pedido = self.ate_pagamento(1, 0)
        html = self.client.get(reverse("pedidos:pagamento", args=[pedido.numero])).content.decode()
        for nome in ("Ingressos", "Participantes", "Pagamento"):
            self.assertIn(f'<span class="passo-nome">{nome}</span>', html)
        self.assertIn('aria-current="step"', html)

    def test_celular_estreito_mostra_so_o_nome_da_etapa_atual(self):
        bloco = CSS[CSS.index("@media (max-width: 480px) {\n  .passos-compra"):]
        bloco = bloco[:bloco.index("\n}\n")]
        self.assertIn("flex-wrap: nowrap", bloco)
        self.assertIn(".passos-compra li:not(.atual) .passo-nome { position: absolute; width: 1px; height: 1px;", bloco)
        self.assertIn(".compra-grade > .cartao.pagar { padding: 16px; }", CSS)
        self.assertIn(".pix-botoes [data-copiar] { padding-left: 12px; padding-right: 12px; white-space: nowrap; }", CSS)


class AbasDasSessoes(ComKits):
    def test_setas_com_44_px_e_abas_com_indicacao_de_rolagem(self):
        self.assertIn(".part-nav button { font: inherit; background: none; border: 0; min-height: 44px; min-width: 44px;", CSS)
        self.assertIn(".part-abas.mais-dir {", CSS)
        self.assertIn(".part-abas.mais-esq {", CSS)
        self.assertIn('abas.classList.toggle("mais-dir"', JS_PART)
        # O nome do evento não alarga a aba: só data, hora e progresso definem a largura.
        self.assertIn(".part-aba-evento { contain: inline-size;", CSS)


class ResumoDeErrosDoKit(ComKits):
    def tela(self, **post):
        return self.client.post(self.url("kit_novo"), {**FORM, **post}).content.decode()

    def test_resumo_marca_cada_erro_para_acompanhar_a_correcao(self):
        html = self.tela(acao="revisar", nome="", **{"valor-1": "101"})
        self.assertIn('<li data-erro-cupom="1" data-erro-tipo="valor"><a href="#valor-1">Cupom 2 · '
                      '<span data-erro-texto>Informe um percentual maior que 0 e até 100.</span></a></li>', html)
        self.assertIn('<li data-erro-campo><a href="#nome"><span data-erro-texto>', html)

    def test_previa_diz_quais_cupons_ainda_tem_problema(self):
        r = self.client.post(self.url("kit_novo"), {**FORM, "acao": "resumo", "valor-1": "101"}, HTTP_HX_REQUEST="true")
        self.assertContains(r, 'data-cupons-problema="2 "', html=False)
        r = self.client.post(self.url("kit_novo"), {**FORM, "acao": "resumo", "valor-1": "20"}, HTTP_HX_REQUEST="true")
        self.assertContains(r, 'data-cupons-problema=""', html=False)

    def test_script_acompanha_a_correcao_sem_validar_no_lugar_do_servidor(self):
        self.assertIn('"Alterado · revisar novamente"', JS_KIT)
        self.assertIn('["valor", "usos"].indexOf(li.dataset.erroTipo) < 0', JS_KIT)  # tipo e a definir: só o servidor
        self.assertIn("erros.hidden = true", JS_KIT)

"""3.2ª revisão de UX: cadastro de kits (Enter, barra, validade, erros por cupom, desfazer, revisão)."""
import re
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.utils import timezone

from eventos import publicacao
from eventos.models import JanelaVenda
from kits import servicos as sv
from tests.test_kits_tela import FORM, ComKits


class CadastroDeKit(ComKits):
    def tela(self, **post):
        return self.client.post(self.url("kit_novo"), {**FORM, **post}).content.decode()

    def test_enter_num_campo_envia_revisar_e_nao_mexe_nos_cupons(self):
        """P0: o 1º botão do formulário (que o Enter aciona) é o Revisar kit, antes de Remover e Adicionar."""
        html = self.client.get(self.url("kit_novo")).content.decode()
        form = html[html.index('<form method="post" class="kit-form"'):]
        primeiro = re.search(r"<button[^>]*>", form).group(0)
        self.assertIn('value="revisar"', primeiro)
        self.assertIn('tabindex="-1"', primeiro)

    def test_datas_proprias_sem_data_nao_vira_a_venda_do_evento(self):
        html = self.tela(acao="revisar", venda="datas", venda_inicio="", venda_fim="")
        self.assertIn("Informe o início, o fim ou os dois, ou escolha seguir a venda de kits do evento.", html)
        self.assertRegex(html, r'value="datas" checked')
        self.assertNotIn("Revisão antes de salvar", html)
        # Criação: a escolha padrão continua a venda do evento.
        self.assertRegex(self.client.get(self.url("kit_novo")).content.decode(), r'value="evento" checked')

    def test_uso_que_acaba_antes_da_venda_do_kit_e_recusado(self):
        inicio = timezone.now() + timedelta(days=10)
        local = lambda d: publicacao._local(d, self.e)  # noqa: E731
        html = self.tela(acao="revisar", venda="datas", venda_inicio=local(inicio), uso="entre",
                         uso_ate=local(inicio - timedelta(days=1)))
        self.assertIn("O uso dos cupons termina antes de a venda do kit começar", html)
        # Uso depois do fim da venda é permitido.
        html = self.tela(acao="revisar", venda="datas", venda_inicio=local(inicio),
                         venda_fim=local(inicio + timedelta(days=1)), uso="entre", uso_ate=local(inicio + timedelta(days=3)))
        self.assertNotIn("O uso dos cupons termina", html)

    def test_uso_antes_da_venda_de_kits_agendada_do_evento(self):
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.KITS).delete()
        abre = timezone.now() + timedelta(days=5)
        JanelaVenda.objects.create(evento=self.e, tipo=JanelaVenda.Tipo.KITS, modo=JanelaVenda.Modo.POR_DATA, inicio=abre)
        html = self.tela(acao="revisar", venda="evento", uso="entre",
                         uso_ate=publicacao._local(abre - timedelta(hours=1), self.e))
        self.assertIn("O uso dos cupons termina antes de a venda do kit começar", html)

    def test_erro_do_cupom_diz_qual_e_leva_ao_campo(self):
        html = self.tela(acao="revisar", **{"valor-1": "101"})
        self.assertIn('<a href="#valor-1">Cupom 2 · <span data-erro-texto>Informe um percentual maior que 0 e até 100.</span></a>', html)
        self.assertRegex(html, r'id="valor-1"[^>]*aria-invalid="true" aria-describedby="erro-item-1"')
        self.assertIn('id="erro-item-1"', html)
        self.assertNotIn("Corrija os cupons marcados", html)

    def test_adicionar_foca_o_cupom_novo_e_remover_tem_desfazer(self):
        html = self.tela(acao="adicionar")
        self.assertRegex(html, r'id="usos-2"[^>]*autofocus')
        html = self.tela(acao="remover-1")
        self.assertIn("Cupom 2 removido.", html)
        self.assertIn('name="desfazer-valor" value="20"', html)
        html = self.client.post(self.url("kit_novo"), {
            **FORM, "n_itens": "1", "acao": "desfazer", "desfazer-pos": "1", "desfazer-usos": "10",
            "desfazer-tipo": "percentual", "desfazer-valor": "20"}).content.decode()
        self.assertIn('id="valor-1" name="valor-1" value="20"', html)

    def test_revisao_com_nome_e_descricao(self):
        html = self.tela(acao="revisar", descricao="Cinco ingressos e 20% em mais dez")
        self.assertIn("Revisão antes de salvar · Kit Família", html)
        self.assertIn("Cinco ingressos e 20% em mais dez", html)
        self.assertIn('<th scope="col">Usos por cupom</th>', html)

    def test_sem_inteira_o_resumo_da_prioridade_ao_motivo(self):
        itens = [("percentual", None, 5), ("percentual", 20, None)]
        self.assertEqual(sv.desconto_maximo([("a_definir", None, 5)], None), "Desconto a definir: Cupom 1 sem desconto definido")
        self.assertEqual(sv.desconto_maximo(itens[1:], None), "Usos ilimitados: Cupom 1 é ilimitado")
        self.assertIsNone(sv.desconto_maximo([("percentual", 20, 5)], None))

    def test_descricao_vazia_recolhida(self):
        html = self.client.get(self.url("kit_novo")).content.decode()
        self.assertRegex(html, r'<details class="campo kit-descricao">\s*<summary>Descrição pública')
        self.assertRegex(self.tela(acao="adicionar", descricao="Algo"), r'<details class="campo kit-descricao" open>')


class BarraDoKit(ComKits):
    def test_barra_nao_muda_de_posicao_no_foco_e_tem_espaco_reservado(self):
        css = (Path(settings.BASE_DIR) / "static" / "app.css").read_text()
        self.assertNotIn(":has(input:focus, textarea:focus, select:focus) .kit-barra", css)
        self.assertIn(".kit-form:has(.kit-barra) { padding-bottom: 88px; }", css)
        self.assertIn(".kit-remover { min-width: 44px; min-height: 44px; }", css)

"""Padrão de interface M&S (MS-UX01 a 10): ajuda ⓘ no lugar dos comentários permanentes, seções
recolhidas quando a conta já está pronta, resultado no lugar da explicação e alcance total explícito."""
import re

from django.template import Context, Template
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone

from configuracoes.models import ContaRecebimento
from tests.test_equipe import ComEquipe
from tests.test_eventos import Base
from tests.test_ingressos import ComSessoes


class AjudaContextual(SimpleTestCase):
    def test_botao_abre_o_texto_em_popover_acessivel(self):
        modelo = '{% load ajuda %}{% ajuda "ajuda-prazo" "Prazo de pagamento" %} Depois do prazo, <b>expira</b>. {% endajuda %}'
        html = Template(modelo).render(Context())
        self.assertIn('<button type="button" class="ajuda-botao" popovertarget="ajuda-prazo" aria-controls="ajuda-prazo"', html)
        self.assertIn('aria-expanded="false" data-ajuda aria-label="Ajuda: Prazo de pagamento"', html)
        self.assertIn('<span class="ajuda-texto" id="ajuda-prazo" popover role="tooltip">Depois do prazo, <b>expira</b>.</span>', html)

    def test_rotulo_e_escapado(self):
        html = Template('{% load ajuda %}{% ajuda "a" rotulo %}x{% endajuda %}').render(Context({"rotulo": '"><script>'}))
        self.assertNotIn("<script>", html)


def sem_comentario_permanente(teste, html):
    """Nenhum parágrafo de apoio dentro de um campo: a explicação fica no ⓘ (MS-UX02)."""
    teste.assertEqual(re.findall(r'<(?:small|p) class="apoio"[^>]*>[^<]{60,}', html), [])


class TelasSemComentarios(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def test_regras_de_venda_com_unidade_no_rotulo_e_ajuda(self):
        html = self.client.get(reverse("configuracoes:regras_venda")).content.decode()
        for rotulo in ("Reserva do carrinho (min)", "Prazo de pagamento (min)", "Ingressos por pedido",
                       "Prazo de arrependimento (dias)", "Reembolso automático (horas)", "Correção até (horas)"):
            self.assertIn(rotulo, html)
        self.assertIn("Estas configurações valem para os pedidos novos.", html)
        self.assertEqual(html.count("data-ajuda"), 8)
        self.assertIn('aria-describedby="ajuda-prazo_pagamento_minutos"', html)
        sem_comentario_permanente(self, html)

    def test_produtora_e_local_sem_comentarios_permanentes(self):
        for url in (reverse("configuracoes:produtora"), reverse("cadastros:novo_local")):
            html = self.client.get(url).content.decode()
            self.assertIn("data-ajuda", html)
            sem_comentario_permanente(self, html)

    def test_sem_termos_internos_para_o_operador(self):
        for url in (reverse("configuracoes:conta_recebimento"), reverse("financeiro:recebimentos"),
                    reverse("financeiro:reembolsos"), reverse("financeiro:conciliacao")):
            html = self.client.get(url).content.decode()
            self.assertNotIn("Cobranca-API", html, url)
            self.assertNotIn("Release 2", html, url)


class ContaRecebimentoCompacta(Base):
    def setUp(self):
        self.client.force_login(self.adm)
        self.url = reverse("configuracoes:conta_recebimento")

    def test_sem_conta_as_secoes_vem_abertas(self):
        html = self.client.get(self.url).content.decode()
        self.assertEqual(html.count('<details class="secao-recolhivel" open'), 4)  # avançadas fechadas
        self.assertNotIn("Testar conexão</h2>", html.split("<form")[0])

    def test_conectada_mostra_o_resumo_e_o_teste_primeiro(self):
        ContaRecebimento.objects.create(agencia="0001", conta="1234567-8", convenio="229385", chave_pix="pix@expressar.test",
                                        situacao="conectada", token_cobranca_api="tok", kits_pix=True, ingressos_pix=True)
        html = self.client.get(self.url).content.decode()
        self.assertNotIn('<details class="secao-recolhivel" open>', html)
        self.assertIn("C6 Bank · agência 0001 · conta 1234567-8", html)
        self.assertIn("Kits: Pix · Ingressos: Pix", html)
        self.assertLess(html.index('value="testar"'), html.index('id="form-conta"'))

    def test_com_erro_abre_tudo(self):
        ContaRecebimento.objects.create(agencia="0001", conta="1", convenio="2", chave_pix="p", situacao="conectada",
                                        token_cobranca_api="tok", kits_pix=True, ingressos_pix=True)
        r = self.client.post(self.url, {"acao": "salvar", "banco": "c6", "agencia": "", "senha_atual": "errada"})
        self.assertIn('<details class="secao-recolhivel" open>', r.content.decode())


class IngressoMostraResultado(ComSessoes):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)

    def post(self, **dados):
        return self.client.post(reverse("eventos:ingresso", args=[self.e.pk]), dados)

    def test_selo_gratuito_e_campos_condicionais(self):
        html = self.post(acao="modelo-gratuito").content.decode()
        self.assertRegex(html, r'data-selo-gratuito\s*>Gratuito')  # preço 0,00: selo visível sem JS
        self.assertIn("data-periodo-datas", html)
        self.assertIn("data-codigo-acesso", html)
        self.assertIn("Mais opções · descrição, meia, limite, período e visibilidade", html)
        sem_comentario_permanente(self, html.split('id="resumo-titulo"')[0])

    def test_preco_pago_esconde_o_selo(self):
        html = self.post(acao="modelo-inteira_meia").content.decode()
        self.assertIn("data-selo-gratuito hidden", html)


class AlcanceDoUsuario(ComEquipe):
    def test_perfil_de_sistema_avisa_que_ve_todos_os_espetaculos(self):
        r = self.cadastrar(email="", perfis=["produtor"], linha=[], portaria=[])
        self.assertContains(r, "Este usuário terá acesso a todos os espetáculos da produtora.")
        self.assertNotContains(r, "data-alcance-total hidden")
        r = self.client.get(reverse("configuracoes:equipe_novo"))
        self.assertContains(r, "data-alcance-total hidden")


# ---- P2: MS-UX11 a 14 ----

from kits import servicos as kits_sv  # noqa: E402
from kits.models import Kit  # noqa: E402
from privacidade.models import RegistroAuditoria  # noqa: E402
from tests.test_kits_tela import FORM, ComKits  # noqa: E402


class KitCompacto(ComKits):
    def test_novo_kit_condicional_e_indicador_publico(self):
        html = self.client.get(self.url("kit_novo")).content.decode()
        self.assertIn('<span class="selo selo-publico" id="descricao-publico">Público</span>', html)
        self.assertRegex(html, r'data-mostrar-se="venda=datas"\s+hidden')
        self.assertRegex(html, r'data-mostrar-se="uso=entre"\s+hidden')
        self.assertIn('data-rotulo-percentual="Desconto (%)"', html)
        sem_comentario_permanente(self, html)

    def test_segue_o_evento_descarta_as_datas_escondidas(self):
        f = kits_sv.formulario_do_post({**FORM, "venda": "evento", "venda_inicio": "01/01/2027 10:00"})
        self.assertEqual((f.venda_inicio, f.venda_fim), ("", ""))
        f = kits_sv.formulario_do_post({**FORM, "venda": "datas", "venda_inicio": "01/01/2027 10:00"})
        self.assertEqual(f.venda_inicio, "01/01/2027 10:00")
        self.criar(venda="evento", venda_inicio="01/01/2027 10:00", venda_fim="02/01/2027 10:00")
        self.assertIsNone(Kit.objects.get(evento=self.e).venda_inicio)

    def test_kit_com_vendas_vira_consulta_sem_campos_desabilitados(self):
        _, kit = self.criar(descricao="5 ingressos gratuitos")
        kits_sv.emitir_sem_cobranca(kit, self.comprador(), self.adm, timezone.now())
        html = self.client.get(self.url("kit_editar", kit.pk)).content.decode()
        self.assertNotIn("disabled", html.split('id="kit-resumo"')[0])
        self.assertNotIn('name="preco"', html)
        self.assertIn('id="nome"', html)
        self.assertIn("5 ingressos gratuitos", html)


class MenuDoEvento(ComKits):
    def test_evento_atual_no_menu_e_produtora_separada(self):
        e = self.e
        html = self.client.get(self.url("kits")).content.decode()
        self.assertIn('<span class="menu-evento-rotulo">Evento atual</span>', html)
        self.assertIn(f'href="{reverse("eventos:painel", args=[e.pk])}" class="menu-evento-nome"', html)
        self.assertIn("Produtora e equipe", html)  # R4: Administração da produtora em dois grupos
        self.assertIn("Vendas e recebimento", html)
        self.assertIn('<summary class="botao">Configurar evento</summary>', html)  # R4: em destaque
        self.assertNotIn("menu-evento-atual", self.client.get(reverse("eventos:lista")).content.decode())


class CupomCompacto(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def test_valor_se_adapta_ao_tipo_e_faixas_recolhidas(self):
        html = self.client.get(reverse("cupons:novo")).content.decode()
        self.assertIn('data-rotulo-valor_pedido="R$"', html)  # a unidade acompanha o tipo (revisão dos cupons)
        self.assertIn('data-mostrar-se="!tipo_desconto=gratuito"', html)
        self.assertIn('<details class="secao-faixas">', html)
        self.assertNotIn("Vazio = já vale", html)


class MenuEPerfil(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def test_perfil_no_menu_da_conta_e_troca_de_nome(self):
        r = self.client.get(reverse("perfil"))
        self.assertContains(r, f'<a href="{reverse("perfil")}">Perfil e segurança</a>')
        self.assertContains(r, "Administrador (todos os espetáculos)")
        self.client.post(reverse("perfil"), {"acao": "dados", "nome": "  Ana   Lima "})
        self.adm.refresh_from_db()
        self.assertEqual(self.adm.nome, "Ana Lima")
        self.assertContains(self.client.post(reverse("perfil"), {"acao": "dados", "nome": " "}), "Informe o seu nome.")

    def test_troca_de_senha_pede_a_atual_e_mantem_a_sessao(self):
        self.adm.set_password("senha-antiga-123")
        self.adm.save()
        self.client.force_login(self.adm)
        r = self.client.post(reverse("perfil"), {"acao": "senha", "old_password": "errada",
                                                 "new_password1": "Nova-senha-987", "new_password2": "Nova-senha-987"})
        self.assertContains(r, 'aria-invalid="true" aria-describedby="erro-atual"')
        r = self.client.post(reverse("perfil"), {"acao": "senha", "old_password": "senha-antiga-123",
                                                 "new_password1": "Nova-senha-987", "new_password2": "Nova-senha-987"},
                             follow=True)
        self.assertContains(r, "Senha alterada.")
        self.adm.refresh_from_db()
        self.assertTrue(self.adm.check_password("Nova-senha-987"))
        self.assertTrue(RegistroAuditoria.objects.filter(acao="conta.senha_alterada", objeto_id=str(self.adm.pk)).exists())

    def test_perfil_exige_login_e_serve_o_comprador(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("perfil")).status_code, 302)
        from contas.models import Usuario
        comprador = Usuario.objects.create_user("cliente@exemplo.test", "senha-cliente-123", nome="Cliente")
        self.client.force_login(comprador)
        r = self.client.get(reverse("perfil"))
        self.assertContains(r, "Perfil e segurança")
        self.assertNotContains(r, "menu-lateral")


class Catalogo(Base):
    def test_so_administrador_abre_o_catalogo(self):
        from contas.models import Perfil
        from tests.test_eventos import membro
        self.client.force_login(self.adm)
        r = self.client.get(reverse("configuracoes:componentes"))
        for secao in ("cat-cores", "cat-campos", "cat-ajuda", "cat-condicional", "cat-botoes", "cat-leitura"):
            self.assertContains(r, f'id="{secao}"')
        self.client.force_login(membro("fin@expressar.test", Perfil.FINANCEIRO))
        self.assertEqual(self.client.get(reverse("configuracoes:componentes")).status_code, 403)


class MensagemDoKit(ComKits):
    """Ensaio piloto: ao salvar, a mensagem diz o período escolhido, e não sempre "segue a venda do evento"."""

    def test_mensagem_e_resumo_com_o_periodo_escolhido(self):
        r, _ = self.criar(venda="datas", venda_inicio="01/01/2027 00:00", venda_fim="31/01/2027 23:59")
        self.assertContains(r, "Venda do kit: 01/01/2027 00:00 a 31/01/2027 23:59.")
        r, _ = self.criar(nome="Kit Dois", prefixo="dois26", venda="evento")
        self.assertContains(r, "Kit Dois salvo. Venda do kit: segue a venda de kits do evento.")
        f = kits_sv.formulario_do_post({**FORM, "venda": "datas", "venda_inicio": "01/01/2027 00:00"})
        self.assertEqual(kits_sv.texto_venda(f), "A partir de 01/01/2027 00:00")
        f = kits_sv.formulario_do_post({**FORM, "venda": "datas", "venda_fim": "31/01/2027 23:59"})
        self.assertEqual(kits_sv.texto_venda(f), "Até 31/01/2027 23:59")


class VendaDoKitAteAUltimaSessao(ComKits):
    """Decisão do usuário (29/12/2026), depois do ensaio piloto: a venda do kit não passa da última sessão."""

    def ultima(self):
        from eventos import publicacao
        return max((s.termino or s.inicio) for s in publicacao._sessoes(self.e))

    def local(self, quando):
        from eventos import publicacao
        return publicacao._local(quando, self.e)

    def test_fim_ou_inicio_depois_da_ultima_sessao_e_recusado(self):
        from datetime import timedelta
        u = self.ultima()
        r, kit = self.criar(venda="datas", venda_fim=self.local(u + timedelta(days=1)))
        self.assertContains(r, "A venda do kit não pode passar da última sessão")
        self.assertIsNone(kit)
        r, kit = self.criar(venda="datas", venda_inicio=self.local(u + timedelta(hours=1)))
        self.assertContains(r, "A venda do kit não pode passar da última sessão")

    def test_ate_a_ultima_sessao_e_aceito(self):
        from datetime import timedelta
        u = self.ultima()
        _, kit = self.criar(venda="datas", venda_inicio=self.local(timezone.now() + timedelta(minutes=5)),
                            venda_fim=self.local(u))
        self.assertIsNotNone(kit)

    def test_kit_vendido_ainda_troca_o_nome(self):
        from datetime import timedelta
        _, kit = self.criar()
        Kit.objects.filter(pk=kit.pk).update(venda_fim=self.ultima() + timedelta(days=30))  # gravado antes da regra
        kits_sv.emitir_sem_cobranca(kit, self.comprador(), self.adm, timezone.now())
        r = self.client.post(self.url("kit_editar", kit.pk), {"nome": "Kit Família Plus", "acao": "salvar"}, follow=True)
        self.assertContains(r, "Nome do kit salvo: Kit Família Plus.")


class ResumoAoDigitar(ComKits):
    """O Resumo do kit muda ao digitar: o htmx manda acao=resumo e recebe só a coluna, sem gravar nada."""

    def test_formulario_pede_o_resumo_ao_digitar(self):
        r = self.client.get(self.url("kit_novo"))
        self.assertContains(r, 'hx-trigger="input delay:400ms, change, kit:resumo"')
        self.assertContains(r, 'id="kit-resumo-dados"')
        self.assertContains(r, 'id="kit-barra-preco"')

    def test_resumo_volta_so_a_coluna_e_nao_grava(self):
        dados = {**FORM, "preco": "100,00", "quantidade": "20", "prefixo": "jan27", "acao": "resumo"}
        r = self.client.post(self.url("kit_novo"), dados, HTTP_HX_REQUEST="true")
        self.assertContains(r, "R$ 100,00")
        self.assertContains(r, "JAN27-XXXXX")
        self.assertContains(r, 'id="kit-barra-preco" hx-swap-oob="true"')
        self.assertNotContains(r, "<form")
        self.assertFalse(Kit.objects.exists())

    def test_resumo_traz_a_previa_de_cada_cupom(self):
        dados = {**FORM, "acao": "resumo"}
        r = self.client.post(self.url("kit_novo"), dados, HTTP_HX_REQUEST="true")
        self.assertContains(r, 'id="previa-0" hx-swap-oob="true"')
        self.assertContains(r, "→ paga")

    def test_kit_com_vendas_nao_pede_resumo(self):
        _, kit = self.criar()
        kits_sv.emitir_sem_cobranca(kit, self.comprador(), self.adm, timezone.now())
        self.assertNotContains(self.client.get(self.url("kit_editar", kit.pk)), "hx-trigger")


class Revisao4(ComKits):
    """4ª revisão de UX (29/12/2026): problemas de uso e menus."""

    def test_menus_com_comportamento_comum(self):
        html = self.client.get(self.url("kits")).content.decode()
        self.assertIn("menus.js", html)
        self.assertIn('<details class="menu-conta" data-menu-conta data-menu>', html)
        menus = re.findall(r'<details class="[^"]*mais-acoes[^"]*"[^>]*>', html)
        self.assertTrue(menus)
        self.assertTrue(all("data-menu" in m for m in menus), menus)

    def test_clientes_direto_e_recolher_no_topo(self):
        html = self.client.get(self.url("kits")).content.decode()
        self.assertIn('class="menu-direto" href="' + reverse("cadastros:clientes"), html)
        self.assertNotIn('data-menu-grupo="atendimento"', html)
        self.assertLess(html.index("data-menu-recolher"), html.index('data-menu-grupo="eventos"'))

    def test_configurar_separado_de_mais_acoes(self):
        html = self.client.get(reverse("eventos:painel", args=[self.e.pk])).content.decode()
        topo = html[html.index("Configurar evento</summary>"):]
        self.assertLess(topo.index("Editar evento"), topo.index("Mais ações"))
        self.assertGreater(topo.index("Duplicar evento"), topo.index("Mais ações"))
        self.assertNotIn("Configurar este evento", html)

    def test_kit_avisa_falha_do_resumo(self):
        html = self.client.get(self.url("kit_novo")).content.decode()
        self.assertIn("data-resumo-falha", html)
        self.assertIn("kit_form.js", html)
        self.assertIn('hx-request=\'{"timeout": 8000}\'', html)


class Revisao5(ComKits):
    """5ª revisão de UX (29/12/2026)."""

    def test_kit_mostra_atualizando_e_permite_repetir(self):
        html = self.client.get(self.url("kit_novo")).content.decode()
        self.assertIn("data-resumo-estado>Atualizando…", html)
        self.assertIn("data-resumo-repetir>Tentar novamente", html)
        self.assertIn("Prévia indisponível", html)

    def test_regras_de_venda_com_links_fora_da_ajuda(self):
        html = self.client.get(reverse("configuracoes:regras_venda")).content.decode()
        dica = html[html.index('id="ajuda-regras"'):]
        dica = dica[:dica.index("</span>")]
        self.assertNotIn("<a ", dica)
        self.assertIn("Configurações relacionadas:", html)


class ContaRecebimentoSecoes(Base):
    """5ª revisão de UX: com erro, só abre a seção do erro; o cartão só aparece quando ligado."""

    def setUp(self):
        self.client.force_login(self.adm)
        self.url = reverse("configuracoes:conta_recebimento")
        ContaRecebimento.objects.create(agencia="0001", conta="1234567-8", convenio="229385", chave_pix="pix@expressar.test",
                                        situacao="conectada", token_cobranca_api="tok", kits_pix=True, ingressos_pix=True)

    def test_erro_abre_so_a_secao_dele(self):
        from configuracoes.views import _secoes_abertas
        conta = ContaRecebimento.objects.get()
        self.assertEqual(_secoes_abertas(conta, {"chave_pix": "x"}),
                         {"banco": True, "credenciais": False, "meios": False, "cartao": False})
        self.assertEqual(_secoes_abertas(conta, {}), dict.fromkeys(("banco", "credenciais", "meios", "cartao"), False))
        conta.situacao = "com_erro"
        self.assertTrue(_secoes_abertas(conta, {})["credenciais"])
        self.assertTrue(all(_secoes_abertas(None, {}).values()))

    def test_cartao_so_quando_ligado(self):
        html = self.client.get(self.url).content.decode()
        self.assertIn('data-mostrar-se="kits_cartao=on|ingressos_cartao=on"', html)

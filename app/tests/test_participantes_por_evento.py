"""Participantes por evento e sessão (proposta do carrossel, 29/12/2026).

Ingressos agrupados por evento e sessão, numerados nessa ordem, com o selo curto
do tipo de entrada; carrossel só com 2 ou mais eventos; a mesma pessoa em outra
sessão não pede confirmação (só na mesma sessão, HU-059).
"""
import re
from datetime import time, timedelta

from django.urls import reverse
from django.utils import timezone

from cadastros.models import TipoEntrada
from eventos import servicos as ev
from eventos.models import Sessao
from eventos.servicos import SessaoInformada
from pedidos.models import Pedido
from tests.test_compra import Comprador
from tests.test_eventos import SP


class DoisEventos(Comprador):
    """Festival (1 sessão, 60 dias à frente) e Mostra (2 sessões, 61 e 62 dias)."""

    def setUp(self):
        super().setUp()
        self.mostra = self.evento("Mostra Expressar")
        hoje = (timezone.now() + timedelta(days=61)).astimezone(SP).date()
        r = ev.salvar_data_e_local(self.mostra, [SessaoInformada(hoje, time(20, 0), self.unifemm.pk),
                                                 SessaoInformada(hoje + timedelta(days=1), time(18, 0), self.unifemm.pk)],
                                   {self.unifemm.pk: 300}, timezone.now())
        assert r.ok, r.erros
        self.s1, self.s2 = Sessao.objects.filter(evento_local__evento=self.mostra).order_by("inicio")
        self.tipo2 = self.ingresso(evento=self.mostra)
        self.imagem(self.mostra)
        self.publicar(self.mostra)
        self.u = self.comprador()
        self.client.force_login(self.u)

    def na_mostra(self, sessao, entrada):
        return self.client.post(reverse("pedidos:adicionar", args=[self.mostra.slug]), {
            "sessao": sessao.pk, f"q-{self.tipo2.pk}-{entrada.pk}": 1,
        })

    def pedido(self):
        self.carrinho(acao="continuar")
        return Pedido.objects.get(comprador=self.u)

    def tela(self, pedido):
        return self.client.get(reverse("pedidos:participantes", args=[pedido.numero]))

    def enviar(self, pedido, pessoas, **extra):
        dados = {"aceite-politicas": "1"}
        for item, (nome, email) in pessoas.items():
            dados[f"nome-{item.pk}"], dados[f"email-{item.pk}"] = nome, email
        dados.update(extra)
        return self.client.post(reverse("pedidos:participantes", args=[pedido.numero]), dados)


class Agrupamento(DoisEventos):
    def test_eventos_e_sessoes_na_ordem_das_datas_com_selos(self):
        # Criados fora de ordem: a Mostra (2ª sessão) primeiro, depois o Festival.
        self.na_mostra(self.s2, self.meia)
        self.adicionar(1, 0)
        self.na_mostra(self.s1, self.inteira)
        pedido = self.pedido()
        r = self.tela(pedido)
        html = r.content.decode()
        self.assertIn("data-carrossel", html)
        # Uma página por evento e sessão (melhoria 2 da 3.1ª revisão): Festival, Mostra 1ª e Mostra 2ª sessão.
        self.assertEqual(html.count('class="part-evento"'), 3)
        # Festival (60 dias) antes da Mostra; na Mostra, a sessão de 61 dias antes da de 62.
        self.assertLess(html.index("Festival Expressar 2026</h2>"), html.index("Mostra Expressar</h2>"))
        itens = {i.sessao_id: i for i in pedido.itens.all()}
        ordem = [itens[s.pk].pk for s in (self.sessao, self.s1, self.s2)]
        posicoes = [html.index(f'data-item="{pk}"') for pk in ordem]
        self.assertEqual(posicoes, sorted(posicoes))
        for n in (1, 2, 3):
            self.assertIn(f"Ingresso {n} <span", html)
        self.assertEqual(html.count(" · 1 ingresso</p>"), 3)
        self.assertEqual(html.count('class="apoio part-faltam"'), 3)
        # Selo discreto: o rótulo curto da meia; o nome completo fica para o leitor de tela.
        self.assertContains(r, f'{self.meia.selo}</span><span class="oculto"> · {self.meia.nome}</span>', html=False)
        self.assertContains(r, 'selo-entrada com-icone selo-inteira" title="Inteira" aria-hidden="true">Inteira</span>', html=False)
        self.assertContains(r, 'Inteira</span><span class="oculto"> · Inteira</span>', html=False)
        # Resumo da compra com cada ingresso, que leva ao campo do nome.
        self.assertContains(r, f'<a href="#nome-{ordem[2]}">', html=False)
        self.assertContains(r, "Usar dados de outra sessão")
        # Abas com evento, sessão e o progresso no lugar dos pontos.
        from django.utils import timezone
        local = timezone.localtime(self.sessao.inicio)
        # 3.3ª revisão: data, hora e progresso em linhas curtas; o nome completo fica no title e numa linha própria.
        self.assertContains(r, f'<span class="part-aba-data">{local:%d/%m/%Y}</span><span class="part-aba-linha">'
                               f'<span class="part-aba-hora">{local:%H:%M}</span>', html=False)
        self.assertContains(r, f'title="Festival Expressar 2026 · {local:%d/%m/%Y %H:%M}"', html=False)
        self.assertContains(r, '<span class="part-aba-evento">Festival Expressar 2026</span>', html=False)
        self.assertContains(r, '<small class="part-aba-prog" data-prog="2">0/1</small>', html=False)
        self.assertContains(r, 'aria-label="Próxima sessão"')
        self.assertNotContains(r, "part-ponto")

    def test_um_evento_so_nao_tem_carrossel(self):
        self.adicionar(1, 1)
        r = self.tela(self.pedido())
        self.assertNotContains(r, "data-carrossel")
        self.assertNotContains(r, 'class="part-nav"')
        self.assertEqual(r.content.decode().count('class="part-evento"'), 1)

    def test_um_evento_com_duas_sessoes_tem_carrossel_por_sessao(self):
        """Melhoria 2 da 3.1ª revisão: carrossel manual por evento e sessão; o nome do evento não se repete na aba."""
        self.na_mostra(self.s1, self.inteira)
        self.na_mostra(self.s2, self.inteira)
        html = self.tela(self.pedido()).content.decode()
        self.assertIn("data-carrossel", html)
        self.assertEqual(html.count('class="part-evento"'), 2)
        self.assertNotIn(' · Mostra Expressar</span>', html)
        self.assertNotIn('part-aba-evento', html)  # um evento só: a aba fica com data, hora e progresso

    def test_rotulo_curto_dos_tipos_iniciais(self):
        selos = {t.nome: t.selo for t in TipoEntrada.objects.all()}  # o selo vem da categoria (padrão de ícones)
        self.assertEqual(selos["Meia-entrada estudante"], "Estudante")
        self.assertEqual(selos["Meia-entrada idoso (60+)"], "60+")
        self.assertEqual(selos["Meia-entrada PCD e acompanhante"], "PCD")
        self.assertEqual(TipoEntrada(nome="Outra").selo, "Meia")  # categoria padrão


class MesmaPessoa(DoisEventos):
    def test_mesma_pessoa_em_outra_sessao_segue_sem_confirmar(self):
        self.adicionar(1, 0)
        self.na_mostra(self.s1, self.meia)
        pedido = self.pedido()
        a, b = pedido.itens.order_by("pk")
        r = self.enviar(pedido, {a: ("Maria Souza", "maria@exemplo.test"), b: ("Maria Souza", "MARIA@exemplo.test")})
        self.assertRedirects(r, reverse("pedidos:pagamento", args=[pedido.numero]), fetch_redirect_response=False)

    def test_mesma_pessoa_na_mesma_sessao_pede_confirmacao_com_o_numero_da_tela(self):
        # pk: Mostra s1 (2 ingressos) antes do Festival; na tela o Festival é o ingresso 1.
        self.na_mostra(self.s1, self.meia)
        self.na_mostra(self.s1, self.inteira)
        self.adicionar(1, 0)
        pedido = self.pedido()
        festival = pedido.itens.get(sessao=self.sessao)
        m1, m2 = pedido.itens.filter(sessao=self.s1).order_by("pk")
        pessoas = {festival: ("Ana", "ana@exemplo.test"), m1: ("João", "joao@exemplo.test"), m2: ("joão", "joao@exemplo.test")}
        r = self.enviar(pedido, pessoas)
        self.assertEqual(r.status_code, 200)
        numeros = re.findall(r'data-item="(\d+)"', r.content.decode())
        n1, n2 = numeros.index(str(m1.pk)) + 1, numeros.index(str(m2.pk)) + 1
        self.assertContains(r, f"Os ingressos {min(n1, n2)} e {max(n1, n2)} estão com o mesmo nome e e-mail.")
        self.assertEqual({n1, n2}, {2, 3})
        r = self.enviar(pedido, pessoas, **{"confirmar-repetidos": "1"})
        self.assertRedirects(r, reverse("pedidos:pagamento", args=[pedido.numero]), fetch_redirect_response=False)


class AceiteUnico(DoisEventos):
    def test_um_aceite_no_fim_para_as_politicas_de_todos_os_eventos(self):
        from cadastros.models import TextoLegal, VersaoTextoLegal
        from pedidos import compra
        from pedidos.models import AceitePolitica

        # Padrão da produtora no Festival e política própria na Mostra: duas versões, um aceite.
        VersaoTextoLegal.objects.create(tipo=TextoLegal.POLITICA_EVENTO, versao=1, titulo="Política da produtora",
                                        texto="Regras gerais.", situacao="publicada", publicada_em=timezone.now())
        VersaoTextoLegal.objects.create(tipo=TextoLegal.POLITICA_EVENTO, evento=self.mostra, versao=1, titulo="Política da Mostra",
                                        texto="Sem estacionamento.", situacao="publicada", publicada_em=timezone.now())
        self.mostra.usa_politica_padrao = False
        self.mostra.save(update_fields=["usa_politica_padrao"])
        self.adicionar(1, 0)
        self.na_mostra(self.s1, self.inteira)
        pedido = self.pedido()
        versoes = {v.pk for _, v in compra.politicas(pedido)}
        self.assertEqual(len(versoes), 2)
        r = self.tela(pedido)
        html = r.content.decode()
        self.assertEqual(html.count('type="checkbox" id="aceite-politicas"'), 1)
        self.assertNotIn('name="politica-', html)
        self.assertLess(html.index('id="aceite-politicas"'), html.index("Ir para pagamento"))
        self.assertGreater(html.index('id="aceite-politicas"'), html.rindex('class="cartao participante"'))
        a, b = pedido.itens.order_by("pk")
        pessoas = {a: ("Maria Souza", "maria@exemplo.test"), b: ("João Souza", "joao@exemplo.test")}
        dados = {f"{c}-{i.pk}": v for i, (n, e) in pessoas.items() for c, v in (("nome", n), ("email", e))}
        url = reverse("pedidos:participantes", args=[pedido.numero])
        r = self.client.post(url, dados)
        self.assertContains(r, '<a href="#aceite-politicas">Marque o aceite das políticas dos eventos</a>', html=True)
        r = self.client.post(url, {**dados, "aceite-politicas": "1"})
        self.assertRedirects(r, reverse("pedidos:pagamento", args=[pedido.numero]),
                             fetch_redirect_response=False)
        self.assertEqual(set(AceitePolitica.objects.filter(pedido=pedido).values_list("versao_id", flat=True)), versoes)

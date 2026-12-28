"""Correções da revisão do PR de 28/12/2026: horário no fuso do evento, Portaria liberada antes das
sessões e reenvio do evento novo sem duplicar imagens."""
from datetime import timedelta
from types import SimpleNamespace

from django.urls import reverse
from django.utils import timezone

from comum import datas
from eventos.models import Evento, ImagemEvento
from pedidos.carrinho import Resumo
from portaria.models import AcessoPortaria
from tests.test_checkin import ComIngressos
from tests.test_publicacao import foto
from tests.test_rascunho import Autosalvar


class HorarioNoFusoDoEvento(ComIngressos):
    def test_escolher_ingressos_mostra_a_hora_local_com_varias_sessoes(self):
        """Com duas sessões, o rótulo traz a data e a hora no fuso do evento, não em UTC."""
        def linha(pk, sessao):
            item = SimpleNamespace(pk=pk, codigo_cupom="", sem_cupom=False, tipo_entrada=SimpleNamespace(nome="Inteira"),
                                   sessao=sessao)
            return SimpleNamespace(item=item)

        r = Resumo(grupos=[(None, self.sessao, [linha(1, self.sessao)]), (None, self.outra, [linha(2, self.outra)])])
        local = datas.exibir(self.sessao.inicio, self.e.fuso_horario)
        self.assertEqual(r.escolhas[0]["rotulo"], f"1º · Inteira · {local[:5]} {local[-5:]}")
        self.assertNotEqual(local[-5:], f"{self.sessao.inicio:%H:%M}")  # o banco devolve em UTC


class PortariaLiberadaAntesDasSessoes(ComIngressos):
    def test_permissao_sem_acesso_da_portaria_ganha_o_acesso_ao_entrar(self):
        """Liberada em Usuários quando o evento ainda não tinha sessão: o acesso entra quando a sessão existe."""
        AcessoPortaria.objects.filter(usuario=self.eva).delete()
        self.client.force_login(self.eva)
        self.assertRedirects(self.client.get(reverse("portaria:lista")), reverse("portaria:sessao", args=[self.e.pk]))
        r = self.entrar()
        self.assertRedirects(r, reverse("portaria:ler", args=[self.e.pk]))
        acesso = AcessoPortaria.objects.get(usuario=self.eva, evento=self.e)
        self.assertIsNone(acesso.revogado_em)
        self.assertGreater(acesso.valido_ate, timezone.now())

    def test_revogacao_anterior_a_permissao_vigente_nao_vale_mais(self):
        AcessoPortaria.objects.filter(usuario=self.eva).update(revogado_em=timezone.now() - timedelta(days=3))
        self.entrar()
        self.assertIsNone(AcessoPortaria.objects.get(usuario=self.eva, evento=self.e).revogado_em)

    def test_revogar_pela_aba_portaria_continua_bloqueando(self):
        from portaria import equipe as eq

        acesso = AcessoPortaria.objects.get(usuario=self.eva, evento=self.e)
        eq.revogar(self.e, acesso.pk, self.eva, timezone.now())
        self.client.force_login(self.eva)
        r = self.client.post(reverse("portaria:sessao", args=[self.e.pk]), {"sessao": self.sessao.pk})
        self.assertContains(r, "não está vinculado", status_code=403)
        self.assertIsNotNone(AcessoPortaria.objects.get(pk=acesso.pk).revogado_em)


class ReenvioDoEventoNovo(Autosalvar):
    def test_reenvio_com_a_mesma_chave_nao_duplica_as_imagens(self):
        chave = self.client.get(reverse("eventos:novo")).content.decode().split('name="rascunho_chave" value="')[1][:32]
        dados = {"nome": "Mostra de Inverno", "classificacao": "L", "descricao": "", "rascunho_chave": chave, "acao": "sair"}
        self.client.post(reverse("eventos:novo"), {**dados, "imagens": [foto()]})
        self.client.post(reverse("eventos:novo"), {**dados, "imagens": [foto()]})  # duplo clique
        self.assertEqual(Evento.objects.count(), 1)
        self.assertEqual(ImagemEvento.objects.count(), 1)

    def test_formulario_antigo_nao_mexe_em_evento_que_saiu_do_rascunho(self):
        chave = self.client.get(reverse("eventos:novo")).content.decode().split('name="rascunho_chave" value="')[1][:32]
        self.autosalvar(reverse("eventos:novo"), nome="Mostra de Inverno", rascunho_chave=chave)
        Evento.objects.update(status=Evento.Status.PUBLICADO)
        r = self.autosalvar(reverse("eventos:novo"), nome="Outro nome", rascunho_chave=chave)
        self.assertEqual(r.status_code, 409)
        self.assertEqual(Evento.objects.get().nome, "Mostra de Inverno")

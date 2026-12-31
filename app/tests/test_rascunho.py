"""Salvamento automático do rascunho na etapa Básico (HU-141)."""
from django.urls import reverse
from django.utils import timezone

from eventos.models import Evento
from tests.test_eventos import Base


class Autosalvar(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def autosalvar(self, url, **dados):
        return self.client.post(url, {"acao": "autosalvar", "classificacao": "livre", "descricao": "", **dados})

    def test_cria_o_rascunho_e_depois_atualiza_o_mesmo(self):
        r = self.autosalvar(reverse("eventos:novo"), nome="Mostra de Inverno")
        self.assertEqual(r.status_code, 200)
        j = r.json()
        evento = Evento.objects.get()
        self.assertEqual((j["ok"], j["url"]), (True, reverse("eventos:basico", args=[evento.pk])))
        self.assertRegex(j["hora"], r"^\d\d:\d\d$")
        self.assertEqual(evento.status, Evento.Status.RASCUNHO)
        r = self.autosalvar(j["url"], nome="Mostra de Inverno 2027", descricao="Turmas avançadas")
        self.assertTrue(r.json()["ok"])
        self.assertEqual(Evento.objects.count(), 1)
        evento.refresh_from_db()
        self.assertEqual((evento.nome, evento.descricao), ("Mostra de Inverno 2027", "Turmas avançadas"))

    def test_resposta_perdida_ou_duplo_envio_nao_cria_outro_evento(self):
        """Plano de UX, C1: o reenvio com a mesma chave do formulário retoma o rascunho criado."""
        tela = self.client.get(reverse("eventos:novo")).content.decode()
        chave = tela.split('name="rascunho_chave" value="')[1][:32]
        primeira = self.autosalvar(reverse("eventos:novo"), nome="Mostra de Inverno", rascunho_chave=chave).json()
        # A resposta não chegou: o navegador tenta de novo no mesmo endereço, com o texto já mudado.
        segunda = self.autosalvar(reverse("eventos:novo"), nome="Mostra de Inverno 2027", rascunho_chave=chave).json()
        self.assertEqual(primeira["url"], segunda["url"])
        r = self.client.post(reverse("eventos:novo"), {"nome": "Mostra de Inverno 2027", "classificacao": "L",
                                                        "rascunho_chave": chave, "acao": "sair"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Evento.objects.count(), 1)
        self.assertEqual(Evento.objects.get().nome, "Mostra de Inverno 2027")
        # Outro formulário (outra chave) é outro evento.
        self.assertNotIn(chave, self.client.get(reverse("eventos:novo")).content.decode())
        self.autosalvar(reverse("eventos:novo"), nome="Gala", rascunho_chave="0" * 32)
        self.assertEqual(Evento.objects.count(), 2)

    def test_sem_nome_nao_salva_e_diz_o_motivo(self):
        r = self.autosalvar(reverse("eventos:novo"), nome="  ")
        self.assertEqual(r.status_code, 422)
        self.assertIn("Informe o nome", r.json()["erro"])
        self.assertFalse(Evento.objects.exists())

    def test_publicado_nao_salva_sozinho(self):
        evento = Evento.objects.create(nome="No ar", slug="no-ar", criado_por=self.adm, status=Evento.Status.PUBLICADO)
        url = reverse("eventos:basico", args=[evento.pk])
        r = self.autosalvar(url, nome="Mudou")
        self.assertEqual(r.status_code, 409)
        evento.refresh_from_db()
        self.assertEqual(evento.nome, "No ar")
        self.assertNotContains(self.client.get(url), "data-autosalvar")

    def test_tela_do_rascunho_mostra_a_hora_e_o_script(self):
        r = self.client.get(reverse("eventos:novo"))
        self.assertContains(r, "data-autosalvar")
        self.assertContains(r, "rascunho.js")
        self.assertContains(r, "Tentar novamente")
        url = self.autosalvar(reverse("eventos:novo"), nome="Mostra").json()["url"]
        self.assertContains(self.client.get(url), "Salvo às")

    def test_lista_mostra_rascunho_com_etapa_e_continuar(self):
        self.autosalvar(reverse("eventos:novo"), nome="Mostra A")
        self.autosalvar(reverse("eventos:novo"), nome="Mostra B")
        r = self.client.get(reverse("eventos:lista"))
        self.assertContains(r, "Continuar rascunho", count=2)
        self.assertContains(r, "Parou em:")


class AutosalvarEtapas2e3(Base):
    def setUp(self):
        from eventos import servicos as ev
        self.client.force_login(self.adm)
        self.e = ev.criar_evento(self.adm, "Mostra de Inverno")
        self.url2 = reverse("eventos:data_e_local", args=[self.e.pk])
        self.url3 = reverse("eventos:ingresso", args=[self.e.pk])

    def sessoes(self, *linhas):
        dados = {"acao": "autosalvar", "n_sessoes": str(len(linhas))}
        for n, li in enumerate(linhas, start=1):
            for campo in ("id", "data", "inicio", "termino", "abertura_portoes", "local"):
                dados[f"sessao-{n}-{campo}"] = li.get(campo, "")
        return self.client.post(self.url2, dados)

    def test_sessao_nova_volta_com_id_e_nao_duplica(self):
        from eventos.models import Sessao
        linha = {"data": "2027-03-13", "inicio": "20:00", "local": str(self.sede.pk)}
        r = self.sessoes(linha, {"local": str(self.sede.pk)})  # 2ª linha vazia fica de fora
        self.assertEqual(r.status_code, 200, r.content)
        campos = r.json()["campos"]
        sessao = Sessao.objects.get()
        self.assertEqual(campos, {"sessao-1-id": str(sessao.pk)})
        self.assertEqual(sessao.evento_local.capacidade, self.sede.capacidade_maxima)
        r = self.sessoes({**linha, "id": campos["sessao-1-id"], "inicio": "19:00"})
        self.assertTrue(r.json()["ok"])
        self.assertEqual(Sessao.objects.count(), 1)
        self.assertEqual(Sessao.objects.get().inicio.astimezone(timezone.get_current_timezone()).hour, 19)

    def test_sessao_incompleta_diz_qual_e_nao_salva(self):
        from eventos.models import Sessao
        r = self.sessoes({"data": "2027-03-13", "local": str(self.sede.pk)})
        self.assertEqual(r.status_code, 422)
        self.assertIn("Sessão 1, início", r.json()["erro"])
        self.assertFalse(Sessao.objects.exists())

    def test_ingresso_aberto_salva_e_volta_com_id(self):
        from ingressos import servicos as ing
        from ingressos.models import TipoIngresso
        dados = ing.formulario_do_modelo(self.e, "inteira_meia")
        dados.update(preco_inteira="50,00", quantidade_por_sessao="100", tem_meia="1", visivel="1",
                     acao="autosalvar", form_aberto="1", editando="")
        r = self.client.post(self.url3, dados)
        self.assertEqual(r.status_code, 200, r.content)
        tipo = TipoIngresso.objects.get()
        self.assertEqual(r.json()["campos"], {"editando": str(tipo.pk)})
        dados.update(editando=str(tipo.pk), preco_inteira="60,00")
        self.client.post(self.url3, dados)
        self.assertEqual(TipoIngresso.objects.count(), 1)
        tipo.refresh_from_db()
        self.assertEqual(tipo.preco_inteira, 60)

    def test_ingresso_invalido_nao_salva(self):
        from ingressos import servicos as ing
        from ingressos.models import TipoIngresso
        dados = {**ing.formulario_vazio(self.e), "acao": "autosalvar", "form_aberto": "1", "preco_inteira": "",
                 "quantidade_por_sessao": "10", "visivel": "1"}
        dados.pop("tem_meia")
        r = self.client.post(self.url3, dados)
        self.assertEqual(r.status_code, 422)
        self.assertIn("Ingresso não salvo", r.json()["erro"])
        self.assertFalse(TipoIngresso.objects.exists())

    def test_telas_ligam_o_salvamento_so_no_rascunho(self):
        self.assertContains(self.client.get(self.url2), "data-autosalvar")
        self.assertNotContains(self.client.get(self.url3), "data-autosalvar")  # sem ingresso aberto
        self.assertContains(self.client.get(self.url3 + "?configurar=1"), "rascunho.js")
        r = self.client.post(self.url2, {"acao": "adicionar", "n_sessoes": "1", "sessao-1-local": str(self.sede.pk)})
        self.assertContains(r, "data-pendente")
        Evento.objects.filter(pk=self.e.pk).update(status=Evento.Status.PUBLICADO)
        self.assertNotContains(self.client.get(self.url2), "data-autosalvar")
        self.assertEqual(self.sessoes({"data": "2027-03-13", "inicio": "20:00", "local": str(self.sede.pk)}).status_code, 409)

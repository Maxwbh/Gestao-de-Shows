"""Marco 1, cadastro do evento: perfis (HU-005), Meus eventos e assistente,
etapas Básico e Data e local (HU-010, 015, 020, 140)."""
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from django.test import TestCase
from django.urls import reverse

from cadastros.models import CategoriaEvento, Local
from contas.models import AcessoEspetaculo, MembroEquipe, Perfil, Usuario
from eventos import servicos
from eventos.models import Evento, EventoLocal, Sessao
from eventos.servicos import SessaoInformada

SP = ZoneInfo("America/Sao_Paulo")
AGORA = datetime(2026, 12, 1, 10, 0, tzinfo=SP)


def membro(email, perfil, **kw):
    u = Usuario.objects.create_user(email, "senha-forte-123", nome=email.split("@")[0])
    MembroEquipe.objects.create(usuario=u, perfis=[perfil], **kw)
    return u


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.adm = membro("ana@expressar.test", Perfil.ADMINISTRADOR)
        cls.unifemm = Local.objects.create(
            nome="UNIFEMM — Auditório principal", cep="35701-242", logradouro="Av. Marechal Castelo Branco, 2765",
            cidade="Sete Lagoas", uf="MG", capacidade_maxima=600,
        )
        cls.sede = Local.objects.create(
            nome="Sede da Expressar — Sala de espetáculos", cep="35700-000", logradouro="Rua das Acácias, 120",
            cidade="Sete Lagoas", uf="MG", capacidade_maxima=120,
        )

    def evento(self, nome="Festival Expressar 2026"):
        return servicos.criar_evento(self.adm, nome)


class CriarEvento(Base):
    def test_rascunho_com_categoria_base_e_fora_da_vitrine(self):
        e = self.evento()
        self.assertEqual(e.status, Evento.Status.RASCUNHO)
        self.assertEqual(e.categoria.nome, CategoriaEvento.BASE)
        self.assertEqual(e.slug, "festival-expressar-2026")
        self.assertEqual(e.etapa_assistente, 2)

    def test_categoria_base_vem_da_instalacao(self):
        self.assertTrue(CategoriaEvento.objects.filter(nome_normalizado="base").exists())

    def test_slug_nao_repete(self):
        self.evento()
        self.assertEqual(self.evento().slug, "festival-expressar-2026-2")

    def test_nome_obrigatorio(self):
        self.assertEqual(servicos.validar_basico("  "), {"nome": "Informe o nome do evento"})


class SessoesDoEvento(Base):
    """Esquema do Cenário "Sessões do evento no assistente" (HU-015)."""

    def setUp(self):
        self.e = self.evento()
        self.s1 = SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk)
        self.caps = {self.unifemm.pk: 520, self.sede.pk: 100}

    def salvar(self, *outras, caps=None):
        return servicos.salvar_data_e_local(self.e, [self.s1, *outras], caps or self.caps, AGORA)

    def test_sessao_no_mesmo_local_vende_ate_520(self):
        r = self.salvar(SessaoInformada(date(2026, 12, 20), time(16, 30), self.unifemm.pk))
        self.assertTrue(r.ok, r.erros)
        sessoes = Sessao.objects.filter(evento_local__evento=self.e).select_related("evento_local")
        self.assertEqual([s.evento_local.capacidade for s in sessoes], [520, 520])
        self.e.refresh_from_db()
        self.assertEqual(self.e.etapa_assistente, 3)

    def test_sessao_em_outro_local_vende_ate_100(self):
        r = self.salvar(SessaoInformada(date(2026, 12, 21), time(20, 0), self.sede.pk))
        self.assertTrue(r.ok, r.erros)
        self.assertEqual(
            dict(EventoLocal.objects.filter(evento=self.e).values_list("local__nome", "capacidade")),
            {"UNIFEMM — Auditório principal": 520, "Sede da Expressar — Sala de espetáculos": 100},
        )
        inicio = Sessao.objects.get(evento_local__local=self.sede).inicio
        self.assertEqual(inicio, datetime(2026, 12, 21, 20, 0, tzinfo=SP))

    def test_mesma_data_e_horario(self):
        r = self.salvar(SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk))
        self.assertEqual(r.erros, {"sessao-2-inicio": "Mesma data e horário da Sessão 1"})
        self.assertFalse(Sessao.objects.exists())

    def test_mesma_data_e_horario_em_locais_diferentes(self):
        r = self.salvar(SessaoInformada(date(2026, 12, 19), time(16, 30), self.sede.pk))
        self.assertEqual(r.erros, {"sessao-2-inicio": "Mesma data e horário da Sessão 1"})

    def test_sessao_sem_local(self):
        r = self.salvar(SessaoInformada(date(2026, 12, 22), time(20, 0), None))
        self.assertEqual(r.erros, {"sessao-2-local": "Escolha o local da sessão"})

    def test_capacidade_acima_do_local(self):
        r = self.salvar(caps={self.unifemm.pk: 650})
        self.assertEqual(
            r.erros[f"capacidade-{self.unifemm.pk}"],
            "Capacidade 650 acima do limite do local (600 lugares no UNIFEMM). Reduza para até 600.",
        )

    def test_data_no_passado_e_horarios(self):
        r = servicos.salvar_data_e_local(
            self.e,
            [
                SessaoInformada(date(2026, 11, 30), time(20, 0), self.unifemm.pk),
                SessaoInformada(date(2026, 12, 19), time(20, 0), self.unifemm.pk, termino=time(19, 0),
                                abertura_portoes=time(20, 30)),
            ],
            self.caps,
            AGORA,
        )
        self.assertEqual(
            r.erros,
            {
                "sessao-1-data": "A data precisa estar no futuro",
                "sessao-2-termino": "O término precisa ser depois do início",
                "sessao-2-abertura_portoes": "A abertura dos portões precisa ser antes do início",
            },
        )

    def test_ao_menos_uma_sessao_e_capacidade_obrigatoria(self):
        self.assertEqual(servicos.salvar_data_e_local(self.e, [], {}, AGORA).erros, {"sessoes": "Cadastre ao menos uma sessão"})
        r = self.salvar(caps={self.unifemm.pk: 0})
        self.assertIn(f"capacidade-{self.unifemm.pk}", r.erros)

    def test_editar_troca_horarios_entre_sessoes_e_remove_local_sem_uso(self):
        s2 = SessaoInformada(date(2026, 12, 20), time(16, 30), self.sede.pk)
        self.assertTrue(self.salvar(s2).ok)
        a, b = Sessao.objects.order_by("inicio")
        # Troca as datas das duas sessões e põe as duas no UNIFEMM.
        r = servicos.salvar_data_e_local(
            self.e,
            [
                SessaoInformada(date(2026, 12, 20), time(16, 30), self.unifemm.pk, id=a.pk),
                SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk, id=b.pk),
            ],
            self.caps,
            AGORA,
        )
        self.assertTrue(r.ok, r.erros)
        a.refresh_from_db()
        b.refresh_from_db()
        self.assertEqual((a.inicio.day, b.inicio.day), (20, 19))
        self.assertEqual(list(EventoLocal.objects.filter(evento=self.e).values_list("local", flat=True)), [self.unifemm.pk])

    def test_reduzir_capacidade_abaixo_dos_comprados(self):
        """Cenário da HU-015: 412 comprados, capacidade vai para 400."""
        self.assertTrue(self.salvar().ok)
        sessao = Sessao.objects.get()
        Sessao.objects.filter(pk=sessao.pk).update(ocupados=412)
        s1 = SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk, id=sessao.pk)
        r = servicos.salvar_data_e_local(self.e, [s1], {self.unifemm.pk: 400}, AGORA)
        self.assertTrue(r.ok)
        self.assertEqual(r.avisos, [("12 ingressos já comprados excedem a nova capacidade", True)])
        sessao.refresh_from_db()
        self.assertEqual(sessao.ocupados, 412)  # nada é remanejado

    def test_sessao_vendida_nao_e_removida_e_mudanca_avisa(self):
        s2 = SessaoInformada(date(2026, 12, 20), time(16, 30), self.unifemm.pk)
        self.assertTrue(self.salvar(s2).ok)
        a, b = Sessao.objects.order_by("inicio")
        Sessao.objects.filter(pk=b.pk).update(ocupados=3)
        r = servicos.salvar_data_e_local(self.e, [SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk, id=a.pk)],
                                         self.caps, AGORA)
        self.assertEqual(r.erros, {"sessoes": "Uma sessão com ingressos vendidos não pode ser removida"})
        self.assertEqual(Sessao.objects.count(), 2)
        r = servicos.salvar_data_e_local(
            self.e,
            [SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk, id=a.pk),
             SessaoInformada(date(2026, 12, 20), time(19, 0), self.unifemm.pk, id=b.pk)],
            self.caps, AGORA,
        )
        self.assertEqual(r.avisos, [("A Sessão 2 tem ingressos vendidos: avise os compradores da mudança", False)])


class LocalRapido(Base):
    def test_cadastra_com_os_campos_minimos(self):
        local, erros = servicos.criar_local_rapido("Teatro do Centro Cultural", "Rua Exemplo, 100 — Centro", "Sete Lagoas/mg", "350")
        self.assertEqual(erros, {})
        self.assertEqual((local.cidade, local.uf, local.capacidade_maxima, local.ativo), ("Sete Lagoas", "MG", 350, True))

    def test_validacoes(self):
        local, erros = servicos.criar_local_rapido("unifemm — auditório PRINCIPAL", "", "Sete Lagoas", "-1")
        self.assertIsNone(local)
        self.assertEqual(
            erros,
            {
                "nome": "Já existe um local com este nome",
                "endereco": "Informe o endereço",
                "cidade_uf": "Informe cidade e UF, ex.: Sete Lagoas/MG",
                "capacidade": "Informe a capacidade em lugares (número inteiro positivo)",
            },
        )


class Permissoes(Base):
    def test_perfis(self):
        url = reverse("eventos:lista")
        casos = [
            (self.adm, 200),
            (membro("pedro@expressar.test", Perfil.PRODUTOR), 200),
            (membro("fabi@expressar.test", Perfil.FINANCEIRO), 403),
            (membro("joao@expressar.test", Perfil.PORTARIA), 403),
            (membro("susp@expressar.test", Perfil.PRODUTOR, situacao=MembroEquipe.Situacao.SUSPENSO), 403),
            (Usuario.objects.create_user("maria@email.test", "senha-forte-123", nome="Maria"), 403),
        ]
        for usuario, esperado in casos:
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(url).status_code, esperado, usuario.email)

    def test_acesso_negado_com_a_pagina_do_sistema(self):
        self.client.force_login(membro("joao@expressar.test", Perfil.PORTARIA))
        r = self.client.get(reverse("eventos:lista"))
        self.assertContains(r, "Acesso negado", status_code=403)
        self.assertContains(r, "joao@expressar.test", status_code=403)
        self.assertContains(r, "peça ao administrador da equipe", status_code=403)

    def test_sem_login_vai_para_o_login(self):
        r = self.client.get(reverse("eventos:lista"))
        self.assertRedirects(r, reverse("login") + "?next=" + reverse("eventos:lista"))

    def test_produtor_atua_em_todos_os_eventos(self):
        """Plano de UX A1: Produtor tem abrangência de sistema, mesmo com um vínculo antigo."""
        permitido, outro = self.evento("Festival"), self.evento("Recital")
        pedro = membro("pedro@expressar.test", Perfil.PRODUTOR)
        AcessoEspetaculo.objects.create(membro=pedro.membro_equipe, evento=permitido, perfil=Perfil.PORTARIA)
        self.client.force_login(pedro)
        self.assertContains(self.client.get(reverse("eventos:lista")), "Festival")
        self.assertContains(self.client.get(reverse("eventos:lista")), "Recital")
        self.assertEqual(self.client.get(reverse("eventos:data_e_local", args=[outro.pk])).status_code, 200)

    def test_mudanca_de_perfil_vale_no_proximo_clique(self):
        pedro = membro("pedro@expressar.test", Perfil.PRODUTOR)
        self.client.force_login(pedro)
        self.assertEqual(self.client.get(reverse("eventos:lista")).status_code, 200)
        MembroEquipe.objects.filter(usuario=pedro).update(perfis=[Perfil.PORTARIA])
        self.assertEqual(self.client.get(reverse("eventos:lista")).status_code, 403)


class AssistenteNasTelas(Base):
    """Fluxo pelas telas: Básico → Data e local → Meus eventos."""

    def setUp(self):
        self.client.force_login(self.adm)

    def post_sessoes(self, e, linhas, caps, acao="salvar", **extra):
        dados = {"n_sessoes": len(linhas), "acao": acao, **extra}
        for n, li in enumerate(linhas, start=1):
            for k, v in li.items():
                dados[f"sessao-{n}-{k}"] = v
        for local, v in caps.items():
            dados[f"capacidade-{local.pk}"] = v
        return self.client.post(reverse("eventos:data_e_local", args=[e.pk]), dados)

    def test_criar_evento_e_sessoes(self):
        r = self.client.post(reverse("eventos:novo"), {"nome": "Festival Expressar 2030", "classificacao": "L", "acao": "proximo"})
        e = Evento.objects.get()
        self.assertRedirects(r, reverse("eventos:data_e_local", args=[e.pk]))
        self.assertEqual(e.criado_por, self.adm)

        tela = self.client.get(reverse("eventos:data_e_local", args=[e.pk]))
        self.assertContains(tela, "Sessão 1")
        self.assertContains(tela, "UNIFEMM — Auditório principal")

        r = self.post_sessoes(
            e,
            [{"data": "2030-12-19", "inicio": "16:30", "termino": "18:30", "abertura_portoes": "15:45", "local": self.unifemm.pk},
             {"data": "2030-12-20", "inicio": "16:30", "local": self.unifemm.pk}],
            {self.unifemm: "520"},
            acao="proximo",
        )
        self.assertRedirects(r, reverse("eventos:ingresso", args=[e.pk]))
        self.assertEqual(Sessao.objects.filter(evento_local__evento=e, evento_local__capacidade=520).count(), 2)

        lista = self.client.get(reverse("eventos:lista"))
        self.assertContains(lista, "Festival Expressar 2030")
        self.assertContains(lista, "Parou em: Ingresso")
        self.assertContains(lista, "Continuar rascunho")
        self.assertContains(lista, "19/12/2030 16:30")

        # Voltar à etapa 2 mostra o que foi salvo.
        tela = self.client.get(reverse("eventos:data_e_local", args=[e.pk]))
        self.assertContains(tela, 'value="20/12/2030"')
        self.assertContains(tela, 'value="520"')
        # O limite de venda diz quais sessões afeta (lote 3).
        self.assertContains(tela, "Vale para as 2 sessões neste local: 19/12/2030 16:30, 20/12/2030 16:30.")

    def test_nome_vazio_mostra_erro_no_campo(self):
        r = self.client.post(reverse("eventos:novo"), {"nome": "", "acao": "proximo"})
        self.assertContains(r, "Informe o nome do evento")
        self.assertFalse(Evento.objects.exists())

    def test_erros_voltam_com_o_que_foi_digitado(self):
        e = self.evento()
        r = self.post_sessoes(
            e,
            [{"data": "2030-12-19", "inicio": "16:30", "local": self.unifemm.pk},
             {"data": "2030-12-22", "inicio": "20:00", "local": ""}],
            {self.unifemm: "650"},
        )
        self.assertContains(r, "Escolha o local da sessão")
        self.assertContains(r, "Capacidade 650 acima do limite do local (600 lugares no UNIFEMM). Reduza para até 600.")
        self.assertContains(r, 'value="2030-12-22"')
        self.assertFalse(Sessao.objects.exists())

    def test_adicionar_duplicar_e_remover_sessao(self):
        e = self.evento()
        base = [{"data": "2030-12-19", "inicio": "16:30", "local": self.sede.pk}]
        r = self.post_sessoes(e, base, {}, acao="adicionar")
        self.assertContains(r, "Sessão 2")
        self.assertContains(r, "Sessões * (2)")
        r = self.post_sessoes(e, base, {}, acao="duplicar-1")
        self.assertEqual(r.content.decode().count('value="2030-12-19"'), 2)
        r = self.post_sessoes(e, base * 2, {}, acao="remover-2")
        self.assertContains(r, "Sessões * (1)")
        self.assertNotContains(r, 'value="remover-1"')  # some com uma só sessão
        self.assertFalse(Sessao.objects.exists())  # nada é gravado sem salvar

    def test_cadastrar_local_no_assistente(self):
        e = self.evento()
        linha = [{"data": "2030-12-19", "inicio": "16:30", "local": ""}]
        r = self.post_sessoes(e, linha, {}, acao="novo-local")
        self.assertContains(r, "Novo local")
        r = self.post_sessoes(
            e, linha, {}, acao="salvar-local",
            **{"novo-nome": "Teatro do Centro Cultural", "novo-endereco": "Rua Exemplo, 100", "novo-cidade_uf": "Sete Lagoas/MG",
               "novo-capacidade": "350"},
        )
        local = Local.objects.get(nome="Teatro do Centro Cultural")
        self.assertContains(r, "cadastrado e escolhido para o evento")
        self.assertContains(r, f'<option value="{local.pk}" selected>')
        self.assertContains(r, "Capacidade máxima do local: 350 lugares")

    def test_reducao_abaixo_dos_comprados_mostra_aviso_importante(self):
        e = self.evento()
        self.post_sessoes(e, [{"data": "2030-12-19", "inicio": "16:30", "local": self.unifemm.pk}], {self.unifemm: "520"})
        s = Sessao.objects.get()
        Sessao.objects.filter(pk=s.pk).update(ocupados=412)
        r = self.post_sessoes(e, [{"id": s.pk, "data": "2030-12-19", "inicio": "16:30", "local": self.unifemm.pk}],
                              {self.unifemm: "400"})
        r = self.client.get(r.url)
        self.assertContains(r, "12 ingressos já comprados excedem a nova capacidade")
        self.assertContains(r, "aviso-warning")


class RevisaoUxBasicoEDataELocal(Base):
    """T02 e T03 (revisão de UX): nome e capa primeiro, classificação em Mais opções;
    sessão com data, horário e local, término e portões e o limite do local recolhidos."""

    setUp = AssistenteNasTelas.setUp
    post_sessoes = AssistenteNasTelas.post_sessoes

    def test_basico_nome_e_capa_primeiro(self):
        tela = self.client.get(reverse("eventos:novo")).content.decode()
        self.assertLess(tela.index('id="nome"'), tela.index("Capa do evento"))
        self.assertLess(tela.index("Capa do evento"), tela.index('id="descricao"'))
        self.assertLess(tela.index('id="descricao"'), tela.index("Mais opções · classificação etária: Livre"))
        self.assertIn("Escolher a capa", tela)
        self.assertNotIn("Imagens do carrossel", tela)
        # 2ª revisão de UX: a seção de imagens começa recolhida e diz que a capa é obrigatória para publicar.
        self.assertIn('<details class="caixa caixa-imagens caixa-imagens-vazia" id="imagens-secao">', tela)
        self.assertIn("Nenhuma imagem · necessária para vender ingressos", tela)
        self.assertIn("Salve o rascunho só com o nome. A revisão mostra o que falta para publicar.", tela)

    def test_secao_de_imagens_abre_depois_de_mexer_nas_imagens(self):
        e = self.evento()
        url = reverse("eventos:basico", args=[e.pk])
        self.assertNotIn('id="imagens-secao" open', self.client.get(url).content.decode())
        self.client.post(url, {"nome": e.nome, "acao": "enviar-imagens"})
        self.assertIn('id="imagens-secao" open', self.client.get(url).content.decode())
        self.assertNotIn('id="imagens-secao" open', self.client.get(url).content.decode())

    def test_classificacao_diferente_de_livre_abre_mais_opcoes(self):
        e = self.evento()
        Evento.objects.filter(pk=e.pk).update(classificacao="12")
        tela = self.client.get(reverse("eventos:basico", args=[e.pk]))
        self.assertContains(tela, '<details class="mais-opcoes" open>')
        self.assertContains(tela, "classificação etária: 12 anos")

    def test_sessao_com_data_horario_e_local_e_limite_recolhido(self):
        e = self.evento()
        self.post_sessoes(e, [{"data": "2030-12-19", "inicio": "16:30", "local": self.unifemm.pk}], {self.unifemm: "600"})
        tela = self.client.get(reverse("eventos:data_e_local", args=[e.pk])).content.decode()
        self.assertLess(tela.index('id="s1-inicio"'), tela.index('id="s1-local"'))
        self.assertLess(tela.index('id="s1-local"'), tela.index('id="s1-termino"'))
        self.assertIn('<details class="mais-opcoes">\n        <summary>Término e abertura dos portões', tela)
        self.assertIn('Vende até <strong>600 lugares</strong> (limite de venda deste evento no local) · '
                      '<a href="#limites">Alterar limite</a>', tela)
        # Sessão salva vira uma linha de resumo com Editar; capacidade do local e limite do evento com nomes distintos.
        self.assertIn('<details class="sessao-item">', tela)
        self.assertIn('<strong>19/12/2030 16:30</strong> · UNIFEMM', tela)
        self.assertIn('<span class="sessao-editar">Editar</span>', tela)
        self.assertIn('Capacidade máxima do local: 600 lugares', tela)
        self.assertIn('<label for="cap-', tela)
        self.assertIn('Limite de venda deste evento</label>', tela)

    def test_limite_alterado_ou_com_erro_fica_visivel(self):
        e = self.evento()
        self.post_sessoes(e, [{"data": "2030-12-19", "inicio": "16:30", "termino": "18:30", "local": self.unifemm.pk}],
                          {self.unifemm: "520"})
        tela = self.client.get(reverse("eventos:data_e_local", args=[e.pk]))
        self.assertContains(tela, 'value="520"')
        self.assertContains(tela, '<details class="mais-opcoes" open>')
        r = self.post_sessoes(e, [{"data": "2030-12-19", "inicio": "16:30", "local": self.unifemm.pk}], {self.unifemm: "650"})
        self.assertContains(r, f'aria-describedby="cap-{self.unifemm.pk}-erro cap-{self.unifemm.pk}-sessoes" aria-invalid="true"')
        self.assertContains(r, '<details class="sessao-item" open>')


class MeusEventosFiltros(Base):
    """Meus eventos, lote 2: próxima sessão + quantidade, filtros de situação e período, busca guardada."""

    def setUp(self):
        super().setUp()
        from datetime import timedelta

        from django.utils import timezone

        agora = timezone.now()
        self.futuro = self.evento("Festival futuro")
        el = EventoLocal.objects.create(evento=self.futuro, local=self.unifemm, capacidade=100)
        for dias in (-3, 10, 60):
            Sessao.objects.create(evento_local=el, inicio=agora + timedelta(days=dias))
        self.passado = self.evento("Recital passado")
        el = EventoLocal.objects.create(evento=self.passado, local=self.unifemm, capacidade=100)
        Sessao.objects.create(evento_local=el, inicio=agora - timedelta(days=40))
        self.sem_data = self.evento("Mostra sem data")
        Evento.objects.filter(pk=self.passado.pk).update(status=Evento.Status.REALIZADO)
        self.client.force_login(self.adm)
        self.url = reverse("eventos:lista")

    def nomes(self, **params):
        r = self.client.get(self.url, params)
        return {n for n in ("Festival futuro", "Recital passado", "Mostra sem data") if n in r.content.decode()}

    def test_proxima_sessao_e_quantidade(self):
        r = self.client.get(self.url)
        self.assertContains(r, "+ 1 sessão · 3 no total")
        self.assertContains(r, "1 sessão, todas passadas")
        self.assertContains(r, "Data e local a definir")

    def test_filtros_de_situacao_e_periodo(self):
        self.assertEqual(self.nomes(situacao="realizado"), {"Recital passado"})
        self.assertEqual(self.nomes(periodo="proximos"), {"Festival futuro"})
        self.assertEqual(self.nomes(periodo="30dias"), {"Festival futuro"})
        self.assertEqual(self.nomes(periodo="realizados"), {"Recital passado"})
        self.assertEqual(self.nomes(periodo="sem_data"), {"Mostra sem data"})
        self.assertEqual(self.nomes(situacao="inexistente"), {"Festival futuro", "Recital passado", "Mostra sem data"})

    def test_busca_guardada_ao_voltar_e_limpar(self):
        self.client.get(self.url, {"q": "festival", "periodo": "proximos"})
        r = self.client.get(self.url)  # volta pelo menu ou pela trilha do painel
        self.assertRedirects(r, self.url + "?q=festival&periodo=proximos")
        self.assertRedirects(self.client.get(self.url, {"limpar": "1"}), self.url)
        self.assertEqual(self.client.get(self.url).status_code, 200)

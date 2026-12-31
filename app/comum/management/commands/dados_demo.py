"""Dados fictícios para homologação e para os prints da documentação.

Uso: python manage.py dados_demo   (não roda em produção)
"""
import io
import math
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from cadastros.models import Local, TextoLegal, VersaoTextoLegal
from configuracoes.models import ContaRecebimento, Produtora
from contas.models import AcessoEspetaculo, MembroEquipe, Perfil, Usuario
from cupons import gestao, lotes, rapido
from eventos import imagens, publicacao
from eventos import servicos as ev
from eventos.models import Evento, JanelaVenda
from ingressos import servicos as ing

SENHA = "senha-demo-123"


def cartaz(nome, titulo, cor_de, cor_ate, semente):
    """Imagem fictícia 1600×800: degradê, estrelas e título (sem arte de terceiros).

    A fonte padrão do Pillow não tem acentos: use títulos sem acento."""
    img = Image.new("RGB", (1600, 800))
    d = ImageDraw.Draw(img)
    for y in range(800):
        t = y / 799
        d.line([(0, y), (1600, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(cor_de, cor_ate, strict=True)))
    for i in range(60):
        x, y = (semente * 97 + i * 263) % 1600, (semente * 53 + i * 151) % 520
        r = 2 + (i % 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 214))
    d.ellipse([1180, 90, 1420, 330], fill=(255, 236, 179))
    for k in range(5):
        x0 = 120 + k * 300
        d.polygon([(x0, 800), (x0 + 150, 560 - 40 * math.sin(k + semente)), (x0 + 300, 800)], fill=(20, 32, 60))
    fonte = ImageFont.load_default(size=64)
    d.text((80, 80), titulo, font=fonte, fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return SimpleUploadedFile(nome, buf.getvalue(), content_type="image/png")


class Command(BaseCommand):
    help = "Cria dados fictícios de demonstração (Escola de Dança Expressar)."

    @transaction.atomic
    def handle(self, *args, **opcoes):
        if not settings.DEBUG:
            raise CommandError("Só em desenvolvimento (DEBUG=True).")
        if Evento.objects.exists():
            raise CommandError("O banco já tem eventos; use um banco vazio.")
        ana = Usuario.objects.create_user("ana@expressar.test", SENHA, nome="Ana (Administradora)")
        MembroEquipe.objects.create(usuario=ana, perfis=[Perfil.ADMINISTRADOR])
        # Equipe da portaria (HU-176): adicionada ao evento na aba Portaria.
        for email, nome in [("eva@expressar.test", "Eva Martins"), ("bruno@expressar.test", "Bruno Costa")]:
            MembroEquipe.objects.create(usuario=Usuario.objects.create_user(email, SENHA, nome=nome), perfis=[Perfil.PORTARIA])
        # Usuários (HU-004): um de cada perfil e um suspenso, cadastrados direto pelo Administrador.
        MembroEquipe.objects.create(usuario=Usuario.objects.create_user("paulo@expressar.test", SENHA, nome="Paulo Lima"),
                                    perfis=[Perfil.PRODUTOR], ultimo_acesso_em=timezone.now() - timedelta(hours=3))
        MembroEquipe.objects.create(usuario=Usuario.objects.create_user("fabiana@expressar.test", SENHA, nome="Fabiana Rocha"),
                                    perfis=[Perfil.FINANCEIRO])
        # Bilheteria (HU-085): vende na porta do evento.
        caio = Usuario.objects.create_user("caio@expressar.test", SENHA, nome="Caio Nunes")
        MembroEquipe.objects.create(usuario=caio, perfis=[Perfil.BILHETERIA])
        MembroEquipe.objects.create(usuario=Usuario.objects.create_user("rafael@expressar.test", SENHA, nome="Rafael Dias"),
                                    perfis=[Perfil.PRODUTOR], situacao=MembroEquipe.Situacao.SUSPENSO,
                                    suspenso_em=timezone.now() - timedelta(days=2))
        # Produtora fictícia (HU-003): CNPJ inventado, com dígitos verificadores válidos.
        Produtora.objects.update_or_create(pk=1, defaults=dict(
            razao_social="Escola de Dança Expressar Ltda. (fictícia)", nome_fantasia="Expressar Sete Lagoas",
            cnpj="12345678000195", email_contato="contato@expressar.test", telefone="(31) 3771-0000",
            cep="35700-000", logradouro="Rua das Acácias", numero="120", bairro="Centro", cidade="Sete Lagoas",
            uf="MG", cor_destaque="#0891B2"))
        unifemm = Local.objects.create(
            nome="UNIFEMM — Auditório principal", cep="35701-242", logradouro="Av. Marechal Castelo Branco, 2765",
            bairro="Santo Antônio", cidade="Sete Lagoas", uf="MG", capacidade_maxima=600,
            tem_rampa=True, tem_banheiro_adaptado=True, estacionamento="Estacionamento gratuito no campus (fictício)",
        )
        sede = Local.objects.create(
            nome="Sede da Expressar — Sala de espetáculos", cep="35700-000", logradouro="Rua das Acácias, 120",
            bairro="Centro", cidade="Sete Lagoas", uf="MG", capacidade_maxima=120,
            tem_rampa=True, estacionamento="Rua em frente, sem estacionamento próprio (fictício)",
            observacoes="Entrada pelo portão lateral. Chegue com 30 minutos de antecedência (texto de exemplo).",
        )
        # As datas do exemplo foram pensadas para rodar em 18/12/2026; rodado depois, tudo anda
        # junto (mesmos intervalos), para as sessões não ficarem no passado.
        desloc = max(timedelta(0), timezone.localdate() - date(2026, 12, 18))
        agora = datetime(2026, 12, 1, tzinfo=ZoneInfo("America/Sao_Paulo")) + desloc

        def dia(ano, mes, d):
            return date(ano, mes, d) + desloc

        festival = ev.criar_evento(ana, "Festival Expressar 2026 — Além da Terra do Nunca", descricao=(
            "Espetáculo de fim de ano da Escola de Dança Expressar, inspirado em Peter Pan. "
            "Mais de 200 alunos, do baby class ao adulto, em balé, jazz, contemporâneo e danças urbanas. "
            "Duração aproximada de 2 horas, com intervalo. Dados fictícios de demonstração."))
        ev.salvar_data_e_local(
            festival,
            [ev.SessaoInformada(dia(2026, 12, 19), time(16, 30), unifemm.pk, termino=time(18, 30), abertura_portoes=time(15, 45)),
             ev.SessaoInformada(dia(2026, 12, 20), time(16, 30), unifemm.pk, termino=time(18, 30), abertura_portoes=time(15, 45))],
            {unifemm.pk: 520}, agora,
        )
        form = {**ing.formulario_do_modelo(festival, "inteira_meia"), "preco_inteira": "80,00",
                "descricao": "Acesso a uma sessão, em qualquer lugar da plateia"}
        ing.salvar(festival, ing.validar(festival, form))
        # Ingresso oculto (HU-034): pré-venda das famílias dos alunos, só com o código ALUNOS2026.
        oculto = {**ing.formulario_do_modelo(festival, "inteira_meia"), "nome": "Pré-venda famílias de alunos",
                  "preco_inteira": "60,00", "visivel": "0", "codigo_acesso": "ALUNOS2026",
                  "descricao": "Exclusivo para as famílias dos alunos da Expressar"}
        ing.salvar(festival, ing.validar(festival, oculto))
        imagens.enviar(festival, [
            cartaz("capa.png", "Terra do Nunca", (24, 40, 92), (88, 60, 140), 1),
            cartaz("palco.png", "Festival Expressar 2026", (12, 70, 90), (30, 130, 140), 2),
            cartaz("bastidores.png", "19 e 20/12 - UNIFEMM", (90, 30, 70), (190, 90, 90), 3),
        ])
        imagens.salvar_textos(festival, {im.pk: alt for im, alt in zip(festival.imagens.all(), [
            "Cartaz com céu estrelado, lua e o título Terra do Nunca",
            "Cartaz em tons de verde-azulado com o nome do festival",
        ], strict=False)})
        cupom = rapido.validar(festival, {"codigo": "EXPR10-K7P2", "valor": "10", "tipo_desconto": "percentual",
                                          "vale_para": "so_inteira"})
        rapido.salvar(festival, cupom, ana)
        festival.etapa_assistente = 4
        festival.save()
        # Incentivo à cultura (HU-191): projeto fictício pela regra da Lei Rouanet pré-carregada.
        from incentivo import servicos as incentivo
        from incentivo.models import RegraIncentivo

        rouanet = RegraIncentivo.objects.filter(nome__startswith="Lei Rouanet").first()
        if rouanet:
            leitura = incentivo.ler({"regra": str(rouanet.pk), "numero_projeto": "Pronac 26-0042 (fictício)",
                                     "proponente": "Escola de Dança Expressar",
                                     "pat-nome-0": "Mineradora Alfa (fictícia)", "pat-valor-0": "30.000,00",
                                     "pat-nome-1": "Banco Beta (fictício)", "pat-valor-1": "10.000,00"})
            incentivo.salvar(festival, leitura, ana)

        recital = ev.criar_evento(ana, "Recital Infantil Expressar 2026")
        ev.salvar_data_e_local(recital, [ev.SessaoInformada(dia(2026, 12, 21), time(19, 0), sede.pk)], {sede.pk: 100}, agora)
        gratuito = {**ing.formulario_do_modelo(recital, "gratuito"), "nome": "Entrada do recital"}
        ing.salvar(recital, ing.validar(recital, gratuito))
        imagens.enviar(recital, [cartaz("recital.png", "Recital Infantil 2026", (60, 90, 160), (240, 170, 120), 4)])
        cfg = publicacao.validar(recital, {**publicacao.formulario(recital), "ingressos_escolha": "abrir"}, agora)
        publicacao.salvar(recital, cfg, ana)
        publicacao.publicar(recital, ana, agora)

        # Compra (marco 1): conta de recebimento no sandbox, política padrão e um espetáculo pago à venda.
        ContaRecebimento.objects.create(
            situacao=ContaRecebimento.Situacao.CONECTADA, chave_pix="pix@expressar.test", testado_em=agora,
            ingressos_cartao=True, kits_cartao=True, kits_pix_automatico=True, pix_automatico_parcelas_max=6,
            agencia="0001", conta="1234567-8", convenio="229385", token_cobranca_api="bapi_simulado_demo",
            certificado_cn="SIMULADO-baas-api-sandbox.c6.test", certificado_valido_ate=agora.date() + timedelta(days=365))
        VersaoTextoLegal.objects.create(
            tipo=TextoLegal.POLITICA_EVENTO, versao=1, titulo="Política dos eventos da Expressar", situacao="publicada",
            publicada_em=agora, publicada_por=ana, texto=(
                "Cancelamento: até 7 dias após a compra e até 48 horas antes da sessão, com devolução integral.\n"
                "Meia-entrada: apresente o documento que comprova o direito na entrada.\n"
                "Crianças até 2 anos não pagam e entram no colo do responsável."))
        VersaoTextoLegal.objects.create(
            tipo=TextoLegal.TERMOS_DE_USO, versao=1, titulo="Termos de Uso", situacao="publicada", publicada_em=agora,
            publicada_por=ana, texto=("Este site vende ingressos dos eventos da Escola de Dança Expressar.\n\n"
                                      "Ao criar a conta, você confirma que os dados informados são verdadeiros."))
        VersaoTextoLegal.objects.create(
            tipo=TextoLegal.PRIVACIDADE, versao=1, titulo="Política de Privacidade", situacao="publicada", publicada_em=agora,
            publicada_por=ana, texto=("Usamos nome, e-mail, CPF e celular só para emitir e validar os ingressos (LGPD).\n\n"
                                      "Você pode pedir a exclusão dos seus dados a qualquer momento."))
        mostra = ev.criar_evento(ana, "Mostra de Dança Contemporânea Expressar", descricao=(
            "Coreografias autorais das turmas avançadas e do grupo de competição. Duração de 1h20, sem intervalo. "
            "Dados fictícios de demonstração."))
        ev.salvar_data_e_local(mostra, [
            ev.SessaoInformada(dia(2027, 3, 13), time(20, 0), sede.pk, abertura_portoes=time(19, 30)),
            ev.SessaoInformada(dia(2027, 3, 14), time(18, 0), sede.pk, abertura_portoes=time(17, 30)),
        ], {sede.pk: 110}, agora)
        form = {**ing.formulario_do_modelo(mostra, "inteira_meia"), "preco_inteira": "50,00",
                "descricao": "Acesso a uma sessão, lugar livre"}
        ing.salvar(mostra, ing.validar(mostra, form))
        imagens.enviar(mostra, [cartaz("mostra.png", "Mostra Contemporanea", (20, 20, 30), (150, 40, 60), 5)])
        imagens.salvar_textos(mostra, {mostra.imagens.get().pk: "Cartaz em vermelho e preto com o nome da mostra"})
        cupom = rapido.validar(mostra, {"codigo": "MOSTRA20", "valor": "20", "tipo_desconto": "percentual",
                                        "vale_para": "so_inteira"})
        rapido.salvar(mostra, cupom, ana)
        # Cupons do painel (HU-131, HU-132): faixas e desconto por pedido, com regras de uso.
        todos = Evento.objects.filter(pk=mostra.pk)
        for form in (
            {"codigo": "DESCONTO100", "tipo_desconto": "percentual", "valor": "20", "limite_usos": "",
             "faixas": [{"quantidade": "2", "tipo_desconto": "gratuito", "valor": ""}]},
            {"codigo": "FAMILIA30", "tipo_desconto": "valor_pedido", "valor": "30", "limite_usos": "100",
             "min_ingressos_pedido": "3", "usos_por_cpf": "1"},
        ):
            base = gestao.formulario() | {"eventos": [str(mostra.pk)], "vale_para": "inteira_e_meia"}
            base["faixas"] = form.pop("faixas", base["faixas"])
            gestao.salvar(gestao.validar(base | form, todos), ana)
        # Lote de códigos únicos para sorteio (HU-133).
        lote = lotes.formulario(mostra) | {"prefixo": "SORTEIO", "quantidade": "50", "valor": "50"}
        lotes.gerar(lotes.validar(lote, todos), ana)
        publicacao.publicar(mostra, ana, agora)
        JanelaVenda.objects.update_or_create(evento=mostra, tipo=JanelaVenda.Tipo.INGRESSOS,
                                             defaults={"estado_manual": JanelaVenda.Manual.ABERTA})

        Usuario.objects.create_user("maria@exemplo.test", SENHA, nome="Maria Souza", cpf="52998224725",
                                    celular="31987654321", email_confirmado_em=timezone.now())
        # Participante que ganha um ingresso da Maria nos prints e o vê na própria conta (HU-067).
        Usuario.objects.create_user("anaclara@exemplo.test", SENHA, nome="Ana Clara Souza", email_confirmado_em=timezone.now())

        reembolsos_demo(mostra, ana)
        emails_demo(mostra, ana)
        incentivo_demo(festival, ana)
        bilheteria_demo(mostra, caio)
        financeiro_demo(mostra, ana)

        # Portaria e Bilheteria só atuam nos espetáculos vinculados (A1).
        for m in MembroEquipe.objects.filter(perfis__overlap=[Perfil.PORTARIA, Perfil.BILHETERIA]):
            for perfil in [p for p in m.perfis if p in (Perfil.PORTARIA, Perfil.BILHETERIA)]:
                for evento in (festival, mostra):
                    AcessoEspetaculo.objects.get_or_create(membro=m, evento=evento, perfil=perfil)
        # Perfis somados: Marina é Financeiro no sistema todo e Portaria só na Mostra.
        marina = MembroEquipe.objects.create(usuario=Usuario.objects.create_user("marina@expressar.test", SENHA, nome="Marina Alves"),
                                             perfis=[Perfil.FINANCEIRO, Perfil.PORTARIA], telefone="(31) 99876-5432")
        AcessoEspetaculo.objects.create(membro=marina, evento=mostra, perfil=Perfil.PORTARIA)
        from contas.equipe import sincronizar_portaria

        sincronizar_portaria(marina, ana)
        ev.criar_evento(ana, "Festival Expressar 2027")
        self.stdout.write(self.style.SUCCESS(
            f"Pronto. Equipe: ana@expressar.test · Comprador: maria@exemplo.test · senha {SENHA}"))


def _pedido_pago(numero, comprador, sessao, tipo, entradas, meio, parcelas, dias_atras):
    """Pedido pago de exemplo, com ingressos emitidos e a cobrança paga (só nos dados fictícios)."""
    from decimal import Decimal

    from eventos.models import Sessao
    from ingressos.models import EstoqueSessao
    from pagamentos.models import Cobranca
    from pedidos import emissao
    from pedidos.carrinho import preco
    from pedidos.models import Ingresso, ItemPedido, Pedido

    pago = timezone.now() - timedelta(days=dias_atras)
    total = sum((preco(tipo, e) for _, e in entradas), Decimal("0"))
    pedido = Pedido.objects.create(numero=numero, tipo=Pedido.Tipo.INGRESSOS, comprador=comprador,
                                   situacao=Pedido.Situacao.CONFIRMADO, reserva_expira_em=pago, confirmado_em=pago,
                                   subtotal=total, total=total, meio_pagamento=meio)
    Pedido.objects.filter(pk=pedido.pk).update(criado_em=pago)
    Sessao.objects.reservar_lugares(sessao.pk, len(entradas))
    for nome, e in entradas:
        EstoqueSessao.objects.reservar(tipo, sessao.pk, 1)
        item = ItemPedido.objects.create(pedido=pedido, tipo="ingresso", sessao=sessao, tipo_ingresso=tipo,
                                         tipo_entrada=e, participante_nome=nome, participante_email=comprador.email,
                                         preco_unitario=preco(tipo, e), valor_final=preco(tipo, e))
        codigo = emissao.novo_codigo()
        Ingresso.objects.create(item=item, sessao=sessao, codigo_curto=codigo, qr_token=emissao.token_qr(codigo),
                                participante_nome=nome, participante_email=comprador.email, eh_meia=e.eh_meia_entrada,
                                situacao=Ingresso.Situacao.DISPONIVEL, emitido_em=pago)
    Cobranca.objects.create(pedido=pedido, meio=meio, valor=total, parcelas=parcelas, valor_cobrado=total,
                            id_externo=f"DEMO{numero}", expira_em=pago + timedelta(minutes=15), situacao=Cobranca.Situacao.PAGA)
    return pedido


def emails_demo(mostra, ana):
    """Modelos de e-mail (HU-173) e e-mails automáticos da Mostra (HU-091): lembrete e agradecimento."""
    from comunicacao import agendadas
    from comunicacao import modelos as md
    from comunicacao.models import ModeloEmail

    md.garantir_todos()
    lembrete = ModeloEmail.objects.get(codigo=ModeloEmail.Codigo.LEMBRETE_EVENTO)
    agradecimento = md.criar_personalizado(ana)
    md.salvar(agradecimento, "Agradecimento depois da apresentação", "Obrigado por ir ao {evento}",
              "Olá, {nome}.\n\nObrigado por assistir ao {evento}! Até a próxima temporada da Expressar.\n", ana)
    agendadas.criar(mostra, lembrete, "dias_antes", 2, ana)
    agendadas.criar(mostra, lembrete, "horas_antes", 3, ana)
    agendadas.criar(mostra, agradecimento, "apos_evento", 12, ana)


def incentivo_demo(festival, ana):
    """Incentivo, lote B (HU-193, 195, 196): escola com lote de cortesias, medidas de acesso e uma oficina."""
    from django.core.files.uploadedfile import SimpleUploadedFile as Arquivo

    from comum.models import normalizar
    from eventos.models import Sessao
    from incentivo import acoes as ac
    from incentivo import entidades as ent
    from incentivo.models import Entidade, MedidaAcesso

    if not hasattr(festival, "incentivo"):
        return
    sessao = Sessao.objects.filter(evento_local__evento=festival).order_by("inicio").first()
    if sessao is None:
        return
    escola = Entidade.objects.create(nome="Escola Estadual Monsenhor Messias (fictícia)", tipo=Entidade.Tipo.ESCOLA_PUBLICA,
                                     responsavel="Diretora Helena Prado", email="escola@exemplo.test", telefone="(31) 3771-0001")
    Entidade.objects.create(nome="Associação Cultural Bairro Vivo (fictícia)", tipo=Entidade.Tipo.ENTIDADE_SOCIAL,
                            responsavel="Rui Campos", email="bairrovivo@exemplo.test")
    leitura = ent.ler_lote(festival, {"entidade": str(escola.pk), "sessao": str(sessao.pk), "quantidade": "30", "cota": "social"},
                           festival.incentivo.regra_copia["cotas"], [sessao])
    lote = ent.gerar(festival, leitura, ana)
    for n, ingresso in enumerate(ent.ingressos(lote)[:12], start=1):
        ingresso.participante_nome = f"Aluno(a) fictício(a) {n:02d}"
        ingresso.save(update_fields=["participante_nome"])
    MedidaAcesso.objects.create(evento=festival, tipo="acessibilidade", descricao="Intérprete de Libras no palco", sessao=sessao)
    MedidaAcesso.objects.create(evento=festival, tipo="acessibilidade", descricao="Rampas e lugares reservados para cadeirantes")
    MedidaAcesso.objects.create(evento=festival, tipo="ampliacao", descricao="Transporte gratuito para as escolas da rede pública",
                                sessao=sessao)
    dia = timezone.localtime(sessao.inicio, festival_fuso(festival)) - timedelta(days=7)
    d = {"titulo": "Oficina de dança para alunos da rede pública", "data": dia.strftime("%d/%m/%Y"), "hora": "14:00",
         "local": "Sede da Expressar", "publico_alvo": "Alunos e professores da rede pública", "vagas": "40",
         "entidade": str(escola.pk)}
    valores, _ = ac.validar(d, festival.fuso_horario)
    acao = ac.salvar(festival, d, valores, ana)
    nomes = ["Beatriz Lima", "Caio Nunes", "Davi Rocha", "Elisa Prado", "Fábio Souza", "Gabi Torres", "Hugo Alves", "Iara Melo"]
    for nome in nomes:
        ac.inscrever(acao, nome, normalizar(nome.split()[0]) + "@exemplo.test", "EE Monsenhor Messias (fictícia)")
    ac.importar_csv(acao, Arquivo("lista.csv", "Joana Dias;;EE Monsenhor Messias (fictícia)\nLucas Reis;;\n".encode()))
    ac.marcar_presenca(acao, list(acao.inscricoes.values_list("pk", flat=True)[:6]), timezone.now())


def festival_fuso(festival):
    from zoneinfo import ZoneInfo

    return ZoneInfo(festival.fuso_horario)


def reembolsos_demo(mostra, ana):
    """Fila de reembolsos (HU-063, HU-082): um pedido fora do prazo em análise e um cartão para fazer no banco."""
    from eventos.models import Sessao
    from financeiro import reembolsos as rb
    from ingressos.models import TipoIngresso

    sessao = Sessao.objects.filter(evento_local__evento=mostra).order_by("inicio").first()
    tipo = TipoIngresso.objects.filter(evento=mostra).first()
    inteira = tipo.tipos_entrada.get(eh_meia_entrada=False)
    meia = tipo.tipos_entrada.filter(eh_meia_entrada=True).first()
    paula = Usuario.objects.create_user("paula@exemplo.test", SENHA, nome="Paula Reis", cpf="11144477735",
                                        email_confirmado_em=timezone.now())
    igor = Usuario.objects.create_user("igor@exemplo.test", SENHA, nome="Igor Matos", cpf="39053344705",
                                       email_confirmado_em=timezone.now())
    pedido = _pedido_pago(48190, paula, sessao, tipo, [("Paula Reis", inteira)], "pix", 1, 12)
    rb.solicitar(pedido, [pedido.itens.get().pk], paula, "Viagem de trabalho na data da sessão", timezone.now())
    pedido = _pedido_pago(48155, igor, sessao, tipo, [("Igor Matos", inteira), ("Lia Matos", meia)], "cartao", 3, 2)
    rb.solicitar(pedido, [i.pk for i in pedido.itens.all()], igor, "Desistência (arrependimento)", timezone.now())


def bilheteria_demo(mostra, caio):
    """Duas vendas na porta (HU-085), registradas pelo Caio na primeira sessão da Mostra."""
    from bilheteria import servicos as bs
    from eventos.models import Sessao

    sessao = Sessao.objects.filter(evento_local__evento=mostra).order_by("inicio").first()
    linhas = bs.opcoes(sessao)
    inteira = next(linha for linha in linhas if not linha["entrada"].eh_meia_entrada)
    for qtd, meio in [("2", "dinheiro"), ("1", "pix_pos")]:
        bs.vender(sessao, bs.ler({inteira["campo"]: qtd, "meio": meio}, linhas), caio)


def financeiro_demo(mostra, ana):
    """Um chargeback aberto (HU-084) e uma conferência com divergências (HU-083), só nos dados fictícios."""
    from decimal import Decimal

    from eventos.models import Sessao
    from financeiro import chargebacks as cb
    from financeiro.models import Conciliacao, Divergencia
    from ingressos.models import TipoIngresso
    from pedidos.models import Pedido

    sessao = Sessao.objects.filter(evento_local__evento=mostra).order_by("inicio").last()
    tipo = TipoIngresso.objects.filter(evento=mostra).first()
    inteira = tipo.tipos_entrada.get(eh_meia_entrada=False)
    davi = Usuario.objects.create_user("davi@exemplo.test", SENHA, nome="Davi Prado", cpf="74682489070",
                                       email_confirmado_em=timezone.now())
    pedido = _pedido_pago(48230, davi, sessao, tipo, [("Davi Prado", inteira), ("Rita Prado", inteira)], "cartao", 1, 9)
    dados, _ = cb.ler({"valor": "100,00", "avisado_em": timezone.localdate().strftime("%d/%m/%Y"),
                    "motivo": "Código 4837 do banco: portador não reconhece a compra"}, pedido)
    cb.registrar(pedido, dados, ana, timezone.now())
    # Outro pedido no cartão, pago, para a tela de registrar chargeback.
    _pedido_pago(48231, davi, sessao, tipo, [("Davi Prado", inteira)], "cartao", 1, 4)
    hoje = timezone.localdate()
    conc = Conciliacao.objects.create(de=hoje - timedelta(days=7), ate=hoje - timedelta(days=1), executada_por=ana,
                                      conferidas=3, recebidos=2, novas=2)
    paula = Pedido.objects.get(numero=48190)
    cobranca = paula.cobrancas.get()
    Divergencia.objects.create(conciliacao=conc, tipo=Divergencia.Tipo.VALOR, cobranca=cobranca, pedido=paula,
                               identificador=cobranca.id_externo, valor_sistema=cobranca.valor_cobrado,
                               valor_banco=cobranca.valor_cobrado - Decimal("5"), detalhe="Diferença de R$ 5,00")
    Divergencia.objects.create(conciliacao=conc, tipo=Divergencia.Tipo.SEM_PEDIDO, identificador="E00000000202612181030DEMO01",
                               valor_banco=Decimal("35"), detalhe="Pix sem txid (QR estático ou transferência)")

"""Estado inicial de uma sessão da rodada de validação com pessoas (docs/planejamento/validacao-com-pessoas.md).

Uso, em desenvolvimento (DEBUG=True), entre uma sessão e outra:

    python manage.py preparar_validacao --sessao administrador --recriar --participante P3 --saida /tmp/validacao

Parte dos dados fictícios (`dados_demo`) e ajusta o que as tarefas pedem:
- Festival publicado, com o Kit Expressar e as vendas de kits e de ingressos abertas, e dois pedidos pagos (FI1).
- Bruno e Eva na Portaria só da Mostra; Caio na Portaria e na Bilheteria só da Mostra (AD2, AD4, BI1).
- Sessão do Administrador: sem a Marina, que é a tarefa AD1.
- Sessão do Produtor: venda de ingressos do Festival fechada, para o kit com desconto a definir (PR3), e o Kit
  Expressar já vendido, para só o nome mudar (PR7).
- Sessão da Portaria: três ingressos na 1ª sessão da Mostra (válido, meia e já usado) e um para buscar pelo nome,
  com os QR em `cartoes-portaria.html` na pasta de saída, para imprimir (PO1, PO2, PO3).
- Participante: código (P1, P2…), e-mail e CPF fictícios para o cadastro do comprador, sem dado real.

`--recriar` apaga TODO o banco antes. Pagamento e e-mail são simulados: o link de confirmação de e-mail sai no
terminal do servidor. Não roda em produção nem na homologação.
"""
import html
import io
import random
from datetime import timedelta
from pathlib import Path

import segno
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test import override_settings
from django.utils import timezone

from contas.equipe import sincronizar_portaria
from contas.models import AcessoEspetaculo, MembroEquipe, Perfil, Usuario
from eventos import publicacao
from eventos.models import Evento, JanelaVenda, Sessao
from ingressos.models import TipoIngresso
from kits import servicos as kits

from .base_homologacao import _ok
from .dados_demo import SENHA, _pedido_pago

SESSOES = ["administrador", "produtor", "financeiro", "comprador", "portaria"]
ENTRAR = {"administrador": "ana@expressar.test", "produtor": "paulo@expressar.test", "financeiro": "marina@expressar.test",
          "comprador": "(cadastro novo, com o e-mail abaixo)", "portaria": "bruno@expressar.test · bilheteria: caio@expressar.test"}


def cpf_ficticio(semente):
    """CPF com dígitos verificadores válidos, gerado da semente (não é de ninguém de propósito, mas é fictício)."""
    gerador = random.Random(semente)
    while True:
        base = [gerador.randint(0, 9) for _ in range(9)]
        if len(set(base)) > 1:
            break
    for n in (10, 11):
        soma = sum(d * p for d, p in zip(base, range(n, 1, -1), strict=False))
        base.append((soma * 10 % 11) % 10)
    return "".join(map(str, base))


def participante(codigo):
    codigo = codigo.strip().upper()
    if not codigo.startswith("P") or not codigo[1:].isdigit():
        raise CommandError("Use o código do participante no formato P1, P2…")
    cpf = cpf_ficticio(f"validacao-{codigo}")
    return {"codigo": codigo, "email": f"{codigo.lower()}@validacao.test",
            "cpf": f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"}


class Command(BaseCommand):
    help = "Prepara o banco para uma sessão da validação com pessoas (dados fictícios, só em desenvolvimento)."

    def add_arguments(self, parser):
        parser.add_argument("--sessao", required=True, choices=SESSOES, help="Perfil de quem participa desta sessão")
        parser.add_argument("--recriar", action="store_true", help="Apaga TODO o banco antes (entre uma sessão e outra)")
        parser.add_argument("--participante", default="P1", help="Código do participante (P1, P2…)")
        parser.add_argument("--saida", default="", help="Pasta para os cartões com QR da sessão da Portaria")

    def handle(self, *args, **o):
        if not settings.DEBUG:
            raise CommandError("Só em desenvolvimento (DEBUG=True): a rodada usa pagamento e e-mail simulados.")
        if o["sessao"] == "portaria" and not o["saida"]:
            raise CommandError("A sessão da Portaria imprime os QR: informe --saida <pasta>.")
        p = participante(o["participante"])
        if o["recriar"]:
            recriar_banco()
        elif Evento.objects.exists():
            raise CommandError("O banco já tem dados. Use --recriar para apagar tudo e começar de novo.")
        # Os e-mails da montagem (avisos dos dados fictícios) não interessam a quem conduz a sessão.
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            call_command("dados_demo", stdout=io.StringIO())
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"), transaction.atomic():
            ana = Usuario.objects.get(email="ana@expressar.test")
            festival = Evento.objects.get(nome__startswith="Festival Expressar 2026")
            mostra = Evento.objects.get(nome__startswith="Mostra de Dança")
            publicar_festival(festival, ana)
            equipe_so_na_mostra(festival, mostra, ana)
            if o["sessao"] == "administrador":
                sem_marina()
            if o["sessao"] == "produtor":
                # PR3: o desconto "a definir" só cabe enquanto a venda de ingressos do evento não abriu.
                JanelaVenda.objects.filter(evento=festival, tipo=JanelaVenda.Tipo.INGRESSOS).update(
                    estado_manual=JanelaVenda.Manual.FECHADA)
                # PR7: o Kit Expressar já vendido (emitido sem cobrança para a Maria), para só o nome mudar.
                kit = festival.kits.get(nome="Kit Expressar")
                kits.emitir_sem_cobranca(kit, Usuario.objects.get(email="maria@exemplo.test"), ana, timezone.now())
            cartoes = ingressos_da_portaria(mostra) if o["sessao"] == "portaria" else []
        if cartoes:
            destino = Path(o["saida"])
            destino.mkdir(parents=True, exist_ok=True)
            (destino / "cartoes-portaria.html").write_text(pagina_cartoes(cartoes), encoding="utf-8")
        self.relatorio(o["sessao"], p, cartoes, o["saida"])

    def relatorio(self, sessao, p, cartoes, saida):
        out = self.stdout.write
        out(self.style.SUCCESS(f"Sessão de {sessao} pronta para {p['codigo']} (dados fictícios)."))
        out(f"  Entrar com: {ENTRAR[sessao]} · senha {SENHA}")
        if sessao == "comprador":
            out(f"  Para o cadastro: e-mail {p['email']} · CPF {p['cpf']} (fictícios)")
            out("  O link de confirmação do e-mail aparece no terminal do servidor.")
        if cartoes:
            out(f"  Cartões para imprimir: {Path(saida) / 'cartoes-portaria.html'}")
            for c in cartoes:
                out(f"    {c['rotulo']}: {c['nome']} · código {c['codigo']}")


def recriar_banco():
    """Apaga o schema inteiro e roda as migrações de novo: volta também o que elas criam (categoria, modelos, Rouanet)."""
    from django.db import connection

    # Só o schema deste sistema: num Supabase compartilhado, o public e os outros schemas são de outros sistemas.
    schema = settings.DB_SCHEMA
    with connection.cursor() as c:
        c.execute(f'DROP SCHEMA "{schema}" CASCADE; CREATE SCHEMA "{schema}"')
        if schema == "public":
            c.execute("CREATE EXTENSION IF NOT EXISTS unaccent")
    call_command("migrate", verbosity=0)


def sem_marina():
    """A Marina é a tarefa AD1: some da base, com os acessos e a equipe da portaria."""
    from portaria.models import AcessoPortaria

    marina = Usuario.objects.get(email="marina@expressar.test")
    AcessoPortaria.objects.filter(usuario=marina).delete()
    AcessoEspetaculo.objects.filter(membro__usuario=marina).delete()
    MembroEquipe.objects.filter(usuario=marina).delete()
    marina.delete()


def publicar_festival(festival, ana):
    """Festival publicado, com o Kit Expressar à venda e a venda de ingressos aberta (CO1, CO2, FI1)."""
    agora = timezone.now()
    f = kits.formulario_do_post({"nome": "Kit Expressar", "prefixo": "EXPR", "preco": "250,00", "quantidade": "40",
                                 "descricao": "5 ingressos gratuitos e 10 com 20% de desconto (valores fictícios)",
                                 "uso": "sem_prazo", "n_itens": "2", "usos-0": "5", "tipo-0": "percentual", "valor-0": "100",
                                 "usos-1": "10", "tipo-1": "percentual", "valor-1": "20"})
    valido, erros = kits.validar(festival, f, agora)
    _ok(erros, "kit")
    kits.salvar(festival, valido, ana)
    _ok([i.falta or i.texto for i in publicacao.publicar(festival, ana, agora)], "publicação do Festival")
    for tipo in (JanelaVenda.Tipo.KITS, JanelaVenda.Tipo.INGRESSOS):
        JanelaVenda.objects.update_or_create(evento=festival, tipo=tipo, defaults={"estado_manual": JanelaVenda.Manual.ABERTA})
    sessao = Sessao.objects.filter(evento_local__evento=festival).order_by("inicio").first()
    tipo = TipoIngresso.objects.filter(evento=festival, visivel=True).first()
    inteira = tipo.tipos_entrada.get(eh_meia_entrada=False)
    meia = tipo.tipos_entrada.filter(eh_meia_entrada=True).first()
    maria = Usuario.objects.get(email="maria@exemplo.test")
    _pedido_pago(48301, maria, sessao, tipo, [("Maria Souza", inteira), ("Ana Clara Souza", meia)], "pix", 1, 3)
    _pedido_pago(48302, maria, sessao, tipo, [("Jorge Souza", inteira)], "cartao", 1, 1)


def equipe_so_na_mostra(festival, mostra, ana):
    """Bruno e Eva na Portaria da Mostra; Caio na Portaria e na Bilheteria da Mostra (como o roteiro descreve)."""
    caio = MembroEquipe.objects.get(usuario__email="caio@expressar.test")
    caio.perfis = [Perfil.PORTARIA, Perfil.BILHETERIA]
    caio.save(update_fields=["perfis"])
    for email in ("bruno@expressar.test", "eva@expressar.test", "caio@expressar.test"):
        membro = MembroEquipe.objects.get(usuario__email=email)
        AcessoEspetaculo.objects.filter(membro=membro, evento=festival).delete()
        for perfil in [Perfil(x) for x in membro.perfis if Perfil(x) in (Perfil.PORTARIA, Perfil.BILHETERIA)]:
            AcessoEspetaculo.objects.get_or_create(membro=membro, evento=mostra, perfil=perfil)
        sincronizar_portaria(membro, ana)


def ingressos_da_portaria(mostra):
    """Válido, meia e já usado na 1ª sessão da Mostra, mais um para buscar pelo nome (PO1, PO2)."""
    from pedidos.models import Ingresso
    from portaria import checkin
    from portaria.models import Entrada, Origem

    sessao = Sessao.objects.filter(evento_local__evento=mostra).order_by("inicio").first()
    tipo = TipoIngresso.objects.filter(evento=mostra).first()
    inteira = tipo.tipos_entrada.get(eh_meia_entrada=False)
    meia = tipo.tipos_entrada.filter(eh_meia_entrada=True).first()
    joana = Usuario.objects.create_user("joana@exemplo.test", SENHA, nome="Joana Teixeira", cpf=cpf_ficticio("joana"),
                                        email_confirmado_em=timezone.now())
    pedido = _pedido_pago(48401, joana, sessao, tipo, [("Joana Teixeira", inteira), ("Pedro Teixeira", meia),
                                                       ("Luísa Teixeira", inteira), ("Helena Prates", inteira)], "pix", 1, 5)
    ingressos = {i.participante_nome: i for i in Ingresso.objects.filter(item__pedido=pedido)}
    bruno = Usuario.objects.get(email="bruno@expressar.test")
    leitor = checkin.leitor_do_aparelho(mostra, "preparacao-da-validacao")
    usado = ingressos["Luísa Teixeira"]
    checkin.ler(sessao, leitor, bruno, usado, Origem.QR, chave=None)
    Entrada.objects.filter(ingresso=usado).update(registrada_em=timezone.now() - timedelta(minutes=12))
    return [{"rotulo": rotulo, "nome": nome, "codigo": ingressos[nome].codigo_curto, "qr": ingressos[nome].qr_token,
             "imprimir": imprimir}
            for rotulo, nome, imprimir in [("Cartão A", "Joana Teixeira", True), ("Cartão B", "Pedro Teixeira", True),
                                           ("Cartão C", "Luísa Teixeira", True),
                                           ("Sem celular (PO2)", "Helena Prates", False)]]


def pagina_cartoes(cartoes):
    """Folha A4 com os QR das tarefas PO1 e PO3. O facilitador sabe qual é qual; o participante não."""
    blocos = []
    for c in cartoes:
        if not c["imprimir"]:
            continue
        svg = segno.make(c["qr"], error="q").svg_inline(scale=6, border=2, title=f"QR {c['rotulo']}")
        blocos.append(f"<section class=cartao><h2>{html.escape(c['rotulo'])}</h2>{svg}"
                      f"<p>Código para digitar: <strong>{html.escape(c['codigo'])}</strong></p></section>")
    gabarito = "".join(f"<li>{html.escape(c['rotulo'])}: {html.escape(c['nome'])}</li>" for c in cartoes)
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Cartões da Portaria · validação</title>
<style>body{{font-family:system-ui,sans-serif;margin:24px}}.cartoes{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.cartao{{border:1px dashed #7d8ba5;border-radius:12px;padding:16px;text-align:center;break-inside:avoid}}
.gabarito{{break-before:page}}h1{{font-size:20px}}h2{{font-size:18px;margin:0 0 8px}}</style>
<h1>Ingressos fictícios da 1ª sessão da Mostra · recorte e entregue um por vez</h1>
<div class=cartoes>{"".join(blocos)}</div>
<section class=gabarito><h2>Só para o facilitador</h2><p>A: válido (inteira) · B: meia-entrada · C: já utilizado há 12 min.
Para PO2, peça para buscar pelo nome do último. Dados fictícios.</p><ul>{gabarito}</ul></section></html>"""

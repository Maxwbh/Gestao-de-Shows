"""Adicionar ao calendário (HU-045) e ingresso na carteira digital (HU-064)."""
import base64
import hashlib
import io
import json
import re
import zipfile
from datetime import UTC, datetime, timedelta

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import pkcs7
from cryptography.x509.oid import NameOID
from django.db import connection
from django.urls import reverse

from configuracoes.models import CarteiraDigital
from contas.models import Perfil
from pedidos import agenda
from privacidade.models import RegistroAuditoria
from tests.test_compra_para_varias_pessoas import CincoPessoas
from tests.test_eventos import membro


def chave_e_certificado(nome="Pass Type ID: pass.br.exemplo.ingressos", dias=365):
    chave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    sujeito = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, nome)])
    agora = datetime.now(UTC)
    cert = (x509.CertificateBuilder().subject_name(sujeito).issuer_name(sujeito).public_key(chave.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(agora - timedelta(days=1))
            .not_valid_after(agora + timedelta(days=dias)).sign(chave, hashes.SHA256()))
    pem_chave = chave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                    serialization.NoEncryption()).decode()
    return chave, pem_chave, cert.public_bytes(serialization.Encoding.PEM).decode()


def b64(texto):
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


class Agenda(CincoPessoas):
    def test_email_do_ingresso_traz_o_ics_e_os_links(self):
        self.pagar()
        m = self.email_de("maria@email.com.br")
        # Agenda só pelo .ics anexo: os links do Google e do Outlook levavam o link pessoal do ingresso.
        self.assertIn("abra o arquivo agenda.ics anexo", m.body)
        self.assertNotIn("calendar.google.com", m.body)
        self.assertNotIn("Carteira", m.body)  # sem credenciais, sem botão
        nomes = [a[0] for a in m.attachments]
        self.assertEqual(nomes, [f"ingresso-{self.ings[1].codigo_curto}.pdf", "agenda.ics"])
        ics = m.attachments[1][1]
        self.assertTrue(ics.startswith("BEGIN:VCALENDAR\r\n"))
        self.assertIn(f"UID:sessao-{self.sessao.pk}@", ics)
        self.assertIn(f"DTSTART:{self.sessao.inicio.astimezone(UTC).strftime('%Y%m%dT%H%M%SZ')}", ics)
        self.assertIn(f"DTEND:{agenda.fim(self.sessao).astimezone(UTC).strftime('%Y%m%dT%H%M%SZ')}", ics)
        self.assertEqual(ics.count("BEGIN:VALARM"), 2)
        self.assertIn("TRIGGER:-P1D", ics)
        self.assertIn("TRIGGER:-PT2H", ics)
        desdobrado = ics.replace("\r\n ", "")
        # O convite não leva o link pessoal nem o código (a agenda pode ser compartilhada): só a página do evento.
        self.assertNotIn("/ingresso/", desdobrado)
        self.assertNotIn(self.ings[1].codigo_curto, desdobrado)
        self.assertIn("Página do evento:", desdobrado)
        self.assertNotIn(self.ings[1].qr_token, desdobrado)  # o convite não é o ingresso
        self.assertNotIn(self.joao.cpf, desdobrado)
        self.assertTrue(all(len(linha.encode()) <= 75 for linha in ics.split("\r\n")))

    def test_ics_publico_da_sessao_e_botoes_nas_telas(self):
        r = self.client.get(reverse("pedidos:agenda_sessao", args=[self.sessao.pk]))
        self.assertEqual(r["Content-Type"], "text/calendar; charset=utf-8")
        corpo = r.content.decode()
        self.assertIn("METHOD:PUBLISH", corpo)
        self.assertNotIn("Seu ingresso", corpo.replace("\r\n ", ""))
        self.assertContains(self.client.get(reverse("pagina_evento", args=[self.e.slug])), "Adicionar à agenda:")
        self.pagar()
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Google Agenda", count=1)  # uma vez por sessão
        self.assertContains(tela, reverse("pedidos:agenda_sessao", args=[self.sessao.pk]))
        self.assertContains(self.client.get(reverse("pedidos:ingresso", args=[self.ings[0].codigo_curto])), "Outlook")

    def test_sessao_sem_termino_usa_2_horas(self):
        self.assertEqual(agenda.fim(self.sessao) - self.sessao.inicio, timedelta(hours=2) if not self.sessao.termino
                         else self.sessao.termino - self.sessao.inicio)


class Carteira(CincoPessoas):
    def setUp(self):
        super().setUp()
        self.chave_google, pem_google, _ = chave_e_certificado()
        self.chave_apple, pem_apple, self.cert_apple = chave_e_certificado()
        _, _, self.wwdr = chave_e_certificado("Apple Worldwide Developer Relations")
        CarteiraDigital.objects.create(
            pk=1, google_emissor_id="3388000000012345678", google_conta_servico="carteira@projeto.iam.gserviceaccount.com",
            google_chave_privada=pem_google, apple_pass_type_id="pass.br.exemplo.ingressos", apple_team_id="ABCDE12345",
            apple_certificado=self.cert_apple, apple_chave_privada=pem_apple, apple_wwdr=self.wwdr)
        self.pagar()
        self.maria = self.ings[1]

    def test_google_jwt_assinado_com_o_mesmo_qr(self):
        corpo = self.email_de("maria@email.com.br").body
        link = re.search(r"Adicionar à Carteira do Google: (https://pay\.google\.com/gp/v/save/\S+)", corpo).group(1)
        cabecalho, carga, assinatura = link.rsplit("/", 1)[1].split(".")
        self.chave_google.public_key().verify(b64(assinatura), f"{cabecalho}.{carga}".encode(), padding.PKCS1v15(), hashes.SHA256())
        dados = json.loads(b64(carga))
        self.assertEqual((dados["iss"], dados["aud"], dados["typ"]), ("carteira@projeto.iam.gserviceaccount.com", "google", "savetowallet"))
        obj = dados["payload"]["eventTicketObjects"][0]
        self.assertEqual(obj["barcode"], {"type": "QR_CODE", "value": self.maria.qr_token, "alternateText": self.maria.codigo_curto})
        self.assertEqual(obj["ticketHolderName"], "maria")
        classe = dados["payload"]["eventTicketClasses"][0]
        self.assertEqual(obj["classId"], classe["id"])
        self.assertEqual(classe["eventName"]["defaultValue"]["value"], self.e.nome)
        self.assertNotIn(self.joao.cpf, json.dumps(dados))
        self.assertIn("Adicionar à Apple Wallet: http://", corpo)

    def test_apple_pkpass_assinado(self):
        corpo = self.email_de("maria@email.com.br").body
        caminho = re.search(r"Adicionar à Apple Wallet: http://\S+?(/ingresso/\S+)", corpo).group(1)
        self.client.logout()
        r = self.client.get(caminho)  # pelo link do e-mail, sem conta
        self.assertEqual(r["Content-Type"], "application/vnd.apple.pkpass")
        z = zipfile.ZipFile(io.BytesIO(r.content))
        self.assertEqual(set(z.namelist()), {"pass.json", "icon.png", "icon@2x.png", "logo.png", "logo@2x.png", "manifest.json",
                                             "signature"})
        manifesto = z.read("manifest.json")
        for nome, sha1 in json.loads(manifesto).items():
            self.assertEqual(hashlib.sha1(z.read(nome)).hexdigest(), sha1)  # noqa: S324
        certs = pkcs7.load_der_pkcs7_certificates(z.read("signature"))
        self.assertEqual({c.public_bytes(serialization.Encoding.PEM).decode() for c in certs}, {self.cert_apple, self.wwdr})
        passe = json.loads(z.read("pass.json"))
        self.assertEqual(passe["barcodes"][0]["message"], self.maria.qr_token)
        self.assertEqual((passe["serialNumber"], passe["passTypeIdentifier"], passe["teamIdentifier"]),
                         (self.maria.codigo_curto, "pass.br.exemplo.ingressos", "ABCDE12345"))
        self.assertIn("relevantDate", passe)
        self.assertNotIn(self.joao.cpf, json.dumps(passe))

        sem_chave = reverse("pedidos:ingresso_carteira", args=[self.maria.codigo_curto])
        self.assertEqual(self.client.get(sem_chave).status_code, 302)  # pede login

    def test_botoes_nas_telas_e_nada_para_cancelado(self):
        tela = self.client.get(reverse("pedidos:ingresso", args=[self.maria.codigo_curto]))
        self.assertContains(tela, "Adicionar à Carteira do Google")
        self.assertContains(tela, "Adicionar à Apple Wallet")
        self.assertContains(self.client.get(reverse("pedidos:meus_ingressos")), "Adicionar à Apple Wallet", count=5)
        self.maria.situacao = "cancelado"
        self.maria.save(update_fields=["situacao"])
        self.assertNotContains(self.client.get(reverse("pedidos:ingresso", args=[self.maria.codigo_curto])), "Carteira do Google")
        self.assertEqual(self.client.get(reverse("pedidos:ingresso_carteira", args=[self.maria.codigo_curto])).status_code, 404)

    def test_sem_apple_so_o_google(self):
        CarteiraDigital.objects.filter(pk=1).update(apple_wwdr="")
        tela = self.client.get(reverse("pedidos:ingresso", args=[self.maria.codigo_curto]))
        self.assertContains(tela, "Adicionar à Carteira do Google")
        self.assertNotContains(tela, "Apple Wallet")


    def test_certificado_apple_vencido_tira_o_botao_e_avisa(self):
        """Plano de UX, B8: certificado vencido não conta como pronto."""
        _, pem, cert = chave_e_certificado(dias=-1)
        CarteiraDigital.objects.filter(pk=1).update(apple_certificado=cert, apple_chave_privada=pem)
        cfg = CarteiraDigital.objects.get(pk=1)
        self.assertTrue(cfg.apple_vencida)
        self.assertFalse(cfg.apple_pronta)
        self.assertNotContains(self.client.get(reverse("pedidos:ingresso", args=[self.maria.codigo_curto])), "Apple Wallet")
        self.client.force_login(self.adm)
        tela = self.client.get(reverse("configuracoes:carteira"))
        self.assertContains(tela, "Certificado vencido")
        self.assertContains(tela, "Remover")


class ConfigurarCarteira(CincoPessoas):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)
        self.url = reverse("configuracoes:carteira")

    def test_google_salva_cifrado_e_nao_mostra_a_chave(self):
        _, pem, _ = chave_e_certificado()
        r = self.client.post(self.url, {"acao": "google", "google_emissor_id": "abc", "google_json": "{}"})
        self.assertContains(r, "Informe o Issuer ID")
        self.assertContains(r, "Cole o arquivo JSON da conta de serviço inteiro")
        json_conta = json.dumps({"client_email": "carteira@projeto.iam.gserviceaccount.com", "private_key": pem})
        r = self.client.post(self.url, {"acao": "google", "google_emissor_id": "3388 0000", "google_json": json_conta}, follow=True)
        self.assertContains(r, "Carteira do Google configurada.")
        self.assertContains(r, "Emissor 33880000 · carteira@projeto.iam.gserviceaccount.com")
        self.assertNotContains(r, "PRIVATE KEY")
        with connection.cursor() as c:
            c.execute("SELECT google_chave_privada FROM configuracoes_carteiradigital")
            self.assertTrue(c.fetchone()[0].startswith("fernet:"))
        log = RegistroAuditoria.objects.get(acao="carteira.google")
        self.assertNotIn("PRIVATE", json.dumps(log.depois))
        # Em branco mantém a chave guardada.
        self.client.post(self.url, {"acao": "google", "google_emissor_id": "99", "google_json": ""})
        cfg = CarteiraDigital.objects.get()
        self.assertEqual((cfg.google_emissor_id, cfg.google_chave_privada), ("99", pem))

    def test_apple_confere_a_chave_do_certificado_e_remove(self):
        _, pem, cert = chave_e_certificado()
        _, outra, _ = chave_e_certificado()
        _, _, wwdr = chave_e_certificado("WWDR")
        base = {"acao": "apple", "apple_pass_type_id": "pass.br.exemplo.ingressos", "apple_team_id": "abcde12345",
                "apple_certificado": cert, "apple_wwdr": wwdr}
        self.assertContains(self.client.post(self.url, {**base, "apple_chave_privada": outra}), "Esta chave não é a do certificado")
        r = self.client.post(self.url, {**base, "apple_chave_privada": pem}, follow=True)
        self.assertContains(r, "Apple Wallet configurada.")
        self.assertContains(r, "pass.br.exemplo.ingressos · equipe ABCDE12345 · certificado vale até ")
        self.assertTrue(CarteiraDigital.objects.get().apple_pronta)
        self.client.post(self.url, {"acao": "remover-apple"})
        self.assertFalse(CarteiraDigital.objects.get().apple_pronta)

    def test_so_o_administrador(self):
        self.client.force_login(membro("paulo@expressar.test", Perfil.PRODUTOR))
        self.assertEqual(self.client.get(self.url).status_code, 403)

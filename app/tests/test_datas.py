"""Formato único de data e hora: dd/mm/aaaa hh:mm (24 h) em todas as telas."""

import glob
import re
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from django.test import SimpleTestCase
from django.utils import formats, translation

from comum import datas

SP = ZoneInfo("America/Sao_Paulo")


class FormatoUnico(SimpleTestCase):
    def test_exibe_dd_mm_aaaa_hh_mm(self):
        utc = datetime(2026, 3, 13, 23, 5, tzinfo=ZoneInfo("UTC"))
        self.assertEqual(datas.exibir(utc, SP), "13/03/2026 20:05")
        self.assertEqual(datas.exibir_data(utc, "America/Sao_Paulo"), "13/03/2026")
        self.assertEqual(datas.exibir(None), "")

    def test_le_o_formato_brasileiro_e_o_iso(self):
        esperado = datetime(2026, 3, 13, 20, 5, tzinfo=SP)
        for texto in ("13/03/2026 20:05", " 13/03/2026  20:05 ", "2026-03-13T20:05", "2026-03-13 20:05"):
            self.assertEqual(datas.ler_data_hora(texto, SP), esperado, texto)
        for invalido in ("", "03/13/2026 20:05", "13/03/2026 8:05 PM", "13/03/2026", "31/02/2026 10:00"):
            self.assertIsNone(datas.ler_data_hora(invalido, SP), invalido)
        self.assertEqual(datas.ler_data("13/03/2026"), date(2026, 3, 13))
        self.assertEqual(datas.ler_data("2026-03-13"), date(2026, 3, 13))
        self.assertIsNone(datas.ler_data("03/13/2026"))
        self.assertEqual(datas.ler_hora("20:05"), time(20, 5))
        self.assertIsNone(datas.ler_hora("25:00"))

    def test_formato_padrao_do_django_em_pt_br(self):
        with translation.override("pt-br"):
            self.assertEqual(formats.date_format(datetime(2026, 3, 13, 20, 5), "DATETIME_FORMAT"), "13/03/2026 20:05")
            self.assertEqual(formats.date_format(date(2026, 3, 13)), "13/03/2026")

    def test_telas_sem_campo_nativo_nem_outro_formato(self):
        """Campos nativos seguem o idioma do navegador (mm/dd, AM/PM): nenhuma tela os usa."""
        for caminho in glob.glob("**/templates/**/*.html", recursive=True):
            with open(caminho, encoding="utf-8") as f:
                texto = f.read()
            self.assertNotRegex(texto, r'type="(date|time|datetime-local)"', caminho)
            for formato in re.findall(r'\|(?:date|time):"([^"]*)"', texto):
                self.assertIn(formato, ("d/m/Y H:i", "d/m/Y", "H:i"), caminho)

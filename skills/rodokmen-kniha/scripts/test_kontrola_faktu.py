#!/usr/bin/env python3
"""Testy kontroly faktů (kontrola_faktu.py) na vymyšlené rodině. Spuštění: python3 <cesta>/test_kontrola_faktu.py"""

import contextlib
import io
import json
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

SKRIPTY = Path(__file__).resolve().parent
sys.path.insert(0, str(SKRIPTY))

from kontrola_faktu import ChybaVstupu, cislo_slovem, kontrola, koreny, main, nacti_list, vety  # noqa: E402

LIST = """# poznámka k listu
F1 [jisté] Karel Hájek se narodil 4. 2. 1811 ve Lhotě č. 15. Vzal si Apolenu Dvořákovou, když mu bylo 23 let.
F2 [jisté] Zemřel 16. 8. 1869 v Kolíně na „Altersschwäche“, bylo mu 58 let. Bratr Eduard jel v říjnu 1840 z Berouna
za sestrou Evou.
F3 [od rodiny, s výhradou] Z kraje odešlo 12 345 lidí. V zápisu stojí „kovář ve Lhotě čís. 15“, viz F2.
NEVÍME: Kdy se narodila Apolena.
POZOR: Opis má rok 1812.
=== ZDROJE ===
F1: matrika Tábor 1799, snímek 512
"""
FAKTA = nacti_list(LIST)


def co(text, slovnik=frozenset()):
    return {(n.druh, n.co) for n in kontrola(text, FAKTA, set(slovnik))}


class Kontrola(unittest.TestCase):
    def test_spravny_text_i_se_sklonovanim_projde(self):
        self.assertEqual(co("Ze Lhoty přišel Hájkův syn. Karlovi bylo třiadvacet let a Apoleně Dvořákové psal Eduard. S Evou "
                            "a u Evy byl v Berouně.\n\nV Kolíně 16. srpna 1869 zemřel osmapadesátiletý Karel, na svatbě mu bylo "
                            "dvacet tři let, žil v domě Hájkových; zbylo 12\u00a0345 jmen."), set())

    def test_chyba_se_vypise(self):
        for text, nalez in (
                ("Karlovi bylo tehdy 24 let.", ("číslo", "24")),
                ("Karlovi bylo tehdy dvaačtyřicet let.", ("číslo", "dvaačtyřicet")),
                ("Karlovi bylo tehdy dvacet šest let.", ("číslo", "26")),
                ("Zemřel 17. srpna 1869.", ("datum", "17. srpna 1869")),
                ("Zemřel 16. 8. 1870.", ("datum", "16. 8. 1870")),
                ("Eduard jel v září 1840.", ("měsíc", "září 1840")),
                ("Zemřel ve středu ráno.", ("den v týdnu", "středu")),
                ("Bylo to v zimě.", ("roční doba", "zimě")),
                ("Vrátil se na jaře.", ("roční doba", "jaře")),
                ("Zemřel v Písku.", ("jméno nebo místo", "Písku")),
                ("Žil v Berouně-Zavadilce.", ("jméno nebo místo", "Zavadilce")),
                ("Růžena psala z domova.", ("jméno nebo místo", "Růžena")),
                ("V zápisu stojí „tesař ve Lhotě“.", ("citace", "tesař ve Lhotě")),
                ('V zápisu stojí "tesař ve Lhotě".', ("citace", "tesař ve Lhotě")),
                ("V zápisu stojí „kov“.", ("citace", "kov")),
                ("Karel byl čtyřicítky blízko.", ("číslo", "čtyřicítky")),
                ("Karel měl patero dětí.", ("číslo", "patero")),
                ("Ve Lhotě č. 12 bydlel Patera.", ("jméno nebo místo", "Patera")),
                ("Karel ovdověl třikrát.", ("číslo", "třikrát")),
                ("Karel zaplatil půltřetí zlaté.", ("číslo", "půltřetí")),
                ("Karel měl 23,5 korce.", ("číslo", "23,5")),
                ("Karel měl 23.456 zlatých.", ("číslo", "23.456")),
                ("Karel zemřel 15.srpna 1869.", ("datum", "15.srpna 1869"))):
            with self.subTest(text=text):
                self.assertIn(nalez, co(text))

    def test_cislovka_ktera_obsahuje_znamou_neni_znama(self):
        """V listu je 12, 20 a 1800: „dvanáctset“ je 1200 a „dvacetpět“ 25, „osmnáct set“ je 1800."""
        fakta = nacti_list("F1 [jisté] Karel měl 12 korců, 20 kop a 1800 zlatých, ovdověl dvakrát.\n")

        def nalezena(text):
            return [n.co for n in kontrola(text, fakta)]
        self.assertEqual(nalezena("Karel měl dvanáctset zlatých."), ["dvanáctset"])
        self.assertEqual(nalezena("Karel měl dvacetpět kop."), ["dvacetpět"])
        self.assertEqual(nalezena("Karel měl osmnáct set zlatých, osmnáctset zlatých, 1 800 zlatých, 1.800 zlatých."), [])
        self.assertEqual(nalezena("Karel ovdověl dvakrát a měl dvanáct korců."), [])

    def test_vsechny_druhy_uvozovek(self):
        for uvozovky in ("„{}“", "„{}”", '„{}"', "“{}”", "»{}«", "«{}»", "‚{}‘", "‚{}’", ',,{}"', ",,{}“", ",,{}''", '"{}"'):
            with self.subTest(uvozovky=uvozovky):
                self.assertEqual(co(f"V zápisu stojí {uvozovky.format('tesař ve Lhotě')}."), {("citace", "tesař ve Lhotě")})
                self.assertEqual(co(f"V zápisu stojí {uvozovky.format('kovář ve Lhotě')}."), set())
        for text in ("V zápisu stojí „kovář.", "V zápisu stojí kovář“.", "V zápisu stojí »kovář.", 'V zápisu stojí "kovář.'):
            with self.subTest(text=text):
                self.assertEqual(co(text), {("citace", "uvozovky nemají pár, citaci nejde porovnat")})

    def test_rozlozena_diakritika_v_textu_i_v_listu(self):
        """Text z macOS může mít háčky jako samostatné znaky (NFD): porovnává se složený tvar."""
        def nfd(s):
            return unicodedata.normalize("NFD", s)
        self.assertEqual(co(nfd("Ze Lhoty přišel Hájkův syn, v říjnu 1840 psal z Berouna.")), set())
        self.assertEqual(co(nfd("Růžena psala z domova.")), {("jméno nebo místo", "Růžena")})
        self.assertEqual({(n.druh, n.co) for n in kontrola("Karel Hájek žil ve Lhotě a psal do Říčan.", nacti_list(nfd(LIST)))},
                         {("jméno nebo místo", "Říčan")})
        slovnik = {"Lhoty", "Lhotě", "Karel"}
        self.assertEqual(co(nfd("Karel žil ve Lhotě."), slovnik), set())

    def test_zdroje_jistota_a_oznaceni_faktu_nejsou_fakta(self):
        self.assertEqual(co("Karel jel do Tábora a měl 512 zlatých."), {("jméno nebo místo", "Tábora"), ("číslo", "512")})
        self.assertIn(("číslo", "3"), co("Karel měl 3 bratry."))                     # označení „F3“ není číslo 3

    def test_nalez_nese_vetu_a_odstavec(self):
        nalez, = kontrola("# Karel Hájek\nKarel žil\nve Lhotě. Odešel do Písku a zůstal tam.", FAKTA)
        self.assertEqual((nalez.odstavec, nalez.veta), (2, "Odešel do Písku a zůstal tam."))

    def test_zalomeny_odstavec_nerozdeli_datum_ani_citaci(self):
        self.assertEqual(co("Karel zemřel 16.\nsrpna 1869. V zápisu stojí „kovář ve Lhotě\nčís. 15“."), set())
        self.assertIn(("citace", "tesař ve Lhotě"), co("V zápisu stojí „tesař\nve Lhotě“."))

    def test_slovnik_zna_bezna_slova_a_hlasi_neznamy_tvar_jmena(self):
        self.assertEqual(co("Podkrovím táhlo."), {("jméno nebo místo", "Podkrovím")})
        self.assertEqual(co("Podkrovím táhlo.", {"podkrovím"}), set())
        slovnik = {"Lhoty", "Lhotě", "Karel"}
        self.assertEqual(co("Karel je ze Lhoty, Karlova sestra a Eduardův syn také.", slovnik), set())
        self.assertEqual(co("Karel je ze Lhoti.", slovnik), {("tvar jména", "Lhoti")})

    def test_koreny_jmen(self):
        for a, b in (("Karla", "Karel"), ("Olze", "Olga"), ("Evy", "Eva"), ("Vsi", "Ves"), ("Dvora", "Dvůr"), ("Praze", "Praha"),
                     ("Němcová", "Němec")):
            with self.subTest(a=a):
                self.assertTrue(koreny(a) & koreny(b))
        self.assertFalse(koreny("Marie") & koreny("Martin"))

    def test_cislo_slovem(self):
        for slovo, hodnota in (("sedmnáctiletý", 17), ("dvaatřiceti", 32), ("jedenačtyřicet", 41), ("osmdesát", 80), ("třemi", 3),
                               ("pátého", 5), ("dvanáctset", 1200), ("osmnáctset", 1800), ("dvacetpět", 25), ("padesátšest", 56),
                               ("třicetjedna", 31), ("dvakrát", 2), ("desetkrát", 10), ("čtyřicítku", 40), ("padesátce", 50),
                               ("patnáctku", 15), ("patero", 5), ("čtvero", 4), ("troje", 3), ("dvojčata", 2), ("půldruhého", 1.5),
                               ("půltřetí", 2.5), ("dvacátého", 20), ("osmnáctým", 18),
                               ("léta", None), ("sedlák", None), ("dvůr", None), ("několikrát", None), ("tolikrát", None),
                               ("páter", None), ("trojice", None), ("dvacetník", None), ("desátek", None)):
            with self.subTest(slovo=slovo):
                self.assertEqual(cislo_slovem(slovo), hodnota)

    def test_tecka_za_dnem_a_zkratkou_vetu_nekonci(self):
        self.assertEqual(vety("Zemřel 16. 8. 1869 v domě č. 15. Bylo mu 58 let. Ing. Hájek přijel."),
                         ["Zemřel 16. 8. 1869 v domě č. 15.", "Bylo mu 58 let.", "Ing. Hájek přijel."])


class List(unittest.TestCase):
    def test_fakty_na_vic_radcich_oddily_a_bez_zdroju(self):
        self.assertEqual(len(FAKTA), 5)
        self.assertTrue(FAKTA[1].endswith("za sestrou Evou."))
        self.assertNotIn("512", " ".join(FAKTA))

    def test_radek_zdroje_bez_rovnitek_zdroje_taky_oddeli(self):
        for radek in ("=== ZDROJE ===", "===ZDROJE===", "ZDROJE", "ZDROJE:", "# ZDROJE"):
            with self.subTest(radek=radek):
                self.assertEqual(nacti_list(f"F1 [jisté] Karel žil ve Lhotě.\n{radek}\nF1: matrika Tábor\n"), ["Karel žil ve Lhotě."])

    def test_spatny_tvar_listu(self):
        for text, hlaska in (("F1 [jisté] Věta.\nF2 bez jistoty\n", "řádek 2: „F2 bez jistoty“ nemá tvar"),
                             ("Úvod bez označení\n", "řádek 1: list má začínat faktem"), ("NEVÍME: Kdy.\n", "neobsahuje žádný fakt")):
            with self.subTest(text=text), self.assertRaisesRegex(ChybaVstupu, hlaska):
                nacti_list(text)


class PrikazovaRadka(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.fakta = self.soubor("fakta.txt", LIST)

    def tearDown(self):
        self.tmp.cleanup()

    def soubor(self, jmeno, text):
        (self.d / jmeno).write_text(text, encoding="utf-8")
        return str(self.d / jmeno)

    def spust(self, *argumenty):
        ven, chyby = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(ven), contextlib.redirect_stderr(chyby):
            rc = main(["--fakta", self.fakta, *argumenty])
        return rc, ven.getvalue(), chyby.getvalue()

    def test_navratovy_kod_a_vystup(self):
        rc, ven, _ = self.spust("--text", self.soubor("a.txt", "Karel žil ve Lhotě."))
        self.assertEqual((rc, ven), (0, "Nenašel jsem nic navíc proti listu faktů. Jestli údaje k sobě patří, ověří čtenář.\n"))
        rc, ven, _ = self.spust("--text", self.soubor("b.txt", "Karel žil v Písku."))
        self.assertEqual(rc, 1)
        self.assertIn("odstavec 1 · jméno nebo místo · „Písku“ · Karel žil v Písku.", ven)
        self.assertIn("Míst k ověření: 1", ven)
        rc, ven, _ = self.spust("--text", str(self.d / "b.txt"), "--json")
        self.assertEqual((rc, json.loads(ven)), (1, [{"druh": "jméno nebo místo", "co": "Písku", "odstavec": 1, "veta": "Karel žil v Písku."}]))

    def test_soubory_se_znackou_bom(self):
        """Poznámkový blok Windows ukládá na začátek souboru značku BOM: list ani text kvůli ní neselže."""
        (self.d / "fakta.txt").write_text(LIST.split("\n", 1)[1], encoding="utf-8-sig")
        (self.d / "bom.txt").write_text("Karel žil v Písku.", encoding="utf-8-sig")
        rc, ven, chyby = self.spust("--text", str(self.d / "bom.txt"))
        self.assertEqual((rc, chyby), (1, ""))
        self.assertIn("Míst k ověření: 1", ven)

    def test_chyby_vstupu_maji_kod_2_a_hlasku(self):
        text = self.soubor("a.txt", "Karel žil ve Lhotě.")
        (self.d / "cp1250.txt").write_bytes("Žil ve Lhotě.".encode("cp1250"))
        (self.d / "prazdna").mkdir()
        for argumenty, hlaska in ((("--text", str(self.d / "neni.txt")), "soubor neexistuje"),
                                  (("--text", self.soubor("p.txt", " \n")), "soubor je prázdný"),
                                  (("--text", str(self.d / "cp1250.txt")), "není v kódování UTF-8"),
                                  (("--text", text, "--slovnik", str(self.d / "neni")), "slovník neexistuje"),
                                  (("--text", text, "--slovnik", str(self.d / "prazdna")), "neobsahuje žádný soubor")):
            with self.subTest(hlaska=hlaska):
                rc, ven, chyby = self.spust(*argumenty)
                self.assertEqual((rc, ven), (2, ""))
                self.assertIn(hlaska, chyby)

    def test_slovnik_ze_slozky_bez_kontrolovaneho_textu(self):
        """Kontrolovaný text leží ve složce slovníku: sám sebe nepotvrdí."""
        (self.d / "texty" / "starsi").mkdir(parents=True)
        self.soubor("texty/starsi/k1.md", "Byl ze Lhoty a pod podkrovím bydlel Karel.")
        text = self.soubor("texty/k2.txt", "Podkrovím táhlo. Karel je ze Lhoti.")
        rc, ven, _ = self.spust("--text", text, "--slovnik", str(self.d / "texty"))
        self.assertEqual(rc, 1)
        self.assertIn("tvar jména · „Lhoti“", ven)
        self.assertNotIn("„Podkrovím“", ven)

    def test_prilozeny_priklad_ma_prave_jednu_chybu(self):
        d = SKRIPTY / "priklad-faktu"
        nalezy = kontrola((d / "text-kapitoly.txt").read_text(encoding="utf-8"),
                          nacti_list((d / "list-faktu.txt").read_text(encoding="utf-8")))
        self.assertEqual([(n.druh, n.co, n.veta) for n in nalezy],
                         [("číslo", "osmadvacet", "Bylo mu osmadvacet let, jí dvaadvacet.")])


if __name__ == "__main__":
    unittest.main()

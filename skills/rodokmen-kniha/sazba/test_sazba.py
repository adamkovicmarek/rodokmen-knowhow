#!/usr/bin/env python3
"""Testy sazby: značky rukopisu → volání funkcí šablony (bez Typstu), kontrola znaků a měření hotového PDF (s Typstem).

Spuštění: python3 <cesta>/test_sazba.py   nebo   python3 -m pytest <cesta>/test_sazba.py -q
Jen standardní knihovna (test otočené fotografie navíc Pillow, bez něj se přeskočí). Testy s Typstem se bez něj (nebo bez
pdftotext, pdftocairo, pdffonts) přeskočí; sazba běží v kopii složky sazba/ v dočasném adresáři, do složky skillu nic
nezapisují. Typst mimo PATH: proměnná TYPST.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SAZBA = Path(__file__).resolve().parent
sys.path.insert(0, str(SAZBA))

from md_na_typst import ChybaRukopisu, barvy_rodu, formaty, preved  # noqa: E402
from mereni import (MM, body_cesty, mimo_obrazec, nazev_barvy, okraje_stran, paleta, prvky_strany,  # noqa: E402
                    sazebni_obrazec, strany_svg)
from kontrola_znaku import ChybaEvidence, jednotky, nacti_evidenci, zkontroluj  # noqa: E402

TYPST = os.environ.get("TYPST", "typst")
MA_NASTROJE = all(shutil.which(n) for n in (TYPST, "pdftotext", "pdftocairo", "pdffonts", "pdfinfo"))
RODY = barvy_rodu((SAZBA / "sablona.typ").read_text(encoding="utf-8"))
try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

ODSTAVEC = ("Chalupník byl majitel chalupy s nejvýš dvaceti korci polí, o stupeň níž než sedlák, který držel grunt s polem "
            "a potahem. Oba svědci, chalupník a soused z téže vsi, se místo podpisu podepsali třemi křížky. ")


def rukopis(telo: str, hlavicka: str = "") -> str:
    return f"# Kapitola\n\n{hlavicka}První odstavec kapitoly.\n\n" + telo


PRVNI = 'iniciala(rod, "P", ("rvní", "odstavec", "kapitoly.",), odsad: false)'


def strany(typ: str) -> list:
    """Výstup převodu → [(číslo, sudá, kód strany)]."""
    return [(int(m.group(2)), m.group(1) == "true", m.group(3))
            for m in re.finditer(r'#strana\((true|false), "(\d+)", \{\n(.*?)\n\}\)\n', typ, re.S)]


class PrevodZnacek(unittest.TestCase):
    """md_na_typst.py: každá značka rukopisu dá volání funkce šablony; chyba rukopisu zastaví převod s číslem řádku."""

    def test_kapitola_s_podtitulem_rodem_a_zahlavim(self):
        typ = preved("# Vřesník\n\n*Tři Josefové*\n\nrod: rod-2\nzahlavi: Lelkovi | Část II\nstrana: 61\n\nText.\n", RODY)
        self.assertIn('let rod = BARVY_RODU.at("rod-2")', typ)
        self.assertIn('nadpis_kapitoly(rod, "Vřesník")', typ)
        self.assertIn('podtitul("Tři Josefové")', typ)
        self.assertIn('zahlavi(rod, none, "Lelkovi", "Část II")', typ)
        self.assertEqual([(c, s) for c, s, _ in strany(typ)], [(61, False)])

    def test_predel_je_dalsi_strana_a_suda_strana_ma_paritu(self):
        typ = preved("# K\n\nstrana: 61\n\nText.\n\n---\n\nDalší text.\n", RODY)
        self.assertEqual([(c, s) for c, s, _ in strany(typ)], [(61, False), (62, True)])

    def test_okraje_strany_nezavisle_na_cisle(self):
        typ = preved("# K\n\nstrana: 9\nokraje: suda\n\nText.\n\n---\n\nDalší.\n\n# L\n\nstrana: 88\nokraje: licha\n\nTřetí.\n", RODY)
        self.assertEqual([(c, s) for c, s, _ in strany(typ)], [(9, True), (10, True), (88, False)])
        with self.assertRaisesRegex(ChybaRukopisu, "Řádek 4: .*suda nebo licha"):
            preved("# K\n\nstrana: 9\nokraje: vnitrni\n\nText.\n", RODY)
        # měření bere okraje z převedeného rukopisu: slovo u levého okraje sudé strany 9 nepřetéká
        self.assertEqual(okraje_stran(typ), {1: True, 2: True, 3: False})
        slovo = [(1, 16.5, 100, 30, 104, "Slovo")]
        self.assertEqual(mimo_obrazec(slovo, {1: 9}, okraje_stran(typ)), [])
        self.assertEqual(len(mimo_obrazec(slovo, {1: 9})), 1)

    def test_prvni_odstavec_nese_inicialu_s_kapitalkami(self):
        typ = preved("# K\n\n**Lelkové žili ve Vřesníku** nejpozději od roku 1768.\n\nDruhý odstavec.\n", RODY)
        self.assertIn('iniciala(rod, "L", (', typ)
        self.assertIn('kap_(rod, "elkové")', typ)
        self.assertIn('odstavec("Druhý odstavec.", odsad: true)', typ)

    def test_iniciala_ne(self):
        typ = preved("# K\n\niniciala: ne\n\nPrvní odstavec.\n", RODY)
        self.assertNotIn("iniciala(", typ)
        self.assertIn('odstavec("První odstavec.", odsad: false)', typ)

    def test_odstavec_po_oddilu_neni_odsazeny(self):
        typ = preved(rukopis("## Oddíl\n\nText pod oddílem.\n"), RODY)
        self.assertIn('oddil(rod, "Oddíl")', typ)
        self.assertIn('odstavec("Text pod oddílem.", odsad: false)', typ)

    def test_nezlomitelne_mezery(self):
        typ = preved(rukopis("Bydlel v č. 26 a zemřel 3. ledna 1850 u Hořic.\n"), RODY)
        self.assertIn("v\\u{a0}č.\\u{a0}26", typ)
        self.assertIn("3.\\u{a0}ledna", typ)
        self.assertIn("u\\u{a0}Hořic", typ)

    def test_citat(self):
        typ = preved(rukopis("::: citat\norig: „Pod: Mlad: chalup:“\ncs: *Poddaný, mládenec.*\npramen: Kniha oddaných 1792\n:::\n"), RODY)
        self.assertIn('citat(rod, "„Pod: Mlad: chalup:“", kurziva_(rod, "Poddaný, mládenec."), "Kniha oddaných 1792")', typ)

    def test_citat_bez_originalu_je_chyba(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 5: v bloku „::: citat“ chybí řádek „orig:“"):
            preved(rukopis("::: citat\ncs: Poddaný.\npramen: Kniha\n:::\n"), RODY)

    def test_necitelny_obrazek_nebo_poznamka_je_chyba_ne_zacykleni(self):
        """Řádek „![…“ nebo „[^…“ mimo tvar obrázku či poznámky převod zastaví s číslem řádku (dřív smyčka bez konce)."""
        with tempfile.TemporaryDirectory() as d:
            for telo, hlaska in (("![Dům](/fotky/stary dum.png){sirka=170mm}\n", "Řádek 5: obrázek"),
                                 ("![Dům](dum.png\n", "Řádek 5: obrázek"),
                                 ("Text.\n![Dům](dum.png) za obrázkem\n", "Řádek 6: obrázek"),
                                 ("[^a] bez dvojtečky\n", "Řádek 5: poznámka"),
                                 ("Zápis je v knize\n[^a] a řádek začal značkou.\n", "Řádek 6: poznámka"),
                                 ("::: dvojice\n![A](a.png)\n![B](b b.png)\n:::\n", "Řádek 7: obrázek"),
                                 ("::: fotky\n![A](a a.png)\n:::\n", "Řádek 6: obrázek")):
                with self.subTest(telo=telo):
                    md = Path(d) / "k.md"
                    md.write_text(rukopis(telo), encoding="utf-8")
                    vysledek = subprocess.run([sys.executable, str(SAZBA / "md_na_typst.py"), str(md), str(Path(d) / "k.typ")],
                                              capture_output=True, text=True, timeout=30,
                                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
                    self.assertEqual(vysledek.returncode, 1, vysledek.stderr)
                    self.assertIn(hlaska, vysledek.stderr)

    def test_ramecek_s_tabulkou_a_textem_a_na_okraji(self):
        typ = preved(rukopis("::: ramecek Míry\nsáh | 1,9 metru\nkorec | 0,29 hektaru\nChalupník měl dvacet korců.\n:::\n\n"
                             "::: ramecek-okraj Naše domy\nč. 26 | Lelkovi\n:::\n"), RODY)
        self.assertIn('ramecek(rod, "Míry", {\nramecek_tabulka(rod, 2, ("sáh", "1,9 metru", "korec", "0,29 hektaru",))\n'
                      'ramecek_text("Chalupník měl dvacet korců.")\n})', typ)
        self.assertIn('ramecek(rod, "Naše domy", {\nramecek_tabulka(rod, 2, ("č.\\u{a0}26", "Lelkovi",))\n}, na_okraji: true)', typ)

    def test_rodinny_list(self):
        typ = preved(rukopis("::: rodinny-list\nvpravo: rodiče Josefa\nmuz: Josef Lelek | * 1806 Vřesník | chalupník\n"
                             "zena: Anna Heligrová | * 1829 Votuz\nsnatek: 20. 1. 1850 Lázně Bělohrad\n:::\n"), RODY)
        self.assertIn('rodinny_list(rod, "rodiče Josefa", ("Josef Lelek", ("* 1806 Vřesník" + linebreak() + "chalupník")), '
                      '("Anna Heligrová", "* 1829 Votuz"), "⚭ 20. 1. 1850 Lázně Bělohrad")', typ)

    def test_glosa_s_heslem_se_zalomenim_a_bez(self):
        typ = preved(rukopis("::: glosa Chalupník\nměl chalupu.\n:::\n\n::: glosa Znaky.\n\nVlevo znak.\nznak: a.jpg | A\n"
                             "znak: b.jpg | B\n:::\n"), RODY)
        self.assertIn('glosa(rod, (gb_(rod, "Chalupník") + " " + "měl chalupu."))', typ)
        self.assertIn('glosa(rod, (gb_(rod, "Znaky.") + linebreak() + "Vlevo znak."), znaky: ("/a.jpg", "/b.jpg",))', typ)

    def test_okraj_jde_do_postranniho_sloupce(self):
        typ = preved(rukopis("::: glosa Heslo\nText glosy.\n:::\n"), RODY)
        kod = strany(typ)[0][2]
        self.assertRegex(kod, r"(?s)sloupce\(block\(width: 100%, \{\nnadpis_kapitoly.*?\}\), block\(width: 100%, \{\nglosa\(")

    def test_okraj_ne_a_glosa_je_chyba(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 6: „::: glosa“ patří na postranní sloupec"):
            preved(rukopis("::: glosa Heslo\nText.\n:::\n", hlavicka="okraj: ne\n"), RODY)

    def test_okraj_pod_sirokym_obrazem_patri_k_useku_pod_nim(self):
        """Glosa zapsaná za širokým obrazem stojí na okraji úseku pod ním (dřív ze strany tiše vypadla)."""
        typ = preved(rukopis("::: glosa Nahoře\nPrvní glosa.\n:::\n\n![Mapa](m.svg){sirka=170mm}\n\nText pod mapou.\n\n"
                             "::: glosa Dole\nDruhá glosa.\n:::\n"), RODY)
        kod = strany(typ)[0][2]
        self.assertEqual(kod.count("glosa(rod"), 2)
        nahore, dole = kod.split('obr("/m.svg"')
        self.assertIn("První glosa.", nahore)
        self.assertRegex(dole, r'(?s)sloupce\(block\(width: 100%, \{\nodstavec\("Text pod mapou\.".*?\}\), '
                               r'block\(width: 100%, \{\nglosa\(rod, .*?Druhá glosa\.')
        # glosa bez dalšího textu pod obrazem
        typ = preved(rukopis("![Mapa](m.svg){sirka=170mm}\n\n::: glosa Dole\nJen glosa.\n:::\n"), RODY)
        self.assertIn("Jen glosa.", strany(typ)[0][2])

    def test_osa_s_poznamkou_a_rodinou(self):
        typ = preved(rukopis("::: osa\npozn: Kurzívou jsou události naší rodiny.\n1848 | Zrušeno poddanství.\n"
                             "rodina 1850 | Josef se žení.\n:::\n"), RODY)
        self.assertIn('osa_pozn("Kurzívou jsou události naší rodiny.") + v(2mm) + osa(rod, (("1848", "Zrušeno poddanství.", false), '
                      '("1850", "Josef se žení.", true),))', typ)

    def test_cesta(self):
        typ = preved(rukopis("::: cesta\nJiří Lelek 1740\n⚭ Anna 1745\nJosef Lelek 1769\n:::\n"), RODY)
        self.assertIn('cesta(rod, ("Jiří Lelek 1740", "⚭", "Anna 1745", "–", "Josef Lelek 1769",))', typ)

    def test_cesta_s_vlastnim_nadpisem(self):
        """`nadpis: Cesta k Janovi` nahradí popisek „Cesta k autorovi knihy:“; dvojtečku doplní převod."""
        for nadpis in ("Cesta k Janovi", "Cesta k Janovi:"):
            typ = preved(rukopis(f"::: cesta\nnadpis: {nadpis}\nVáclav Novák 1801\nJan Novák 1970\n:::\n"), RODY)
            self.assertIn('cesta(rod, ("Václav Novák 1801", "–", "Jan Novák 1970",), nadpis: "Cesta k\\u{a0}Janovi:")', typ)
        for radky, hlaska in (("nadpis:\nJan Novák", "Řádek 6: .*prázdný"), ("nadpis: A\nnadpis: B\nJan Novák", "Řádek 7: .*jednou"),
                              ("nadpis: Cesta k Janovi", "Řádek 5: .*nemá žádné jméno"), ("", "Řádek 5: .*nemá žádné jméno")):
            with self.subTest(radky=radky), self.assertRaisesRegex(ChybaRukopisu, hlaska):
                preved(rukopis(f"::: cesta\n{radky}\n:::\n"), RODY)

    def test_hvezdicka_narozeni_neni_kurziva(self):
        """`*` před číslicí na začátku, po mezeře nebo po závorce je značka narození; `*text*` zůstává kurzíva."""
        for md, typ in (("Jan (*1801) a Anna (*1805) měli syna.", '"Jan (*1801) a\\u{a0}Anna (*1805) měli syna."'),
                        ("Kniha *1848* z roku *1848–1914*.",
                         '("Kniha " + kurziva_(rod, "1848") + " z\\u{a0}roku " + kurziva_(rod, "1848–1914") + ".")'),
                        ("*Jan (*1801) byl* chalupník.", '(kurziva_(rod, "Jan (*1801) byl") + " chalupník.")'),
                        ("Jan *1801, *Anna* *1805 a Petr.", '("Jan *1801, " + kurziva_(rod, "Anna") + " *1805 a\\u{a0}Petr.")'),
                        ("*1801 Jan, *1805 Anna a *Petr* Novák.",
                         '("*1801 Jan, *1805 Anna a\\u{a0}" + kurziva_(rod, "Petr") + " Novák.")'),
                        ("**Jan (*1801)** a *Anna (*1805)*.",
                         '(tucne_(rod, "Jan (*1801)") + " a\\u{a0}" + kurziva_(rod, "Anna (*1805)") + ".")'),
                        ("Kniha *Dějiny 1801* a **1805**.",
                         '("Kniha " + kurziva_(rod, "Dějiny 1801") + " a\\u{a0}" + tucne_(rod, "1805") + ".")')):
            with self.subTest(md=md):
                self.assertIn(f"odstavec({typ}, odsad: true)", preved(rukopis(md + "\n"), RODY))
        typ = preved(rukopis("::: letopis\nhlava: Rok | Obec | Rodina\n1801 | | *1801 Jan, *1805 Eva\n:::\n"), RODY)
        self.assertIn('("1801", none, none, "*1801 Jan, *1805 Eva", none)', typ)

    def test_text_za_nazvem_bloku_ktery_nadpis_nema_je_chyba(self):
        """Dřív se text na řádku `::: letopis Co se dělo` tiše ztratil."""
        for blok in ("letopis Co se dělo ve vsi\nhlava: Rok | A | B\n1790 | a | b", "fotky Dvůr v roce 1930\n![](a.jpg)",
                     "cesta Cesta k Janovi\nJan Novák", "osa Osa doby\n1848 | Text.", "citat Zápis\norig: a\ncs: b\npramen: c"):
            with self.subTest(blok=blok), self.assertRaisesRegex(ChybaRukopisu, r"^Řádek 5: .*nadpis nemá.*## "):
                preved(rukopis(f"::: {blok}\n:::\n"), RODY)

    def test_chybne_hodnoty_maji_hlasku_s_radkem(self):
        for md, hlaska in ((rukopis("::: mapa m.jpg\nbod: 10,5 20 1\n:::\n"), r"^Řádek 6: .*desetinnou tečkou"),
                           (rukopis("::: mapa m.jpg\nbod: vlevo 20 1\n:::\n"), r"^Řádek 6: .*desetinnou tečkou"),
                           ("# K\n\nikona:\n\nText.\n", r"^Řádek 3: „ikona:“ je prázdná"),
                           (rukopis("::: fotky\nstrop: 0mm\n![](a.jpg)\n:::\n"), r"^Řádek 6: strop: 0mm"),
                           ("", "nemá žádnou stranu"), ("## Pro řídící session\n\nPoznámky.\n", "nemá žádnou stranu")):
            with self.subTest(md=md), self.assertRaisesRegex(ChybaRukopisu, hlaska):
                preved(md, RODY)

    def test_prikazova_radka_ma_hlasky_misto_vypisu_pythonu(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "cp1250.md").write_bytes(rukopis("Žil ve Lhotě.\n").encode("cp1250"))
            (d / "bom.md").write_text(rukopis("Žil ve Lhotě.\n"), encoding="utf-8-sig")
            sablona = (SAZBA / "sablona.typ").read_text(encoding="utf-8")
            (d / "sablona-bom.typ").write_text(sablona, encoding="utf-8-sig")
            ven = str(d / "k.typ")
            for argumenty, rc, hlaska in (((str(d / "neni.md"), ven), 1, "soubor neexistuje"),
                                          ((str(d / "cp1250.md"), ven), 1, "není v kódování UTF-8"),
                                          ((str(d / "bom.md"), ven, "--sablona", str(d / "neni.typ")), 1, "soubor neexistuje"),
                                          ((str(d / "bom.md"), str(d / "neni" / "k.typ")), 1, "výstup nejde zapsat"),
                                          ((str(d / "bom.md"), ven, "--sablona", str(d / "sablona-bom.typ")), 0, "")):
                with self.subTest(argumenty=argumenty):
                    vysledek = subprocess.run([sys.executable, str(SAZBA / "md_na_typst.py"), *argumenty], capture_output=True, text=True,
                                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
                    self.assertEqual(vysledek.returncode, rc, vysledek.stderr)
                    self.assertIn(hlaska, vysledek.stderr)
                    self.assertNotIn("Traceback", vysledek.stderr)
            self.assertIn('nadpis_kapitoly(rod, "Kapitola")', Path(ven).read_text(encoding="utf-8"))

    def test_strom_na_okraji_s_nejistym_predkem(self):
        typ = preved(rukopis("::: strom-okraj\n? Jiří Lelek | doložen 1768\nJosef 1768 | ⚭ 1792\n:::\n"), RODY)
        self.assertIn('osoba(rod, "Jiří Lelek", "doložen 1768", "nej", true)', typ)
        self.assertIn('osoba(rod, "Josef 1768", "⚭ 1792", "", true)', typ)

    def test_strom_se_snatkem(self):
        typ = preved(rukopis("::: strom\nAndrás | * 1852 || ⚭ 1879 || Erzsébet | * 1861\nBarbora 1887\n:::\n"), RODY)
        self.assertIn('snatek_ve_stromu(rod, "⚭ 1879")', typ)
        self.assertIn('osoba(rod, "Barbora 1887", none, "", false)', typ)

    def test_cast(self):
        typ = preved("::: cast Z poddaných občané\nporadi: Část druhá\nleta: 1848 – 1914\nrod: rod-1\nstrana: 57\n"
                     "mapa: mapa.svg\npopisek: **Mapa.** Text.\nznak: z.png | Království české\n"
                     "fakt: Stát | Rakousko.\nfakt: Panovník | František Josef I.\n:::\n\nRoku 1848 přestali být poddanými.\n", RODY)
        self.assertIn('titul(rod, "Část druhá", "Z\\u{a0}poddaných občané", "1848 – 1914")', typ)
        self.assertIn('titulni_mapa("/mapa.svg", (fb_(rod, "Mapa.") + " Text."))', typ)
        self.assertIn('znaky_casti((("/z.png", "Království české"),))', typ)
        self.assertIn('fakta(rod, (("Stát", "Rakousko."), ("Panovník", "František Josef I."),))', typ)
        self.assertIn('iniciala(rod, "R", ', typ)
        self.assertEqual([(c, s) for c, s, _ in strany(typ)], [(57, False)])
        self.assertNotIn("sloupce(", typ)

    def test_cast_se_ctyrmi_udaji_je_chyba(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 7: strana části nese nejvýš tři údaje"):
            preved("::: cast X\nporadi: Část\nleta: 1 – 2\nfakt: A | a\nfakt: B | b\nfakt: C | c\nfakt: D | d\n:::\n", RODY)

    def test_vineta_a_znak_u_nadpisu(self):
        typ = preved("# Zdoba\n\n*Maďarsky Izdoba*\n\n::: znak z.png | župa Abov-Turňa, od roku 1882\n\nText.\n\n"
                     "::: vineta ikony/lipa.svg\n", RODY)
        self.assertIn('nadpis_se_znakem(block(width: 100%, {\nnadpis_kapitoly(rod, "Zdoba")', typ)
        self.assertIn('"/z.png", "župa Abov-Turňa, od roku 1882")', typ)
        self.assertIn('vineta(rod, znak: "/ikony/lipa.svg")', typ)

    def test_poznamky_pod_textem_strany_podle_pismene(self):
        typ = preved("# K\n\nText.[^b] Další.[^a]\n\n[^a]: První.\n[^b]: Druhá.\n\n---\n\nBez poznámky.\n", RODY)
        prvni, druha = (k for _, _, k in strany(typ))
        self.assertIn('sup_(rod, "b")', prvni)
        self.assertIn('pata(rod, (("a", "První."), ("b", "Druhá."),))', prvni)
        self.assertNotIn("pata(", druha)

    def test_poznamka_bez_definice_a_bez_odkazu_je_chyba(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 5: odkaz \[\^a\] nemá v kapitole definici"):
            preved(rukopis("Text.[^a]\n"), RODY)
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 5: poznámka \[\^a\] nemá v kapitole žádný odkaz"):
            preved(rukopis("[^a]: Osiřelá.\n"), RODY)

    def test_obrazek_pres_celou_sirku_je_mimo_sloupce(self):
        typ = preved(rukopis("![Popisek](mapa.jpg){sirka=170mm vyska=68mm vyrez=56 nahore=0mm dole=5mm}\n\nText.\n"), RODY)
        kod = strany(typ)[0][2]
        i_obr, i_sloupce = kod.index('vyrez("/mapa.jpg", 68mm, 0.5, 0.56)'), kod.rindex("sloupce(")
        self.assertLess(i_obr, i_sloupce)
        self.assertIn('vyrez("/mapa.jpg", 68mm, 0.5, 0.56), "Popisek")\nv(5.0mm)', kod)

    def test_neznamy_atribut_obrazku_je_chyba_s_cislem_radku(self):
        for atributy in ("sirka=170mm plovouci=ne", "sirka=100mm", "vyska=80", "vyrez=50", "vyska=80mm vyrez=101",
                         "strana=zbytek vyrez=250"):
            with self.subTest(atributy=atributy), self.assertRaisesRegex(ChybaRukopisu, r"^Řádek 5:"):
                preved(rukopis(f"![Mapa](mapa.svg){{{atributy}}}\n"), RODY)

    def test_obraz_pres_zbytek_strany_a_nalezato(self):
        typ = preved(rukopis("Text.\n\n![Portrét](p.jpg){strana=zbytek}\n\n---\n\n![Fotka](f.jpg){strana=zbytek vyrez=40}\n\n---\n\n"
                             "![Mapa](m.jpg){strana=nalezato}\n\n---\n\nStrana bez obrazu.\n"), RODY)
        prvni, druha, treti, ctvrta = (k for _, _, k in strany(typ))
        self.assertIn('obraz_zbytek("/p.jpg", "Portrét")', prvni)
        self.assertLess(prvni.index("sloupce("), prvni.index("obraz_zbytek("))      # obraz je pod sloupci, ne v hlavním sloupci
        self.assertIn('obraz_zbytek("/f.jpg", "Fotka", vyrez_y: 0.4)', druha)
        self.assertIn('obraz_nalezato("/m.jpg", "Mapa")', treti)
        self.assertTrue(all(k.split("\n")[1] == "block(width: 100%, height: 100%, {" for k in (prvni, druha, treti)))
        self.assertEqual(ctvrta.split("\n")[1], "block(width: 100%, {")

    def test_chybne_atributy_obrazu_pres_stranu(self):
        for atributy in ("strana=cela", "strana=zbytek vyska=80mm", "strana=zbytek sirka=120mm", "strana=nalezato vyrez=50"):
            with self.subTest(atributy=atributy), self.assertRaisesRegex(ChybaRukopisu, r"^Řádek 5:"):
                preved(rukopis(f"![Mapa](mapa.svg){{{atributy}}}\n"), RODY)
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 6: .*strana=zbytek"):
            preved(rukopis("::: dvojice\n![A](a.svg){strana=zbytek}\n![B](b.svg)\n:::\n"), RODY)

    def test_letopis(self):
        typ = preved(rukopis("::: letopis\nhlava: Rok | V obci | V rodině\n1790 | Ve Lhotě vyhořel mlýn. ~~ Kronika obce, s. 12 |\n"
                             "1801 | | **3. března** se narodil Václav Novák. ~~ matrika narozených\n1820 | Obec má 30 domů. |\n:::\n"), RODY)
        self.assertIn('letopis(rod, ("Rok", "V\\u{a0}obci", "V\\u{a0}rodině",), ('
                      '("1790", "Ve Lhotě vyhořel mlýn.", "Kronika obce, s. 12", none, none), '
                      '("1801", none, none, (tucne_(rod, "3.\\u{a0}března") + " se narodil Václav Novák."), "matrika narozených"), '
                      '("1820", "Obec má 30 domů.", none, none, none),))', typ)

    def test_letopis_pres_celou_sirku(self):
        kod = strany(preved(rukopis("Text.\n\n::: letopis {sirka=170mm}\nhlava: Rok | Obec | Rodina\n1790 | Požár. |\n:::\n"), RODY))[0][2]
        self.assertRegex(kod, r"\}\), okraj_nahore: 0mm\)\nv\([\d.]+mm\)\nletopis\(")   # až za uzavřenými sloupci

    def test_chyby_letopisu(self):
        hlava = "hlava: Rok | Obec | Rodina\n"
        for attr, radky, hlaska in (("", "1790 | Požár. |\n", "Řádek 5: .*hlava:"), ("", hlava, "Řádek 5: .*hlava:"),
                                    ("", hlava + "1790 | Požár.\n", "Řádek 7: řádek letopisu"),
                                    ("", hlava + hlava + "1790 | Požár. |\n", "Řádek 7: .*jednou"),
                                    (" {sirka=100mm}", hlava + "1790 | Požár. |\n", "Řádek 5: .*sirka=100mm")):
            with self.subTest(radky=radky), self.assertRaisesRegex(ChybaRukopisu, hlaska):
                preved(rukopis(f"::: letopis{attr}\n{radky}:::\n"), RODY)

    def test_fotky(self):
        typ = preved(rukopis("::: fotky {sirka=170mm}\nstrop: 80mm\n![**Dvůr.** Rok 1930.](a.jpg)\n![](b.jpg)\n--\n![Pole](c.jpg)\n:::\n"), RODY)
        self.assertIn('fotky_rada((("/a.jpg", (fb_(rod, "Dvůr.") + " Rok 1930.")), ("/b.jpg", none),), strop: 80mm) + v(4mm) + '
                      'fotky_rada((("/c.jpg", "Pole"),), strop: 80mm)', typ)

    def test_chyby_fotek(self):
        for attr, radky, hlaska in (("", "--\n", "Řádek 5: .*aspoň jeden obrázek"), ("", "strop: 80\n![A](a.jpg)\n", "Řádek 6: strop"),
                                    ("", "![A](a.jpg){vyska=40mm}\n", "Řádek 6: .*atributy"),
                                    ("", "poznámka mimo\n", "Řádek 6: .*čekám"),
                                    (" {sirka=100mm}", "![A](a.jpg)\n", "Řádek 5: .*sirka=100mm")):
            with self.subTest(radky=radky), self.assertRaisesRegex(ChybaRukopisu, hlaska):
                preved(rukopis(f"::: fotky{attr}\n{radky}:::\n"), RODY)

    def test_tabulka_posledni_sloupec_podle_obsahu(self):
        typ = preved(rukopis("::: tabulka\nsirky: 36% 25% auto\nMěna | Od kdy | Převod\nzlatý | 1857 | 100 krejcarů\n:::\n"), RODY)
        self.assertIn("tabulka(rod, (36fr, 25fr, auto,), (", typ)

    def test_mapa_se_spendliky_a_znakem(self):
        typ = preved(rukopis("::: mapa skica.jpg\nbod: 25 23.5 1\nznak: jicin.png | okres Jičín\npopisek: **Skica.** {{1}} Pole.\n:::\n"), RODY)
        self.assertIn('figura(mapa("/skica.jpg", rod, ((x: 0.25, y: 0.235, c: "1"), (vpravo: 3mm, nahore: 3mm', typ)
        self.assertIn('jcko(rod, "1")', typ)

    def test_neznama_znacka_zastavi_prevod_s_cislem_radku(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"^Řádek 5: neznámá značka „::: tajenka“"):
            preved(rukopis("::: tajenka\nx\n:::\n"), RODY)

    def test_neuzavreny_blok_hlasi_radek(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"^Řádek 5: blok „::: glosa“ není uzavřený"):
            preved(rukopis("::: glosa Heslo\nText bez konce.\n"), RODY)

    def test_rod_mimo_barvy_rodu_vypise_povolena_jmena(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 3: rod „lelek“ není v BARVY_RODU; povolená jména: rod-1, rod-2"):
            preved("# K\n\nrod: lelek\n\nText.\n", RODY)

    def test_klic_hlavicky_v_textu_je_chyba(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 6: „obdobi: 1848–1914“ patří hned pod název kapitoly"):
            preved(rukopis("Text.\nobdobi: 1848–1914\n"), RODY)

    def test_obdobi_v_hlavicce_se_nesazi(self):
        typ = preved("# K\n\nobdobi: 1848–1914\n\nText.\n", RODY)
        self.assertNotIn("1848–1914", typ)

    def test_vychozi_rody_jsou_obecna_jmena(self):
        self.assertEqual(list(RODY), [f"rod-{i}" for i in range(1, 9)] + ["doba", "neutral"])

    def test_formaty_a_obrazec_strany(self):
        """Rozměry formátů jsou jen v sablona.typ; měření si z nich odvodí sazební obrazec (okraje od ořezu + spadávka)."""
        znam = formaty((SAZBA / "sablona.typ").read_text(encoding="utf-8"))
        self.assertEqual(znam, {"a4": (210, 297, 0), "fotokniha": (210, 280, 3)})
        self.assertEqual(sazebni_obrazec(znam["a4"]), {"y": (17, 281), "licha": (24, 194), "suda": (16, 186)})
        self.assertEqual(sazebni_obrazec(znam["fotokniha"]), {"y": (20, 267), "licha": (27, 197), "suda": (19, 189)})
        with self.assertRaisesRegex(ChybaRukopisu, "chybí slovník FORMATY"):
            formaty("#let JINE = 1")

    def test_barvy_rodu_jsou_rozlisitelne(self):
        def rgb(h):
            return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
        jmena = [j for j in RODY if j not in ("neutral", "doba")]  # doba = barva období ze vzoru, rodem v legendě není
        for i, a in enumerate(jmena):
            for b in jmena[i + 1:]:
                vzdalenost = sum((x - y) ** 2 for x, y in zip(rgb(RODY[a]), rgb(RODY[b]))) ** 0.5
                self.assertGreaterEqual(vzdalenost, 25, f"{a} {RODY[a]} a {b} {RODY[b]} jsou k nerozeznání")

    def test_ukazka_ma_patnact_stran_jako_ukazka_podoby(self):
        typ = preved((SAZBA / "ukazka.md").read_text(encoding="utf-8"), RODY)
        self.assertEqual([c for c, _, _ in strany(typ)], [9, 10, 11, 57, 58, 61, 62, 63, 64, 74, 88, 96, 105, 112, 121])


class Vineta(unittest.TestCase):
    def test_vineta_jsou_dve_zuzene_linky_v_barve_rodu(self):
        """Viněta podle ukázky podoby: dvě zúžené linky (u středu 0,56 mm) při šířce 72 mm, barva currentColor."""
        svg = (SAZBA / "vineta.svg").read_text(encoding="utf-8")
        self.assertIn('viewBox="0 0 72 8"', svg)
        polygony = re.findall(r'points="([^"]+)"', svg)
        self.assertEqual(len(polygony), 2)
        for p in polygony:
            body = [tuple(map(float, b.split(","))) for b in p.split()]
            self.assertAlmostEqual(max(y for _, y in body) - min(y for _, y in body), 0.56)
        self.assertEqual(svg.count('fill="currentColor"'), 2)


class KontrolaZnaku(unittest.TestCase):
    """kontrola_znaku.py: šest pravidel nad rukopisem; jednotkou je kapitola nebo část."""

    EVIDENCE = nacti_evidenci(json.dumps([
        {"soubor": "mesto-lipno-1806.svg", "platnost_od": 1806, "platnost_do": None},
        {"soubor": "mesto-lipno-velky.svg", "platnost_od": 1806},
        {"soubor": "stat-a.png", "platnost_od": 1867, "platnost_do": 1918},
        {"soubor": "stat-b.png", "platnost_od": 1896, "platnost_do": 1915, "nepouzivat_proto": "rod v Uhrách nežil"},
        {"soubor": "utvar-x.png"},
    ]))

    def chyby(self, md):
        return zkontroluj(md, self.EVIDENCE)

    def test_v_poradku(self):
        md = ("::: cast Ves 1848–1914\nfakt: Stát | Rakousko.\n:::\n\n::: znak stat-a.png | Rakousko-Uhersko 1867–1914\n\n"
              "# Lipno\n\nobdobi: 1810–1848\n\n::: znak mesto-lipno-1806.png | Znak městyse\n\nText.\n")
        self.assertEqual(self.chyby(md), [])

    def test_1_znak_mimo_evidenci(self):
        chyby = self.chyby("# K\n\n::: znak neznamy.svg | Znak\n")
        self.assertEqual(len(chyby), 1)
        self.assertIn("není v evidenci", chyby[0])
        self.assertIn("řádek 3 (kapitola „K“)", chyby[0])

    def test_2_zakazany_znak(self):
        chyby = self.chyby("# K\n\n::: znak stat-b.png | Uhry 1896–1915\n")
        self.assertEqual(len(chyby), 1)
        self.assertIn("se nepoužívá – rod v Uhrách nežil", chyby[0])

    def test_3_rok_v_popisku_mimo_platnost(self):
        chyby = self.chyby("# K\n\n::: znak stat-a.png | Rakousko-Uhersko 1848–1918\n")
        self.assertEqual(len(chyby), 1)
        self.assertIn("uvádí rok 1848", chyby[0])

    def test_4_znak_mimo_obdobi_kapitoly(self):
        chyby = self.chyby("# K\n\nobdobi: 1780–1805\n\n::: znak mesto-lipno-1806.svg | Znak městyse\n")
        self.assertEqual(len(chyby), 1)
        self.assertIn("období je 1780–1805", chyby[0])

    def test_4_kapitola_bez_obdobi_bere_obdobi_casti(self):
        md = "::: cast Za poddanství 1780–1805\n:::\n\n# K\n\n::: znak mesto-lipno-1806.svg | Znak městyse\n"
        self.assertIn("období je 1780–1805", self.chyby(md)[0])
        self.assertEqual(jednotky(md)[2][1], (1780, 1805))

    def test_znaky_na_strane_casti_s_obdobim_z_radku_leta(self):
        md = ("::: cast Za poddanství {dole=6mm}\nporadi: Část první\nleta: 1780 – 1805\n"
              "znak: mesto-lipno-1806.svg | Znak městyse\nznak: stat-b.png | Uhry\n:::\n")
        chyby = self.chyby(md)
        self.assertEqual(jednotky(md)[1][1], (1780, 1805))
        self.assertEqual(len(chyby), 3, chyby)
        self.assertIn("řádek 4 (část „Za poddanství“): období je 1780–1805", chyby[0])
        self.assertIn("se nepoužívá", chyby[1])

    def test_znak_v_mape_a_glose_se_kontroluje_galerie_ne(self):
        md = ("# K\n\nobdobi: 1780–1805\n\n::: mapa m.jpg\nznak: neznamy-1.png | Znak\n:::\n\n::: glosa Znaky.\n"
              "znak: neznamy-2.png | Znak\n:::\n\n::: galerie\nneznamy-3.png | Znak\n:::\n")
        chyby = self.chyby(md)
        self.assertEqual(len(chyby), 2, chyby)
        self.assertIn("neznamy-1.png", chyby[0])
        self.assertIn("neznamy-2.png", chyby[1])

    def test_5_dva_znaky_tehoz_mista(self):
        chyby = self.chyby("# K\n\n::: znak mesto-lipno-1806.svg | Znak 1806\n\n::: znak mesto-lipno-velky.svg | Velký znak 1806\n")
        self.assertEqual(len(chyby), 1)
        self.assertIn("mesto-lipno má v jedné kapitole dva znaky", chyby[0])

    def test_5_v_ruznych_kapitolach_smi(self):
        md = "# K\n\n::: znak mesto-lipno-1806.svg | Znak 1806\n\n# L\n\n::: znak mesto-lipno-velky.svg | Znak 1806\n"
        self.assertEqual(self.chyby(md), [])

    def test_6_platil_jen_cast_obdobi_a_popisek_bez_let(self):
        chyby = self.chyby("# K\n\nobdobi: 1780–1848\n\n::: znak mesto-lipno-1806.svg | Znak městyse\n")
        self.assertEqual(len(chyby), 1)
        self.assertIn("platil jen část let 1780–1848", chyby[0])
        self.assertEqual(self.chyby("# K\n\nobdobi: 1780–1848\n\n::: znak mesto-lipno-1806.svg | Znak městyse od roku 1806\n"), [])

    def test_znak_bez_platnosti_v_evidenci_projde(self):
        self.assertEqual(self.chyby("# K\n\nobdobi: 1914–1918\n\n::: znak utvar-x.png | Prapor\n"), [])

    def test_znak_v_komentari_se_nekontroluje(self):
        self.assertEqual(self.chyby("# K\n\n<!-- ::: znak neznamy.svg | Znak -->\n"), [])

    def test_evidence_bez_souboru_je_chyba(self):
        with self.assertRaises(ChybaEvidence):
            nacti_evidenci('[{"platnost_od": 1806}]')

    def test_ukazka_projde_se_vzorem_evidence(self):
        evidence = nacti_evidenci((SAZBA / "znaky-vzor.json").read_text(encoding="utf-8"))
        md = (SAZBA / "ukazka.md").read_text(encoding="utf-8")
        self.assertEqual(zkontroluj(md, evidence), [])
        self.assertEqual(sum(len(z) for _, _, z in jednotky(md)), 12)

    def test_prikazova_radka_vraci_1_pri_chybe(self):
        with tempfile.TemporaryDirectory() as d:
            md = Path(d) / "kapitola.md"
            md.write_text("# K\n\n::: znak neznamy.svg | Znak\n", encoding="utf-8")
            vysledek = subprocess.run([sys.executable, str(SAZBA / "kontrola_znaku.py"), str(SAZBA / "znaky-vzor.json"), str(md)],
                                      capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout + vysledek.stderr)
        self.assertIn("1 chyb", vysledek.stdout)

    def test_prikazova_radka_chybny_rukopis_ma_hlasku(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "cp1250.md").write_bytes("# Lhota\n\nŽil.\n".encode("cp1250"))
            for md, hlaska in (("neni.md", "soubor neexistuje"), ("cp1250.md", "není v kódování UTF-8")):
                with self.subTest(md=md):
                    vysledek = subprocess.run([sys.executable, str(SAZBA / "kontrola_znaku.py"), str(SAZBA / "znaky-vzor.json"),
                                               str(Path(d) / md)], capture_output=True, text=True,
                                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
                    self.assertEqual(vysledek.returncode, 2, vysledek.stderr)
                    self.assertIn(hlaska, vysledek.stderr)
                    self.assertNotIn("Traceback", vysledek.stderr)


@unittest.skipUnless(MA_NASTROJE, "chybí typst, pdftotext, pdftocairo nebo pdffonts – testy sazby PDF přeskočeny")
class SazbaPdf(unittest.TestCase):
    """Sazba v kopii složky sazba/ a měření hotového PDF (mereni.py)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name) / "sazba"
        shutil.copytree(SAZBA, self.d, ignore=shutil.ignore_patterns("__pycache__", "test_data", "*.pdf"))
        self.env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        self.env.pop("FORMAT", None)

    def tearDown(self):
        self.tmp.cleanup()

    def obrazek(self, jmeno: str, sirka: int, vyska: int, barva: str) -> None:
        """Zkušební obrázek: jednobarevný obdélník, aby šel v hotovém PDF najít podle barvy."""
        (self.d / jmeno).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sirka} {vyska}" width="{sirka}" '
                                    f'height="{vyska}"><path d="M0 0 H{sirka} V{vyska} H0 Z" fill="{barva}"/></svg>', encoding="utf-8")

    def poloha(self, strana: int, barva: str) -> tuple:
        """Poloha zkušebního obrázku na straně hotového PDF: (x0, y0, x1, y1) v mm. pdftocairo převádí PDF na SVG zmenšené
        o 0,12 % (stranu 210 mm píše jako 209,74), proto se poloha porovnává s vůlí 0,3 mm."""
        for druh, (a, b, c, d, e, f), styl, cesta in prvky_strany(strany_svg(str(self.d / "kniha.pdf"))[strana - 1]):
            if druh == "cesta" and styl.get("fill") not in (None, "none") and nazev_barvy(styl["fill"], {"x": tuple(
                    int(barva[i:i + 2], 16) for i in (1, 3, 5))}):
                xy = [((a * x + c * y + e) / MM, (b * x + d * y + f) / MM) for x, y in body_cesty(cesta)[0]]
                return min(x for x, _ in xy), min(y for _, y in xy), max(x for x, _ in xy), max(y for _, y in xy)
        self.fail(f"Obrázek barvy {barva} na straně {strana} není.")

    def rozmer_strany(self) -> tuple:
        info = subprocess.run(["pdfinfo", str(self.d / "kniha.pdf")], capture_output=True, text=True, check=True).stdout
        return tuple(round(float(x) / MM, 1) for x in re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", info).groups())

    def sazej(self, kapitola_typ: str, *vstupy: str) -> subprocess.CompletedProcess:
        (self.d / "kapitola.typ").write_text(kapitola_typ, encoding="utf-8")
        (self.d / "kniha.typ").write_text('#import "sablona.typ": *\n#show: kniha\n#include "kapitola.typ"\n', encoding="utf-8")
        vstup = [a for v in vstupy for a in ("--input", v)]
        for navic, pdf in (([], "kniha.pdf"), (["--input", "bez-obrazku=1"], "bez.pdf")):
            subprocess.run([TYPST, "compile", "--root", str(self.d), *vstup, *navic, str(self.d / "kniha.typ"), str(self.d / pdf)],
                           check=True, capture_output=True, text=True)
        return subprocess.run([sys.executable, str(self.d / "mereni.py"), str(self.d / "kniha.pdf"), "--bez-obrazku",
                               str(self.d / "bez.pdf"), "--kapitola", str(self.d / "kapitola.typ")],
                              capture_output=True, text=True, env=self.env)

    def test_ukazka_se_sestavi_na_patnact_stran_a_projde_merenim(self):
        vysledek = subprocess.run(["bash", str(self.d / "sestav.sh")], capture_output=True, text=True, env=self.env)
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertIn("Strany: 15", vysledek.stdout)
        self.assertIn("Nic nepřetéká", vysledek.stdout)
        self.assertIn("ploch s výplní 0", vysledek.stdout)
        self.assertEqual(vysledek.stderr, "")

    def test_fotokniha_ma_spadavku_a_projde_merenim(self):
        """format=fotokniha: strana 216 × 286 mm (ořez 210 × 280 mm + 3 mm spadávka), obrazec posunutý o spadávku."""
        self.env["FORMAT"] = "fotokniha"
        vysledek = self.sazej(preved(rukopis(ODSTAVEC * 3), RODY), "format=fotokniha")
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertIn("Nic nepřetéká", vysledek.stdout)
        self.assertEqual(self.rozmer_strany(), (216, 286))

    def test_text_na_vysku_a4_na_fotoknize_pretece(self):
        """Fotokniha je o 17 mm nižší než A4: slovo 255 mm pod horním okrajem obrazce se na A4 vejde, na fotoknize ne."""
        typ = preved(rukopis(ODSTAVEC * 3), RODY).replace(PRVNI, "place(top + left, dy: 255mm)[Konec.]")
        self.assertIn("255mm", typ)
        self.assertEqual(self.sazej(typ).returncode, 0)
        self.env["FORMAT"] = "fotokniha"
        vysledek = self.sazej(typ, "format=fotokniha")
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertIn("leží mimo sazební obrazec", vysledek.stdout)

    def test_prazdny_format_je_a4(self):
        self.env["FORMAT"] = ""
        vysledek = self.sazej(preved(rukopis(ODSTAVEC * 3), RODY), "format=")
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertEqual(self.rozmer_strany(), (210, 297))
        vysledek = subprocess.run(["bash", str(self.d / "sestav.sh")], capture_output=True, text=True, env=self.env)
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertIn("Strany: 15 (a4)", vysledek.stdout)

    def test_neznamy_format_je_chyba(self):
        self.env["FORMAT"] = "a5"
        vysledek = subprocess.run(["bash", str(self.d / "sestav.sh")], capture_output=True, text=True, env=self.env)
        self.assertNotEqual(vysledek.returncode, 0)
        self.assertIn("šablona nezná; povolené: a4, fotokniha", vysledek.stderr)
        vysledek = self.sazej(preved(rukopis(ODSTAVEC), RODY))
        self.assertNotEqual(vysledek.returncode, 0)
        self.assertIn("povolené: a4, fotokniha", vysledek.stderr)

    def test_mereni_s_jinym_formatem_nez_ma_pdf_je_chyba(self):
        vysledek = self.sazej(preved(rukopis(ODSTAVEC), RODY), "format=fotokniha")
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertIn("strana PDF má 216 × 286 mm, formát a4 má 210 × 297 mm", vysledek.stdout)

    def test_nove_prvky_projdou_v_obou_formatech(self):
        """Letopis, řady fotografií, obraz přes zbytek strany, obraz naležato a glosa pod širokým obrazem."""
        self.obrazek("lezaty.svg", 400, 200, "#112233")
        self.obrazek("vysoky.svg", 200, 400, "#332211")
        md = ("# Novákovi ze Lhoty\n\nstrana: 20\n\n" + ODSTAVEC * 2 + "\n\n![**Mapa.** Lhota.](lezaty.svg){sirka=170mm}\n\n" + ODSTAVEC
              + "\n\n::: glosa Mlýn\nGlosa pod mapou.\n:::\n\n---\n\n"
              "::: letopis {sirka=170mm}\nhlava: Rok | V obci | V rodině\n1790 | Ve Lhotě vyhořel mlýn. ~~ Kronika obce, s. 12 |\n"
              "1801–1803 | | **3. března** se narodil Václav Novák. ~~ matrika narozených\n:::\n\n---\n\n"
              "::: fotky {sirka=170mm}\n![Dvůr.](lezaty.svg)\n![Portrét.](vysoky.svg)\n:::\n\n---\n\n"
              + ODSTAVEC + "\n\n![**Portrét.** Václav Novák.](vysoky.svg){strana=zbytek}\n\n---\n\n"
              "![**Mapa.** Lhota a okolí.](lezaty.svg){strana=nalezato}\n")
        for jmeno, dole in (("a4", 281), ("fotokniha", 267)):
            with self.subTest(format=jmeno):
                self.env["FORMAT"] = jmeno
                vysledek = self.sazej(preved(md, RODY), f"format={jmeno}")
                self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
                self.assertIn("Slova mimo sazební obrazec: 0", vysledek.stdout)
                text = subprocess.run(["pdftotext", str(self.d / "kniha.pdf"), "-"], capture_output=True, text=True, check=True).stdout
                self.assertIn("Glosa pod mapou.", text)
                sp = 3 if jmeno == "fotokniha" else 0
                # řada fotek na sudé straně 22: stejná výška, dohromady celá šíře obrazce
                a, b = self.poloha(3, "#112233"), self.poloha(3, "#332211")
                self.assertAlmostEqual(a[3] - a[1], b[3] - b[1], delta=0.1)
                self.assertAlmostEqual(a[0], 16 + sp, delta=0.3)
                self.assertAlmostEqual(b[2], 186 + sp, delta=0.3)
                # obraz přes zbytek strany: pod ním je jen řádek popisku (5,5 mm) a mezera pod obrázkem (4 mm), poměr stran zůstává
                x0, y0, x1, y1 = self.poloha(4, "#332211")
                self.assertAlmostEqual((y1 - y0) / (x1 - x0), 2, delta=0.01)
                self.assertAlmostEqual(y1, dole - 9.5, delta=0.5)
                # ležatý obraz stojí na výšku a zůstává v obrazci
                x0, y0, x1, y1 = self.poloha(5, "#112233")
                self.assertAlmostEqual((y1 - y0) / (x1 - x0), 2, delta=0.01)
                self.assertTrue(16 + sp - 0.3 <= x0 and x1 <= 186 + sp and 17 + sp <= y0 and y1 <= dole + 0.3, (x0, y0, x1, y1))

    def test_strana_s_drobnym_pismem_neni_chyba_velikosti(self):
        """Na straně letopisu je drobného písma víc než hlavního textu: měření ho nesmí vydávat za hlavní text."""
        letopis = ("::: letopis {sirka=170mm}\nhlava: Rok | V obci | V rodině\n"
                   + "".join(f"{rok}–{rok + 2} | {ODSTAVEC} | {ODSTAVEC}\n" for rok in range(1790, 1802, 3)) + ":::\n")
        vysledek = self.sazej(preved(rukopis(letopis), RODY))
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertIn("nejčastější velikost není hlavní text", vysledek.stdout)
        text = subprocess.run(["pdftotext", str(self.d / "kniha.pdf"), "-"], capture_output=True, text=True, check=True).stdout
        self.assertIn("1790–1792", text)                       # rozmezí let se v letopisu nezalomí
        # strana úplně bez hlavního textu (jen nadpis a letopis)
        vysledek = self.sazej(preved("# Lhota\n\nokraj: ne\n\n" + letopis, RODY))
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertIn("Nic nepřetéká; hlavní text na stranách není", vysledek.stdout)

    def test_jina_velikost_hlavniho_textu_neprojde(self):
        sablona = (self.d / "sablona.typ").read_text(encoding="utf-8")
        self.assertIn("odsad: false, vel: 10.6pt", sablona)
        for vel in ("9.2pt", "11.5pt"):
            with self.subTest(vel=vel):
                (self.d / "sablona.typ").write_text(sablona.replace("odsad: false, vel: 10.6pt", f"odsad: false, vel: {vel}"),
                                                    encoding="utf-8")
                # citace se sází v 10,6 b. vždy: pár jejích slov nesmí špatnou velikost odstavců přikrýt
                vysledek = self.sazej(preved(rukopis(ODSTAVEC * 3 + "\n\n::: citat\norig: natus est filius legitimus\n"
                                                     "cs: narodil se syn\npramen: matrika\n:::\n"), RODY))
                self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
                self.assertRegex(vysledek.stdout, rf"hlavní text nevyšel 10\.6 b\.: .*nejčastější velikost je {re.escape(vel[:-2])}")

    def test_strana_s_malo_slovy_ma_hlavni_text_v_poradku(self):
        """Strana s jediným krátkým odstavcem nebo jen s obrazem: nejčastější velikost je nadpis nebo číslo strany, ne chyba."""
        self.obrazek("vysoky.svg", 200, 400, "#332211")
        for md in ("# Lhota\n\nText.\n", "# Lhota\n\n![](vysoky.svg){strana=zbytek}\n"):
            with self.subTest(md=md):
                vysledek = self.sazej(preved(md, RODY))
                self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)

    def test_mereni_chybny_vstup_ma_hlasku(self):
        """Chybějící a neplatné PDF a stará šablona bez formátů: hláška s radou, žádný výpis Pythonu."""
        self.sazej(preved(rukopis("Text.\n"), RODY))
        (self.d / "neni-pdf.pdf").write_text("tohle není PDF", encoding="utf-8")
        sablona = (self.d / "sablona.typ").read_text(encoding="utf-8")
        (self.d / "stara.typ").write_text(re.sub(r"#let FORMATY = \(.*?\n\)\n", "", sablona, flags=re.S), encoding="utf-8")
        dobre, bez = str(self.d / "kniha.pdf"), str(self.d / "bez.pdf")
        for argumenty, hlaska in (((str(self.d / "neni.pdf"), "--bez-obrazku", bez), "soubor neexistuje"),
                                  ((dobre, "--bez-obrazku", str(self.d / "neni.pdf")), "soubor neexistuje"),
                                  ((str(self.d / "neni-pdf.pdf"), "--bez-obrazku", bez), "není platné PDF"),
                                  ((dobre, "--bez-obrazku", bez, "--kapitola", str(self.d / "neni.typ")), "soubor neexistuje"),
                                  ((dobre, "--bez-obrazku", bez, "--sablona", str(self.d / "stara.typ")), "přenes i novou sablona.typ")):
            with self.subTest(hlaska=hlaska, argumenty=argumenty):
                vysledek = subprocess.run([sys.executable, str(self.d / "mereni.py"), *argumenty], capture_output=True, text=True,
                                          env=self.env)
                self.assertEqual(vysledek.returncode, 1, vysledek.stdout + vysledek.stderr)
                self.assertIn(hlaska, vysledek.stderr)
                self.assertNotIn("Traceback", vysledek.stderr)

    def test_obraz_bez_mista_na_strane_je_chyba(self):
        """Na obraz přes zbytek strany nezbylo místo: sazba skončí hláškou, obraz se tiše nezmenší na nic."""
        self.obrazek("vysoky.svg", 200, 400, "#332211")
        self.obrazek("lezaty.svg", 400, 200, "#112233")
        for druh in ("zbytek", "nalezato"):
            with self.subTest(druh=druh):
                # místo zabere obrázek pevné výšky, ne text: počet řádků textu závisí na písmu
                typ = preved(rukopis(f"![](lezaty.svg){{sirka=170mm vyska=220mm}}\n\n![Portrét](vysoky.svg){{strana={druh}}}\n"), RODY)
                with self.assertRaises(subprocess.CalledProcessError) as chyba:
                    self.sazej(typ)
                self.assertIn("Obraz /vysoky.svg má vyplnit zbytek strany, ale zbývá na něj jen", chyba.exception.stderr)

    def test_obrazek_pres_okraj_obrazce_neprojde(self):
        """Řady fotografií a vysoký obrázek bez popisku přečnívají, i když pod ně žádné slovo nespadne."""
        self.obrazek("lezaty.svg", 300, 200, "#112233")
        rada = "![](lezaty.svg)\n"
        for telo, mimo in (("::: fotky {sirka=170mm}\n" + "--\n".join([rada] * 3) + ":::\n", True),
                           ("![](lezaty.svg){sirka=170mm vyska=250mm}\n", True),
                           ("::: fotky {sirka=170mm}\nstrop: 70mm\n" + "--\n".join([rada] * 3) + ":::\n", False),
                           ("![](lezaty.svg){sirka=170mm vyska=230mm vyrez=50}\n", False)):   # ořezaná část obrazu se nepočítá
            for jmeno in ("a4", "fotokniha") if mimo else ("a4",):
                with self.subTest(telo=telo, format=jmeno):
                    self.env["FORMAT"] = jmeno
                    vysledek = self.sazej(preved(rukopis(telo), RODY), f"format={jmeno}")
                    self.assertEqual(vysledek.returncode, 1 if mimo else 0, vysledek.stdout + vysledek.stderr)
                    self.assertIn("Slova mimo sazební obrazec: 0", vysledek.stdout)
                    if mimo:
                        self.assertRegex(vysledek.stdout, r"strana 1: obrázek \d+ × \d+ mm .* přečnívá ze sazebního obrazce")

    def test_inicialu_kratkeho_odstavce_nic_nezakryje(self):
        """První odstavec má jediný řádek, iniciála tři: obraz ani další odstavec nesmí začínat přes ni."""
        self.obrazek("lezaty.svg", 400, 200, "#112233")
        vysledek = self.sazej(preved(rukopis("![](lezaty.svg){sirka=170mm nahore=0mm}\n"), RODY))
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        konec_inicialy = 17 + (21 * 1.12 + 32.77) / MM + 1         # okraj, nadpis kapitoly s mezerou 1 mm, výška iniciály
        self.assertGreaterEqual(self.poloha(1, "#112233")[1], konec_inicialy - 0.3)

    def test_vlastni_nadpis_cesty_je_v_pdf(self):
        for radek, ocekavam in (("", "Cesta k autorovi knihy:"), ("nadpis: Cesta k Janovi\n", "Cesta k Janovi:")):
            self.sazej(preved(rukopis(f"::: cesta\n{radek}Václav Novák 1801\nJan Novák 1970\n:::\n"), RODY))
            text = subprocess.run(["pdftotext", str(self.d / "kniha.pdf"), "-"], capture_output=True, text=True, check=True).stdout
            self.assertIn(ocekavam, text.replace("\u00a0", " "))

    def test_vypravi_ma_jedny_uvozovky(self):
        """Citát ve vzpomínce rodiny má jednu dvojici uvozovek „…“, ne zdvojené „„…““."""
        vysledek = self.sazej(preved(rukopis(ODSTAVEC + "\n\n::: vypravi\nTo bylo za války.\nkdo: vnučka, 1990\n:::\n"), RODY))
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        text = subprocess.run(["pdftotext", str(self.d / "kniha.pdf"), "-"], capture_output=True, text=True, check=True).stdout
        self.assertIn("„To bylo za války.“", text)
        self.assertNotIn("„„", text)
        self.assertNotIn("““", text)

    def test_bez_mac_pisem_sazi_libertinus_a_rekne_to(self):
        typst = shutil.which(TYPST)
        falesny = self.d / "typst-bez-mac-pisem"
        falesny.write_text(f'#!/bin/bash\nif [ "$1" = fonts ]; then "{typst}" fonts | grep -v "^Iowan Old Style$"; '
                           f'else exec "{typst}" "$@"; fi\n', encoding="utf-8")
        falesny.chmod(0o755)
        vysledek = subprocess.run(["bash", str(self.d / "sestav.sh")], capture_output=True, text=True,
                                  env={**self.env, "TYPST": str(falesny)})
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertIn("Písmo Iowan Old Style v systému chybí, sázím volně šiřitelným písmem Libertinus Serif", vysledek.stdout)
        self.assertIn("hlavní text 10.6 b. (Libertinus Serif)", vysledek.stdout)

    def test_pretekajici_strana_neprojde(self):
        vysledek = self.sazej(preved(rukopis(ODSTAVEC * 40), RODY))
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertIn("leží mimo sazební obrazec", vysledek.stdout)

    def test_dva_ramecky_na_jedne_strane_neprojdou(self):
        vysledek = self.sazej(preved(rukopis("::: ramecek První\na | b\n:::\n\nKrátký text.\n\n::: ramecek Druhý\nc | d\n:::\n"), RODY))
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertIn("2 rámečky", vysledek.stdout)

    def test_podbarveni_a_cizi_barva_neprojdou(self):
        typ = preved(rukopis(ODSTAVEC), RODY).replace(PRVNI, 'block(width: 100%, fill: rgb("#f3eee4"), inset: 3mm)[Podbarvený rámeček.]')
        self.assertIn("Podbarvený", typ)
        vysledek = self.sazej(typ)
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertIn("plocha s výplní", vysledek.stdout)
        self.assertIn("mimo paletu", vysledek.stdout)

    def test_silnejsi_linka_neprojde(self):
        typ = preved(rukopis(ODSTAVEC), RODY).replace(PRVNI, "line(length: 50mm, stroke: 0.6mm + INKOUST)")
        self.assertIn("0.6mm", typ)
        vysledek = self.sazej(typ)
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertRegex(vysledek.stdout, r"linka 0\.(599|600) mm – povolené síly")

    def test_znak_rodu_ve_vinete_ma_barvu_rodu(self):
        (self.d / "znak-rodu.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" width="10" '
                                              'height="10"><path d="M1 1 H9 V9 H1 Z" fill="currentColor"/></svg>',
                                              encoding="utf-8")
        vysledek = self.sazej(preved(rukopis("::: vineta znak-rodu.svg\n", hlavicka="rod: rod-2\n"), RODY))
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        povolene = paleta((self.d / "sablona.typ").read_text(encoding="utf-8"))
        vyplne = {nazev_barvy(styl["fill"], povolene) for druh, _, styl, _ in prvky_strany(strany_svg(str(self.d / "kniha.pdf"))[0])
                  if druh == "cesta" and styl.get("fill") not in (None, "none")}
        self.assertIn("rod-2", vyplne)

    @unittest.skipUnless(Image, "chybí Pillow – test otočené fotografie přeskočen")
    def test_vyrez_otocene_fotografie_pocita_s_otocenim(self):
        """Fotka uložená naležato s příznakem otočení (EXIF 6): výřez ukáže horní okraj otočeného snímku, ne jinou část."""
        im = Image.new("RGB", (400, 100), (0, 0, 255))
        im.paste((255, 0, 0), (0, 0, 100, 100))        # levý okraj uloženého snímku = po otočení o 90° doprava horní okraj
        exif = Image.Exif()
        exif[0x0112] = 6
        im.save(self.d / "otocena.jpg", exif=exif.tobytes(), quality=95)
        typ = ('#import "sablona.typ": *\n#set page(width: 40mm, height: 40mm, margin: 0mm)\n'
               '#block(width: 40mm, vyrez("/otocena.jpg", 20mm, 0.5, 0))\n')
        (self.d / "kniha.typ").write_text(typ, encoding="utf-8")
        subprocess.run([TYPST, "compile", "--root", str(self.d), "--ppi", "72", str(self.d / "kniha.typ"), str(self.d / "v.png")],
                       check=True, capture_output=True, text=True)
        r, g, b = Image.open(self.d / "v.png").convert("RGB").getpixel((56, 5))
        self.assertGreater(r, 200, (r, g, b))
        self.assertLess(b, 80, (r, g, b))


if __name__ == "__main__":
    unittest.main()

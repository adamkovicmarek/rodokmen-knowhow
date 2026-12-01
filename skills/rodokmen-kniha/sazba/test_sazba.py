#!/usr/bin/env python3
"""Testy sazby: značky rukopisu → volání funkcí šablony (bez Typstu) a řád prvků v hotovém PDF (s Typstem).

Spuštění: python3 <cesta>/test_sazba.py   nebo   python3 -m pytest <cesta>/test_sazba.py -q
Jen standardní knihovna. Testy s Typstem se bez něj (nebo bez pdftotext/pdftocairo) přeskočí; sazba běží v kopii
složky sazba/ v dočasném adresáři, do složky skillu nic nezapisují. Typst mimo PATH: proměnná TYPST.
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

from md_na_typst import ChybaRukopisu, barvy_rodu, preved  # noqa: E402
from mereni import nazev_barvy, paleta, prvky_strany, strany_svg  # noqa: E402
from kontrola_znaku import ChybaEvidence, jednotky, nacti_evidenci, zkontroluj  # noqa: E402

TYPST = os.environ.get("TYPST", "typst")
MA_NASTROJE = all(shutil.which(n) for n in (TYPST, "pdftotext", "pdftocairo", "pdfinfo"))
RODY = barvy_rodu((SAZBA / "sablona.typ").read_text(encoding="utf-8"))

ODSTAVEC = ("Chalupník byl majitel chalupy s nejvýš dvaceti korci polí, o stupeň níž než sedlák, který držel grunt s polem "
            "a potahem. Oba svědci, chalupník a soused z téže vsi, se místo podpisu podepsali třemi křížky. ")

VSECHNY_PRVKY = f"""::: cast Z poddaných občané
mapa: zastupny-obrazek.png
fakt: Stát | Rakouské císařství, od roku 1867 Rakousko-Uhersko.
fakt: Panovník | František Josef I., vládl 1848–1916.
fakt: Peníze a řeč | Zlatý, od roku 1892 koruna.
:::

# Vřesník

*Tři Josefové a jedno pole*

rod: rod-2

::: cesta
Jiří Lelek 1740
⚭ Anna Nálevková 1745
Josef Lelek 1769
Autor Knihy RRRR
:::

## Ves pod lesem

::: znak zastupny-obrazek.png | Znak obce, udělen 1998
Lelkové žili ve Vřesníku nejpozději od šedesátých let 18. století.[^a] {ODSTAVEC * 3}

[^a]: Kniha narozených farnosti, 1768.

::: glosa Chalupník
Majitel chalupy s nejvýš dvaceti korci polí.
:::

{ODSTAVEC * 3}

::: vypravi
Babička říkala, že pole u lesa bylo nejhorší ve vsi.
:::

::: citat
orig: „Pod: Mlad: chalup:“
cs: Poddaný, mládenec, chalupník.
pramen: Kniha oddaných 1792, staročesky
:::

{ODSTAVEC * 2}

::: ramecek Míry a peníze
sáh | 1,9 metru
korec | 800 čtverečních sáhů, tedy 0,29 hektaru
Chalupník měl nejvýš dvacet korců.
:::

{ODSTAVEC * 6}

{ODSTAVEC * 6}

::: rodinny-list
muz: Josef Lelek | * 26. 2. 1806 Vřesník, chalupník
zena: Anna Heligrová | * 21. 11. 1829 Votuz č. 10
snatek: 20. 1. 1850 Lázně Bělohrad
dum: Vřesník č. 26
dite: Josef | * 1854
dite: Anna | * 1856
:::

::: osa
1848 | Zrušeno poddanství a robota.
rodina 1850 | Josef Lelek se žení potřetí.
1868 | Všeobecná branná povinnost.
:::

{ODSTAVEC * 2}

::: vineta
"""


def rukopis(telo: str) -> str:
    return "# Kapitola\n\nPrvní odstavec kapitoly.\n\n" + telo


class PrevodZnacek(unittest.TestCase):
    """Každá značka rukopisu dá očekávané volání funkce šablony."""

    def test_kapitola_s_podtitulem_a_rodem(self):
        typ = preved("# Vřesník\n\n*Tři Josefové*\n\nrod: rod-2\n\nLelkové žili ve Vřesníku dlouho.\n", RODY)
        self.assertIn('#kapitola([#"Vřesník"], podtitul: [#"Tři Josefové"], rod: "rod-2")', typ)
        self.assertNotIn("\n= ", typ)

    def test_prvni_odstavec_kapitoly_nese_iniciala_a_tri_slova(self):
        typ = preved("# Vřesník\n\nLelkové žili ve Vřesníku dlouho.\n\nDruhý odstavec.\n", RODY)
        self.assertIn('#iniciala("Lelkové žili ve", [#" "#"Vřesníku dlouho."])', typ)
        self.assertEqual(typ.count("#iniciala("), 1)

    def test_kapitalky_nekonci_predlozkou(self):
        typ = preved("# A\n\nOd patentu z 1. listopadu platilo.\n", RODY)
        self.assertIn('#iniciala("Od patentu", [#" "#"z\u00a01. listopadu platilo."])', typ)

    def test_citat(self):
        typ = preved(rukopis("::: citat\norig: „Pod: Mlad:“\ncs: Poddaný, mládenec.\npramen: Kniha oddaných 1792\n:::\n"), RODY)
        self.assertIn('#citat([#"„Pod: Mlad:“"], preklad: [#"Poddaný, mládenec."], pramen: [#"Kniha oddaných 1792"])', typ)

    def test_citat_bez_originalu_je_chyba(self):
        with self.assertRaisesRegex(ChybaRukopisu, "chybí řádek „orig:“"):
            preved(rukopis("::: citat\ncs: Jen překlad.\n:::\n"), RODY)

    def test_ramecek_s_tabulkou_a_odstavcem(self):
        typ = preved(rukopis("::: ramecek Míry a peníze\nsáh | 1,9 metru\nkorec | 0,29 hektaru\nPoznámka pod tabulkou.\n:::\n"), RODY)
        self.assertIn('#ramecek([#"Míry a\u00a0peníze"])[#ramecek_tabulka((([#"sáh"], [#"1,9 metru"],), '
                      '([#"korec"], [#"0,29 hektaru"],), ))#parbreak()#"Poznámka pod tabulkou."]', typ)

    def test_rodinny_list(self):
        typ = preved(rukopis("::: rodinny-list\nmuz: Josef Lelek | * 1806\nzena: Anna Heligrová\nsnatek: 1850 Lázně Bělohrad\n"
                             "dum: Vřesník č. 26\ndite: Josef | * 1854\ndite: Anna\n:::\n"), RODY)
        self.assertIn('#rodinny_list([#"Josef Lelek"#linebreak()#"* 1806"], [#"Anna Heligrová"], '
                      'snatek: [#"1850 Lázně Bělohrad"], dum: [#"Vřesník č.\u00a026"], '
                      'deti: ([#"Josef"#", "#"* 1854"], [#"Anna"],))', typ)

    def test_glosa_s_heslem_bez_hesla_a_vypravi(self):
        typ = preved(rukopis("Odstavec.\n\n::: glosa Chalupník\nMajitel chalupy.\n:::\n\n::: glosa\nBez hesla.\n:::\n\n"
                             "::: vypravi\nBabička říkala.\n:::\n"), RODY)
        self.assertIn('#glosa(heslo: [#"Chalupník"])[#"Majitel chalupy."]#glosa[#"Bez hesla."]#vypravi[#"Babička říkala."]'
                      '#"Odstavec."', typ)

    def test_osa(self):
        typ = preved(rukopis("::: osa\n1848 | Zrušeno poddanství.\nrodina 1850 | Josef se žení.\n:::\n"), RODY)
        self.assertIn('#osa(((rok: "1848", text: [#"Zrušeno poddanství."], rodina: false), '
                      '(rok: "1850", text: [#"Josef se žení."], rodina: true),))', typ)

    def test_cesta(self):
        typ = preved(rukopis("::: cesta\nJiří Lelek 1740\n⚭ Anna Nálevková 1745\nAutor Knihy RRRR\n:::\n"), RODY)
        self.assertIn('#cesta(([#"Jiří Lelek 1740"], ("⚭", [#"Anna Nálevková 1745"]), [#"Autor Knihy RRRR"],))', typ)

    def test_cast(self):
        typ = preved("::: cast Z poddaných občané\nmapa: obr/mapa.svg\nfakt: Stát | Rakousko.\nfakt: Panovník | František Josef I.\n"
                     ":::\n\n# Kapitola\n\nText.\n", RODY)
        self.assertIn('#cast([#"Z\u00a0poddaných občané"], mapa: "/obr/mapa.svg", '
                      'fakta: (([#"Stát"], [#"Rakousko."]), ([#"Panovník"], [#"František Josef I."]), ))', typ)

    def test_cast_s_ctyrmi_udaji_je_chyba(self):
        with self.assertRaisesRegex(ChybaRukopisu, "nejvýš tři"):
            preved("::: cast X\nfakt: a | b\nfakt: c | d\nfakt: e | f\nfakt: g | h\n:::\n", RODY)

    def test_vineta_a_znak(self):
        typ = preved(rukopis("::: vineta\n\n::: vineta obr/lipa.svg\n\n::: znak obr/znak.png | Znak obce, od roku 1998\n"), RODY)
        self.assertIn("#vineta()\n", typ)
        self.assertIn('#vineta(znak: "/obr/lipa.svg")\n', typ)
        self.assertIn('#znak("/obr/znak.png", [#"Znak obce, od roku 1998"])\n', typ)

    def test_neznama_znacka_zastavi_prevod_s_cislem_radku(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"^Řádek 5: neznámá značka „::: tabulka“"):
            preved(rukopis("::: tabulka\na | b\n:::\n"), RODY)

    def test_neuzavreny_blok_hlasi_radek(self):
        with self.assertRaisesRegex(ChybaRukopisu, r"Řádek 5: blok „::: ramecek“ není uzavřený"):
            preved(rukopis("::: ramecek Nadpis\na | b\n"), RODY)

    def test_rod_mimo_barvy_rodu_vypise_povolena_jmena(self):
        with self.assertRaises(ChybaRukopisu) as e:
            preved("# Vřesník\n\nrod: lelkovi\n\nText.\n", RODY)
        self.assertIn("„lelkovi“ není v BARVY_RODU", str(e.exception))
        for jmeno in RODY:
            self.assertIn(jmeno, str(e.exception))

    def test_dva_ramecky_v_kapitole_projdou_prevodem(self):
        typ = preved(rukopis("::: ramecek První\na | b\n:::\n\nText.\n\n::: ramecek Druhý\nc | d\n:::\n"), RODY)
        self.assertEqual(typ.count("#ramecek("), 2)

    def test_obdobi_v_hlavicce_kapitoly_se_nesazi(self):
        typ = preved("# Kapitola\n\n*Podtitul*\n\nrod: rod-2\nobdobi: 1780–1848\n\nPrvní odstavec.\n", RODY)
        self.assertNotIn("obdobi", typ)
        self.assertNotIn("1780", typ)
        self.assertIn('#iniciala("První odstavec.", [])', typ)

    def test_obrazek_plovouci_a_ukotveny(self):
        typ = preved(rukopis("![Mapa](mapa.svg){sirka=170mm}\n\n![Mapa](mapa.svg){sirka=170mm plovouci=ne}\n"), RODY)
        self.assertIn('#obrazek("/mapa.svg", 170.0mm)[#"Mapa"]', typ)
        self.assertIn('#obrazek("/mapa.svg", 170.0mm, plovouci: false)[#"Mapa"]', typ)

    def test_neznamy_atribut_obrazku_je_chyba_s_cislem_radku(self):
        for atributy in ("sirka=170mm plovoucí=ne", "sirka=170mm plovouci=false", "sirka=170 plovouci=ne", "výška=80mm"):
            with self.subTest(atributy=atributy), self.assertRaisesRegex(ChybaRukopisu, r"^Řádek 5: .*sirka=<číslo>mm"):
                preved("# Kapitola\n\nPrvní odstavec.\n\n![Mapa](mapa.svg){" + atributy + "}\n", RODY)

    def test_obdobi_mimo_hlavicku_je_chyba(self):
        with self.assertRaisesRegex(ChybaRukopisu, "Řádek 4: „obdobi: 1780–1848“ patří hned pod název"):
            preved("# Kapitola\n\nPrvní odstavec\nobdobi: 1780–1848\n", RODY)

    def test_vychozi_rody_jsou_obecna_jmena(self):
        self.assertEqual(list(RODY), [f"rod-{n}" for n in range(1, 9)] + ["neutral"])
        self.assertEqual(RODY["neutral"], "#4a443a")

    def test_barvy_rodu_jsou_rozlisitelne(self):
        """Žádné dva rody (ani rod a neutral) nemají stejnou nebo skoro stejnou barvu (vzdálenost v RGB aspoň 25)."""
        def rgb(h):
            return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
        jmena = list(RODY)
        for i, a in enumerate(jmena):
            for b in jmena[i + 1:]:
                vzdalenost = sum((x - y) ** 2 for x, y in zip(rgb(RODY[a]), rgb(RODY[b]))) ** 0.5
                self.assertGreaterEqual(vzdalenost, 25, f"{a} {RODY[a]} a {b} {RODY[b]} jsou k nerozeznání")


class DnesniUkazka(unittest.TestCase):
    """Rukopis ukazka.md ze 1. 12. 2026 dá stejný převod jako před řádem prvků, kromě nových funkcí kapitola a iniciala."""

    def test_stejny_vystup_krome_novych_funkci(self):
        data = SAZBA / "test_data"
        novy = preved((data / "ukazka-1-12-2026.md").read_text(encoding="utf-8"), RODY).splitlines()
        stary = (data / "ukazka-1-12-2026-puvodni.typ").read_text(encoding="utf-8").splitlines()
        kapitola = [r for r in novy if r.startswith("#kapitola(")]
        iniciala = [r for r in novy if r.startswith("#iniciala(")]
        self.assertEqual(len(kapitola), 1)
        self.assertEqual(len(iniciala), 1)
        nadpis = [r for r in stary if r.startswith("= ")]
        podtitul = [r for r in stary if r.startswith("#podtitul[")]
        self.assertEqual(kapitola[0], f"#kapitola([{nadpis[0][2:]}], podtitul: [{podtitul[0][len('#podtitul['):-1]}])")
        # bez nových funkcí: starý výstup bez nadpisu, podtitulu (a prázdného řádku za ním) a prvního odstavce
        i_pod = stary.index(podtitul[0])
        prvni = next(r for r in stary[i_pod + 1:] if r and not r.startswith("="))
        zbytek_stary = [r for k, r in enumerate(stary) if r not in (nadpis[0], podtitul[0], prvni) and k != i_pod + 1]
        zbytek_novy = [r for r in novy if r not in (kapitola[0], iniciala[0])]
        self.assertEqual(zbytek_novy, zbytek_stary)
        # iniciála nese týž text jako starý první odstavec
        m = re.fullmatch(r'#iniciala\("([^"]*)", \[#"( |\u00a0)"(.*)\]\)', iniciala[0])
        self.assertIsNotNone(m)
        self.assertEqual(f'#"{m.group(1)}{m.group(2)}' + m.group(3)[2:], prvni)


class Vineta(unittest.TestCase):
    def test_vineta_je_vlasova_linka(self):
        """Zúžené linky viněty: nejsilnější místo 0,15–0,2 mm při šířce 72 mm (viewBox 72 = 72 mm)."""
        svg = (SAZBA / "vineta.svg").read_text(encoding="utf-8")
        self.assertIn('viewBox="0 0 72 8"', svg)
        polygony = re.findall(r'points="([^"]+)"', svg)
        self.assertEqual(len(polygony), 2)
        for p in polygony:
            body = [tuple(map(float, b.split(","))) for b in p.split()]
            sila = max(y for _, y in body) - min(y for _, y in body)
            self.assertTrue(0.15 <= sila <= 0.2, f"viněta {sila} mm")
        self.assertNotIn("<image", svg)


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
        self.assertGreaterEqual(sum(len(z) for _, _, z in jednotky(md)), 1)

    def test_prikazova_radka_vraci_1_pri_chybe(self):
        with tempfile.TemporaryDirectory() as d:
            md = Path(d) / "kapitola.md"
            md.write_text("# K\n\n::: znak neznamy.svg | Znak\n", encoding="utf-8")
            vysledek = subprocess.run([sys.executable, str(SAZBA / "kontrola_znaku.py"), str(SAZBA / "znaky-vzor.json"), str(md)],
                                      capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout + vysledek.stderr)
        self.assertIn("1 chyb", vysledek.stdout)


@unittest.skipUnless(MA_NASTROJE, "chybí typst, pdftotext nebo pdftocairo – testy sazby PDF přeskočeny")
class SazbaPdf(unittest.TestCase):
    """Sazba v kopii složky sazba/ a měření hotového PDF (mereni.py)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name) / "sazba"
        shutil.copytree(SAZBA, self.d, ignore=shutil.ignore_patterns("__pycache__", "test_data", "*.pdf"))

    def tearDown(self):
        self.tmp.cleanup()

    def sazej(self, kapitola_typ: str, kniha: str = "kniha") -> subprocess.CompletedProcess:
        (self.d / "kapitola.typ").write_text(kapitola_typ, encoding="utf-8")
        (self.d / "kniha.typ").write_text(f'#import "sablona.typ": *\n#show: {kniha}\n#include "kapitola.typ"\n', encoding="utf-8")
        typst = [TYPST, "compile", "--root", str(self.d), str(self.d / "kniha.typ")]
        for prikaz in (typst + [str(self.d / "kniha.pdf")],
                       typst[:2] + ["--input", "bez-obrazku=1"] + typst[2:] + [str(self.d / "bez.pdf")]):
            subprocess.run(prikaz, check=True, capture_output=True, text=True)
        for stitek, soubor in (("glosa-sazba", "glosy.json"), ("obr-sazba", "obr.json")):
            vystup = subprocess.run([TYPST, "eval", "--root", str(self.d), "--in", str(self.d / "kniha.typ"),
                                     f"query(<{stitek}>).map(it => it.value)"], check=True, capture_output=True, text=True)
            (self.d / soubor).write_text(vystup.stdout, encoding="utf-8")
        return subprocess.run([sys.executable, str(self.d / "mereni.py"), str(self.d / "kniha.pdf"), str(self.d / "glosy.json"),
                               str(self.d / "obr.json"), "--bez-obrazku", str(self.d / "bez.pdf")],
                              capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})

    def test_rukopis_se_vsemi_prvky_projde_merenim(self):
        typ = preved(VSECHNY_PRVKY, RODY)
        for funkce in ("kapitola", "iniciala", "cast", "cesta", "znak", "glosa", "vypravi", "citat", "ramecek",
                       "rodinny_list", "osa", "vineta"):
            self.assertIn(f"#{funkce}", typ)
        vysledek = self.sazej(typ)
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertIn("Nic nepřetéká", vysledek.stdout)
        self.assertRegex(vysledek.stdout, r"rámečků 2 \(nejvíc na straně 1\)")
        self.assertRegex(vysledek.stdout, r"ploch s výplní 0")

    def test_barva_knihy_plati_v_kapitole_bez_rodu(self):
        typ = preved("# Kapitola\n\n" + ODSTAVEC * 6 + "\n\n::: ramecek Nadpis\na | b\n:::\n\n::: glosa Heslo\nText.\n:::\n", RODY)
        vysledek = self.sazej(typ, kniha='kniha.with(rod: "rod-3")')
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        self.assertRegex(vysledek.stdout, r"barvy: INKOUST, LINKA, SEDA, rod-3\n")

    def test_cast_za_barevnou_kapitolou_ma_barvu_knihy(self):
        typ =preved("# Kapitola\n\nrod: rod-2\n\n" + ODSTAVEC * 4 + "\n\n::: cast Další část\nfakt: Stát | Rakousko.\n:::\n", RODY)
        vysledek = self.sazej(typ, kniha='kniha.with(rod: "rod-3")')
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        povolene = paleta((self.d / "sablona.typ").read_text(encoding="utf-8"))
        posledni = strany_svg(str(self.d / "bez.pdf"))[-1]
        barvy = {nazev_barvy(styl["fill"], povolene) for druh, _, styl, _ in prvky_strany(posledni) if druh == "glyf"}
        self.assertIn("rod-3", barvy)
        self.assertNotIn("rod-2", barvy)

    def test_znak_rodu_ve_vinete_ma_barvu_rodu(self):
        """Znak SVG kreslený `currentColor` dostane ve vinětě barvu rodu kapitoly (bod 9: jiná barva v sazbě není)."""
        (self.d / "znak-rodu.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10" width="10" '
                                              'height="10"><path d="M1 1 H9 V9 H1 Z" fill="currentColor"/></svg>',
                                              encoding="utf-8")
        typ = preved("# Kapitola\n\nrod: rod-2\n\n" + ODSTAVEC + "\n\n::: vineta znak-rodu.svg\n", RODY)
        vysledek = self.sazej(typ)
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        povolene = paleta((self.d / "sablona.typ").read_text(encoding="utf-8"))
        vyplne = {nazev_barvy(styl["fill"], povolene) for druh, _, styl, _ in prvky_strany(strany_svg(str(self.d / "kniha.pdf"))[0])
                  if druh == "cesta" and styl.get("fill") not in (None, "none")}
        self.assertIn("rod-2", vyplne)
        self.assertFalse([b for b in vyplne if b not in povolene], vyplne)

    def test_ukotveny_obrazek_ma_odstup_popisku_od_textu(self):
        """`plovouci=ne`: popisek se nesmí dotknout textu pod ním (figura bez placement nemá clearance)."""
        typ = preved("# Kapitola\n\n" + ODSTAVEC + "\n\n## Oddíl\n\n"
                     "![Popisek obrázku končí slovem Konecpopisku](zastupny-obrazek.png){sirka=100mm plovouci=ne}\n\n"
                     "Zacatektextu pod obrázkem pokračuje dál.\n", RODY)
        vysledek = self.sazej(typ)
        self.assertEqual(vysledek.returncode, 0, vysledek.stdout + vysledek.stderr)
        bbox = subprocess.run(["pdftotext", "-bbox", str(self.d / "kniha.pdf"), "-"], check=True,
                              capture_output=True, text=True).stdout
        slova = {m.group(5): (float(m.group(2)), float(m.group(4))) for m in
                 re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]+)</word>', bbox)}
        mezera = slova["Zacatektextu"][0] - slova["Konecpopisku"][1]
        self.assertGreaterEqual(mezera, 8.0, f"mezera popisek–text {mezera:.1f} pt")

    def test_podbarveny_ramecek_s_linkou_zleva_neprojde(self):
        """Past z řádu (bod 2): podbarvený rámeček se silnější linkou zleva – pomocná šablona ho vyrobí, měření ho chytí."""
        telo = (ODSTAVEC * 8) + "\n\n"
        typ = ('#import "sablona.typ": *\n#kapitola([Past])\n' + telo
               + '#block(width: 100%, fill: rgb("#f3eee4"), stroke: (left: 1mm + rgb("#7a2e2e")), inset: 3mm)[Podbarvený rámeček.]\n\n'
               + telo)
        vysledek = self.sazej(typ)
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertIn("plocha s výplní", vysledek.stdout)
        self.assertIn("mimo paletu", vysledek.stdout)

    def test_dva_ramecky_na_jedne_strane_neprojdou(self):
        typ = preved(rukopis("::: ramecek První\na | b\n:::\n\nKrátký text.\n\n::: ramecek Druhý\nc | d\n:::\n"), RODY)
        vysledek = self.sazej(typ)
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertIn("2 rámečky", vysledek.stdout)

    def test_silnejsi_linka_neprojde(self):
        typ = ('#import "sablona.typ": *\n#kapitola([Linka])\n' + ODSTAVEC * 8
               + '\n\n#line(length: 50mm, stroke: 0.5mm + INKOUST)\n\n' + ODSTAVEC * 4)
        vysledek = self.sazej(typ)
        self.assertEqual(vysledek.returncode, 1, vysledek.stdout)
        self.assertIn("má být vlasová", vysledek.stdout)


if __name__ == "__main__":
    unittest.main()

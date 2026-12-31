#!/usr/bin/env python3
"""Měření hotového PDF knihy: písmo, velikost hlavního textu, přetékání a řád čárové grafiky.

Písmo: `pdffonts` – Iowan Old Style (Mac), nebo náhradní Libertinus Serif (sestav.sh ho zvolí, když Mac písma chybí).
Velikost písma: nejčastější výška slova z `pdftotext -bbox` dělená poměrem výška/velikost daného písma. Poměry jsou změřené
1. 12. 2026 na ukázce (hlavní text 10,6 b.): Iowan Old Style 14,47 / 10,6 = 1,365; Libertinus Serif 12,08 / 10,6 = 1,14
(sedí s měřením 18. 11. 2026: 11 b. → 12,54 b.). Obecné „0,9 × velikost“ pro tato písma neplatí. Nejčastější velikost nemusí být
hlavní text (letopis, fotografie, krátká strana): s `--kapitola` se proto porovná, kolik slov mají v rukopisu odstavce a kolik
jich v PDF vyšlo v 10,6 b. (originály citací se odečtou, sází se stejně velké); méně než polovina = chyba.
Přetékání: každé slovo leží v sazebním obrazci strany (A4: lichá strana x 24–194 mm, sudá 16–186 mm, y 17–281 mm; u formátu
se spadávkou se obrazec posune o spadávku, rozměry se čtou ze slovníku FORMATY v sablona.typ); výjimkou je
číslo strany dole a interpunkce visící na konci řádku. Svisle se měří střed rámečku slova: pdftotext dává rámeček přes celou
výšku řádku písma, takže dolní hrana posledního řádku smí okraj přesáhnout o necelý milimetr i ve vzoru (ukázka podoby, s. 10).
Strana je v šabloně blok pevné výšky, takže přetečení se neprojeví další stranou – projeví se textem pod spodním okrajem;
proto se měří poloha slov a obdélníků obrázků (výřez se měří po ořezu, ne celý snímek).

Obrázky, čárová grafika, výplně a barvy se měří na druhé sazbě téhož rukopisu, kde šablona místo obrázků a ikon nechala jen
obdélník ve značkovací barvě ZNACKA_OBRAZKU a stranu nepodbarvila (`typst compile --input bez-obrazku=1`). PDF se převede na SVG
(`pdftocairo -svg`) a čte se každý tah a výplň mimo glyfy písma:
- na straně nejvýš jeden rámeček (obdélník tažený linkou ze všech stran: rámeček nebo rodinný list) o síle 0,25 mm,
- výplně jen jako linky (užší než 0,5 mm) nebo drobné značky do 5,5 mm (čtverečky barev rodů, špendlíky, čísla v popiscích);
  větší plocha s výplní = podbarvení, které řád knihy nepovoluje,
- síly linek jen ze stylu ukázky: 0,2 / 0,25 / 0,3 / 0,4 / 0,45 mm (± 0,02),
- barvy textu, linek a výplní jen z palety šablony: BARVY_RODU, INKOUST, SEDA, POPIS, UDAJE, LINKA, BILA (čte se ze sablona.typ).

Strana s hlavičkou `okraje: suda|licha` má okraje podle ní; měření je zná z převedeného rukopisu (`--kapitola`).

Použití: python3 mereni.py <kniha.pdf> --bez-obrazku <kniha-bez-obrazku.pdf> [--sablona <sablona.typ>] [--kapitola <kapitola.typ>]
Formát strany: proměnná prostředí FORMAT (bez ní nebo prázdná = a4; sestav.sh ji předá), musí být stejný jako při sazbě.
Návratový kód 1 = něco přetéká, hlavní text nevyšel 10,6 b., PDF má jiný formát nebo sazba porušuje řád prvků.
"""

import argparse
import collections
import math
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from md_na_typst import ChybaRukopisu, barva, barvy_rodu, formaty, nacti_text

MM = 72 / 25.4
POMER_VYSKA = {"Iowan Old Style": 14.47 / 10.6, "Libertinus Serif": 12.08 / 10.6}
VELIKOST = 10.6
TOLERANCE = 0.6 / MM   # mm
OBRAZEK_TOL = 0.5      # mm: pdftocairo zmenšuje stranu v SVG o 0,12 % (na konci strany 0,3 mm)
PRESAH = 1.2           # mm: Typst nechává čárku, tečku a pomlčku na konci řádku přesahovat do okraje
KONCOVE = ",.;:-–­“”)!?"
SVG = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}href"
SILY = (0.2, 0.25, 0.3, 0.4, 0.45)
SILA_TOL = 0.02
RAMECEK = 0.25
TENKA_VYPLN = 0.5      # mm: výplň užší než tohle je linka
ZNACKA = 5.5           # mm: drobná značka (čtvereček barvy, špendlík)
BARVA_TOL = 1.0


def sazebni_obrazec(rozmer: tuple) -> dict:
    """Sazební obrazec strany v mm podle formátu (šířka a výška ořezu, spadávka): okraje se měří od ořezu, spadávka se přičte."""
    sirka, vyska, sp = rozmer
    return {"y": (17 + sp, vyska - 16 + sp), "licha": (24 + sp, sirka - 16 + sp), "suda": (16 + sp, sirka - 24 + sp)}


OBRAZEC_A4 = sazebni_obrazec((210, 297, 0))


def pismo(pdf: str) -> str:
    """Písmo hlavního textu podle vložených písem PDF."""
    vystup = subprocess.run(["pdffonts", pdf], capture_output=True, text=True, check=True).stdout
    if "LibertinusSerif" in vystup:
        return "Libertinus Serif"
    if "IowanOldStyle" in vystup:
        return "Iowan Old Style"
    raise SystemExit(f"V PDF není Iowan Old Style ani Libertinus Serif – sázelo se jiným písmem:\n{vystup}")


def slova(pdf: str) -> list:
    xml = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True, check=True).stdout
    vysledek, strana = [], 0
    for radek in xml.splitlines():
        if "<page " in radek:
            strana += 1
        m = re.search(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*)</word>', radek)
        if m:
            x0, y0, x1, y1 = (float(v) / MM for v in m.groups()[:4])
            vysledek.append((strana, x0, y0, x1, y1, m.group(5)))
    return vysledek


def okraje_stran(kapitola_typ: str) -> dict:
    """Okraje stran z převedeného rukopisu (`#strana(true|false, …)` v pořadí): {pořadí strany v PDF: sudá}."""
    return {i: m == "true" for i, m in enumerate(re.findall(r'^#strana\((true|false), "', kapitola_typ, re.M), 1)}


def mimo_obrazec(sl: list, cisla_stran: dict, sude: dict = None, obrazec: dict = OBRAZEC_A4) -> list:
    """Slova mimo sazební obrazec; cisla_stran = {pořadí strany v PDF: tištěné číslo}; sude = okraje_stran()
    (bez něj se sudost bere z čísla strany); obrazec = sazebni_obrazec() zvoleného formátu."""
    chyby = []
    nahore, dole = obrazec["y"]
    for s in sl:
        strana, x0, y0, x1, y1, text = s
        cislo = cisla_stran.get(strana, strana)
        if y0 > dole and text == str(cislo):
            continue                                    # číslo strany dole
        suda = sude[strana] if sude and strana in sude else cislo % 2 == 0
        lx, px = obrazec["suda" if suda else "licha"]
        presah = PRESAH if text and text[-1] in KONCOVE else TOLERANCE
        stred = (y0 + y1) / 2   # rámeček slova od pdftotext je celý řádek písma; přetečení = střed řádku za okrajem
        if x0 < lx - TOLERANCE or x1 > px + presah or stred < nahore or stred > dole:
            chyby.append(f"strana {cislo}: slovo „{text}“ x {x0:.1f}–{x1:.1f} mm, y {y0:.1f}–{y1:.1f} mm leží mimo "
                         f"sazební obrazec (x {lx:g}–{px:g}, y {nahore:g}–{dole:g} mm)")
    return chyby


def cisla_stran(sl: list, obrazec: dict = OBRAZEC_A4) -> dict:
    """Tištěné číslo každé strany: poslední slovo pod spodním okrajem složené jen z číslic."""
    cisla = {}
    for strana, _, y0, _, _, text in sl:
        if y0 > obrazec["y"][1] and text.isdigit():
            cisla[strana] = int(text)
    return cisla


# --- čárová grafika, výplně a barvy (sazba bez obrázků) ------------------------------------------------------
def paleta(sablona: str) -> dict:
    """Povolené barvy: jméno → (r, g, b) v 0–255."""
    jmena = dict(barvy_rodu(sablona))
    jmena.update({k: barva(sablona, k) for k in ("INKOUST", "SEDA", "POPIS", "UDAJE", "LINKA", "BILA")})
    return {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in jmena.items()}


def rgb(hodnota: str) -> tuple:
    """Barva z SVG od pdftocairo: rgb(47.8%, 18%, 18%) nebo #rrggbb → (r, g, b) v 0–255."""
    if hodnota.startswith("#") and len(hodnota) == 7:
        return tuple(int(hodnota[i:i + 2], 16) for i in (1, 3, 5))
    m = re.fullmatch(r"rgb\(\s*([\d.]+)%\s*,\s*([\d.]+)%\s*,\s*([\d.]+)%\s*\)", hodnota)
    if not m:
        raise ValueError(f"Barvu „{hodnota}“ z SVG neumím přečíst – doplň formát do mereni.py (funkce rgb).")
    return tuple(float(x) * 255 / 100 for x in m.groups())


def nazev_barvy(hodnota: str, povolene: dict) -> str:
    """Jméno barvy z palety, nebo None."""
    c = rgb(hodnota)
    for jmeno, p in povolene.items():
        if all(abs(a - b) <= BARVA_TOL for a, b in zip(c, p)):
            return jmeno
    return None


def matice(transform: str) -> tuple:
    """SVG transform → (a, b, c, d, e, f). pdftocairo píše matrix(); translate a scale pro jistotu."""
    if not transform:
        return (1, 0, 0, 1, 0, 0)
    m = re.fullmatch(r"\s*(matrix|translate|scale)\(([^)]*)\)\s*", transform)
    if not m:
        raise ValueError(f"Transformaci „{transform}“ neumím – doplň ji do mereni.py (funkce matice).")
    cisla = [float(x) for x in re.split(r"[\s,]+", m.group(2).strip())]
    if m.group(1) == "matrix":
        return tuple(cisla)
    if m.group(1) == "translate":
        return (1, 0, 0, 1, cisla[0], cisla[1] if len(cisla) > 1 else 0)
    return (cisla[0], 0, 0, cisla[1] if len(cisla) > 1 else cisla[0], 0, 0)


def nasob(m: tuple, n: tuple) -> tuple:
    """m × n: nejdřív n (vnitřní prvek), pak m (rodič)."""
    a, b, c, d, e, f = m
    a2, b2, c2, d2, e2, f2 = n
    return (a * a2 + c * b2, b * a2 + d * b2, a * c2 + c * d2, b * c2 + d * d2, a * e2 + c * f2 + e, b * e2 + d * f2 + f)


def body_cesty(d: str) -> tuple:
    """Body cesty (koncové i řídicí) a příznak, zda má křivky."""
    tokeny = re.findall(r"[MLCZmlcz]|-?[\d.]+(?:e-?\d+)?", d)
    cisla = [float(t) for t in tokeny if t not in "MLCZmlcz"]
    if any(t in "mlc" for t in tokeny):
        raise ValueError("Relativní příkazy cesty v SVG mereni.py nečte – pdftocairo je nepíše; zkontroluj verzi Poppleru.")
    return list(zip(cisla[0::2], cisla[1::2])), "C" in tokeny


def prvky_strany(strana) -> list:
    """Kreslicí prvky jedné strany SVG (mimo <defs>) s barvou, tahem a maticí zděděnými od rodičů."""
    vysledek = []

    def projdi(el, ctm, styl):
        tag = el.tag.removeprefix(SVG)
        if tag in ("defs", "clipPath", "mask", "symbol"):
            return
        styl = dict(styl)
        for k in ("fill", "stroke", "stroke-width"):
            if el.get(k) is not None:
                styl[k] = el.get(k)
        for kus in (el.get("style") or "").split(";"):
            if ":" in kus:
                k, v = (x.strip() for x in kus.split(":", 1))
                if k in ("fill", "stroke", "stroke-width"):
                    styl[k] = v
        ctm = nasob(ctm, matice(el.get("transform")))
        if tag == "path":
            vysledek.append(("cesta", ctm, styl, el.get("d", "")))
        elif tag == "use":
            druh = "glyf" if (el.get(XLINK) or el.get("href") or "").startswith("#glyph") else "obrazek"
            vysledek.append((druh, ctm, styl, None))
        elif tag == "image":
            vysledek.append(("obrazek", ctm, styl, None))
        elif tag not in ("g", "page", "pageSet", "svg", "title", "desc"):
            vysledek.append(("jine:" + tag, ctm, styl, None))
        for dite in el:
            projdi(dite, ctm, styl)
    projdi(strana, (1, 0, 0, 1, 0, 0), {"fill": "#000000"})
    return vysledek


def strany_svg(pdf: str) -> list:
    svg = subprocess.run(["pdftocairo", "-svg", pdf, "-"], capture_output=True, check=True).stdout
    koren = ET.fromstring(svg)
    strany = koren.findall(f".//{SVG}page")
    return strany if strany else [koren]


def grafika(pdf: str, povolene: dict, cisla: dict, znacka_obrazku: str) -> tuple:
    """Kontrola řádu prvků na PDF bez obrázků → (chyby, souhrn, obrázky). Obdélník vyplněný barvou znacka_obrazku je místo
    obrázku nebo ikony: do výplní se nepočítá a vrací se jako (pořadí strany, x0, y0, x1, y1) v mm."""
    chyby, souhrn, obrazky = [], collections.Counter(), []
    barvy_v_sazbe = set()
    znacka = {"obrázek": rgb(znacka_obrazku)}
    for poradi, strana in enumerate(strany_svg(pdf), 1):
        cislo = cisla.get(poradi, poradi)
        ramecky = []

        def barva_ok(hodnota, co):
            if hodnota in (None, "none"):
                return
            jmeno = nazev_barvy(hodnota, povolene)
            if jmeno is None:
                chyby.append(f"strana {cislo}: {co} má barvu {hodnota} mimo paletu šablony")
            else:
                barvy_v_sazbe.add(jmeno)

        for druh, ctm, styl, d in prvky_strany(strana):
            if druh == "glyf":
                barva_ok(styl.get("fill"), "text")
                continue
            if druh != "cesta":
                chyby.append(f"strana {cislo}: v sazbě bez obrázků zůstal prvek „{druh}“ – šablona ho nenahradila prázdným místem")
                continue
            body, krivky = body_cesty(d)
            if not body:
                continue
            a, b, c, dd, e, f = ctm
            xy = [((a * x + c * y + e) / MM, (b * x + dd * y + f) / MM) for x, y in body]
            xs, ys = [p[0] for p in xy], [p[1] for p in xy]
            sirka, vyska = max(xs) - min(xs), max(ys) - min(ys)
            rohy = {(round(x, 2), round(y, 2)) for x, y in xy}
            obdelnik = (not krivky and len(rohy) == 4 and len({x for x, _ in rohy}) == 2 and len({y for _, y in rohy}) == 2)
            fill, stroke = styl.get("fill", "#000000"), styl.get("stroke", "none")
            if fill != "none" and nazev_barvy(fill, znacka):
                obrazky.append((poradi, min(xs), min(ys), max(xs), max(ys)))
                continue
            if fill != "none":
                barva_ok(fill, "výplň")
                if min(sirka, vyska) <= TENKA_VYPLN:
                    souhrn["linek"] += 1
                elif max(sirka, vyska) <= ZNACKA:
                    souhrn["značek"] += 1
                else:
                    souhrn["výplně"] += 1
                    chyby.append(f"strana {cislo}: plocha s výplní {fill} ({sirka:.1f} × {vyska:.1f} mm na x {min(xs):.0f}, "
                                 f"y {min(ys):.0f} mm) – podbarvení řád nepovoluje")
            if stroke != "none":
                barva_ok(stroke, "linka")
                sila = float(styl.get("stroke-width", "1")) * math.sqrt(abs(a * dd - b * c)) / MM
                if obdelnik and min(sirka, vyska) > ZNACKA:
                    ramecky.append(sila)
                elif krivky and max(sirka, vyska) <= ZNACKA:
                    souhrn["značek"] += 1             # lem špendlíku
                    continue
                else:
                    souhrn["linek"] += 1
                if not any(abs(sila - s) <= SILA_TOL for s in SILY):
                    chyby.append(f"strana {cislo}: linka {sila:.3f} mm – povolené síly jsou {', '.join(map(str, SILY))} mm")
        souhrn["stran"] += 1
        souhrn["rámečků"] += len(ramecky)
        souhrn["nejvíc rámečků na straně"] = max(souhrn["nejvíc rámečků na straně"], len(ramecky))
        if len(ramecky) > 1:
            chyby.append(f"strana {cislo}: {len(ramecky)} rámečky (rámeček nebo rodinný list smí být na straně nejvýš jeden)")
        for sila in ramecky:
            if abs(sila - RAMECEK) > SILA_TOL:
                chyby.append(f"strana {cislo}: obrys rámečku {sila:.3f} mm, má být {RAMECEK} mm")
    souhrn["barvy"] = ", ".join(sorted(barvy_v_sazbe))
    return chyby, souhrn, obrazky


def obrazky_mimo(obrazky: list, cisla_stran: dict, sude: dict = None, obrazec: dict = OBRAZEC_A4) -> list:
    """Obrázky, které přečnívají ze sazebního obrazce; obrazky = obdélníky z grafika(), ostatní jako u mimo_obrazec()."""
    chyby = []
    nahore, dole = obrazec["y"]
    for strana, x0, y0, x1, y1 in obrazky:
        cislo = cisla_stran.get(strana, strana)
        suda = sude[strana] if sude and strana in sude else cislo % 2 == 0
        lx, px = obrazec["suda" if suda else "licha"]
        if x0 < lx - OBRAZEK_TOL or x1 > px + OBRAZEK_TOL or y0 < nahore - OBRAZEK_TOL or y1 > dole + OBRAZEK_TOL:
            chyby.append(f"strana {cislo}: obrázek {x1 - x0:.0f} × {y1 - y0:.0f} mm (x {x0:.1f}–{x1:.1f} mm, y {y0:.1f}–{y1:.1f} mm) "
                         f"přečnívá ze sazebního obrazce (x {lx:g}–{px:g}, y {nahore:g}–{dole:g} mm) – zmenši ho (vyska=, strop:), "
                         f"nebo ho dej na další stranu")
    return chyby


def slov_v_rukopisu(kapitola_typ: str) -> tuple:
    """Kolik slov převedeného rukopisu se sází velikostí hlavního textu: (v odstavcích a iniciálách, v originálech citací)."""
    def slov(kod: str) -> int:
        retezce = re.findall(r'"((?:[^"\\]|\\.)*)"', kod)
        return len(" ".join(retezce).replace("\\u{a0}", " ").split())

    def prvni_argument(kod: str) -> str:
        hloubka, v_retezci, i = 0, False, 0
        while i < len(kod) and (v_retezci or hloubka or kod[i] != ","):
            if v_retezci and kod[i] == "\\":
                i += 1
            elif kod[i] == '"':
                v_retezci = not v_retezci
            elif not v_retezci:
                hloubka += {"(": 1, ")": -1}.get(kod[i], 0)
            i += 1
        return kod[:i]

    radky = kapitola_typ.splitlines()
    zacatek = "citat(rod, "
    return (sum(slov(r) for r in radky if "odsad: " in r),
            sum(slov(prvni_argument(r[len(zacatek):])) for r in radky if r.startswith(zacatek)))


def over_pdf(cesta: str) -> str:
    """Zkontroluje, že soubor jde číst jako PDF, a vrátí výpis pdfinfo; jinak chyba s radou."""
    if not Path(cesta).is_file():
        raise ChybaRukopisu(f"soubor neexistuje: {cesta}")
    vysledek = subprocess.run(["pdfinfo", cesta], capture_output=True, text=True)
    if vysledek.returncode or "Pages:" not in vysledek.stdout:
        raise ChybaRukopisu(f"soubor není platné PDF, vysázej ho znovu: {cesta}")
    return vysledek.stdout


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description="Měření hotového PDF knihy rodu.")
    parser.add_argument("pdf")
    parser.add_argument("--bez-obrazku", required=True,
                        help="PDF téže sazby přeložené s --input bez-obrazku=1 (linky, výplně, barvy)")
    parser.add_argument("--sablona", default=str(Path(__file__).resolve().parent / "sablona.typ"),
                        help="šablona, ze které se čte paleta (výchozí sablona.typ vedle skriptu)")
    parser.add_argument("--kapitola", help="převedený rukopis (.typ z md_na_typst.py): okraje stran s `okraje: suda|licha`")
    try:
        return zmer(parser.parse_args(argv[1:]))
    except ChybaRukopisu as e:
        print(f"CHYBA měření: {e}", file=sys.stderr)
        return 1


def zmer(arg: argparse.Namespace) -> int:
    chybi = [n for n in ("pdfinfo", "pdffonts", "pdftotext", "pdftocairo") if not shutil.which(n)]
    if chybi:
        raise ChybaRukopisu(f"chybí nástroje {', '.join(chybi)} – nainstaluj balík Poppler (macOS: brew install poppler)")
    kapitola = nacti_text(arg.kapitola) if arg.kapitola else None
    sude = okraje_stran(kapitola) if kapitola else None
    sablona = nacti_text(arg.sablona)
    znam = formaty(sablona)
    format_strany = os.environ.get("FORMAT") or "a4"
    if format_strany not in znam:
        raise ChybaRukopisu(f"formát „{format_strany}“ (proměnná FORMAT) v šabloně není; povolené: {', '.join(znam)}")
    obrazec = sazebni_obrazec(znam[format_strany])
    chyby = []
    info = over_pdf(arg.pdf)
    over_pdf(arg.bez_obrazku)
    sl = slova(arg.pdf)
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    jmeno = pismo(arg.pdf)
    print(f"Strany: {pages} ({format_strany}); písmo hlavního textu: {jmeno}")

    v_pdf = [float(x) / MM for x in re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", info).groups()]
    orez_a_spadavka = [strana + 2 * znam[format_strany][2] for strana in znam[format_strany][:2]]
    if any(abs(a - b) > 0.5 for a, b in zip(v_pdf, orez_a_spadavka)):
        print(f"PROBLÉMY:\n  - strana PDF má {v_pdf[0]:.0f} × {v_pdf[1]:.0f} mm, formát {format_strany} má "
              f"{orez_a_spadavka[0]:.0f} × {orez_a_spadavka[1]:.0f} mm – sazbu (--input format=…) i měření (FORMAT=…) "
              f"spusť se stejným formátem")
        return 1

    vysky = collections.Counter(round((s[4] - s[2]) * MM, 2) for s in sl)
    hlavni_vyska, pocet = vysky.most_common(1)[0]
    velikost = hlavni_vyska / POMER_VYSKA[jmeno]
    print(f"Velikost hlavního textu: nejčastější výška slova {hlavni_vyska:.2f} b. ({pocet} slov) → {velikost:.2f} b. "
          f"(poměr {POMER_VYSKA[jmeno]:.3f})")
    hlavnich = sum(p for v, p in vysky.items() if abs(v / POMER_VYSKA[jmeno] - VELIKOST) <= 0.15)
    v_odstavcich, v_citacich = slov_v_rukopisu(kapitola) if kapitola else (None, 0)
    if kapitola is None:
        if abs(velikost - VELIKOST) > 0.15:
            chyby.append(f"hlavní text nevyšel {VELIKOST} b.: nejčastější velikost je {velikost:.2f} b. (na stranách s převahou "
                         f"drobného písma přidej --kapitola, ať se změří odstavce)")
    elif hlavnich - v_citacich < v_odstavcich / 2:
        chyby.append(f"hlavní text nevyšel {VELIKOST} b.: odstavce mají {v_odstavcich} slov, touhle velikostí jich vyšlo "
                     f"{max(0, hlavnich - v_citacich)}; nejčastější velikost je {velikost:.2f} b.")
    elif abs(velikost - VELIKOST) > 0.15 and v_odstavcich:
        print(f"  nejčastější velikost není hlavní text (letopis, popisky, poznámky, nadpis); hlavní text {VELIKOST} b.: {hlavnich} slov")

    cisla = cisla_stran(sl, obrazec)
    bez_cisla = [p for p in range(1, pages + 1) if p not in cisla]
    if bez_cisla:
        chyby.append(f"strany v PDF {', '.join(map(str, bez_cisla))}: dole chybí číslo strany")
    mimo = mimo_obrazec(sl, cisla, sude, obrazec)
    print(f"Slova mimo sazební obrazec: {len(mimo)}")
    chyby += mimo[:10]

    chyby_grafiky, s, obrazky = grafika(arg.bez_obrazku, paleta(sablona), cisla, barva(sablona, "ZNACKA_OBRAZKU"))
    precniva = obrazky_mimo(obrazky, cisla, sude, obrazec)
    print(f"Obrázky mimo sazební obrazec: {len(precniva)} z {len(obrazky)}")
    chyby += precniva[:10]
    print(f"Řád prvků (sazba bez obrázků, stran {s['stran']}): rámečků {s['rámečků']} (nejvíc na straně "
          f"{s['nejvíc rámečků na straně']}), linek {s['linek']}, drobných značek {s['značek']}, ploch s výplní {s['výplně']}; "
          f"barvy: {s['barvy'] or '–'}")
    chyby += chyby_grafiky

    if chyby:
        print("PROBLÉMY:")
        for c in chyby:
            print("  - " + c)
        return 1
    print(f"Nic nepřetéká; hlavní text {'na stranách není' if v_odstavcich == 0 else f'{VELIKOST} b.'} ({jmeno}).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

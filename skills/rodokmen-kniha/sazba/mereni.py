#!/usr/bin/env python3
"""Měření hotového PDF knihy: velikost písma hlavního textu, přetékání, glosy a obrázky.

Velikost písma: výška slova z `pdftotext -bbox` dělená poměrem výška/velikost písma Libertinus Serif.
Poměr 1,14 je změřený 18. 11. 2026 na kontrolním dokumentu se známou velikostí (11 b. → výška 12,54 b.,
8,5 b. → 9,69 b.); obecné „0,9 × velikost“ platí pro jiná písma, pro Libertinus ne.
Pozice glos a obrázků dodává Typst (`typst query … <glosa-sazba>` a `<obr-sazba>`).

Čárová grafika, výplně a barvy (řád podoby knihy) se měří na druhé sazbě téhož rukopisu, kde šablona místo obrázků a SVG
nechala prázdné místo (`typst compile --input bez-obrazku=1`). PDF se převede na SVG (`pdftocairo -svg`, Poppler) a čte se
každý tah a výplň mimo glyfy písma:
- na straně nejvýš jeden rámeček (obdélník tažený linkou; rodinný list je týž rámeček),
- žádná plocha s výplní (podbarvení); výplň užší než 0,3 mm je linka (Typst tak kreslí jednostranné okraje bloků),
- síla linek: záhlaví, pata, linka glosy a obrys rámečku 0,25 ± 0,02 mm; ostatní (pod nadpisem rámečku, oddělovač poznámek
  pod čarou) vlasová 0,15–0,2 mm; síla čáry se násobí měřítkem transformační matice,
- barvy textu, linek a výplní jen z palety šablony: BARVY_RODU, INKOUST, SEDA, LINKA (čte se ze sablona.typ).

Použití: python3 mereni.py <kniha.pdf> <glosy-sazba.json> [<obrazky-sazba.json>] --bez-obrazku <kniha-bez-obrazku.pdf>
         [--sablona <sablona.typ>]
Návratový kód 1 = něco přetéká, písmo nevyšlo 11 b. nebo sazba porušuje řád prvků.
"""

import argparse
import collections
import json
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from md_na_typst import barva, barvy_rodu

MM = 72 / 25.4
POMER_VYSKA = 12.54 / 11.0
STRANA_W, STRANA_H = 210 * MM, 297 * MM
LEVY_OKRAJ, PRAVY_OKRAJ = 20 * MM, 190 * MM
DOLNI_OKRAJ = (297 - 26) * MM
TOLERANCE = 0.6  # bodu
PRESAH = 1.2 * MM  # Typst nechává čárku, tečku a dělicí znaménko na konci řádku přesahovat do okraje (overhang)
KONCOVE = ",.;:-\u2013\u00ad“”)!?"


def slova(pdf: str) -> list:
    xml = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True, check=True).stdout
    vysledek, strana = [], 0
    for radek in xml.splitlines():
        if "<page " in radek:
            strana += 1
        m = re.search(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*)</word>', radek)
        if m:
            x0, y0, x1, y1 = map(float, m.groups()[:4])
            vysledek.append((strana, x0, y0, x1, y1, m.group(5)))
    return vysledek


def presah(slovo: tuple) -> float:
    """Povolený přesah pravého konce slova: interpunkce a dělení smí viset do okraje."""
    return PRESAH if slovo[5] and slovo[5][-1] in KONCOVE else TOLERANCE


def pt(hodnota: str) -> float:
    """Typst délka z JSON (např. "412.5pt") → body."""
    return float(str(hodnota).removesuffix("pt"))


# --- čárová grafika, výplně a barvy (sazba bez obrázků) ------------------------------------------------------
SILA, SILA_TOL = 0.25, 0.02          # mm: záhlaví, pata, linka glosy, obrys rámečku
VLAS_OD, VLAS_DO = 0.15, 0.20        # mm: vlasová linka
TENKA_VYPLN = 0.3                    # mm: výplň užší než tohle je linka
BARVA_TOL = 1.0                      # odchylka složky 0–255 (zaokrouhlení v PDF)
HORNI_MM, DOLNI_MM = 24, 297 - 26
BOK_LICHA, BOK_SUDA = (148, 190), (20, 62)
SVG = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}href"


def paleta(sablona: str) -> dict:
    """Povolené barvy: jméno → (r, g, b) v 0–255."""
    jmena = dict(barvy_rodu(sablona))
    jmena.update({k: barva(sablona, k) for k in ("INKOUST", "SEDA", "LINKA")})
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
        if tag in ("defs", "clipPath", "mask", "symbol"):   # definice (glyfy, ořezy) se nekreslí samy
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


def grafika(pdf: str, povolene: dict) -> tuple:
    """Kontrola řádu prvků na PDF bez obrázků → (chyby, souhrn)."""
    chyby, souhrn = [], collections.Counter()
    barvy_v_sazbe = set()
    for cislo, strana in enumerate(strany_svg(pdf), 1):
        bok = BOK_LICHA if cislo % 2 == 1 else BOK_SUDA
        ramecky, linky = [], []

        def barva_ok(hodnota, co):
            if hodnota in (None, "none"):
                return
            jmeno = nazev_barvy(hodnota, povolene)
            if jmeno is None:
                chyby.append(f"strana {cislo}: {co} má barvu {hodnota} mimo paletu šablony (barvy rodů, inkoust, šedá, vlasová linka)")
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
            box = (min(xs), min(ys), max(xs), max(ys))
            rohy = {(round(x, 2), round(y, 2)) for x, y in xy}
            obdelnik = (not krivky and len(rohy) == 4 and len({x for x, _ in rohy}) == 2 and len({y for _, y in rohy}) == 2)
            fill, stroke = styl.get("fill", "#000000"), styl.get("stroke", "none")
            if fill != "none":
                barva_ok(fill, "výplň")
                tloustka = min(box[2] - box[0], box[3] - box[1])
                if obdelnik and tloustka <= TENKA_VYPLN:
                    linky.append((box, tloustka))
                else:
                    souhrn["výplně"] += 1
                    chyby.append(f"strana {cislo}: plocha s výplní {fill} ({box[2] - box[0]:.1f} × {box[3] - box[1]:.1f} mm "
                                 f"na x {box[0]:.0f}, y {box[1]:.0f} mm) – podbarvení řád nepovoluje")
            if stroke != "none":
                barva_ok(stroke, "linka")
                sila = float(styl.get("stroke-width", "1")) * math.sqrt(abs(a * dd - b * c)) / MM
                if obdelnik:
                    ramecky.append((box, sila))
                else:
                    linky.append((box, sila))
        souhrn["stran"] += 1
        souhrn["rámečků"] += len(ramecky)
        souhrn["nejvíc rámečků na straně"] = max(souhrn["nejvíc rámečků na straně"], len(ramecky))
        if len(ramecky) > 1:
            chyby.append(f"strana {cislo}: {len(ramecky)} rámečky (rámeček nebo rodinný list smí být na straně nejvýš jeden)")
        for box, sila in ramecky:
            if abs(sila - SILA) > SILA_TOL:
                chyby.append(f"strana {cislo}: obrys rámečku {sila:.3f} mm, má být {SILA} mm")
        for box, sila in linky:
            uvnitr = any(r[0] - 0.5 <= box[0] and box[2] <= r[2] + 0.5 and r[1] - 0.5 <= box[1] and box[3] <= r[3] + 0.5
                         for r, _ in ramecky)
            if uvnitr:
                role, silna = "linka uvnitř rámečku", False
            elif box[3] < HORNI_MM:
                role, silna = "linka záhlaví", True
            elif box[1] > DOLNI_MM:
                role, silna = "linka paty", True
            elif bok[0] - 0.5 <= box[0] and box[2] <= bok[1] + 0.5:
                role, silna = "linka glosy", True
            else:
                role, silna = "vlasová linka (oddělovač poznámek)", False
            souhrn["linek 0,25 mm" if silna else "vlasových linek"] += 1
            if silna and abs(sila - SILA) > SILA_TOL:
                chyby.append(f"strana {cislo}: {role} {sila:.3f} mm, má být {SILA} ± {SILA_TOL} mm")
            if not silna and not VLAS_OD - 0.001 <= sila <= VLAS_DO + 0.001:
                chyby.append(f"strana {cislo}: {role} {sila:.3f} mm, má být vlasová {VLAS_OD}–{VLAS_DO} mm")
    souhrn["barvy"] = ", ".join(sorted(barvy_v_sazbe))
    return chyby, souhrn


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description="Měření hotového PDF knihy rodu.")
    parser.add_argument("pdf")
    parser.add_argument("glosy_json")
    parser.add_argument("obr_json", nargs="?")
    parser.add_argument("--bez-obrazku", required=True,
                        help="PDF téže sazby přeložené s --input bez-obrazku=1 (linky, výplně, barvy)")
    parser.add_argument("--sablona", default=str(Path(__file__).resolve().parent / "sablona.typ"),
                        help="šablona, ze které se čte paleta (výchozí sablona.typ vedle skriptu)")
    arg = parser.parse_args(argv[1:])
    pdf, glosy_json, obr_json = arg.pdf, arg.glosy_json, arg.obr_json
    chyby = []
    sl = slova(pdf)
    pocet_stran = max(s[0] for s in sl) if sl else 0
    pages = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))

    vysky = collections.Counter(round(s[4] - s[2], 2) for s in sl)
    hlavni_vyska, pocet = vysky.most_common(1)[0]
    velikost = hlavni_vyska / POMER_VYSKA
    print(f"Strany: {pages}")
    print(f"Písmo hlavního textu: nejčastější výška slova {hlavni_vyska:.2f} b. ({pocet} slov) → {velikost:.2f} b. (poměr Libertinus 1,14)")
    for v, n in vysky.most_common(4)[1:]:
        print(f"  další výška {v:.2f} b. → {v / POMER_VYSKA:.2f} b. ({n} slov)")
    if abs(velikost - 11.0) > 0.15:
        chyby.append(f"písmo hlavního textu vyšlo {velikost:.2f} b., ne 11 b.")

    mimo = [s for s in sl if s[1] < LEVY_OKRAJ - TOLERANCE or s[3] > PRAVY_OKRAJ + presah(s)
            or s[4] > STRANA_H - 10 * MM]
    print(f"Slova mimo sazební obrazec 20–190 mm: {len(mimo)}")
    for s in mimo[:10]:
        chyby.append(f"strana {s[0]}: slovo „{s[5]}“ x {s[1] / MM:.1f}–{s[3] / MM:.1f} mm")

    # hlavní text (velikost 11 b.) musí ležet v hlavním sloupci 120 mm
    hlavni = [s for s in sl if abs((s[4] - s[2]) - hlavni_vyska) < 0.05]
    mimo_sloupec = []
    for s in hlavni:
        x_sloupce = 20 * MM if s[0] % 2 == 1 else 70 * MM
        if s[1] < x_sloupce - TOLERANCE or s[3] > x_sloupce + 120 * MM + presah(s):
            mimo_sloupec.append(s)
    print(f"Slova hlavního textu mimo sloupec 120 mm: {len(mimo_sloupec)}")
    for s in mimo_sloupec[:10]:
        chyby.append(f"strana {s[0]}: hlavní text „{s[5]}“ mimo sloupec ({s[1] / MM:.1f}–{s[3] / MM:.1f} mm)")

    glosy = json.load(open(glosy_json, encoding="utf-8"))
    print(f"Glosy: {len(glosy)}")
    obrazky = json.load(open(obr_json, encoding="utf-8")) if obr_json else []
    for g in glosy:
        x, y, h = pt(g["x"]), pt(g["y"]), pt(g["h"])
        if y + h > DOLNI_OKRAJ + TOLERANCE or y < 24 * MM - TOLERANCE:
            chyby.append(f"strana {g['strana']}: glosa y {y / MM:.0f}–{(y + h) / MM:.0f} mm přetéká okraj")
        if x + 42 * MM > PRAVY_OKRAJ + TOLERANCE or x < LEVY_OKRAJ - TOLERANCE:
            chyby.append(f"strana {g['strana']}: glosa vybíhá z postranního sloupce")
        for o in obrazky:
            if o["strana"] == g["strana"] and pt(o["w_popis"]) > 120 * MM + 1:
                oy, oh = pt(o["y"]), pt(o["h"])
                if y < oy + oh and y + h > oy:
                    chyby.append(f"strana {g['strana']}: glosa se kryje se širokým obrázkem")
    print(f"Obrázky: {len(obrazky)}")
    for o in obrazky:
        x, w, y, h = pt(o["x_popis"]), pt(o["w_popis"]), pt(o["y"]), pt(o["h"])
        print(f"  strana {o['strana']}: obrázek {pt(o['w']) / MM:.0f} × {(pt(o['h'])) / MM:.0f} mm (s popiskem), "
              f"x {x / MM:.0f}–{(x + w) / MM:.0f} mm, y {y / MM:.0f}–{(y + h) / MM:.0f} mm")
        if x < LEVY_OKRAJ - TOLERANCE or x + w > PRAVY_OKRAJ + TOLERANCE or y + h > DOLNI_OKRAJ + TOLERANCE:
            chyby.append(f"strana {o['strana']}: obrázek přetéká sazební obrazec")

    chyby_grafiky, s = grafika(arg.bez_obrazku, paleta(Path(arg.sablona).read_text(encoding="utf-8")))
    print(f"Řád prvků (sazba bez obrázků, stran {s['stran']}): rámečků {s['rámečků']} (nejvíc na straně "
          f"{s['nejvíc rámečků na straně']}), linek 0,25 mm {s['linek 0,25 mm']}, vlasových {s['vlasových linek']}, "
          f"ploch s výplní {s['výplně']}; barvy: {s['barvy'] or '–'}")
    chyby += chyby_grafiky

    if chyby:
        print("PROBLÉMY:")
        for c in chyby:
            print("  - " + c)
        return 1
    print("Nic nepřetéká; písmo hlavního textu 11 b.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

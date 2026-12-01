#!/usr/bin/env python3
"""Měření hotového PDF knihy: velikost písma hlavního textu, přetékání, glosy a obrázky.

Velikost písma: výška slova z `pdftotext -bbox` dělená poměrem výška/velikost písma Libertinus Serif.
Poměr 1,14 je změřený 18. 11. 2026 na kontrolním dokumentu se známou velikostí (11 b. → výška 12,54 b.,
8,5 b. → 9,69 b.); obecné „0,9 × velikost“ platí pro jiná písma, pro Libertinus ne.
Pozice glos a obrázků dodává Typst (`typst query … <glosa-sazba>` a `<obr-sazba>`).

Použití: python3 mereni.py <kniha.pdf> <glosy-sazba.json> [<obrazky-sazba.json>]
Návratový kód 1 = něco přetéká nebo písmo nevyšlo 11 b.
"""

import collections
import json
import re
import subprocess
import sys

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


def main(argv: list) -> int:
    pdf, glosy_json = argv[1], argv[2]
    obr_json = argv[3] if len(argv) > 3 else None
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

    if chyby:
        print("PROBLÉMY:")
        for c in chyby:
            print("  - " + c)
        return 1
    print("Nic nepřetéká; písmo hlavního textu 11 b.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

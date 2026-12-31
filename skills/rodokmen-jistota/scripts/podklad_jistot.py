#!/usr/bin/env python3
"""Podklad pro přidělení stavů jistoty: co o osobě stojí v datech a v přepisech zápisů.

Stavy jistoty se přidělují podle přepisů zápisů, ne podle poznámky u osoby (5. 11. 2026: rychlý odhad z poznámky dal špatný
stav). Skript proto vypíše k osobě fakta, poznámku a ke každému zápisu z jejího okruhu (osoba, manžel, rodiče,
rodiče manžela, dítě v linii a jeho manžel, vnouče) datum, svazek, stav, ověření čtení a přepis originálu.

Spouštění (bez -I; místo --data jde nastavit proměnnou RODOKMEN_DATA):
    python3 <SKILL_DIR>/scripts/podklad_jistot.py --data <projekt>/data 104 208    podklad pro osoby č. 104 a 208
    python3 <SKILL_DIR>/scripts/podklad_jistot.py --data <projekt>/data --zbyva     čísla osob, které stavy jistoty ještě nemají
"""
from __future__ import annotations

import sys

from spolecne import ChybaDat, nacti_json, nacti_osoby, nacti_zaznamy, slozka_dat


def okruh_osoby(k: int) -> set[int]:
    """Osoba, manžel, rodiče, rodiče manžela, dítě v linii a jeho manžel, vnouče v linii (Kekulého čísla)."""
    manzel = k ^ 1 if k >= 2 else k
    dite = k // 2
    return {k, manzel, 2 * k, 2 * k + 1, 2 * manzel, 2 * manzel + 1, dite, dite ^ 1 if dite >= 2 else dite, k // 4} - {0}


def zapisy_okruhu(k: int, osoba: dict, zaznamy: list[dict]) -> list[dict]:
    """Zápisy citované osobou v `r` a zápisy, které jmenují někoho z jejího okruhu; bez opakování, v pořadí souboru."""
    vlastni = set(osoba.get("r") or [])
    okruh = okruh_osoby(k)
    return [z for z in zaznamy if z["klic"] in vlastni or okruh & set(z.get("osoby") or [])]


def podklad(k: int, osoby: dict[int, dict], zaznamy: list[dict], prepisy: dict[str, dict]) -> str:
    """Text podkladu pro jednu osobu."""
    if k not in osoby:
        raise KeyError(f"osoba č. {k} v osoby.py není")
    osoba = osoby[k]
    x = osoba.get("x") or {}
    radky = [f"# č. {k} {osoba.get('n', '')} | {osoba.get('y', '')} | stav {x.get('st', osoba.get('st'))}"
             f" | vazba na rodiče {x.get('link', '–')} | údajů se stavem jistoty: {len(x.get('udaje', []))}", "", "## Fakta (f)"]
    radky += [f"- {f}" for f in osoba.get("f") or []] or ["- (žádná)"]
    radky += ["", "## Poznámka (note)", osoba.get("note") or "(žádná)", "", "## Zápisy okruhu osoby"]
    for z in zapisy_okruhu(k, osoba, zaznamy):
        overeni = z.get("overeni")
        cteni = f"čten {overeni['cteni']}×{' (i naslepo)' if overeni.get('naslepo') else ''}" if overeni else "ověření čtení nezapsáno"
        radky += ["", f"### {z['klic']}", f"datum {z.get('datum')} | svazek {z.get('svazek')} | druh {z.get('druh')} | "
                  f"stav {z.get('stav')} | osoby {z.get('osoby')} | {cteni}"]
        if z.get("stav_pozn"):
            radky.append(f"stav_pozn: {z['stav_pozn']}")
        prepis = prepisy.get(z["klic"])
        radky.append("přepis originálu:\n" + prepis["orig"] if prepis and prepis.get("orig") else "PŘEPIS CHYBÍ")
    return "\n".join(radky) + "\n"


def zbyva(osoby: dict[int, dict]) -> list[int]:
    """Čísla osob přímé linie, které ještě nemají `x.udaje`."""
    return sorted(k for k, o in osoby.items() if "udaje" not in (o.get("x") or {}))


def main(argv: list[str]) -> int:
    try:
        data, argv = slozka_dat(argv)
        osoby = nacti_osoby(data)
        potrebuje_zapisy = bool(argv) and argv != ["--zbyva"]
        zaznamy, prepisy = (nacti_zaznamy(data), nacti_json(data / "prepisy.json")) if potrebuje_zapisy else ([], {})
    except ChybaDat as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 2
    if not argv:
        print(__doc__)
        return 2
    if argv == ["--zbyva"]:
        cisla = zbyva(osoby)
        print(f"Bez stavů jistoty zbývá {len(cisla)} ze {len(osoby)} osob: {' '.join(str(c) for c in cisla)}")
        return 0
    try:
        cisla = [int(a) for a in argv]
        print("\n\n".join(podklad(k, osoby, zaznamy, prepisy) for k in cisla))
    except (ValueError, KeyError) as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

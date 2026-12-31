#!/usr/bin/env python3
"""Zkontroluje znaky států, měst, obcí a útvarů v rukopisu knihy proti evidenci znaků: značky `::: znak soubor | popisek`
(znak u nadpisu) a řádky `znak: soubor | popisek` v blocích `::: cast` (znaky na straně části), `::: mapa` (znak v rohu mapy)
a `::: glosa` (znaky na okraji). Přehledovou galerii všech znaků (`::: galerie`) kontrola nečte – nemá období.

Evidence je JSON: pole položek s klíči `soubor` (jméno souboru znaku; porovnává se bez přípony, takže PNG v knize najde
SVG v evidenci), `platnost_od`, `platnost_do` (roky; chybějící mez = neomezeno), `uzemi`, `puvod`, `licence`
a nepovinně `nepouzivat_proto` (proč znak na stránku nepatří, např. stát, pod kterým rodina nežila). Vzor: znaky-vzor.json.

Jednotkou kontroly je kapitola (`# Název`) nebo začátek části (`::: cast Název 1848–1914`). Období kapitoly je v její
hlavičce řádkem `obdobi: 1848–1914` pod názvem; kapitola bez něj přebírá období části, ve které stojí. Období části je
řádek `leta: 1848 – 1914` v bloku části (nebo roky v jejím názvu).

Chyby (rc 1):
  1. znak není v evidenci (neznáme jeho platnost ani původ);
  2. znak má v evidenci pole `nepouzivat_proto`;
  3. letopočet v popisku leží mimo platnost znaku;
  4. kapitola nebo část nese období a znak v něm neplatil ani rok;
  5. znak téhož města nebo obce je v kapitole nebo části víckrát (soubory `mesto-…` a `obec-…`; přípony
     `-maly`, `-velky`, `-RRRR` a `-do-RRRR` označují podobu téhož znaku);
  6. kapitola nebo část nese období, znak platil jen jeho část a popisek neříká kdy.

Území hlídá jen pole `nepouzivat_proto`; zda znak k místu patří, posoudí věcná oponentura (kdy platil a kde).

Použití: python3 kontrola_znaku.py <evidence.json> <rukopis.md> [<rukopis.md> …]     rc 0 = bez chyb
"""

import json
import re
import sys
from pathlib import Path

from md_na_typst import nacti_text

RE_ZNAK= re.compile(r"^:::\s*znak\s+([^|]+?)\s*\|\s*(.+?)\s*$")
RE_KAPITOLA = re.compile(r"^#\s+(.+?)\s*$")
RE_CAST = re.compile(r"^:::\s*cast\s+(.+?)\s*$")
RE_OBDOBI = re.compile(r"^obdobi:\s*(\d{4})\s*[–-]\s*(\d{4})\s*$")
RE_LETA = re.compile(r"(?<!\d)(\d{4})\s*[–-]\s*(\d{4})(?!\d)")
RE_ROK = re.compile(r"(?<!\d)(1[0-9]{3}|20[0-9]{2})(?!\d)")
RE_KOMENTAR = re.compile(r"<!--.*?-->", re.DOTALL)
RE_ZNAK_RADEK = re.compile(r"^znak:\s*([^|]+?)\s*\|\s*(.+?)\s*$")
RE_LETA_RADEK = re.compile(r"^(?:leta|obdobi):\s*(\d{4})\s*[–-]\s*(\d{4})\s*$")
RE_ATRIBUTY = re.compile(r"\s*\{[^{}]*\}\s*$")
BLOKY_SE_ZNAKEM = {"cast", "mapa", "glosa"}


class ChybaEvidence(ValueError):
    """Evidence znaků chybí nebo nemá tvar pole položek s klíčem `soubor`."""


def nacti_evidenci(text: str) -> dict:
    """Evidence (text JSON) → slovník podle jména souboru bez přípony."""
    polozky = json.loads(text)
    if not isinstance(polozky, list) or not all(isinstance(z, dict) and z.get("soubor") for z in polozky):
        raise ChybaEvidence("Evidence znaků musí být pole položek, každá s klíčem „soubor“ (vzor: znaky-vzor.json).")
    return {Path(z["soubor"]).stem: z for z in polozky}


def misto(kmen: str):
    """Klíč města nebo obce bez podoby znaku (mesto-hostinne-1897 → mesto-hostinne); u států a útvarů None."""
    if not kmen.startswith(("mesto-", "obec-")):
        return None
    return re.sub(r"(-do)?-\d{4}$", "", re.sub(r"-(maly|velky)$", "", kmen))


def plati(z: dict, od: int, do: int) -> bool:
    """Platil znak aspoň rok v období od–do; chybějící mez evidence znamená „neomezeno“."""
    return (z.get("platnost_od") or -10**6) <= do and (z.get("platnost_do") or 10**6) >= od


def _platnost(z: dict) -> str:
    return f"{z.get('platnost_od') or '…'}–{z.get('platnost_do') or 'dosud'}"


def jednotky(md: str) -> list:
    """Rukopis → [(název jednotky, období (od, do) nebo None, [(číslo řádku, soubor, popisek)])]."""
    radky = RE_KOMENTAR.sub(lambda m: "\n" * m.group(0).count("\n"), md).splitlines()
    vysledek = [["začátek rukopisu", None, []]]
    obdobi_casti = None
    hlavicka = False   # jsme hned pod názvem kapitoly (podtitul, rod:, obdobi: …)
    blok = None        # druh otevřeného bloku „::: druh“ … „:::“
    for cislo, radek in enumerate(radky, 1):
        s = radek.strip()
        if blok:
            if s == ":::":
                blok = None
            elif blok == "cast" and RE_LETA_RADEK.match(s):
                m = RE_LETA_RADEK.match(s)
                obdobi_casti = vysledek[-1][1] = (int(m.group(1)), int(m.group(2)))
            elif blok in BLOKY_SE_ZNAKEM and RE_ZNAK_RADEK.match(s):
                soubor, popisek = RE_ZNAK_RADEK.match(s).groups()
                vysledek[-1][2].append((cislo, soubor, popisek))
            continue
        if RE_KAPITOLA.match(s):
            vysledek.append([f"kapitola „{RE_KAPITOLA.match(s).group(1)}“", obdobi_casti, []])
            hlavicka = True
            continue
        if RE_CAST.match(s):
            nazev = RE_ATRIBUTY.sub("", RE_CAST.match(s).group(1))
            leta = RE_LETA.search(nazev)
            obdobi_casti = (int(leta.group(1)), int(leta.group(2))) if leta else None
            vysledek.append([f"část „{nazev}“", obdobi_casti, []])
            hlavicka = False
            blok = "cast"
            continue
        if hlavicka and RE_OBDOBI.match(s):
            m = RE_OBDOBI.match(s)
            vysledek[-1][1] = (int(m.group(1)), int(m.group(2)))
            continue
        if s and not re.match(r"^[a-z-]+:", s) and not re.fullmatch(r"\*[^*].*\*", s):
            hlavicka = False
        if RE_ZNAK.match(s):
            soubor, popisek = RE_ZNAK.match(s).groups()
            vysledek[-1][2].append((cislo, soubor, RE_ATRIBUTY.sub("", popisek)))
            continue
        m = re.match(r"^:::\s*([a-z-]+)", s)
        if m and m.group(1) not in ("vineta", "znak"):
            blok = m.group(1)
    return [tuple(j) for j in vysledek]


def zkontroluj(md: str, evidence: dict) -> list:
    """Čistá funkce: text rukopisu + evidence → seznam chyb (prázdný = v pořádku)."""
    chyby = []
    for nazev, obdobi, znaky in jednotky(md):
        mista = {}
        for cislo, soubor, popisek in znaky:
            kde = f"řádek {cislo} ({nazev})"
            kmen = Path(soubor).stem
            z = evidence.get(kmen)
            if z is None:
                chyby.append(f"{kde}: znak {soubor} není v evidenci znaků – doplň ho s platností, územím a původem.")
                continue
            if z.get("nepouzivat_proto"):
                chyby.append(f"{kde}: znak {soubor} („{popisek}“) se nepoužívá – {z['nepouzivat_proto']}")
            if z.get("platnost_od") or z.get("platnost_do"):
                mimo = [r for r in map(int, RE_ROK.findall(popisek)) if not plati(z, r, r)]
                if mimo:
                    chyby.append(f"{kde}: popisek „{popisek}“ uvádí rok {', '.join(map(str, mimo))}, znak {soubor} ale "
                                 f"platil {_platnost(z)}.")
                if obdobi and not plati(z, *obdobi):
                    chyby.append(f"{kde}: období je {obdobi[0]}–{obdobi[1]}, znak {soubor} platil {_platnost(z)}.")
                elif obdobi and not RE_ROK.search(popisek) and not (plati(z, obdobi[0], obdobi[0])
                                                                    and plati(z, obdobi[1], obdobi[1])):
                    chyby.append(f"{kde}: znak {soubor} platil jen část let {obdobi[0]}–{obdobi[1]} ({_platnost(z)}) – "
                                 f"popisek „{popisek}“ musí říct, od kdy do kdy.")
            klic = misto(kmen)
            if klic and klic in mista:
                chyby.append(f"{kde}: {klic} má v jedné kapitole dva znaky ({mista[klic]} a {soubor}) – nech jeden.")
            elif klic:
                mista[klic] = soubor
    return chyby


def main(argv: list) -> int:
    if len(argv) < 3:
        print("Použití: python3 kontrola_znaku.py <evidence.json> <rukopis.md> [<rukopis.md> …]", file=sys.stderr)
        return 2
    try:
        evidence = nacti_evidenci(nacti_text(argv[1]))
    except (OSError, ValueError) as e:
        print(f"CHYBA evidence {argv[1]}: {e}", file=sys.stderr)
        return 2
    chyb = znaku = 0
    for cesta in argv[2:]:
        try:
            md = nacti_text(cesta)
        except ValueError as e:
            print(f"CHYBA rukopisu: {e}", file=sys.stderr)
            return 2
        for ch in zkontroluj(md, evidence):
            print(f"CHYBA {Path(cesta).name}, {ch}")
            chyb += 1
        znaku += sum(len(z) for _, _, z in jednotky(md))
    print(f"Znaky: {znaku} v rukopisu, {chyb} chyb.")
    return 1 if chyb else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

"""Oprava zkomolených jmen v přepisu podle slovníčku doložených zkomolenin.

Skript nahradí jen doložené zkomoleniny z oddílu „automaticky“ (vše nad nadpisem „Jen ke schválení“),
jen celé slovo a jen když zkomolenina není běžné slovo. Každou náhradu označí `[G]` a vrátí
seznam náhrad, podle kterého jde text vrátit znak po znaku. Návrhy modelu, které uživatel schválil,
se aplikují zvlášť (`aplikuj_navrhy`) jako seznam náhrad, ne jako nový text.
Všechny vstupy se převádějí na Unicode NFC; vrácení náhrad tedy dá NFC tvar vstupu.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from collections.abc import Set
from dataclasses import dataclass
from pathlib import Path

ZNACKA = "[G]"
MIMO_PROMPT = "<!-- mimo prompt -->"
JEN_KE_SCHVALENI = "## Jen ke schválení"
_JEN_KE_SCHVALENI_TEXT = "Jen ke schválení"

_RADEK = re.compile(r"^[-*] „(.+?)“ → \*\*(.+?)\*\* \((.+)\)$")
_SLOVO = re.compile(r"[^\W\d_]+")


@dataclass(frozen=True)
class Zkomolenina:
    chybne: str
    spravne: str
    automaticky: bool
    zdroj: str


@dataclass(frozen=True)
class Nahrada:
    replika: int
    zacatek: int
    puvodni: str
    nove: str


@dataclass(frozen=True)
class Navrh:
    replika: int
    puvodni: str
    nove: str


@dataclass(frozen=True)
class Preskok:
    chybne: str
    spravne: str
    vyskytu: int


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _nfc_slovnik(slovnik: list[Zkomolenina]) -> list[Zkomolenina]:
    return [Zkomolenina(_nfc(z.chybne), _nfc(z.spravne), z.automaticky, _nfc(z.zdroj)) for z in slovnik]


def nacti_slovnik(cesta: Path) -> list[Zkomolenina]:
    slovnik: list[Zkomolenina] = []
    automaticky = True
    for cislo, radek in enumerate(_nfc(Path(cesta).read_text(encoding="utf-8")).splitlines(), start=1):
        radek = radek.strip()
        if radek == MIMO_PROMPT:
            break
        if radek.startswith("#"):
            if radek.lstrip("#").strip().startswith(_JEN_KE_SCHVALENI_TEXT):
                automaticky = False
            continue
        if not radek or radek.startswith("<!--"):
            continue
        if "→" not in radek and radek[0] not in "-*":
            continue
        shoda = _RADEK.match(radek)
        if not shoda:
            raise ValueError(
                f"{cesta}, řádek {cislo}: položka nemá tvar - „zkomolenina“ → **správně** (zdroj): {radek}"
            )
        slovnik.append(Zkomolenina(shoda[1], shoda[2], automaticky, shoda[3]))
    return slovnik


def _slova(text: str) -> list[str]:
    return [s.lower() for s in _SLOVO.findall(text)]


def bezna_slova(texty: list[str], min_vyskytu: int = 2) -> set[str]:
    pocty = Counter(s for t in texty for s in _SLOVO.findall(_nfc(t)) if s[0].islower())
    return {s.lower() for s, n in pocty.items() if n >= min_vyskytu}


def nacti_jmena(cesty: list[Path]) -> set[str]:
    """Všechna slova začínající velkým písmenem ze seznamů jmen (volný Markdown), po NFC."""
    return {s for cesta in cesty for s in _SLOVO.findall(_nfc(Path(cesta).read_text(encoding="utf-8")))
            if s[0].isupper()}


def kontrola_slovniku(slovnik: list[Zkomolenina], bezna: set[str], jmena: Set[str] = frozenset()) -> list[str]:
    """Chyby slovníku; `jmena` = skutečná jména (např. z `nacti_jmena`) – automatická položka, jejíž
    levá strana obsahuje skutečné jméno (bez ohledu na velikost písmen), by přejmenovala jinou osobu."""
    slovnik = _nfc_slovnik(slovnik)
    bezna = {_nfc(s) for s in bezna}
    skutecna = {_nfc(s).lower() for s in jmena}
    chyby = []
    opravy: dict[str, str] = {}
    for z in slovnik:
        if opravy.get(z.chybne, z.spravne) != z.spravne:
            chyby.append(f"„{z.chybne}“ má dvě různé opravy: {opravy[z.chybne]} a {z.spravne}")
        opravy.setdefault(z.chybne, z.spravne)
    automaticke = [z for z in slovnik if z.automaticky]
    for z in automaticke:
        nalezena = list(dict.fromkeys(s for s in _slova(z.chybne) + _slova(z.spravne) if s in bezna))
        if nalezena:
            chyby.append(
                f"„{z.chybne}“ → {z.spravne}: běžné slovo {', '.join(f'„{s}“' for s in nalezena)} "
                f"– položka patří pod {JEN_KE_SCHVALENI}"
            )
        jmena_vlevo = list(dict.fromkeys(s for s in _SLOVO.findall(z.chybne) if s.lower() in skutecna))
        if jmena_vlevo:
            chyby.append(
                f"„{z.chybne}“ → {z.spravne}: {', '.join(f'„{s}“' for s in jmena_vlevo)} je skutečné "
                f"jméno/slovo ze seznamu jmen – položka patří pod {JEN_KE_SCHVALENI}"
            )
        for y in automaticke:
            if _cele_slovo([y.chybne]).search(z.spravne):
                chyby.append(
                    f"řetěz: oprava „{z.chybne}“ → {z.spravne} obsahuje zkomoleninu „{y.chybne}“ "
                    f"(→ {y.spravne}); druhý běh by ji nahradil znovu"
                )
    return chyby


def _cele_slovo(slova: list[str]) -> re.Pattern[str]:
    return re.compile(r"\b(?:" + "|".join(re.escape(s) for s in slova) + r")\b")


def _bezna_vlevo(z: Zkomolenina, bezna: set[str]) -> list[str]:
    """Běžná slova (malými písmeny) v levé straně položky; neprázdné = `nahrad_dolozene` ji přeskočí."""
    return list(dict.fromkeys(s for s in _slova(z.chybne) if s in bezna))


def preskocene(texty: list[str], slovnik: list[Zkomolenina], bezna: set[str]) -> list[Preskok]:
    """Automatické položky, které `nahrad_dolozene` přeskočí kvůli běžnému slovu, ač se zkomolenina
    v textech jako celé slovo vyskytuje; `vyskytu` = kolikrát jsou její běžná slova v textech psaná malým písmenem."""
    texty = [_nfc(t) for t in texty]
    bezna = {_nfc(s) for s in bezna}
    male = Counter(s.lower() for t in texty for s in _SLOVO.findall(t) if s[0].islower())
    vysledek: dict[tuple[str, str], Preskok] = {}
    for z in _nfc_slovnik(slovnik):
        slova = _bezna_vlevo(z, bezna)
        if not z.automaticky or not slova or not any(_cele_slovo([z.chybne]).search(t) for t in texty):
            continue
        vysledek.setdefault((z.chybne, z.spravne), Preskok(z.chybne, z.spravne, sum(male[s] for s in slova)))
    return list(vysledek.values())


def nahrad_dolozene(
    texty: list[str], slovnik: list[Zkomolenina], bezna: set[str]
) -> tuple[list[str], list[Nahrada]]:
    texty = [_nfc(t) for t in texty]
    bezna = {_nfc(s) for s in bezna}
    mapa: dict[str, str] = {}
    for z in _nfc_slovnik(slovnik):
        if not z.automaticky or _bezna_vlevo(z, bezna):
            continue
        if mapa.get(z.chybne, z.spravne) != z.spravne:
            raise ValueError(f"Slovníček má pro „{z.chybne}“ dvě opravy: {mapa[z.chybne]} a {z.spravne}.")
        mapa[z.chybne] = z.spravne
    if not mapa:
        return list(texty), []
    vzor = _cele_slovo(sorted(mapa, key=len, reverse=True))
    vystup: list[str] = []
    nahrady: list[Nahrada] = []
    for i, text in enumerate(texty):
        casti: list[str] = []
        delka = 0
        konec = 0
        for shoda in vzor.finditer(text):
            pred = text[konec : shoda.start()]
            casti.append(pred)
            delka += len(pred)
            nove = mapa[shoda[0]]
            nahrady.append(Nahrada(i, delka, shoda[0], nove))
            casti.append(nove + ZNACKA)
            delka += len(nove) + len(ZNACKA)
            konec = shoda.end()
        casti.append(text[konec:])
        vystup.append("".join(casti))
    return vystup, nahrady


def vrat_nahrady(texty: list[str], nahrady: list[Nahrada]) -> list[str]:
    vystup = list(texty)
    for n in sorted(nahrady, key=lambda n: (n.replika, n.zacatek), reverse=True):
        text = vystup[n.replika]
        oznacene = n.nove + ZNACKA
        if text[n.zacatek : n.zacatek + len(oznacene)] != oznacene:
            raise ValueError(
                f"Replika {n.replika}, pozice {n.zacatek}: čekám „{oznacene}“, v textu je "
                f"„{text[n.zacatek : n.zacatek + len(oznacene)]}“ – text se po náhradě změnil."
            )
        vystup[n.replika] = text[: n.zacatek] + n.puvodni + text[n.zacatek + len(oznacene) :]
    return vystup


def aplikuj_navrhy(texty: list[str], navrhy: list[Navrh]) -> list[str]:
    vystup = [_nfc(t) for t in texty]
    for n in (Navrh(n.replika, _nfc(n.puvodni), _nfc(n.nove)) for n in navrhy):
        vzor = re.compile(r"\b" + re.escape(n.puvodni) + r"\b(?!" + re.escape(ZNACKA) + ")")
        text = vystup[n.replika]
        shoda = vzor.search(text)
        if not shoda:
            raise ValueError(f"Replika {n.replika}: „{n.puvodni}“ jako celé slovo v textu není: {text}")
        vystup[n.replika] = text[: shoda.start()] + n.nove + ZNACKA + text[shoda.end() :]
    return vystup


def _texty_prepisu(cesta: Path) -> list[str]:
    data = json.loads(Path(cesta).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{cesta}: čekám seznam replik (JSON pole objektů s polem text nebo content).")
    texty = []
    for poradi, replika in enumerate(data):
        text = replika.get("text", replika.get("content")) if isinstance(replika, dict) else None
        if not isinstance(text, str):
            raise ValueError(f"{cesta}: replika {poradi} nemá textové pole text ani content.")
        texty.append(text)
    return texty


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="oprava_jmen.py",
        description="kontrola <slovnik.md> <prepis.json> [<prepis.json> …] [--jmena <jmena.md> [<prezdivky.md> …]]; "
                    "přepis = prepis.json (pole text) i plaud-transaction.json (pole content); běžná slova se "
                    "počítají přes všechny přepisy dohromady.")
    sub = p.add_subparsers(dest="prikaz", required=True)
    k = sub.add_parser("kontrola")
    k.add_argument("slovnik")
    k.add_argument("prepisy", nargs="+")
    k.add_argument("--jmena", nargs="+", action="extend", default=[],
                   help="seznam skutečných jmen (Markdown); automatická položka s takovým jménem vlevo je chyba")
    return p


def main(argv: list[str]) -> int:
    a = _parser().parse_args(argv[1:])
    if any(not c.strip() for c in [a.slovnik, *a.prepisy, *a.jmena]):
        print("Chyba: prázdná cesta k souboru – zadej cestu.", file=sys.stderr)
        return 2
    slovnik = nacti_slovnik(Path(a.slovnik))
    texty = [t for cesta in a.prepisy for t in _texty_prepisu(Path(cesta))]
    jmena = nacti_jmena([Path(c) for c in a.jmena])
    chyby = kontrola_slovniku(slovnik, bezna_slova(texty), jmena)
    for chyba in chyby:
        print(chyba)
    if chyby:
        return 1
    print(f"Slovníček v pořádku: {len(slovnik)} položek, běžná slova z {len(texty)} replik "
          f"({len(a.prepisy)} přepisů), skutečných jmen {len(jmena)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

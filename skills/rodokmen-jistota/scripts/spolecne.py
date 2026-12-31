"""Společné pomocné funkce skriptů skillu rodokmen-jistota: kde leží data projektu, načtení `osoby.py` a `zaznamy.json`
s hláškou, co je v nich špatně, a jméno v jiném pádě.

Složka dat = složka `data/` projektu podle pluginu rodokmen (sarsonj/rodokmen-skill), ve které leží `osoby.py`
a `zaznamy.json`. Skripty ji berou z argumentu `--data <složka>`, jinak z proměnné prostředí `RODOKMEN_DATA`.
Žádnou výchozí cestu nemají: bez jednoho z těch dvou skončí s chybou a návodem.

Skripty se spouštějí `python3 <SKILL_DIR>/scripts/<skript>.py` bez `-I` (s `-I` Python nepřidá složku skriptu
na sys.path a import `spolecne` selže).
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from pathlib import Path

from over_osoby import nepovolene, opakovane_klice

PROMENNA = "RODOKMEN_DATA"
PADOVA_KONCOVKA = re.compile(r"(?:[aeiouy]|ou|ovi|em|im|ym|eho|iho|emu|imu)?")


class ChybaDat(Exception):
    """Složku dat nejde najít nebo `osoby.py` není čistý soubor dat."""


def slozka_dat(argv: list[str]) -> tuple[Path, list[str]]:
    """Vybere `--data <složka>` z argumentů, jinak proměnnou RODOKMEN_DATA; vrátí složku a zbylé argumenty."""
    zbytek = list(argv)
    if "--data" in zbytek:
        i = zbytek.index("--data")
        if i + 1 >= len(zbytek):
            raise ChybaDat("Za --data chybí cesta ke složce data/ projektu.")
        hodnota = zbytek[i + 1]
        del zbytek[i:i + 2]
    else:
        hodnota = os.environ.get(PROMENNA, "")
    if not hodnota.strip():
        raise ChybaDat(f"Chybí složka dat projektu: zadej --data <projekt>/data nebo nastav proměnnou {PROMENNA}.")
    slozka = Path(hodnota).expanduser()
    if not (slozka / "osoby.py").is_file():
        raise ChybaDat(f"Ve složce {slozka} není osoby.py – čekám složku data/ projektu podle pluginu rodokmen.")
    return slozka, zbytek


def cti_text(cesta: Path) -> str:
    """Text souboru v UTF-8, i se značkou BOM na začátku (ukládá ji Poznámkový blok a Excel)."""
    try:
        return Path(cesta).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ChybaDat(f"{cesta} není v kódování UTF-8 – ulož ho znovu jako prostý text v UTF-8.") from None
    except FileNotFoundError:
        raise ChybaDat(f"{cesta} neexistuje – zkontroluj cestu.") from None
    except OSError as chyba:
        raise ChybaDat(f"{cesta} nejde přečíst ({chyba.strerror}) – zkontroluj cestu a práva k souboru.") from None


def nacti_py(cesta: Path) -> dict:
    """Jmenný prostor datového souboru v Pythonu (`data/osoby.py`) – čte se jako v šablonovém export_web.py,
    spuštěním souboru. Předtím ho `over_osoby` projde jako text: obsahuje-li cokoli jiného než data, nespustí se."""
    zdroj = cti_text(cesta)
    try:
        nalezy = nepovolene(zdroj) + opakovane_klice(zdroj)
    except SyntaxError as chyba:
        raise ChybaDat(f"{cesta}, řádek {chyba.lineno}: soubor nejde přečíst jako data ({chyba.msg}) – zkontroluj na tom řádku a nad ním "
                       "závorky, uvozovky a čárky.") from None
    if nalezy:
        raise ChybaDat(f"{cesta} není čistý soubor dat – nespouštím ho:\n" + "\n".join(nalezy[:30]))
    ns: dict = {}
    exec(zdroj, ns)
    return ns


def nacti_osoby(slozka: Path) -> dict[int, dict]:
    """Slovník `P` z `osoby.py`: číslo předka → osoba. Prázdný `P = {}` je nový projekt, chybějící `P` nebo jiný tvar je chyba."""
    cesta = Path(slozka) / "osoby.py"
    osoby = nacti_py(cesta).get("P")
    if not isinstance(osoby, dict):
        raise ChybaDat(f"{cesta} je prázdný nebo v něm chybí slovník osob – čekám P = {{1: dict(n=\"Jan Novák\", …), 2: …}}.")
    for klic, osoba in osoby.items():
        if not str(klic).isdecimal() or not isinstance(osoba, dict):
            raise ChybaDat(f"{cesta}: položka {klic!r} slovníku P nemá tvar číslo předka: dict(n=\"Jan Novák\", …).")
    return {int(klic): osoba for klic, osoba in osoby.items()}


def nacti_json(cesta: Path):
    try:
        return json.loads(cti_text(cesta))
    except json.JSONDecodeError as chyba:
        raise ChybaDat(f"{cesta}, řádek {chyba.lineno}: není platný JSON ({chyba.msg}) – oprav ho; prázdný seznam se píše [].") from None


def nacti_zaznamy(slozka: Path) -> list[dict]:
    """Seznam zápisů ze `zaznamy.json`; každý musí mít `klic`."""
    cesta = Path(slozka) / "zaznamy.json"
    zaznamy = nacti_json(cesta)
    if not isinstance(zaznamy, list):
        raise ChybaDat(f"{cesta} má být seznam zápisů [{{\"klic\": …}}, …].")
    for poradi, zapis in enumerate(zaznamy, 1):
        if not isinstance(zapis, dict) or not zapis.get("klic"):
            raise ChybaDat(f"{cesta}: {poradi}. zápis v pořadí nemá pole klic – doplň ho.")
    return zaznamy


def stejne_jmeno(slovo: str, jmeno: str) -> bool:
    """Je `slovo` jméno `jmeno` v některém běžném pádě, bez ohledu na háčky, čárky a velikost písmen? (Malá – Malou, Novák –
    Novákem, Karel – Karlem; Malá × Malinová ne.)"""
    a, b = ("".join(z for z in unicodedata.normalize("NFD", s.lower()) if z.isalpha()) for s in (slovo, jmeno))
    kmen = b[:-1] if b.endswith(("a", "e", "i", "o", "u", "y")) else b
    kmeny = {kmen, re.sub(r"e([klc])$", r"\1", kmen)}  # Karel, Hynek, Němec: v ostatních pádech bez „e“
    return bool(kmen) and any(a.startswith(k) and PADOVA_KONCOVKA.fullmatch(a[len(k):]) for k in kmeny)

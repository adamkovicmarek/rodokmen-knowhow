"""Společné pomocné funkce skriptů skillu rodokmen-jistota: kde leží data projektu a bezpečné načtení `osoby.py`.

Složka dat = složka `data/` projektu podle pluginu rodokmen (sarsonj/rodokmen-skill), ve které leží `osoby.py`
a `zaznamy.json`. Skripty ji berou z argumentu `--data <složka>`, jinak z proměnné prostředí `RODOKMEN_DATA`.
Žádnou výchozí cestu nemají: bez jednoho z těch dvou skončí s chybou a návodem.

Skripty se spouštějí `python3 <SKILL_DIR>/scripts/<skript>.py` bez `-I` (s `-I` Python nepřidá složku skriptu
na sys.path a import `spolecne` selže).
"""
from __future__ import annotations

import os
from pathlib import Path

from over_osoby import nepovolene, opakovane_klice

PROMENNA = "RODOKMEN_DATA"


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


def nacti_py(cesta: Path) -> dict:
    """Jmenný prostor datového souboru v Pythonu (`data/osoby.py`) – čte se jako v šablonovém export_web.py,
    spuštěním souboru. Předtím ho `over_osoby` projde jako text: obsahuje-li cokoli jiného než data, nespustí se."""
    zdroj = Path(cesta).read_text(encoding="utf-8")
    nalezy = nepovolene(zdroj) + opakovane_klice(zdroj)
    if nalezy:
        raise ChybaDat(f"{cesta} není čistý soubor dat – nespouštím ho:\n" + "\n".join(nalezy[:30]))
    ns: dict = {}
    exec(zdroj, ns)
    return ns

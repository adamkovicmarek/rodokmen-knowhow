#!/usr/bin/env python3
"""Připraví dávku výřezů pro druhé čtení naslepo.

Výřezy podle pluginu rodokmen se jmenují podle osoby a události (`obec_krest_jmeno_prijmeni_rok.jpg`), takže čtenář, který má
číst naslepo, by hledané jméno viděl v názvu souboru. Skript zkopíruje výřezy do složky čtenáře pod pořadovými jmény
(`z_01.jpg`, `z_02.jpg`, …), záhlaví strany (`<klic>_zahlavi.<přípona>` vedle výřezu) jako `z_01_zahlavi.jpg`
a klíč (pořadové jméno → původní soubor) uloží mimo složku čtenáře.

Spouštění (bez -I):
    python3 <SKILL_DIR>/scripts/slepa_davka.py <složka čtenáře> <soubor klíče.json> <výřez> [<výřez> …]

Složka čtenáře musí být nová nebo prázdná; soubor klíče nesmí existovat a nesmí ležet ve složce čtenáře.
Zavedeno 5. 11. 2026 podle zkušenosti z jiného projektu (anonymizované výřezy, klíč mimo složku čtenáře).
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

PRIPONA_ZAHLAVI = "_zahlavi"


class ChybaDavky(Exception):
    """Dávku nejde připravit (špatný vstup nebo cíl, který by něco přepsal)."""


def zahlavi_k(vyrez: Path) -> Path | None:
    """Vrátí soubor záhlaví ležící vedle výřezu, pokud existuje."""
    kandidat = vyrez.with_name(f"{vyrez.stem}{PRIPONA_ZAHLAVI}{vyrez.suffix}")
    return kandidat if kandidat.is_file() else None


def plan_davky(vyrezy: list[Path]) -> list[tuple[str, Path]]:
    """Sestaví dvojice (jméno ve složce čtenáře, původní soubor) v pořadí vstupu."""
    if not vyrezy:
        raise ChybaDavky("Dávka je prázdná – zadej aspoň jeden výřez.")
    videne: set[Path] = set()
    plan: list[tuple[str, Path]] = []
    for poradi, vyrez in enumerate(vyrezy, start=1):
        if not vyrez.is_file():
            raise ChybaDavky(f"Výřez neexistuje: {vyrez}")
        if vyrez.stem.endswith(PRIPONA_ZAHLAVI):
            raise ChybaDavky(f"Záhlaví se nezadává zvlášť, přibere se k výřezu samo: {vyrez}")
        skutecny = vyrez.resolve()
        if skutecny in videne:
            raise ChybaDavky(f"Výřez je v dávce dvakrát: {vyrez}")
        videne.add(skutecny)
        jmeno = f"z_{poradi:02d}"
        plan.append((f"{jmeno}{vyrez.suffix.lower()}", skutecny))
        zahlavi = zahlavi_k(vyrez)
        if zahlavi is not None:
            plan.append((f"{jmeno}{PRIPONA_ZAHLAVI}{zahlavi.suffix.lower()}", zahlavi.resolve()))
    return plan


def over_cil(slozka: Path, klic: Path) -> None:
    """Ověří, že zápis nic nepřepíše a klíč neleží tam, kam vidí čtenář."""
    if slozka.exists() and (not slozka.is_dir() or any(slozka.iterdir())):
        raise ChybaDavky(f"Složka čtenáře musí být nová nebo prázdná: {slozka}")
    if klic.exists():
        raise ChybaDavky(f"Soubor klíče už existuje, nepřepisuji ho: {klic}")
    slozka_abs = slozka.resolve()
    if slozka_abs == klic.resolve().parent or slozka_abs in klic.resolve().parents:
        raise ChybaDavky(f"Klíč nesmí ležet ve složce čtenáře: {klic}")


def je_v_repozitari(slozka: Path) -> bool:
    """Leží složka (nebo některý její předek) v pracovním stromu gitu?"""
    cesta = slozka.resolve()
    return any((predek / ".git").exists() for predek in (cesta, *cesta.parents))


def priprav_davku(slozka: Path, klic: Path, vyrezy: list[Path]) -> dict[str, str]:
    """Zkopíruje výřezy pod pořadovými jmény a zapíše klíč; vrátí klíč."""
    plan = plan_davky(vyrezy)
    over_cil(slozka, klic)
    slozka.mkdir(parents=True, exist_ok=True)
    for jmeno, puvodni in plan:
        shutil.copyfile(puvodni, slozka / jmeno)
    mapa = {jmeno: str(puvodni) for jmeno, puvodni in plan}
    klic.parent.mkdir(parents=True, exist_ok=True)
    klic.write_text(json.dumps(mapa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    zapsano = sorted(p.name for p in slozka.iterdir())
    if zapsano != sorted(mapa):
        raise ChybaDavky(f"Ve složce čtenáře je {len(zapsano)} souborů, klíč jich má {len(mapa)}.")
    return mapa


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    slozka, klic, vyrezy = Path(argv[0]), Path(argv[1]), [Path(a) for a in argv[2:]]
    try:
        mapa = priprav_davku(slozka, klic, vyrezy)
    except ChybaDavky as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 1
    print(f"Složka čtenáře: {slozka.resolve()} ({len(mapa)} souborů)")
    print(f"Klíč (čtenáři ho nedávej): {klic.resolve()}")
    if je_v_repozitari(slozka):
        print("POZOR: složka čtenáře leží v repozitáři. Pomocník spuštěný v repozitáři dostává do kontextu poslední zprávy "
              "uložení, seznam souborů a pokyny projektu se jmény – čtení naslepo pak slepé není. Pro čtení naslepo dej "
              "složku mimo repozitář (např. ~/.cache/rodokmen_slepe/<datum>_<pořadí>) a čtenáře pusť jako samostatný proces.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

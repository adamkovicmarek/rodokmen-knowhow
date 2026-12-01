"""Regresní kontrola přiřazení mluvčích na nahrávce se zlatým vzorkem (jen čte).

Vzory = 2 nejdelší repliky s otiskem každé osoby zlatého vzorku, potvrzené = tyto vzory.
Vyhodnocují se repliky se zlatým štítkem (`null` = uživatel nerozhodl, vynechá se).

Použití: regrese_mluvci.py <složka nahrávky> <zlato.json> [--prah-neznamy X]
                          [--zuzene --banka <banka> --osoby "A,B"]
Bez `--prah-neznamy` je práh neznámého hlasu vypnutý. S `--zuzene` se simuluje zúžený tok: ukázky
z `vyber_ukazek_zuzene` (banka bez téže nahrávky), odpovědi ze zlata, kola navíc, pak brána bez prahu
(celkem ≥ 91,5 % a každá osoba ≥ 80 %) a ostré nastavení (práh 0,25, stránka zúžené kontroly).
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from mluvci import (Prirazeni, je_neosoba, osoba_klic, prirad, stranka_kontroly, stranka_kontroly_zuzena,
                    vyber_ukazek_zuzene, vzory)
from otisky import nacti_otisky
from plaud_mcp import Replika, nacti_repliky
from plaud_mluvci import _banka_osob, dalsi_kolo, nacti_zlato, potvrzene_ze_zlata

PRAH_CELKEM = 0.915
PRAH_OSOBY = 0.80
PRAH_OSTRY = 0.25
MAX_KOL = 4


def _ok(x: Prirazeni, zlato: dict[int, str]) -> bool:
    return not x.neznamy and osoba_klic(x.osoba) == osoba_klic(zlato[x.i])


def _odpovedi(ukazky: list, zlato: dict[int, str]) -> dict[int, str]:
    """Odpověď na ukázku ze zlata; `null` (chybí) a neosoby = bez odpovědi."""
    return {u.i: zlato[u.i] for u in ukazky if u.i in zlato and not je_neosoba(zlato[u.i])}


def _simuluj_ukazky(rep: list[Replika], o: np.ndarray, banka: dict[str, np.ndarray], osoby: list[str],
                    zlato: dict[int, str]) -> tuple[dict[int, str], int]:
    """(potvrzené vzory, počet ukázek) po prvním kole a kolech navíc podle `dalsi_kolo`."""
    ukazky = vyber_ukazek_zuzene(rep, o, banka, osoby)
    potvrzene = _odpovedi(ukazky, zlato)
    ukazane = {u.i for u in ukazky}
    kolo = 1
    while kolo <= MAX_KOL:
        nove, doplnek, _ = dalsi_kolo(rep, o, osoby, vzory(o, potvrzene), potvrzene, ukazane, kolo)
        if not nove and not doplnek:
            break
        kolo += 1
        potvrzene.update(_odpovedi(nove + doplnek, zlato))
        ukazane |= {u.i for u in nove + doplnek}
    return potvrzene, len(ukazane)


def _brana(hodnocene: list[Prirazeni], zlato: dict[int, str]) -> list[str]:
    """Řádek po osobách a řádek brány (bez prahu; neznámý hlas = nesprávně)."""
    vse = Counter(zlato[x.i] for x in hodnocene if not je_neosoba(zlato[x.i]))
    spravne = Counter(zlato[x.i] for x in hodnocene if not je_neosoba(zlato[x.i]) and _ok(x, zlato))
    po_osobach = ", ".join(f"{k} {spravne[k]}/{vse[k]}" for k in sorted(vse))
    celkem = sum(spravne.values()) / max(sum(vse.values()), 1)
    nejslabsi = min(vse, key=lambda k: spravne[k] / vse[k])
    slabe = spravne[nejslabsi] / vse[nejslabsi]
    prosla = celkem >= PRAH_CELKEM and slabe >= PRAH_OSOBY
    return [po_osobach, f"brána: {'prošla' if prosla else 'neprošla'} (celkem {celkem:.1%}, "
                        f"nejslabší {nejslabsi} {slabe:.0%})"]


def _zuzene(slozka: Path, rep: list[Replika], o: np.ndarray, zlato: dict[int, str], banka: str,
            osoby: list[str]) -> None:
    potvrzene, pocet = _simuluj_ukazky(rep, o, _banka_osob(banka, slozka, osoby), osoby, zlato)
    vz = vzory(o, potvrzene)
    bez_prahu = prirad(rep, o, vz, potvrzene, prah_neznamy=None)
    hodnocene = [x for x in bez_prahu if x.i in zlato]
    neznamy = sum(x.neznamy for x in hodnocene)
    spravne = sum(_ok(x, zlato) for x in hodnocene)
    chyby_celkem = sum(not x.neznamy and not _ok(x, zlato) for x in hodnocene)
    print(f"ukázek {pocet}")
    print(f"správně {spravne} / chybně {chyby_celkem} / neznámý hlas {neznamy} z {len(hodnocene)}")
    for radek in _brana(hodnocene, zlato):
        print(radek)
    ostre = prirad(rep, o, vz, potvrzene, prah_neznamy=PRAH_OSTRY)
    chyby = {x.i for x in ostre if x.i in zlato and not je_neosoba(zlato[x.i]) and not _ok(x, zlato)}
    stranka = set(stranka_kontroly_zuzena(ostre, rep, seed=slozka.name)[0])
    print(f"ostré: chyb {len(chyby)}, stránka chytí {len(chyby & stranka)}, tiše zůstane {len(chyby - stranka)}")


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="regrese_mluvci.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("slozka")
    p.add_argument("zlato")
    p.add_argument("--prah-neznamy", type=float, default=None)
    p.add_argument("--zuzene", action="store_true")
    p.add_argument("--banka")
    p.add_argument("--osoby")
    a = p.parse_args(argv[1:])
    slozka = Path(a.slozka)
    rep, o = nacti_repliky(slozka), nacti_otisky(slozka)
    zlato = nacti_zlato(Path(a.zlato))
    if a.zuzene:
        osoby = [x.strip() for x in (a.osoby or "").split(",") if x.strip()]
        if not osoby or not a.banka:
            raise ValueError("--zuzene vyžaduje --banka i --osoby (např. --osoby \"Alena,Benouš\").")
        _zuzene(slozka, rep, o, zlato, a.banka, osoby)
        return 0
    potvrzene = potvrzene_ze_zlata(rep, o, zlato)
    prirazeni = prirad(rep, o, vzory(o, potvrzene), potvrzene, prah_neznamy=a.prah_neznamy)

    hodnocene = [x for x in prirazeni if x.i in zlato]
    neznamy = sum(x.neznamy for x in hodnocene)
    spravne = sum(_ok(x, zlato) for x in hodnocene)
    chyby = {x.i for x in hodnocene if not x.neznamy and not _ok(x, zlato)}
    # stránka kontroly jako v plaud_mluvci: slepý vzorek (seed = název složky) se odloží dřív
    chyceno = chyby & set(stranka_kontroly(prirazeni, rep, seed=slozka.name)[0])
    prah = "vypnutý" if a.prah_neznamy is None else f"{a.prah_neznamy:g}"
    print(f"Práh neznámého hlasu: {prah}; vzory z {len(potvrzene)} replik")
    print(f"správně {spravne} / chybně {len(chyby)} / neznámý hlas {neznamy} z {len(hodnocene)}")
    print(f"stránka kontroly chytí {len(chyceno)} z {len(chyby)} chyb")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

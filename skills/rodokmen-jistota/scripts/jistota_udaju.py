#!/usr/bin/env python3
"""Jistota u každého údaje osoby (zavedeno 5. 11. 2026).

Osoba v `data/osoby.py` může v našem poli `x` nést seznam `udaje`:

    x=dict(st='doc', udaje=[
        dict(u=1, t='rodné příjmení Malá', z=['klic_zapisu_1', 'klic_zapisu_2']),
        dict(u=4, t='narozena asi 1791 (z věku 18 let při sňatku)', z=['klic_zapisu_1']),
    ])

`u` je úroveň 1–7 (stupnice 1–6 převzatá z jiného projektu rodokmenu, úroveň 1 zpřísněná podle zkušenosti ze 3. 11. 2026:
shoda více čtení téhož zápisu není nezávislé potvrzení; úroveň 7 „zápisy si odporují“ je naše, stupnici chyběla), `t` text
údaje, `z` klíče zápisů ze `zaznamy.json`, o které se údaj opírá. Pravidla, která hlídá `chyby_udaju`:
- úroveň 1 potřebuje dva zápisy, které jsou buď z různých svazků, nebo je dělí aspoň `ODSTUP_LET` let (jiný písař); týž zápis
  vedený dvakrát (sňatek a „pramen“ pro rodiče) ani dva křty téhož písaře rok po sobě nestačí. Že potvrzující zápis nese
  právě ten údaj bez „(?)“, stroj nepozná – hlídá ten, kdo úroveň přiděluje, a kritik;
- úroveň 2 potřebuje aspoň jeden zápis; úroveň 7 aspoň dva zápisy lišící se svazkem nebo datem;
- text se značkou nejistého čtení „(?)“ nesmí mít úroveň 1 ani 2;
- každý klíč v `z` musí existovat v `zaznamy.json`.
Jak spolehlivě je přečten sám zápis (kolikrát, zda i naslepo), nese pole `overeni` zápisu v `zaznamy.json`:
`{"cteni": 3, "naslepo": true, "kdy": "3. 11. 2026", "kde": "docs/beh-…/04-….md"}` – kontroluje `chyby_overeni`.

Jako modul: `export_jistot(osoby, zaznamy)` vrátí údaje seřazené pro web, nebo vyhodí `ChybaJistoty`.
Z příkazové řádky (bez -I; místo --data jde nastavit proměnnou RODOKMEN_DATA):
    python3 <SKILL_DIR>/scripts/jistota_udaju.py --data <projekt>/data      rc 0 = pravidla drží, rc 1 = porušení
"""
from __future__ import annotations

import json
import re
import sys

UROVNE: dict[int, str] = {
    1: "potvrzeno druhým zápisem nebo dokladem",
    2: "přečteno z jednoho zápisu",
    3: "nejisté čtení",
    4: "odvozeno",
    5: "od rodiny",
    6: "hypotéza",
    7: "zápisy si odporují",
}
KRATCE: dict[int, str] = {
    1: "potvrzeno",
    2: "z jednoho zápisu",
    3: "nejisté čtení",
    4: "odvozeno",
    5: "od rodiny",
    6: "hypotéza",
    7: "rozpor zápisů",
}
ODSTUP_LET = 5
POLE_OVERENI = {"cteni", "naslepo", "kdy", "kde"}
POLE_UDAJE = {"u", "t", "z"}
ROK = re.compile(r"(?<!\d)(1[5-9]\d\d|20[0-4]\d)(?!\d)")
NEJISTE = "(?)"


class ChybaJistoty(Exception):
    """Údaje s úrovní jistoty porušují pravidla – export se zastaví."""


def _ruzne_zapisy(klice: list[str], zaznamy: dict[str, dict]) -> int:
    """Počet zápisů lišících se svazkem nebo datem (týž zápis pod dvěma klíči se počítá jednou)."""
    return len({(zaznamy[k].get("svazek"), zaznamy[k].get("datum")) for k in klice if k in zaznamy})


DRUH_REJSTRIK = "I"   # rejstřík se do nezávislé dvojice úrovně 1 nepočítá


def _nezavisle_zapisy(klice: list[str], zaznamy: dict[str, dict]) -> bool:
    """Je mezi zápisy dvojice z různých svazků nebo s odstupem aspoň ODSTUP_LET let?

    Zápis druhu rejstřík (`druh` == "I" ve formátu pluginu rodokmen) se nepočítá: rejstřík je výtah z knihy,
    ne nezávislý doklad (od 24. 11. 2026)."""
    popisy = [(zaznamy[k].get("svazek"), rok_zapisu(zaznamy[k])) for k in klice
              if k in zaznamy and zaznamy[k].get("druh") != DRUH_REJSTRIK]
    for i, (svazek_a, rok_a) in enumerate(popisy):
        for svazek_b, rok_b in popisy[i + 1:]:
            if svazek_a != svazek_b:
                return True
            if rok_a is not None and rok_b is not None and abs(rok_a - rok_b) >= ODSTUP_LET:
                return True
    return False


def chyby_overeni(klic: str, overeni: object) -> list[str]:
    """Porušení tvaru pole `overeni` u zápisu (prázdný seznam = v pořádku)."""
    if not isinstance(overeni, dict) or set(overeni) - POLE_OVERENI or "cteni" not in overeni:
        return [f"zápis {klic}: overeni má být slovník s polem cteni a případně naslepo, kdy, kde"]
    chyby: list[str] = []
    if not isinstance(overeni["cteni"], int) or isinstance(overeni["cteni"], bool) or overeni["cteni"] < 1:
        chyby.append(f"zápis {klic}: overeni.cteni má být počet čtení (celé číslo od 1)")
    if not isinstance(overeni.get("naslepo", False), bool):
        chyby.append(f"zápis {klic}: overeni.naslepo má být true nebo false")
    elif overeni.get("naslepo") and isinstance(overeni["cteni"], int) and overeni["cteni"] < 2:
        chyby.append(f"zápis {klic}: čtení naslepo je druhé čtení – overeni.cteni musí být aspoň 2")
    for pole in ("kdy", "kde"):
        if pole in overeni and (not isinstance(overeni[pole], str) or not overeni[pole].strip()):
            chyby.append(f"zápis {klic}: overeni.{pole} má být neprázdný text")
    return chyby


def chyby_udaju(k: int, udaje: object, zaznamy: dict[str, dict]) -> list[str]:
    """Vrátí porušení pravidel u údajů jedné osoby (prázdný seznam = v pořádku)."""
    if not isinstance(udaje, list) or not udaje:
        return [f"osoba {k}: x.udaje má být neprázdný seznam"]
    chyby: list[str] = []
    for i, udaj in enumerate(udaje, start=1):
        kde = f"osoba {k}, údaj {i}"
        if not isinstance(udaj, dict) or set(udaj) - POLE_UDAJE or not {"u", "t"} <= set(udaj):
            chyby.append(f"{kde}: údaj má mít pole u, t a případně z")
            continue
        uroven, text, klice = udaj["u"], udaj["t"], udaj.get("z", [])
        if uroven not in UROVNE:
            chyby.append(f"{kde}: neznámá úroveň {uroven!r} (platí 1–7)")
            continue
        if not isinstance(text, str) or not text.strip():
            chyby.append(f"{kde}: prázdný text")
            continue
        if not isinstance(klice, list) or len(set(klice)) != len(klice):
            chyby.append(f"{kde}: z má být seznam klíčů zápisů bez opakování")
            continue
        nezname = [z for z in klice if z not in zaznamy]
        if nezname:
            chyby.append(f"{kde}: zápis neexistuje: {', '.join(nezname)}")
            continue
        if uroven in (1, 2) and NEJISTE in text:
            chyby.append(f"{kde}: text s „(?)“ nesmí mít úroveň {uroven} – nejisté čtení je úroveň 3")
        if uroven == 1 and not _nezavisle_zapisy(klice, zaznamy):
            chyby.append(f"{kde}: úroveň 1 potřebuje dva zápisy z různých svazků nebo s odstupem aspoň {ODSTUP_LET} let"
                         " (rejstřík se nepočítá – je výtah z knihy)")
        if uroven == 7 and _ruzne_zapisy(klice, zaznamy) < 2:
            chyby.append(f"{kde}: úroveň 7 (rozpor) potřebuje aspoň dva zápisy, které si odporují")
        if uroven == 2 and not klice:
            chyby.append(f"{kde}: úroveň 2 potřebuje zápis, ze kterého je údaj přečten")
    return chyby


def rok_zapisu(zaznam: dict) -> int | None:
    """První rok v datu zápisu („12. 9. 1809“ → 1809)."""
    nalez = ROK.search(str(zaznam.get("datum") or ""))
    return int(nalez.group(1)) if nalez else None


def jistota_osoby(udaje: list[dict], zaznamy: dict[str, dict]) -> dict:
    """Údaje seřazené podle úrovně (v úrovni v pořadí zápisu) a souhrn počtů pro stránku osoby."""
    serazene = sorted(enumerate(udaje), key=lambda dvojice: (dvojice[1]["u"], dvojice[0]))
    polozky = [
        {
            "u": udaj["u"],
            "popis": UROVNE[udaj["u"]],
            "t": udaj["t"],
            "zapisy": [{"klic": z, "rok": rok_zapisu(zaznamy[z]), "nazev": zaznamy[z].get("nazev", ""),
                        "cteni": (zaznamy[z].get("overeni") or {}).get("cteni"),
                        "naslepo": bool((zaznamy[z].get("overeni") or {}).get("naslepo"))}
                       for z in udaj.get("z", [])],
        }
        for _, udaj in serazene
    ]
    souhrn = [{"u": u, "kratce": KRATCE[u], "pocet": sum(1 for p in polozky if p["u"] == u)}
              for u in UROVNE if any(p["u"] == u for p in polozky)]
    return {"udaje": polozky, "souhrn": souhrn}


def export_jistot(osoby: dict[int, dict], zaznamy_seznam: list[dict]) -> dict[str, dict]:
    """Kekulého číslo (text) → údaje s úrovní a souhrn; jen osoby, které mají `x.udaje`."""
    zaznamy = {z["klic"]: z for z in zaznamy_seznam}
    chyby: list[str] = [ch for z in zaznamy_seznam if "overeni" in z for ch in chyby_overeni(z["klic"], z["overeni"])]
    vystup: dict[str, dict] = {}
    for k in sorted(osoby):
        udaje = (osoby[k].get("x") or {}).get("udaje")
        if udaje is None:
            continue
        nalezene = chyby_udaju(k, udaje, zaznamy)
        chyby += nalezene
        if not nalezene:
            vystup[str(k)] = jistota_osoby(udaje, zaznamy)
    if chyby:
        raise ChybaJistoty("Údaje s úrovní jistoty v osoby.py porušují pravidla:\n" + "\n".join(chyby))
    return vystup


def main(argv: list[str]) -> int:
    from spolecne import ChybaDat, nacti_py, slozka_dat

    try:
        data, _ = slozka_dat(argv)
        osoby = nacti_py(data / "osoby.py")["P"]
    except ChybaDat as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 2
    zaznamy = json.loads((data / "zaznamy.json").read_text(encoding="utf-8"))
    try:
        vystup = export_jistot(osoby, zaznamy)
    except ChybaJistoty as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 1
    pocet = sum(len(v["udaje"]) for v in vystup.values())
    print(f"Úrovně jistoty: {len(vystup)} z {len(osoby)} osob, {pocet} údajů, pravidla drží.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

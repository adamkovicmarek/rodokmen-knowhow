#!/usr/bin/env python3
"""Jistota u každého údaje osoby (zavedeno 5. 11. 2026, od 12. 12. 2026 sedm pojmenovaných stavů místo stupnice 1–7).

Osoba v `data/osoby.py` může v našem poli `x` nést seznam `udaje`:

    x=dict(st='doc', udaje=[
        dict(u='dolozeno', t='rodné příjmení Malá', z=['klic_zapisu_1', 'klic_zapisu_2']),
        dict(u='odvozeno', t='narozena asi 1791 (z věku 18 let při sňatku)', z=['klic_zapisu_1']),
    ])

`u` je kód stavu jistoty (`STAVY`, od nejsilnějšího): dolozeno · precteno · nejiste_cteni · odvozeno · od_rodiny ·
hypoteza · rozpor. Číslo staré stupnice 1–7 je chyba s návodem, jak ho přepsat (1 → dolozeno … 7 → rozpor).
`t` text údaje, `z` klíče zápisů ze `zaznamy.json`, o které se údaj opírá. Pravidla, která hlídá `chyby_udaju`:
- doloženo potřebuje buď jeden doklad mimo knihy (pole zápisu `trida_pramene` = list, listina, doklad), nebo dva nezávislé
  zápisy v knihách – z různých svazků, nebo s odstupem aspoň `ODSTUP_LET` let. Jeden zápis v matrice nebo gruntovní knize
  je přečteno. Zápis bez pole `trida_pramene` je kniha, zápis druhu `I` bez pole rejstřík. Rejstřík se nepočítá (je výtah z knihy); opis (`opis_z` s klíčem originálu: druhá řada matriky, opis do jiné
  farnosti) a jeho originál jsou jeden zápis – opis potvrzuje čtení, ne událost. Že údaj opravdu nesou oba zápisy, že čtení
  té hodnoty není sporné a že jí neodporuje silnější pramen, stroj nepozná – hlídá ten, kdo stav přiděluje, a kritik;
- přečteno potřebuje aspoň jeden zápis; rozpor aspoň dva zápisy lišící se svazkem nebo datem;
- text se značkou nejistého čtení „(?)“ nesmí být doloženo ani přečteno;
- každý klíč v `z` musí existovat v `zaznamy.json`.
Třída pramene zápisu (`trida_pramene`): list = rodný, oddací, úmrtní list, výpis z matriky i opis, sken zápisu od matričního
úřadu · listina = jiná úřední listina v rodině (pas, průkaz, vysvědčení, smlouva) · doklad = psaný lidmi a evidence (dotazník,
posudek, parte, sčítání, přihláška, odvodní karta, hrob, seznam ztrát, noviny) · kniha = matrika, gruntovní kniha, kniha smluv,
soupis poddaných, urbář · rejstrik = rejstřík matriky. Zápis bez pole se bere jako kniha (nejpřísnější výklad); neplatná
hodnota je chyba.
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

STAVY: tuple[str, ...] = ("dolozeno", "precteno", "nejiste_cteni", "odvozeno", "od_rodiny", "hypoteza", "rozpor")
NAZVY: dict[str, str] = {
    "dolozeno": "doloženo",
    "precteno": "přečteno",
    "nejiste_cteni": "nejisté čtení",
    "odvozeno": "odvozeno",
    "od_rodiny": "od rodiny",
    "hypoteza": "hypotéza",
    "rozpor": "zápisy si odporují",
}
POPISY: dict[str, str] = {
    "dolozeno": "stojí v úředním listu, rodinném dokladu, sčítání nebo na hrobě, nebo shodně ve dvou nezávislých zápisech v knihách",
    "precteno": "přečteno v jednom zápisu v matrice nebo gruntovní knize, jiný doklad to zatím nepotvrzuje",
    "nejiste_cteni": "v zápisu to stojí, ale čtení toho místa je sporné",
    "odvozeno": "vypočteno z věku nebo usouzeno z jiných údajů",
    "od_rodiny": "z vyprávění nebo rodinného stromu",
    "hypoteza": "návrh, který zatím nic nepotvrdilo",
    "rozpor": "zápisy si odporují",
}
Z_CISLA: dict[int, str] = dict(enumerate(STAVY, start=1))   # jen pro hlášku u čísla staré stupnice
TRIDY_PRAMENE: tuple[str, ...] = ("list", "listina", "doklad", "kniha", "rejstrik")
STACI_SAMY = frozenset({"list", "listina", "doklad"})
ODSTUP_LET = 5         # dva zápisy z téhož svazku jsou nezávislé, dělí-li je aspoň tolik let
POLE_OPISU = "opis_z"  # pole zápisu: klíč zápisu, ze kterého je opsán (opis a originál = jeden zápis)
POLE_OVERENI = {"cteni", "naslepo", "kdy", "kde"}
POLE_UDAJE = {"u", "t", "z"}
ROK = re.compile(r"(?<!\d)(1[5-9]\d\d|20[0-4]\d)(?!\d)")
CELE_DATUM = re.compile(r"(?P<den>\d{1,2})\. ?(?P<mesic>\d{1,2})\. ?\d{4}")
NEJISTE = "(?)"


class ChybaJistoty(Exception):
    """Údaje se stavem jistoty porušují pravidla – export se zastaví."""


class ChybaStavu(ValueError):
    """Hodnota jistoty není kód stavu."""


def stav(hodnota: object) -> str:
    """Kód stavu; číslo staré stupnice 1–7 i cokoli jiného = `ChybaStavu` s návodem."""
    if isinstance(hodnota, str) and hodnota in STAVY:
        return hodnota
    if isinstance(hodnota, int) and not isinstance(hodnota, bool) and hodnota in Z_CISLA:
        preklad = " · ".join(f"{cislo} → {kod}" for cislo, kod in Z_CISLA.items())
        raise ChybaStavu(f"{hodnota} je číslo staré stupnice jistoty 1–7; piš název stavu: {preklad}"
                         " (u bývalé jedničky ověř, že splňuje pravidlo stavu doloženo)")
    raise ChybaStavu(f"neznámý stav jistoty {hodnota!r} (platí: {', '.join(STAVY)})")


def rok_zapisu(zaznam: dict) -> int | None:
    """První rok v datu zápisu („12. 9. 1809“ → 1809)."""
    nalez = ROK.search(str(zaznam.get("datum") or ""))
    return int(nalez.group(1)) if nalez else None


def trida_pramene(zapis: dict) -> str:
    """Třída pramene zápisu; zápis bez pole: druh `I` (rejstřík) je rejstřík, jinak kniha (nejpřísnější výklad)."""
    return zapis.get("trida_pramene") or ("rejstrik" if zapis.get("druh") == "I" else "kniha")


def chyby_tridy(klic: str, zapis: dict) -> list[str]:
    """Neplatná hodnota pole `trida_pramene` u zápisu (prázdný seznam = v pořádku nebo pole chybí)."""
    if "trida_pramene" not in zapis or zapis["trida_pramene"] in TRIDY_PRAMENE:
        return []
    return [f"zápis {klic}: trida_pramene má být {', '.join(TRIDY_PRAMENE)} (je {zapis['trida_pramene']!r}) – "
            "matrika a gruntovní kniha = kniha"]


def chyby_opisu(klic: str, zapis: dict, zaznamy: dict[str, dict]) -> list[str]:
    """Pole `opis_z` musí nést klíč jiného zápisu, který v datech je (prázdný seznam = v pořádku nebo pole chybí)."""
    if POLE_OPISU not in zapis:
        return []
    original = zapis[POLE_OPISU]
    if not isinstance(original, str) or original not in zaznamy or original == klic:
        return [f"zápis {klic}: {POLE_OPISU} má nést klíč originálu, který je v zaznamy.json (je {original!r}) – "
                "oprav klíč, nebo pole smaž, není-li zápis opis"]
    return []


def _ruzne_zapisy(klice: list[str], zaznamy: dict[str, dict]) -> int:
    """Počet zápisů lišících se svazkem nebo datem (týž zápis pod dvěma klíči se počítá jednou)."""
    return len({(zaznamy[k].get("svazek"), zaznamy[k].get("datum")) for k in klice if k in zaznamy})


def _odstup_staci(a: dict, b: dict) -> bool:
    """Dělí dva zápisy téhož svazku aspoň ODSTUP_LET let? Podle celých dat; nemá-li jeden z nich den a měsíc, podle letopočtu."""
    rok_a, rok_b = rok_zapisu(a), rok_zapisu(b)
    if rok_a is None or rok_b is None:
        return False
    dny = [CELE_DATUM.fullmatch(str(z.get("datum") or "")) for z in (a, b)]
    if not all(dny):
        return abs(rok_a - rok_b) >= ODSTUP_LET
    starsi, mladsi = sorted((rok, int(d["mesic"]), int(d["den"])) for rok, d in zip((rok_a, rok_b), dny))
    return mladsi >= (starsi[0] + ODSTUP_LET, *starsi[1:])


def _nezavisle_zapisy(klice: list[str], zaznamy: dict[str, dict]) -> bool:
    """Je mezi zápisy v knihách dvojice z různých svazků nebo s odstupem aspoň ODSTUP_LET let?

    Rejstřík se nepočítá. Opis (`opis_z` s klíčem zápisu) platí jako svůj originál."""
    def puvod(klic: str) -> str:
        original = zaznamy[klic].get(POLE_OPISU)
        return original if isinstance(original, str) and original in zaznamy else klic

    zdroje = [zaznamy[k] for k in dict.fromkeys(puvod(k) for k in klice
                                                if k in zaznamy and trida_pramene(zaznamy[k]) == "kniha")]
    return any(a.get("svazek") != b.get("svazek") or _odstup_staci(a, b)
               for i, a in enumerate(zdroje) for b in zdroje[i + 1:])


def staci_na_dolozeno(klice: list[str], zaznamy: dict[str, dict]) -> bool:
    """Stačí citované zápisy na stav doloženo: jeden doklad mimo knihy, nebo dva nezávislé zápisy v knihách?"""
    return (any(k in zaznamy and trida_pramene(zaznamy[k]) in STACI_SAMY for k in klice)
            or _nezavisle_zapisy(klice, zaznamy))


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
        text, klice = udaj["t"], udaj.get("z", [])
        try:
            kod = stav(udaj["u"])
        except ChybaStavu as chyba:
            chyby.append(f"{kde}: {chyba}")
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
        if kod in ("dolozeno", "precteno") and NEJISTE in text:
            chyby.append(f"{kde}: text s „(?)“ nesmí být {NAZVY[kod]} – nejisté čtení je stav nejiste_cteni")
        if kod == "dolozeno" and not staci_na_dolozeno(klice, zaznamy):
            chyby.append(f"{kde}: doloženo potřebuje zápis v dokladu mimo knihy (list, listina, dotazník, parte, sčítání, hrob),"
                         f" nebo dva nezávislé zápisy v knihách (jiný svazek nebo odstup aspoň {ODSTUP_LET} let; rejstřík"
                         " ani opis se nepočítají) – jeden zápis v matrice nebo gruntovní knize je přečteno;"
                         " je-li zápis list nebo doklad, doplň mu pole trida_pramene (zápis bez pole je kniha)")
        if kod == "rozpor" and _ruzne_zapisy(klice, zaznamy) < 2:
            chyby.append(f"{kde}: rozpor potřebuje aspoň dva zápisy, které si odporují")
        if kod == "precteno" and not klice:
            chyby.append(f"{kde}: přečteno potřebuje zápis, ze kterého je údaj přečten")
    return chyby


def jistota_osoby(udaje: list[dict], zaznamy: dict[str, dict]) -> dict:
    """Údaje seřazené podle pořadí stavu (ve stavu v pořadí zápisu) a souhrn počtů pro stránku osoby."""
    serazene = sorted(enumerate(udaje), key=lambda dvojice: (STAVY.index(stav(dvojice[1]["u"])), dvojice[0]))
    polozky = [
        {
            "u": stav(udaj["u"]),
            "nazev": NAZVY[stav(udaj["u"])],
            "popis": POPISY[stav(udaj["u"])],
            "t": udaj["t"],
            "zapisy": [{"klic": z, "rok": rok_zapisu(zaznamy[z]), "nazev": zaznamy[z].get("nazev", ""),
                        "trida_pramene": trida_pramene(zaznamy[z]),
                        "cteni": (zaznamy[z].get("overeni") or {}).get("cteni"),
                        "naslepo": bool((zaznamy[z].get("overeni") or {}).get("naslepo"))}
                       for z in udaj.get("z", [])],
        }
        for _, udaj in serazene
    ]
    souhrn = [{"u": kod, "nazev": NAZVY[kod], "pocet": sum(1 for p in polozky if p["u"] == kod)}
              for kod in STAVY if any(p["u"] == kod for p in polozky)]
    return {"udaje": polozky, "souhrn": souhrn}


def export_jistot(osoby: dict[int, dict], zaznamy_seznam: list[dict]) -> dict[str, dict]:
    """Kekulého číslo (text) → údaje se stavem jistoty a souhrn; jen osoby, které mají `x.udaje`."""
    zaznamy = {z["klic"]: z for z in zaznamy_seznam}
    chyby: list[str] = [ch for z in zaznamy_seznam if "overeni" in z for ch in chyby_overeni(z["klic"], z["overeni"])]
    chyby += [ch for z in zaznamy_seznam for ch in chyby_tridy(z["klic"], z)]
    chyby += [ch for z in zaznamy_seznam for ch in chyby_opisu(z["klic"], z, zaznamy)]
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
        raise ChybaJistoty("Údaje se stavem jistoty v osoby.py porušují pravidla:\n" + "\n".join(chyby))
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
    print(f"Stavy jistoty: {len(vystup)} z {len(osoby)} osob, {pocet} údajů, pravidla drží.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

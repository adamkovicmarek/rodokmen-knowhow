"""Tok jedné nahrávky z Plaudu: ukázky hlasů → přiřazení mluvčích → kontrola uživatelem → přepis.

Složka nahrávky obsahuje výstup `plaud_mcp.py` (`plaud-transaction.json`, `audio-plaud.*`) a `otisky.npz`
z `otisky.py`. Podpříkazy:

  ukazky <složka> [--osoby "A,B"] [--banka <složka>] [--zuzene]
  prirad <složka> --vysledek <soubor> [--vysledek …] [--banka <složka>]
  dokonci <složka> --vysledek <soubor> --banka <složka> --denik <soubor> [--slovnik <z-nahravek.md>]
  jmena-stranka <složka> --navrhy <json>
  jmena <složka> --navrhy <json> --vysledek <soubor>
  banka-ze-zlata <složka> <zlato.json> --banka <složka banky>
  vynech <složka> --pasaze <json>
  jmena-trideni <složka> --navrhy <navrhy-jmen.json> --slovnik <z-nahravek.md> --prepisy <transakce …>
                --jmena <jmena.md> <prezdivky.md> [--jen-vypis-slovniku] [--nikdy-automaticky <soubor>]
  stranka <složka>

`stranka` (jen postup skoro sám, po `jmena-trideni`) přegeneruje jednu stránku `kontrola/index.html`: skupiny
Neznámé hlasy, Nejrizikovější repliky, Slepý vzorek – bez návrhu a Sporná jména (z `jmena/trideni.json`, volby
schválit / zamítnout, čísla za vzorkem). Titulek i klíč úložiště prohlížeče nesou otisk mapy mluvčích a sporných
jmen; `kontrola.json` dostane `jmena` ({"<id>": pořadí ve sporných}) a `otisk`. `prirad` u `--zuzene` vyrábí
tutéž stránku bez jmen.

`dokonci` u postupu skoro sám potřebuje `jmena/trideni.json` a nebere `--slovnik`; první řádek výsledku musí nést
otisk přepočtený z dnešní mapy mluvčích a dnešních sporných jmen. Na texty použije nejdřív automatické návrhy,
pak schválené sporné (každá oprava `[G]`), zapíše počty jmen do deníku a až po něm `jmena/pouzito.json`
(`otisk`, `automaticky`, `schvaleno`; existuje-li, kód 1). `jmena` pak takovou nahrávku odmítne.

`jmena-trideni` roztřídí návrhy oprav jmen s verdiktem kritika (`"kritik": "PONECHAT"|"VYŘADIT"`) přes
`jmena_auto.roztrid` na automatické, sporné (na stránku k uživateli) a vyřazené a zapíše `jmena/trideni.json`.
Nálezy slovníku (doložené zkomoleniny i položky přeskočené kvůli běžnému slovu) nad texty `plaud-transaction.json`
musí v návrzích být s verdiktem kritika: nález, jehož (replika, puvodni) návrhy nemají, ukončí třídění kódem 1
dřív, než se cokoli zapíše. `--jen-vypis-slovniku` je jen vypíše jako JSON (bez verdiktu, pro kritika) a nic
nezapíše. Potřebuje
`whisper-jmena/<i>.json` (z `whisper_jmena.py`) ke každé replice s návrhem; každý automatický i sporný návrh
musí jít použít na texty transakce.

`vynech` (po `prirad`, před opravou jmen) nahradí pasáže `[{"replika": i, "text": "…"}]` značkou `[vynecháno]`
v `plaud-transaction.json`, `prepis.json` + `prepis.md` a ve všech `*.html` v podsložkách; každá pasáž musí být
v textu repliky právě jednou. Vše se ověří dřív, než se cokoli zapíše (chyba = kód 1, nic se nezmění). Provedené
pasáže s časy repliky (`start`, `konec`, s) jdou do `vynechano.json`; dvojice (replika, text) už tam zapsaná
se při opakování přeskočí.

`jmena-stranka` vyrobí `jmena/index.html` (výřez audia, text repliky, „návrh: X → Y“, volby schválit /
zamítnout; titulek nese otisk návrhů) z návrhů oprav jmen (JSON pole `{"replika": i, "puvodni": "…", "nove": "…"}`,
`replika` = index v `prepis.json` od 0). `jmena` použije jen návrhy označené „schválit“ ve výsledku téže stránky
(první řádek s otiskem) na texty v `prepis.json` a přegeneruje `prepis.md`; použití zapíše do `jmena/pouzito.json`
a týž výsledek podruhé odmítne. `dokonci --slovnik` text nemění: nálezy slovníku zapíše jako návrhy do
`navrhy-ze-slovniku.json` a položky přeskočené kvůli běžnému slovu do `nahrady.json` (`{"preskoceno": […]}`).
Složka banky (`--banka`) musí existovat.

`ukazky --zuzene` (vyžaduje `--osoby` i `--banka`) vybere ukázky přes `vyber_ukazek_zuzene` a zapíše
`"zuzene": true` do `ukazky.json`; `prirad` pak porovnává banku jen s ohlášenými osobami. Bez `--osoby`
jsou osoby stránky jména v bance (abecedně) a `--zuzene` nejde.

Návratové kódy `prirad`: 0 = hotovo, stránka kontroly; 1 = chyba vstupu (mimo jiné chybí výsledek
některého kola); 3 = kolo ukázek navíc (`vzory-N`) – pro Plaudova mluvčího bez jména (až 3 jeho nejdelší
repliky s otiskem) a pro osobu bez vzoru (doplněk). Mluvčí, jehož repliky už ukázané byly, nebo který
nemá žádnou repliku s otiskem, přiřazení neblokuje – jen varování.

Nahrávka se v bance pozná podle `id` z `plaud-meta.json`, v deníku podle `name`; bez nich podle názvu
složky. Seed slepého vzorku je název složky.
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

import lib
from banka import nacti_banku, pridej_do_banky
from denik_kvality import POSTUP_RUCNI, POSTUP_SKORO_SAM, RadekDeniku, ma_radek, zapis_radek
from mluvci import (NEZNAMY_HLAS, Prirazeni, Ukazka, bez_vzoru, je_neosoba, ma_otisk, nepojmenovani,
                    osoba_klic, prirad, stranka_kontroly,
                    stranka_kontroly_zuzena, vyber_doplnku, vyber_ukazek, vyber_ukazek_zuzene,
                    vzory)
from jmena_auto import OKNO_WHISPERU, PONECHAT, nacti_nikdy_automaticky, polozky_slovniku, roztrid, slysel_vic
from oprava_jmen import (Navrh, aplikuj_navrhy, bezna_slova, nacti_jmena, nacti_slovnik, nahrad_dolozene,
                         preskocene, Zkomolenina)
from otisky import nacti_otisky, najdi_audio
from plaud_mcp import META, TRANSAKCE, Replika, nacti_repliky
from stranka_hlasu import Polozka, html_skupin, html_stranky, nacti_vysledek, rozdel_vysledek, vyrez_audio
from vynechani import obsahuje_odstavec_s, vynech_v_html, vynech_v_textu

UKAZKY = "ukazky.json"
PRIRAZENI = "prirazeni.json"
KONTROLA = "kontrola"
PREPIS_MD = "prepis.md"
PREPIS_JSON = "prepis.json"
NAHRADY = "nahrady.json"
POTVRDIL = "uživatel"
POTVRDIL_ZLATO = "uživatel (zlatý vzorek)"
VZORU_ZE_ZLATA = 2
MIN_ROZDIL_ZLATO = 0.10
TITULEK_VZORU = "Vzory hlasů"
TITULEK_KONTROLY = "Kontrola mluvčích"
ZNACKA_NEJISTA = "(?)"
UKAZEK_NEPOJMENOVANEHO = 3
NEPOJMENOVANY = "nepojmenovaný mluvčí"
NEVIM = osoba_klic("nevím")
_NEHODNOTI = frozenset(osoba_klic(n) for n in ("víc lidí", "nevím"))
DELKA_OTISKU_MAPY = 8
JMENA = "jmena"
NAVRHY_STRANKY = "navrhy.json"
POUZITO = "pouzito.json"
NAVRHY_SLOVNIKU = "navrhy-ze-slovniku.json"
VYNECHANO = "vynechano.json"
WHISPER_JMENA = "whisper-jmena"
TRIDENI = "trideni.json"
ZDROJ_SLOVNIK = "slovník"
TITULEK_JMEN = "Oprava jmen"
SCHVALIT = "schválit"
ZAMITNOUT = "zamítnout"
VOLBY_JMEN = [SCHVALIT, ZAMITNOUT]


def nahravka_meta(slozka: Path) -> tuple[str, str]:
    """(id pro banku, název pro deník) z `plaud-meta.json`; chybí-li soubor nebo pole, název složky."""
    meta = {}
    if (slozka / META).exists():
        meta = json.loads((slozka / META).read_text(encoding="utf-8"))
    return str(meta.get("id") or slozka.name), str(meta.get("name") or slozka.name)


def _cas(sekundy: float) -> str:
    s = int(sekundy)
    return f"{s // 60:02d}:{s % 60:02d}"


def _nacti(slozka: Path) -> tuple[list[Replika], np.ndarray]:
    """Repliky a otisky; počet řádků otisků musí sedět s počtem replik."""
    rep, o = nacti_repliky(slozka), nacti_otisky(slozka)
    if o.shape[0] != len(rep):
        raise ValueError(f"otisky nesedí s přepisem ({o.shape[0]} otisků, {len(rep)} replik) – "
                         f"spusť otisky.py znovu ({slozka}).")
    return rep, o


def _nacti_json(cesta: Path) -> object:
    if not cesta.exists():
        raise FileNotFoundError(f"Chybí {cesta} – spusť nejdřív předchozí krok toku.")
    return json.loads(cesta.read_text(encoding="utf-8"))


def _zapis_json(cesta: Path, data: object) -> None:
    lib.atomic_write_text(cesta, json.dumps(data, ensure_ascii=False, indent=1))


def _osoby_stranky(osoby: list[str], dalsi: list[str]) -> list[str]:
    """Volby na stránce: zadané osoby, pak další jména (sloučená přes osoba_klic), bez neosob."""
    vysledek: list[str] = []
    videne: set[str] = set()
    for jmeno in osoby + dalsi:
        klic = osoba_klic(jmeno)
        if klic in videne or je_neosoba(jmeno) or jmeno == NEZNAMY_HLAS:
            continue
        videne.add(klic)
        vysledek.append(jmeno)
    return vysledek


def _stranka(slozka: Path, podslozka: str, predpona: str, titulek: str, uvod: str,
             polozky: list[tuple[int, Replika, str | None]], osoby: list[str], audio: Path) -> Path:
    """Výřezy audia + index.html; položka = (id, replika, návrh nebo None)."""
    cil = slozka / podslozka
    cil.mkdir(parents=True, exist_ok=True)
    stranka: list[Polozka] = []
    for id_, r, navrh in polozky:
        soubor = f"{predpona}{id_:02d}.mp3"
        vyrez_audio(audio, r.start, r.konec, cil / soubor)
        stranka.append(Polozka(id=id_, nadpis=f"{id_}. [{_cas(r.start)}]", text=r.text,
                               navrh=navrh, soubor=soubor))
    index = cil / "index.html"
    klic = klic_uloziste(slozka, podslozka, {id_: r.i for id_, r, _ in polozky})
    lib.atomic_write_text(index, html_stranky(titulek, uvod, stranka, osoby, klic))
    return index


def klic_uloziste(slozka: Path, podslozka: str, mapa: dict[int, int]) -> str:
    """Klíč uložených odpovědí v prohlížeči: id nahrávky + podsložka + otisk mapy číslo ukázky → replika.

    Přegenerovaná stránka s jinými replikami tak nepřevezme staré odpovědi.
    """
    otisk = hashlib.sha1(json.dumps(sorted(mapa.items())).encode("utf-8")).hexdigest()[:DELKA_OTISKU_MAPY]
    return f"{nahravka_meta(slozka)[0]}-{podslozka}-{otisk}"


def _ukazky_zaznam(u: Ukazka, id_: int, kolo: int) -> dict:
    return {"id": id_, "kolo": kolo, "i": u.i, "plaud": u.plaud, "navrh": u.navrh, "podobnost": u.podobnost}


def _stranka_vzoru(slozka: Path, kolo: int, ukazky: list[Ukazka], prvni_id: int,
                   osoby: list[str], rep: list[Replika]) -> tuple[Path, list[dict]]:
    podslozka = "vzory" if kolo == 1 else f"vzory-{kolo}"
    titulek = f"{TITULEK_VZORU} – {nahravka_meta(slozka)[1]}"
    if kolo > 1:
        titulek += f" – kolo {kolo}"
    zaznamy = [_ukazky_zaznam(u, prvni_id + k, kolo) for k, u in enumerate(ukazky)]
    polozky = [(z["id"], rep[z["i"]], None) for z in zaznamy]
    uvod = "Poslechni každou ukázku a vyber, kdo mluví. Když nevíš, nech ji prázdnou."
    return _stranka(slozka, podslozka, "v", titulek, uvod, polozky, osoby, najdi_audio(slozka)), zaznamy


def _banka(cesta: str | None, slozka: Path) -> dict[str, np.ndarray]:
    return nacti_banku(Path(cesta), bez_nahravky=nahravka_meta(slozka)[0]) if cesta else {}


def _banka_osob(cesta: str | None, slozka: Path, osoby: list[str]) -> dict[str, np.ndarray]:
    """Banka bez téže nahrávky omezená na ohlášené osoby (porovnání přes `osoba_klic`)."""
    klice = {osoba_klic(j) for j in osoby}
    return {k: v for k, v in _banka(cesta, slozka).items() if osoba_klic(k) in klice}


def cmd_ukazky(slozka: Path, osoby: list[str] | None, banka: str | None, zuzene: bool = False) -> int:
    """`osoby` None = uživatel neodpověděl: osoby stránky jsou jména v bance (abecedně)."""
    if zuzene and (osoby is None or banka is None):
        raise ValueError("--zuzene vyžaduje --osoby i --banka (zúžený výběr stojí na ohlášených osobách "
                         "a na bance).")
    if osoby is not None and not osoby:
        raise ValueError("--osoby je prázdné – napiš, kdo na nahrávce mluví (např. \"Alena,Benouš\").")
    vsechna_banka = _banka(banka, slozka)
    if osoby is None:
        osoby = sorted(vsechna_banka)
        if not osoby:
            raise ValueError("Bez --osoby je potřeba neprázdná banka (--banka) – jinak napiš, kdo na nahrávce "
                             "mluví (např. --osoby \"Alena,Benouš\").")
    rep, o = _nacti(slozka)
    if zuzene:
        ukazky = vyber_ukazek_zuzene(rep, o, _banka_osob(banka, slozka, osoby), osoby)
    else:
        ukazky = vyber_ukazek(rep, o, vsechna_banka)
    index, zaznamy = _stranka_vzoru(slozka, 1, ukazky, 1, osoby, rep)
    _zapis_json(slozka / UKAZKY, {"osoby": osoby, "kolo": 1, "zuzene": zuzene, "ukazky": zaznamy})
    if not zaznamy:
        print("Varování: žádná skupina nemá 3 repliky ≥ 2,5 s – doplněk vybere prirad "
              "(spusť prirad s výsledkem prázdné stránky vzory).")
    print(f"Ukázek: {len(zaznamy)}; stránka: {index}")
    return 0


def over_nahravku_vzoru(slozka: Path, text: str) -> None:
    """Výsledek stránky ukázek s názvem nahrávky v titulku musí patřit k téhle nahrávce (ValueError).

    Starší výsledky bez názvu („Vzory hlasů:“, „Vzory hlasů – kolo 2:“) projdou beze změny."""
    hlavicka = next((r.strip() for r in text.splitlines() if r.strip()), "")
    nazev = nahravka_meta(slozka)[1]
    if not hlavicka.startswith(f"{TITULEK_VZORU} – ") or hlavicka.startswith(f"{TITULEK_VZORU} – kolo "):
        return
    if not hlavicka.startswith(f"{TITULEK_VZORU} – {nazev}"):
        raise ValueError(f"Výsledek patří k jiné nahrávce (první řádek „{hlavicka}“, tahle je „{nazev}“) – "
                         f"zkopíruj výsledek ze stránky ukázek ve složce {slozka}.")


def _nacti_vysledky(cesty: list[str], platna_id: set[int], osoby: list[str]) -> dict[int, str]:
    vysledek: dict[int, str] = {}
    for cesta in cesty:
        for id_, osoba in nacti_vysledek(Path(cesta).read_text(encoding="utf-8"), platna_id, osoby).items():
            if id_ in vysledek and osoba_klic(vysledek[id_]) != osoba_klic(osoba):
                raise ValueError(f"Ukázka {id_} má ve výsledcích dvě různé odpovědi: {vysledek[id_]} a {osoba}.")
            vysledek[id_] = osoba
    return vysledek


def _ukazky_nepojmenovanych(rep: list[Replika], o: np.ndarray, potvrzene: dict[int, str],
                            ukazane: set[int]) -> list[Ukazka]:
    """Až 3 nejdelší repliky s otiskem každého nepojmenovaného mluvčího Plaudu, který ještě nebyl ukázaný."""
    pocty = Counter(r.plaud for r in rep)
    ukazky: list[Ukazka] = []
    for plaud in nepojmenovani(rep, potvrzene):
        jeho = [r for r in rep if r.plaud == plaud]
        s_otiskem = sorted((r for r in jeho if ma_otisk(o[r.i])), key=lambda r: -(r.konec - r.start))
        if any(r.i in ukazane for r in jeho):
            print(f"Varování: Plaud {plaud} ({pocty[plaud]} replik) nikdo nepojmenoval, ač jeho repliky "
                  "byly ukázané – repliky dostanou nejbližší vzor.")
        elif not s_otiskem:
            print(f"Varování: Plaud {plaud} ({pocty[plaud]} replik) nemá žádnou repliku s otiskem, "
                  "nejde ukázat – repliky dostanou osobu souseda.")
        else:
            print(f"Plaud: {plaud} ({pocty[plaud]} replik) nemá pojmenovaný hlas – ukázky v dalším kole")
            ukazky.extend(Ukazka(i=r.i, plaud=plaud, navrh=NEPOJMENOVANY, podobnost=0.0)
                          for r in s_otiskem[:UKAZEK_NEPOJMENOVANEHO])
    return ukazky


def dalsi_kolo(rep: list[Replika], o: np.ndarray, osoby: list[str], vz: dict[str, np.ndarray],
               potvrzene: dict[int, str], ukazane: set[int], kolo: int
               ) -> tuple[list[Ukazka], list[Ukazka], list[str]]:
    """Ukázky dalšího kola: (nepojmenovaní mluvčí, doplněk pro osoby bez vzoru, osoby bez vzoru).

    Čistá logika kola navíc – nic nezapisuje, jen tiskne varování; `kolo` je číslo dosud hotového kola."""
    nove = _ukazky_nepojmenovanych(rep, o, potvrzene, ukazane)
    chybi = bez_vzoru(osoby, vz)
    doplnek: list[Ukazka] = []
    if chybi and kolo >= 2:
        print(f"Osoby bez vzoru ani po druhém kole: {', '.join(chybi)} – v nahrávce nejspíš nemluví; "
              "pokračuji bez nich.")
    elif chybi:
        doplnek = vyber_doplnku(rep, o, vz, ukazane | set(potvrzene) | {u.i for u in nove})
        if not doplnek:
            print(f"Osoby bez vzoru: {', '.join(chybi)} – doplněk nenašel další hlas, "
                  "v nahrávce nejspíš nemluví; pokračuji bez nich.")
    return nove, doplnek, chybi


def _kolo_navic(slozka: Path, data: dict, rep: list[Replika], o: np.ndarray, vz: dict[str, np.ndarray],
                potvrzene: dict[int, str]) -> int | None:
    """Kolo ukázek pro nepojmenované mluvčí a osoby bez vzoru; vrátí 3, nebo None, když se pokračuje."""
    ukazane = {u["i"] for u in data["ukazky"]}
    nove, doplnek, chybi = dalsi_kolo(rep, o, data["osoby"], vz, potvrzene, ukazane, data["kolo"])
    if not nove and not doplnek:
        return None
    kolo = data["kolo"] + 1
    prvni_id = max((u["id"] for u in data["ukazky"]), default=0) + 1
    index, zaznamy = _stranka_vzoru(slozka, kolo, nove + doplnek, prvni_id, data["osoby"], rep)
    _zapis_json(slozka / UKAZKY, {**data, "kolo": kolo, "ukazky": data["ukazky"] + zaznamy})
    if doplnek:
        print(f"Osoby bez vzoru: {', '.join(chybi)} – otevři vzory-{kolo}")
    print(f"Kolo ukázek {kolo}: {len(zaznamy)} ukázek; otevři vzory-{kolo} ({index})")
    return 3


def banka_osoby(rep: list[Replika], o: np.ndarray, bk: dict[str, np.ndarray]) -> list[str | None]:
    """Odhad banky pro každou repliku – týž `mluvci.prirad` a týž práh neznámého hlasu jako u vzorů;
    replika bez otisku nemá odhad (None)."""
    return [None if p.bez_otisku else p.osoba for p in prirad(rep, o, bk, {})]


def _prirazeni_zaznam(p: Prirazeni, r: Replika) -> dict:
    return {"i": p.i, "start": r.start, "plaud": r.plaud, "osoba": p.osoba, "podobnost": p.podobnost,
            "rozdil": p.rozdil, "bez_otisku": p.bez_otisku, "neznamy": p.neznamy, "potvrzeno": p.potvrzeno}


def cmd_prirad(slozka: Path, vysledky: list[str], banka: str | None) -> int:
    rep, o = _nacti(slozka)
    data = _nacti_json(slozka / UKAZKY)
    osoby = data["osoby"]
    if len(vysledky) < data["kolo"]:
        kolo = len(vysledky) + 1
        raise ValueError(f"chybí výsledek kola {kolo} (vzory-{kolo}) – přidej další --vysledek.")
    mapa = {u["id"]: u["i"] for u in data["ukazky"]}
    for cesta in vysledky:
        over_nahravku_vzoru(slozka, Path(cesta).read_text(encoding="utf-8"))
    odpovedi = _nacti_vysledky(vysledky, set(mapa), osoby)
    potvrzene = {mapa[id_]: osoba for id_, osoba in odpovedi.items() if not je_neosoba(osoba)}

    vz = vzory(o, potvrzene)
    kod = _kolo_navic(slozka, data, rep, o, vz, potvrzene)
    if kod is not None:
        return kod

    prirazeni = prirad(rep, o, vz, potvrzene)
    bk = _banka_osob(banka, slozka, osoby) if data.get("zuzene", False) else _banka(banka, slozka)
    odhad_banky = banka_osoby(rep, o, bk) if banka else None
    zaznamy = []
    for k, (p, r) in enumerate(zip(prirazeni, rep)):
        z = _prirazeni_zaznam(p, r)
        if odhad_banky is not None:
            z["banka_osoba"] = odhad_banky[k]
        zaznamy.append(z)
    _zapis_json(slozka / PRIRAZENI, zaznamy)

    zuzene = data.get("zuzene", False)
    kontrola_stranky = stranka_kontroly_zuzena if zuzene else stranka_kontroly
    riz, vzorek = kontrola_stranky(prirazeni, rep, seed=slozka.name)
    if not vzorek:
        print("Varování: slepý vzorek je prázdný (žádná replika mimo neznámé a nesouhlas s většinou) – "
              "chybovost se z této nahrávky nezměří, deník zapíše „–“.")
    osoba_repliky = {p.i: p.osoba for p in prirazeni}
    polozky = ([(k + 1, rep[i], osoba_repliky[i]) for k, i in enumerate(riz)]
               + [(len(riz) + k + 1, rep[i], None) for k, i in enumerate(vzorek)])
    kontrola = {
        "rizikove": [id_ for id_, _, _ in polozky[: len(riz)]],
        "nezname": [id_ for id_, r, _ in polozky[: len(riz)] if osoba_repliky[r.i] == NEZNAMY_HLAS],
        "vzorek": [id_ for id_, _, _ in polozky[len(riz):]],
        "mapa": {str(id_): r.i for id_, r, _ in polozky},
    }
    if zuzene:
        # nová mapa číslo → replika: staré výřezy by nesly zvuk jiné repliky; `stranka` je pak už nevyřezává
        for stary in (slozka / KONTROLA).glob("k*.mp3"):
            stary.unlink()
        _zapis_json(slozka / KONTROLA / "kontrola.json", kontrola)
        index = _stranka_kontroly(slozka, [])
    else:
        uvod = (f"Prvních {len(riz)} replik má návrh nástroje – potvrď ho, nebo vyber jinou osobu. "
                f"Dalších {len(vzorek)} je bez návrhu: vyber, kdo mluví.")
        index = _stranka(slozka, KONTROLA, "k", TITULEK_KONTROLY, uvod, polozky,
                         _osoby_stranky(osoby, list(vz)), najdi_audio(slozka))
        _zapis_json(slozka / KONTROLA / "kontrola.json", kontrola)
    neznamych = sum(p.neznamy for p in prirazeni)
    print(f"Přiřazeno {len(prirazeni)} replik (neznámý hlas {neznamych}); ke kontrole {len(riz)} rizikových "
          f"+ {len(vzorek)} ve vzorku; stránka: {index}")
    return 0


def otisk_stranky(kontrola: dict, sporne: list[dict]) -> str:
    """Otisk jedné stránky kontroly z mapy číslo ukázky → replika a ze sporných jmen; nese ho titulek
    stránky (první řádek výsledku) i klíč úložiště prohlížeče."""
    mapa = sorted((int(k), v) for k, v in kontrola["mapa"].items())
    obsah = json.dumps({"mapa": mapa, "sporne": sporne}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(obsah.encode("utf-8")).hexdigest()[:DELKA_OTISKU_MAPY]


def _stranka_kontroly(slozka: Path, sporne: list[dict]) -> Path:
    """Jedna stránka postupu skoro sám (`kontrola/index.html`): neznámé hlasy, nejrizikovější repliky, slepý
    vzorek a sporná jména (id za vzorkem, volby jen schválit / zamítnout). Mluvčí z `kontrola.json` z `prirad`;
    jejich výřezy `k<NN>.mp3` se znovu nevyřezávají, výřezy jmen `j<NN>.mp3` vždy. Do `kontrola.json` připíše
    `jmena` ({"<id>": pořadí ve sporných}) a `otisk`."""
    cesta_kontroly = slozka / KONTROLA / "kontrola.json"
    kontrola = _nacti_json(cesta_kontroly)
    zaznamy = _nacti_json(slozka / PRIRAZENI)
    osoby = _osoby_stranky(_nacti_json(slozka / UKAZKY)["osoby"], [z["osoba"] for z in zaznamy])
    rep = nacti_repliky(slozka)
    audio = najdi_audio(slozka)
    cil = slozka / KONTROLA
    mapa = {int(k): v for k, v in kontrola["mapa"].items()}

    def polozka_mluvciho(id_: int, s_navrhem: bool) -> Polozka:
        r = rep[mapa[id_]]
        soubor = f"k{id_:02d}.mp3"
        if not (cil / soubor).exists():
            vyrez_audio(audio, r.start, r.konec, cil / soubor)
        return Polozka(id=id_, nadpis=f"{id_}. [{_cas(r.start)}]", text=r.text,
                       navrh=zaznamy[mapa[id_]]["osoba"] if s_navrhem else None, soubor=soubor)

    prvni_jmeno = max(mapa, default=0) + 1
    jmena: list[Polozka] = []
    for k, n in enumerate(sporne):
        id_, r = prvni_jmeno + k, rep[n["replika"]]
        soubor = f"j{id_:02d}.mp3"
        vyrez_audio(audio, r.start, r.konec, cil / soubor)
        jmena.append(Polozka(id=id_, nadpis=f"{id_}. [{_cas(r.start)}]", text=r.text,
                             navrh=f"{n['puvodni']} → {n['nove']} (důvod: {n['duvod']})", soubor=soubor,
                             volby=tuple(VOLBY_JMEN)))
    nezname = set(kontrola["nezname"])
    skupiny = [
        ("Neznámé hlasy", [polozka_mluvciho(i, True) for i in kontrola["rizikove"] if i in nezname]),
        ("Nejrizikovější repliky", [polozka_mluvciho(i, True) for i in kontrola["rizikove"] if i not in nezname]),
        ("Slepý vzorek – bez návrhu", [polozka_mluvciho(i, False) for i in kontrola["vzorek"]]),
        ("Sporná jména", jmena),
    ]
    otisk = otisk_stranky(kontrola, sporne)
    uvod = ("U neznámých hlasů a nejrizikovějších replik potvrď návrh nástroje, nebo vyber jinou osobu. "
            "Ve slepém vzorku vyber, kdo mluví. U sporných jmen poslechni výřez a vyber schválit, nebo zamítnout – "
            "nevyplněné jméno se nepoužije.")
    index = cil / "index.html"
    lib.atomic_write_text(index, html_skupin(f"{TITULEK_KONTROLY} {otisk}", uvod, skupiny, osoby,
                                             f"{nahravka_meta(slozka)[0]}-{KONTROLA}-{otisk}"))
    _zapis_json(cesta_kontroly, dict(kontrola, jmena={str(p.id): k for k, p in enumerate(jmena)}, otisk=otisk))
    return index


def cmd_stranka(slozka: Path) -> int:
    """Přegeneruje jednu stránku kontroly se spornými jmény z `jmena/trideni.json` (jen postup skoro sám)."""
    if not _nacti_json(slozka / UKAZKY).get("zuzene", False):
        raise ValueError("stranka patří k postupu skoro sám (ukazky --zuzene); u ručního postupu jde oprava "
                         "jmen přes jmena-stranka.")
    cesta = slozka / JMENA / TRIDENI
    if not cesta.exists():
        raise FileNotFoundError(f"Chybí {cesta} – nejdřív jmena-trideni (i s prázdnými návrhy).")
    sporne = _nacti_json(cesta)["sporne"]
    index = _stranka_kontroly(slozka, sporne)
    kontrola = _nacti_json(slozka / KONTROLA / "kontrola.json")
    neznamych = len(kontrola["nezname"])
    print(f"mluvčí {len(kontrola['mapa'])} (neznámé {neznamych}, rizikové {len(kontrola['rizikove']) - neznamych}, "
          f"vzorek {len(kontrola['vzorek'])}), sporná jména {len(sporne)}; stránka: {index}")
    return 0


def _shoda(a: str | None, b: str) -> bool:
    return a is not None and osoba_klic(a) == osoba_klic(b)


@dataclasses.dataclass(frozen=True)
class PoctyJmen:
    """Počty oprav jmen do deníku kvality (postup skoro sám); ruční postup má nuly."""
    navrzeno: int = 0
    proslo_kritikem: int = 0
    schvaleno: int = 0
    vraceno: int = 0
    automaticky: int = 0


@dataclasses.dataclass(frozen=True)
class JmenaStranky:
    """Rozhodnutí o jménech z jedné stránky kontroly: co se použije a v jakém pořadí."""
    otisk: str
    automaticky: list[Navrh]
    schvaleno: list[Navrh]
    pocty: PoctyJmen
    nevyplneno: int


def _radek_deniku(nahravka: str, rep: list[Replika], zaznamy: list[dict], kontrola: dict,
                  odpovedi: dict[int, str], postup: str = POSTUP_RUCNI,
                  jmena: PoctyJmen = PoctyJmen()) -> RadekDeniku:
    mapa = {int(k): v for k, v in kontrola["mapa"].items()}
    hodnocene: list[tuple[dict, str]] = []
    vzorek_chyb = vzorek_celkem = 0
    for id_ in kontrola["vzorek"]:
        odpoved = odpovedi.get(id_)
        if odpoved is None or osoba_klic(odpoved) in _NEHODNOTI:
            continue
        z = zaznamy[mapa[id_]]
        hodnocene.append((z, odpoved))
        vzorek_celkem += 1
        vzorek_chyb += not _shoda(z["osoba"], odpoved)
    potvrzeno = zmeneno = nevyplneno = 0
    for id_ in kontrola["rizikove"]:
        odpoved = odpovedi.get(id_)
        z = zaznamy[mapa[id_]]
        if odpoved is None or osoba_klic(odpoved) == NEVIM:
            nevyplneno += 1
        elif _shoda(z["osoba"], odpoved):
            potvrzeno += 1
        else:
            zmeneno += 1
        if odpoved is not None and osoba_klic(odpoved) not in _NEHODNOTI:
            hodnocene.append((z, odpoved))
    return RadekDeniku(
        datum=datetime.date.today().isoformat(),
        nahravka=nahravka,
        delka_min=max((r.konec for r in rep), default=0.0) / 60,
        replik=len(rep),
        neznamy_hlas=sum(bool(z["neznamy"]) for z in zaznamy),
        vzorek_chyb=vzorek_chyb if vzorek_celkem else None,
        vzorek_celkem=vzorek_celkem or None,
        kontrola_potvrzeno=potvrzeno,
        kontrola_zmeneno=zmeneno,
        kontrola_nevyplneno=nevyplneno,
        vzory_spravne=sum(_shoda(z["osoba"], odp) for z, odp in hodnocene),
        banka_spravne=sum(_shoda(z.get("banka_osoba"), odp) for z, odp in hodnocene),
        zkontrolovano=len(hodnocene),
        jmena_navrzeno=jmena.navrzeno,
        jmena_proslo_kritikem=jmena.proslo_kritikem,
        jmena_schvaleno=jmena.schvaleno,
        jmena_vraceno=jmena.vraceno,
        jmena_automaticky=jmena.automaticky,
        postup=postup,
    )


def _zapis_prepis(slozka: Path, nazev: str, prepis: list[dict]) -> None:
    """`prepis.md` a `prepis.json` z položek {i, start, osoba, znacka, text}."""
    radky = [f"# {nazev}", ""]
    for p in prepis:
        jmeno = f"{p['osoba']} {p['znacka']}" if p["znacka"] else p["osoba"]
        radky.append(f"**[{_cas(p['start'])}] {jmeno}:** {p['text']}")
        radky.append("")
    lib.atomic_write_text(slozka / PREPIS_MD, "\n".join(radky))
    _zapis_json(slozka / PREPIS_JSON, prepis)


def _jmena_ze_stranky(slozka: Path, kontrola: dict, id_mluvci: set[int], text: str) -> tuple[str, JmenaStranky]:
    """Postup skoro sám: ověří, že výsledek patří k aktuální stránce kontroly (otisk z mapy mluvčích a ze
    sporných jmen v dnešním `jmena/trideni.json`), a rozdělí ho na část mluvčích a rozhodnutí o jménech."""
    cesta = slozka / JMENA / TRIDENI
    if not cesta.exists():
        raise FileNotFoundError(f"Chybí {cesta} – spusť jmena-trideni, i s prázdnými návrhy, a pak stranka.")
    pouzito = slozka / JMENA / POUZITO
    if pouzito.exists():
        raise ValueError(f"Opravy jmen už jsou použité ({pouzito}) – druhé použití by opravilo další výskyt.")
    trideni = _nacti_json(cesta)
    sporne = trideni["sporne"]
    otisk = otisk_stranky(kontrola, sporne)
    titulek = f"{TITULEK_KONTROLY} {otisk}:"
    hlavicka = next((r.strip() for r in text.splitlines() if r.strip()), "")
    if hlavicka != titulek:
        raise ValueError(f"Výsledek patří k jiné stránce (první řádek „{hlavicka}“, čekám „{titulek}“) – "
                         f"zkopíruj výsledek z aktuální {slozka / KONTROLA / 'index.html'}; po změně třídění "
                         "nebo přiřazení nejdřív spusť stranka.")
    poradi = {int(k): v for k, v in kontrola["jmena"].items()}
    text_mluvci, text_jmen = rozdel_vysledek(text, id_mluvci, set(poradi))
    odpovedi = nacti_vysledek(text_jmen, set(poradi), VOLBY_JMEN, jen_volby=True)

    def navrh(n: dict) -> Navrh:
        return Navrh(n["replika"], n["puvodni"], n["nove"])

    automaticky = [navrh(n) for n in trideni["automaticky"]]
    schvaleno = [navrh(sporne[poradi[i]]) for i in sorted(poradi) if odpovedi.get(i) == SCHVALIT]
    pocty = PoctyJmen(navrzeno=trideni["navrzeno"], proslo_kritikem=trideni["proslo_kritikem"],
                      schvaleno=len(schvaleno), vraceno=sum(v == ZAMITNOUT for v in odpovedi.values()),
                      automaticky=len(automaticky))
    return text_mluvci, JmenaStranky(otisk, automaticky, schvaleno, pocty, len(poradi) - len(odpovedi))


def cmd_dokonci(slozka: Path, vysledek: str, banka: str, denik: str, slovnik: str | None) -> int:
    rep, o = _nacti(slozka)
    id_nahravky, nazev = nahravka_meta(slozka)
    if ma_radek(Path(denik), nazev):
        raise ValueError(f"Deník {denik} už má řádek pro nahrávku „{nazev}“ – dokončení neopakuji.")
    data = _nacti_json(slozka / UKAZKY)
    zuzene = data.get("zuzene", False)
    if zuzene and slovnik:
        raise ValueError("Nahrávka jde postupem skoro sám – nálezy slovníku jdou přes jmena-trideni; "
                         "dokonci spusť bez --slovnik.")
    zaznamy = _nacti_json(slozka / PRIRAZENI)
    kontrola = _nacti_json(slozka / KONTROLA / "kontrola.json")
    mapa = {int(k): v for k, v in kontrola["mapa"].items()}
    osoby = _osoby_stranky(data["osoby"], [z["osoba"] for z in zaznamy])
    text_vysledku = Path(vysledek).read_text(encoding="utf-8")
    jmena: JmenaStranky | None = None
    if zuzene:
        text_vysledku, jmena = _jmena_ze_stranky(slozka, kontrola, set(mapa), text_vysledku)
    odpovedi = nacti_vysledek(text_vysledku, set(mapa), osoby)

    texty = [r.text for r in rep]
    if jmena is not None:  # automatické první, pak schválené sporné; nepoužitelný návrh = chyba dřív než zápis
        texty = aplikuj_navrhy(texty, jmena.automaticky + jmena.schvaleno)
    navrhy_slovniku: list[dict] = []
    preskoceno = []
    if slovnik:
        # slovník jen hledá: nález jde jako návrh přes jmena-stranka a schválení uživatelem, text se nemění
        zkomoleniny, bezna = nacti_slovnik(Path(slovnik)), bezna_slova(texty)
        preskoceno = preskocene(texty, zkomoleniny, bezna)
        navrhy_slovniku = [{"replika": n.replika, "puvodni": n.puvodni, "nove": n.nove}
                           for n in nahrad_dolozene(texty, zkomoleniny, bezna)[1]]
    for p in preskoceno:
        print(f"„{p.chybne}“ přeskočeno – v nahrávce {p.vyskytu}× malým písmenem, oprav ručně přes `jmena`")

    konecne = [dict(z, nevim=False) for z in zaznamy]
    for id_, odpoved in odpovedi.items():
        if osoba_klic(odpoved) == NEVIM:
            konecne[mapa[id_]]["nevim"] = True
        else:  # osoba i „víc lidí“ / „televize / rádio“ – odpověď uživatele platí jako mluvčí
            konecne[mapa[id_]].update(osoba=odpoved, potvrzeno=True, neznamy=False)

    pridano: Counter[str] = Counter()
    for z, r in zip(konecne, rep):
        if z["potvrzeno"] and pridej_do_banky(Path(banka), z["osoba"], o[r.i], id_nahravky,
                                              r.start, r.konec - r.start, POTVRDIL):
            pridano[z["osoba"]] += 1

    prepis = []
    for z, r, text in zip(konecne, rep, texty):
        nejiste = z["nevim"] or (not z["potvrzeno"] and (z["bez_otisku"] or z["neznamy"]))
        znacka = ZNACKA_NEJISTA if nejiste else ""
        prepis.append({"i": r.i, "start": r.start, "osoba": z["osoba"], "znacka": znacka, "text": text})
    _zapis_prepis(slozka, nazev, prepis)
    if slovnik:
        _zapis_json(slozka / NAVRHY_SLOVNIKU, navrhy_slovniku)
        print(f"{len(navrhy_slovniku)} návrhů ze slovníku v {slozka / NAVRHY_SLOVNIKU} – projdi stránkou jmen")
    _zapis_json(slozka / NAHRADY, {"preskoceno": [dataclasses.asdict(p) for p in preskoceno]})
    if jmena is None:
        zapis_radek(Path(denik), _radek_deniku(nazev, rep, zaznamy, kontrola, odpovedi, POSTUP_RUCNI))
    else:
        zapis_radek(Path(denik), _radek_deniku(nazev, rep, zaznamy, kontrola, odpovedi, POSTUP_SKORO_SAM,
                                               jmena.pocty))
        _zapis_json(slozka / JMENA / POUZITO, {"otisk": jmena.otisk,
                                               "automaticky": _navrhy_zaznam(jmena.automaticky),
                                               "schvaleno": _navrhy_zaznam(jmena.schvaleno)})
        sporna = jmena.pocty.schvaleno + jmena.pocty.vraceno + jmena.nevyplneno
        print(f"Jména: automaticky {jmena.pocty.automaticky}, schváleno {jmena.pocty.schvaleno}, "
              f"zamítnuto {jmena.pocty.vraceno}, nevyplněno {jmena.nevyplneno} z {sporna} sporných "
              f"(každá oprava nese [G]); použito: {slozka / JMENA / POUZITO}")

    do_banky = ", ".join(f"{k} {v}" for k, v in sorted(pridano.items())) or "nic"
    print(f"Přepis: {slozka / PREPIS_MD}; do banky: {do_banky}; přeskočeno ze slovníku {len(preskoceno)} "
          f"({slozka / NAHRADY}); deník: {denik}")
    return 0


def _nacti_navrhy(cesta: Path, pocet_replik: int) -> list[Navrh]:
    data = _nacti_json(cesta)
    if not isinstance(data, list):
        raise ValueError(f"{cesta}: čekám JSON pole {{\"replika\": i, \"puvodni\": \"…\", \"nove\": \"…\"}}.")
    navrhy = []
    for k, x in enumerate(data):
        if (not isinstance(x, dict) or not isinstance(x.get("replika"), int)
                or not isinstance(x.get("puvodni"), str) or not isinstance(x.get("nove"), str)):
            raise ValueError(f"{cesta}: návrh č. {k} nemá tvar {{\"replika\": i, \"puvodni\": \"…\", \"nove\": \"…\"}}.")
        if not 0 <= x["replika"] < pocet_replik:
            raise ValueError(f"{cesta}: návrh č. {k} míří na repliku {x['replika']}, přepis má {pocet_replik} replik.")
        navrhy.append(Navrh(x["replika"], x["puvodni"], x["nove"]))
    return navrhy


def _navrhy_zaznam(navrhy: list[Navrh]) -> list[dict]:
    return [dataclasses.asdict(n) for n in navrhy]


def cmd_jmena_stranka(slozka: Path, cesta_navrhu: Path) -> int:
    """Stránka `jmena/index.html`: u každého návrhu výřez audia repliky, text z `prepis.json` a „návrh: X → Y“;
    volby jen schválit / zamítnout. Začátek a konec výřezu z přepisu Plaudu (`plaud-transaction.json`) přes
    pole `i` repliky v `prepis.json` – `prepis.json` konec repliky nenese."""
    prepis = _nacti_json(slozka / PREPIS_JSON)
    navrhy = _nacti_navrhy(cesta_navrhu, len(prepis))
    if not navrhy:
        raise ValueError(f"{cesta_navrhu}: žádný návrh – stránka by byla prázdná.")
    aplikuj_navrhy([p["text"] for p in prepis], navrhy)  # každý návrh musí jít použít, jinak ValueError
    rep = nacti_repliky(slozka)
    cil = slozka / JMENA
    cil.mkdir(parents=True, exist_ok=True)
    polozky: list[Polozka] = []
    for id_, n in enumerate(navrhy, start=1):
        p = prepis[n.replika]
        if not 0 <= p["i"] < len(rep):
            raise ValueError(f"prepis.json, replika {n.replika}: index Plaudu {p['i']} mimo přepis Plaudu "
                             f"({len(rep)} replik).")
        r = rep[p["i"]]
        soubor = f"j{id_:02d}.mp3"
        vyrez_audio(najdi_audio(slozka), r.start, r.konec, cil / soubor)
        polozky.append(Polozka(id=id_, nadpis=f"{id_}. [{_cas(r.start)}] {p['osoba']}", text=p["text"],
                               navrh=f"{n.puvodni} → {n.nove}", soubor=soubor))
    zaznam = _navrhy_zaznam(navrhy)
    otisk = _otisk_navrhu(zaznam)
    klic = f"{nahravka_meta(slozka)[0]}-{JMENA}-{otisk}"
    uvod = ("Poslechni výřez a rozhodni o opravě jména: schválit, nebo zamítnout. "
            "Nevyplněný návrh se nepoužije.")
    _zapis_json(cil / NAVRHY_STRANKY, zaznam)
    index = cil / "index.html"
    lib.atomic_write_text(index, html_stranky(_titulek_jmen(otisk), uvod, polozky, VOLBY_JMEN, klic,
                                              jen_volby=True))
    print(f"Návrhů: {len(polozky)}; stránka: {index}")
    return 0


def _otisk_navrhu(zaznam: list[dict]) -> str:
    return hashlib.sha1(json.dumps(zaznam, ensure_ascii=False).encode("utf-8")).hexdigest()[:DELKA_OTISKU_MAPY]


def _titulek_jmen(otisk: str) -> str:
    """Titulek stránky jmen s otiskem návrhů – jde i do prvního řádku zkopírovaného výsledku."""
    return f"{TITULEK_JMEN} {otisk}"


def _schvalene(slozka: Path, navrhy: list[Navrh], text: str, otisk: str) -> list[Navrh]:
    """Jen návrhy, které uživatel na stránce `jmena` označil „schválit“; výsledek musí patřit k téže stránce."""
    hlavicka = next((r.strip() for r in text.splitlines() if r.strip()), "")
    if hlavicka != f"{_titulek_jmen(otisk)}:":
        raise ValueError(f"Výsledek patří k jiné stránce (první řádek „{hlavicka}“, čekám "
                         f"„{_titulek_jmen(otisk)}:“) – zkopíruj výsledek z aktuální {slozka / JMENA / 'index.html'}.")
    odpovedi = nacti_vysledek(text, set(range(1, len(navrhy) + 1)), VOLBY_JMEN, jen_volby=True)
    pocty = Counter(odpovedi.values())
    print(f"Schváleno {pocty[SCHVALIT]}, zamítnuto {pocty[ZAMITNOUT]}, "
          f"nevyplněno {len(navrhy) - len(odpovedi)} z {len(navrhy)}.")
    return [n for id_, n in enumerate(navrhy, start=1) if odpovedi.get(id_) == SCHVALIT]


def cmd_jmena(slozka: Path, cesta_navrhu: Path, vysledek: Path | None) -> int:
    """Použije jen uživatelem schválené návrhy z výsledku stránky `jmena-stranka`; každý výsledek jen jednou."""
    pouzito = slozka / JMENA / POUZITO
    if pouzito.exists() and "automaticky" in _nacti_json(pouzito):
        raise ValueError(f"{pouzito}: nahrávka šla postupem skoro sám – opravy jmen jen přes stránku kontroly.")
    if vysledek is None:
        raise ValueError("Schválení chybí – otevři jmena-stranka a výsledek předej přes --vysledek.")
    prepis = _nacti_json(slozka / PREPIS_JSON)
    navrhy = _nacti_navrhy(cesta_navrhu, len(prepis))
    zaznam = _navrhy_zaznam(navrhy)
    if _nacti_json(slozka / JMENA / NAVRHY_STRANKY) != zaznam:
        raise ValueError(f"Návrhy se liší od těch, ze kterých vznikla stránka {slozka / JMENA} – "
                         "spusť jmena-stranka znovu a rozhodni na nové stránce.")
    otisk = _otisk_navrhu(zaznam)
    if pouzito.exists() and json.loads(pouzito.read_text(encoding="utf-8")).get("otisk") == otisk:
        raise ValueError(f"Výsledek stránky {otisk} už byl použit ({pouzito}) – druhé použití by opravilo "
                         "další výskyt. Pro nové návrhy spusť jmena-stranka.")
    schvalene = _schvalene(slozka, navrhy, vysledek.read_text(encoding="utf-8"), otisk)
    texty = aplikuj_navrhy([p["text"] for p in prepis], schvalene)
    _zapis_prepis(slozka, nahravka_meta(slozka)[1], [dict(p, text=t) for p, t in zip(prepis, texty)])
    _zapis_json(pouzito, {"otisk": otisk, "schvaleno": _navrhy_zaznam(schvalene)})
    print(f"Schválených oprav jmen: {len(schvalene)}; přepis: {slozka / PREPIS_MD}")
    return 0


def nacti_zlato(cesta: Path) -> dict[int, str]:
    """Index repliky → osoba ze zlatého vzorku; `null` (uživatel nerozhodl) se vynechá."""
    data = json.loads(Path(cesta).read_text(encoding="utf-8"))
    return {int(x["i"]): x["zlato"] for x in data["repliky"] if x["zlato"] is not None}


def potvrzene_ze_zlata(rep: list[Replika], o: np.ndarray, zlato: dict[int, str]) -> dict[int, str]:
    """Vzory = 2 nejdelší repliky s otiskem každé osoby zlatého vzorku."""
    potvrzene: dict[int, str] = {}
    for osoba in sorted(set(zlato.values())):
        kandidati = [r for r in rep if zlato.get(r.i) == osoba and ma_otisk(o[r.i])]
        for r in sorted(kandidati, key=lambda r: -(r.konec - r.start))[:VZORU_ZE_ZLATA]:
            potvrzene[r.i] = osoba
    return potvrzene


def cmd_banka_ze_zlata(slozka: Path, cesta_zlata: Path, banka: str) -> int:
    rep, o = _nacti(slozka)
    zlato = nacti_zlato(cesta_zlata)
    id_nahravky = nahravka_meta(slozka)[0]
    potvrzene = potvrzene_ze_zlata(rep, o, zlato)
    prirazeni = prirad(rep, o, vzory(o, potvrzene), potvrzene, prah_neznamy=None)
    pridano: Counter[str] = Counter()
    for p, r in zip(prirazeni, rep):
        osoba = zlato.get(r.i)
        if (osoba is None or not _shoda(p.osoba, osoba) or p.rozdil < MIN_ROZDIL_ZLATO
                or not ma_otisk(o[r.i])):
            continue
        if pridej_do_banky(Path(banka), osoba, o[r.i], id_nahravky, r.start, r.konec - r.start,
                           POTVRDIL_ZLATO):
            pridano[osoba] += 1
    for osoba in sorted(set(zlato.values())):
        print(f"{osoba}: {pridano[osoba]} otisků")
    print(f"Banka: {banka}")
    return 0


def _nacti_pasaze(cesta: Path, pocet_replik: int) -> list[dict]:
    data = _nacti_json(cesta)
    if not isinstance(data, list):
        raise ValueError(f"{cesta}: čekám JSON pole {{\"replika\": i, \"text\": \"…\"}}.")
    for k, x in enumerate(data):
        if (not isinstance(x, dict) or not isinstance(x.get("replika"), int)
                or not isinstance(x.get("text"), str)):
            raise ValueError(f"{cesta}: pasáž č. {k} nemá tvar {{\"replika\": i, \"text\": \"…\"}}.")
        if not 0 <= x["replika"] < pocet_replik:
            raise ValueError(f"{cesta}: pasáž č. {k} míří na repliku {x['replika']}, přepis má "
                             f"{pocet_replik} replik.")
    return data


def cmd_vynech(slozka: Path, cesta_pasazi: Path) -> int:
    """Nahradí zadané pasáže `[vynecháno]` v `plaud-transaction.json`, `prepis.json`/`prepis.md` a ve všech
    stránkách `*.html` v podsložkách; vynechané pasáže s časy repliky zapíše do `vynechano.json` (audit)."""
    transakce = json.loads((slozka / TRANSAKCE).read_text(encoding="utf-8"))
    pasaze = _nacti_pasaze(cesta_pasazi, len(transakce))
    audit_cesta = slozka / VYNECHANO
    audit = json.loads(audit_cesta.read_text(encoding="utf-8")) if audit_cesta.exists() else []
    hotove = {(x["replika"], x["text"]) for x in audit}
    prepis_cesta = slozka / PREPIS_JSON
    prepis = json.loads(prepis_cesta.read_text(encoding="utf-8")) if prepis_cesta.exists() else None
    prepis_podle_i = {p["i"]: k for k, p in enumerate(prepis)} if prepis is not None else {}

    nove = []
    for x in pasaze:
        if (x["replika"], x["text"]) in hotove:
            print(f"Replika {x['replika']}: „{x['text']}“ už vynecháno – přeskakuji.")
        else:
            nove.append(x)
    texty = [t["content"] for t in transakce]
    texty_prepisu = {k: p["text"] for k, p in enumerate(prepis)} if prepis is not None else {}
    for x in nove:  # nejdřív všechno ověřit, zapisuje se až potom
        i = x["replika"]
        texty[i] = vynech_v_textu(texty[i], x["text"])
        k = prepis_podle_i.get(i)
        if k is not None:
            texty_prepisu[k] = vynech_v_textu(texty_prepisu[k], x["text"])
    if not nove:
        print("Nic nového k vynechání.")
        return 0
    zmenene = sorted({x["replika"] for x in nove})  # stránky ukazují jen celý původní text repliky
    stranky = {}
    nahrazeno: Counter[int] = Counter()
    soubory = [c for c in sorted(slozka.rglob("*.html")) if c.parent != slozka]
    obsahy = {c: c.read_text(encoding="utf-8") for c in soubory}
    for cesta, puvodni in obsahy.items():
        upraveno = puvodni
        for i in zmenene:
            upraveno, pocet = vynech_v_html(upraveno, transakce[i]["content"], texty[i])
            nahrazeno[i] += pocet
        if upraveno != puvodni:
            stranky[cesta] = upraveno
    for i in zmenene:
        if nahrazeno[i]:
            continue
        for cesta, puvodni in obsahy.items():
            if any(obsahuje_odstavec_s(puvodni, x["text"]) for x in nove if x["replika"] == i):
                print(f"Varování: replika {i} je na stránce {cesta} v jiném znění – nenahrazeno, zkontroluj.")

    for t, text in zip(transakce, texty):
        t["content"] = text
    _zapis_json(slozka / TRANSAKCE, transakce)
    if prepis is not None:
        _zapis_prepis(slozka, nahravka_meta(slozka)[1],
                      [dict(p, text=texty_prepisu[k]) for k, p in enumerate(prepis)])
    for cesta, obsah in stranky.items():
        lib.atomic_write_text(cesta, obsah)
    cas = datetime.datetime.now().isoformat(timespec="seconds")
    _zapis_json(audit_cesta, audit + [{"replika": x["replika"], "text": x["text"],
                                       "start": transakce[x["replika"]]["start_time"] / 1000,
                                       "konec": transakce[x["replika"]]["end_time"] / 1000,
                                       "datum": cas} for x in nove])
    print(f"Vynecháno pasáží: {len(nove)}; upravených stránek: {len(stranky)}; audit: {audit_cesta}")
    return 0


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _texty_transakci(cesty: list[str]) -> list[str]:
    texty: list[str] = []
    for cesta in cesty:
        data = _nacti_json(Path(cesta))
        if not isinstance(data, list) or any(not isinstance(t, dict) or not isinstance(t.get("content"), str)
                                             for t in data):
            raise ValueError(f"{cesta}: čekám plaud-transaction.json (JSON pole replik s polem content).")
        texty += [t["content"] for t in data]
    return texty


def _nalezy_slovniku(texty: list[str], zkomoleniny: list[Zkomolenina], bezna: set[str]) -> list[dict]:
    """Doložené zkomoleniny v textech i položky přeskočené kvůli běžnému slovu – každý výskyt jako návrh."""
    nalezy = [{"replika": n.replika, "puvodni": n.puvodni, "nove": n.nove, "zdroj": ZDROJ_SLOVNIK}
              for n in nahrad_dolozene(texty, zkomoleniny, bezna)[1]]
    for p in preskocene(texty, zkomoleniny, bezna):
        vzor = re.compile(r"\b" + re.escape(p.chybne) + r"\b")
        nalezy += [{"replika": i, "puvodni": shoda[0], "nove": p.spravne, "zdroj": ZDROJ_SLOVNIK}
                   for i, text in enumerate(texty) for shoda in vzor.finditer(text)]
    return nalezy


def _slova_whisperu(slozka: Path, i: int, cesta_navrhu: Path) -> list[dict]:
    cesta = slozka / WHISPER_JMENA / f"{i}.json"
    if not cesta.exists():
        raise FileNotFoundError(f"Chybí {cesta} – spusť whisper_jmena.py {slozka} --navrhy {cesta_navrhu}.")
    return json.loads(cesta.read_text(encoding="utf-8"))["slova"]


def cmd_jmena_trideni(slozka: Path, cesta_navrhu: Path, slovnik: Path, prepisy: list[str], jmena: list[str],
                      jen_vypis: bool, nikdy: frozenset[str] = frozenset()) -> int:
    """Roztřídí návrhy jmen na automatické, sporné a vyřazené (`jmena/trideni.json`); text nemění.
    `nikdy` = jména, která se nikdy neopravují automaticky."""
    rep = nacti_repliky(slozka)
    texty = [_nfc(r.text) for r in rep]
    zkomoleniny = nacti_slovnik(slovnik)
    bezna = bezna_slova(_texty_transakci(prepisy))
    navrhy: list[dict] = []
    if not (jen_vypis and not cesta_navrhu.exists()):
        _nacti_navrhy(cesta_navrhu, len(rep))  # tvar a rozsah replik, jinak ValueError
        navrhy = _nacti_json(cesta_navrhu)
    v_navrzich = {(n["replika"], _nfc(n["puvodni"])) for n in navrhy}
    nalezy = [x for x in _nalezy_slovniku(texty, zkomoleniny, bezna) if (x["replika"], x["puvodni"]) not in v_navrzich]
    if jen_vypis:
        print(json.dumps(nalezy, ensure_ascii=False, indent=1))
        return 0
    if nalezy:  # nález slovníku bez posudku kritika nesmí do třídění projít sám
        raise ValueError(f"{len(nalezy)} nálezů slovníku není v {cesta_navrhu} – spusť jmena-trideni … "
                         "--jen-vypis-slovniku, přidej výstup do návrhů a nech je posoudit kritikem.")

    cesty_jmen = [Path(c) for c in jmena]
    polozky, skutecna = polozky_slovniku(cesty_jmen), nacti_jmena(cesty_jmen)
    dolozene = {(z.chybne, z.spravne) for z in zkomoleniny if z.automaticky}
    whisper = {i: _slova_whisperu(slozka, i, cesta_navrhu) for i in sorted({n["replika"] for n in navrhy})}
    automaticky: list[dict] = []
    sporne: list[dict] = []
    vyrazene: list[dict] = []
    for n in navrhy:  # po jednom: „slyšel“ závisí na novém jméně, ne jen na replice
        r = rep[n["replika"]]
        od, do = r.start - OKNO_WHISPERU, r.konec + OKNO_WHISPERU
        slova = [s for s in whisper[n["replika"]] if od <= s["start"] <= do]
        okno = [t for x, t in zip(rep, texty) if x.start <= do and x.konec >= od]
        a, s, v = roztrid([n], polozky, bezna, skutecna, dolozene,
                          {n["replika"]: slysel_vic(slova, okno, n["nove"])}, nikdy)
        automaticky += a
        sporne += s
        vyrazene += v
    aplikuj_navrhy(texty, [Navrh(n["replika"], n["puvodni"], n["nove"]) for n in automaticky + sporne])

    _zapis_json(slozka / JMENA / TRIDENI, {
        "navrzeno": len(navrhy), "proslo_kritikem": sum(n["kritik"] == PONECHAT for n in navrhy),
        "automaticky": automaticky, "sporne": sporne, "vyrazene": vyrazene})
    print(f"automaticky {len(automaticky)}, na stránku {len(sporne)}, vyřazeno {len(vyrazene)}; "
          f"třídění: {slozka / JMENA / TRIDENI}")
    return 0


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="plaud_mluvci.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="prikaz", required=True)
    u = sub.add_parser("ukazky")
    u.add_argument("slozka")
    u.add_argument("--osoby")
    u.add_argument("--banka")
    u.add_argument("--zuzene", action="store_true")
    pr = sub.add_parser("prirad")
    pr.add_argument("slozka")
    pr.add_argument("--vysledek", action="append", required=True)
    pr.add_argument("--banka")
    d = sub.add_parser("dokonci")
    d.add_argument("slozka")
    d.add_argument("--vysledek", required=True)
    d.add_argument("--banka", required=True)
    d.add_argument("--denik", required=True)
    d.add_argument("--slovnik")
    j = sub.add_parser("jmena")
    j.add_argument("slozka")
    j.add_argument("--navrhy", required=True)
    j.add_argument("--vysledek")
    js = sub.add_parser("jmena-stranka")
    js.add_argument("slozka")
    js.add_argument("--navrhy", required=True)
    v = sub.add_parser("vynech")
    v.add_argument("slozka")
    v.add_argument("--pasaze", required=True)
    z = sub.add_parser("banka-ze-zlata")
    z.add_argument("slozka")
    z.add_argument("zlato")
    z.add_argument("--banka", required=True)
    jt = sub.add_parser("jmena-trideni")
    jt.add_argument("slozka")
    jt.add_argument("--navrhy", required=True)
    jt.add_argument("--slovnik", required=True)
    jt.add_argument("--prepisy", nargs="+", required=True)
    jt.add_argument("--jen-vypis-slovniku", action="store_true")
    jt.add_argument("--jmena", nargs="+", required=True)
    jt.add_argument("--nikdy-automaticky")
    st = sub.add_parser("stranka")
    st.add_argument("slozka")
    return p


def _over_cesty(a: argparse.Namespace) -> None:
    """Prázdná cesta by tiše znamenala aktuální složku – odmítnout; banka musí být existující složka."""
    for nazev in ("banka", "denik", "slovnik", "vysledek", "navrhy", "pasaze", "prepisy", "jmena"):
        hodnota = getattr(a, nazev, None)
        hodnoty = hodnota if isinstance(hodnota, list) else [] if hodnota is None else [hodnota]
        if any(not h.strip() for h in hodnoty):
            raise ValueError(f"--{nazev} je prázdné – zadej cestu.")
    nikdy = getattr(a, "nikdy_automaticky", None)
    if nikdy is not None and not nikdy.strip():
        raise ValueError("--nikdy-automaticky je prázdné – zadej cestu k souboru, nebo přepínač vynech.")
    banka = getattr(a, "banka", None)
    if banka is not None and not Path(banka).is_dir():
        raise ValueError(f"Složka banky {banka} neexistuje – založ složku banky: mkdir -p {banka}")


def main(argv: list[str]) -> int:
    a = _parser().parse_args(argv[1:])
    slozka = Path(a.slozka)
    try:
        _over_cesty(a)
        if a.prikaz == "ukazky":
            osoby = None if a.osoby is None else [x.strip() for x in a.osoby.split(",") if x.strip()]
            return cmd_ukazky(slozka, osoby, a.banka, a.zuzene)
        if a.prikaz == "prirad":
            return cmd_prirad(slozka, a.vysledek, a.banka)
        if a.prikaz == "dokonci":
            return cmd_dokonci(slozka, a.vysledek, a.banka, a.denik, a.slovnik)
        if a.prikaz == "jmena":
            return cmd_jmena(slozka, Path(a.navrhy), Path(a.vysledek) if a.vysledek is not None else None)
        if a.prikaz == "jmena-stranka":
            return cmd_jmena_stranka(slozka, Path(a.navrhy))
        if a.prikaz == "vynech":
            return cmd_vynech(slozka, Path(a.pasaze))
        if a.prikaz == "jmena-trideni":
            nikdy = nacti_nikdy_automaticky(Path(a.nikdy_automaticky) if a.nikdy_automaticky is not None else None)
            return cmd_jmena_trideni(slozka, Path(a.navrhy), Path(a.slovnik), a.prepisy, a.jmena,
                                     a.jen_vypis_slovniku, nikdy)
        if a.prikaz == "stranka":
            return cmd_stranka(slozka)
        return cmd_banka_ze_zlata(slozka, Path(a.zlato), a.banka)
    except (ValueError, FileNotFoundError) as e:
        print(f"Chyba: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

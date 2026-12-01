"""Třídění návrhů oprav jmen: automaticky jen při shodě slovníčku jmen, kritika a Whisperu.

Návrh `{"replika", "puvodni", "nove", "kritik": "PONECHAT"|"VYŘADIT", …}` jde automaticky, jen když
(1) nové jméno je položka slovníčku jmen začínající velkým písmenem, žádné jeho slovo nemá kmen jména ze
seznamu jmen, která se nikdy neopravují automaticky (parametr `nikdy`, soubor přes `nacti_nikdy_automaticky`),
a není běžné slovo,
(2) původní slovo není běžné slovo, skutečné jméno ani tvar skutečného jména (u opravy lišící se jen
diakritikou a délkami se tvar nehlídá a nové jméno samo se za skutečné jméno nepočítá),
(3) kritik ho ponechal a
(4) Whisper nové jméno slyšel víckrát, než kolikrát už stojí v okolním textu Plaudu, nebo je dvojice
doložená ve slovníčku zkomolenin. Ostatní s „PONECHAT“ jdou na stránku k uživateli, s „VYŘADIT“ se vyřadí.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

OKNO_WHISPERU = 2.0
PONECHAT = "PONECHAT"
VYRADIT = "VYŘADIT"
DELKA_KMENE = 5
MIN_DELKA_JMENA = 4

_JEN_KE_SCHVALENI = "Jen ke schválení"
_ODDILY_OSOB = ("Přezdívky", "Žijící", "Předci")
_SOUBOR_PREZDIVEK = "prezdivky.md"
_POMLCKA = " – "
_ZAVORKA_S_CESTOU = re.compile(r"\s*\([^()]*\.md\)")
_MARKDOWN = re.compile(r"[*_`]")
_SLOVO = re.compile(r"[^\W\d_]+")


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def normuj_slovo(s: str) -> str:
    """Malá písmena, bez diakritiky, bez interpunkce a mezer na krajích."""
    bez = "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))
    zacatek, konec = 0, len(bez)
    while zacatek < konec and not bez[zacatek].isalnum():
        zacatek += 1
    while konec > zacatek and not bez[konec - 1].isalnum():
        konec -= 1
    return bez[zacatek:konec]


def _normovana(text: str) -> list[str]:
    return [n for n in (normuj_slovo(s) for s in text.split()) if n]


def nacti_nikdy_automaticky(cesta: Path | None) -> frozenset[str]:
    """Jména, která se nikdy neopravují automaticky: jedno na řádek, prázdné řádky a `#` se přeskočí, po NFC.

    `None` = žádný seznam (prázdná množina); neexistující soubor je chyba."""
    if cesta is None:
        return frozenset()
    if not Path(cesta).is_file():
        raise FileNotFoundError(f"Seznam jmen, která se nikdy neopravují automaticky, neexistuje: {cesta}")
    radky = (r.strip() for r in _nfc(Path(cesta).read_text(encoding="utf-8")).splitlines())
    return frozenset(r for r in radky if r and not r.startswith("#"))


def polozky_slovniku(cesty: list[Path]) -> set[str]:
    """Položky seznamů (`- …`) ze slovníčků jmen mimo oddíl „Jen ke schválení“ (viz modul), po NFC."""
    polozky: set[str] = set()
    for cesta in cesty:
        osoby = Path(cesta).name == _SOUBOR_PREZDIVEK
        schvaleni = False
        for radek in _nfc(Path(cesta).read_text(encoding="utf-8")).splitlines():
            radek = radek.strip()
            if radek.startswith("#"):
                nadpis = radek.lstrip("#").strip()
                schvaleni = nadpis.startswith(_JEN_KE_SCHVALENI)
                osoby = Path(cesta).name == _SOUBOR_PREZDIVEK or nadpis.startswith(_ODDILY_OSOB)
                continue
            if schvaleni or not radek.startswith("- "):
                continue
            obsah = _MARKDOWN.sub("", _ZAVORKA_S_CESTOU.sub("", radek[2:])).strip()
            pred, _, za = obsah.partition(_POMLCKA)
            pred, za = pred.strip(), za.strip()
            polozky.add(pred)
            if za:  # přezdívky: každé jméno před pomlčkou a celé jméno za ní
                polozky.update(j.strip() for j in pred.split(",") if j.strip())
                polozky.add(za)
            if osoby:
                polozky.update(s for s in _SLOVO.findall(obsah) if s[0].isupper())
    polozky.discard("")
    return polozky


def ma_kmen_jmena(slovo: str, skutecna: set[str]) -> bool:
    """Začíná slovo kmenem (prvních nejvýš 5 znaků) některého skutečného jména o délce aspoň 4?"""
    normovane = normuj_slovo(slovo)
    for jmeno in skutecna:
        n = normuj_slovo(jmeno)
        if len(n) >= MIN_DELKA_JMENA and normovane.startswith(n[:min(DELKA_KMENE, len(n))]):
            return True
    return False


def _pocet_vyskytu(slova: list[str], hledane: list[str]) -> int:
    if not hledane:
        return 0
    return sum(1 for k in range(len(slova) - len(hledane) + 1) if slova[k:k + len(hledane)] == hledane)


def slysel_vic(slova: list[dict], texty_okna: list[str], nove: str) -> bool:
    """Slyšel Whisper `nove` (souvislou posloupnost slov, shoda přes `normuj_slovo`) víckrát, než kolikrát
    už stojí v textech Plaudu replik zasahujících do okna? `slova` = slova Whisperu v okně repliky."""
    hledane = _normovana(nove)
    slysena = [n for n in (normuj_slovo(s["slovo"]) for s in slova) if n]
    v_textu = sum(_pocet_vyskytu(_normovana(t), hledane) for t in texty_okna)
    return _pocet_vyskytu(slysena, hledane) > v_textu


def _prvni_nesplnena(n: dict, polozky: set[str], bezna: set[str], skutecna: set[str],
                     dolozene: set[tuple[str, str]], slyseno: dict[int, bool],
                     nikdy: frozenset[str] = frozenset()) -> str | None:
    puvodni, nove = _nfc(n["puvodni"]), _nfc(n["nove"])
    nikdy_normovana = {normuj_slovo(j) for j in nikdy}
    if nove not in polozky:
        return f"(1) „{nove}“ není položka slovníčku jmen"
    if nove[:1].islower():
        return f"(1) „{nove}“ je přezdívka malým písmenem"
    for s in _SLOVO.findall(nove):
        if normuj_slovo(s) in nikdy_normovana or ma_kmen_jmena(s, set(nikdy)):
            return f"(1) „{s}“ je na seznamu jmen, která se nikdy neopravují automaticky"
        if s.lower() in bezna:
            return f"(1) nové „{s}“ je běžné slovo"
    # oprava jen v diakritice a délkách („Dvorak“ → „Dvořák“) není záměna jmen: kmen se nehlídá
    # a za skutečné jméno se nepočítá samo nové jméno
    nove_normovane = [normuj_slovo(s) for s in _SLOVO.findall(nove)]
    jen_diakritika = [normuj_slovo(s) for s in _SLOVO.findall(puvodni)] == nove_normovane
    skutecna_male = {_nfc(j).lower() for j in skutecna
                     if not (jen_diakritika and normuj_slovo(j) in nove_normovane)}
    for s in _SLOVO.findall(puvodni):
        if s.lower() in bezna:
            return f"(2) původní „{s}“ je běžné slovo"
        if s.lower() in skutecna_male:
            return f"(2) původní „{s}“ je skutečné jméno"
        if not jen_diakritika and ma_kmen_jmena(s, skutecna):
            return f"(2) původní „{s}“ je tvar skutečného jména"
    if n["kritik"] != PONECHAT:
        return "(3) kritik návrh vyřadil"
    if not slyseno.get(n["replika"], False) and (puvodni, nove) not in dolozene:
        return "(4) Whisper jméno neslyšel víckrát, než stojí v okolním textu, a dvojice není doložená ve slovníčku"
    return None


def roztrid(navrhy: list[dict], polozky: set[str], bezna: set[str], skutecna: set[str],
            dolozene: set[tuple[str, str]], slyseno: dict[int, bool],
            nikdy: frozenset[str] = frozenset()) -> tuple[list[dict], list[dict], list[dict]]:
    """(automaticky, sporne, vyrazene); každý záznam = návrh + `duvod`. `nikdy` = jména, která se nikdy
    neopravují automaticky (`nacti_nikdy_automaticky`)."""
    polozky = {_nfc(p) for p in polozky}
    bezna = {_nfc(s) for s in bezna}
    dolozene = {(_nfc(a), _nfc(b)) for a, b in dolozene}
    automaticky: list[dict] = []
    sporne: list[dict] = []
    vyrazene: list[dict] = []
    for n in navrhy:
        if n.get("kritik") not in (PONECHAT, VYRADIT):
            raise ValueError(f"Návrh (replika {n.get('replika')}, „{n.get('puvodni')}“ → „{n.get('nove')}“) "
                             f"nemá verdikt kritika {PONECHAT} ani {VYRADIT} (pole kritik: {n.get('kritik')!r}).")
        duvod = _prvni_nesplnena(n, polozky, bezna, skutecna, dolozene, slyseno, nikdy)
        if duvod is None:
            automaticky.append(dict(n, duvod="slovníček jmen, kritik i Whisper nebo doložená zkomolenina souhlasí"))
        elif n["kritik"] == PONECHAT:
            sporne.append(dict(n, duvod=duvod))
        else:
            vyrazene.append(dict(n, duvod="kritik návrh vyřadil"))
    return automaticky, sporne, vyrazene

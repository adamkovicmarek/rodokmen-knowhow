"""Vynechání pasáže z textu repliky: pasáž se nahradí značkou `[vynecháno]` v textu i v HTML stránkách."""
from __future__ import annotations

import html
import re
import unicodedata

ZNACKA = "[vynecháno]"
_ODSTAVEC_TEXTU = re.compile(r'(<p class="tx">„)(.*?)(“</p>)', re.DOTALL)


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def vynech_v_textu(text: str, pasaz: str) -> str:
    """Nahradí pasáž značkou; pasáž musí být v textu právě jednou (po NFC), jinak ValueError."""
    t, p = _nfc(text), _nfc(pasaz)
    if not p:
        raise ValueError("Pasáž k vynechání je prázdná.")
    pocet = t.count(p)
    if pocet != 1:
        raise ValueError(f"Pasáž „{p}“ je v replice {pocet}× (čekám právě 1×); text repliky: „{t}“")
    return t.replace(p, ZNACKA)


def vynech_v_html(stranka: str, puvodni: str, novy: str) -> tuple[str, int]:
    """Nahradí jen odstavce `<p class="tx">„…“</p>`, jejichž obsah se po NFC rovná escapovanému `puvodni`
    (celý původní text repliky), escapovaným `novy`; vrátí stránku a počet nahrazených odstavců.
    Značky, atributy a skript stránky zůstanou; odstavec jiné repliky s toutéž pasáží se nemění."""
    hledane = html.escape(_nfc(puvodni), quote=True)
    nahrada = html.escape(_nfc(novy), quote=True)
    pocet = 0

    def _nahrad(m: re.Match) -> str:
        nonlocal pocet
        if _nfc(m.group(2)) != hledane:
            return m.group(0)
        pocet += 1
        return m.group(1) + nahrada + m.group(3)

    return _ODSTAVEC_TEXTU.sub(_nahrad, stranka), pocet


def obsahuje_odstavec_s(stranka: str, pasaz: str) -> bool:
    """Má stránka odstavec `tx`, v jehož textu (po NFC) je pasáž?"""
    hledane = html.escape(_nfc(pasaz), quote=True)
    return any(hledane in _nfc(m.group(2)) for m in _ODSTAVEC_TEXTU.finditer(stranka))

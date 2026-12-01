"""Hlasová banka: otisky hlasů potvrzené uživatelem, aby se hlasy časem poznávaly samy."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import lib
from mluvci import MIN_DELKA_BANKA, je_neosoba, ma_otisk, normuj, osoba_klic

ZAOKROUHLENI = 6


def _nacti_soubor(cesta: Path) -> dict:
    try:
        data = json.loads(cesta.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"Soubor banky {cesta} nejde přečíst jako JSON: {e}") from e
    if not isinstance(data, dict) or "osoba" not in data or not isinstance(data.get("otisky"), list):
        raise ValueError(f"Soubor banky {cesta} nemá tvar {{osoba, otisky}}")
    for i, o in enumerate(data["otisky"]):
        chybi = [k for k in ("nahravka", "start", "o") if not isinstance(o, dict) or k not in o]
        if chybi:
            raise ValueError(f"Soubor banky {cesta}: otisk č. {i} nemá klíč {', '.join(chybi)}")
    return data


def pridej_do_banky(
    slozka: Path,
    osoba: str,
    otisk: np.ndarray,
    nahravka: str,
    start: float,
    delka: float,
    potvrdil: str,
) -> bool:
    klic = osoba_klic(osoba)
    if not klic or je_neosoba(osoba):
        return False
    if delka < MIN_DELKA_BANKA:
        return False
    vektor = np.asarray(otisk, dtype=float)
    if not ma_otisk(vektor) or not np.linalg.norm(vektor) > 0:
        return False
    start, delka = float(start), float(delka)
    cesta = Path(slozka) / f"{klic}.json"
    if cesta.exists():
        data = _nacti_soubor(cesta)
    else:
        data = {"osoba": osoba.strip(), "otisky": []}
    if data["otisky"] and len(data["otisky"][0]["o"]) != vektor.size:
        raise ValueError(
            f"Otisk osoby {data['osoba']} má rozměr {vektor.size}, "
            f"ale banka {cesta} má rozměr {len(data['otisky'][0]['o'])}"
        )
    if any(o["nahravka"] == nahravka and o["start"] == start for o in data["otisky"]):
        return False
    data["otisky"].append(
        {
            "nahravka": nahravka,
            "start": start,
            "delka": delka,
            "potvrdil": potvrdil,
            "o": [round(float(x), ZAOKROUHLENI) for x in vektor],
        }
    )
    lib.atomic_write_text(cesta, json.dumps(data, ensure_ascii=False, indent=1))
    return True


def nacti_banku(slozka: Path, bez_nahravky: str | None = None) -> dict[str, np.ndarray]:
    slozka = Path(slozka)
    if not slozka.is_dir():
        return {}
    banka: dict[str, np.ndarray] = {}
    for cesta in sorted(slozka.glob("*.json")):
        data = _nacti_soubor(cesta)
        vektory = [
            normuj(np.array(o["o"], dtype=float),
                   f"Soubor banky {cesta}: otisk z nahrávky {o['nahravka']} ({o['start']} s) má nulovou délku.")
            for o in data["otisky"]
            if bez_nahravky is None or o["nahravka"] != bez_nahravky
        ]
        if vektory:
            banka[data["osoba"]] = normuj(
                np.mean(vektory, axis=0),
                f"Vzor osoby „{data['osoba']}“ z banky {cesta} má nulovou délku (otisky se navzájem vyruší).")
    return banka

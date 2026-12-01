"""Nahrávka z telefonu bez Plaudu: slova s časy + úseky mluvčích → složka nahrávky ve formátu Plaudu.

Slovo `{"slovo", "start", "konec"}` (sekundy od začátku nahrávky) patří úseku mluvčího, se kterým se časově
překrývá nejvíc; bez překryvu nejbližšímu úseku; bez úseků mají všechna slova mluvčího „Speaker 1“.
Nová replika začíná při změně mluvčího, při mezeře mezi slovy nad `max_pauza`, a když replika trvá aspoň
`max_delka` a předchozí slovo končí tečkou, otazníkem nebo vykřičníkem (natvrdo při dvojnásobku `max_delka`).
Výstup má tvar `plaud-transaction.json` (časy v celých milisekundách), takže na složku navazují
`otisky.py` a `plaud_mluvci.py` stejně jako na nahrávku z Plaudu.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import lib
from plaud_mcp import META, TRANSAKCE

BEZ_MLUVCICH = "Speaker 1"
KONEC_VETY = (".", "?", "!")
MEGABAJT = 1024 * 1024
UZ_JE_PREPIS = f"Ve složce už přepis je ({TRANSAKCE}). Zvol jinou složku, nebo přidej --prepsat."


def _prekryv(a: float, b: float, usek: tuple[float, float, str]) -> float:
    return min(b, usek[1]) - max(a, usek[0])


def _vzdalenost(a: float, b: float, usek: tuple[float, float, str]) -> float:
    return max(usek[0] - b, a - usek[1], 0.0)


def _mluvci_slova(slovo: dict, useky: list[tuple[float, float, str]]) -> str:
    if not useky:
        return BEZ_MLUVCICH
    a, b = slovo["start"], slovo["konec"]
    nejvetsi = max(useky, key=lambda u: _prekryv(a, b, u))
    if _prekryv(a, b, nejvetsi) > 0:
        return nejvetsi[2]
    return min(useky, key=lambda u: _vzdalenost(a, b, u))[2]


def _replika(slova: list[dict], mluvci: str) -> dict:
    return {
        "start_time": round(slova[0]["start"] * 1000),
        "end_time": round(slova[-1]["konec"] * 1000),
        "content": " ".join(s["slovo"] for s in slova),
        "original_speaker": mluvci,
    }


def _zacina_nova(predchozi: dict, slovo: dict, zacatek: float, max_pauza: float, max_delka: float) -> bool:
    if slovo["start"] - predchozi["konec"] > max_pauza:
        return True
    trva = predchozi["konec"] - zacatek
    if trva >= 2 * max_delka:
        return True
    return trva >= max_delka and predchozi["slovo"].endswith(KONEC_VETY)


def sloz_repliky(slova: list[dict], useky: list[tuple[float, float, str]],
                 max_pauza: float = 1.5, max_delka: float = 30.0) -> list[dict]:
    """Seznam replik ve tvaru `plaud-transaction.json`; mluvčí „Speaker N“ podle prvního výskytu."""
    serazena = sorted(slova, key=lambda s: s["start"])
    cisla: dict[str, str] = {}
    repliky: list[dict] = []
    aktualni: list[dict] = []
    mluvci_aktualni = ""
    for slovo in serazena:
        surovy = _mluvci_slova(slovo, useky)
        mluvci = cisla.setdefault(surovy, f"Speaker {len(cisla) + 1}")
        if aktualni and (mluvci != mluvci_aktualni
                         or _zacina_nova(aktualni[-1], slovo, aktualni[0]["start"], max_pauza, max_delka)):
            repliky.append(_replika(aktualni, mluvci_aktualni))
            aktualni = []
        aktualni.append(slovo)
        mluvci_aktualni = mluvci
    if aktualni:
        repliky.append(_replika(aktualni, mluvci_aktualni))
    return repliky


def _id_zvuku(audio: Path) -> str:
    """SHA-1 prvního megabajtu zvuku a jeho velikosti v bajtech (stejný soubor → stejné id v bance)."""
    with audio.open("rb") as f:
        zacatek = f.read(MEGABAJT)
    return hashlib.sha1(zacatek + str(audio.stat().st_size).encode("ascii")).hexdigest()


def over_slozku(slozka: Path, prepsat: bool) -> list[Path]:
    """Ověří, že zápis do složky nic nevyžádaně nepřepíše; vrátí dřívější zvuky tohoto nástroje k nahrazení.

    Bez `prepsat` musí ve složce chybět přepis i jakýkoli `audio-plaud.*`. S `prepsat` se smí nahradit jen
    zvuk přesně tvaru `audio-plaud.<přípona>`; jiný soubor (např. `audio-plaud.orig.m4a`) zastaví zápis,
    protože by si ho `otisky.najdi_audio` mohl vybrat místo nového zvuku.
    """
    zvuky = sorted(slozka.glob("audio-plaud.*"))
    if prepsat:
        cizi = [p.name for p in zvuky if p.stem != "audio-plaud"]
        if cizi:
            raise FileExistsError(
                f"Ve složce je zvuk, který tento nástroj nezapsal ({', '.join(cizi)}). "
                "Přesuň ho jinam, nebo zvol jinou složku.")
        return zvuky
    if (slozka / TRANSAKCE).exists():
        raise FileExistsError(UZ_JE_PREPIS)
    if zvuky:
        raise FileExistsError(
            f"Ve složce už zvuk je ({', '.join(p.name for p in zvuky)}). Zvol jinou složku, nebo přidej --prepsat.")
    return []


def zapis_slozku(slozka: Path, audio: Path, repliky: list[dict], nazev: str, prepsat: bool = False) -> None:
    """Zkopíruje zvuk jako `audio-plaud<přípona>` a zapíše `plaud-meta.json` a `plaud-transaction.json`."""
    drivejsi = over_slozku(slozka, prepsat)
    slozka.mkdir(parents=True, exist_ok=True)
    cil = slozka / f"audio-plaud{audio.suffix}"
    for stary in drivejsi:
        if stary != cil:
            stary.unlink()
    shutil.copyfile(audio, cil)
    lib.atomic_write_text(slozka / META,
                          json.dumps({"id": _id_zvuku(audio), "name": nazev}, ensure_ascii=False, indent=2))
    lib.atomic_write_text(slozka / TRANSAKCE, json.dumps(repliky, ensure_ascii=False, indent=2))

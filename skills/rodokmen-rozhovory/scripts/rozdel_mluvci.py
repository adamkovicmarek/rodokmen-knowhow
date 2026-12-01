"""Rozdělení slov nahrávky podle mluvčích (pyannote) a zápis složky nahrávky ve formátu Plaudu.

  rozdel_mluvci.py <audio> <slova.json> <složka nahrávky> [--nazev <text>] [--pocet-mluvcich N] [--prepsat]

Model `pyannote/speaker-diarization-community-1` najde v nahrávce úseky mluvčích, `telefon.sloz_repliky`
z nich a ze slov z `prepis_slova.py` složí repliky a `telefon.zapis_slozku` zapíše do složky
`audio-plaud<přípona>`, `plaud-meta.json` a `plaud-transaction.json`. Na složku pak navazuje `otisky.py`
a `plaud_mluvci.py` stejně jako na nahrávku z Plaudu. `torch` a `pyannote.audio` se importují až při běhu.

Model je na Hugging Face za souhlasem s podmínkami: založ si účet, na stránce modelu
pyannote/speaker-diarization-community-1 odsouhlas podmínky a přihlas se příkazem `hf auth login`
(token zůstane v profilu knihovny, do souborů projektu nepatří).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path

from telefon import over_slozku, sloz_repliky, zapis_slozku

# pyannote.audio 4.x jinak posílá na otel.pyannote.ai název pipeline, délku nahrávky a počet mluvčích;
# proměnnou čte při každém měření (telemetry/metrics.py, is_metrics_enabled), proto se nastavuje před importem.
os.environ["PYANNOTE_METRICS_ENABLED"] = "false"

MODEL = "pyannote/speaker-diarization-community-1"
SR = 16000
BEZ_KNIHOVNY = ("Rozdělení podle mluvčích potřebuje pyannote.audio a torch: pip install -r requirements-hlasy.txt.")
BEZ_MODELU = (f"Model {MODEL} se nepodařilo načíst. Nejčastější příčina je chybějící přístup: potřebuješ účet "
              "na Hugging Face, na stránce modelu odsouhlasit podmínky a přihlásit se příkazem `hf auth login` "
              "(token do souborů projektu nepatří).")
TVAR_SLOV = "čekám JSON pole slov [{\"slovo\": text, \"start\": číslo, \"konec\": číslo}] z prepis_slova.py."


def _chybi_modul(jmeno: str) -> bool:
    try:
        return importlib.util.find_spec(jmeno) is None
    except ImportError:  # find_spec tečkovaného jména importuje nadřazený balík; chybí-li, je to ImportError
        return True


def _je_cislo(hodnota: object) -> bool:
    return isinstance(hodnota, (int, float)) and not isinstance(hodnota, bool)


def _nacti_slova(cesta: Path) -> list[dict]:
    try:
        data = json.loads(cesta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"{cesta}: neplatný JSON ({e}); {TVAR_SLOV}") from e
    if not isinstance(data, list) or not all(
            isinstance(s, dict) and isinstance(s.get("slovo"), str) and _je_cislo(s.get("start"))
            and _je_cislo(s.get("konec")) for s in data):
        raise ValueError(f"{cesta}: {TVAR_SLOV}")
    return data


def useky_mluvcich(audio: Path, pocet_mluvcich: int | None) -> list[tuple[float, float, str]]:
    """Úseky `(začátek, konec, mluvčí)` v sekundách, bez překryvů mluvčích."""
    import torch
    from pyannote.audio import Pipeline

    from otisky import nacti_audio

    try:
        pipeline = Pipeline.from_pretrained(MODEL)
    except Exception as e:  # knihovna hlásí chybějící přístup různými typy výjimek
        raise RuntimeError(f"{BEZ_MODELU} Původní chyba ({type(e).__name__}): {e}") from e
    if pipeline is None:
        raise RuntimeError(BEZ_MODELU)
    vlna = torch.from_numpy(nacti_audio(audio).copy())[None, :]
    volby = {} if pocet_mluvcich is None else {"num_speakers": pocet_mluvcich}
    vystup = pipeline({"waveform": vlna, "sample_rate": SR}, **volby)
    # pyannote.audio 4.1.1 vrací DiarizeOutput s atributy speaker_diarization (Annotation, mluvčí se smějí
    # překrývat), exclusive_speaker_diarization (Annotation, v každé chvíli nejvýš jeden mluvčí)
    # a speaker_embeddings; štítky jsou SPEAKER_00, SPEAKER_01… Bereme úseky bez překryvů.
    return [(float(seg.start), float(seg.end), str(mluvci))
            for seg, _, mluvci in vystup.exclusive_speaker_diarization.itertracks(yield_label=True)]


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="rozdel_mluvci.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("audio")
    p.add_argument("slova")
    p.add_argument("slozka")
    p.add_argument("--nazev", help="název nahrávky do plaud-meta.json (výchozí: jméno souboru zvuku)")
    p.add_argument("--pocet-mluvcich", type=int, help="známý počet mluvčích (jinak ho model odhadne)")
    p.add_argument("--prepsat", action="store_true", help="přepsat přepis, který už ve složce je")
    a = p.parse_args(argv[1:])
    try:
        for jmeno, hodnota in (("<audio>", a.audio), ("<slova.json>", a.slova), ("<složka nahrávky>", a.slozka)):
            if not hodnota.strip():
                raise ValueError(f"{jmeno} je prázdné – zadej cestu.")
        if a.pocet_mluvcich is not None and a.pocet_mluvcich < 1:
            raise ValueError("--pocet-mluvcich musí být aspoň 1, nebo přepínač vynech.")
        audio, slozka = Path(a.audio), Path(a.slozka)
        if not audio.is_file():
            raise FileNotFoundError(f"Zvuk {audio} neexistuje.")
        slova = _nacti_slova(Path(a.slova))
        over_slozku(slozka, a.prepsat)  # dřív, než poběží model
        if _chybi_modul("pyannote.audio") or _chybi_modul("torch"):
            raise ValueError(BEZ_KNIHOVNY)
        useky = useky_mluvcich(audio, a.pocet_mluvcich)
        repliky = sloz_repliky(slova, useky)
        zapis_slozku(slozka, audio, repliky, a.nazev if a.nazev else audio.stem, prepsat=a.prepsat)
        mluvci = sorted({r["original_speaker"] for r in repliky})
        print(f"Slov: {len(slova)}; replik: {len(repliky)}; mluvčí: {len(mluvci)} ({', '.join(mluvci)}); "
              f"úseků modelu: {len(useky)}; složka: {slozka}")
        return 0
    except (ValueError, FileNotFoundError, FileExistsError, RuntimeError) as e:
        print(f"Chyba: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

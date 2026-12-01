"""Přepis celé nahrávky lokálním Whisperem na slova s časy (nahrávka z telefonu bez Plaudu).

  prepis_slova.py <audio> --vystup <slova.json> [--model kvalita|turbo] [--jazyk cs]

Zapíše `slova.json` = `[{"slovo": …, "start": …, "konec": …}]` (sekundy od začátku nahrávky). Na něj navazuje
`rozdel_mluvci.py`, který slova rozdělí podle mluvčích do složky nahrávky. `mlx_whisper` (jen počítače Apple
Silicon) se importuje až při přepisu; soubor slov stejného tvaru může vyrobit i jiný přepisovač.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import lib

MODELY = {
    "kvalita": "mlx-community/whisper-large-v3-mlx",
    "turbo": "mlx-community/whisper-large-v3-turbo",
}
BEZ_MLX = ("Lokální přepis potřebuje mlx-whisper (počítač Apple Silicon): pip install -r requirements-prepis.txt. "
           "Jinde vyrob soubor slov jiným přepisovačem – tvar je v README.")


def prepis(audio: Path, model: str, jazyk: str) -> list[dict]:
    """Slova Whisperu s časy v sekundách; nastavení jako `whisper_jmena.prepis_s_casy`."""
    import mlx_whisper

    vysledek = mlx_whisper.transcribe(str(audio), path_or_hf_repo=MODELY[model], language=jazyk,
                                      condition_on_previous_text=False, word_timestamps=True)
    return [{"slovo": w["word"].strip(), "start": float(w["start"]), "konec": float(w["end"])}
            for seg in vysledek.get("segments", []) for w in seg.get("words", [])]


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="prepis_slova.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("audio")
    p.add_argument("--vystup", required=True)
    p.add_argument("--model", choices=sorted(MODELY), default="kvalita")
    p.add_argument("--jazyk", default="cs")
    a = p.parse_args(argv[1:])
    try:
        if not a.vystup.strip():
            raise ValueError("--vystup je prázdné – zadej cestu k souboru slov (např. slova.json).")
        if not a.audio.strip():
            raise ValueError("<audio> je prázdné – zadej cestu k souboru nahrávky.")
        if not a.jazyk.strip():
            raise ValueError("--jazyk je prázdné – zadej kód jazyka (např. cs), nebo přepínač vynech.")
        audio = Path(a.audio)
        if not audio.is_file():
            raise FileNotFoundError(f"Zvuk {audio} neexistuje.")
        if importlib.util.find_spec("mlx_whisper") is None:
            raise ValueError(BEZ_MLX)
        slova = prepis(audio, a.model, a.jazyk)
        lib.atomic_write_text(Path(a.vystup), json.dumps(slova, ensure_ascii=False, indent=1))
        print(f"Slov: {len(slova)}; zapsáno do {a.vystup}")
        return 0
    except (ValueError, FileNotFoundError) as e:
        print(f"Chyba: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

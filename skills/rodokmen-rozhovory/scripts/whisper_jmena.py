"""Přepis okolí replik s návrhy oprav jmen lokálním Whisperem s časy slov.

  whisper_jmena.py <složka> --navrhy <navrhy-jmen.json>

Pro každou různou repliku z návrhů vyřízne audio `start−10 … konec+10` s (začátek ≥ 0) do
`<složka>/whisper-jmena/<i>.wav` (mono 16 kHz), přepíše ho Whisperem bez promptu a časy slov převede na čas
nahrávky. Slova, jejichž začátek padne do vynechané repliky z `vynechano.json`, se zahodí. Zapíše
`<i>.json` = `{"od": …, "slova": [{"slovo", "start", "konec"}]}` a `<i>.txt` (slova spojená mezerou, čte kritik).
Hotový `<i>.json` se nepřepisuje. `mlx_whisper` se importuje až při přepisu.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import lib
from otisky import najdi_audio
from plaud_mcp import nacti_repliky
from plaud_mluvci import VYNECHANO, WHISPER_JMENA, _nacti_navrhy

OKOLI = 10.0
MODEL = "mlx-community/whisper-large-v3-mlx"


def vyrez_wav(audio: Path, od: float, do: float, wav: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(od), "-to", str(do), "-i", str(audio),
                    "-ac", "1", "-ar", "16000", str(wav)], check=True)


def prepis_s_casy(wav: Path) -> list[dict]:
    """Slova Whisperu s časy v sekundách od začátku výřezu."""
    import mlx_whisper

    vysledek = mlx_whisper.transcribe(str(wav), path_or_hf_repo=MODEL, language="cs",
                                      condition_on_previous_text=False, word_timestamps=True)
    return [{"slovo": w["word"].strip(), "start": float(w["start"]), "konec": float(w["end"])}
            for seg in vysledek.get("segments", []) for w in seg.get("words", [])]


def _vynechane(slozka: Path) -> list[tuple[float, float]]:
    cesta = slozka / VYNECHANO
    if not cesta.exists():
        return []
    return [(float(x["start"]), float(x["konec"])) for x in json.loads(cesta.read_text(encoding="utf-8"))]


def zpracuj(slozka: Path, cesta_navrhu: Path) -> int:
    rep = nacti_repliky(slozka)
    repliky = sorted({n.replika for n in _nacti_navrhy(cesta_navrhu, len(rep))})
    vynechane = _vynechane(slozka)
    cil = slozka / WHISPER_JMENA
    hotovo = 0
    for i in repliky:
        cesta_json = cil / f"{i}.json"
        if cesta_json.exists():
            print(f"Replika {i}: {cesta_json} už je – přeskakuji.")
            continue
        cil.mkdir(parents=True, exist_ok=True)
        od, do = max(0.0, rep[i].start - OKOLI), rep[i].konec + OKOLI
        wav = cil / f"{i}.wav"
        vyrez_wav(najdi_audio(slozka), od, do, wav)
        slova = [{"slovo": s["slovo"], "start": round(od + s["start"], 3), "konec": round(od + s["konec"], 3)}
                 for s in prepis_s_casy(wav)]
        slova = [s for s in slova if not any(z <= s["start"] <= k for z, k in vynechane)]
        lib.atomic_write_text(cesta_json, json.dumps({"od": od, "slova": slova}, ensure_ascii=False, indent=1))
        lib.atomic_write_text(cil / f"{i}.txt", " ".join(s["slovo"] for s in slova))
        hotovo += 1
    print(f"Whisper přepsal {hotovo} z {len(repliky)} replik s návrhy; výstup: {cil}")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="whisper_jmena.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("slozka")
    p.add_argument("--navrhy", required=True)
    a = p.parse_args(argv[1:])
    try:
        if not a.navrhy.strip():
            raise ValueError("--navrhy je prázdné – zadej cestu.")
        return zpracuj(Path(a.slozka), Path(a.navrhy))
    except (ValueError, FileNotFoundError, subprocess.CalledProcessError) as e:
        print(f"Chyba: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

"""Otisk hlasu každé repliky (embedding pyannote) pro přiřazení mluvčích.

Otisk = vektor normovaný na délku 1, z celé repliky (nejvýš prvních 20 s).
Replika kratší než 0,8 s otisk nemá (řádek NaN). `torch` a `pyannote` se
importují až v `main()`, aby šel modul testovat bez nich.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Callable

import numpy as np

from plaud_mcp import Replika, nacti_repliky

# pyannote.audio 4.x jinak posílá na otel.pyannote.ai název pipeline, délku nahrávky a počet mluvčích;
# proměnnou čte při každém měření (telemetry/metrics.py, is_metrics_enabled), proto se nastavuje před importem.
os.environ["PYANNOTE_METRICS_ENABLED"] = "false"

SR = 16000
MIN_DELKA_OTISKU = 0.8
MAX_DELKA_OTISKU = 20.0
SOUBOR = "otisky.npz"


def nacti_audio(cesta: Path) -> np.ndarray:
    """Mono float32 16 kHz přes ffmpeg."""
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(cesta), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg nepřečetl {cesta}: {proc.stderr.decode('utf-8', 'replace').strip()}")
    return np.frombuffer(proc.stdout, dtype=np.float32)


def _otisk_repliky(audio: np.ndarray, r: Replika,
                   otisk_useku: Callable[[np.ndarray], np.ndarray]) -> np.ndarray | None:
    zacatek = round(r.start * SR)
    konec = round(min(r.konec, r.start + MAX_DELKA_OTISKU) * SR)
    if konec - zacatek < round(MIN_DELKA_OTISKU * SR):
        return None
    kus = audio[zacatek:konec]
    if len(kus) < round(MIN_DELKA_OTISKU * SR):
        return None
    v = np.asarray(otisk_useku(kus), dtype=np.float64).ravel()
    if not np.isfinite(v).all():
        return None
    norma = np.linalg.norm(v)
    if norma == 0:
        return None
    return v / norma


def spocitej_otisky(audio: np.ndarray, repliky: list[Replika],
                    otisk_useku: Callable[[np.ndarray], np.ndarray]) -> np.ndarray:
    """Pole len(repliky) × D; řádek NaN = replika bez otisku."""
    delka_audia = len(audio) / SR
    for r in repliky:
        if r.start >= delka_audia:
            raise ValueError(
                f"Replika {r.i} začíná v {r.start:.2f} s, ale audio má jen {delka_audia:.2f} s – "
                "audio a přepis k sobě nepatří."
            )
    vysledky = [_otisk_repliky(audio, r, otisk_useku) for r in repliky]
    rozmery = {v.shape[0] for v in vysledky if v is not None}
    if len(rozmery) > 1:
        raise ValueError(f"Model vrátil otisky různé délky: {sorted(rozmery)}")
    d = rozmery.pop() if rozmery else 0
    o = np.full((len(repliky), d), np.nan)
    for i, v in enumerate(vysledky):
        if v is not None:
            o[i] = v
    return o


def uloz_otisky(slozka: Path, o: np.ndarray) -> None:
    np.savez(slozka / SOUBOR, o=o)


def nacti_otisky(slozka: Path) -> np.ndarray:
    with np.load(slozka / SOUBOR) as f:
        return f["o"]


def najdi_audio(slozka: Path) -> Path:
    nalezy = sorted(slozka.glob("audio-plaud.*"))
    if not nalezy:
        raise FileNotFoundError(f"Ve složce {slozka} chybí audio-plaud.* (stáhni nahrávku úkolem plaud_mcp).")
    return nalezy[0]


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Použití: otisky.py <složka nahrávky> [další…]", file=sys.stderr)
        return 2
    import torch
    from pyannote.audio import Pipeline

    emb = Pipeline.from_pretrained("pyannote/speaker-diarization-community-1")._embedding

    def otisk_useku(kus: np.ndarray) -> np.ndarray:
        with torch.inference_mode():
            return emb(torch.from_numpy(kus[None, None, :].copy()))[0]

    for arg in argv[1:]:
        slozka = Path(arg)
        rep = nacti_repliky(slozka)
        o = spocitej_otisky(nacti_audio(najdi_audio(slozka)), rep, otisk_useku)
        uloz_otisky(slozka, o)
        s_otiskem = int((~np.isnan(o).any(axis=1)).sum()) if o.size else 0
        print(f"{slozka}: replik {len(rep)}, s otiskem {s_otiskem}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

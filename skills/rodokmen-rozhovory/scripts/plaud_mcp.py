"""Načtení odpovědi Plaudu (MCP `get_file`) a stažení audia.

Časy replik z Plaudu jsou v ms, interně se drží sekundy (float).
Odkazy z Plaudu (presigned_url, data_link) platí jen 5 minut.
"""
from __future__ import annotations

import gzip
import json
import os
import sys
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from urllib.parse import urlparse

import lib

META = "plaud-meta.json"
TRANSAKCE = "plaud-transaction.json"
OUTLINE = "plaud-outline.json"


@dataclass(frozen=True)
class Replika:
    i: int
    start: float
    konec: float
    text: str
    plaud: str


def _stahni_url(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def nacti_odpoved(text: str) -> dict:
    zacatek, konec = text.find("{"), text.rfind("}")
    if zacatek < 0 or konec < zacatek:
        raise ValueError("V odpovědi Plaudu chybí JSON záznamu (hledám od prvního '{' po poslední '}').")
    return json.loads(text[zacatek : konec + 1])


def repliky_ze_seznamu(seznam: list[dict]) -> list[Replika]:
    return [
        Replika(
            i=i,
            start=p["start_time"] / 1000,
            konec=p["end_time"] / 1000,
            text=p["content"],
            plaud=p["original_speaker"],
        )
        for i, p in enumerate(seznam)
    ]


def _blok(zaznam: dict, typ: str) -> list[dict] | None:
    for b in zaznam.get("source_list") or []:
        if b.get("data_type") == typ and b.get("data_content"):
            return json.loads(b["data_content"])
    return None


def repliky(zaznam: dict) -> list[Replika]:
    seznam = _blok(zaznam, "transaction")
    if not seznam:
        raise ValueError(f"Nahrávka „{zaznam.get('name')}“ nemá v odpovědi Plaudu přepis (blok transaction).")
    return repliky_ze_seznamu(seznam)


def nacti_repliky(slozka: Path) -> list[Replika]:
    return repliky_ze_seznamu(json.loads((slozka / TRANSAKCE).read_text(encoding="utf-8")))


def _pripona(url: str) -> str:
    pripona = Path(urlparse(url).path).suffix
    return pripona if pripona else ".ogg"


def _zapis_json(cesta: Path, data: object) -> None:
    lib.atomic_write_text(cesta, json.dumps(data, ensure_ascii=False, indent=2))


def _zapis_bajty(cesta: Path, data: bytes) -> None:
    cesta.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=cesta.name + ".", suffix=".tmp", dir=str(cesta.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, cesta)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _uloz(cil: Path, meta: dict, transakce: list[dict], outline: list[dict] | None,
          url_audia: str, stahni: Callable[[str], bytes]) -> Path:
    audio = cil / f"audio-plaud{_pripona(url_audia)}"
    _zapis_bajty(audio, stahni(url_audia))
    _zapis_json(cil / META, {k: meta.get(k) for k in ("id", "name", "start_at", "duration")})
    _zapis_json(cil / TRANSAKCE, transakce)
    if outline:
        _zapis_json(cil / OUTLINE, outline)
    return audio


def uloz_nahravku(odpoved: Path, cil: Path, stahni: Callable[[str], bytes] = _stahni_url) -> Path:
    zaznam = nacti_odpoved(odpoved.read_text(encoding="utf-8"))
    transakce = _blok(zaznam, "transaction")
    if not transakce:
        raise ValueError(f"Nahrávka „{zaznam.get('name')}“ nemá v odpovědi Plaudu přepis (blok transaction).")
    url = zaznam.get("presigned_url")
    if not url:
        raise ValueError(f"Odpověď Plaudu pro „{zaznam.get('name')}“ neobsahuje presigned_url audia.")
    return _uloz(cil, zaznam, transakce, _blok(zaznam, "outline"), url, stahni)


def uloz_z_odkazu(cil: Path, meta: dict, url_audio: str, url_prepis: str,
                  stahni: Callable[[str], bytes] = _stahni_url) -> Path:
    transakce = json.loads(gzip.decompress(stahni(url_prepis)).decode("utf-8"))
    return _uloz(cil, meta, transakce, None, url_audio, stahni)


def _vypis(cil: Path, audio: Path) -> None:
    rep = nacti_repliky(cil)
    mluvci = sorted({r.plaud for r in rep})
    print(f"Replik: {len(rep)}; mluvčí (Plaud): {', '.join(mluvci)}; audio: {audio.stat().st_size} B ({audio})")


def main(argv: list[str]) -> int:
    napoveda = (
        "Použití:\n"
        "  plaud_mcp.py soubor <odpověď> <cíl>\n"
        "  plaud_mcp.py odkazy <cíl> <id> <název> <start_at> <duration_ms> <url audia> <url přepisu>\n"
        "Odkazy z Plaudu platí jen 5 minut – stáhni hned."
    )
    if len(argv) == 4 and argv[1] == "soubor":
        cil = Path(argv[3])
        _vypis(cil, uloz_nahravku(Path(argv[2]), cil))
        return 0
    if len(argv) == 9 and argv[1] == "odkazy":
        cil = Path(argv[2])
        meta = {"id": argv[3], "name": argv[4], "start_at": argv[5], "duration": int(argv[6])}
        _vypis(cil, uloz_z_odkazu(cil, meta, argv[7], argv[8]))
        return 0
    print(napoveda, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))

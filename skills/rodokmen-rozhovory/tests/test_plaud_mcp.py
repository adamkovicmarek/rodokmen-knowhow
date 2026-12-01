import gzip
import json
from pathlib import Path

import pytest

import plaud_mcp
from plaud_mcp import Replika, nacti_odpoved, nacti_repliky, repliky, uloz_nahravku, uloz_z_odkazu

FIXTURE = Path(__file__).parent / "data" / "plaud_get_file.txt"


def _zaznam() -> dict:
    return nacti_odpoved(FIXTURE.read_text(encoding="utf-8"))


def test_repliky_v_sekundach():
    assert repliky(_zaznam())[0] == Replika(0, 0.51, 1.07, "Ahoj", "Alena")


def test_chybi_prepis():
    zaznam = _zaznam()
    zaznam["source_list"] = [b for b in zaznam["source_list"] if b["data_type"] != "transaction"]
    with pytest.raises(ValueError, match="Test"):
        repliky(zaznam)


def test_uloz_nahravku_a_nacti(tmp_path):
    cil = tmp_path / "cil"
    audio = uloz_nahravku(FIXTURE, cil, stahni=lambda url: b"OGG")
    assert audio.name == "audio-plaud.ogg"
    assert audio.read_bytes() == b"OGG"
    meta = json.loads((cil / "plaud-meta.json").read_text(encoding="utf-8"))
    assert meta["name"] == "Test"
    assert (cil / "plaud-outline.json").exists()
    assert nacti_repliky(cil) == repliky(_zaznam())


def test_uloz_z_odkazu(tmp_path):
    polozky = [
        {"start_time": 510, "end_time": 1070, "content": "Ahoj", "original_speaker": "Alena"},
        {"start_time": 1200, "end_time": 2000, "content": "Dobrý den", "original_speaker": "Benouš"},
    ]

    def stahni(url: str) -> bytes:
        if "prepis" in url:
            return gzip.compress(json.dumps(polozky).encode())
        return b"OGG"

    meta = {"id": "abc", "name": "Test", "start_at": "2026-01-01T10:00:00", "duration": 5000}
    audio = uloz_z_odkazu(tmp_path, meta, "https://x/a.ogg?X=1", "https://x/prepis.gz", stahni=stahni)
    assert audio.name == "audio-plaud.ogg"
    assert len(nacti_repliky(tmp_path)) == 2
    assert nacti_repliky(tmp_path)[1].plaud == "Benouš"

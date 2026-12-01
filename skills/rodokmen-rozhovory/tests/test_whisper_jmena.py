import json
from pathlib import Path

import whisper_jmena
from plaud_mcp import TRANSAKCE

# (start s, konec s, text)
REPLIKY = [(3.0, 5.0, "Ahoj Béňo"), (20.0, 25.0, "jak se má Cyril"), (40.0, 45.0, "Dora tu není")]


def _slozka(tmp_path: Path) -> Path:
    slozka = tmp_path / "2026-01-01-test"
    slozka.mkdir()
    seznam = [{"start_time": round(s * 1000), "end_time": round(k * 1000), "content": t,
               "original_speaker": "Speaker 1"} for s, k, t in REPLIKY]
    (slozka / TRANSAKCE).write_text(json.dumps(seznam, ensure_ascii=False), encoding="utf-8")
    (slozka / "audio-plaud.mp3").write_bytes(b"")
    (slozka / "vynechano.json").write_text(json.dumps(
        [{"replika": 2, "text": "soukromá pasáž", "start": 41.0, "konec": 42.0, "datum": "2026-01-01T10:00:00"}],
        ensure_ascii=False), encoding="utf-8")
    return slozka


def _navrhy(tmp_path: Path) -> Path:
    cesta = tmp_path / "navrhy-jmen.json"
    cesta.write_text(json.dumps([
        {"replika": 0, "puvodni": "Béňo", "nove": "Benouši", "kritik": "PONECHAT"},
        {"replika": 2, "puvodni": "Dora", "nove": "Dorka", "kritik": "PONECHAT"},
        {"replika": 2, "puvodni": "není", "nove": "Nina", "kritik": "VYŘADIT"},
    ], ensure_ascii=False), encoding="utf-8")
    return cesta


def test_whisper_jmena_cas_slov_vynechane_a_neprepisuje(tmp_path, monkeypatch):
    slozka, navrhy = _slozka(tmp_path), _navrhy(tmp_path)
    vyrezy: list[tuple] = []

    def vyrez(audio: Path, od: float, do: float, wav: Path) -> None:
        vyrezy.append((audio.name, od, do, wav.name))
        wav.write_bytes(b"")

    def prepis(wav: Path) -> list[dict]:
        return [{"slovo": "Ahoj", "start": 0.5, "konec": 0.9}, {"slovo": "Béňo", "start": 12.0, "konec": 12.4}]

    monkeypatch.setattr(whisper_jmena, "vyrez_wav", vyrez)
    monkeypatch.setattr(whisper_jmena, "prepis_s_casy", prepis)
    assert whisper_jmena.main(["whisper_jmena.py", str(slozka), "--navrhy", str(navrhy)]) == 0

    # jen různé repliky z návrhů; začátek výřezu ≥ 0
    assert vyrezy == [("audio-plaud.mp3", 0.0, 15.0, "0.wav"), ("audio-plaud.mp3", 30.0, 55.0, "2.wav")]
    cil = slozka / "whisper-jmena"
    nula = json.loads((cil / "0.json").read_text(encoding="utf-8"))
    assert nula == {"od": 0.0, "slova": [{"slovo": "Ahoj", "start": 0.5, "konec": 0.9},
                                         {"slovo": "Béňo", "start": 12.0, "konec": 12.4}]}
    assert (cil / "0.txt").read_text(encoding="utf-8") == "Ahoj Béňo"
    # slovo v čase 30 + 12 = 42 s padne do vynechané repliky 2 (41–42 s) → zahozeno
    dva = json.loads((cil / "2.json").read_text(encoding="utf-8"))
    assert dva == {"od": 30.0, "slova": [{"slovo": "Ahoj", "start": 30.5, "konec": 30.9}]}
    assert (cil / "2.txt").read_text(encoding="utf-8") == "Ahoj"
    assert not (cil / "1.json").exists()

    # hotový <i>.json se nepřepisuje a Whisper se znovu nespouští
    (cil / "0.json").write_text('{"od": 0.0, "slova": []}', encoding="utf-8")

    def nevolat(*_a, **_k):
        raise AssertionError("hotová replika se nemá přepisovat znovu")

    monkeypatch.setattr(whisper_jmena, "vyrez_wav", nevolat)
    monkeypatch.setattr(whisper_jmena, "prepis_s_casy", nevolat)
    assert whisper_jmena.main(["whisper_jmena.py", str(slozka), "--navrhy", str(navrhy)]) == 0
    assert (cil / "0.json").read_text(encoding="utf-8") == '{"od": 0.0, "slova": []}'


def test_whisper_jmena_navrh_mimo_prepis_kod_1(tmp_path, capsys):
    slozka = _slozka(tmp_path)
    cesta = tmp_path / "spatne.json"
    cesta.write_text(json.dumps([{"replika": 9, "puvodni": "A", "nove": "B"}]), encoding="utf-8")
    assert whisper_jmena.main(["whisper_jmena.py", str(slozka), "--navrhy", str(cesta)]) == 1
    assert "replik" in capsys.readouterr().err
    assert not (slozka / "whisper-jmena").exists()

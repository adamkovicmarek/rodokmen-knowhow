import json
import unicodedata
from pathlib import Path

import pytest

import plaud_mluvci
from plaud_mcp import TRANSAKCE
from vynechani import ZNACKA, vynech_v_html, vynech_v_textu

TEXTY = ["Dobrý den, Alena tu není.", "Cyril, nech toho, nech toho!", "Dora řekla ne."]


def test_vynech_v_textu_jednou_nula_dvakrat_nfc():
    assert vynech_v_textu("Ahoj, Cyrile, nech toho.", "Cyrile, nech toho") == f"Ahoj, {ZNACKA}."
    assert vynech_v_textu("celý text", "celý text") == ZNACKA
    with pytest.raises(ValueError, match="0×"):
        vynech_v_textu("Ahoj Cyrile", "Dora")
    with pytest.raises(ValueError, match="2×") as e:
        vynech_v_textu("nech toho, nech toho", "nech toho")
    assert "nech toho, nech toho" in str(e.value)
    rozlozene = unicodedata.normalize("NFD", "Zdeněk šel")
    assert rozlozene != unicodedata.normalize("NFC", rozlozene)
    assert vynech_v_textu(rozlozene, "Zdeněk") == f"{ZNACKA} šel"


def test_vynech_v_html_jen_v_odstavci_textu():
    stranka = ('<script>var ne = "ne";</script><section><audio controls preload="none" src="a.mp3"></audio>'
               '<p class="tx">„To ne, Cyrile.“</p><p class="navrh">návrh: ne → ano</p></section>')
    vysledek, pocet = vynech_v_html(stranka, "To ne, Cyrile.", f"To {ZNACKA}, Cyrile.")
    assert pocet == 1
    assert 'preload="none"' in vysledek
    assert '<script>var ne = "ne";</script>' in vysledek
    assert '<p class="navrh">návrh: ne → ano</p>' in vysledek
    assert f'<p class="tx">„To {ZNACKA}, Cyrile.“</p>' in vysledek
    assert vynech_v_html(stranka, "ne", ZNACKA) == (stranka, 0)  # pasáž sama není celý text repliky
    escapovana = '<p class="tx">„Řekl &quot;a&quot; &lt;b&gt; hned.“</p>'
    assert vynech_v_html(escapovana, 'Řekl "a" <b> hned.', f"Řekl {ZNACKA} hned.") == (
        f'<p class="tx">„Řekl {ZNACKA} hned.“</p>', 1)


def test_vynech_v_html_nfd_stranka_a_cizi_replika_beze_zmeny():
    nfd = unicodedata.normalize("NFD", "Zdeněk, nech toho.")
    stranka = f'<p class="tx">„{nfd}“</p><p class="tx">„Dora, nech toho.“</p>'
    vysledek, pocet = vynech_v_html(stranka, "Zdeněk, nech toho.", f"{ZNACKA}.")
    assert pocet == 1
    assert vysledek == f'<p class="tx">„{ZNACKA}.“</p><p class="tx">„Dora, nech toho.“</p>'


def _slozka(tmp_path: Path, texty=TEXTY) -> Path:
    slozka = tmp_path / "2026-01-01-test"
    (slozka / "kontrola").mkdir(parents=True)
    seznam = [{"start_time": 1000 * (i + 1), "end_time": 1000 * (i + 1) + 500, "content": t,
               "original_speaker": "Speaker 1"} for i, t in enumerate(texty)]
    (slozka / TRANSAKCE).write_text(json.dumps(seznam, ensure_ascii=False), encoding="utf-8")
    plaud_mluvci._zapis_prepis(slozka, "Test", [{"i": i, "start": i + 1.0, "osoba": "Alena", "znacka": "",
                                                 "text": t} for i, t in enumerate(texty)])
    for nazev in ("kontrola/index.html", "kontrola/druha.html"):
        (slozka / nazev).write_text("".join(f'<p class="tx">„{t}“</p>' for t in texty), encoding="utf-8")
    (slozka / "kontrola" / "audio.mp3").write_bytes(b"audio")
    return slozka


def _pasaze(tmp_path: Path, pasaze: list[dict], nazev="pasaze.json") -> Path:
    cesta = tmp_path / nazev
    cesta.write_text(json.dumps(pasaze, ensure_ascii=False), encoding="utf-8")
    return cesta


def _cli(*argy: str) -> int:
    return plaud_mluvci.main(["plaud_mluvci.py", *argy])


def _stav(slozka: Path) -> dict[str, bytes]:
    return {str(p.relative_to(slozka)): p.read_bytes() for p in sorted(slozka.rglob("*")) if p.is_file()}


def test_cmd_vynech_vsechny_soubory_a_audit(tmp_path):
    slozka = _slozka(tmp_path)
    assert _cli("vynech", str(slozka), "--pasaze",
                str(_pasaze(tmp_path, [{"replika": 1, "text": "Cyril, nech toho, nech"}]))) == 0
    transakce = json.loads((slozka / TRANSAKCE).read_text(encoding="utf-8"))
    assert transakce[1]["content"] == f"{ZNACKA} toho!"
    assert transakce[0]["content"] == TEXTY[0]
    prepis = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    assert prepis[1]["text"] == f"{ZNACKA} toho!"
    assert f"{ZNACKA} toho!" in (slozka / "prepis.md").read_text(encoding="utf-8")
    for nazev in ("index.html", "druha.html"):
        obsah = (slozka / "kontrola" / nazev).read_text(encoding="utf-8")
        assert f'<p class="tx">„{ZNACKA} toho!“</p>' in obsah
        assert "Cyril" not in obsah
    assert (slozka / "kontrola" / "audio.mp3").read_bytes() == b"audio"
    audit = json.loads((slozka / "vynechano.json").read_text(encoding="utf-8"))
    assert len(audit) == 1
    assert {k: audit[0][k] for k in ("replika", "text", "start", "konec")} == {
        "replika": 1, "text": "Cyril, nech toho, nech", "start": 2.0, "konec": 2.5}
    assert audit[0]["datum"]


def test_cmd_vynech_dve_pasaze_v_jedne_replice(tmp_path):
    slozka = _slozka(tmp_path)
    assert _cli("vynech", str(slozka), "--pasaze", str(_pasaze(tmp_path, [
        {"replika": 1, "text": "Cyril, "}, {"replika": 1, "text": "nech toho!"}]))) == 0
    transakce = json.loads((slozka / TRANSAKCE).read_text(encoding="utf-8"))
    assert transakce[1]["content"] == f"{ZNACKA}nech toho, {ZNACKA}"
    prepis = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    assert prepis[1]["text"] == f"{ZNACKA}nech toho, {ZNACKA}"
    assert len(json.loads((slozka / "vynechano.json").read_text(encoding="utf-8"))) == 2


def test_cmd_vynech_stejna_pasaz_v_dalsi_replice_stranky_zustane(tmp_path):
    slozka = _slozka(tmp_path, ["Alena: nech toho.", "Benouš: nech toho."])
    assert _cli("vynech", str(slozka), "--pasaze",
                str(_pasaze(tmp_path, [{"replika": 0, "text": "nech toho"}]))) == 0
    obsah = (slozka / "kontrola" / "index.html").read_text(encoding="utf-8")
    assert obsah == f'<p class="tx">„Alena: {ZNACKA}.“</p><p class="tx">„Benouš: nech toho.“</p>'


def test_cmd_vynech_replika_ve_starem_znoni_varuje(tmp_path, capsys):
    slozka = _slozka(tmp_path)
    for nazev in ("kontrola/index.html", "kontrola/druha.html"):
        cesta = slozka / nazev
        cesta.write_text(cesta.read_text(encoding="utf-8").replace("Dora řekla ne.", "Dora řekla ne!"),
                         encoding="utf-8")
    assert _cli("vynech", str(slozka), "--pasaze",
                str(_pasaze(tmp_path, [{"replika": 2, "text": "Dora řekla"}]))) == 0
    assert "v jiném znění" in capsys.readouterr().out
    assert "Dora řekla ne!" in (slozka / "kontrola" / "index.html").read_text(encoding="utf-8")


def test_cmd_vynech_druhe_spusteni_projde(tmp_path, capsys):
    slozka = _slozka(tmp_path)
    pasaze = str(_pasaze(tmp_path, [{"replika": 2, "text": "Dora řekla"}]))
    assert _cli("vynech", str(slozka), "--pasaze", pasaze) == 0
    po_prvnim = _stav(slozka)
    capsys.readouterr()
    assert _cli("vynech", str(slozka), "--pasaze", pasaze) == 0
    assert "už vynecháno" in capsys.readouterr().out
    assert _stav(slozka) == po_prvnim


def test_cmd_vynech_preklep_po_vynechani_je_chyba(tmp_path, capsys):
    slozka = _slozka(tmp_path)
    assert _cli("vynech", str(slozka), "--pasaze",
                str(_pasaze(tmp_path, [{"replika": 2, "text": "Dora řekla"}]))) == 0
    po_prvnim = _stav(slozka)
    capsys.readouterr()
    assert _cli("vynech", str(slozka), "--pasaze",
                str(_pasaze(tmp_path, [{"replika": 2, "text": "Dora rekla"}], "pasaze2.json"))) == 1
    assert "Chyba" in capsys.readouterr().err
    assert _stav(slozka) == po_prvnim


def test_cmd_vynech_chyba_nic_nezapise(tmp_path, capsys):
    slozka = _slozka(tmp_path)
    pred = _stav(slozka)
    assert _cli("vynech", str(slozka), "--pasaze", str(_pasaze(tmp_path, [
        {"replika": 0, "text": "Dobrý den"}, {"replika": 2, "text": "neexistuje"}]))) == 1
    assert "Chyba" in capsys.readouterr().err
    assert _stav(slozka) == pred

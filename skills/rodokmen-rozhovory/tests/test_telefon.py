"""Nahrávka z telefonu bez Plaudu: složení replik ze slov a úseků mluvčích, zápis složky nahrávky."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

import prepis_slova
import rozdel_mluvci
from plaud_mcp import META, TRANSAKCE, nacti_repliky
from telefon import sloz_repliky, zapis_slozku

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def S(slovo: str, a: float, b: float) -> dict:
    return {"slovo": slovo, "start": a, "konec": b}


def _rada(pocet: int, tecky_za: tuple[int, ...] = ()) -> list[dict]:
    """`pocet` slov po 0,5 s bez pauz; `tecky_za` = pořadí slov (od 1), za kterými stojí tečka."""
    return [S(f"slovo{i + 1}" + ("." if i + 1 in tecky_za else ""), i * 0.5, (i + 1) * 0.5) for i in range(pocet)]


def test_slovo_jde_k_useku_s_nejvetsim_prekryvem():
    r = sloz_repliky([S("Ahoj.", 0.0, 1.0), S("Dobrý", 1.0, 2.0)], [(0.0, 1.2, "A"), (1.2, 3.0, "B")])
    assert [(x["content"], x["original_speaker"]) for x in r] == [("Ahoj.", "Speaker 1"), ("Dobrý", "Speaker 2")]


def test_pauza_deli_repliku():
    useky = [(0.0, 10.0, "A")]
    dlouha = sloz_repliky([S("jedna", 0.0, 1.0), S("dva", 3.0, 4.0)], useky)
    kratka = sloz_repliky([S("jedna", 0.0, 1.0), S("dva", 2.0, 3.0)], useky)
    assert [x["content"] for x in dlouha] == ["jedna", "dva"]
    assert [x["content"] for x in kratka] == ["jedna dva"]


def test_pauza_presne_max_pauza_nedeli():
    r = sloz_repliky([S("jedna", 0.0, 1.0), S("dva", 2.5, 3.0)], [(0.0, 10.0, "A")])
    assert [x["content"] for x in r] == ["jedna dva"]


def test_slovo_mimo_useky_jde_k_nejblizsimu():
    r = sloz_repliky([S("první", 0.2, 0.8), S("mimo", 4.2, 4.6)], [(0.0, 1.0, "A"), (5.0, 6.0, "B")])
    assert [(x["content"], x["original_speaker"]) for x in r] == [("první", "Speaker 1"), ("mimo", "Speaker 2")]


def test_bez_useku_jeden_mluvci():
    r = sloz_repliky([S("jedna", 0.0, 1.0), S("dva", 5.0, 6.0)], [])
    assert [x["original_speaker"] for x in r] == ["Speaker 1", "Speaker 1"]


def test_prazdna_slova():
    assert sloz_repliky([], [(0, 1, "A")]) == []


def test_cislovani_podle_prvniho_vyskytu():
    r = sloz_repliky([S("ty", 2.0, 3.0), S("já", 0.0, 1.0)], [(0.0, 1.5, "SPEAKER_03"), (1.5, 3.0, "SPEAKER_00")])
    assert [(x["content"], x["original_speaker"]) for x in r] == [("já", "Speaker 1"), ("ty", "Speaker 2")]


def test_dlouha_replika_se_deli_na_konci_vety():
    # Tečka za 10. slovem (5 s) repliku nedělí – replika ještě netrvá max_delka.
    r = sloz_repliky(_rada(130, tecky_za=(10, 62)), [(0.0, 65.0, "A")])
    assert len(r[0]["content"].split()) == 62
    assert r[0]["content"].endswith("slovo62.")


def test_dlouha_replika_bez_tecek_se_deli_natvrdo():
    r = sloz_repliky(_rada(130), [(0.0, 65.0, "A")])
    assert len(r[0]["content"].split()) == 120
    assert r[0]["end_time"] == 60000
    assert len(r[1]["content"].split()) == 10


def test_casy_jsou_cele_milisekundy():
    r = sloz_repliky([S("Ahoj", 0.5104, 1.0696)], [])
    assert (r[0]["start_time"], r[0]["end_time"]) == (510, 1070)
    assert isinstance(r[0]["start_time"], int) and isinstance(r[0]["end_time"], int)


def _audio(tmp_path: Path, pripona: str = ".m4a") -> Path:
    zdroj = tmp_path / "zdroj"
    zdroj.mkdir(exist_ok=True)
    audio = zdroj / f"nahravka{pripona}"
    audio.write_bytes(b"zvuk" * 1000)
    return audio


def test_slozku_cte_nacti_repliky(tmp_path):
    slozka = tmp_path / "nahravka"
    audio = _audio(tmp_path)
    repliky = sloz_repliky([S("Ahoj", 0.5, 1.0)], [])
    zapis_slozku(slozka, audio, repliky, "Babička 2026")
    nactene = nacti_repliky(slozka)
    assert [(x.start, x.konec, x.text, x.plaud) for x in nactene] == [(0.5, 1.0, "Ahoj", "Speaker 1")]
    meta = json.loads((slozka / META).read_text(encoding="utf-8"))
    assert set(meta) >= {"id", "name"} and meta["name"] == "Babička 2026" and meta["id"]
    assert (slozka / "audio-plaud.m4a").read_bytes() == audio.read_bytes()


def test_zapis_neprepise_existujici(tmp_path):
    slozka = tmp_path / "nahravka"
    audio = _audio(tmp_path)
    zapis_slozku(slozka, audio, sloz_repliky([S("Ahoj", 0.0, 1.0)], []), "první")
    with pytest.raises(FileExistsError, match="Zvol jinou složku, nebo přidej --prepsat"):
        zapis_slozku(slozka, audio, sloz_repliky([S("Nazdar", 0.0, 1.0)], []), "druhý")
    assert nacti_repliky(slozka)[0].text == "Ahoj"
    zapis_slozku(slozka, audio, sloz_repliky([S("Nazdar", 0.0, 1.0)], []), "druhý", prepsat=True)
    assert nacti_repliky(slozka)[0].text == "Nazdar"


def test_prepsani_nenecha_zvuk_s_jinou_priponou(tmp_path):
    slozka = tmp_path / "nahravka"
    zapis_slozku(slozka, _audio(tmp_path, ".m4a"), [], "první")
    zapis_slozku(slozka, _audio(tmp_path, ".wav"), [], "druhý", prepsat=True)
    assert sorted(p.name for p in slozka.glob("audio-plaud.*")) == ["audio-plaud.wav"]


@pytest.mark.parametrize("stary", ["audio-plaud.ogg", "audio-plaud.m4a"])
def test_bez_prepsani_zvuk_ve_slozce_zustane(tmp_path, stary):
    # Složka Plaudu se staženým zvukem, kde přepis ještě není: nic se nesmaže ani nepřepíše.
    slozka = tmp_path / "nahravka"
    slozka.mkdir()
    (slozka / stary).write_bytes(b"puvodni")
    with pytest.raises(FileExistsError, match="Zvol jinou složku, nebo přidej --prepsat"):
        zapis_slozku(slozka, _audio(tmp_path, ".m4a"), [], "x")
    assert sorted(p.name for p in slozka.iterdir()) == [stary]
    assert (slozka / stary).read_bytes() == b"puvodni"


def test_prepsani_nesmaze_cizi_zvuk(tmp_path):
    slozka = tmp_path / "nahravka"
    zapis_slozku(slozka, _audio(tmp_path, ".m4a"), [], "první")
    (slozka / "audio-plaud.orig.m4a").write_bytes(b"cizi")
    with pytest.raises(FileExistsError, match="nezapsal"):
        zapis_slozku(slozka, _audio(tmp_path, ".wav"), [], "druhý", prepsat=True)
    assert sorted(p.name for p in slozka.glob("audio-plaud.*")) == ["audio-plaud.m4a", "audio-plaud.orig.m4a"]


def test_id_zavisi_na_zvuku(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    zapis_slozku(a, _audio(tmp_path), [], "x")
    jiny = tmp_path / "jiny.m4a"
    jiny.write_bytes(b"jiny zvuk")
    zapis_slozku(b, jiny, [], "x")
    id_a = json.loads((a / META).read_text(encoding="utf-8"))["id"]
    id_b = json.loads((b / META).read_text(encoding="utf-8"))["id"]
    assert id_a != id_b and len(id_a) == 40
    assert (a / TRANSAKCE).exists()


def test_prazdny_vystup_je_chyba(tmp_path, capsys):
    audio = _audio(tmp_path)
    assert prepis_slova.main(["prepis_slova.py", str(audio), "--vystup", ""]) == 1
    assert "--vystup je prázdné" in capsys.readouterr().err


@pytest.mark.parametrize("argv", [
    ["", "slova.json", "nahravka"],
    ["zvuk.m4a", "", "nahravka"],
    ["zvuk.m4a", "slova.json", ""],
])
def test_rozdel_mluvci_prazdna_cesta_je_chyba(argv, capsys):
    assert rozdel_mluvci.main(["rozdel_mluvci.py", *argv]) == 1
    assert "je prázdné" in capsys.readouterr().err


def test_rozdel_mluvci_zvuk_ve_slozce_bez_prepsani_je_chyba(tmp_path, capsys):
    slozka = tmp_path / "nahravka"
    slozka.mkdir()
    (slozka / "audio-plaud.ogg").write_bytes(b"puvodni")
    slova = tmp_path / "slova.json"
    slova.write_text(json.dumps([S("Ahoj", 0.0, 1.0)]), encoding="utf-8")
    assert rozdel_mluvci.main(["rozdel_mluvci.py", str(_audio(tmp_path)), str(slova), str(slozka)]) == 1
    assert "--prepsat" in capsys.readouterr().err
    assert (slozka / "audio-plaud.ogg").read_bytes() == b"puvodni"


@pytest.mark.parametrize("obsah", ["[{\"slovo\": \"Ahoj\", ", json.dumps([{"slovo": "Ahoj", "start": "0", "konec": 1}])])
def test_rozdel_mluvci_spatny_soubor_slov(tmp_path, capsys, obsah):
    slova = tmp_path / "slova.json"
    slova.write_text(obsah, encoding="utf-8")
    assert rozdel_mluvci.main(["rozdel_mluvci.py", str(_audio(tmp_path)), str(slova), str(tmp_path / "n")]) == 1
    chyba = capsys.readouterr().err
    assert str(slova) in chyba and "číslo" in chyba
    assert not (tmp_path / "n").exists()


def test_chybejici_nadrazeny_balik_je_chybejici_modul():
    assert rozdel_mluvci._chybi_modul("neexistujici_balik_xyz.audio")
    assert not rozdel_mluvci._chybi_modul("json")


def test_help_nepotrebuje_modely(tmp_path):
    # Podstrčené balíky, které při importu spadnou: --help je nesmí potřebovat.
    blok = tmp_path / "blok"
    (blok / "pyannote").mkdir(parents=True)
    zakaz = "raise ImportError('nápověda nesmí importovat modely')\n"
    for soubor in (blok / "mlx_whisper.py", blok / "torch.py", blok / "pyannote" / "__init__.py"):
        soubor.write_text(zakaz, encoding="utf-8")
    for skript in ("prepis_slova.py", "rozdel_mluvci.py"):
        proc = subprocess.run([sys.executable, str(SCRIPTS / skript), "--help"], capture_output=True, text=True,
                              env={"PYTHONPATH": str(blok), "PATH": "/usr/bin:/bin"})
        assert proc.returncode == 0, proc.stderr
        assert "usage" in proc.stdout.lower() or "použití" in proc.stdout.lower()

import json

import numpy as np
import pytest

import banka


def _pridej(slozka, osoba="Alena", otisk=(1.0, 0.0), nahravka="a", start=0.0, delka=5.0):
    return banka.pridej_do_banky(
        slozka, osoba, np.array(otisk, dtype=float), nahravka, start, delka, "uživatel"
    )


def test_prida_osobu_a_zapise_json(tmp_path):
    assert _pridej(tmp_path) is True
    data = json.loads((tmp_path / "alena.json").read_text(encoding="utf-8"))
    assert data["osoba"] == "Alena"
    assert data["otisky"] == [
        {"nahravka": "a", "start": 0.0, "delka": 5.0, "potvrdil": "uživatel", "o": [1.0, 0.0]}
    ]


def test_odmitne_neosobu(tmp_path):
    for n in ("víc lidí", "nevím", "televize / rádio"):
        assert _pridej(tmp_path, osoba=n) is False
    assert list(tmp_path.glob("*.json")) == []


def test_odmitne_kratkou_repliku(tmp_path):
    assert _pridej(tmp_path, delka=2.9) is False
    assert _pridej(tmp_path, delka=3.0) is True


def test_odmitne_nan(tmp_path):
    assert _pridej(tmp_path, otisk=(1.0, float("nan"))) is False
    assert list(tmp_path.glob("*.json")) == []


def test_odmitne_duplicitu(tmp_path):
    assert _pridej(tmp_path, nahravka="a", start=1.0) is True
    assert _pridej(tmp_path, nahravka="a", start=1.0) is False
    assert _pridej(tmp_path, nahravka="a", start=2.0) is True
    assert _pridej(tmp_path, nahravka="b", start=1.0) is True
    data = json.loads((tmp_path / "alena.json").read_text(encoding="utf-8"))
    assert len(data["otisky"]) == 3


def test_klic_je_bez_diakritiky_a_velikosti(tmp_path):
    assert _pridej(tmp_path, osoba="Benoušek", start=0.0) is True
    assert _pridej(tmp_path, osoba="benoušek", start=1.0) is True
    assert [p.name for p in tmp_path.glob("*.json")] == ["benousek.json"]
    data = json.loads((tmp_path / "benousek.json").read_text(encoding="utf-8"))
    assert data["osoba"] == "Benoušek"
    assert len(data["otisky"]) == 2


def test_nacti_prazdnou_nebo_chybejici_slozku(tmp_path):
    assert banka.nacti_banku(tmp_path) == {}
    assert banka.nacti_banku(tmp_path / "neni") == {}


def test_nacti_prumer_normovany(tmp_path):
    _pridej(tmp_path, otisk=(2.0, 0.0), start=0.0)
    _pridej(tmp_path, otisk=(0.0, 5.0), start=1.0)
    v = banka.nacti_banku(tmp_path)
    assert list(v) == ["Alena"]
    assert np.allclose(v["Alena"], [np.sqrt(0.5), np.sqrt(0.5)], atol=1e-5)
    assert np.isclose(np.linalg.norm(v["Alena"]), 1.0)


def test_bez_nahravky_vynecha(tmp_path):
    _pridej(tmp_path, otisk=(1.0, 0.0), nahravka="x")
    _pridej(tmp_path, otisk=(0.0, 1.0), nahravka="y")
    v = banka.nacti_banku(tmp_path, bez_nahravky="x")
    assert np.allclose(v["Alena"], [0.0, 1.0])


def test_bez_nahravky_osoba_bez_otisku_vypadne(tmp_path):
    _pridej(tmp_path, osoba="Benouš", nahravka="x")
    _pridej(tmp_path, osoba="Alena", nahravka="y")
    assert list(banka.nacti_banku(tmp_path, bez_nahravky="x")) == ["Alena"]


def test_otisky_zaokrouhleny_na_6_mist(tmp_path):
    _pridej(tmp_path, otisk=(1 / 3, 2 / 3))
    data = json.loads((tmp_path / "alena.json").read_text(encoding="utf-8"))
    assert data["otisky"][0]["o"] == [0.333333, 0.666667]


def test_odmitne_nulovy_otisk(tmp_path):
    assert _pridej(tmp_path, otisk=(0.0, 0.0)) is False
    assert list(tmp_path.glob("*.json")) == []


def test_nacti_nulovy_prumer_je_chyba(tmp_path):
    _pridej(tmp_path, otisk=(1.0, 0.0), start=0.0)
    _pridej(tmp_path, otisk=(-1.0, 0.0), start=1.0)
    with pytest.raises(ValueError, match="nulovou délku"):
        banka.nacti_banku(tmp_path)


def test_start_a_delka_se_ulozi_jako_float(tmp_path):
    assert _pridej(tmp_path, start=np.float32(1.5), delka=np.float32(4.0)) is True
    data = json.loads((tmp_path / "alena.json").read_text(encoding="utf-8"))
    assert data["otisky"][0]["start"] == 1.5
    assert data["otisky"][0]["delka"] == 4.0


def test_jiny_rozmer_otisku_vyhodi_chybu(tmp_path):
    _pridej(tmp_path, otisk=(1.0, 0.0))
    with pytest.raises(ValueError, match="Alena") as e:
        _pridej(tmp_path, otisk=(1.0, 0.0, 0.0), start=9.0)
    assert "alena.json" in str(e.value)


def test_chybejici_klic_u_otisku_vyhodi_chybu_s_cestou(tmp_path):
    (tmp_path / "alena.json").write_text(
        json.dumps({"osoba": "Alena", "otisky": [{"nahravka": "a", "start": 0.0}]}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="alena.json"):
        banka.nacti_banku(tmp_path)


def test_nacti_pokazeny_json_vyhodi_chybu_s_cestou(tmp_path):
    (tmp_path / "alena.json").write_text("{nesmysl", encoding="utf-8")
    with pytest.raises(ValueError, match="alena.json"):
        banka.nacti_banku(tmp_path)

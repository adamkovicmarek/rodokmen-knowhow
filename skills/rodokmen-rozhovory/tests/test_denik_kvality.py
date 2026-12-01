from dataclasses import replace

import pytest

import denik_kvality
from denik_kvality import RadekDeniku, zapis_radek


def _radek(nahravka="a"):
    return RadekDeniku(
        datum="2026-01-02",
        nahravka=nahravka,
        delka_min=12.5,
        replik=100,
        neznamy_hlas=3,
        vzorek_chyb=2,
        vzorek_celkem=20,
        kontrola_potvrzeno=10,
        kontrola_zmeneno=2,
        kontrola_nevyplneno=1,
        vzory_spravne=9,
        banka_spravne=8,
        zkontrolovano=12,
        jmena_navrzeno=0,
        jmena_proslo_kritikem=0,
        jmena_schvaleno=0,
        jmena_vraceno=0,
        jmena_automaticky=0,
        postup="ruční",
    )


def _datove(text):
    return [
        r for r in text.splitlines()
        if r.startswith("|") and "---" not in r and "Nahrávka" not in r
    ]


def test_prvni_zapis_zalozi_zahlavi(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, _radek("a"))
    text = cesta.read_text(encoding="utf-8")
    assert text.startswith("# Deník kvality přepisů")
    assert "Chyby ve vzorku ÷ Velikost vzorku; platí pro repliky mimo stránku kontroly" in text
    assert "| Datum | Nahrávka |" in text
    assert len(_datove(text)) == 1
    assert "| 2026-01-02 | a | 12,5 | 100 |" in text


def test_kazdy_sloupec_ma_vysvetleni(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, _radek())
    text = cesta.read_text(encoding="utf-8")
    for sloupec in denik_kvality._SLOUPCE:
        assert f"\n- {sloupec}: " in text, sloupec


def test_delka_se_zaokrouhli_a_svisla_cara_v_bunce_se_nahradi(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, replace(_radek("a|b"), delka_min=12.34))
    radek = _datove(cesta.read_text(encoding="utf-8"))[0]
    assert "| a/b | 12,3 |" in radek


def test_prazdny_existujici_soubor_je_novy(tmp_path):
    cesta = tmp_path / "denik.md"
    cesta.write_text("", encoding="utf-8")
    zapis_radek(cesta, _radek())
    text = cesta.read_text(encoding="utf-8")
    assert text.startswith("# Deník kvality přepisů")
    assert len(_datove(text)) == 1


def test_druhy_zapis_prida_jen_radek(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, _radek("a"))
    zapis_radek(cesta, _radek("b"))
    text = cesta.read_text(encoding="utf-8")
    assert text.count("# Deník kvality přepisů") == 1
    assert text.count("| Datum |") == 1
    assert len(_datove(text)) == 2
    assert _datove(text)[1].split("|")[2].strip() == "b"


def test_radek_ma_tolik_bunek_co_zahlavi(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, _radek())
    radky = [r for r in cesta.read_text(encoding="utf-8").splitlines() if r.startswith("|")]
    assert len({r.count("|") for r in radky}) == 1


def test_prazdny_vzorek_se_zapise_pomlckou(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, replace(_radek(), vzorek_chyb=None, vzorek_celkem=None))
    bunky = [b.strip() for b in _datove(cesta.read_text(encoding="utf-8"))[0].strip("|").split("|")]
    assert bunky[5] == bunky[6] == "–"
    assert "„–“ = slepý vzorek byl prázdný" in cesta.read_text(encoding="utf-8")


def test_vysvetleni_kontrola_zmeneno_zahrnuje_vic_lidi_a_televizi(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, _radek())
    assert "uživatel určil jinou osobu nebo víc lidí / televizi" in cesta.read_text(encoding="utf-8")


def _skoro_sam(nahravka, chyb, celkem):
    return replace(_radek(nahravka), vzorek_chyb=chyb, vzorek_celkem=celkem, postup="skoro sám")


def test_horni_mez():
    # nulová chyba: 1 − 0,05^(1/30)
    assert round(denik_kvality.horni_mez(0, 30), 4) == 0.0950
    # jedna chyba z 24: p řeší (1−p)^24 + 24·p·(1−p)^23 = 0,05
    p = denik_kvality.horni_mez(1, 24)
    assert abs((1 - p) ** 24 + 24 * p * (1 - p) ** 23 - 0.05) < 1e-6
    with pytest.raises(ValueError):
        denik_kvality.horni_mez(0, 0)


STARA_HLAVICKA = (
    "# Deník kvality přepisů\n\nStarý úvod.\n\n"
    "| " + " | ".join(denik_kvality._SLOUPCE[:17]) + " |\n"
    "|" + "|".join(["---"] * 17) + "|\n"
)


def _stare_radky(nazvy):
    return "".join(
        f"| 2026-01-01 | {n} | 1,0 | 10 | 0 | 0 | 5 | 1 | 0 | 0 | 5 | 5 | 5 | 0 | 0 | 0 | 0 |\n" for n in nazvy
    )


def test_prevod_stareho_deniku(tmp_path, capsys):
    cesta = tmp_path / "denik.md"
    cesta.write_text(STARA_HLAVICKA + _stare_radky(["nahravka A", "nahravka B", "nahravka C"]), encoding="utf-8")
    assert denik_kvality.ma_radek(cesta, "nahravka B")
    zapis_radek(cesta, _radek("nahravka D"))
    assert "deník převeden na nový tvar" in capsys.readouterr().out
    text = cesta.read_text(encoding="utf-8")
    radky = _datove(text)
    assert len(radky) == 4
    bunky = [[b.strip() for b in r.strip("|").split("|")] for r in radky]
    assert all(len(b) == 19 for b in bunky)
    assert [b[17:] for b in bunky[:3]] == [["–", "ruční"]] * 3
    assert "| Jména automaticky | Postup |" in text
    assert "\n- Postup: ruční = ukázky" in text
    assert "Starý úvod" not in text
    for n in ("nahravka A", "nahravka C", "nahravka D"):
        assert denik_kvality.ma_radek(cesta, n)


def test_souhrn_jen_skoro_sam(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, replace(_radek("r1"), vzorek_chyb=5, vzorek_celkem=6))
    zapis_radek(cesta, replace(_radek("r2"), vzorek_chyb=4, vzorek_celkem=6))
    assert "zatím žádná nahrávka." in denik_kvality.souhrn(cesta)
    zapis_radek(cesta, _skoro_sam("s1", 0, 6))
    zapis_radek(cesta, _skoro_sam("s2", 1, 6))
    veta = denik_kvality.souhrn(cesta)
    assert "2 nahrávek, chyb 1 z 12 replik" in veta
    assert "Ve vzorku je chyba – o zmenšení stránky zatím nerozhodovat." in veta
    text = cesta.read_text(encoding="utf-8")
    souhrny = [r for r in text.splitlines() if r.startswith("Souhrn slepého vzorku")]
    assert souhrny == [veta]
    assert text.index(veta) < text.index("| Datum |")
    assert text.rstrip().splitlines()[-1].startswith("| ")


def test_souhrn_bez_chyby_chybi_jeste(tmp_path):
    cesta = tmp_path / "denik.md"
    zapis_radek(cesta, _skoro_sam("s1", 0, 6))
    veta = denik_kvality.souhrn(cesta)
    assert "chyb 0 z 6 replik" in veta
    assert "chybí ještě 24." in veta
    mez = 100 * (1 - 0.05 ** (1 / 6))  # nezávislý vzorec pro 0 chyb
    assert f"nejvýš {mez:.1f}".replace(".", ",") + " % (95 %)" in veta


def test_prevod_stareho_deniku_se_spatnym_radkem_nic_neprepise(tmp_path):
    cesta = tmp_path / "denik.md"
    spatny = "| 2026-01-01 | nahravka X | 1,0 | 10 | 0 | 0 | 5 | 1 | 0 | 0 | 5 | 5 | 5 | 0 | 0 | 0 |\n"
    cesta.write_bytes((STARA_HLAVICKA + _stare_radky(["nahravka A"]) + spatny).encode("utf-8"))
    pred = cesta.read_bytes()
    with pytest.raises(ValueError, match="řádek 8 má 16 buněk"):
        zapis_radek(cesta, _radek("nahravka D"))
    assert cesta.read_bytes() == pred

from pathlib import Path

import pytest

import jmena_auto
from jmena_auto import ma_kmen_jmena, normuj_slovo, polozky_slovniku, roztrid, slysel_vic

JMENA_MD = """# Slovníček jmen

Generuje skript, ručně neupravovat.

## Přezdívky
- **Benouš, Béňa** – Bohumil Novák (bohumil-novak.md)

## Žijící
- Alena Nováková
- Cyril Dvořák

## Předci
- Dora Malá

## Obce
- Nová Lhota
- Horní Ves
- Lhotka

## Jen ke schválení
- Zdeněk Tajný
- Kopec
"""

PREZDIVKY_MD = """# Přezdívky z rozhovorů

Ruční soubor. Tvar řádku: `- **Přezdívka** – Plné jméno (soubor osoby)`.

- **Dorka** – Dora Malá (dora-mala.md)
"""


def _slovniky(tmp_path: Path) -> list[Path]:
    jmena, prezdivky = tmp_path / "jmena.md", tmp_path / "prezdivky.md"
    jmena.write_text(JMENA_MD, encoding="utf-8")
    prezdivky.write_text(PREZDIVKY_MD, encoding="utf-8")
    return [jmena, prezdivky]


def test_normuj_slovo():
    assert normuj_slovo(" „Dvořák,“ ") == "dvorak"
    assert normuj_slovo("Žiľková.") == "zilkova"


def test_polozky_slovniku_osoby_obce_a_jen_ke_schvaleni(tmp_path):
    polozky = polozky_slovniku(_slovniky(tmp_path))
    for ano in ("Benouš, Béňa", "Benouš", "Béňa", "Bohumil Novák", "Bohumil", "Novák",
                "Alena Nováková", "Nováková", "Alena", "Cyril Dvořák", "Cyril", "Dora Malá", "Malá",
                "Nová Lhota", "Horní Ves", "Lhotka", "Dorka", "Dora"):
        assert ano in polozky, ano
    for ne in ("Lhota", "Nová", "Horní", "Ves", "Zdeněk Tajný", "Zdeněk", "Kopec",
               "Bohumil Novák (bohumil-novak.md)", "Slovníček", "Ruční", "Přezdívka"):
        assert ne not in polozky, ne


def test_ma_kmen_jmena_igoru():
    skutecna = {"Igor", "Igora"}
    assert ma_kmen_jmena("Igoru", skutecna)
    assert not ma_kmen_jmena("Pavel", skutecna)
    assert not ma_kmen_jmena("Evička", {"Eva"})  # jméno kratší než 4 znaky kmen nedává
    navrh = {"replika": 0, "puvodni": "Igoru", "nove": "Igora", "kritik": "PONECHAT"}
    auto, sporne, vyrazene = roztrid([navrh], {"Igora"}, set(), skutecna, set(), {0: True})
    assert auto == [] and vyrazene == []
    assert [s["puvodni"] for s in sporne] == ["Igoru"]
    assert "tvar skutečného jména" in sporne[0]["duvod"]


def test_slysel_vic_slovo_uz_v_textu():
    texty_okna = ["Jak se má Hedvika", "a byl tam Dvořák"]
    jednou = [{"slovo": "Hedvika", "start": 1.0, "konec": 1.3}, {"slovo": " Dvořák,", "start": 2.0, "konec": 2.4}]
    assert not slysel_vic(jednou, texty_okna, "Dvořák")
    dvakrat = jednou + [{"slovo": "dvorak.", "start": 3.0, "konec": 3.3}]
    assert slysel_vic(dvakrat, texty_okna, "Dvořák")
    viceslovne = [{"slovo": "Nová", "start": 1.0, "konec": 1.2}, {"slovo": "Lhota", "start": 1.2, "konec": 1.5}]
    assert slysel_vic(viceslovne, ["jeli do Lhota"], "Nová Lhota")
    assert not slysel_vic(list(reversed(viceslovne)), ["jeli"], "Nová Lhota")


def test_nikdy_automaticky_ze_souboru(tmp_path):
    s = tmp_path / "nikdy.txt"
    s.write_text("# příjmení, která jsou i obecná slova\nKovář\n\nHrádek\n", encoding="utf-8")
    assert jmena_auto.nacti_nikdy_automaticky(s) == frozenset({"Kovář", "Hrádek"})


def test_nikdy_automaticky_ze_souboru_po_nfc(tmp_path):
    s = tmp_path / "nikdy.txt"
    s.write_text("Kova\u0301r\u030c\n", encoding="utf-8")  # rozložený tvar (NFD)
    assert jmena_auto.nacti_nikdy_automaticky(s) == frozenset({"Kovář"})


def test_nikdy_automaticky_bez_souboru():
    assert jmena_auto.nacti_nikdy_automaticky(None) == frozenset()


def test_nikdy_automaticky_chybejici_soubor(tmp_path):
    chybi = tmp_path / "neni.txt"
    with pytest.raises(FileNotFoundError, match="neni.txt"):
        jmena_auto.nacti_nikdy_automaticky(chybi)


_NAVRH_KOVAR = {"replika": 0, "puvodni": "Kobář", "nove": "Kovář", "kritik": "PONECHAT"}


def test_jmeno_ze_seznamu_nejde_automaticky():
    auto, sporne, vyrazene = roztrid([_NAVRH_KOVAR], {"Kovář"}, set(), set(), {("Kobář", "Kovář")}, {0: True},
                                     nikdy=frozenset({"Kovář"}))
    assert auto == [] and vyrazene == []
    assert "nikdy" in sporne[0]["duvod"]
    assert jmena_auto.OKNO_WHISPERU == 2.0


def test_bez_seznamu_jde_totez_jmeno_automaticky():
    auto, sporne, vyrazene = roztrid([_NAVRH_KOVAR], {"Kovář"}, set(), set(), {("Kobář", "Kovář")}, {0: True},
                                     nikdy=frozenset())
    assert [a["nove"] for a in auto] == ["Kovář"] and sporne == [] and vyrazene == []


def _n(replika: int, puvodni: str, nove: str, kritik: str = "PONECHAT") -> dict:
    return {"replika": replika, "puvodni": puvodni, "nove": nove, "kritik": kritik}


def test_roztrid_vsechny_ctyri_podminky():
    polozky = {"Bohumil", "Alena", "Malá"}
    bezna = {"pes", "malá"}
    skutecna = {"Bohumil", "Alena", "Cyril"}
    dolozene = {("Xobumil", "Bohumil")}
    navrhy = [
        _n(0, "Hobumil", "Bohumil"),                # vše splněno → automaticky
        _n(1, "Hobumilem", "Bohumilem"),            # (1) nové není položka slovníčku
        _n(2, "Mala", "Malá"),                      # (1) nové je běžné slovo
        _n(3, "pes", "Alena"),                      # (2) původní je běžné slovo
        _n(4, "Cyril", "Bohumil"),                  # (2) původní je skutečné jméno
        _n(5, "Hobumil", "Bohumil", "VYŘADIT"),     # (3) kritik vyřadil → vyřazené
        _n(6, "Hobumil", "Bohumil"),                # (4) Whisper neslyšel a není doloženo
        _n(7, "Xobumil", "Bohumil"),                # (4) Whisper neslyšel, ale doloženo → automaticky
    ]
    slyseno = {0: True, 1: True, 2: True, 3: True, 4: True, 5: True, 6: False, 7: False}
    auto, sporne, vyrazene = roztrid(navrhy, polozky, bezna, skutecna, dolozene, slyseno)
    assert [a["replika"] for a in auto] == [0, 7]
    assert all(a["duvod"] for a in auto)
    duvody = {s["replika"]: s["duvod"] for s in sporne}
    assert set(duvody) == {1, 2, 3, 4, 6}
    assert "není položka slovníčku" in duvody[1]
    assert "běžné slovo" in duvody[2] and "„Malá“" in duvody[2]
    assert "původní" in duvody[3] and "běžné slovo" in duvody[3]
    assert "skutečné jméno" in duvody[4]
    assert "Whisper" in duvody[6]
    assert [v["replika"] for v in vyrazene] == [5]
    assert vyrazene[0]["duvod"]
    assert sporne[0]["kritik"] == "PONECHAT"  # záznam nese původní pole návrhu


def test_roztrid_jen_diakritika_dolozena_automaticky():
    skutecna = {"Dvořák", "František", "Františka", "Bohumil"}
    polozky = {"Dvořák", "František", "Bohumil"}
    navrhy = [_n(0, "Dvorak", "Dvořák"),        # jen diakritika, doloženo → automaticky
              _n(1, "Františky", "František"),  # skloňovaný tvar → na stránku
              _n(2, "Bohumile", "Bohumil")]     # skloňovaný tvar → na stránku
    auto, sporne, _ = roztrid(navrhy, polozky, set(), skutecna, {("Dvorak", "Dvořák")},
                              {0: False, 1: True, 2: True})
    assert [a["replika"] for a in auto] == [0]
    duvody = {s["replika"]: s["duvod"] for s in sporne}
    assert set(duvody) == {1, 2}
    assert "tvar skutečného jména" in duvody[1] and "tvar skutečného jména" in duvody[2]


def test_roztrid_prezdivka_malym_pismenem_nikdy_automaticky():
    auto, sporne, _ = roztrid([_n(0, "mamko", "mamka")], {"mamka"}, set(), set(), {("mamko", "mamka")}, {0: True})
    assert auto == [] and "přezdívka malým písmenem" in sporne[0]["duvod"]


def test_roztrid_nikdy_automaticky_i_odvozene_tvary():
    nikdy = frozenset({"Kovář", "Dvořák", "Lom"})
    for puvodni, nove in (("Kovařová", "Kovářová"), ("Dvořákovou", "Dvořáková"), ("Lom", "Lom")):
        auto, sporne, _ = roztrid([_n(0, puvodni + "x", nove)], {nove}, set(), set(), set(), {0: True}, nikdy)
        assert auto == [] and "nikdy" in sporne[0]["duvod"], nove


def test_roztrid_bez_verdiktu_chyba():
    with pytest.raises(ValueError, match="kritik"):
        roztrid([{"replika": 0, "puvodni": "A", "nove": "B"}], set(), set(), set(), set(), {0: True})
    with pytest.raises(ValueError, match="kritik"):
        roztrid([_n(0, "A", "B", "možná")], set(), set(), set(), set(), {0: True})

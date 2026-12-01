import json
import unicodedata

import pytest

import oprava_jmen as oj
from oprava_jmen import Navrh, Zkomolenina


def _slovnik(tmp_path, text):
    cesta = tmp_path / "z-nahravek.md"
    cesta.write_text(text, encoding="utf-8")
    return cesta


def test_nacti_slovnik_sekce(tmp_path):
    cesta = _slovnik(
        tmp_path,
        "# Doplňky z nahrávek\n\n"
        "- „Benouše“ → **Benouš** (Plaud, rozhovor 1, potvrdil uživatel)\n\n"
        "## Jen ke schválení\n\n"
        "- „hruška“ → **Hruška** (obec)\n\n"
        "<!-- mimo prompt -->\n\n"
        "- „Alenka“ → **Alena** (nemá se načíst)\n"
        "- tady už tvar nikdo nekontroluje\n",
    )
    assert oj.nacti_slovnik(cesta) == [
        Zkomolenina("Benouše", "Benouš", True, "Plaud, rozhovor 1, potvrdil uživatel"),
        Zkomolenina("hruška", "Hruška", False, "obec"),
    ]


@pytest.mark.parametrize(
    "nadpis",
    ["## Jen ke schválení (shoda s běžným slovem)", "# Jen ke schválení", "### Jen ke schválení"],
)
def test_nadpis_jen_ke_schvaleni_v_jinem_tvaru(tmp_path, nadpis):
    cesta = _slovnik(tmp_path, f"# S\n\n- „Benouše“ → **Benouš** (z)\n\n{nadpis}\n\n- „hruška“ → **Hruška** (z)\n")
    assert [z.automaticky for z in oj.nacti_slovnik(cesta)] == [True, False]


def test_dalsi_nadpis_po_jen_ke_schvaleni_neprepne_zpet(tmp_path):
    cesta = _slovnik(
        tmp_path,
        "# S\n\n## Jen ke schválení\n\n- „hruška“ → **Hruška** (z)\n\n## Obce\n\n- „Hruškou“ → **Hruška** (z)\n",
    )
    assert [z.automaticky for z in oj.nacti_slovnik(cesta)] == [False, False]


def test_spatny_radek(tmp_path):
    cesta = _slovnik(tmp_path, "# Slovníček\n\n- „Benouše“ → **Benouš** (zdroj)\n- „Alenka“ → Alena (bez tučného)\n")
    with pytest.raises(ValueError, match="řádek 4"):
        oj.nacti_slovnik(cesta)


@pytest.mark.parametrize(
    "radek",
    [
        "  - „Alenka“ → Alena (odsazená bez tučného)",
        "* Alenka → Alena",
        "„Alenka“ → **Alena** bez zdroje",
        "-Alenka",
    ],
)
def test_spatny_radek_jineho_tvaru(tmp_path, radek):
    cesta = _slovnik(tmp_path, f"# Slovníček\n<!-- poznámka → nic -->\n{radek}\n")
    with pytest.raises(ValueError, match="řádek 3"):
        oj.nacti_slovnik(cesta)


def test_odsazena_a_hvezdickova_odrazka_projde(tmp_path):
    cesta = _slovnik(tmp_path, "# S\nVolný text.\n  - „Alenka“ → **Alena** (z)\n* „Benouše“ → **Benouš** (z)\n")
    assert [z.chybne for z in oj.nacti_slovnik(cesta)] == ["Alenka", "Benouše"]


def test_nfd_text_i_slovnik(tmp_path):
    def nfd(s):
        return unicodedata.normalize("NFD", s)

    cesta = _slovnik(tmp_path, nfd("# S\n\n- „Benouše“ → **Benouš** (z)\n"))
    slovnik = oj.nacti_slovnik(cesta)
    assert slovnik == [Zkomolenina("Benouše", "Benouš", True, "z")]
    vstup = [nfd("Přišel Benouše.")]
    texty, nahrady = oj.nahrad_dolozene(vstup, [Zkomolenina(nfd("Benouše"), nfd("Benouš"), True, "z")], set())
    assert texty == ["Přišel Benouš[G]."]
    assert oj.vrat_nahrady(texty, nahrady) == [unicodedata.normalize("NFC", vstup[0])]
    assert oj.aplikuj_navrhy(vstup, [Navrh(0, nfd("Benouše"), nfd("Benouš"))]) == ["Přišel Benouš[G]."]
    assert oj.bezna_slova([nfd("kůň kůň")]) == {"kůň"}
    assert len(oj.kontrola_slovniku([Zkomolenina(nfd("kůň"), "Kůň", True, "z")], {"kůň"})) == 1


def test_kontrola_dve_opravy_tehoz():
    slovnik = [Zkomolenina("Alenka", "Alena", True, "z"), Zkomolenina("Alenka", "Alžběta", True, "z")]
    chyby = oj.kontrola_slovniku(slovnik, set())
    assert len(chyby) == 1
    assert "dvě různé opravy" in chyby[0]


def test_kontrola_retez():
    slovnik = [Zkomolenina("Benouše", "Benouš", True, "z"), Zkomolenina("Benouš", "Benuš", True, "z")]
    chyby = oj.kontrola_slovniku(slovnik, set())
    assert len(chyby) == 1
    assert "řetěz" in chyby[0]


def test_nahrada_cele_slovo():
    slovnik = [Zkomolenina("Benouš", "Benuš", True, "z")]
    vstup = ["Benoušek přišel, Benouš ne."]
    texty, nahrady = oj.nahrad_dolozene(vstup, slovnik, set())
    assert texty == ["Benoušek přišel, Benuš[G] ne."]
    assert len(nahrady) == 1


def test_hranice_slova_s_diakritikou():
    slovnik = [Zkomolenina("Benouš", "Benuš", True, "z")]
    texty, nahrady = oj.nahrad_dolozene(["s Benoušem a Benouš, Benoušům, žBenouš"], slovnik, set())
    assert texty == ["s Benoušem a Benuš[G], Benoušům, žBenouš"]
    assert nahrady == [oj.Nahrada(0, 13, "Benouš", "Benuš")]


def test_rozlisuje_velikost_pismen():
    slovnik = [Zkomolenina("Benouše", "Benouš", True, "z")]
    texty, nahrady = oj.nahrad_dolozene(["benouše Benouše"], slovnik, set())
    assert texty == ["benouše Benouš[G]"]


def test_bezne_slovo_se_nenahrazuje():
    slovnik = [Zkomolenina("kůň", "Kůň", True, "z")]
    vstup = ["Ten kůň stál u kůň."]
    texty, nahrady = oj.nahrad_dolozene(vstup, slovnik, {"kůň"})
    assert texty == vstup
    assert nahrady == []
    assert len(oj.kontrola_slovniku(slovnik, {"kůň"})) == 1


def test_jen_ke_schvaleni_se_nenahrazuje():
    slovnik = [Zkomolenina("Hruškou", "Hruška", False, "obec")]
    texty, nahrady = oj.nahrad_dolozene(["jeli Hruškou"], slovnik, set())
    assert texty == ["jeli Hruškou"]
    assert nahrady == []
    assert oj.kontrola_slovniku(slovnik, {"hruška", "hruškou"}) == []


def test_viceslovne_jmeno_po_slovech():
    slovnik = [Zkomolenina("Karla Vrapce", "Karel Vrabec", True, "z")]
    chyby = oj.kontrola_slovniku(slovnik, {"vrabec"})
    assert len(chyby) == 1
    assert "vrabec" in chyby[0]


def test_viceslovna_zkomolenina_s_beznym_slovem_se_nenahrazuje():
    slovnik = [Zkomolenina("kůň Alena", "Alena", True, "z")]
    vstup = ["a kůň Alena šla"]
    texty, nahrady = oj.nahrad_dolozene(vstup, slovnik, {"kůň"})
    assert texty == vstup
    assert nahrady == []


def test_vraceni_nahrad_dava_vstup():
    slovnik = [
        Zkomolenina("Benouše", "Benouš", True, "z"),
        Zkomolenina("Alenka", "Alena", True, "z"),
    ]
    vstup = ["Dobrý den.", "Alenka a Benouše šli s Benoušem.", "Nic tu není."]
    texty, nahrady = oj.nahrad_dolozene(vstup, slovnik, set())
    assert texty[1] == "Alena[G] a Benouš[G] šli s Benoušem."
    assert [(n.replika, n.zacatek) for n in nahrady] == [(1, 0), (1, 11)]
    for n in nahrady:
        assert texty[n.replika][n.zacatek : n.zacatek + len(n.nove) + 3] == n.nove + "[G]"
    assert oj.vrat_nahrady(texty, nahrady) == vstup


def test_vraceni_nesedi_na_text_hlasi_chybu():
    with pytest.raises(ValueError):
        oj.vrat_nahrady(["Alena přišla"], [oj.Nahrada(0, 0, "Alenka", "Alena")])


def test_aplikuj_navrh():
    texty = oj.aplikuj_navrhy(["Benoušek a Benouše a Benouše"], [Navrh(0, "Benouše", "Benouš")])
    assert texty == ["Benoušek a Benouš[G] a Benouše"]


def test_aplikuj_navrh_chybi_puvodni():
    with pytest.raises(ValueError):
        oj.aplikuj_navrhy(["Benoušek přišel"], [Navrh(0, "Benouš", "Benuš")])


def test_bezna_slova():
    texty = ["Kůň a kůň.", "Alena má koně a kůň", "jednou"]
    assert oj.bezna_slova(texty) == {"kůň", "a"}
    assert oj.bezna_slova(texty, min_vyskytu=1) == {"kůň", "a", "má", "koně", "jednou"}


def test_nacti_jmena_slova_s_velkym_pismenem_nfc(tmp_path):
    cesta = tmp_path / "jmena.md"
    cesta.write_text(unicodedata.normalize("NFD", "# Předci\n\n- Hedvika Nováková (* 1950), dcera\n- obec Lhůta\n"),
                     encoding="utf-8")
    assert oj.nacti_jmena([cesta]) == {"Předci", "Hedvika", "Nováková", "Lhůta"}


def test_kontrola_leva_strana_je_skutecne_jmeno():
    slovnik = [Zkomolenina("Hedvika", "Hedvička", True, "z")]
    assert oj.kontrola_slovniku(slovnik, set()) == []
    chyby = oj.kontrola_slovniku(slovnik, set(), {"Hedvika", "Nováková"})
    assert len(chyby) == 1
    assert "„Hedvika“ je skutečné jméno/slovo" in chyby[0] and oj.JEN_KE_SCHVALENI in chyby[0]


def test_kontrola_skutecne_jmeno_po_slovech_a_bez_velikosti_pismen():
    slovnik = [Zkomolenina("pane Novákovou", "paní Nováková", True, "z")]
    chyby = oj.kontrola_slovniku(slovnik, set(), {unicodedata.normalize("NFD", "Novákovou")})
    assert len(chyby) == 1 and "„Novákovou“" in chyby[0]
    assert oj.kontrola_slovniku([Zkomolenina("hedvika", "Hedvička", True, "z")], set(), {"Hedvika"}) != []


def test_kontrola_skutecne_jmeno_vpravo_ani_jen_ke_schvaleni_nevadi():
    slovnik = [Zkomolenina("Hedvička", "Hedvika", True, "z"), Zkomolenina("Hedvika", "Hedvička", False, "z")]
    assert oj.kontrola_slovniku(slovnik, set(), {"Hedvika"}) == []


def test_preskocene_hlasi_automatickou_polozku_s_beznym_slovem():
    slovnik = [Zkomolenina("Kůň", "Kuna", True, "z"), Zkomolenina("Kůň", "Kuna", True, "jiný zdroj"),
               Zkomolenina("Alenka", "Alena", True, "z"), Zkomolenina("Vrabec", "Vrabcová", False, "z"),
               Zkomolenina("Sova", "Sovová", True, "z")]
    texty = ["Kůň a kůň.", "kůň Alenka", "Kůň vrabec vrabec"]
    bezna = oj.bezna_slova(texty) | {"sova"}
    # „kůň“ malým písmenem: 1× v první a 1× ve druhé replice; Sova v textu není, Vrabec není automatický
    assert oj.preskocene(texty, slovnik, bezna) == [oj.Preskok("Kůň", "Kuna", 2)]
    vystup, nahrady = oj.nahrad_dolozene(texty, slovnik, bezna)
    assert [n.puvodni for n in nahrady] == ["Alenka"]


def test_cli_kontrola_jmena(tmp_path, capsys):
    slovnik = _slovnik(tmp_path, "# S\n\n- „Hedvika“ → **Hedvička** (z)\n\n## Jen ke schválení\n")
    prepis = tmp_path / "prepis.json"
    prepis.write_text(json.dumps([{"text": "Hedvika přišla"}], ensure_ascii=False), encoding="utf-8")
    jmena = tmp_path / "jmena.md"
    jmena.write_text("# Jména\n\n- Hedvika Nováková\n", encoding="utf-8")
    prezdivky = tmp_path / "prezdivky.md"
    prezdivky.write_text("- Bobina = Bohumila\n", encoding="utf-8")
    assert oj.main(["oprava_jmen.py", "kontrola", str(slovnik), str(prepis)]) == 0
    capsys.readouterr()
    assert oj.main(["oprava_jmen.py", "kontrola", str(slovnik), str(prepis),
                    "--jmena", str(prezdivky), str(jmena)]) == 1
    assert "„Hedvika“ je skutečné jméno/slovo" in capsys.readouterr().out
    assert oj.main(["oprava_jmen.py", "kontrola", str(slovnik), str(prepis), "--jmena", ""]) == 2


def test_cli_kontrola_plaud_transakce_a_bezna_slova_pres_vsechny_soubory(tmp_path, capsys):
    slovnik = _slovnik(tmp_path, "# S\n\n- „Kůň“ → **Kuna** (z)\n")
    transakce = tmp_path / "plaud-transaction.json"
    transakce.write_text(json.dumps([{"start_time": 0, "end_time": 900, "content": "a kůň",
                                      "original_speaker": "Speaker 1"}], ensure_ascii=False), encoding="utf-8")
    prepis = tmp_path / "prepis.json"
    prepis.write_text(json.dumps([{"i": 0, "start": 0.0, "osoba": "A", "znacka": "", "text": "Kůň stál"}],
                                 ensure_ascii=False), encoding="utf-8")
    # „kůň“ malým písmenem je v každém souboru jen jednou – běžné slovo až po sečtení obou
    assert oj.main(["oprava_jmen.py", "kontrola", str(slovnik), str(transakce)]) == 0
    assert oj.main(["oprava_jmen.py", "kontrola", str(slovnik), str(prepis)]) == 0
    transakce2 = tmp_path / "plaud-transaction-2.json"
    transakce2.write_text(json.dumps([{"content": "kůň"}], ensure_ascii=False), encoding="utf-8")
    capsys.readouterr()
    assert oj.main(["oprava_jmen.py", "kontrola", str(slovnik), str(transakce), str(transakce2)]) == 1
    assert "běžné slovo „kůň“" in capsys.readouterr().out


def test_cli_kontrola(tmp_path, capsys):
    slovnik = _slovnik(tmp_path, "# S\n\n- „kůň“ → **Kůň** (z)\n- „Alenka“ → **Alena** (z)\n")
    prepis = tmp_path / "prepis.json"
    prepis.write_text(json.dumps([{"text": "kůň a kůň"}, {"text": "Alenka"}], ensure_ascii=False), encoding="utf-8")
    assert oj.main(["oprava_jmen.py", "kontrola", str(slovnik), str(prepis)]) == 1
    assert "kůň" in capsys.readouterr().out
    prepis.write_text(json.dumps([{"text": "Alenka"}], ensure_ascii=False), encoding="utf-8")
    assert oj.main(["oprava_jmen.py", "kontrola", str(slovnik), str(prepis)]) == 0

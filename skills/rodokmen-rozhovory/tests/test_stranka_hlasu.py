import subprocess
from pathlib import Path

import pytest

from mluvci import NEOSOBY
from stranka_hlasu import (_VOLBY_NAVIC, Polozka, html_skupin, html_stranky, nacti_vysledek, rozdel_vysledek,
                           vyrez_audio)

OSOBY = ["Alena", "Benouš"]


def _polozka(i=1, text="Ahoj", navrh=None):
    return Polozka(id=i, nadpis=f"ukázka {i}", text=text, navrh=navrh, soubor=f"v{i:02d}.mp3")


def test_html_escapuje_text():
    html = html_stranky("T", "úvod", [_polozka(text="<b>&")], OSOBY, "klic")
    assert "&lt;b&gt;&amp;" in html
    assert "<b>&" not in html


def test_html_bez_navrhu_neukazuje_navrh():
    html = html_stranky("T", "úvod", [_polozka(navrh=None)], OSOBY, "klic")
    assert "návrh:" not in html


def test_html_s_navrhem_ho_ukaze_escapovany():
    html = html_stranky("T", "úvod", [_polozka(navrh="<Alena>")], OSOBY, "klic")
    assert "návrh: &lt;Alena&gt;" in html


def test_html_ma_volby_audio_a_tmavy_rezim():
    html = html_stranky("T", "úvod", [_polozka(1), _polozka(2)], OSOBY, "klic")
    assert html.count('<audio controls preload="none"') == 2
    for volba in OSOBY + ["televize / rádio", "víc lidí", "nevím"]:
        assert f'value="{volba}"' in html
    assert ':root:not([data-theme="light"])' in html
    assert "prefers-color-scheme" in html
    assert "Zkopírovat výsledek" in html


def _skript(html: str) -> str:
    zacatek = html.index("<script>") + len("<script>")
    return html[zacatek:html.index("</script>")]


def test_skript_nema_syntaktickou_chybu(tmp_path):
    html = html_stranky('Titulek "s uvozovkami"', "úvod", [_polozka(1), _polozka(2)], OSOBY, "klic")
    js = tmp_path / "s.js"
    js.write_text(_skript(html), encoding="utf-8")
    r = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_titulek_v_skriptu_nezavre_script():
    html = html_stranky("</script><b>", "úvod", [_polozka()], OSOBY, "klic")
    assert html.count("</script>") == 1


def test_nacti_vysledek_bezne():
    text = "Vzory:\n1 Alena\n2 -\n3 jiný: Emil\n\n4 víc lidí"
    assert nacti_vysledek(text, {1, 2, 3, 4}, OSOBY) == {1: "Alena", 3: "Emil", 4: "víc lidí"}


def test_nacti_vysledek_tvar_ktery_vyrabi_stranka():
    # tvar podle hotovo() ve skriptu (sestaveno ručně, skript se zde nespouští)
    titulek = "Ukázky hlasů"
    volby = {1: "Alena", 2: "-", 3: "jiný: Emil", 4: "televize / rádio", 5: "Benouš"}
    text = f"{titulek}:\n" + "\n".join(f"{i} {v}" for i, v in volby.items())
    assert nacti_vysledek(text, set(volby), OSOBY) == {
        1: "Alena", 3: "Emil", 4: "televize / rádio", 5: "Benouš"}


def test_nacti_vysledek_vraci_tvar_z_osob():
    assert nacti_vysledek("1 benous", {1}, OSOBY) == {1: "Benouš"}


def test_nacti_vysledek_preklep():
    with pytest.raises(ValueError, match="neznámá volba"):
        nacti_vysledek("1 Alenna", {1}, OSOBY)


def test_nacti_vysledek_radek_bez_mezery():
    with pytest.raises(ValueError, match="Řádek 1: čekám"):
        nacti_vysledek("4víc lidí", {4}, OSOBY)


def test_nacti_vysledek_prazdny_jiny():
    with pytest.raises(ValueError):
        nacti_vysledek("1 jiný: ", {1}, OSOBY)


def test_nacti_vysledek_neznamy_id():
    with pytest.raises(ValueError):
        nacti_vysledek("9 Alena", {1}, OSOBY)


def test_nacti_vysledek_dvakrat_stejne_id():
    with pytest.raises(ValueError):
        nacti_vysledek("1 Alena\n1 Benouš", {1}, OSOBY)


def _ticho(tmp_path: Path) -> Path:
    zdroj = tmp_path / "ticho.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    "anullsrc=r=16000:cl=mono", "-t", "2", str(zdroj)], check=True)
    return zdroj


def _ffprobe(soubor: Path, vec: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", vec, "-of", "csv=p=0", str(soubor)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def test_vyrez_audio(tmp_path: Path):
    cil = tmp_path / "v01.mp3"
    vyrez_audio(_ticho(tmp_path), 0.5, 1.0, cil)
    assert cil.stat().st_size > 0
    assert _ffprobe(cil, "format=duration") == pytest.approx(1.1, abs=0.06)
    assert _ffprobe(cil, "stream=channels") == 1


def test_vyrez_audio_zacatek_nejmene_nula(tmp_path: Path):
    cil = tmp_path / "v02.mp3"
    vyrez_audio(_ticho(tmp_path), 0.1, 0.5, cil)
    # začátek 0 (ne -0,2) a konec 0,8 s -> 0,8 s
    assert _ffprobe(cil, "format=duration") == pytest.approx(0.8, abs=0.06)


def test_vyrez_audio_nepredava_zaporny_ss(tmp_path: Path, monkeypatch):
    # ffmpeg zápornou hodnotu -ss tiše ořízne sám, délka výřezu se proto nedá odlišit; hlídám argument
    volani = []

    def falesne_run(prikaz, **kw):
        volani.append(prikaz)
        return subprocess.CompletedProcess(prikaz, 0, "", "")

    monkeypatch.setattr(subprocess, "run", falesne_run)
    vyrez_audio(tmp_path / "a.wav", 0.1, 0.5, tmp_path / "o.mp3")
    prikaz = volani[0]
    assert float(prikaz[prikaz.index("-ss") + 1]) == 0.0
    assert float(prikaz[prikaz.index("-t") + 1]) == pytest.approx(0.8)


def test_volby_navic_jsou_neosoby():
    assert set(_VOLBY_NAVIC) == set(NEOSOBY)


def test_nacti_vysledek_hlavicka_s_cislem():
    assert nacti_vysledek("3 nahrávky:\n1 Alena", {1}, OSOBY) == {1: "Alena"}


SCHVALENI = ["schválit", "zamítnout"]


def test_html_jen_volby_bez_neosob_a_pole_jiny(tmp_path):
    html = html_stranky("Oprava jmen", "úvod", [_polozka(1, navrh="Benouše → Benouš")], SCHVALENI, "klic",
                        jen_volby=True)
    for volba in SCHVALENI:
        assert f'value="{volba}"' in html
    for neosoba in NEOSOBY:
        assert f'value="{neosoba}"' not in html
    assert 'type="text"' not in html and "jiný:" not in html.split("<script>")[0]
    assert "návrh: Benouše → Benouš" in html
    js = tmp_path / "s.js"
    js.write_text(_skript(html), encoding="utf-8")
    assert subprocess.run(["node", "--check", str(js)], capture_output=True).returncode == 0


def test_html_vychozi_chovani_ma_neosoby_a_pole_jiny():
    html = html_stranky("T", "úvod", [_polozka(1)], OSOBY, "klic")
    assert all(f'value="{n}"' in html for n in NEOSOBY)
    assert html.count('type="text"') == 1


def test_nacti_vysledek_jen_volby():
    assert nacti_vysledek("Oprava jmen:\n1 schválit\n2 zamítnout\n3 -", {1, 2, 3}, SCHVALENI,
                          jen_volby=True) == {1: "schválit", 2: "zamítnout"}
    assert nacti_vysledek("1 schvalit", {1}, SCHVALENI, jen_volby=True) == {1: "schválit"}
    for radek in ["1 nevím", "1 víc lidí", "1 televize / rádio", "1 jiný: Alena"]:
        with pytest.raises(ValueError, match="neznámá volba"):
            nacti_vysledek(radek, {1}, SCHVALENI, jen_volby=True)
    assert nacti_vysledek("1 nevím", {1}, SCHVALENI) == {1: "nevím"}  # výchozí chování beze změny


def _sekce_html(html: str, i: int) -> str:
    zacatek = html.index(f'<section data-i="{i}">')
    return html[zacatek:html.index("</section>", zacatek)]


def test_html_skupin_nadpisy_a_volby_polozky(tmp_path):
    jmeno = Polozka(id=3, nadpis="3. [00:05]", text="Cyryl", navrh="Cyryl → Cyril", soubor="j03.mp3",
                    volby=tuple(SCHVALENI))
    skupiny = [("Neznámé hlasy", [_polozka(1)]), ("Prázdná skupina", []),
               ("Slepý vzorek", [_polozka(2)]), ("Sporná jména", [jmeno])]
    html = html_skupin("Kontrola mluvčích abc", "úvod", skupiny, OSOBY, "klic-1")
    assert html.count('<h2 class="skupina">') == 3
    assert "Prázdná skupina" not in html
    poradi = [html.index(t) for t in ('<h2 class="skupina">Neznámé hlasy</h2>', '<section data-i="1">',
                                      '<h2 class="skupina">Slepý vzorek</h2>', '<section data-i="2">',
                                      '<h2 class="skupina">Sporná jména</h2>', '<section data-i="3">')]
    assert poradi == sorted(poradi)
    osoba = _sekce_html(html, 1)
    for volba in OSOBY + _VOLBY_NAVIC:
        assert f'value="{volba}"' in osoba
    assert 'type="text"' in osoba
    sporne = _sekce_html(html, 3)
    assert 'value="schválit"' in sporne and 'value="zamítnout"' in sporne
    assert "Alena" not in sporne and "nevím" not in sporne and 'type="text"' not in sporne
    assert "návrh: Cyryl → Cyril" in sporne
    assert 'const KLIC="klic-1",TITULEK="Kontrola mluvčích abc"' in html
    js = tmp_path / "s.js"
    js.write_text(_skript(html), encoding="utf-8")
    assert subprocess.run(["node", "--check", str(js)], capture_output=True).returncode == 0


def test_html_stranky_polozka_s_volbami_jen_ty_volby():
    html = html_stranky("T", "úvod", [_polozka(1), Polozka(2, "2", "t", None, "j02.mp3", volby=("ano",))],
                        OSOBY, "klic")
    assert 'value="ano"' in _sekce_html(html, 2) and 'value="Alena"' not in _sekce_html(html, 2)
    assert html.count('type="text"') == 1


def test_rozdel_vysledek():
    text = "Kontrola mluvčích abc:\n1 Alena\n\n2 jiný: Cyril\n3 schválit\n4 -\n"
    mluvci_cast, jmena_cast = rozdel_vysledek(text, {1, 2}, {3, 4})
    assert mluvci_cast == "Kontrola mluvčích abc:\n1 Alena\n2 jiný: Cyril\n"
    assert jmena_cast == "Kontrola mluvčích abc:\n3 schválit\n4 -\n"
    assert nacti_vysledek(mluvci_cast, {1, 2}, OSOBY) == {1: "Alena", 2: "Cyril"}
    assert nacti_vysledek(jmena_cast, {3, 4}, SCHVALENI, jen_volby=True) == {3: "schválit"}
    assert rozdel_vysledek("1 Alena\n", {1}, set()) == ("1 Alena\n", "")
    with pytest.raises(ValueError, match="číslo 5"):
        rozdel_vysledek("Kontrola mluvčích abc:\n1 Alena\n5 schválit\n", {1, 2}, {3, 4})
    with pytest.raises(ValueError, match="Řádek 2"):
        rozdel_vysledek("Kontrola mluvčích abc:\nAlena\n", {1}, {3})

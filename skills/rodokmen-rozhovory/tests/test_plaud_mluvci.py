import json
import subprocess
from pathlib import Path

import numpy as np

import mluvci
import plaud_mluvci
import regrese_mluvci
from banka import nacti_banku, pridej_do_banky
from otisky import nacti_otisky, uloz_otisky
from plaud_mcp import META, TRANSAKCE, Replika, nacti_repliky
from stranka_hlasu import rozdel_vysledek

A = [1.0, 0.0, 0.0]
B = [0.0, 1.0, 0.0]
C = [0.0, 0.0, 1.0]
NAN = [float("nan")] * 3

# (osoba, start s, délka s, otisk); repliky se smí překrývat, audio má 15 s
REPLIKY = [
    ("Alena", 0.0, 3.5, A), ("Alena", 1.0, 3.5, A), ("Alena", 2.0, 3.5, A),
    ("Alena", 3.0, 3.5, A), ("Alena", 4.0, 3.5, A), ("Alena", 5.0, 2.0, A),
    ("Benouš", 7.0, 3.5, B), ("Benouš", 8.0, 3.5, B), ("Benouš", 9.0, 3.5, B),
    ("Benouš", 10.0, 3.5, B), ("Benouš", 11.0, 3.5, B), ("Benouš", 14.0, 0.5, NAN),
]
SLEDOVANA = 10  # konkrétní replika Benouše, která se nikdy nepotvrdí
ID_PLAUDU = "of_test123"


def _otisk(zaklad, k):
    if np.isnan(zaklad).any():
        return np.asarray(zaklad)
    v = np.asarray(zaklad) + np.random.default_rng(k).uniform(-0.05, 0.05, 3)
    return v / np.linalg.norm(v)


def _nahravka(tmp_path: Path, plaud_benouse: str = "Speaker 2", navic=(), meta: dict | None = None,
              zaklad=REPLIKY, ffmpeg: bool = True) -> Path:
    """navic: (plaud, start, délka, otisk) – repliky mluvčího, který není Alena ani Benouš.
    ffmpeg=False: místo ticha jen prázdný soubor audia (test pak podvrhne `vyrez_audio`)."""
    radky = [(s, d, v, "Speaker 1" if osoba == "Alena" else plaud_benouse, f"{osoba}")
             for osoba, s, d, v in zaklad] + [(s, d, v, plaud, plaud) for plaud, s, d, v in navic]
    slozka = tmp_path / "2026-01-01-test"
    slozka.mkdir()
    seznam = [{"start_time": round(s * 1000), "end_time": round((s + d) * 1000),
               "content": f"replika {i} {kdo}", "original_speaker": plaud}
              for i, (s, d, _, plaud, kdo) in enumerate(radky)]
    (slozka / TRANSAKCE).write_text(json.dumps(seznam, ensure_ascii=False), encoding="utf-8")
    if meta is not None:
        (slozka / META).write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    uloz_otisky(slozka, np.array([_otisk(v, i) for i, (_, _, v, _, _) in enumerate(radky)]))
    if not ffmpeg:
        (slozka / "audio-plaud.wav").write_bytes(b"")
        return slozka
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    "anullsrc=r=16000:cl=mono", "-t", "15", str(slozka / "audio-plaud.wav")], check=True)
    return slozka


def _ukazky(slozka: Path) -> list[dict]:
    return json.loads((slozka / "ukazky.json").read_text(encoding="utf-8"))["ukazky"]


def _vysledek(tmp_path: Path, nazev: str, titulek: str, radky: list[str]) -> Path:
    cesta = tmp_path / nazev
    cesta.write_text(titulek + ":\n" + "\n".join(radky) + "\n", encoding="utf-8")
    return cesta


def _odpoved_vzoru(u: dict, jen_alena: bool = False) -> str:
    osoba = REPLIKY[u["i"]][0] if u["i"] < len(REPLIKY) else None
    if osoba is None or u["i"] == SLEDOVANA or (jen_alena and osoba != "Alena"):
        return f"{u['id']} -"
    return f"{u['id']} {osoba}"


def _cli(*argy: str) -> int:
    return plaud_mluvci.main(["plaud_mluvci.py", *argy])


def _vzory_a_prirad(tmp_path: Path, slozka: Path, *navic: str) -> int:
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš") == 0
    vys = _vysledek(tmp_path, "vzory.txt", "Vzory hlasů", [_odpoved_vzoru(u) for u in _ukazky(slozka)])
    return _cli("prirad", str(slozka), "--vysledek", str(vys), *navic)


def _datove_radky(denik: Path) -> list[str]:
    return [r for r in denik.read_text(encoding="utf-8").splitlines()
            if r.startswith("| ") and not r.startswith("| Datum")]


def test_tok_vytvori_prepis_banku_a_denik(tmp_path, capsys):
    slozka = _nahravka(tmp_path)
    banka, denik = tmp_path / "banka", tmp_path / "denik.md"
    banka.mkdir()

    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš", "--banka", str(banka)) == 0
    assert (slozka / "vzory" / "index.html").exists()
    ukazky = _ukazky(slozka)
    assert {u["id"] for u in ukazky} == set(range(1, len(ukazky) + 1))
    assert all((slozka / "vzory" / f"v{u['id']:02d}.mp3").exists() for u in ukazky)
    assert "návrh:" not in (slozka / "vzory" / "index.html").read_text(encoding="utf-8")

    vys1 = _vysledek(tmp_path, "vzory.txt", "Vzory hlasů", [_odpoved_vzoru(u) for u in ukazky])
    assert _cli("prirad", str(slozka), "--vysledek", str(vys1), "--banka", str(banka)) == 0
    assert (slozka / "kontrola" / "index.html").exists()
    kontrola = json.loads((slozka / "kontrola" / "kontrola.json").read_text(encoding="utf-8"))
    prirazeni = json.loads((slozka / "prirazeni.json").read_text(encoding="utf-8"))
    assert len(prirazeni) == len(REPLIKY)
    assert prirazeni[SLEDOVANA]["osoba"] == "Benouš" and not prirazeni[SLEDOVANA]["potvrzeno"]
    assert "banka_osoba" in prirazeni[0]

    # dvě nepotvrzené repliky Aleny na stránce kontroly: uživatel u jedné „víc lidí“, u druhé „nevím“
    # (krátká nahrávka: repliky jsou v slepém vzorku, stránka rizikových je prázdná)
    mapa = {int(k): v for k, v in kontrola["mapa"].items()}
    ids = kontrola["rizikove"] + kontrola["vzorek"]
    alena = [k for k in ids if REPLIKY[mapa[k]][0] == "Alena"]
    vic_lidi, nevim = alena[0], alena[1]
    odpovedi = {vic_lidi: "víc lidí", nevim: "nevím"}
    vys2 = _vysledek(tmp_path, "kontrola.txt", "Kontrola mluvčích", [f"{k} {odpovedi.get(k, '-')}" for k in ids])
    argy = ("dokonci", str(slozka), "--vysledek", str(vys2), "--banka", str(banka), "--denik", str(denik))
    assert _cli(*argy) == 0

    radky = (slozka / "prepis.md").read_text(encoding="utf-8").splitlines()

    def radek(i):
        return next(r for r in radky if f"replika {i} " in r)

    assert radek(SLEDOVANA).startswith("**[00:")
    assert "Benouš:" in radek(SLEDOVANA) and "(?)" not in radek(SLEDOVANA)
    assert "Benouš (?):" in radek(11)
    assert "] víc lidí:**" in radek(mapa[vic_lidi])
    assert "] Alena (?):**" in radek(mapa[nevim])
    prepis_json = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    assert [p["text"] for p in prepis_json] == [f"replika {i} {o}" for i, (o, _, _, _) in enumerate(REPLIKY)]
    alena_banka = json.loads((banka / "alena.json").read_text(encoding="utf-8"))
    assert {o["nahravka"] for o in alena_banka["otisky"]} == {slozka.name}  # bez meta = název složky
    datove = _datove_radky(denik)
    assert len(datove) == 1 and f"| {slozka.name} |" in datove[0]

    capsys.readouterr()
    assert _cli(*argy) == 1
    assert "už má řádek pro nahrávku" in capsys.readouterr().err
    assert len(_datove_radky(denik)) == 1


def test_nahravka_meta_s_meta_i_bez(tmp_path):
    bez = tmp_path / "slozka-a"
    bez.mkdir()
    assert plaud_mluvci.nahravka_meta(bez) == ("slozka-a", "slozka-a")
    s = tmp_path / "slozka-b"
    s.mkdir()
    (s / META).write_text(json.dumps({"id": ID_PLAUDU, "name": "Rozhovor 1"}), encoding="utf-8")
    assert plaud_mluvci.nahravka_meta(s) == (ID_PLAUDU, "Rozhovor 1")
    (s / META).write_text(json.dumps({"id": None}), encoding="utf-8")
    assert plaud_mluvci.nahravka_meta(s) == ("slozka-b", "slozka-b")


def test_radek_deniku_pocita_vzorek_a_kontrolu():
    rep = [Replika(i=i, start=10.0 * i, konec=10.0 * i + 6.0, text="x", plaud="Speaker 1") for i in range(7)]
    osoby = ["Alena", "Alena", "Benouš", "Alena", "neznámý hlas", "Benouš", "Alena"]
    banka = ["Alena", "Benouš", "Benouš", None, "Alena", "Benouš", "Alena"]
    zaznamy = [{"i": i, "osoba": o, "neznamy": o == "neznámý hlas", "banka_osoba": b}
               for i, (o, b) in enumerate(zip(osoby, banka))]
    kontrola = {"rizikove": [1, 2, 3], "vzorek": [4, 5, 6, 7],
                "mapa": {str(k): k - 1 for k in range(1, 8)}}
    # rizikové: 1 potvrzeno, 2 změněno, 3 nevyplněno; vzorek: 4 správně, 5 chyba, 6 víc lidí, 7 nevyplněno
    odpovedi = {1: "Alena", 2: "Benouš", 4: "Alena", 5: "Alena", 6: "víc lidí"}
    r = plaud_mluvci._radek_deniku("n", rep, zaznamy, kontrola, odpovedi)
    assert r.nahravka == "n"
    assert (r.vzorek_chyb, r.vzorek_celkem) == (1, 2)
    assert (r.kontrola_potvrzeno, r.kontrola_zmeneno, r.kontrola_nevyplneno) == (1, 1, 1)
    assert r.zkontrolovano == 4  # vzorek 4, 5 + rizikové 1, 2
    assert r.vzory_spravne == 2  # 1 a 4; u 2 a 5 přiřazení netrefilo
    assert r.banka_spravne == 3  # 1, 2 a 5; u 4 banka odhad nemá
    assert r.neznamy_hlas == 1 and r.replik == 7 and r.delka_min == 1.1


def test_prirad_nepojmenovany_speaker_dostane_kolo_navic(tmp_path, capsys):
    # Speaker 3 má jen krátké repliky (pod 2,5 s), v prvním kole ukázek proto chybí
    navic = [("Speaker 3", 12.0, 1.2, C), ("Speaker 3", 12.5, 1.8, C), ("Speaker 3", 13.0, 1.5, C),
             ("Speaker 3", 13.5, 1.0, C)]
    slozka = _nahravka(tmp_path, navic=navic)
    assert _vzory_a_prirad(tmp_path, slozka) == 3
    vystup = capsys.readouterr().out
    assert "Plaud: Speaker 3 (4 replik) nemá pojmenovaný hlas" in vystup
    assert "otevři vzory-2" in vystup
    assert (slozka / "vzory-2" / "index.html").exists()
    kolo2 = [u for u in _ukazky(slozka) if u["kolo"] == 2]
    assert [u["i"] for u in kolo2] == [13, 14, 12]  # tři nejdelší, nejdelší první
    assert not (slozka / "prirazeni.json").exists()

    vys2 = _vysledek(tmp_path, "vzory-2.txt", "Vzory hlasů kolo 2", [f"{u['id']} nevím" for u in kolo2])
    kod = _cli("prirad", str(slozka), "--vysledek", str(tmp_path / "vzory.txt"), "--vysledek", str(vys2))
    assert kod == 0
    assert "Varování: Plaud Speaker 3 (4 replik) nikdo nepojmenoval" in capsys.readouterr().out
    assert (slozka / "prirazeni.json").exists()


def test_prirad_mluvci_bez_otisku_jen_varuje(tmp_path, capsys):
    navic = [("Speaker 3", 12.0, 0.5, NAN), ("Speaker 3", 12.6, 0.5, NAN), ("Speaker 3", 13.2, 0.5, NAN)]
    slozka = _nahravka(tmp_path, navic=navic)
    assert _vzory_a_prirad(tmp_path, slozka) == 0
    assert "Speaker 3 (3 replik) nemá žádnou repliku s otiskem" in capsys.readouterr().out
    assert not (slozka / "vzory-2").exists()


def test_prirad_osoba_bez_vzoru_vytvori_druhe_kolo(tmp_path, capsys):
    slozka = _nahravka(tmp_path, plaud_benouse="Speaker 1")  # Plaud slil oba hlasy do jednoho
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš") == 0
    kolo1 = _ukazky(slozka)
    vys1 = _vysledek(tmp_path, "vzory.txt", "Vzory hlasů", [_odpoved_vzoru(u, jen_alena=True) for u in kolo1])

    assert _cli("prirad", str(slozka), "--vysledek", str(vys1)) == 3
    assert "Osoby bez vzoru: Benouš – otevři vzory-2" in capsys.readouterr().out
    assert (slozka / "vzory-2" / "index.html").exists()
    data = json.loads((slozka / "ukazky.json").read_text(encoding="utf-8"))
    assert data["kolo"] == 2
    kolo2 = [u for u in data["ukazky"] if u["kolo"] == 2]
    ukazane1 = {u["i"] for u in kolo1}
    assert kolo2 and not {u["i"] for u in kolo2} & ukazane1
    assert min(u["id"] for u in kolo2) > max(u["id"] for u in kolo1)
    assert any(REPLIKY[u["i"]][0] == "Benouš" and u["i"] != SLEDOVANA for u in kolo2)
    assert not (slozka / "prirazeni.json").exists()

    # výsledek druhého kola chybí → chyba, nic se nezapíše
    assert _cli("prirad", str(slozka), "--vysledek", str(vys1)) == 1
    assert "chybí výsledek kola 2 (vzory-2)" in capsys.readouterr().err
    assert not (slozka / "prirazeni.json").exists() and not (slozka / "vzory-3").exists()

    vys2 = _vysledek(tmp_path, "vzory-2.txt", "Vzory hlasů kolo 2", [_odpoved_vzoru(u) for u in kolo2])
    assert _cli("prirad", str(slozka), "--vysledek", str(vys1), "--vysledek", str(vys2)) == 0
    prirazeni = json.loads((slozka / "prirazeni.json").read_text(encoding="utf-8"))
    assert prirazeni[SLEDOVANA]["osoba"] == "Benouš"


def test_banka_osoba_bez_otisku_teze_nahravky(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    banka = tmp_path / "banka"
    # stejná nahrávka: „Cyril“ s otiskem přesně Aleny; jiná nahrávka: Alena s mírně odlišným otiskem
    assert pridej_do_banky(banka, "Cyril", np.array(A), ID_PLAUDU, 0.0, 3.5, "uživatel")
    assert pridej_do_banky(banka, "Alena", np.array([1.0, 0.3, 0.0]), "of_jina", 0.0, 3.5, "uživatel")
    rep, o = nacti_repliky(slozka), nacti_otisky(slozka)
    assert plaud_mluvci.banka_osoby(rep, o, nacti_banku(banka))[0] == "Cyril"  # předpoklad testu

    assert _vzory_a_prirad(tmp_path, slozka, "--banka", str(banka)) == 0
    prirazeni = json.loads((slozka / "prirazeni.json").read_text(encoding="utf-8"))
    assert prirazeni[0]["banka_osoba"] == "Alena"


def _zlato(tmp_path: Path, navic: int = 0) -> Path:
    zlato = [{"i": i, "zlato": osoba} for i, (osoba, _, _, _) in enumerate(REPLIKY)]
    zlato += [{"i": len(REPLIKY) + k, "zlato": "Alena"} for k in range(navic)]
    zlato[9]["zlato"] = "Alena"  # štítek nesouhlasí s hlasem → do banky nesmí
    zlato[3]["zlato"] = None  # uživatel nerozhodl → nevyhodnocuje se
    cesta_zlata = tmp_path / "zlato.json"
    cesta_zlata.write_text(json.dumps({"popis": "test", "repliky": zlato}, ensure_ascii=False), encoding="utf-8")
    return cesta_zlata


def test_regrese_vypise_spravne_chybne_neznamy(tmp_path, capsys):
    slozka = _nahravka(tmp_path)
    assert regrese_mluvci.main(["regrese_mluvci.py", str(slozka), str(_zlato(tmp_path))]) == 0
    vystup = capsys.readouterr().out
    assert "správně 10 / chybně 1 / neznámý hlas 0 z 11" in vystup
    # jediná chyba (replika 9) souhlasí s většinou svého mluvčího Plaudu; na krátké nahrávce ji
    # nejdřív odložený slepý vzorek vezme mezi repliky bez návrhu, rizikových je 0
    assert "stránka kontroly chytí 0 z 1 chyb" in vystup


def test_regrese_zuzene_vypise_osoby_branu_a_tiche_chyby(tmp_path, capsys):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    banka = tmp_path / "banka"
    for k in range(3):
        assert pridej_do_banky(banka, "Alena", _otisk(A, 100 + k), f"of_jina{k}", 0.0, 3.5, "uživatel")
        assert pridej_do_banky(banka, "Benouš", _otisk(B, 200 + k), f"of_jina{k}", 0.0, 3.5, "uživatel")
    cesta_zlata = _zlato(tmp_path)
    zlato = json.loads(cesta_zlata.read_text(encoding="utf-8"))
    zlato["repliky"][9]["zlato"] = "Benouš"  # bez záměrné chyby fixture brána projde
    cesta_zlata.write_text(json.dumps(zlato, ensure_ascii=False), encoding="utf-8")
    argy = ["regrese_mluvci.py", str(slozka), str(cesta_zlata), "--zuzene",
            "--banka", str(banka), "--osoby", "Alena,Benouš"]
    assert regrese_mluvci.main(argy) == 0
    vystup = capsys.readouterr().out
    assert "ukázek " in vystup
    assert "Alena " in vystup
    assert "brána: prošla" in vystup
    assert "tiše zůstane" in vystup


def test_banka_ze_zlata(tmp_path, capsys):
    # replika 12: Alena podle štítku i hlasu, ale hlas leží skoro mezi Alenou a Benoušem
    slozka = _nahravka(tmp_path, plaud_benouse="Speaker 2", navic=[("Speaker 1", 12.0, 3.5, [1.0, 0.9, 0.0])],
                       meta={"id": ID_PLAUDU, "name": "Test 1"})
    cesta_zlata = _zlato(tmp_path, navic=1)
    rep, o = nacti_repliky(slozka), nacti_otisky(slozka)
    zlato = plaud_mluvci.nacti_zlato(cesta_zlata)
    potvrzene = plaud_mluvci.potvrzene_ze_zlata(rep, o, zlato)
    p12 = mluvci.prirad(rep, o, mluvci.vzory(o, potvrzene), potvrzene, prah_neznamy=None)[12]
    assert p12.osoba == "Alena" and p12.rozdil < 0.10  # předpoklad testu
    banka = tmp_path / "banka"
    banka.mkdir()

    assert _cli("banka-ze-zlata", str(slozka), str(cesta_zlata), "--banka", str(banka)) == 0

    def otisky(soubor):
        return json.loads((banka / soubor).read_text(encoding="utf-8"))["otisky"]

    assert sorted(x["start"] for x in otisky("alena.json")) == [0.0, 1.0, 2.0, 4.0]  # 3 bez štítku, 5 má 2 s, 12 rozdíl
    assert sorted(x["start"] for x in otisky("benous.json")) == [7.0, 8.0, 9.0, 11.0]  # 9 (10 s) nesouhlasí, 11 bez otisku
    assert {x["nahravka"] for x in otisky("alena.json")} == {ID_PLAUDU}
    vystup = capsys.readouterr().out
    assert "Alena: 4" in vystup and "Benouš: 4" in vystup


def test_ukazky_bez_skupin_varuje_a_prirad_jde_do_kola_2(tmp_path, capsys):
    # každý mluvčí má jen 2 repliky ≥ 2,5 s → vyber_ukazek nevybere nic
    zaklad = [("Alena", 0.0, 3.5, A), ("Alena", 1.0, 3.5, A), ("Alena", 5.0, 2.0, A),
              ("Benouš", 7.0, 3.5, B), ("Benouš", 8.0, 3.5, B), ("Benouš", 12.0, 2.0, B)]
    slozka = _nahravka(tmp_path, zaklad=zaklad)
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš") == 0
    assert _ukazky(slozka) == []
    assert "žádná skupina nemá 3 repliky ≥ 2,5 s – doplněk vybere prirad" in capsys.readouterr().out

    vys1 = _vysledek(tmp_path, "vzory.txt", "Vzory hlasů", [])
    assert _cli("prirad", str(slozka), "--vysledek", str(vys1)) == 3
    kolo2 = _ukazky(slozka)
    assert [u["id"] for u in kolo2] == list(range(1, len(kolo2) + 1))
    assert kolo2 and all(u["kolo"] == 2 for u in kolo2)
    assert (slozka / "vzory-2" / "index.html").exists()

    vys2 = _vysledek(tmp_path, "vzory-2.txt", "Vzory hlasů – kolo 2",
                     [f"{u['id']} {zaklad[u['i']][0]}" for u in kolo2])
    capsys.readouterr()
    assert _cli("prirad", str(slozka), "--vysledek", str(vys1), "--vysledek", str(vys2)) == 0
    assert "slepý vzorek je prázdný" in capsys.readouterr().out  # všechny repliky potvrzené
    prirazeni = json.loads((slozka / "prirazeni.json").read_text(encoding="utf-8"))
    assert [p["osoba"] for p in prirazeni] == [o for o, _, _, _ in zaklad]


def test_kratka_nahravka_ma_slepy_vzorek(tmp_path):
    zaklad = ([("Alena", 0.5 * k, 3.5, A) for k in range(10)]
              + [("Benouš", 7.0 + 0.5 * k, 3.5, B) for k in range(10)])
    slozka = _nahravka(tmp_path, zaklad=zaklad)
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš") == 0
    vys = _vysledek(tmp_path, "vzory.txt", "Vzory hlasů",
                    [f"{u['id']} {zaklad[u['i']][0]}" for u in _ukazky(slozka)])
    assert _cli("prirad", str(slozka), "--vysledek", str(vys)) == 0
    kontrola = json.loads((slozka / "kontrola" / "kontrola.json").read_text(encoding="utf-8"))
    mapa = {int(k): v for k, v in kontrola["mapa"].items()}
    vzorek = {mapa[k] for k in kontrola["vzorek"]}
    assert vzorek and not vzorek & {mapa[k] for k in kontrola["rizikove"]}


def test_radek_deniku_prazdny_vzorek_a_vic_lidi_jako_zmena():
    rep = [Replika(i=i, start=10.0 * i, konec=10.0 * i + 6.0, text="x", plaud="Speaker 1") for i in range(3)]
    zaznamy = [{"i": i, "osoba": "Alena", "neznamy": False, "banka_osoba": None} for i in range(3)]
    kontrola = {"rizikove": [1, 2, 3], "vzorek": [], "mapa": {str(k): k - 1 for k in range(1, 4)}}
    odpovedi = {1: "víc lidí", 2: "televize / rádio", 3: "Alena"}
    r = plaud_mluvci._radek_deniku("n", rep, zaznamy, kontrola, odpovedi)
    assert r.vzorek_chyb is None and r.vzorek_celkem is None
    assert (r.kontrola_potvrzeno, r.kontrola_zmeneno, r.kontrola_nevyplneno) == (1, 2, 0)


def test_radek_deniku_postup_a_jmena_automaticky():
    rep = [Replika(i=0, start=0.0, konec=6.0, text="x", plaud="Speaker 1")]
    zaznamy = [{"i": 0, "osoba": "Alena", "neznamy": False, "banka_osoba": None}]
    kontrola = {"rizikove": [], "vzorek": [], "mapa": {"1": 0}}
    r = plaud_mluvci._radek_deniku("n", rep, zaznamy, kontrola, {})
    assert (r.jmena_automaticky, r.postup) == (0, "ruční")
    r = plaud_mluvci._radek_deniku("n", rep, zaznamy, kontrola, {}, "skoro sám")
    assert (r.jmena_automaticky, r.postup) == (0, "skoro sám")


def test_dokonci_bez_zuzene_zapise_postup_rucni(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    _dokonci_se_slovnikem(tmp_path, slozka)
    radek = [r for r in (tmp_path / "denik.md").read_text(encoding="utf-8").splitlines()
             if r.startswith("| 20")][0]
    assert radek.endswith("| 0 | ruční |")


def test_prazdne_a_chybejici_cesty(tmp_path, capsys):
    slozka = _nahravka(tmp_path)
    neni, b = str(tmp_path / "neni"), str(tmp_path)
    s = str(slozka)
    pripady = [
        ("ukazky", s, "--osoby", "Alena", "--banka", ""),
        ("ukazky", s, "--osoby", "Alena", "--banka", neni),
        ("prirad", s, "--vysledek", ""),
        ("prirad", s, "--vysledek", "x", "--banka", neni),
        ("dokonci", s, "--vysledek", "", "--banka", b, "--denik", "d.md"),
        ("dokonci", s, "--vysledek", "x", "--banka", "", "--denik", "d.md"),
        ("dokonci", s, "--vysledek", "x", "--banka", neni, "--denik", "d.md"),
        ("dokonci", s, "--vysledek", "x", "--banka", b, "--denik", ""),
        ("dokonci", s, "--vysledek", "x", "--banka", b, "--denik", "d.md", "--slovnik", ""),
        ("banka-ze-zlata", s, "z.json", "--banka", ""),
        ("banka-ze-zlata", s, "z.json", "--banka", neni),
        ("jmena", s, "--navrhy", ""),
        ("jmena", s, "--navrhy", "n.json", "--vysledek", ""),
        ("jmena-stranka", s, "--navrhy", ""),
    ]
    for argy in pripady:
        capsys.readouterr()
        assert _cli(*argy) == 1, argy
        err = capsys.readouterr().err
        assert "je prázdné" in err or f"založ složku banky: mkdir -p {neni}" in err, argy
    assert not (tmp_path / "neni").exists() and not (slozka / "vzory").exists()


def test_klic_uloziste_podle_id_podslozky_a_mapy(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    a = plaud_mluvci.klic_uloziste(slozka, "kontrola", {1: 3, 2: 5})
    assert a != plaud_mluvci.klic_uloziste(slozka, "kontrola", {1: 3, 2: 6})
    assert a != plaud_mluvci.klic_uloziste(slozka, "vzory", {1: 3, 2: 5})
    assert a == plaud_mluvci.klic_uloziste(slozka, "kontrola", {2: 5, 1: 3})
    assert a.startswith(f"{ID_PLAUDU}-kontrola-") and len(a.rsplit("-", 1)[1]) == 8
    bez_meta = tmp_path / "bez-meta"
    bez_meta.mkdir()
    assert plaud_mluvci.klic_uloziste(bez_meta, "vzory", {}).startswith("bez-meta-vzory-")

    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš") == 0
    klic = plaud_mluvci.klic_uloziste(slozka, "vzory", {u["id"]: u["i"] for u in _ukazky(slozka)})
    assert f'"{klic}"' in (slozka / "vzory" / "index.html").read_text(encoding="utf-8")


def _dokonci_se_slovnikem(tmp_path: Path, slozka: Path,
                          polozky: str = "- „Benouš“ → **Bohumil** (test)\n") -> None:
    assert _vzory_a_prirad(tmp_path, slozka) == 0
    kontrola = json.loads((slozka / "kontrola" / "kontrola.json").read_text(encoding="utf-8"))
    vys = _vysledek(tmp_path, "kontrola.txt", "Kontrola mluvčích",
                    [f"{k} -" for k in kontrola["rizikove"] + kontrola["vzorek"]])
    slovnik = tmp_path / "z-nahravek.md"
    slovnik.write_text(f"# Jména\n\n## Doložené zkomoleniny\n\n{polozky}\n## Jen ke schválení\n", encoding="utf-8")
    (tmp_path / "banka").mkdir()
    assert _cli("dokonci", str(slozka), "--vysledek", str(vys), "--banka", str(tmp_path / "banka"),
                "--denik", str(tmp_path / "denik.md"), "--slovnik", str(slovnik)) == 0


def _titulek_stranky_jmen(slozka: Path) -> str:
    html = (slozka / "jmena" / "index.html").read_text(encoding="utf-8")
    return html.split("<title>")[1].split("</title>")[0]


def test_dokonci_slovnik_jen_navrhuje_a_navrhy_jdou_pres_stranku_jmen(tmp_path, capsys):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    capsys.readouterr()
    _dokonci_se_slovnikem(tmp_path, slozka)
    benous = [i for i, (o, _, _, _) in enumerate(REPLIKY) if o == "Benouš"]
    cesta = slozka / "navrhy-ze-slovniku.json"
    assert f"{len(benous)} návrhů ze slovníku v {cesta} – projdi stránkou jmen" in capsys.readouterr().out
    navrhy = json.loads(cesta.read_text(encoding="utf-8"))
    assert navrhy == [{"replika": i, "puvodni": "Benouš", "nove": "Bohumil"} for i in benous]
    assert json.loads((slozka / "nahrady.json").read_text(encoding="utf-8")) == {"preskoceno": []}
    prepis = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    assert all("[G]" not in p["text"] for p in prepis)
    assert prepis[benous[0]]["text"] == f"replika {benous[0]} Benouš"
    pred = (slozka / "prepis.md").read_text(encoding="utf-8").splitlines()
    assert "[G]" not in "\n".join(pred)

    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(cesta)) == 0
    vys = _vysledek(tmp_path, "jmena.txt", _titulek_stranky_jmen(slozka),
                    ["1 schválit"] + [f"{k} zamítnout" for k in range(2, len(benous) + 1)])
    assert _cli("jmena", str(slozka), "--navrhy", str(cesta), "--vysledek", str(vys)) == 0
    po_json = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    assert po_json[benous[0]]["text"] == f"replika {benous[0]} Bohumil[G]"
    assert [p["text"] for k, p in enumerate(po_json) if k != benous[0]] == \
        [p["text"] for k, p in enumerate(prepis) if k != benous[0]]
    po = (slozka / "prepis.md").read_text(encoding="utf-8").splitlines()
    assert po[0] == "# Test 1" and len(po) == len(pred)
    zmenene = [(a, b) for a, b in zip(pred, po) if a != b]
    assert len(zmenene) == 1 and zmenene[0][1] == zmenene[0][0].replace(
        f"replika {benous[0]} Benouš", f"replika {benous[0]} Bohumil[G]")


def test_jmena_bez_vysledku_odmitne(tmp_path, capsys):
    slozka = _nahravka(tmp_path)
    _dokonci_se_slovnikem(tmp_path, slozka)
    navrhy = _navrhy(tmp_path, [{"replika": 0, "puvodni": "Alena", "nove": "Alenka"}])
    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(navrhy)) == 0
    pred = (slozka / "prepis.json").read_text(encoding="utf-8")
    capsys.readouterr()
    assert _cli("jmena", str(slozka), "--navrhy", str(navrhy)) == 1
    assert "Schválení chybí – otevři jmena-stranka" in capsys.readouterr().err
    assert (slozka / "prepis.json").read_text(encoding="utf-8") == pred


def test_dokonci_preskocene_nahlas_a_v_nahrady_json(tmp_path, capsys):
    # „replika“ je v každém textu malým písmenem → běžné slovo; zkomolenina „Replika“ v textu není,
    # proto ji doplním do jedné repliky přes upravený přepis Plaudu
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    seznam = json.loads((slozka / TRANSAKCE).read_text(encoding="utf-8"))
    seznam[0]["content"] = "Replika 0 Alena"
    (slozka / TRANSAKCE).write_text(json.dumps(seznam, ensure_ascii=False), encoding="utf-8")
    capsys.readouterr()
    _dokonci_se_slovnikem(tmp_path, slozka, "- „Benouš“ → **Bohumil** (test)\n- „Replika“ → **Repka** (test)\n")
    out = capsys.readouterr().out
    pocet = len(REPLIKY) - 1  # „replika“ malým písmenem ve všech replikách kromě první
    assert f"„Replika“ přeskočeno – v nahrávce {pocet}× malým písmenem, oprav ručně přes `jmena`" in out
    ulozeno = json.loads((slozka / "nahrady.json").read_text(encoding="utf-8"))
    assert ulozeno == {"preskoceno": [{"chybne": "Replika", "spravne": "Repka", "vyskytu": pocet}]}
    navrhy = json.loads((slozka / "navrhy-ze-slovniku.json").read_text(encoding="utf-8"))
    assert {n["puvodni"] for n in navrhy} == {"Benouš"}
    prepis = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    assert prepis[0]["text"] == "Replika 0 Alena"


def _navrhy(tmp_path: Path, navrhy: list[dict], nazev: str = "navrhy.json") -> Path:
    cesta = tmp_path / nazev
    cesta.write_text(json.dumps(navrhy, ensure_ascii=False), encoding="utf-8")
    return cesta


NAVRHY_JMEN = [{"replika": 0, "puvodni": "Alena", "nove": "Alenka"},
               {"replika": 3, "puvodni": "Alena", "nove": "Alča"},
               {"replika": 2, "puvodni": "Alena", "nove": "Alžběta"}]


def test_jmena_stranka_vyrezy_a_jen_schvalit_zamitnout(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    _dokonci_se_slovnikem(tmp_path, slozka)
    navrhy = _navrhy(tmp_path, NAVRHY_JMEN)
    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(navrhy)) == 0
    html = (slozka / "jmena" / "index.html").read_text(encoding="utf-8")
    assert html.count("<section") == 3
    assert "návrh: Alena → Alča" in html and "„replika 3 Alena“" in html
    assert "2. [00:03] Alena" in html
    assert 'value="schválit"' in html and 'value="zamítnout"' in html
    for navic in ("víc lidí", "nevím", "televize / rádio"):
        assert f'value="{navic}"' not in html
    assert 'type="text"' not in html
    # výřez repliky 3 (start 3,0 s, délka 3,5 s) s okrajem 0,3 s → 4,1 s
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(slozka / "jmena" / "j02.mp3")], capture_output=True, text=True, check=True)
    assert abs(float(r.stdout) - 4.1) < 0.06
    assert sorted(p.name for p in (slozka / "jmena").glob("*.mp3")) == ["j01.mp3", "j02.mp3", "j03.mp3"]


def test_jmena_stranka_klic_zavisi_na_obsahu_navrhu(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    _dokonci_se_slovnikem(tmp_path, slozka)
    klice = []
    for nove in ("Alenka", "Alča"):
        navrhy = _navrhy(tmp_path, [{"replika": 0, "puvodni": "Alena", "nove": nove}])
        assert _cli("jmena-stranka", str(slozka), "--navrhy", str(navrhy)) == 0
        html = (slozka / "jmena" / "index.html").read_text(encoding="utf-8")
        klice.append(html.split("const KLIC=")[1].split(",")[0])
    assert klice[0] != klice[1] and klice[0].startswith(f'"{ID_PLAUDU}-jmena-')


def test_jmena_stranka_odmitne_nepouzitelny_navrh(tmp_path, capsys):
    slozka = _nahravka(tmp_path)
    _dokonci_se_slovnikem(tmp_path, slozka)
    navrhy = _navrhy(tmp_path, [{"replika": 1, "puvodni": "Cyril", "nove": "Cyrda"}])
    capsys.readouterr()
    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(navrhy)) == 1
    assert "„Cyril“ jako celé slovo v textu není" in capsys.readouterr().err
    assert not (slozka / "jmena" / "index.html").exists()
    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(_navrhy(tmp_path, []))) == 1


def test_jmena_s_vysledkem_pouzije_jen_schvalene(tmp_path, capsys):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    _dokonci_se_slovnikem(tmp_path, slozka)
    navrhy = _navrhy(tmp_path, NAVRHY_JMEN)
    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(navrhy)) == 0
    pred = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    titulek = _titulek_stranky_jmen(slozka)
    vys = _vysledek(tmp_path, "jmena.txt", titulek, ["1 schválit", "2 zamítnout", "3 -"])
    capsys.readouterr()
    assert _cli("jmena", str(slozka), "--navrhy", str(navrhy), "--vysledek", str(vys)) == 0
    assert "Schváleno 1, zamítnuto 1, nevyplněno 1 z 3." in capsys.readouterr().out
    po = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    assert po[0]["text"] == "replika 0 Alenka[G]"
    assert [p["text"] for p in po[1:]] == [p["text"] for p in pred[1:]]
    pouzito = json.loads((slozka / "jmena" / "pouzito.json").read_text(encoding="utf-8"))
    assert titulek == f"Oprava jmen {pouzito['otisk']}" and pouzito["schvaleno"] == NAVRHY_JMEN[:1]

    # druhé použití téhož výsledku by opravilo další výskyt – odmítnout, přepis beze změny
    po_text = (slozka / "prepis.json").read_text(encoding="utf-8")
    capsys.readouterr()
    assert _cli("jmena", str(slozka), "--navrhy", str(navrhy), "--vysledek", str(vys)) == 1
    assert "už byl použit" in capsys.readouterr().err
    assert (slozka / "prepis.json").read_text(encoding="utf-8") == po_text


def test_jmena_vysledek_jine_stranky_odmitne(tmp_path, capsys):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    _dokonci_se_slovnikem(tmp_path, slozka)
    stare = _navrhy(tmp_path, [{"replika": 0, "puvodni": "Alena", "nove": "Alča"}], "stare.json")
    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(stare)) == 0
    stary_titulek = _titulek_stranky_jmen(slozka)
    navrhy = _navrhy(tmp_path, [{"replika": 0, "puvodni": "Alena", "nove": "Alenka"}])
    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(navrhy)) == 0
    assert _titulek_stranky_jmen(slozka) != stary_titulek
    pred = (slozka / "prepis.json").read_text(encoding="utf-8")
    for titulek in (stary_titulek, "Oprava jmen"):
        vys = _vysledek(tmp_path, "jmena.txt", titulek, ["1 schválit"])
        capsys.readouterr()
        assert _cli("jmena", str(slozka), "--navrhy", str(navrhy), "--vysledek", str(vys)) == 1, titulek
        assert "Výsledek patří k jiné stránce" in capsys.readouterr().err
    assert (slozka / "prepis.json").read_text(encoding="utf-8") == pred


def test_jmena_s_vysledkem_odmitne_neosoby_a_jine_navrhy(tmp_path, capsys):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "Test 1"})
    _dokonci_se_slovnikem(tmp_path, slozka)
    navrhy = _navrhy(tmp_path, NAVRHY_JMEN)
    vys = _vysledek(tmp_path, "jmena.txt", "Oprava jmen", ["1 schválit"])
    assert _cli("jmena", str(slozka), "--navrhy", str(navrhy), "--vysledek", str(vys)) == 1  # stránka nevznikla
    assert _cli("jmena-stranka", str(slozka), "--navrhy", str(navrhy)) == 0
    titulek = _titulek_stranky_jmen(slozka)
    pred = (slozka / "prepis.json").read_text(encoding="utf-8")
    for radek in ("1 nevím", "1 víc lidí", "1 jiný: Alča"):
        capsys.readouterr()
        vys = _vysledek(tmp_path, "jmena.txt", titulek, [radek])
        assert _cli("jmena", str(slozka), "--navrhy", str(navrhy), "--vysledek", str(vys)) == 1, radek
        assert "neznámá volba" in capsys.readouterr().err
    jine = _navrhy(tmp_path, [dict(NAVRHY_JMEN[0], nove="Alča")] + NAVRHY_JMEN[1:], "jine.json")
    vys = _vysledek(tmp_path, "jmena.txt", titulek, ["1 schválit"])
    capsys.readouterr()
    assert _cli("jmena", str(slozka), "--navrhy", str(jine), "--vysledek", str(vys)) == 1
    assert "spusť jmena-stranka znovu" in capsys.readouterr().err
    assert (slozka / "prepis.json").read_text(encoding="utf-8") == pred


def test_otisky_nesedi_s_prepisem(tmp_path, capsys):
    slozka = _nahravka(tmp_path)
    uloz_otisky(slozka, nacti_otisky(slozka)[:-1])
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš") == 1
    err = capsys.readouterr().err
    assert "otisky nesedí s přepisem" in err and "spusť otisky.py znovu" in err


def test_banka_osoba_stejny_prah_jako_vzory(tmp_path):
    slozka = _nahravka(tmp_path)
    banka = tmp_path / "banka"
    # v bance jen Cyril s hlasem kolmým k Aleně i Benoušovi → podobnost pod prahem neznámého hlasu
    assert pridej_do_banky(banka, "Cyril", np.array(C), "of_jina", 0.0, 3.5, "uživatel")
    assert _vzory_a_prirad(tmp_path, slozka, "--banka", str(banka)) == 0
    prirazeni = json.loads((slozka / "prirazeni.json").read_text(encoding="utf-8"))
    assert prirazeni[0]["banka_osoba"] == mluvci.NEZNAMY_HLAS
    assert prirazeni[11]["banka_osoba"] is None  # replika bez otisku


def _banka_aleny_a_benouse(tmp_path: Path, *navic: tuple[str, list[float]]) -> Path:
    banka = tmp_path / "banka"
    for jmeno, vektor in (("Alena", [1.0, 0.3, 0.0]), ("Benouš", B), *navic):
        assert pridej_do_banky(banka, jmeno, np.array(vektor), "of_jina", 0.0, 3.5, "uživatel")
    return banka


def test_ukazky_zuzene_zapise_priznak(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "test"})
    banka = _banka_aleny_a_benouse(tmp_path)
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš", "--banka", str(banka), "--zuzene") == 0
    data = json.loads((slozka / "ukazky.json").read_text(encoding="utf-8"))
    assert data["zuzene"] is True
    ocekavane = mluvci.vyber_ukazek_zuzene(nacti_repliky(slozka), nacti_otisky(slozka),
                                           nacti_banku(banka), ["Alena", "Benouš"])
    assert [u["i"] for u in data["ukazky"]] == [u.i for u in ocekavane]
    assert {u["navrh"] for u in data["ukazky"]} >= {"Alena", "Benouš"}


def test_ukazky_zuzene_bez_banky_kod_1(tmp_path, capsys):
    slozka = _nahravka(tmp_path)
    banka = _banka_aleny_a_benouse(tmp_path)
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš", "--zuzene") == 1
    assert "--banka" in capsys.readouterr().err
    assert _cli("ukazky", str(slozka), "--banka", str(banka), "--zuzene") == 1
    assert "--osoby" in capsys.readouterr().err
    assert not (slozka / "ukazky.json").exists()


def test_ukazky_prazdne_osoby_zustava_chyba(tmp_path, capsys):
    slozka = _nahravka(tmp_path)
    assert _cli("ukazky", str(slozka), "--osoby", "") == 1
    assert "--osoby je prázdné" in capsys.readouterr().err


def test_ukazky_bez_osob_bere_osoby_z_banky(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "test"})
    banka = _banka_aleny_a_benouse(tmp_path)
    assert _cli("ukazky", str(slozka), "--banka", str(banka)) == 0
    data = json.loads((slozka / "ukazky.json").read_text(encoding="utf-8"))
    assert data["osoby"] == ["Alena", "Benouš"]
    assert data["zuzene"] is False


def _kontrola_json(slozka: Path) -> dict:
    return json.loads((slozka / "kontrola" / "kontrola.json").read_text(encoding="utf-8"))


def test_prirad_zuzene_kontrola_json_nezname_podmnozina(tmp_path):
    navic = [("Speaker 3", 1.0 * k, 3.5, C) for k in range(4)]
    slozka = _nahravka(tmp_path, navic=navic, meta={"id": ID_PLAUDU, "name": "test"})
    banka = _banka_aleny_a_benouse(tmp_path)
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš", "--banka", str(banka), "--zuzene") == 0
    vys = _vysledek(tmp_path, "vzory.txt", "Vzory hlasů", [_odpoved_vzoru(u) for u in _ukazky(slozka)])
    assert _cli("prirad", str(slozka), "--vysledek", str(vys), "--banka", str(banka)) == 0
    prirazeni = json.loads((slozka / "prirazeni.json").read_text(encoding="utf-8"))
    neznamych = {p["i"] for p in prirazeni if p["osoba"] == mluvci.NEZNAMY_HLAS}
    assert len(neznamych) >= 1  # předpoklad testu
    kontrola = _kontrola_json(slozka)
    mapa = {int(k): v for k, v in kontrola["mapa"].items()}
    assert kontrola["nezname"]
    assert {mapa[id_] for id_ in kontrola["nezname"]} == neznamych
    assert set(kontrola["nezname"]) <= set(kontrola["rizikove"])
    assert len(kontrola["vzorek"]) <= mluvci.VZOREK_ZUZENE


def test_prirad_rucni_postup_kontrola_json_bez_zmeny_rizikovych(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "test"})
    assert _vzory_a_prirad(tmp_path, slozka) == 0
    kontrola = _kontrola_json(slozka)
    assert kontrola["nezname"] == []


def test_prirad_zuzene_banka_jen_ohlasene(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "test"})
    # Dora má vektor přesně Aleny, Alena v bance mírně odlišný → bez zúžení by Dora vyhrála
    banka = _banka_aleny_a_benouse(tmp_path, ("Dora", A))
    banka_a = nacti_banku(banka)
    rep, o = nacti_repliky(slozka), nacti_otisky(slozka)
    assert "Dora" in set(plaud_mluvci.banka_osoby(rep, o, banka_a))  # předpoklad testu

    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš", "--banka", str(banka), "--zuzene") == 0
    vys = _vysledek(tmp_path, "vzory.txt", "Vzory hlasů", [_odpoved_vzoru(u) for u in _ukazky(slozka)])
    assert _cli("prirad", str(slozka), "--vysledek", str(vys), "--banka", str(banka)) == 0
    prirazeni = json.loads((slozka / "prirazeni.json").read_text(encoding="utf-8"))
    odhady = {p["banka_osoba"] for p in prirazeni}
    assert "Dora" not in odhady
    assert {"Alena", "Benouš"} <= odhady


# --- jedna stránka kontroly (postup skoro sám; vyrez_audio podvržený, bez ffmpeg) ---

def _podvrh_vyrezu(monkeypatch) -> list[str]:
    vyrezy: list[str] = []

    def falesny(audio: Path, start: float, konec: float, cil: Path) -> None:
        vyrezy.append(cil.name)
        cil.write_bytes(b"mp3")

    monkeypatch.setattr(plaud_mluvci, "vyrez_audio", falesny)
    return vyrezy


def _skoro_sam_po_prirad(tmp_path: Path, monkeypatch) -> tuple[Path, list[str]]:
    vyrezy = _podvrh_vyrezu(monkeypatch)
    navic = [("Speaker 3", 1.0 * k, 3.5, C) for k in range(4)]
    zaklad = REPLIKY + [("Alena", 0.3 * k, 3.0, A) for k in range(10)]  # ať zbyde i slepý vzorek
    slozka = _nahravka(tmp_path, navic=navic, meta={"id": ID_PLAUDU, "name": "test"}, zaklad=zaklad,
                       ffmpeg=False)
    banka = _banka_aleny_a_benouse(tmp_path)
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš", "--banka", str(banka), "--zuzene") == 0
    vys = _vysledek(tmp_path, "vzory.txt", "Vzory hlasů", [_odpoved_vzoru(u) for u in _ukazky(slozka)])
    assert _cli("prirad", str(slozka), "--vysledek", str(vys), "--banka", str(banka)) == 0
    return slozka, vyrezy


def _html_kontroly(slozka: Path) -> str:
    return (slozka / "kontrola" / "index.html").read_text(encoding="utf-8")


def _klic_a_titulek(html: str) -> tuple[str, str]:
    radek = html.split("const KLIC=")[1].split(";")[0]
    klic, titulek = radek.split(",TITULEK=")
    return json.loads(klic), json.loads(titulek)


def _sekce(html: str, id_: int) -> str:
    zacatek = html.index(f'<section data-i="{id_}">')
    return html[zacatek:html.index("</section>", zacatek)]


SPORNE = [{"replika": 0, "puvodni": "Alena", "nove": "Alenka", "kritik": "PONECHAT",
           "duvod": "nové jméno ve slovníčku jmen není"},
          {"replika": 7, "puvodni": "Benouš", "nove": "Bohumil", "kritik": "PONECHAT",
           "duvod": "Whisper jméno neslyšel"}]


def _trideni(slozka: Path, sporne: list[dict]) -> None:
    (slozka / "jmena").mkdir(exist_ok=True)
    (slozka / "jmena" / "trideni.json").write_text(json.dumps(
        {"navrzeno": len(sporne), "proslo_kritikem": len(sporne), "automaticky": [], "sporne": sporne,
         "vyrazene": []}, ensure_ascii=False), encoding="utf-8")


def test_prirad_zuzene_stranka_ma_skupiny(tmp_path, monkeypatch):
    slozka, vyrezy = _skoro_sam_po_prirad(tmp_path, monkeypatch)
    kontrola = _kontrola_json(slozka)
    html = _html_kontroly(slozka)
    nezname = kontrola["nezname"]
    ostatni = [i for i in kontrola["rizikove"] if i not in nezname]
    assert nezname and ostatni and kontrola["vzorek"]  # předpoklad testu
    assert html.index('<h2 class="skupina">Neznámé hlasy</h2>') < html.index(f'<section data-i="{nezname[0]}">')
    assert html.index('<h2 class="skupina">Nejrizikovější repliky</h2>') < html.index(
        f'<section data-i="{ostatni[0]}">')
    assert f"návrh: {mluvci.NEZNAMY_HLAS}" not in _sekce(html, ostatni[0])
    assert html.index('<h2 class="skupina">Slepý vzorek – bez návrhu</h2>') < html.index(
        f'<section data-i="{kontrola["vzorek"][0]}">')
    assert "Sporná jména" not in html
    assert f"návrh: {mluvci.NEZNAMY_HLAS}" in _sekce(html, nezname[0])
    assert "návrh:" not in _sekce(html, kontrola["vzorek"][0])
    otisk = plaud_mluvci.otisk_stranky(kontrola, [])
    assert kontrola["jmena"] == {} and kontrola["otisk"] == otisk
    assert _klic_a_titulek(html) == (f"{ID_PLAUDU}-kontrola-{otisk}", f"Kontrola mluvčích {otisk}")
    assert sorted(v for v in vyrezy if v.startswith("k")) == [f"k{i:02d}.mp3" for i in range(1, len(kontrola["mapa"]) + 1)]


def test_prirad_zuzene_znovu_vyreze_vsechny_vyrezy_mluvcich(tmp_path, monkeypatch):
    slozka, vyrezy = _skoro_sam_po_prirad(tmp_path, monkeypatch)
    (slozka / "kontrola" / "k99.mp3").write_bytes(b"stary")  # výřez z dřívější, delší mapy
    vyrezy.clear()
    # nový prirad může mít jinou mapu číslo → replika; staré výřezy by nesly zvuk jiné repliky
    assert _cli("prirad", str(slozka), "--vysledek", str(tmp_path / "vzory.txt"), "--banka",
                str(tmp_path / "banka")) == 0
    n = len(_kontrola_json(slozka)["mapa"])
    ocekavane = [f"k{i:02d}.mp3" for i in range(1, n + 1)]
    assert sorted(vyrezy) == ocekavane
    assert sorted(p.name for p in (slozka / "kontrola").glob("k*.mp3")) == ocekavane


def test_stranka_se_spornymi_jmeny_id_titulek_a_klic(tmp_path, monkeypatch, capsys):
    slozka, vyrezy = _skoro_sam_po_prirad(tmp_path, monkeypatch)
    _trideni(slozka, SPORNE)
    vyrezy.clear()
    capsys.readouterr()
    assert _cli("stranka", str(slozka)) == 0
    kontrola = _kontrola_json(slozka)
    n = len(kontrola["mapa"])
    assert kontrola["jmena"] == {str(n + 1): 0, str(n + 2): 1}
    html = _html_kontroly(slozka)
    assert html.index('<h2 class="skupina">Sporná jména</h2>') < html.index(f'<section data-i="{n + 1}">')
    druhe = _sekce(html, n + 2)
    assert "návrh: Benouš → Bohumil" in druhe and "Whisper jméno neslyšel" in druhe
    assert "„replika 7 Benouš“" in druhe and f'src="j{n + 2:02d}.mp3"' in druhe
    assert 'value="schválit"' in druhe and 'value="zamítnout"' in druhe
    assert 'value="Alena"' not in druhe and 'type="text"' not in druhe
    otisk = plaud_mluvci.otisk_stranky(kontrola, SPORNE)
    assert kontrola["otisk"] == otisk != plaud_mluvci.otisk_stranky(kontrola, [])
    assert _klic_a_titulek(html) == (f"{ID_PLAUDU}-kontrola-{otisk}", f"Kontrola mluvčích {otisk}")
    # výřezy mluvčích už existují → nevyřezávají se znovu; výřezy jmen vždy nově
    assert vyrezy == [f"j{n + 1:02d}.mp3", f"j{n + 2:02d}.mp3"]
    vyrezy.clear()
    assert _cli("stranka", str(slozka)) == 0
    assert vyrezy == [f"j{n + 1:02d}.mp3", f"j{n + 2:02d}.mp3"]
    vystup = capsys.readouterr().out
    pocet_nez = len(kontrola["nezname"])
    assert (f"mluvčí {n} (neznámé {pocet_nez}, rizikové {len(kontrola['rizikove']) - pocet_nez}, "
            f"vzorek {len(kontrola['vzorek'])}), sporná jména 2; stránka: ") in vystup
    # výsledek celé stránky jde rozdělit na mluvčí a jména
    radky = [f"{i} -" for i in range(1, n + 1)] + [f"{n + 1} schválit", f"{n + 2} zamítnout"]
    _, cast_jmen = rozdel_vysledek(
        f"Kontrola mluvčích {otisk}:\n" + "\n".join(radky), set(range(1, n + 1)), {n + 1, n + 2})
    assert cast_jmen == f"Kontrola mluvčích {otisk}:\n{n + 1} schválit\n{n + 2} zamítnout\n"


def test_stranka_jine_sporne_jine_klic_i_titulek(tmp_path, monkeypatch):
    slozka, _ = _skoro_sam_po_prirad(tmp_path, monkeypatch)
    vysledky = []
    for sporne in (SPORNE, SPORNE[:1], [dict(SPORNE[0], nove="Alča")]):
        _trideni(slozka, sporne)
        assert _cli("stranka", str(slozka)) == 0
        vysledky.append(_klic_a_titulek(_html_kontroly(slozka)))
    assert len({k for k, _ in vysledky}) == 3 and len({t for _, t in vysledky}) == 3
    kontrola = _kontrola_json(slozka)
    jina_mapa = dict(kontrola, mapa=dict(kontrola["mapa"], **{"1": kontrola["mapa"]["1"] + 1}))
    assert plaud_mluvci.otisk_stranky(jina_mapa, SPORNE) != plaud_mluvci.otisk_stranky(kontrola, SPORNE)


def test_stranka_bez_trideni_kod_1(tmp_path, monkeypatch, capsys):
    slozka, _ = _skoro_sam_po_prirad(tmp_path, monkeypatch)
    pred = _html_kontroly(slozka)
    capsys.readouterr()
    assert _cli("stranka", str(slozka)) == 1
    assert "jmena-trideni" in capsys.readouterr().err
    assert _html_kontroly(slozka) == pred


def test_stranka_rucni_postup_kod_1(tmp_path, monkeypatch, capsys):
    _podvrh_vyrezu(monkeypatch)
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "test"}, ffmpeg=False)
    assert _vzory_a_prirad(tmp_path, slozka) == 0
    _trideni(slozka, SPORNE)
    pred = _html_kontroly(slozka)
    capsys.readouterr()
    assert _cli("stranka", str(slozka)) == 1
    assert "--zuzene" in capsys.readouterr().err
    assert _html_kontroly(slozka) == pred
    assert "otisk" not in _kontrola_json(slozka)


# --- dokonci u postupu skoro sám (jedna stránka: mluvčí + jména) ---

# automatický a schválený sporný návrh míří na stejné slovo téže repliky: pořadí rozhodne, který výskyt
# dostane který tvar (automatické první)
AUTO = {"replika": 0, "puvodni": "Hobumil", "nove": "Bohumil", "kritik": "PONECHAT", "duvod": "slovníček"}
SCHVALENY = {"replika": 0, "puvodni": "Hobumil", "nove": "Benedikt", "kritik": "PONECHAT",
             "duvod": "Whisper jméno neslyšel"}
ZAMITNUTY = {"replika": 7, "puvodni": "Benouš", "nove": "Bohumil", "kritik": "PONECHAT",
             "duvod": "nové jméno ve slovníčku jmen není"}


def _skoro_sam_se_jmeny(tmp_path: Path, monkeypatch) -> tuple[Path, list[str], dict]:
    """Po `prirad --zuzene`, `jmena/trideni.json` (1 automatický, 2 sporné, 1 vyřazený) a `stranka`;
    vrací složku, celý výsledek stránky (schválit první sporné, zamítnout druhé) a kontrolu."""
    slozka, _ = _skoro_sam_po_prirad(tmp_path, monkeypatch)
    seznam = json.loads((slozka / TRANSAKCE).read_text(encoding="utf-8"))
    seznam[0]["content"] = "replika 0 Hobumil a Hobumil"
    (slozka / TRANSAKCE).write_text(json.dumps(seznam, ensure_ascii=False), encoding="utf-8")
    (slozka / "jmena").mkdir()
    (slozka / "jmena" / "trideni.json").write_text(json.dumps(
        {"navrzeno": 4, "proslo_kritikem": 3, "automaticky": [AUTO], "sporne": [SCHVALENY, ZAMITNUTY],
         "vyrazene": [dict(ZAMITNUTY, kritik="VYŘADIT")]}, ensure_ascii=False), encoding="utf-8")
    assert _cli("stranka", str(slozka)) == 0
    kontrola = _kontrola_json(slozka)
    n = len(kontrola["mapa"])
    _, titulek = _klic_a_titulek(_html_kontroly(slozka))
    radky = [titulek + ":"] + [f"{i} -" for i in range(1, n + 1)] + [f"{n + 1} schválit", f"{n + 2} zamítnout"]
    return slozka, radky, kontrola


def _dokonci_skoro_sam(tmp_path: Path, slozka: Path, radky: list[str], *navic: str,
                       denik: str = "denik.md") -> int:
    vys = tmp_path / "kontrola.txt"
    vys.write_text("\n".join(radky) + "\n", encoding="utf-8")
    return _cli("dokonci", str(slozka), "--vysledek", str(vys), "--banka", str(tmp_path / "banka"),
                "--denik", str(tmp_path / denik), *navic)


def test_dokonci_automaticka_a_schvalena_jmena_s_G(tmp_path, monkeypatch, capsys):
    slozka, radky, kontrola = _skoro_sam_se_jmeny(tmp_path, monkeypatch)
    assert _dokonci_skoro_sam(tmp_path, slozka, radky) == 0
    prepis = json.loads((slozka / "prepis.json").read_text(encoding="utf-8"))
    assert prepis[0]["text"] == "replika 0 Bohumil[G] a Benedikt[G]"
    assert prepis[7]["text"] == "replika 7 Benouš"  # zamítnutý návrh se nepoužije
    assert sum(p["text"].count("[G]") for p in prepis) == 2
    assert "replika 0 Bohumil[G] a Benedikt[G]" in (slozka / "prepis.md").read_text(encoding="utf-8")
    pouzito = json.loads((slozka / "jmena" / "pouzito.json").read_text(encoding="utf-8"))
    zaznam = [{k: n[k] for k in ("replika", "puvodni", "nove")} for n in (AUTO, SCHVALENY)]
    assert pouzito == {"otisk": kontrola["otisk"], "automaticky": zaznam[:1], "schvaleno": zaznam[1:]}
    radek = _datove_radky(tmp_path / "denik.md")[0]
    assert radek.endswith("| 4 | 3 | 1 | 1 | 1 | skoro sám |")  # navrženo, kritik, schváleno, vráceno, autom.

    # znovu s jiným deníkem: pouzito.json už existuje → druhé použití by opravilo další výskyt
    pred = (slozka / "prepis.json").read_text(encoding="utf-8")
    capsys.readouterr()
    assert _dokonci_skoro_sam(tmp_path, slozka, radky, denik="denik2.md") == 1
    assert "pouzito.json" in capsys.readouterr().err
    assert (slozka / "prepis.json").read_text(encoding="utf-8") == pred
    assert not (tmp_path / "denik2.md").exists()


def test_dokonci_vypise_nevyplnena_sporna_jmena(tmp_path, monkeypatch, capsys):
    slozka, radky, _ = _skoro_sam_se_jmeny(tmp_path, monkeypatch)
    capsys.readouterr()
    assert _dokonci_skoro_sam(tmp_path, slozka, radky[:-1]) == 0  # druhé sporné jméno nevyplněno
    assert "schváleno 1, zamítnuto 0, nevyplněno 1 z 2" in capsys.readouterr().out


def test_dokonci_pad_deniku_nezapise_pouzito(tmp_path, monkeypatch, capsys):
    slozka, radky, _ = _skoro_sam_se_jmeny(tmp_path, monkeypatch)

    def pad(*_):
        raise ValueError("pád zápisu deníku")

    monkeypatch.setattr(plaud_mluvci, "zapis_radek", pad)
    assert _dokonci_skoro_sam(tmp_path, slozka, radky) == 1
    assert "pád zápisu deníku" in capsys.readouterr().err
    assert not (slozka / "jmena" / "pouzito.json").exists()


def _nic_nezapsano(tmp_path: Path, slozka: Path) -> None:
    assert not (slozka / "prepis.json").exists() and not (slozka / "prepis.md").exists()
    assert not (slozka / "jmena" / "pouzito.json").exists()
    assert not (tmp_path / "denik.md").exists()


def test_dokonci_vysledek_z_jine_stranky_kod_1(tmp_path, monkeypatch, capsys):
    slozka, radky, kontrola = _skoro_sam_se_jmeny(tmp_path, monkeypatch)
    cesta_trideni = slozka / "jmena" / "trideni.json"
    trideni = json.loads(cesta_trideni.read_text(encoding="utf-8"))
    # jiná sporná jména: třídění se změnilo po vygenerování stránky
    cesta_trideni.write_text(json.dumps(dict(trideni, sporne=[SCHVALENY]), ensure_ascii=False), encoding="utf-8")
    capsys.readouterr()
    assert _dokonci_skoro_sam(tmp_path, slozka, radky) == 1
    assert "Výsledek patří k jiné stránce" in capsys.readouterr().err
    _nic_nezapsano(tmp_path, slozka)
    # jiná mapa mluvčích (nový prirad bez nové stránky)
    cesta_trideni.write_text(json.dumps(trideni, ensure_ascii=False), encoding="utf-8")
    cesta_kontroly = slozka / "kontrola" / "kontrola.json"
    cesta_kontroly.write_text(json.dumps(
        dict(kontrola, mapa=dict(kontrola["mapa"], **{"1": kontrola["mapa"]["1"] + 1}))), encoding="utf-8")
    assert _dokonci_skoro_sam(tmp_path, slozka, radky) == 1
    assert "Výsledek patří k jiné stránce" in capsys.readouterr().err
    _nic_nezapsano(tmp_path, slozka)
    # starý titulek bez otisku
    cesta_kontroly.write_text(json.dumps(kontrola), encoding="utf-8")
    assert _dokonci_skoro_sam(tmp_path, slozka, ["Kontrola mluvčích:"] + radky[1:]) == 1
    assert "Výsledek patří k jiné stránce" in capsys.readouterr().err
    _nic_nezapsano(tmp_path, slozka)


def test_dokonci_zuzene_bez_trideni_kod_1(tmp_path, monkeypatch, capsys):
    slozka, _ = _skoro_sam_po_prirad(tmp_path, monkeypatch)
    kontrola = _kontrola_json(slozka)
    radky = [f"Kontrola mluvčích {kontrola['otisk']}:"] + [f"{i} -" for i in range(1, len(kontrola["mapa"]) + 1)]
    capsys.readouterr()
    assert _dokonci_skoro_sam(tmp_path, slozka, radky) == 1
    assert "spusť jmena-trideni, i s prázdnými návrhy" in capsys.readouterr().err
    _nic_nezapsano(tmp_path, slozka)


def test_dokonci_zuzene_se_slovnikem_kod_1(tmp_path, monkeypatch, capsys):
    slozka, radky, _ = _skoro_sam_se_jmeny(tmp_path, monkeypatch)
    slovnik = tmp_path / "z-nahravek.md"
    slovnik.write_text("# Jména\n\n- „Benouš“ → **Bohumil** (test)\n", encoding="utf-8")
    capsys.readouterr()
    assert _dokonci_skoro_sam(tmp_path, slozka, radky, "--slovnik", str(slovnik)) == 1
    assert "nálezy slovníku jdou přes jmena-trideni" in capsys.readouterr().err
    _nic_nezapsano(tmp_path, slozka)
    assert not (slozka / "navrhy-ze-slovniku.json").exists()


def test_jmena_po_skoro_sam_kod_1(tmp_path, monkeypatch, capsys):
    slozka, radky, _ = _skoro_sam_se_jmeny(tmp_path, monkeypatch)
    assert _dokonci_skoro_sam(tmp_path, slozka, radky) == 0
    pred = (slozka / "prepis.json").read_text(encoding="utf-8")
    navrhy = _navrhy(tmp_path, [{"replika": 7, "puvodni": "Benouš", "nove": "Bohumil"}])
    vys = _vysledek(tmp_path, "jmena.txt", "Oprava jmen x", ["1 schválit"])
    capsys.readouterr()
    assert _cli("jmena", str(slozka), "--navrhy", str(navrhy), "--vysledek", str(vys)) == 1
    assert "nahrávka šla postupem skoro sám – opravy jmen jen přes stránku kontroly" in capsys.readouterr().err
    assert (slozka / "prepis.json").read_text(encoding="utf-8") == pred


# --- jmena-trideni (bez audia, bez ffmpeg, bez Whisperu) ---

TRIDENI_REPLIKY = [(0.0, 3.0, "Tady je Cyryl doma"), (5.0, 8.0, "jela do Lotky"), (20.0, 23.0, "byl tam Hobumil"),
                   (30.0, 33.0, "a Hobumil přišel"), (40.0, 43.0, "to řekl Bohumile")]
TRIDENI_JMENA = """# Slovníček jmen

## Přezdívky
- **Benouš** – Bohumil Novák (bohumil-novak.md)

## Žijící
- Alena Nováková
- Cyril Dvořák

## Obce
- Nová Lhota

## Jen ke schválení
- Kopec
"""
TRIDENI_SLOVNIK = """# Jména z nahrávek

## Doložené zkomoleniny (nahrazují se automaticky)
- „Hobumil“ → **Bohumil** (test)

## Jen ke schválení
- „Lotky“ → **Lhoty** (test)
"""


def _trideni_slozka(tmp_path: Path, repliky=TRIDENI_REPLIKY) -> Path:
    slozka = tmp_path / "2026-01-01-trideni"
    slozka.mkdir()
    seznam = [{"start_time": round(s * 1000), "end_time": round(k * 1000), "content": t,
               "original_speaker": "Speaker 1"} for s, k, t in repliky]
    (slozka / TRANSAKCE).write_text(json.dumps(seznam, ensure_ascii=False), encoding="utf-8")
    return slozka


def _trideni_argy(tmp_path: Path, slozka: Path, navrhy: list[dict], jmena: str = TRIDENI_JMENA,
                  slovnik: str = TRIDENI_SLOVNIK, jina_text: str = "tady je doma") -> list[str]:
    (tmp_path / "jmena.md").write_text(jmena, encoding="utf-8")
    (tmp_path / "prezdivky.md").write_text("# Přezdívky z rozhovorů\n", encoding="utf-8")
    (tmp_path / "z-nahravek.md").write_text(slovnik, encoding="utf-8")
    jina = tmp_path / "jina-transakce.json"
    jina.write_text(json.dumps([{"start_time": 0, "end_time": 1000, "content": jina_text}], ensure_ascii=False),
                    encoding="utf-8")
    return ["jmena-trideni", str(slozka), "--navrhy", str(_navrhy(tmp_path, navrhy, "navrhy-jmen.json")),
            "--slovnik", str(tmp_path / "z-nahravek.md"), "--prepisy", str(slozka / TRANSAKCE), str(jina),
            "--jmena", str(tmp_path / "jmena.md"), str(tmp_path / "prezdivky.md")]


def _whisper(slozka: Path, i: int, slova: list[tuple[str, float]]) -> None:
    cil = slozka / "whisper-jmena"
    cil.mkdir(exist_ok=True)
    (cil / f"{i}.json").write_text(json.dumps(
        {"od": 0.0, "slova": [{"slovo": s, "start": t, "konec": t + 0.3} for s, t in slova]},
        ensure_ascii=False), encoding="utf-8")


def test_cmd_jmena_trideni_zapise_trideni_a_nalezy_slovniku(tmp_path, capsys):
    slozka = _trideni_slozka(tmp_path)
    navrhy = [{"replika": 0, "puvodni": "Cyryl", "nove": "Cyril", "kritik": "PONECHAT"},
              {"replika": 1, "puvodni": "Lotky", "nove": "Lhoty", "kritik": "VYŘADIT"},
              {"replika": 3, "puvodni": "Hobumil", "nove": "Bohumil", "kritik": "VYŘADIT"},
              {"replika": 4, "puvodni": "Bohumile", "nove": "Bohumil", "kritik": "PONECHAT"}]
    argy = _trideni_argy(tmp_path, slozka, navrhy)

    # výpis nálezů slovníku: jen to, co v návrzích session není; nic se nezapíše
    capsys.readouterr()
    assert _cli(*argy, "--jen-vypis-slovniku") == 0
    assert json.loads(capsys.readouterr().out) == [
        {"replika": 2, "puvodni": "Hobumil", "nove": "Bohumil", "zdroj": "slovník"}]
    assert not (slozka / "jmena").exists()

    # výpis jde do návrhů a kritik ho posoudí
    navrhy.append({"replika": 2, "puvodni": "Hobumil", "nove": "Bohumil", "zdroj": "slovník", "kritik": "PONECHAT"})
    argy = _trideni_argy(tmp_path, slozka, navrhy)
    _whisper(slozka, 0, [("Cyril", 1.0)])
    for i in (1, 2, 3):
        _whisper(slozka, i, [])
    _whisper(slozka, 4, [("Bohumil", 41.0)])
    assert _cli(*argy) == 0
    assert "automaticky 2, na stránku 1, vyřazeno 2" in capsys.readouterr().out
    trideni = json.loads((slozka / "jmena" / "trideni.json").read_text(encoding="utf-8"))
    assert trideni["navrzeno"] == 5 and trideni["proslo_kritikem"] == 3
    assert [(a["replika"], a["nove"]) for a in trideni["automaticky"]] == [(0, "Cyril"), (2, "Bohumil")]
    slovnikovy = trideni["automaticky"][1]
    assert slovnikovy["zdroj"] == "slovník" and slovnikovy["kritik"] == "PONECHAT"
    assert [(s["replika"], s["puvodni"]) for s in trideni["sporne"]] == [(4, "Bohumile")]
    assert "tvar skutečného jména" in trideni["sporne"][0]["duvod"]
    assert sorted(v["replika"] for v in trideni["vyrazene"]) == [1, 3]
    # přepis Plaudu se tříděním nemění
    assert json.loads((slozka / TRANSAKCE).read_text(encoding="utf-8"))[0]["content"] == "Tady je Cyryl doma"


def test_cmd_jmena_trideni_bez_whisperu_kod_1(tmp_path, capsys):
    slozka = _trideni_slozka(tmp_path, TRIDENI_REPLIKY[:2])  # bez „Hobumil“: nálezy slovníku nejsou
    argy = _trideni_argy(tmp_path, slozka, [{"replika": 0, "puvodni": "Cyryl", "nove": "Cyril",
                                             "kritik": "PONECHAT"}])
    assert _cli(*argy) == 1
    assert "spusť whisper_jmena.py" in capsys.readouterr().err
    assert not (slozka / "jmena" / "trideni.json").exists()


def test_cmd_jmena_trideni_nepouzitelny_navrh_kod_1(tmp_path, capsys):
    slozka = _trideni_slozka(tmp_path, TRIDENI_REPLIKY[:2])  # bez „Hobumil“: nálezy slovníku nejsou
    argy = _trideni_argy(tmp_path, slozka, [{"replika": 0, "puvodni": "Cyrill", "nove": "Cyril",
                                             "kritik": "PONECHAT"}])
    for i in range(2):
        _whisper(slozka, i, [("Cyril", 1.0)])
    assert _cli(*argy) == 1
    assert "Cyrill" in capsys.readouterr().err
    assert not (slozka / "jmena" / "trideni.json").exists()


def test_cmd_jmena_trideni_prazdne_navrhy(tmp_path, capsys):
    slozka = _trideni_slozka(tmp_path, TRIDENI_REPLIKY[:2])
    capsys.readouterr()
    assert _cli(*_trideni_argy(tmp_path, slozka, [])) == 0
    assert "automaticky 0, na stránku 0, vyřazeno 0" in capsys.readouterr().out
    assert json.loads((slozka / "jmena" / "trideni.json").read_text(encoding="utf-8")) == {
        "navrzeno": 0, "proslo_kritikem": 0, "automaticky": [], "sporne": [], "vyrazene": []}


def test_cmd_jmena_trideni_nikdy_automaticky_prazdne_kod_1(tmp_path, capsys):
    slozka = _trideni_slozka(tmp_path, TRIDENI_REPLIKY[:2])
    capsys.readouterr()
    assert _cli(*_trideni_argy(tmp_path, slozka, []), "--nikdy-automaticky", "") == 1
    assert ("--nikdy-automaticky je prázdné – zadej cestu k souboru, nebo přepínač vynech."
            in capsys.readouterr().err)
    assert not (slozka / "jmena").exists()


def test_cmd_jmena_trideni_nikdy_automaticky_chybejici_soubor_kod_1(tmp_path, capsys):
    slozka = _trideni_slozka(tmp_path, TRIDENI_REPLIKY[:2])
    neni = tmp_path / "nikdy-neni.txt"
    capsys.readouterr()
    assert _cli(*_trideni_argy(tmp_path, slozka, []), "--nikdy-automaticky", str(neni)) == 1
    assert str(neni) in capsys.readouterr().err
    assert not (slozka / "jmena").exists()


def test_cmd_jmena_trideni_jmeno_ze_seznamu_nikdy_na_stranku(tmp_path):
    # týž návrh jako u _trideni_cyril, který bez seznamu jde automaticky; se seznamem jde na stránku
    slozka = _trideni_slozka(tmp_path, [(0.0, 3.0, "Tady je Cyryl doma"), (20.0, 23.0, "jela")])
    argy = _trideni_argy(tmp_path, slozka, [{"replika": 0, "puvodni": "Cyryl", "nove": "Cyril",
                                             "kritik": "PONECHAT"}])
    _whisper(slozka, 0, [("Cyril", 1.0)])
    nikdy = tmp_path / "nikdy.txt"
    nikdy.write_text("# jména, která se nikdy neopravují automaticky\nCyril\n", encoding="utf-8")
    assert _cli(*argy, "--nikdy-automaticky", str(nikdy)) == 0
    trideni = json.loads((slozka / "jmena" / "trideni.json").read_text(encoding="utf-8"))
    assert trideni["automaticky"] == []
    assert "nikdy" in trideni["sporne"][0]["duvod"]


def test_cmd_jmena_trideni_bez_seznamu_nikdy_automaticky(tmp_path):
    trideni = _trideni_cyril(tmp_path, [(0.0, 3.0, "Tady je Cyryl doma"), (20.0, 23.0, "jela")], [("Cyril", 1.0)])
    assert [a["nove"] for a in trideni["automaticky"]] == ["Cyril"] and trideni["sporne"] == []


def _trideni_cyril(tmp_path: Path, repliky, slova: list[tuple[str, float]]) -> dict:
    slozka = _trideni_slozka(tmp_path, repliky)
    argy = _trideni_argy(tmp_path, slozka, [{"replika": 0, "puvodni": "Cyryl", "nove": "Cyril",
                                             "kritik": "PONECHAT"}])
    _whisper(slozka, 0, slova)
    assert _cli(*argy) == 0
    return json.loads((slozka / "jmena" / "trideni.json").read_text(encoding="utf-8"))


def test_cmd_jmena_trideni_slovo_whisperu_mimo_okno_na_stranku(tmp_path):
    # replika končí ve 3 s, okno sahá do 5 s; Whisper slyšel „Cyril“ v 6 s (3 s za koncem)
    trideni = _trideni_cyril(tmp_path, [(0.0, 3.0, "Tady je Cyryl doma"), (20.0, 23.0, "jela")], [("Cyril", 6.0)])
    assert trideni["automaticky"] == []
    assert "(4)" in trideni["sporne"][0]["duvod"]


def test_cmd_jmena_trideni_jmeno_uz_v_sousedni_replice_na_stranku(tmp_path):
    # sousední replika začíná 1 s po konci (v okně 2 s) a jméno už obsahuje; Whisper ho slyšel jen jednou
    trideni = _trideni_cyril(tmp_path, [(0.0, 3.0, "Tady je Cyryl doma"), (4.0, 6.0, "a Cyril taky")],
                             [("Cyril", 1.0)])
    assert trideni["automaticky"] == []
    assert "(4)" in trideni["sporne"][0]["duvod"]


def test_cmd_jmena_trideni_preskocena_polozka_slovniku_na_stranku(tmp_path):
    slozka = _trideni_slozka(tmp_path, [(0.0, 3.0, "byl v horní Hobumil"), (20.0, 23.0, "jela")])
    jmena = TRIDENI_JMENA.replace("- Nová Lhota\n", "- Nová Lhota\n- Horní Bohumil\n")
    slovnik = TRIDENI_SLOVNIK.replace("- „Hobumil“ → **Bohumil** (test)",
                                      "- „horní Hobumil“ → **Horní Bohumil** (test)")
    nalez = {"replika": 0, "puvodni": "horní Hobumil", "nove": "Horní Bohumil", "zdroj": "slovník",
             "kritik": "PONECHAT"}
    argy = _trideni_argy(tmp_path, slozka, [nalez], jmena=jmena, slovnik=slovnik, jina_text="tady je horní doma")
    _whisper(slozka, 0, [("Horní", 1.0), ("Bohumil", 1.3)])
    assert _cli(*argy) == 0
    trideni = json.loads((slozka / "jmena" / "trideni.json").read_text(encoding="utf-8"))
    assert trideni["navrzeno"] == 1 and trideni["automaticky"] == []
    sporny = trideni["sporne"][0]
    assert (sporny["replika"], sporny["puvodni"], sporny["nove"]) == (0, "horní Hobumil", "Horní Bohumil")
    assert sporny["zdroj"] == "slovník" and "běžné slovo" in sporny["duvod"]


def test_cmd_jmena_trideni_nalez_slovniku_mimo_navrhy_kod_1(tmp_path, capsys):
    # replika má návrh session (Cyryl) i doloženou zkomoleninu (Hobumil), výpis slovníku do návrhů nešel
    slozka = _trideni_slozka(tmp_path, [(0.0, 3.0, "Cyryl a Hobumil"), (20.0, 23.0, "jela")])
    argy = _trideni_argy(tmp_path, slozka, [{"replika": 0, "puvodni": "Cyryl", "nove": "Cyril",
                                             "kritik": "PONECHAT"}])
    _whisper(slozka, 0, [("Cyril", 1.0), ("Bohumil", 2.0)])
    _whisper(slozka, 1, [])
    capsys.readouterr()
    assert _cli(*argy) == 1
    err = capsys.readouterr().err
    assert "1 nálezů slovníku není v" in err and "--jen-vypis-slovniku" in err and "kritikem" in err
    assert not (slozka / "jmena").exists()


def test_stranka_vzoru_nese_nazev_nahravky_a_odmitne_vysledek_jine(tmp_path):
    slozka = _nahravka(tmp_path, meta={"id": ID_PLAUDU, "name": "2026-01-01 10:00:00 Rozhovor"})
    assert _cli("ukazky", str(slozka), "--osoby", "Alena,Benouš") == 0
    html = (slozka / "vzory" / "index.html").read_text(encoding="utf-8")
    assert "<title>Vzory hlasů – 2026-01-01 10:00:00 Rozhovor</title>" in html
    radky = [_odpoved_vzoru(u) for u in _ukazky(slozka)]
    cizi = _vysledek(tmp_path, "cizi.txt", "Vzory hlasů – 2026-01-01 11:00:00 Rozhovor", radky)
    assert _cli("prirad", str(slozka), "--vysledek", str(cizi)) == 1
    vlastni = _vysledek(tmp_path, "vlastni.txt", "Vzory hlasů – 2026-01-01 10:00:00 Rozhovor", radky)
    assert _cli("prirad", str(slozka), "--vysledek", str(vlastni)) == 0

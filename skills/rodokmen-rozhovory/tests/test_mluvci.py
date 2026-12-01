import math

import numpy as np
import pytest

import banka
import mluvci
from plaud_mcp import Replika

A = [1.0, 0.0, 0.0]
B = [0.0, 1.0, 0.0]
C = [0.0, 0.0, 1.0]
NAN = [math.nan, math.nan, math.nan]


def _norm(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def _sum(zaklad, k):
    """Otisk blízko základu se šumem ±0,05 (deterministicky podle k)."""
    rng = np.random.default_rng(k)
    return _norm(np.asarray(zaklad) + rng.uniform(-0.05, 0.05, 3))


def _data(radky):
    """radky: (plaud, otisk nebo NAN, délka v s); repliky jdou za sebou po 10 s."""
    repliky, otisky = [], []
    for i, (plaud, v, delka) in enumerate(radky):
        repliky.append(Replika(i=i, start=10.0 * i, konec=10.0 * i + delka, text=f"r{i}", plaud=plaud))
        otisky.append(NAN if v is NAN else _norm(v))
    return repliky, np.array(otisky, dtype=float)


def test_osoba_klic():
    assert mluvci.osoba_klic("Benoušek") == "benousek"
    assert mluvci.osoba_klic("Kamil Novák") == "kamil-novak"
    assert mluvci.osoba_klic(" Alena ") == "alena"
    assert mluvci.osoba_klic("televize / rádio") == "televize---radio"


def test_jedno_jmeno_ve_dvou_zapisech():
    rep, o = _data([
        ("Speaker 1", _sum(A, 1), 5),
        ("Speaker 1", _sum(A, 2), 5),
        ("Speaker 1", _sum(A, 3), 5),
        ("Speaker 1", _sum(A, 4), 5),
    ])
    potvrzene = {0: "Alena", 1: "alena", 2: "Aleňa "}
    vz = mluvci.vzory(o, potvrzene)
    assert list(vz) == ["Alena"]
    assert np.allclose(vz["Alena"], _norm(o[0] + o[1] + o[2]))
    p = mluvci.prirad(rep, o, vz, potvrzene)
    assert [x.osoba for x in p] == ["Alena"] * 4
    pr = [_p(0, "Alena", 0.9), _p(1, "alena", 0.8), _p(2, "alena", 0.7), _p(3, "Benouš", 0.6)]
    reps = [_rep(i, "Speaker 1") for i in range(4)]
    assert mluvci.vetsina_plaudu(pr, reps) == {"Speaker 1": "Alena"}
    assert mluvci.rizikove(pr, reps) == [3, 2, 1, 0]


def test_vzor_s_nulovou_delkou_hlasi_osobu():
    _, o = _data([("S", A, 5), ("S", [-1.0, 0.0, 0.0], 5)])
    with pytest.raises(ValueError, match="Alena"):
        mluvci.vzory(o, {0: "Alena", 1: "Alena"})


def test_vzory_vynechaji_neosoby():
    _, o = _data([("Speaker 1", _sum(A, 1), 5), ("Speaker 1", _sum(B, 2), 5)])
    vz = mluvci.vzory(o, {0: "A", 1: "víc lidí"})
    assert set(vz) == {"A"}
    assert np.isclose(np.linalg.norm(vz["A"]), 1.0)


def test_vzory_prumer_normovany():
    _, o = _data([("S", A, 5), ("S", B, 5)])
    vz = mluvci.vzory(o, {0: "A", 1: "A"})
    assert np.allclose(vz["A"], _norm([1, 1, 0]))


def test_prirad_nejblizsi_a_rozdil():
    rep, o = _data([("S", A, 5), ("S", B, 5), ("S", [0.9, 0.1, 0.0], 5)])
    vz = mluvci.vzory(o, {0: "A", 1: "B"})
    p = mluvci.prirad(rep, o, vz, {0: "A", 1: "B"})
    assert p[2].osoba == "A"
    assert p[2].rozdil > 0.5
    assert p[2].potvrzeno is False and p[2].bez_otisku is False and p[2].neznamy is False
    assert p[0].potvrzeno is True and p[0].podobnost == 1.0 and p[0].rozdil == 1.0


def test_prirad_jeden_vzor_rozdil_je_podobnost():
    rep, o = _data([("S", A, 5), ("S", [0.8, 0.6, 0.0], 5)])
    vz = mluvci.vzory(o, {0: "A"})
    p = mluvci.prirad(rep, o, vz, {0: "A"})
    assert np.isclose(p[1].podobnost, 0.8)
    assert np.isclose(p[1].rozdil, p[1].podobnost)


def test_prah_neznamy_hranice():
    rep, o = _data([
        ("S", A, 5),
        ("S", [0.30, math.sqrt(1 - 0.09), 0.0], 5),
        ("S", [0.20, math.sqrt(1 - 0.04), 0.0], 5),
    ])
    vz = {"A": np.array(A)}
    p = mluvci.prirad(rep, o, vz, {0: "A"})
    assert np.isclose(p[1].podobnost, 0.30) and np.isclose(p[2].podobnost, 0.20)
    assert p[1].neznamy is False and p[1].osoba == "A"
    assert p[2].neznamy is True and p[2].osoba == "neznámý hlas"
    p = mluvci.prirad(rep, o, vz, {0: "A"}, prah_neznamy=None)
    assert p[1].neznamy is False and p[2].neznamy is False
    assert p[2].osoba == "A"


def test_bez_otisku_dedi_od_souseda_tehoz_plaud():
    rep, o = _data([
        ("Speaker 1", _sum(A, 1), 5),
        ("Speaker 2", NAN, 0.5),
        ("Speaker 2", _sum(B, 2), 5),
        ("Speaker 1", A, 5),
        ("Speaker 2", B, 5),
    ])
    vz = mluvci.vzory(o, {3: "A", 4: "B"})
    p = mluvci.prirad(rep, o, vz, {3: "A", 4: "B"})
    assert p[1].osoba == "B"
    assert p[1].bez_otisku is True
    assert p[1].podobnost == 0.0
    assert p[1].neznamy is False


def test_bez_otisku_nededi_neznamy():
    rep, o = _data([
        ("Speaker 1", A, 5),
        ("Speaker 1", B, 5),
        ("Speaker 1", B, 5),
        ("Speaker 1", _sum(B, 3), 5),
        ("Speaker 1", C, 5),
        ("Speaker 1", NAN, 0.5),
    ])
    vz = mluvci.vzory(o, {0: "A", 1: "B", 2: "B"})
    p = mluvci.prirad(rep, o, vz, {0: "A", 1: "B", 2: "B"})
    assert p[4].osoba == "neznámý hlas"
    assert p[5].osoba == "B"
    assert p[5].bez_otisku is True and p[5].neznamy is False


def test_bez_otisku_bez_souseda_je_neznamy():
    rep, o = _data([("Speaker 1", A, 5), ("Speaker 2", NAN, 0.5)])
    p = mluvci.prirad(rep, o, mluvci.vzory(o, {0: "A"}), {0: "A"})
    assert p[1].osoba == "neznámý hlas"
    assert p[1].neznamy is True and p[1].bez_otisku is True


def _p(i, osoba, podobnost, neznamy=False, bez_otisku=False, potvrzeno=False):
    return mluvci.Prirazeni(i=i, osoba=osoba, podobnost=podobnost, rozdil=0.1,
                            bez_otisku=bez_otisku, neznamy=neznamy, potvrzeno=potvrzeno)


def _rep(i, plaud):
    return Replika(i=i, start=float(i), konec=float(i) + 1, text="x", plaud=plaud)


def test_rizikove_poradi_a_strop():
    rep = [_rep(i, "Speaker 1") for i in range(8)]
    pr = [
        _p(0, "A", 1.0, potvrzeno=True),
        _p(1, "A", 0.9),
        _p(2, "A", 0.5),
        _p(3, "B", 0.8),
        _p(4, "neznámý hlas", 0.2, neznamy=True),
        _p(5, "A", 0.0, bez_otisku=True),
        _p(6, "A", 0.7),
        _p(7, "B", 0.6),
    ]
    assert mluvci.vetsina_plaudu(pr, rep) == {"Speaker 1": "A"}
    assert mluvci.rizikove(pr, rep) == [4, 7, 3, 2, 6, 1]
    assert mluvci.rizikove(pr, rep, strop=3) == [4, 7, 3]

    pr3 = [_p(i, "neznámý hlas", 0.1 * i, neznamy=True) for i in range(3)] + [_p(3, "A", 0.9)]
    rep3 = [_rep(i, "Speaker 1") for i in range(4)]
    assert mluvci.rizikove(pr3, rep3, strop=2) == [0, 1, 2]


def test_rizikove_nikdy_bez_otisku_ani_potvrzene():
    rep = [_rep(i, "Speaker 1") for i in range(3)]
    pr = [
        _p(0, "neznámý hlas", 0.0, neznamy=True, bez_otisku=True),
        _p(1, "B", 1.0, potvrzeno=True),
        _p(2, "A", 0.9),
    ]
    assert mluvci.rizikove(pr, rep) == [2]


def test_slepy_vzorek_opakovatelny_a_bez_vyloucenych():
    pr = [_p(i, "A", 0.9) for i in range(40)]
    pr[0] = _p(0, "A", 1.0, potvrzeno=True)
    pr[1] = _p(1, "A", 0.0, bez_otisku=True)
    vyloucene = {2, 3, 4}
    a = mluvci.slepy_vzorek(pr, vyloucene, seed="nahravka-1")
    b = mluvci.slepy_vzorek(pr, vyloucene, seed="nahravka-1")
    assert a == b
    assert len(a) == mluvci.VELIKOST_VZORKU == 12
    assert len(set(a)) == len(a)
    assert not set(a) & ({0, 1} | vyloucene)
    c = mluvci.slepy_vzorek(pr, vyloucene, seed="nahravka-2")
    assert c != a


def test_je_neosoba_a_ma_otisk():
    assert mluvci.je_neosoba("Víc lidí") and mluvci.je_neosoba("televize / rádio")
    assert not mluvci.je_neosoba("Alena")
    assert mluvci.ma_otisk(np.array(A)) and not mluvci.ma_otisk(np.array(NAN))


def test_stranka_kontroly_kratka_nahravka_ma_vzorek():
    # 20 replik jednoho hlasu bez rizika: dřív je všechny vzala stránka kontroly a vzorek zůstal prázdný
    rep = [_rep(i, "Speaker 1") for i in range(20)]
    pr = [_p(i, "A", 0.5 + 0.01 * i) for i in range(20)]
    riz, vzorek = mluvci.stranka_kontroly(pr, rep, seed="kratka")
    assert len(vzorek) == mluvci.VELIKOST_VZORKU
    assert sorted(riz + vzorek) == list(range(20))
    assert riz == sorted(riz, key=lambda i: pr[i].podobnost)
    assert (riz, vzorek) == mluvci.stranka_kontroly(pr, rep, seed="kratka")


def test_stranka_kontroly_neodlozi_neznamy_ani_nesouhlas():
    rep = [_rep(i, "Speaker 1") for i in range(10)]
    pr = ([_p(0, "neznámý hlas", 0.1, neznamy=True), _p(1, "B", 0.6)]
          + [_p(i, "A", 0.8) for i in range(2, 10)])
    riz, vzorek = mluvci.stranka_kontroly(pr, rep, seed="x")
    assert riz[:2] == [0, 1]
    assert not {0, 1} & set(vzorek)
    assert sorted(vzorek) == list(range(2, 10))  # zbylých 8 < 12 → vzorek vezme všechny
    assert riz == [0, 1]


def test_zuzena_nezname_mimo_strop():
    rep = [_rep(i, "Speaker 1") for i in range(18)]
    pr = ([_p(i, "neznámý hlas", 0.1 * (i + 1), neznamy=True) for i in range(3)]
          + [_p(i, "A", 0.5 + 0.01 * i) for i in range(3, 18)])
    riz, vzorek = mluvci.stranka_kontroly_zuzena(pr, rep, seed="x")
    assert mluvci.STROP_ZUZENE == 10 and mluvci.VZOREK_ZUZENE == 6
    assert len(riz) == 13
    assert riz[:3] == [0, 1, 2]
    assert not set(riz) & set(vzorek)


def test_zuzena_vzorek_i_z_nesouhlasu():
    # 20 nesouhlasných (většina plaudu je A), žádné ostatní: stránka vezme 10, vzorek 6 ze zbylých 10
    rep = [_rep(i, "Speaker 1") for i in range(40)]
    pr = ([_p(i, "A", 0.9, potvrzeno=True) for i in range(20)]
          + [_p(i, "B", 0.3 + 0.01 * i) for i in range(20, 40)])
    riz, vzorek = mluvci.stranka_kontroly_zuzena(pr, rep, seed="x")
    assert mluvci.vetsina_plaudu(pr, rep) == {"Speaker 1": "A"}
    assert len(riz) == 10 and len(vzorek) == 6
    assert set(riz) <= set(range(20, 40)) and set(vzorek) <= set(range(20, 40))


def test_zuzena_vzorek_mimo_stranku_a_opakovatelny():
    rep = [_rep(i, "Speaker 1") for i in range(30)]
    pr = [_p(0, "neznámý hlas", 0.1, neznamy=True)] + [_p(i, "A", 0.5 + 0.01 * i) for i in range(1, 30)]
    a = mluvci.stranka_kontroly_zuzena(pr, rep, seed="nahravka-1")
    assert a == mluvci.stranka_kontroly_zuzena(pr, rep, seed="nahravka-1")
    riz, vzorek = a
    assert len(riz) == 11 and len(vzorek) == 6
    assert not set(riz) & set(vzorek)
    assert len(set(vzorek)) == 6


def test_slepy_vzorek_malo_kandidatu():
    pr = [_p(0, "A", 0.9), _p(1, "A", 0.9), _p(2, "A", 1.0, potvrzeno=True)]
    assert sorted(mluvci.slepy_vzorek(pr, set(), seed="x")) == [0, 1]


def test_vyber_ukazek_rozdeli_sloucene_hlasy():
    radky = [("Speaker 1", _sum(A, k), 3 + k) for k in range(4)]
    radky += [("Speaker 1", _sum(B, 10 + k), 3 + k) for k in range(4)]
    rep, o = _data(radky)
    banka = {"A": np.array(A), "B": np.array(B)}
    uk = mluvci.vyber_ukazek(rep, o, banka)
    assert {u.navrh for u in uk} == {"A", "B"}
    assert all(u.plaud == "Speaker 1" for u in uk)
    # skupiny po 4 replikách → 2 nejdelší z každé
    assert sorted(u.i for u in uk if u.navrh == "A") == [2, 3]
    assert sorted(u.i for u in uk if u.navrh == "B") == [6, 7]


def test_vyber_ukazek_jednu_ze_silne_skupiny():
    rep, o = _data([("Speaker 1", _sum(A, k), 3 + k) for k in range(5)])
    uk = mluvci.vyber_ukazek(rep, o, {"A": np.array(A)})
    assert [u.i for u in uk] == [4]


def test_vyber_ukazek_vynecha_kratke_a_male_skupiny():
    rep, o = _data([
        ("Speaker 1", A, 2.4), ("Speaker 1", A, 2.4), ("Speaker 1", A, 2.4), ("Speaker 1", A, 5),
        ("Speaker 2", B, 5), ("Speaker 2", B, 5),
    ])
    assert mluvci.vyber_ukazek(rep, o, {"A": np.array(A), "B": np.array(B)}) == []


def test_vyber_ukazek_neznamy_tri_nejodlisnejsi():
    # pět replik daleko od banky A (podobnost ≈ 0); 3 a 4 jsou téměř shodné
    vektory = [C, [0.0, 1.0, 0.1], [0.0, 0.7, 0.7], [0.0, 0.69, 0.72], [0.0, 0.71, 0.70]]
    delky = [4, 9, 5, 6, 7]
    rep, o = _data([("Speaker 2", v, d) for v, d in zip(vektory, delky)])
    uk = mluvci.vyber_ukazek(rep, o, {"A": np.array(A)})
    assert [u.navrh for u in uk] == ["neznámý"] * 3
    assert uk[0].i == 1
    assert uk[1].i == 0  # nejdál od nejdelší (B-ish)
    assert len({u.i for u in uk}) == 3


def test_vyber_ukazek_prazdna_banka():
    rep, o = _data(
        [("Speaker 1", _sum(A, k), 4 + k) for k in range(3)]
        + [("Speaker 2", _sum(B, 10 + k), 4 + k) for k in range(4)]
    )
    uk = mluvci.vyber_ukazek(rep, o, {})
    assert uk and all(u.navrh == "neznámý" for u in uk)
    assert {u.plaud for u in uk} == {"Speaker 1", "Speaker 2"}
    assert [u.plaud for u in uk] == sorted(u.plaud for u in uk)


def _banka(tmp_path, osoby):
    """Banka ve tvaru, jaký vrací nacti_banku: klíč = původní jméno z pole `osoba`."""
    for jmeno, v in osoby.items():
        assert banka.pridej_do_banky(tmp_path, jmeno, _norm(v), "n1", 0.0, 5.0, "uživatel")
    return banka.nacti_banku(tmp_path)


def test_zuzene_jedna_ukazka_na_mluvciho(tmp_path):
    rep, o = _data(
        [("Speaker 1", _sum(A, k), d) for k, d in enumerate([3, 6, 4, 3.5])]
        + [("Speaker 2", _sum(B, 10 + k), 8) for k in range(2)]
        + [("Speaker 3", _sum(C, 20 + k), 2.0) for k in range(3)]
    )
    uk = mluvci.vyber_ukazek_zuzene(rep, o, _banka(tmp_path, {}), [])
    assert [(u.i, u.plaud, u.navrh) for u in uk] == [(1, "Speaker 1", mluvci.PLAUD_MLUVCI)]


def test_zuzene_dve_ukazky_osoby_z_vahani(tmp_path):
    # Plaud slil Alenu a Benouše do jednoho mluvčího; navrh je jen interní štítek, kontroluje se pokrytí
    alena = [("Speaker 1", _sum(A, k), 3 + k) for k in range(5)]
    benous = [("Speaker 1", _sum(B, 10 + k), 3 + k) for k in range(4)]
    rep, o = _data(alena + benous)
    b = _banka(tmp_path, {"Alena": A, "Benouš": B})
    assert set(b) == {"Alena", "Benouš"}
    uk = mluvci.vyber_ukazek_zuzene(rep, o, b, ["Alena", "Benouš"])
    ids = [u.i for u in uk]
    assert len(ids) == len(set(ids)) == 5  # 1 mluvčí Plaudu + 2 + 2
    assert any(i < 5 for i in ids) and any(i >= 5 for i in ids)
    assert [u.navrh for u in uk].count("Alena") == 2 and [u.navrh for u in uk].count("Benouš") == 2


def test_zuzene_osoba_mimo_banku_a_neohlasena(tmp_path):
    alena = [("Speaker 1", _sum(A, k), 3 + k) for k in range(4)]
    dora = [("Speaker 2", _sum(B, 10 + k), 3 + k) for k in range(4)]
    rep, o = _data(alena + dora)
    b = _banka(tmp_path, {"Alena": A, "Dora": B})
    uk = mluvci.vyber_ukazek_zuzene(rep, o, b, ["Alena", "Cyril"])
    navrhy = {u.navrh for u in uk}
    assert "Cyril" not in navrhy and "Dora" not in navrhy
    assert "Alena" in navrhy


def test_bez_vzoru_a_doplnek():
    radky = [("Speaker 1", _sum(A, k), 3 + k) for k in range(6)]
    # hlas C kolísá víc než šum ±0,05 (vzdálenost mezi replikami C ≈ 0,02–0,08)
    radky += [("Speaker 1", v, 3 + k) for k, v in enumerate([C, [0.0, 0.2, 1.0], [0.0, -0.2, 1.0]])]
    rep, o = _data(radky)
    potvrzene = {0: "A", 1: "A"}
    vz = mluvci.vzory(o, potvrzene)
    assert mluvci.bez_vzoru(["A", "C"], vz) == ["C"]
    assert mluvci.bez_vzoru(["a", "nevím", "C"], vz) == ["C"]
    vynech = {5}
    # nejdelší replika (i 4, 7 s) je A, repliky C jsou kratší – výběr se musí řídit odlišností od vzorů
    assert [u.i for u in mluvci.vyber_doplnku(rep, o, vz, vynech, n=1)] in ([6], [7], [8])
    assert {u.i for u in mluvci.vyber_doplnku(rep, o, vz, vynech, n=2)} <= {6, 7, 8}
    doplnek = mluvci.vyber_doplnku(rep, o, vz, vynech)
    assert all(u.navrh == "doplněk" for u in doplnek)
    assert all(u.i != 5 for u in doplnek)
    assert len(doplnek) == 6
    assert len({u.i for u in doplnek}) == 6
    assert doplnek[0].podobnost == min(u.podobnost for u in doplnek)


def test_doplnek_kratke_a_bez_otisku_vynecha():
    rep, o = _data([("Speaker 1", C, 2.4), ("Speaker 1", NAN, 5), ("Speaker 1", A, 5)])
    vz = {"A": np.array(A)}
    assert [u.i for u in mluvci.vyber_doplnku(rep, o, vz, set())] == [2]
    assert mluvci.vyber_doplnku(rep, o, vz, {2}) == []


def test_nepojmenovani():
    rep = (
        [_rep(i, "Speaker 1") for i in range(3)]
        + [_rep(i, "Speaker 3") for i in range(3, 6)]
        + [_rep(i, "Speaker 4") for i in range(6, 8)]
    )
    potvrzene = {0: "Alena", 3: "nevím"}
    assert mluvci.nepojmenovani(rep, potvrzene) == ["Speaker 3"]


def test_kratke_repliky_bez_vzoru():
    rep, o = _data([
        ("Speaker 1", A, 5),
        ("Speaker 2", NAN, 0.5),
        ("Speaker 2", NAN, 0.6),
        ("Speaker 2", _sum(B, 4), 5),
    ])
    potvrzene = {0: "Alena", 1: "Benouš", 2: "Benouš"}
    vz = mluvci.vzory(o, potvrzene)
    assert set(vz) == {"Alena"}
    p = mluvci.prirad(rep, o, vz, potvrzene, prah_neznamy=None)
    assert [x.osoba for x in p[:3]] == ["Alena", "Benouš", "Benouš"]
    assert p[3].osoba == "Alena"


def test_prirad_bez_vzoru_vubec():
    rep, o = _data([("Speaker 1", A, 5), ("Speaker 1", NAN, 0.5)])
    p = mluvci.prirad(rep, o, {}, {}, prah_neznamy=None)
    assert p[0].neznamy is True and p[0].osoba == "neznámý hlas"
    assert p[1].neznamy is True

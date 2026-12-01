import numpy as np
import pytest

import otisky
from plaud_mcp import Replika

SR = 16000


def _rep(i, start, konec):
    return Replika(i=i, start=start, konec=konec, text="x", plaud="A")


def _model(kus):
    return np.array([len(kus), 1.0, 0.0])


def test_kratka_replika_bez_otisku():
    audio = np.zeros(5 * SR, dtype=np.float32)
    o = otisky.spocitej_otisky(audio, [_rep(0, 1.0, 1.5)], _model)
    assert np.isnan(o[0]).all()


def test_dlouha_replika_orizne_20_s():
    audio = np.zeros(30 * SR, dtype=np.float32)
    videno = []

    def model(kus):
        videno.append(len(kus))
        return np.array([1.0, 1.0, 0.0])

    otisky.spocitej_otisky(audio, [_rep(0, 0.0, 30.0)], model)
    assert videno == [20 * SR]


def test_normovani():
    audio = np.zeros(10 * SR, dtype=np.float32)
    o = otisky.spocitej_otisky(audio, [_rep(0, 0.0, 2.0), _rep(1, 2.0, 5.0)], _model)
    for i in range(2):
        assert np.linalg.norm(o[i]) == pytest.approx(1.0)


def test_nan_z_modelu():
    audio = np.zeros(5 * SR, dtype=np.float32)
    o = otisky.spocitej_otisky(audio, [_rep(0, 0.0, 2.0)], lambda kus: np.array([np.nan, 1.0, 0.0]))
    assert np.isnan(o[0]).all()


def test_nekonecno_z_modelu():
    audio = np.zeros(5 * SR, dtype=np.float32)
    o = otisky.spocitej_otisky(audio, [_rep(0, 0.0, 2.0)], lambda kus: np.array([np.inf, 1.0, 0.0]))
    assert np.isnan(o[0]).all()


def test_uloz_nacti(tmp_path):
    o = np.array([[1.0, 0.0, 0.0], [np.nan, np.nan, np.nan], [0.0, 0.6, 0.8]])
    otisky.uloz_otisky(tmp_path, o)
    np.testing.assert_array_equal(otisky.nacti_otisky(tmp_path), o)


def test_nacti_ignoruje_dalsi_klice(tmp_path):
    o = np.eye(3)
    np.savez(tmp_path / "otisky.npz", o=o, o1=o * 2, o2=o * 3)
    np.testing.assert_array_equal(otisky.nacti_otisky(tmp_path), o)


def test_presne_0_8_s_ma_otisk():
    audio = np.zeros(5 * SR, dtype=np.float32)
    o = otisky.spocitej_otisky(audio, [_rep(0, 0.02, 0.82)], _model)
    assert o.shape == (1, 3)
    assert not np.isnan(o[0]).any()


def test_replika_za_koncem_audia_vyhodi_chybu():
    audio = np.zeros(5 * SR, dtype=np.float32)
    with pytest.raises(ValueError, match="1"):
        otisky.spocitej_otisky(audio, [_rep(0, 0.0, 2.0), _rep(1, 6.0, 8.0)], _model)

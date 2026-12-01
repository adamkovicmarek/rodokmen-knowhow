"""Přiřazení mluvčích replikám podle otisku hlasu, výběr replik ke kontrole a ukázek k poslechu.

Otisky jsou normované vektory (řádek NaN = replika bez otisku), podobnost = skalární součin.
Index repliky `Replika.i` je zároveň řádek v poli otisků. Jména osob se porovnávají přes
`osoba_klic`. Modul neimportuje torch ani pyannote.
"""
from __future__ import annotations

import random
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

from otisky import MIN_DELKA_OTISKU  # noqa: F401  (konstanta plánu dostupná i jako mluvci.MIN_DELKA_OTISKU)
from plaud_mcp import Replika

MIN_DELKA_UKAZKY = 2.5
PRAH_BANKA = 0.40
PRAH_NEZNAMY = 0.25
STROP_KONTROLY = 30
VELIKOST_VZORKU = 12
STROP_ZUZENE = 10
VZOREK_ZUZENE = 6
MIN_DELKA_BANKA = 3.0

NEOSOBY = frozenset({"víc lidí", "nevím", "televize / rádio"})
NEZNAMY_HLAS = "neznámý hlas"
NEZNAMY = "neznámý"
DOPLNEK = "doplněk"
MIN_REPLIK_PLAUDU = 3
UKAZEK_NA_OSOBU = 2
PLAUD_MLUVCI = "mluvčí Plaudu"

_UKAZEK_Z_NEZNAME = 3
_MIN_SKUPINA_UKAZEK = 3
_SILNA_SKUPINA_POCET = 5
_SILNA_SKUPINA_MEDIAN = 0.55


@dataclass(frozen=True)
class Prirazeni:
    i: int
    osoba: str
    podobnost: float
    rozdil: float
    bez_otisku: bool
    neznamy: bool
    potvrzeno: bool


@dataclass(frozen=True)
class Ukazka:
    i: int
    plaud: str
    navrh: str
    podobnost: float


def osoba_klic(jmeno: str) -> str:
    bez_diakritiky = "".join(
        z for z in unicodedata.normalize("NFKD", jmeno) if not unicodedata.combining(z)
    )
    return bez_diakritiky.strip().lower().replace(" ", "-").replace("/", "-")


_KLICE_NEOSOB = frozenset(osoba_klic(n) for n in NEOSOBY)


def je_neosoba(jmeno: str) -> bool:
    """„víc lidí“, „nevím“, „televize / rádio“ (v libovolném zápisu) – nejde o osobu."""
    return osoba_klic(jmeno) in _KLICE_NEOSOB


def ma_otisk(o_radek: np.ndarray) -> bool:
    """Řádek pole otisků je platný otisk (bez NaN)."""
    return bool(np.isfinite(o_radek).all())


def _ma_otisk(o: np.ndarray, i: int) -> bool:
    return ma_otisk(o[i])


def _delka(r: Replika) -> float:
    return r.konec - r.start


def normuj(v: np.ndarray, chyba: str) -> np.ndarray:
    """Vektor na jednotkovou délku; nulová délka je ValueError s hláškou `chyba`."""
    norma = np.linalg.norm(v)
    if norma == 0:
        raise ValueError(chyba)
    return v / norma


def _tvary_jmen(potvrzene: dict[int, str]) -> dict[str, str]:
    """osoba_klic → první zadaný tvar jména mezi potvrzenými."""
    tvary: dict[str, str] = {}
    for jmeno in potvrzene.values():
        tvary.setdefault(osoba_klic(jmeno), jmeno)
    return tvary


def vzory(o: np.ndarray, potvrzene: dict[int, str]) -> dict[str, np.ndarray]:
    """Vzor osoby = znovu normovaný průměr otisků jejích potvrzených replik.

    Jména se slučují přes `osoba_klic`; klíčem výsledku je první zadaný tvar jména.
    """
    tvary = _tvary_jmen(potvrzene)
    radky: dict[str, list[int]] = defaultdict(list)
    for i, jmeno in potvrzene.items():
        if not je_neosoba(jmeno) and _ma_otisk(o, i):
            radky[tvary[osoba_klic(jmeno)]].append(i)
    return {jmeno: normuj(o[idx].mean(axis=0), f"Vzor osoby „{jmeno}“ má nulovou délku "
                                               "(otisky potvrzených replik se navzájem vyruší).")
            for jmeno, idx in radky.items()}


def bez_vzoru(osoby: list[str], vz: dict[str, np.ndarray]) -> list[str]:
    """Osoby (mimo NEOSOBY), které nemají vzor; pořadí podle vstupu, bez opakování."""
    se_vzorem = {osoba_klic(k) for k in vz}
    vysledek: list[str] = []
    videne: set[str] = set()
    for jmeno in osoby:
        klic = osoba_klic(jmeno)
        if klic in se_vzorem or klic in _KLICE_NEOSOB or klic in videne:
            continue
        videne.add(klic)
        vysledek.append(jmeno)
    return vysledek


def _podobnosti(v: np.ndarray, vz: dict[str, np.ndarray]) -> list[tuple[str, float]]:
    """Podobnost ke všem vzorům, sestupně."""
    return sorted(((k, float(v @ c)) for k, c in vz.items()), key=lambda x: -x[1])


def _nejodlisnejsi(kandidati: list[Replika], o: np.ndarray, n: int) -> list[Replika]:
    """První nejdelší, každá další s největší minimální vzdáleností (1 − podobnost) k vybraným."""
    if not kandidati or n <= 0:
        return []
    vyber = [max(kandidati, key=_delka)]
    while len(vyber) < min(n, len(kandidati)):
        zbyle = [r for r in kandidati if all(r.i != v.i for v in vyber)]
        vyber.append(max(zbyle, key=lambda r: min(1.0 - float(o[r.i] @ o[v.i]) for v in vyber)))
    return vyber


def vyber_doplnku(repliky: list[Replika], o: np.ndarray, vz: dict[str, np.ndarray],
                  vynech: set[int], n: int = 6) -> list[Ukazka]:
    """Druhé kolo ukázek, když osoba nemá vzor: hledá hlasy, které existující vzory nepokrývají.

    Kandidáti: repliky ≥ MIN_DELKA_UKAZKY s otiskem mimo `vynech`. Existující vzory se berou jako
    už vybrané body: první vybraná replika je ta s nejnižší nejvyšší podobností ke vzorům, každá další
    má největší minimální vzdálenost (1 − podobnost) ke vzorům i k už vybraným replikám. Shodu rozhodne
    delší replika; bez vzorů je první nejdelší. Výstup v pořadí výběru, `podobnost` = nejvyšší
    podobnost ke vzorům (0,0 bez vzorů).
    """
    kandidati = [r for r in repliky
                 if _delka(r) >= MIN_DELKA_UKAZKY and _ma_otisk(o, r.i) and r.i not in vynech]
    body = list(vz.values())
    vyber: list[Replika] = []
    while len(vyber) < min(n, len(kandidati)):
        zbyle = [r for r in kandidati if all(r.i != v.i for v in vyber)]
        dalsi = max(zbyle, key=lambda r: (
            min((1.0 - float(o[r.i] @ b) for b in body), default=float("inf")), _delka(r)))
        vyber.append(dalsi)
        body.append(o[dalsi.i])

    def nejvyssi(r: Replika) -> float:
        p = _podobnosti(o[r.i], vz)
        return p[0][1] if p else 0.0

    return [Ukazka(i=r.i, plaud=r.plaud, navrh=DOPLNEK, podobnost=nejvyssi(r)) for r in vyber]


def _prirad_s_otiskem(v: np.ndarray, vz: dict[str, np.ndarray], prah_neznamy: float | None,
                      i: int) -> Prirazeni:
    poradi = _podobnosti(v, vz)
    if not poradi:
        return Prirazeni(i=i, osoba=NEZNAMY_HLAS, podobnost=0.0, rozdil=0.0,
                         bez_otisku=False, neznamy=True, potvrzeno=False)
    osoba, podobnost = poradi[0]
    rozdil = podobnost - poradi[1][1] if len(poradi) > 1 else podobnost
    if prah_neznamy is not None and podobnost < prah_neznamy:
        return Prirazeni(i=i, osoba=NEZNAMY_HLAS, podobnost=podobnost, rozdil=rozdil,
                         bez_otisku=False, neznamy=True, potvrzeno=False)
    return Prirazeni(i=i, osoba=osoba, podobnost=podobnost, rozdil=rozdil,
                     bez_otisku=False, neznamy=False, potvrzeno=False)


def prirad(repliky: list[Replika], o: np.ndarray, vz: dict[str, np.ndarray], potvrzene: dict[int, str],
           prah_neznamy: float | None = PRAH_NEZNAMY) -> list[Prirazeni]:
    """Osoba ke každé replice. `bez_otisku` vždy říká, jestli replika otisk má (i u potvrzených)."""
    tvary = _tvary_jmen(potvrzene) | {osoba_klic(k): k for k in vz}
    vysledek: dict[int, Prirazeni] = {}
    for r in repliky:
        if r.i in potvrzene:
            osoba = tvary[osoba_klic(potvrzene[r.i])]
            vysledek[r.i] = Prirazeni(i=r.i, osoba=osoba, podobnost=1.0, rozdil=1.0,
                                      bez_otisku=not _ma_otisk(o, r.i), neznamy=False, potvrzeno=True)
        elif _ma_otisk(o, r.i):
            vysledek[r.i] = _prirad_s_otiskem(o[r.i], vz, prah_neznamy, r.i)

    zdroje = [r for r in repliky
              if _ma_otisk(o, r.i) and vysledek[r.i].osoba != NEZNAMY_HLAS]
    for r in repliky:
        if r.i in vysledek:
            continue
        sousede = [s for s in zdroje if s.plaud == r.plaud]
        if sousede:
            nejblizsi = min(sousede, key=lambda s: abs(s.start - r.start))
            vysledek[r.i] = Prirazeni(i=r.i, osoba=vysledek[nejblizsi.i].osoba, podobnost=0.0,
                                      rozdil=0.0, bez_otisku=True, neznamy=False, potvrzeno=False)
        else:
            vysledek[r.i] = Prirazeni(i=r.i, osoba=NEZNAMY_HLAS, podobnost=0.0, rozdil=0.0,
                                      bez_otisku=True, neznamy=True, potvrzeno=False)
    return [vysledek[r.i] for r in repliky]


def vetsina_plaudu(prirazeni: list[Prirazeni], repliky: list[Replika]) -> dict[str, str]:
    """Pro každý `plaud` nejčastější osoba mezi jeho replikami s otiskem (jména sloučená přes `osoba_klic`)."""
    plaud_repliky = {r.i: r.plaud for r in repliky}
    pocty: dict[str, Counter[str]] = defaultdict(Counter)
    tvary: dict[str, str] = {}
    for p in prirazeni:
        if not p.bez_otisku:
            klic = osoba_klic(p.osoba)
            tvary.setdefault(klic, p.osoba)
            pocty[plaud_repliky[p.i]][klic] += 1
    return {plaud: tvary[c.most_common(1)[0][0]] for plaud, c in pocty.items()}


def _skupiny_kontroly(prirazeni: list[Prirazeni], repliky: list[Replika]) -> list[list[Prirazeni]]:
    """Nepotvrzené repliky s otiskem ve třech skupinách (neznámý / nesouhlas s většinou / ostatní),
    každá vzestupně podle podobnosti."""
    vetsina = vetsina_plaudu(prirazeni, repliky)
    plaud_repliky = {r.i: r.plaud for r in repliky}
    skupiny: list[list[Prirazeni]] = [[], [], []]
    for p in prirazeni:
        if p.potvrzeno or p.bez_otisku:
            continue
        if p.neznamy:
            skupiny[0].append(p)
        elif osoba_klic(p.osoba) != osoba_klic(vetsina.get(plaud_repliky[p.i], "")):
            skupiny[1].append(p)
        else:
            skupiny[2].append(p)
    return [sorted(s, key=lambda p: p.podobnost) for s in skupiny]


def rizikove(prirazeni: list[Prirazeni], repliky: list[Replika], strop: int = STROP_KONTROLY,
             vynech: frozenset[int] = frozenset()) -> list[int]:
    """Repliky na stránku kontroly: neznámé (vždy všechny), pak nesouhlas s většinou, pak ostatní;
    repliky z `vynech` (odložený slepý vzorek) se nevybírají."""
    serazene = [[p for p in s if p.i not in vynech] for s in _skupiny_kontroly(prirazeni, repliky)]
    ostatni = serazene[1] + serazene[2]
    vyber = serazene[0] + ostatni[: max(0, strop - len(serazene[0]))]
    return [p.i for p in vyber]


def stranka_kontroly(prirazeni: list[Prirazeni], repliky: list[Replika], seed: str,
                     strop: int = STROP_KONTROLY, n: int = VELIKOST_VZORKU) -> tuple[list[int], list[int]]:
    """(rizikové, slepý vzorek). Vzorek se odloží nejdřív – jen z replik mimo neznámé a nesouhlas
    s většinou –, teprve pak se stránka doplní ostatními do stropu. Krátká nahrávka tak vzorek má."""
    skupiny = _skupiny_kontroly(prirazeni, repliky)
    vzorek = slepy_vzorek(prirazeni, {p.i for p in skupiny[0] + skupiny[1]}, n=n, seed=seed)
    return rizikove(prirazeni, repliky, strop, vynech=frozenset(vzorek)), vzorek


def stranka_kontroly_zuzena(prirazeni: list[Prirazeni], repliky: list[Replika],
                            seed: str) -> tuple[list[int], list[int]]:
    """(rizikové, slepý vzorek) zúženého postupu: všechny neznámé + nejvýš STROP_ZUZENE dalších
    rizikových replik; vzorek je ze všech nepotvrzených replik s otiskem mimo stránku."""
    skupiny = _skupiny_kontroly(prirazeni, repliky)
    ostatni = skupiny[1] + skupiny[2]
    riz = [p.i for p in skupiny[0] + ostatni[:STROP_ZUZENE]]
    return riz, slepy_vzorek(prirazeni, set(riz), n=VZOREK_ZUZENE, seed=seed)


def slepy_vzorek(prirazeni: list[Prirazeni], vyloucene: set[int], n: int = VELIKOST_VZORKU,
                 seed: str = "") -> list[int]:
    """Náhodný výběr nepotvrzených, nevyloučených replik s otiskem (opakovatelný podle seedu)."""
    kandidati = [p.i for p in prirazeni
                 if not p.potvrzeno and not p.bez_otisku and p.i not in vyloucene]
    return random.Random(seed).sample(kandidati, min(n, len(kandidati)))


def vyber_ukazek(repliky: list[Replika], o: np.ndarray, banka: dict[str, np.ndarray]) -> list[Ukazka]:
    """Ukázky hlasů k poslechu po skupinách (plaud, nejbližší osoba z banky / „neznámý“)."""
    skupiny: dict[tuple[str, str], list[tuple[Replika, float]]] = defaultdict(list)
    for r in repliky:
        if _delka(r) < MIN_DELKA_UKAZKY or not _ma_otisk(o, r.i):
            continue
        poradi = _podobnosti(o[r.i], banka)
        if poradi and poradi[0][1] >= PRAH_BANKA:
            navrh, podobnost = poradi[0]
        else:
            navrh, podobnost = NEZNAMY, poradi[0][1] if poradi else 0.0
        skupiny[(r.plaud, navrh)].append((r, podobnost))

    ukazky: list[Ukazka] = []
    for (plaud, navrh), clenove in sorted(skupiny.items(), key=lambda x: x[0]):
        if len(clenove) < _MIN_SKUPINA_UKAZEK:
            continue
        podobnost_repliky = {r.i: s for r, s in clenove}
        rs = [r for r, _ in clenove]
        if navrh == NEZNAMY:
            vyber = _nejodlisnejsi(rs, o, _UKAZEK_Z_NEZNAME)
        else:
            silna = (len(rs) >= _SILNA_SKUPINA_POCET
                     and float(np.median(list(podobnost_repliky.values()))) >= _SILNA_SKUPINA_MEDIAN)
            vyber = sorted(rs, key=lambda r: -_delka(r))[: 1 if silna else 2]
        ukazky.extend(Ukazka(i=r.i, plaud=plaud, navrh=navrh, podobnost=podobnost_repliky[r.i])
                      for r in vyber)
    return ukazky


def vyber_ukazek_zuzene(repliky: list[Replika], o: np.ndarray, banka: dict[str, np.ndarray],
                        osoby: list[str]) -> list[Ukazka]:
    """Zúžený výběr ukázek: 1 na mluvčího Plaudu a UKAZEK_NA_OSOBU na každou ohlášenou osobu z banky.

    Mluvčí Plaudu s ≥ MIN_REPLIK_PLAUDU replikami dostane svou nejdelší repliku s otiskem (≥ MIN_DELKA_UKAZKY).
    Banka se omezí na `osoby`; pro osobu z banky jsou kandidáti repliky, u nichž je mezi dvěma nejpodobnějšími
    osobami omezené banky, a vybírá se `vyber_doplnku` vůči už vybraným ukázkám. Osoba mimo banku ukázky nedostane.
    """
    ukazky: list[Ukazka] = []
    ok = [r for r in repliky if _delka(r) >= MIN_DELKA_UKAZKY and _ma_otisk(o, r.i)]
    pocty = Counter(r.plaud for r in repliky)
    for plaud in sorted(p for p, n in pocty.items() if n >= MIN_REPLIK_PLAUDU):
        vlastni = [r for r in ok if r.plaud == plaud]
        if vlastni:
            r = max(vlastni, key=_delka)
            ukazky.append(Ukazka(i=r.i, plaud=plaud, navrh=PLAUD_MLUVCI, podobnost=0.0))

    klice = {osoba_klic(j) for j in osoby}
    omezena = {osoba_klic(k): v for k, v in banka.items() if osoba_klic(k) in klice}
    for jmeno in osoby:
        klic = osoba_klic(jmeno)
        if klic not in omezena:
            continue
        kandidati = [r for r in ok
                     if klic in {k for k, _ in _podobnosti(o[r.i], omezena)[:2]}]
        vybrane = {u.i for u in ukazky}
        nove = vyber_doplnku(kandidati, o, {f"u{u.i}": o[u.i] for u in ukazky},
                             vynech=vybrane, n=UKAZEK_NA_OSOBU)
        ukazky.extend(Ukazka(i=u.i, plaud=u.plaud, navrh=jmeno, podobnost=u.podobnost) for u in nove)
    return ukazky


def nepojmenovani(repliky: list[Replika], potvrzene: dict[int, str]) -> list[str]:
    """Mluvčí Plaudu s víc než 2 replikami bez jediné potvrzené osoby (mimo NEOSOBY)."""
    pocty = Counter(r.plaud for r in repliky)
    pojmenovani = {r.plaud for r in repliky
                   if r.i in potvrzene and not je_neosoba(potvrzene[r.i])}
    return sorted(p for p, k in pocty.items() if k > 2 and p not in pojmenovani)

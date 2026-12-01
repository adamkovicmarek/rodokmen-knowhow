"""Deník kvality přepisů: řádek na nahrávku, měří, jestli se přesnost zlepšuje."""
from __future__ import annotations

import math
from dataclasses import astuple, dataclass
from pathlib import Path

import lib


@dataclass(frozen=True)
class RadekDeniku:
    datum: str
    nahravka: str
    delka_min: float
    replik: int
    neznamy_hlas: int
    vzorek_chyb: int | None  # None = prázdný vzorek, v deníku „–“
    vzorek_celkem: int | None
    kontrola_potvrzeno: int
    kontrola_zmeneno: int
    kontrola_nevyplneno: int
    vzory_spravne: int
    banka_spravne: int
    zkontrolovano: int
    jmena_navrzeno: int
    jmena_proslo_kritikem: int
    jmena_schvaleno: int
    jmena_vraceno: int
    jmena_automaticky: int
    postup: str


POSTUP_RUCNI = "ruční"
POSTUP_SKORO_SAM = "skoro sám"
SPOLEHLIVOST = 0.95
MIN_VZORKU_ROZHODNUTI = 30
_SOUHRN_PREDPONA = "Souhrn slepého vzorku"

_SLOUPCE = (
    "Datum", "Nahrávka", "Délka (min)", "Replik", "Neznámý hlas", "Chyby ve vzorku",
    "Velikost vzorku", "Kontrola potvrzeno", "Kontrola změněno", "Kontrola nevyplněno",
    "Vzory správně", "Banka správně", "Zkontrolováno", "Jména navržena",
    "Jména prošla kritikem", "Jména schválena", "Jména vrácena", "Jména automaticky", "Postup",
)
_STARE_SLOUPCE = len(_SLOUPCE) - 2

_VYSVETLENI = {
    "Datum": "den, kdy se nahrávka zpracovala.",
    "Nahrávka": "název nahrávky.",
    "Délka (min)": "délka nahrávky v minutách, na desetiny.",
    "Replik": "kolik replik (souvislých promluv jednoho mluvčího) nahrávka má.",
    "Neznámý hlas": "kolik replik nástroj nepřiřadil žádné osobě.",
    "Chyby ve vzorku": "v kolika replikách ze slepého vzorku se nástroj spletl. "
    "Slepý vzorek jsou repliky ukázané uživateli bez návrhu osoby.",
    "Velikost vzorku": "kolik replik slepý vzorek obsahuje; odpovědi „víc lidí“ a „nevím“ se nepočítají. "
    "Chybovost se spočítá jako Chyby ve vzorku ÷ Velikost vzorku; platí pro repliky mimo stránku kontroly. "
    "„–“ = slepý vzorek byl prázdný (v obou sloupcích vzorku).",
    "Kontrola potvrzeno": "kolik rizikových replik na stránce kontroly uživatel potvrdil beze změny "
    "(kontrola se týká jen rizikových replik).",
    "Kontrola změněno": "u kolika rizikových replik na stránce kontroly uživatel určil jinou osobu "
    "nebo víc lidí / televizi.",
    "Kontrola nevyplněno": "kolik rizikových replik na stránce kontroly zůstalo bez odpovědi.",
    "Vzory správně": "kolik ze zkontrolovaných replik (vzorek + vyplněné rizikové) určily správně vzory "
    "hlasů téže nahrávky.",
    "Banka správně": "kolik ze zkontrolovaných replik určila správně banka hlasů bez této nahrávky. "
    "Podle srovnání se Vzory správně se po 3 nahrávkách rozhodne o přepnutí na banku.",
    "Zkontrolováno": "kolik replik uživatel zkontroloval (vzorek + vyplněné rizikové); "
    "je to jmenovatel pro Vzory správně a Banka správně.",
    "Jména navržena": "kolik oprav zkomolených jmen v textu přepisu podle slovníčku navrhl model; "
    "smí být 0 a doplnit se později ručně.",
    "Jména prošla kritikem": "kolik z těchto oprav jmen prošlo kontrolou kritika.",
    "Jména schválena": "kolik oprav jmen schválil uživatel.",
    "Jména vrácena": "kolik oprav jmen uživatel vrátil.",
    "Jména automaticky": "kolik oprav jmen nástroj použil sám – shoda slovníčku, kritika a Whisperu "
    "nebo doložená zkomolenina.",
    "Postup": "ruční = ukázky a stránka kontroly (starší postup); skoro sám = zúžené ukázky, jedna stránka, "
    "automatická jména – souhrn počítá jen tyto řádky, protože starý vzorek se losoval jen z jistých replik.",
}

_UVOD = (
    "# Deník kvality přepisů\n\n"
    "Jeden řádek na nahrávku; z řádků se pozná, jestli se přesnost zlepšuje.\n\n"
    + "".join(f"- {s}: {_VYSVETLENI[s]}\n" for s in _SLOUPCE)
)
_TABULKA = (
    f"| {' | '.join(_SLOUPCE)} |\n"
    f"|{'|'.join(['---'] * len(_SLOUPCE))}|\n"
)


PRAZDNA = "–"


def horni_mez(chyb: int, n: int, spolehlivost: float = SPOLEHLIVOST) -> float:
    """Jednostranná horní mez Clopper–Pearson: p, při kterém P(X <= chyb | n, p) = 1 − spolehlivost."""
    if n <= 0:
        raise ValueError("Horní mez chybovosti nejde spočítat z prázdného vzorku (n = 0).")
    if chyb >= n:
        return 1.0
    alfa = 1 - spolehlivost

    def cdf(p: float) -> float:
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(chyb + 1))

    dolni, horni = 0.0, 1.0
    while horni - dolni > 1e-9:
        stred = (dolni + horni) / 2
        if cdf(stred) > alfa:  # cdf klesá s p; nad alfa = mez je výš
            dolni = stred
        else:
            horni = stred
    return (dolni + horni) / 2


def _souhrn_z_radku(radky: list[list[str]]) -> str:
    sloupec_vzorku = _SLOUPCE.index("Velikost vzorku")
    vybrane = [b for b in radky
               if len(b) == len(_SLOUPCE) and b[-1] == POSTUP_SKORO_SAM and b[sloupec_vzorku].isdigit()]
    zacatek = f"{_SOUHRN_PREDPONA} (postup skoro sám): "
    if not vybrane:
        return zacatek + "zatím žádná nahrávka."
    chyb = sum(int(b[sloupec_vzorku - 1]) for b in vybrane)
    celkem = sum(int(b[sloupec_vzorku]) for b in vybrane)
    if celkem == 0:
        return zacatek + "zatím žádná nahrávka."
    mez = f"{horni_mez(chyb, celkem) * 100:.1f}".replace(".", ",")
    veta = f"{zacatek}{len(vybrane)} nahrávek, chyb {chyb} z {celkem} replik, chybovost nejvýš {mez} % (95 %)."
    if chyb > 0:
        return veta + " Ve vzorku je chyba – o zmenšení stránky zatím nerozhodovat."
    chybi = MIN_VZORKU_ROZHODNUTI - celkem
    if chybi > 0:
        return (f"{veta} O dalším zmenšení stránky se smí rozhodnout od {MIN_VZORKU_ROZHODNUTI} replik "
                f"bez chyby – chybí ještě {chybi}.")
    return f"{veta} Podmínka {MIN_VZORKU_ROZHODNUTI} replik bez chyby je splněna."


def _bunky_radku(radek: str) -> list[str]:
    return [b.strip() for b in radek.strip().strip("|").split("|")]


def _datove_radky(text: str) -> list[list[str]]:
    """Buňky datových řádků tabulky (řádky `| …` pod hlavičkou; hlavička a oddělovač se přeskočí)."""
    vysledek = []
    v_tabulce = False
    for radek in text.splitlines():
        if radek.startswith("| Datum |"):
            v_tabulce = True
        elif v_tabulce and radek.startswith("| "):
            vysledek.append(_bunky_radku(radek))
    return vysledek


def souhrn(cesta: Path) -> str:
    cesta = Path(cesta)
    text = cesta.read_text(encoding="utf-8") if cesta.exists() else ""
    return _souhrn_z_radku(_datove_radky(text))


def _bunka(hodnota: object) -> str:
    if hodnota is None:
        return PRAZDNA
    if isinstance(hodnota, float):
        return f"{hodnota:.1f}".replace(".", ",")
    return str(hodnota).replace("|", "/").replace("\n", " ")


def ma_radek(cesta: Path, nahravka: str) -> bool:
    """Má deník už datový řádek pro tuto nahrávku (sloupec Nahrávka)?"""
    cesta = Path(cesta)
    if not cesta.exists():
        return False
    hledana = _bunka(nahravka)
    for radek in cesta.read_text(encoding="utf-8").splitlines():
        bunky = [b.strip() for b in radek.strip().strip("|").split("|")]
        if (radek.startswith("| ") and len(bunky) in (_STARE_SLOUPCE, len(_SLOUPCE))
                and bunky[1] == hledana):
            return True
    return False


def _sestav(uvod: str, radky: list[list[str]]) -> str:
    tabulka = "".join(f"| {' | '.join(b)} |\n" for b in radky)
    return f"{uvod.rstrip()}\n\n{_souhrn_z_radku(radky)}\n\n{_TABULKA}{tabulka}"


def zapis_radek(cesta: Path, radek: RadekDeniku) -> None:
    cesta = Path(cesta)
    text = cesta.read_text(encoding="utf-8") if cesta.exists() else ""
    uvod, radky = _UVOD, []
    if text.strip():
        radky = _datove_radky(text)
        hlavicka = next((_bunky_radku(r) for r in text.splitlines() if r.startswith("| Datum |")), [])
        if len(hlavicka) == _STARE_SLOUPCE:
            for cislo, r in enumerate(text.splitlines(), 1):
                if r.startswith("| ") and not r.startswith("| Datum |") and len(_bunky_radku(r)) != _STARE_SLOUPCE:
                    raise ValueError(f"Deník {cesta}: řádek {cislo} má {len(_bunky_radku(r))} buněk místo "
                                     f"{_STARE_SLOUPCE}, převod nepokračuje a soubor zůstává beze změny: {r}")
            radky = [b + [PRAZDNA, POSTUP_RUCNI] for b in radky]
            print("deník převeden na nový tvar")
        else:
            # úvod před souhrnem a tabulkou zůstává, jak je
            uvod = "\n".join(r for r in text.split("| Datum |")[0].splitlines()
                             if not r.startswith(_SOUHRN_PREDPONA))
    radky.append([_bunka(h) for h in astuple(radek)])
    lib.atomic_write_text(cesta, _sestav(uvod, radky))

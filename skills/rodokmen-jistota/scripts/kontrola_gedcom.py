"""Kontrola konzistence hotového souboru GEDCOM před nahráním do cizí služby (MyHeritage, Rodokmeny Online).

Hlídá totéž, co kontrola konzistence MyHeritage hlásila 29. 11. 2026 u našeho stromu: dítě narozené po úmrtí rodiče,
rodič mladší 13 let, událost před narozením, sourozenci blíž než 9 měsíců, sňatek před 15. rokem, úmrtí před narozením.
Kontroluje soubor, ne data projektu – chyba totiž může vzniknout až v exportu (dítě připojené o generaci výš).

Použití: python3 kontrola_gedcom.py <soubor.ged> [--vyjimky <soubor.json>]
rc 0 = bez nálezu, rc 1 = nálezy (soubor nenahrávat). Výjimky: JSON seznam objektů {"druh", "osoba", "duvod"};
`osoba` je jméno a narození tak, jak je kontrola vypisuje – výjimka je vždy jmenovitá a s důvodem.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

MES = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
VYJIMKY = Path(__file__).resolve().parent / "kontrola_gedcom_vyjimky.json"
MIN_VEK_RODICE, MAX_VEK_MATKY, MAX_VEK_OTCE, MIN_VEK_SNATKU, MAX_VEK = 13, 50, 75, 15, 105
MIN_ODSTUP_SOUROZENCU = 0.75  # roku; dvojčata (do 3 dnů) se nehlásí
DEN = re.compile(r"\b\d{1,2} (?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) \d{4}")


def rozpeti(text: str) -> tuple[float, float] | None:
    """Datum GEDCOM jako (nejdřív, nejpozději) v desetinných letech; bez roku None."""
    if not text:
        return None
    casti = re.findall(r"(?:\b(\d{1,2}) )?(?:\b(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) )?(\d{4})", text)
    if not casti:
        return None
    hodnoty = []
    for d, m, r in casti:
        if not m:
            hodnoty += [int(r), int(r) + 0.999]
        elif not d:
            zacatek = int(r) + (MES[m] - 1) / 12
            hodnoty += [zacatek, zacatek + 1 / 12 - 0.001]
        else:
            hodnoty.append(int(r) + ((MES[m] - 1) * 30.44 + int(d) - 1) / 365.25)
    od, do = min(hodnoty), max(hodnoty)
    if text.startswith(("ABT", "EST", "CAL")):
        od, do = od - 2, do + 2
    elif text.startswith(("BEF", "TO ")):
        od -= 60
    elif text.startswith("AFT") or (text.startswith("FROM") and " TO " not in text):
        do += 60
    return od, do


def nacti(text: str) -> tuple[dict, dict]:
    osoby, rodiny, akt, typ, ud = {}, {}, None, None, None
    for radek in text.lstrip("\ufeff").splitlines():
        m = re.match(r"^(\d) (?:(@\S+@) )?(\S+) ?(.*)$", radek)
        if not m:
            continue
        uroven, xid, tag, hod = int(m.group(1)), m.group(2), m.group(3), m.group(4)
        if uroven == 0:
            typ, ud = tag, None
            if tag == "INDI":
                akt = osoby.setdefault(xid, dict(id=xid, jmeno="?", ud=defaultdict(list), famc=[]))
            elif tag == "FAM":
                akt = rodiny.setdefault(xid, dict(id=xid, muz=None, zena=None, deti=[], marr=None))
            else:
                akt = None
        elif akt is None:
            continue
        elif uroven == 1:
            ud = tag
            if typ == "INDI" and tag == "NAME":
                akt["jmeno"] = hod.replace("/", "").strip()
            elif typ == "INDI" and tag == "FAMC":
                akt["famc"].append(hod)
            elif typ == "FAM" and tag in ("HUSB", "WIFE"):
                akt["muz" if tag == "HUSB" else "zena"] = hod
            elif typ == "FAM" and tag == "CHIL":
                akt["deti"].append(hod)
        elif uroven == 2 and tag == "DATE" and rozpeti(hod):
            if typ == "INDI":
                akt["ud"][ud].append((rozpeti(hod), hod))
            elif typ == "FAM" and ud == "MARR":
                akt["marr"] = (rozpeti(hod), hod)
    return osoby, rodiny


def _nar(o):
    u = o["ud"].get("BIRT") or o["ud"].get("CHR")
    return u[0] if u else None


def _umr(o):
    u = o["ud"].get("DEAT") or o["ud"].get("BURI")
    return u[0] if u else None


def popis(o: dict) -> str:
    n = _nar(o)
    return f"{o['jmeno']} (* {n[1] if n else '?'})"


def zkontroluj(text: str) -> list[tuple[str, str, str]]:
    """Nálezy jako (druh, osoba, podrobnost)."""
    osoby, rodiny = nacti(text)
    nalezy = []
    for o in osoby.values():
        n, u = _nar(o), _umr(o)
        if len(o["famc"]) > 1:
            nalezy.append(("osoba je dítětem ve dvou rodinách", popis(o), ", ".join(o["famc"])))
        if n and u and u[0][1] < n[0][0]:
            nalezy.append(("úmrtí před narozením", popis(o), f"† {u[1]}"))
        if n and u and u[0][0] - n[0][1] > MAX_VEK:
            nalezy.append((f"věk přes {MAX_VEK} let", popis(o), f"† {u[1]}"))
        narozeni = o["ud"].get("BIRT")
        if narozeni:
            for tag, seznam in o["ud"].items():
                nalezy += [("událost před narozením", popis(o), f"{tag} {raw}")
                           for (r, raw) in seznam if tag != "BIRT" and r[1] < narozeni[0][0][0]]
    for r in rodiny.values():
        for role, rid in (("otec", r["muz"]), ("matka", r["zena"])):
            rodic = osoby.get(rid)
            if not rodic:
                continue
            rn, ru = _nar(rodic), _umr(rodic)
            if r["marr"] and rn and r["marr"][0][1] - rn[0][0] < MIN_VEK_SNATKU:
                nalezy.append((f"sňatek před {MIN_VEK_SNATKU}. rokem", popis(rodic), f"sňatek {r['marr'][1]}"))
            if r["marr"] and ru and r["marr"][0][0] > ru[0][1]:
                nalezy.append(("sňatek po úmrtí", popis(rodic), f"sňatek {r['marr'][1]}, † {ru[1]}"))
            for did in r["deti"]:
                dn = _nar(osoby[did]) if did in osoby else None
                if not dn:
                    continue
                if rn and dn[0][1] - rn[0][0] < MIN_VEK_RODICE:
                    nalezy.append((f"{role} mladší {MIN_VEK_RODICE} let při narození dítěte", popis(osoby[did]),
                                   f"{role} {popis(rodic)}"))
                if rn and dn[0][0] - rn[0][1] > (MAX_VEK_MATKY if role == "matka" else MAX_VEK_OTCE):
                    nalezy.append((f"{role} při narození dítěte starší, než je možné", popis(osoby[did]),
                                   f"{role} {popis(rodic)}"))
                if ru and dn[0][0] > ru[0][1] + (0.8 if role == "otec" else 0.0):
                    nalezy.append((f"dítě narozené po úmrtí rodiče ({role})", popis(osoby[did]),
                                   f"{role} {popis(rodic)} † {ru[1]}"))
        deti = sorted((( _nar(osoby[d]), osoby[d]) for d in r["deti"] if d in osoby and _nar(osoby[d])),
                      key=lambda x: x[0][0][0])
        for (a, oa), (b, ob) in zip(deti, deti[1:]):
            # cizí služba bere z rozpětí (BET den AND den) jeho začátek – proto se hlásí i začátky s přesným dnem
            zacatky = DEN.match(re.sub(r"^BET ", "", a[1])) and DEN.match(re.sub(r"^BET ", "", b[1]))
            nejvic = max(b[0][1] - a[0][0], a[0][1] - b[0][0])  # největší odstup, jaký rozpětí obou dat dovolí
            blizko = nejvic < MIN_ODSTUP_SOUROZENCU or (zacatky and b[0][0] - a[0][0] < MIN_ODSTUP_SOUROZENCU)
            if blizko and b[0][0] - a[0][0] > 3 / 365:
                nalezy.append(("sourozenci blíž než 9 měsíců", popis(ob), f"sourozenec {popis(oa)}"))
    return sorted(set(nalezy))


def bez_vyjimek(nalezy: list, vyjimky: list[dict]) -> tuple[list, list]:
    """Rozdělí nálezy na platné a na ty, které kryje jmenovitá výjimka; výjimka bez důvodu nebo bez nálezu je chyba."""
    for v in vyjimky:
        if not (v.get("druh") and v.get("osoba") and v.get("duvod")):
            raise ValueError(f"výjimka kontroly GEDCOM musí mít druh, osobu a důvod: {v}")
    klice = {(v["druh"], v["osoba"]) for v in vyjimky}
    nepouzite = klice - {(d, o) for d, o, _ in nalezy}
    if nepouzite:
        raise ValueError(f"výjimka kontroly GEDCOM už nemá nález – smaž ji: {sorted(nepouzite)}")
    return [n for n in nalezy if (n[0], n[1]) not in klice], [n for n in nalezy if (n[0], n[1]) in klice]


def main(argv: list[str]) -> int:
    if not argv:
        raise SystemExit("Použití: kontrola_gedcom.py <soubor.ged> [--vyjimky <soubor.json>]")
    cesta_vyjimek = Path(argv[argv.index("--vyjimky") + 1]) if "--vyjimky" in argv else VYJIMKY
    vyjimky = json.loads(cesta_vyjimek.read_text(encoding="utf-8")) if cesta_vyjimek.exists() else []
    nalezy, kryte = bez_vyjimek(zkontroluj(Path(argv[0]).read_text(encoding="utf-8")), vyjimky)
    for druh, osoba, podrobnost in nalezy:
        print(f"NÁLEZ {druh}: {osoba} – {podrobnost}")
    print(f"kontrola GEDCOM: {len(nalezy)} nálezů, {len(kryte)} krytých výjimkou ({argv[0]})")
    return 1 if nalezy else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

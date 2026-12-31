"""Kontrola konzistence hotového souboru GEDCOM před nahráním do cizí služby (MyHeritage, Rodokmeny Online).

Kontroluje soubor, ne data projektu – chyba totiž může vzniknout až v exportu (dítě připojené o generaci výš).

NÁLEZ (soubor nenahrávat, dokud není opravený):
- dítě narozené po úmrtí rodiče, rodič mladší 13 let nebo starší, než je možné, sourozenci blíž než 9 měsíců, dítě ve dvou
  rodinách, sňatek před 15. rokem nebo po úmrtí, úmrtí nebo jiná událost před narozením, věk přes 105 let;
- pohřeb před úmrtím, povolání nebo bydliště až po úmrtí, překlep v letopočtu („185“, rok v budoucnosti), neplatné datum
  (29. 2. 1823; tvary „12.3.1850“ a „5. května 1860“, které GEDCOM nezná);
- přídomek místo příjmení („Beranová /ml./“) a zbytky po čištění textu: prázdná závorka, osiřelá čísla v závorce, neuzavřená
  závorka, useknutá věta, zbylé značky ([[, **, None, undefined);
- zakázané slovo – jen s přepínačem --zakazana-slova.

UPOZORNĚNÍ (může být pravda; nahrání nebrání, ověř v zápisech):
- rodič 13–15 let, sňatek pod 18 let, sňatek v 50 a později, otec od 55 a matka od 45 let, manželé od sebe 25 a víc let, děti
  jedné matky v rozpětí nad 25 let (počítá se nejmenší věk, který data dovolí; meze jsou volba, ne pravidlo z pramene);
- stejnojmenní sourozenci bez úmrtí staršího, sňatek za života předchozího partnera, dítě před sňatkem rodičů, stejná osoba
  dvakrát, úmrtí jen z opakovaného jména („před“ dnem narození mladšího sourozence);
- křestní jméno v místě události („Lhota Dorota“ – místo pak nejde přiřadit k obci), pohlaví nesedící s příjmením, přídomek
  „st.“/„ml.“ v křestním jménu, příjmení lišící se jen koncovým „e“, značka HTML v textu.

Použití:
  python3 kontrola_gedcom.py <soubor.ged> [--vyjimky <soubor.json>] [--overena <soubor.json>] [--zakazana-slova <soubor.txt>]

rc 0 = bez nálezu (upozornění rc nemění), rc 1 = nálezy, soubor bez jediné osoby nebo nečitelný či chybný zadaný soubor (strom
nenahrávat), rc 2 = neznámý přepínač. Výpis vždy řekne, kolik osob a rodin v souboru našel – porovnej to se svým stromem.

--vyjimky         JSON seznam {"druh", "osoba", "duvod"} pro nález, který je po ověření v pořádku; `osoba` je jméno a narození
                  tak, jak je kontrola vypisuje – výjimka je vždy jmenovitá a s důvodem. U zakázaného slova a zbytku po čištění
                  textu je povinné i "text": doslovný kus vypsané podrobnosti (jinak by výjimka kryla i příští únik); jinde jím odlišíš
                  dvě osoby stejného jména a narození. Co která výjimka kryje, se vypíše na řádcích VÝJIMKA.
--overena         JSON seznam {"druh", "osoba", "podrobnost", "duvod"} doslova podle řádku
                  „UPOZORNĚNÍ <druh>: <osoba> – <podrobnost>“; takové upozornění se už nevypíše.
                  Výjimka nebo ověřený řádek, ke kterému v souboru nic není, je chyba: ověř údaj znovu, nebo řádek smaž.
--zakazana-slova  textový soubor, na každém řádku jeden regulární výraz pro slovo, které nesmí ven (číslo řádku deníku, klíč
                  zápisu, jméno žijícího); řádek začínající # je poznámka, (?i) na začátku výrazu = nerozlišovat velikost písmen.
                  Hledá se v celém souboru včetně jmen, pramenů a hlavičky. Bez přepínače kontrola slov neběží.
"""
from __future__ import annotations

import argparse
import calendar
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

MES = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
VYJIMKY = Path(__file__).resolve().parent / "kontrola_gedcom_vyjimky.json"
MIN_VEK_RODICE, MAX_VEK_MATKY, MAX_VEK_OTCE, MIN_VEK_SNATKU, MAX_VEK = 13, 50, 75, 15, 105
VEK_SNATKU_UPOZORNENI, VEK_RODICE_UPOZORNENI = 18, 15
VEK_OTCE_UPOZORNENI, VEK_MATKY_UPOZORNENI, POZDNI_SNATEK, ROZDIL_MANZELU, ROZPETI_DETI = 55, 45, 50, 25, 25
POHROBEK = 0.75  # dítě nejvýš 9 měsíců po smrti otce
MIN_ODSTUP_SOUROZENCU = 0.75  # roku; dvojčata (do 3 dnů) se nehlásí
MESICE = "JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC"
DEN = re.compile(r"\b\d{1,2} (?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) \d{4}", re.IGNORECASE)
PRIDOMKY = {"st.", "ml.", "starší", "mladší"}
KRTY = ("CHR", "BAPM")  # křest; programy píšou jedno, nebo druhé
DRUHY_TEXTU = ZAKAZANE, ZBYTEK = "zakázané slovo v souboru", "zbytek po čištění textu"  # výjimka u nich potřebuje i pole text


def rozloz(radek: str) -> tuple[int, str | None, str, str] | None:
    """Řádek GEDCOM jako (úroveň, číslo záznamu, značka, hodnota); snese odsazení a tabulátory. Jiný řádek je None."""
    m = re.match(r"^\s*(\d{1,2})\s+(?:(@\S+@)\s+)?([A-Za-z_][A-Za-z0-9_]*)(?:\s(.*))?$", radek)
    return (int(m.group(1)), m.group(2), m.group(3), m.group(4) or "") if m else None


def rozpeti(text: str) -> tuple[float, float] | None:
    """Datum GEDCOM jako (nejdřív, nejpozději) v desetinných letech; bez roku None."""
    if not text:
        return None
    text = text.upper()  # některé programy píšou „5 May 1860“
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


def po_umrti(obdobi: str, umrti: str | None) -> bool:
    """Začíná období až po roce úmrtí?"""
    zacatek, smrt = rozpeti(obdobi), rozpeti(umrti or "")
    return bool(zacatek and smrt and zacatek[0] > smrt[1] and not obdobi.startswith("TO "))


def nacti(text: str) -> tuple[dict, dict]:
    osoby, rodiny, akt, typ, ud = {}, {}, None, None, None
    for radek in text.lstrip("\ufeff").splitlines():
        if not (casti := rozloz(radek)):
            continue
        uroven, xid, tag, hod = *casti[:3], casti[3].strip()
        if uroven == 0:
            typ, ud = tag, None
            if tag == "INDI":
                akt = osoby.setdefault(xid, dict(id=xid, jmeno="?", krestni="", prijmeni="", sex="", ud=defaultdict(list), famc=[], data=[], mista=[]))
            elif tag == "FAM":
                akt = rodiny.setdefault(xid, dict(id=xid, muz=None, zena=None, deti=[], marr=None, data=[], mista=[]))
            else:
                akt = None
        elif akt is None:
            continue
        elif uroven == 1:
            ud = tag
            if typ == "INDI" and tag == "NAME":
                akt["jmeno"] = hod.replace("/", "").strip()
                akt["krestni"] = hod.split("/")[0].strip()
                akt["prijmeni"] = hod.split("/")[1].strip() if hod.count("/") >= 2 else ""
            elif typ == "INDI" and tag == "SEX":
                akt["sex"] = hod.strip()
            elif typ == "INDI" and tag == "FAMC" and hod not in akt["famc"]:
                akt["famc"].append(hod)
            elif typ == "FAM" and tag in ("HUSB", "WIFE"):
                akt["muz" if tag == "HUSB" else "zena"] = hod
            elif typ == "FAM" and tag == "CHIL":
                akt["deti"].append(hod)
        elif uroven == 2 and tag == "PLAC":
            akt["mista"].append((ud, hod))
        elif uroven == 2 and tag == "DATE":
            akt["data"].append((ud, hod))  # všechna data i bez čtyřmístného roku – zkontroluje vady_data
            if not rozpeti(hod):
                continue
            if typ == "INDI":
                akt["ud"][ud].append((rozpeti(hod), hod))
            elif typ == "FAM" and ud == "MARR":
                akt["marr"] = (rozpeti(hod), hod)
    for o in osoby.values():  # dítě, které zná jen vazba FAMC v jeho záznamu, a rodina ho mezi dětmi (CHIL) nemá
        for rodina in o["famc"]:
            if rodina in rodiny and o["id"] not in rodiny[rodina]["deti"]:
                rodiny[rodina]["deti"].append(o["id"])
    return osoby, rodiny


def _nar(o):
    u = o["ud"].get("BIRT") or next((o["ud"][t] for t in KRTY if o["ud"].get(t)), None)
    return u[0] if u else None


def _umr(o):
    u = o["ud"].get("DEAT") or o["ud"].get("BURI")
    return u[0] if u else None


def vady_data(hod: str) -> list[str]:
    """Překlep v letopočtu (rok jiný než čtyřmístný nebo v budoucnosti), den, který v měsíci není (29. 2. 1823), a tvar data,
    který GEDCOM nezná (12.3.1850, 5. května 1860)."""
    text = re.sub(r"\([^)]*\)", "", hod).upper()  # v závorce smí být volný text
    if re.search(r"@#D(?!GREGORIAN|JULIAN)", text):  # jiný kalendář má jiné měsíce i letopočet
        return []
    text, vady = re.sub(r"@#[^@]*@", "", text), []
    for d, m, r in re.findall(rf"\b(\d{{1,2}}) ({MESICE}) (\d{{4}})\b", text):
        if not 1 <= int(d) <= calendar.monthrange(int(r), MES[m])[1]:
            vady.append("neplatné datum")
    roky = re.sub(rf"\b\d{{1,2}} (?=(?:{MESICE})\b)", "", re.sub(r"(\d{4})/\d{1,2}\b", r"\1", text))
    cisla = re.findall(r"\b\d+\b", roky)
    spatna = [c for c in cisla if len(c) != 4 or int(c) > date.today().year]
    if spatna:  # vedle správného roku zbyl jen den („5. května 1860“, „3 MARCH 1801“) = špatný tvar data, ne rok
        jen_den = len(spatna) < len(cisla) and all(len(c) <= 2 for c in spatna)
        vady.append("neplatné datum" if jen_den or re.search(r"\d\s*[./-]\s*\d", roky) else "chybný letopočet")
    return vady


def _popis_rodiny(r: dict, osoby: dict) -> str:
    return "rodina " + " × ".join(osoby[i]["jmeno"] if i in osoby else "?" for i in (r["muz"], r["zena"]) if i)


def popis(o: dict) -> str:
    n = _nar(o)
    return f"{o['jmeno']} (* {n[1] if n else '?'})"


def zkontroluj(text: str, vzory: list[re.Pattern] = ()) -> list[tuple[str, str, str]]:
    """Nálezy jako (druh, osoba, podrobnost); `vzory` = výrazy ze seznamu zakázaných slov uživatele."""
    osoby, rodiny = nacti(text)
    nalezy = []
    for o in osoby.values():
        n, u = _nar(o), _umr(o)
        if len(o["famc"]) > 1:
            nalezy.append(("osoba je dítětem ve dvou rodinách", popis(o), ", ".join(o["famc"])))
        if n and u and u[0][1] < n[0][0]:
            nalezy.append(("úmrtí před narozením", popis(o), f"† {u[1]}"))
        nalezy += [("povolání nebo bydliště po úmrtí", popis(o), f"{tag} {hod}, † {u[1]}") for tag in ("OCCU", "RESI")
                   for _, hod in o["ud"].get(tag, []) if u and po_umrti(hod, u[1])]
        smrt, pohreb = o["ud"].get("DEAT"), o["ud"].get("BURI")
        if smrt and pohreb and pohreb[0][0][1] < smrt[0][0][0]:
            nalezy.append(("pohřeb před úmrtím", popis(o), f"† {smrt[0][1]}, pohřeb {pohreb[0][1]}"))
        nalezy += [(v, popis(o), f"{tag} {hod}") for tag, hod in o["data"] for v in vady_data(hod)]
        if n and u and u[0][0] - n[0][1] > MAX_VEK:
            nalezy.append((f"věk přes {MAX_VEK} let", popis(o), f"† {u[1]}"))
        narozeni = o["ud"].get("BIRT")
        if narozeni:
            for tag, seznam in o["ud"].items():
                nalezy += [("událost před narozením", popis(o), f"{tag} {raw}")
                           for (r, raw) in seznam if tag != "BIRT" and r[1] < narozeni[0][0][0]]
    for r in rodiny.values():
        nalezy += [(v, _popis_rodiny(r, osoby), f"{tag} {hod}") for tag, hod in r["data"] for v in vady_data(hod)]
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
                if ru and dn[0][0] > ru[0][1] + (POHROBEK if role == "otec" else 0.0):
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
    vsechny_texty = texty(text, osoby, rodiny)
    nalezy += zbytky(vsechny_texty) + zakazana_slova(vsechny_texty, vzory)
    nalezy += [("přídomek místo příjmení", popis(o), o["prijmeni"]) for o in osoby.values() if o["prijmeni"] in PRIDOMKY | {"st", "ml"}]
    return sorted(set(nalezy))


def jmena_v_mistech(osoby: dict, rodiny: dict) -> list[tuple[str, str, str]]:
    """Místo, jehož obec (první část před čárkou) obsahuje křestní jméno některé osoby souboru – „Lhota Dorota“."""
    krestni = {j for o in osoby.values() for j in o["krestni"].split() if len(j) >= 3}
    nalezy = []
    for zaznam, kdo in [(o, popis(o)) for o in osoby.values()] + [(r, _popis_rodiny(r, osoby)) for r in rodiny.values()]:
        for tag, misto in zaznam["mista"]:
            slova = set(misto.split(",")[0].split()[1:])  # první slovo je název obce (Anna, Josefov…), jméno se lepilo za něj
            if slova & krestni:
                nalezy.append(("křestní jméno v místě", kdo, f"{tag} {misto}"))
    return nalezy


def pohlavi_proti_prijmeni(osoby: dict) -> list[tuple[str, str, str]]:
    """Muž s ženským tvarem příjmení (-ová; -á, když soubor zná -ý), žena s mužským tvarem, jehož ženský tvar soubor zná
    (Novák × Nováková, Havel × Havlová, Tichý × Tichá)."""
    prijmeni = {o["prijmeni"] for o in osoby.values()}
    nalezy = []
    for o in osoby.values():
        p = o["prijmeni"]
        if o["sex"] == "M" and (p.endswith("ová") or (p.endswith("á") and p[:-1] + "ý" in prijmeni)):
            nalezy.append(("pohlaví nesedí s příjmením", popis(o), f"muž s příjmením {p}"))
        zenske = {p + "ová", p[:-1] + "ová", p[:-1] + "á" if p.endswith("ý") else "",
                  p[:-2] + p[-1] + "ová" if len(p) > 2 and p[-2] == "e" else ""} - {""}
        if o["sex"] == "F" and p and not p.endswith("á") and zenske & prijmeni:
            nalezy.append(("pohlaví nesedí s příjmením", popis(o), f"žena s mužským tvarem příjmení {p}"))
    return nalezy


# --- texty souboru: zbytky po čištění a zakázaná slova -----------------------------------------------------------------

TEXTOVE = ("NOTE", "OCCU", "PLAC", "ADDR", "RELI", "TYPE", "TITL")
ZBYTKY = tuple((nazev, re.compile(vzor)) for nazev, vzor in (
    ("prázdná závorka", r"\(\s*[;,:–-]*\s*\)"),
    ("osiřelá interpunkce v závorce", r"\(\s*[;,](?!\s*\))|(?<![(\s])\s*[;,]\s*\)"),
    ("zbylá značka", r"\[\[|\]\]|\*\*(?=[^\W\d_])|(?<=\w)\*\*(?!\*)|(?<!\w)`[^`]+`|\\n(?![a-z])|[\x00-\x08\x0b-\x1f\x7f]"
                     r"|\b(?:undefined|NaN|null)\b|\bNone\b(?! [a-z])")))
# Konec poznámky uprostřed věty; „fol. 12 a“, „fol. 12 v“ a „1850–“ jsou v pořádku.
USEKNUTO = re.compile(
    r"(?:[(„]|(?<![\d–-])(?<!\d )[–-]|(?<!\d)\s[av]|\s(?:i|ve|z|ze|na|do|od|po|u|s|se|k|ke|č\.|ř\.|sn\.|viz|podle|že|nebo|ale|jako|kter[ýáéí]))$")
# „zemřel 14. Pohřben byl…“ – z data zbyl jen den; měsíc smí být i s velkým písmenem, německy, latinsky nebo římskou číslicí
DEN_BEZ_MESICE = re.compile(
    r"(?:†|\*|\b[Dd]ne|\b[Dd]en|[Zz]emřela?|[Nn]arozena?|[Pp]okřtěna?|[Pp]ohřbena?|při (?:křtu|sňatku)) \d{1,2}\."
    r"(?=\s*\Z|\n(?![a-záčďéěíňóřšťúůýž])| (?!Jan|Jän|Feb|Mar|Mär|Apr|Mai|Maj|Jun|Jul|Aug|Sep|Okt|Oct|Nov|Dez|Dec|[IVX]+\b|(?:Led|Únor|Břez|Dub|Květ|Červ|Srp|Září|Říj|Listop|Prosin)\w*)[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ„])")
HTML = re.compile(r"(?i)</?(?:p|br|b|i|u|a|div|span|strong|em|ul|ol|li|table|tr|td|h[1-6]|font|img)\b[^<>]*>|&(?:nbsp|amp|lt|gt|quot);")
URL = re.compile(r"https?://(?:\([^\s()]*\)|[^\s()])+")
DELKA_ZALOMENI = 60  # delší řádek mohl zalomit program, který soubor zapsal – konec věty se na něm neposuzuje


def texty(text: str, osoby: dict, rodiny: dict) -> list[tuple[str, str, str, str]]:
    """(čí záznam, druh záznamu, tag, text) každého řádku souboru. Dlouhé řádky jsou spojené (CONC), jinak by se slovo na zlomu
    nenašlo; pokračování (CONT) je další řádek téhož textu; sdílená poznámka patří tomu, kdo na ni odkazuje."""
    popisky = {i: popis(o) for i, o in osoby.items()}
    popisky.update((i, _popis_rodiny(r, osoby)) for i, r in rodiny.items())
    radky, odkazy, xid, typ = [], {}, None, "?"
    for radek in re.sub(r"\n[ \t]*\d{1,2}[ \t]+CONC(?:[ \t]|(?=\n|\Z))", "", text.lstrip("\ufeff")).split("\n"):
        casti = rozloz(radek)
        if not casti or casti[2] == "CONT":
            if radky:
                radky[-1][3] += "\n" + (casti[3] if casti else radek).rstrip()
            continue
        uroven, xid_radku, tag, hodnota = *casti[:3], casti[3].rstrip()
        if uroven == 0:
            xid, typ = xid_radku, tag
        elif tag == "NOTE" and xid in popisky and re.fullmatch(r"@\S+@", hodnota):
            odkazy.setdefault(hodnota, popisky[xid])
        radky.append([xid, typ, tag, hodnota])
    return [(popisky.get(x) or odkazy.get(x) or f"záznam {typ}" + (f" {x}" if x else ""), typ, tag, hodnota.replace("@@", "@"))
            for x, typ, tag, hodnota in radky]


def _uryvek(text: str, od: int, do: int, okraj: int = 40) -> str:
    kus = text[max(0, od - okraj):do + okraj].replace("\n", " ")
    return re.sub(r"[\x00-\x1f\x7f]", lambda m: f"\\x{ord(m.group()):02x}", kus).strip()


def _odstavce(text: str) -> list[str]:
    """Řádky poznámky; řádek jen zalomený uprostřed věty (dlouhý, nebo další začíná malým písmenem či číslicí) je spojený."""
    radky = text.split("\n")
    odstavce = [radky[0]]
    for pred, radek in zip(radky, radky[1:]):
        if pred.strip() and radek.strip() and (len(pred) >= DELKA_ZALOMENI or radek[0].islower() or radek[0].isdigit()):
            odstavce[-1] += " " + radek
        else:
            odstavce.append(radek)
    return [o.strip() for o in odstavce]


def _osirela_cisla(text: str) -> list[str]:
    """Závorky s čísly, která nejsou roky a nikdo je nepojmenoval („(3950 a 3954)“): číslo větší než letošek, nebo výčet
    s číslem 100–1499. Výčet za slovem („fol. 1265, 270 a 276“) hlásí jen větší než letošek, výčet s „č.“ a číslo se snímkem ne."""
    nalezene = []
    for zavorka in re.findall(r"\(([^()]*)\)", text):
        cisla, za_slovem, pred = [], False, ""
        for usek in [*re.split(r"[;,] ", zavorka), "konec"]:
            if re.fullmatch(r"\d{1,5}(?:(?: a | ?– ?)\d{1,5})*", usek):
                za_slovem = za_slovem if cisla else bool(re.search(r"\D\d+$", pred))
                cisla += map(int, re.findall(r"\d+", usek))
            else:
                vycet = len(cisla) > 1 and max(cisla) > 999 and any(99 < c < 1500 for c in cisla) and not za_slovem
                if cisla and "č. " not in zavorka and not re.match(r"sn\.|snímek", usek) and (max(cisla) > date.today().year or vycet):
                    nalezene.append(f"({zavorka})")
                cisla = []
            pred = usek
    return nalezene


def zbytky(seznam: list[tuple[str, str, str, str]]) -> list[tuple[str, str, str]]:
    """Stopy po nedokonalém čištění textu v poznámkách, povoláních, místech a adresách osob a rodin."""
    nalezy = []
    for kdo, typ, tag, hodnota in seznam:
        if typ not in ("INDI", "FAM", "NOTE") or tag not in TEXTOVE:
            continue
        cisty = URL.sub("URL", hodnota)
        vady = [f"{nazev}: {_uryvek(cisty, m.start(), m.end())}" for nazev, vzor in ZBYTKY for m in vzor.finditer(cisty)]
        bez_paru, pred = cisty, None
        while bez_paru != pred:
            bez_paru, pred = re.sub(r"\([^()]*\)", "", bez_paru), bez_paru
        vady += [f"neuzavřená závorka: {_uryvek(bez_paru, m.start(), m.end())}" for m in re.finditer(r"(?<![:;-])\(", bez_paru)]
        if tag not in ("PLAC", "ADDR"):
            vady += [f"čísla v závorce, která nejsou roky: {c}" for c in _osirela_cisla(cisty)]
        if tag == "NOTE":
            vady += [f"den bez měsíce: {_uryvek(cisty, m.start(), m.end())}" for m in DEN_BEZ_MESICE.finditer(cisty)]
            vady += [f"věta končí uprostřed: {_uryvek(o, len(o), len(o), 60)}" for o in _odstavce(cisty) if USEKNUTO.search(o)]
            if cisty.rstrip().endswith((",", ";")):  # uvnitř poznámky je to běžný výčet po řádcích
                vady.append(f"věta končí uprostřed: {_uryvek(cisty.rstrip(), len(cisty.rstrip()), len(cisty), 60)}")
        nalezy += [(ZBYTEK, kdo, f"{tag}, {v}") for v in vady]
    return nalezy


def zakazana_slova(seznam: list[tuple[str, str, str, str]], vzory: list[re.Pattern]) -> list[tuple[str, str, str]]:
    """Každý výskyt slova ze seznamu uživatele kdekoli v souboru."""
    nalezy = []
    for kdo, _, tag, hodnota in seznam:
        for vzor in vzory:
            for m in vzor.finditer(hodnota):
                if not m.group():
                    raise ValueError(f"výraz „{vzor.pattern}“ v seznamu zakázaných slov vyhoví i prázdnému místu – doplň do něj hledané slovo")
                nalezy.append((ZAKAZANE, kdo, f"{tag}, výraz „{vzor.pattern}“: {_uryvek(hodnota, m.start(), m.end())}"))
    return nalezy


def upozorneni(text: str) -> list[tuple[str, str, str]]:
    """Neobvyklé údaje, které mohou být pravda – nahrání nebrání, jsou vodítkem k ověření."""
    osoby, rodiny = nacti(text)
    vysledek = []
    snatky, deti_rodice = defaultdict(list), defaultdict(set)
    for r in rodiny.values():
        for rid in (r["muz"], r["zena"]):
            rodic = osoby.get(rid)
            rn = _nar(rodic) if rodic else None
            for did in r["deti"]:
                dn = _nar(osoby[did]) if did in osoby else None
                if rn and dn and MIN_VEK_RODICE <= dn[0][1] - rn[0][0] < VEK_RODICE_UPOZORNENI:
                    vysledek.append((f"rodič mladší {VEK_RODICE_UPOZORNENI} let", popis(osoby[did]), f"rodič {popis(rodic)}"))
            if r["marr"] and rn and MIN_VEK_SNATKU <= r["marr"][0][1] - rn[0][0] < VEK_SNATKU_UPOZORNENI:
                vysledek.append((f"sňatek pod {VEK_SNATKU_UPOZORNENI} let", popis(rodic), f"sňatek {r['marr'][1]}"))
            if r["marr"] and rid:
                snatky[rid].append(r)
        for d in r["deti"]:
            for klic in (("rodina", id(r)), ("rodič", r["muz"]), ("rodič", r["zena"])):
                if klic[1] and d in osoby and _nar(osoby[d]):
                    deti_rodice[klic].add(d)
        deti = sorted(((_nar(osoby[d]), osoby[d]) for d in r["deti"] if d in osoby and _nar(osoby[d])), key=lambda x: x[0][0][0])
        for a, oa in deti:
            if r["marr"] and a[0][1] < r["marr"][0][0]:
                vysledek.append(("dítě narozené před sňatkem rodičů", popis(oa), f"sňatek {r['marr'][1]}"))
    videne = set()
    for ids in deti_rodice.values():  # děti jedné rodiny i téhož rodiče napříč jeho rodinami (nevlastní sourozenci)
        deti = sorted(((_nar(osoby[d]), osoby[d], d) for d in ids), key=lambda x: x[0][0][0])
        for i, (a, oa, da) in enumerate(deti):
            for b, ob, db in deti[i + 1:]:
                spolecne = set(oa["krestni"].split()) & set(ob["krestni"].split())
                if not spolecne or (da, db) in videne or a[0] == b[0]:  # stejné rozpětí = dvojčata nebo táž osoba
                    continue
                videne.add((da, db))
                shoda = "stejnojmenní" if oa["krestni"] == ob["krestni"] else "částečně stejnojmenní"
                if b[0][0] - a[0][1] <= 3 / 365:  # přibližná data se překrývají – kdo je starší, nevíme
                    ua, ub = _umr(oa), _umr(ob)
                    if not (ua and ua[0][1] < b[0][0]) and not (ub and ub[0][1] < a[0][0]) and b[0][1] - a[0][0] > 3 / 365:
                        vysledek.append((f"{shoda} sourozenci, pořadí narození nejisté", popis(oa), f"a {popis(ob)} – ověřit, kdo je kdo"))
                    continue
                ua = _umr(oa)
                if not ua:
                    vysledek.append((f"{shoda} sourozenci, starší bez úmrtí", popis(oa),
                                     f"mladší {popis(ob)} – jméno se znovu dávalo obvykle až po smrti staršího"))
                elif ua[0][0] > b[0][1]:
                    vysledek.append((f"{shoda} sourozenec narozen za života staršího", popis(oa), f"mladší {popis(ob)}, starší † {ua[1]}"))
    for rid, rodiny_osoby in snatky.items():
        poradi = sorted(rodiny_osoby, key=lambda r: r["marr"][0][0])
        for prvni, druha in zip(poradi, poradi[1:]):
            partner = osoby.get(prvni["zena"] if prvni["muz"] == rid else prvni["muz"])
            pu = _umr(partner) if partner else None
            if pu and pu[0][0] > druha["marr"][0][1]:
                vysledek.append(("sňatek za života předchozího partnera", popis(osoby[rid]),
                                 f"sňatek {druha['marr'][1]}, {popis(partner)} † {pu[1]}"))
    dvojnici = defaultdict(list)
    for o in osoby.values():
        n = _nar(o)
        if n and DEN.fullmatch(n[1]):
            dvojnici[(o["jmeno"], n[1])].append(o["id"])
    vysledek += [("stejná osoba dvakrát", f"{j} (* {d})", ", ".join(ids)) for (j, d), ids in dvojnici.items() if len(ids) > 1]
    vysledek += jmena_mh(osoby) + neobvykly_vek(osoby, rodiny) + umrti_z_opakovaneho_jmena(osoby, rodiny)
    vysledek += jmena_v_mistech(osoby, rodiny) + pohlavi_proti_prijmeni(osoby)
    vysledek += [("značka HTML v textu", kdo, f"{tag}: {_uryvek(hodnota, m.start(), m.end())}")
                 for kdo, typ, tag, hodnota in texty(text, osoby, rodiny) if typ in ("INDI", "FAM", "NOTE") and tag in TEXTOVE
                 for m in [HTML.search(hodnota)] if m]
    return sorted(set(vysledek))


def neobvykly_vek(osoby: dict, rodiny: dict) -> list[tuple[str, str, str]]:
    """Starší rodič, pozdní sňatek, velký rozdíl manželů a dlouhé rozpětí dětí jedné matky; vždy nejmenší věk, který data
    dovolí. Rodiče nad blokující mezí hlásí `zkontroluj`, tady se neopakuje."""
    vysledek, deti_matky = [], defaultdict(dict)
    for r in rodiny.values():
        manzele = [(osoby[i], _nar(osoby[i])) for i in (r["muz"], r["zena"]) if i in osoby and _nar(osoby[i])]
        deti = [(osoby[d], _nar(osoby[d])) for d in r["deti"] if d in osoby and _nar(osoby[d])]
        for role, rid, mez, nejvic in (("otec", r["muz"], VEK_OTCE_UPOZORNENI, MAX_VEK_OTCE),
                                       ("matka", r["zena"], VEK_MATKY_UPOZORNENI, MAX_VEK_MATKY)):
            rn = _nar(osoby[rid]) if rid in osoby else None
            for dite, dn in deti if rn else []:
                vek = dn[0][0] - rn[0][1]
                if mez <= vek <= nejvic:
                    vysledek.append((f"{role} {mez} a víc let při narození dítěte", popis(dite),
                                     f"{role} {popis(osoby[rid])}, nejméně {int(vek)} let"))
        for o, n in manzele if r["marr"] else []:
            vek = r["marr"][0][0] - n[0][1]
            if vek >= POZDNI_SNATEK:
                vysledek.append((f"sňatek v {POZDNI_SNATEK} letech nebo později", popis(o), f"sňatek {r['marr'][1]}, nejméně {int(vek)} let"))
        if len(manzele) == 2:
            (muz, nm), (zena, nz) = manzele
            rozdil = max(nz[0][0] - nm[0][1], nm[0][0] - nz[0][1])
            if rozdil >= ROZDIL_MANZELU:
                vysledek.append((f"manželé od sebe {ROZDIL_MANZELU} a víc let", popis(muz), f"manželka {popis(zena)}, nejméně {int(rozdil)} let"))
        if r["zena"] in osoby:
            deti_matky[r["zena"]].update({o["id"]: (o, n) for o, n in deti})
    for matka, deti in deti_matky.items():
        if not deti:
            continue
        prvni, posledni = min(deti.values(), key=lambda d: d[1][0][1]), max(deti.values(), key=lambda d: d[1][0][0])
        rozpeti_deti = posledni[1][0][0] - prvni[1][0][1]
        if rozpeti_deti > ROZPETI_DETI:
            vysledek.append((f"děti jedné matky v rozpětí nad {ROZPETI_DETI} let", popis(osoby[matka]),
                             f"{popis(prvni[0])} a {popis(posledni[0])}, nejméně {int(rozpeti_deti)} let"))
    return vysledek


def umrti_z_opakovaneho_jmena(osoby: dict, rodiny: dict) -> list[tuple[str, str, str]]:
    """Úmrtí „před“ dnem, kdy se narodil nebo byl pokřtěn sourozenec: takovou mez dává jen znovu použité jméno, ne zápis úmrtí.
    Rozhoduje den, ne shoda jmen – rejstřík píše totéž jméno i tam, kde ho soubor vede jinak (Pavlína × Pavla)."""
    vysledek = []
    for r in rodiny.values():
        deti = [osoby[d] for d in r["deti"] if d in osoby]
        for o in deti:
            meze = {hod.removeprefix("BEF ") for _, hod in o["ud"].get("DEAT", []) if hod.startswith("BEF ") and DEN.search(hod)}
            vysledek += [("úmrtí jen z opakovaného jména", popis(o), f"† před narozením sourozence {popis(s)}") for s in deti
                         if s is not o and meze & {hod for tag in ("BIRT", *KRTY) for _, hod in s["ud"].get(tag, [])}]
    return vysledek


def jmena_mh(osoby: dict) -> list[tuple[str, str, str]]:
    """Podle kontroly konzistence MyHeritage: přídomek v křestním jménu („Jan st. Novák“ – patří
    za příjmení) a příjmení, které se od jiného v souboru liší jen koncovým „e“ (Hampl × Hample; ženský a mužský tvar
    Tichá × Tichý hlásí MyHeritage také, ten chyba není). Hlásí se osoby s méně častým tvarem."""
    vysledek = [("přídomek v křestním jménu", popis(o), o["krestni"]) for o in osoby.values()
                if {s.lower().rstrip(".") for s in o["krestni"].split()} & {p.rstrip(".") for p in PRIDOMKY}]
    pocty = defaultdict(int)
    for o in osoby.values():
        pocty[o["prijmeni"]] += 1
    for kratke in [p for p in pocty if p and p + "e" in pocty]:
        mene = kratke if pocty[kratke] <= pocty[kratke + "e"] else kratke + "e"
        jine = kratke + "e" if mene == kratke else kratke
        vysledek += [("nejednotný pravopis příjmení", popis(o), f"{mene} {pocty[mene]}× proti {jine} {pocty[jine]}×")
                     for o in osoby.values() if o["prijmeni"] == mene]
    return vysledek


def bez_vyjimek(nalezy: list, vyjimky: list[dict]) -> tuple[list, list]:
    """Rozdělí nálezy na platné a na ty, které kryje jmenovitá výjimka; výjimka bez důvodu nebo bez nálezu je chyba. Pole `text`
    omezí výjimku na nález, jehož podrobnost ho obsahuje – u zakázaných slov a zbytků po čištění povinné, jinak by kryla i budoucí únik."""
    for v in vyjimky:
        if not (v.get("druh") and v.get("osoba") and v.get("duvod")):
            raise ValueError(f"výjimka kontroly GEDCOM musí mít druh, osobu a důvod: {v}")
        if v["druh"] in DRUHY_TEXTU and not v.get("text"):
            raise ValueError(f"výjimka na nález v textu musí mít i pole text s doslovným kusem vypsané podrobnosti: {v}")

    def kryje(v, nalez):
        return (v["druh"], v["osoba"]) == nalez[:2] and v.get("text", "") in nalez[2]
    if nepouzite := [(v["druh"], v["osoba"]) for v in vyjimky if not any(kryje(v, n) for n in nalezy)]:
        raise ValueError(f"výjimka kontroly GEDCOM už nemá nález – smaž ji: {sorted(nepouzite)}")
    kryte = [any(kryje(v, n) for v in vyjimky) for n in nalezy]
    return [n for n, k in zip(nalezy, kryte) if not k], [n for n, k in zip(nalezy, kryte) if k]


def bez_overenych(seznam: list, overena: list[dict]) -> tuple[list, list]:
    """Rozdělí upozornění na otevřená a ověřená (shoda druhu, osoby i podrobnosti – po změně údaje ověření neplatí);
    položka bez některého pole nebo bez svého upozornění je chyba."""
    for v in overena:
        if not all(v.get(p) for p in ("druh", "osoba", "podrobnost", "duvod")):
            raise ValueError(f"ověřené upozornění musí mít druh, osobu, podrobnost a důvod: {v}")
    klice = {(v["druh"], v["osoba"], v["podrobnost"]) for v in overena}
    if zastarale := klice - set(seznam):
        raise ValueError(f"ověřené upozornění už kontrola nehlásí – údaj se změnil, ověř ho znovu nebo položku smaž: {sorted(zastarale)}")
    return [n for n in seznam if n not in klice], [n for n in seznam if n in klice]


def cti(cesta: Path, co: str) -> str:
    """Text souboru bez značky BOM a s písmeny v jednotném zápisu – jinak by se slovo ze seznamu a totéž slovo ve stromu nepotkaly."""
    try:
        return unicodedata.normalize("NFC", cesta.read_text(encoding="utf-8").lstrip("\ufeff"))
    except UnicodeDecodeError:
        raise ValueError(f"{co} {cesta} není v kódování UTF-8 – ulož nebo vyexportuj ho znovu v UTF-8") from None
    except FileNotFoundError:
        raise ValueError(f"{co} {cesta} neexistuje – zkontroluj cestu") from None
    except OSError as chyba:
        raise ValueError(f"{co} {cesta} nejde přečíst ({chyba.strerror}) – zkontroluj cestu a práva k souboru") from None


def cti_seznam(cesta: Path, co: str) -> list[dict]:
    try:
        seznam = json.loads(cti(cesta, co))
    except json.JSONDecodeError as chyba:
        raise ValueError(f"{co} {cesta} není platný JSON (řádek {chyba.lineno}: {chyba.msg}) – oprav ho") from None
    if not isinstance(seznam, list) or not all(isinstance(v, dict) for v in seznam):
        raise ValueError(f"{co} {cesta} musí být JSON seznam objektů: [{{\"druh\": …, \"osoba\": …, \"duvod\": …}}]")
    return seznam


def cti_vzory(cesta: Path) -> list[re.Pattern]:
    vzory = []
    for cislo, radek in enumerate(cti(cesta, "seznam zakázaných slov").splitlines(), 1):
        vyraz = radek.strip()
        if not vyraz or vyraz.startswith("#"):
            continue
        try:
            vzory.append(re.compile(vyraz))
        except re.error as chyba:
            raise ValueError(f"seznam zakázaných slov {cesta}, řádek {cislo}: „{vyraz}“ není platný regulární výraz ({chyba}) – oprav ho; "
                             "znaky . ( ) [ ] * + ? se jako obyčejný text píší se zpětným lomítkem") from None
    if not vzory:
        raise ValueError(f"seznam zakázaných slov {cesta} je prázdný – doplň výrazy (jeden na řádek), nebo přepínač vynech")
    return vzory


def main(argv: list[str]) -> int:
    if not argv:
        raise SystemExit("Použití: kontrola_gedcom.py <soubor.ged> [--vyjimky <soubor.json>] [--overena <soubor.json>] "
                         "[--zakazana-slova <soubor.txt>]")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("soubor", type=Path)
    ap.add_argument("--vyjimky", type=Path)
    ap.add_argument("--overena", type=Path)
    ap.add_argument("--zakazana-slova", type=Path)
    a = ap.parse_args(argv)
    try:
        cesta_vyjimek = a.vyjimky or VYJIMKY
        if a.vyjimky and not cesta_vyjimek.exists():
            print(f"POZOR: soubor výjimek {cesta_vyjimek} neexistuje, beru prázdný seznam", file=sys.stderr)
        vyjimky = cti_seznam(cesta_vyjimek, "soubor výjimek") if cesta_vyjimek.exists() else []
        overena = cti_seznam(a.overena, "seznam ověřených upozornění") if a.overena else []
        vzory = cti_vzory(a.zakazana_slova) if a.zakazana_slova else []
        if not vzory:  # kontrola slov neběží, takže o jejích výjimkách nejde říct, že už nic nekryjí
            vyjimky = [v for v in vyjimky if v.get("druh") != ZAKAZANE]
        text = cti(a.soubor, "soubor stromu")
        osoby, rodiny = nacti(text)
        print(f"Osob {len(osoby)}, rodin {len(rodiny)}.")
        if not osoby:
            raise ValueError(f"v souboru {a.soubor} není žádná osoba – je to opravdu export stromu ve formátu GEDCOM? (osoba je řádek „0 @I1@ INDI“)")
        nalezy, kryte = bez_vyjimek(zkontroluj(text, vzory), vyjimky)
        ostatni, overene = bez_overenych(upozorneni(text), overena)
    except ValueError as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 1
    for druh, osoba, podrobnost in kryte:
        print(f"VÝJIMKA {druh}: {osoba} – {podrobnost}")
    siroke = {v["osoba"] for v in vyjimky if not v.get("text")}   # pole text výjimku zúží, kryje-li jen jeden řádek
    pocty = Counter(osoba for _, osoba, _ in kryte)
    for osoba in pocty:
        stejne = [o["id"] for o in osoby.values() if popis(o) == osoba]
        if len(stejne) > 1 and (osoba in siroke or pocty[osoba] > 1):
            print(f"POZOR: „{osoba}“ je v souboru {len(stejne)}× ({', '.join(stejne)}) a výjimka kryje všechny – ověř každou osobu, "
                  "nebo výjimku zuž polem \"text\" s kusem podrobnosti")
    for druh, osoba, podrobnost in nalezy:
        print(f"NÁLEZ {druh}: {osoba} – {podrobnost}")
    for druh, osoba, podrobnost in ostatni:
        print(f"UPOZORNĚNÍ {druh}: {osoba} – {podrobnost}")
    print(f"zakázaná slova: {len(vzory)} výrazů ze seznamu {a.zakazana_slova}" if vzory else
          "zakázaná slova: kontrola neproběhla – seznam slov, která nesmí ven, se zadává přepínačem --zakazana-slova <soubor.txt>")
    print(f"kontrola GEDCOM: {len(nalezy)} nálezů, {len(kryte)} krytých výjimkou, {len(ostatni)} upozornění (nahrání nebrání), "
          f"{len(overene)} ověřených ({a.soubor})")
    return 1 if nalezy else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

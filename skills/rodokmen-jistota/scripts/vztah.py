#!/usr/bin/env python3
"""Příbuzenský vztah předka z jeho čísla (Kekulé) a kontrola příbuzenských slov v textu.

Vztah se počítá jen z čísla, nikdy z hlavy: osoba č. 1 je ta, od které strom začíná, 2–3 rodiče, 4–7 dědečkové a babičky,
8–15 pra-, 16–31 prapra-, 32–63 praprapra-, od č. 64 „předek v N. generaci“. Sudé číslo je muž, liché žena.

  python3 vztah.py 31                                  č. 31 Anna Malá – praprababička (4. generace nad osobou č. 1)
  python3 vztah.py Malá                                všichni předci, jejichž jméno obsahuje zadaný text
  python3 vztah.py --text kapitola.md [další soubory]  příbuzenská slova, která nesedí s číslem nebo jménem předka

Odkud se generace počítají: „N. generace nad osobou č. 1“ = rodiče jsou 1. generace nad ní. „Předek v N. generaci“ počítá
i osobu č. 1 jako první, jak je zvykem v textu knihy a na vývodu: č. 64 je předek v 7. generaci, 6 generací nad osobou č. 1.

Data projektu: --data <projekt>/data nebo proměnná RODOKMEN_DATA. Pro samotné číslo nejsou potřeba (vypíše se vztah bez jména);
--text bez nich zkontroluje jen slova, u kterých stojí číslo předka v závorce.

Co --text kontroluje: slova otec, matka, děda, babička a všechna s „pra-“, u kterých stojí číslo předka v závorce – „babička (č. 7)“,
„(č. 31, praprababička)“, „praprababička Anna Malá, roz. Rudá (č. 31)“ –, a slova s přivlastněním osobě č. 1 a jménem („moje
prababička Anna Malá“, s --osoba-1 Jan i „Janova prababička…“). Hvězdičky a podtržítka Markdownu nevadí.
Co nekontroluje, protože je to vztah k někomu jinému: „otec č. 82“ bez závorky (bývá to i dům), „její prababička (č. 31)“, „babička Anny
(č. 9)“ – jméno ve 2. pádě. „Otec (č. 62)“ v příběhu Anny (č. 31) je její otec: slovo bez „pra-“, které nesedí s osobou č. 1, se nehlásí
jako nesoulad, když text v okolí nebo na začátku jmenuje toho, čí otec nebo babička by to byla, nebo když pád jména nejde poznat
(„babička Marie (č. 9)“). Výpis takové řádky jen vyjmenuje, ať je projdeš očima.
V přepisu vyprávění mluví „moje babička“ za vypravěče, ne za osobu č. 1; takový text sem nepatří.

rc 0 = v pořádku (nebo „nebylo co ověřit“), rc 1 = nesoulad v textu nebo nikdo toho jména, rc 2 = chybné zadání, soubor nebo data.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
from pathlib import Path

from spolecne import PROMENNA, ChybaDat, cti_text, nacti_osoby, slozka_dat, stejne_jmeno

KORENY = (  # (tvary slova, generace nad osobou č. 1, žena)
    (r"děd(?:a|y|u|e|ovi|em|ou|ové|ů|ům)?|dědeč\w*", 2, False),
    (r"babič\w*", 2, True),
    (r"ot(?:ec|ce|ci|cem)|tatín\w*", 1, False),
    (r"mat(?:ka|ky|ce|ku|kou)|mamin\w*", 1, True),
)
SLOVO = re.compile(r"(?<!\w)((?:pra-?)*)(" + "|".join(k for k, _, _ in KORENY) + r")(?!\w)", re.IGNORECASE)
MOJE_TVOJE = r"tv(?:oje|ou|é|á|ého|ému|ým|ůj|ojí)|mo(?:je|u|jí)|m(?:ůj|ého|ému|é|ým)"  # „má“ ne: „Josef má matku Annu“
JEJI_JEHO = re.compile(r"(?<!\w)(?:její\w*|jeho|jejich|sv(?:ůj|á|é|ou|oje|ojí|ého|ému|ém|ým))\s+$", re.IGNORECASE)
JINE_JMENO = re.compile(r"(?<!\w)[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]\w+(?:ův|ov[aouyě]|ovou|ov[ýi]\w*|in|in[aouyě]|inou|in[ýi]\w*)\s+$")
CISLO = r"č\.\s?(\d{1,5})(?![\d–-])"  # „(č. 8–15)“ je rozsah generace, ne jedna osoba
JMENO = r"((?:[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ][a-záčďéěíňóřšťúůýž]+\s?){1,3})"
ROZENA = r"(?:,?\s*(?:roz(?:en[áéou]+|\.)|provd(?:an[áéou]+|\.)|vdan[áéou]+)\s+" + JMENO.replace("((?:", "(?:(?:") + r")?"
ZACATEK_ZAVORKY = re.compile(r"\(\s*" + CISLO + r"\s*[,–:-]\s*$")  # „(č. 31, praprababička)“
CISLO_ZA = re.compile(r"\s*\(\s*" + CISLO)  # „praprababička (č. 31)“
JMENO_A_CISLO = re.compile(r"\s+" + JMENO + ROZENA + r"\s*,?\s*\(\s*" + CISLO)  # „praprababička Anna Malá, roz. Rudá (č. 31)“
PRVNI_PAD = re.compile(r"děda?|dědeček|babička|otec|tatínek|matka|maminka", re.IGNORECASE)
DRUHY_PAD = re.compile(r"děd[ay]|dědečka|babičky|otce|tatínka|matky|maminky", re.IGNORECASE)


def generace(k: int) -> int:
    """Kekulého číslo → generace nad osobou č. 1 (0 = č. 1, 1 = rodiče, 3 = 8–15)."""
    if k < 1:
        raise ValueError(f"číslo předka je 1 a víc, ne {k}")
    return k.bit_length() - 1


def je_zena(k: int) -> bool:
    return k > 1 and k % 2 == 1


def vztah(k: int) -> str:
    """Kekulého číslo → příbuzenské slovo."""
    g, zena = generace(k), je_zena(k)
    if g == 0:
        return "osoba, od které se počítá"
    if g == 1:
        return "matka" if zena else "otec"
    if g <= 5:
        return "pra" * (g - 2) + ("babička" if zena else "dědeček")
    return f"{'předkyně' if zena else 'předek'} v {g + 1}. generaci"


def popis(k: int, predci: dict[int, str] | None) -> str:
    """„č. 31 Anna Malá – praprababička (4. generace nad osobou č. 1)“; bez dat projektu bez jména."""
    g = generace(k)
    jmeno = f" {predci[k]}" if predci and k in predci else ""
    kde = f" ({g}. generace nad osobou č. 1)" if 0 < g <= 5 else f" (osoba č. 1 je první; {g} generací nad ní)" if g else ""
    return f"č. {k}{jmeno} – {vztah(k)}{kde}" + ("; v datech projektu tahle osoba není" if predci is not None and k not in predci else "")


def privlastneni(jmeno: str, zena: bool) -> str:
    """Tvary přivlastňovacího jména osoby č. 1 jako regulární výraz: Jan → Janův, Janova, Janovu…; Jana → Janin, Janina, Janinu…"""
    if not re.fullmatch(r"[^\W\d_]{2,}", jmeno):
        raise ChybaDat(f"--osoba-1 čeká jedno křestní jméno v 1. pádě (Jan, Marie), ne „{jmeno}“.")
    if jmeno.endswith("í"):  # Jiří: přivlastnění je 2. pád
        return re.escape(jmeno) + "ho"
    kmen = jmeno[:-1] if jmeno[-1] in "aeo" else jmeno
    if zena:
        for tvrda, mekka in (("ch", "š"), ("k", "č"), ("g", "ž"), ("h", "ž"), ("r", "ř")):  # Blanka → Blančin, Petra → Petřin
            if kmen.endswith(tvrda):
                kmen = kmen[:-len(tvrda)] + mekka
                break
        return re.escape(kmen) + r"in(?:a|o|u|y|ě|i|ou|ých|ým|ými|ém)?"
    kmeny = {kmen}
    if vkladne := re.fullmatch(r"(.+?)([dtn]?)(?<!i)([eě])([klc])", kmen):  # Karel → Karlův, Zdeněk → Zdeňkův; Daniel → Danielův
        zacatek, souhlaska, samohlaska, konec = vkladne.groups()
        kmeny.add(zacatek + (souhlaska.translate(str.maketrans("dtn", "ďťň")) if samohlaska == "ě" else souhlaska) + konec)
    return "(?:" + "|".join(map(re.escape, sorted(kmeny))) + r")(?:ův|ov(?:a|o|u|y|ě|i|ou|ých|ým|ými|ém))"


def rozbor_slova(pra: str, koren: str) -> tuple[int, bool]:
    """„pra“ × n + kořen → (generace nad osobou č. 1, žena); i „pra-prababička“."""
    for vzor, zaklad, zena in KORENY:
        if re.fullmatch(vzor, koren, re.IGNORECASE):
            return zaklad + pra.lower().count("pra"), zena
    raise ValueError(f"neznámé příbuzenské slovo {pra + koren!r}")


def predci_podle_jmena(jmeno: str, predci: dict[int, str]) -> list[int]:
    """Předci, v jejichž jméně je každé slovo z `jmeno`, i v jiném pádě („Annu Novákovou“)."""
    return [k for k, n in predci.items() if all(any(stejne_jmeno(slovo, cast) for cast in n.split()) for slovo in jmeno.split())]


def pady(jmeno: str, zena: bool, nominativ: str = "") -> set[int]:
    """Které pády může mít jméno v textu podle koncovek všech jeho slov: 1, 2 nebo 0 (jiný). `nominativ` = jméno z dat projektu."""
    mozne = {0, 1, 2}
    for i, slovo in enumerate(jmeno.split()):
        s = slovo.lower()
        if s.endswith(("y", "i")) and (i or slovo in nominativ.split()):  # Nagy, Rosztási, Harry: v 1. pádě i v ostatních stejně
            tvar = {0, 1, 2}
        elif zena:
            tvar = ({1} if s.endswith(("a", "á")) else {1, 2} if s.endswith("e") else {2} if s.endswith("y") else {0, 2} if s.endswith("é")
                    else {0} if s.endswith(("ě", "u", "i")) else {0, 1, 2})  # -í, -ů a cizí jména na souhlásku se neskloňují
        else:
            tvar = ({0} if s.endswith(("em", "ým", "ovi", "ému", "u")) else {2} if s.endswith(("ho", "y")) else {1, 2} if s.endswith(("a", "e"))
                    else {0, 1, 2} if s.endswith("ů") else {1})
            if nominativ and s.endswith("a"):  # Ota, Procházka jsou tak i v datech; „Jana“ je u Jana 2. pád
                tvar = {1} if slovo in nominativ.split() else {2}
        mozne &= tvar
    return mozne


def cislo_u_slova(slovo: str, bez_pra: bool, pred: str, za: str, predci: dict[int, str]) -> tuple[int, bool] | None:
    """(číslo předka v závorce, jestli ke slovu patří jistě), nebo None. Jméno mezi slovem a číslem musí být přístavek („babička Anna Malá
    (č. 5)“), ne čí je to babička („babička Anny (č. 9)“)."""
    if m := ZACATEK_ZAVORKY.search(pred):
        # „(č. 62, otec Josefy)“, „(č. 62, otec kmotry)“ = vztah k někomu jinému
        jiny = re.match(r"\s+[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]", za) or (bez_pra and not re.match(r"\s*[),;–]", za))
        return None if jiny else (int(m.group(1)), True)
    if m := CISLO_ZA.match(za):
        return int(m.group(1)), True
    if not (m := JMENO_A_CISLO.match(za)):
        return None
    k = int(m.group(2))
    mozne, koren = pady(m.group(1), je_zena(k), predci.get(k, "")), re.sub(r"^(?:pra-?)+", "", slovo, flags=re.IGNORECASE)
    if not mozne:  # slova jména si pádem odporují: nepřeskočit, „pra-“ zkontrolovat a ostatní dát k projití
        return k, not bez_pra
    if PRVNI_PAD.fullmatch(koren):
        jiste, mozna = mozne == {1}, 1 in mozne
    elif DRUHY_PAD.fullmatch(koren):
        jiste, mozna = False, 2 in mozne  # „babičky Anny (č. 9)“ jde číst obojím způsobem
    else:
        jiste, mozna = 2 not in mozne, bool(mozne - {2})
    return (k, jiste or not bez_pra) if jiste or mozna else None


def jmenuje_okoli(text: str, od: int, do: int, k: int, predci: dict[int, str]) -> bool:
    """Je v okolí slova nebo na začátku textu osoba č. k – číslem, nebo křestním jménem z dat projektu?"""
    za_zavorkou = text.find(")", do)
    okoli = " ".join((text[:min(300, od)], text[max(0, od - 600):od], text[za_zavorkou:za_zavorkou + 200] if za_zavorkou >= 0 else ""))
    krestni = predci.get(k, "").split()[:1]
    return bool(re.search(rf"č\.\s?{k}(?!\d)", okoli)) or any(
        stejne_jmeno(slovo, krestni[0]) for slovo in re.findall(r"\w+", okoli) if krestni and slovo[0].isupper())


def kontrola_textu(text: str, predci: dict[int, str], osoba_1: str = "") -> tuple[list[tuple[int, str]], int, list[int]]:
    """Nesoulady (číslo řádku, popis), počet příbuzenských slov, u kterých bylo podle čeho rozhodnout, a řádky slov s číslem, která jsou
    nejspíš vztahem k někomu jinému než k osobě č. 1. `osoba_1` = výraz z `privlastneni`."""
    k_osobe_1 = re.compile(rf"(?<!\w)(?:{MOJE_TVOJE}{'|' + osoba_1 if osoba_1 else ''})\s+$", re.IGNORECASE)
    text = re.sub(r"[*_]+", "", text)  # tučné písmo a kurzíva Markdownu
    nalezy, overeno, jiny_vztah = [], 0, []

    def nesedi(k: int, gen: int, zena: bool) -> bool:
        return generace(k) != gen or (k > 1 and je_zena(k) != zena)

    for m in SLOVO.finditer(text):
        pra, slovo = m.group(1), m.group(0)
        gen, zena = rozbor_slova(pra, m.group(2))
        pred, za = text[max(0, m.start() - 40):m.start()], text[m.end():m.end() + 120]
        moje = bool(k_osobe_1.search(pred))
        if not moje and (JEJI_JEHO.search(pred) or (osoba_1 and JINE_JMENO.search(pred))):
            continue  # „její prababička“ = vztah k někomu jinému než k osobě č. 1
        if pra and rozbor_slova("", m.group(2))[0] == 1:
            continue  # „praotec rodu“ není stupeň příbuzenství
        radek = text.count("\n", 0, m.start()) + 1
        bez_pra = not pra and not moje
        k, jiste = cislo_u_slova(slovo, bez_pra, pred, za, predci) or (0, False)
        if k:
            # předka od č. 64 nikdo nenazve otcem nebo babičkou osoby č. 1
            if bez_pra and nesedi(k, gen, zena) and (not jiste or je_zena(k) == zena and (
                    k > 63 or jmenuje_okoli(text, m.start(), m.end(), k >> gen, predci))):
                jiny_vztah.append(radek)
                continue
            overeno += 1
            if nesedi(k, gen, zena):
                nalezy.append((radek, f"„{slovo}“ u č. {k}: správně {popis(k, predci or None)}"))
            continue
        jmeno = re.match(r"\s+" + JMENO, za)  # „moje prababička Anna Malá“
        if not moje or not jmeno:
            continue
        kandidati = [c for c in predci_podle_jmena(jmeno.group(1), predci) if c > 1 and je_zena(c) == zena]
        overeno += bool(kandidati)
        if kandidati and all(nesedi(c, gen, zena) for c in kandidati):
            nalezy.append((radek, f"„{slovo} {' '.join(jmeno.group(1).split())}“: správně " + "; ".join(popis(c, predci) for c in kandidati)))
    return nalezy, overeno, jiny_vztah


def nacti_projekt(data: str | None) -> dict | None:
    """Slovník osob `P` z `osoby.py`; None, když uživatel data nezadal přepínačem ani proměnnou."""
    if data is None and not os.environ.get(PROMENNA, "").strip():
        return None
    slozka, _ = slozka_dat(["--data", data] if data is not None else [])
    return {k: o for k, o in nacti_osoby(slozka).items() if k > 0}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("osoba", nargs="?", help="číslo předka nebo část jména")
    ap.add_argument("--text", nargs="+", metavar="SOUBOR", help="textové soubory ke kontrole")
    ap.add_argument("--data", metavar="SLOŽKA", help="složka data/ projektu")
    ap.add_argument("--osoba-1", metavar="JMÉNO", help="křestní jméno osoby č. 1 – kontroluje i „Janova prababička“")
    a = ap.parse_args(argv)
    if bool(a.osoba) == bool(a.text):
        ap.error("zadej číslo předka, část jména, nebo --text <soubory>")
    try:
        osoby = nacti_projekt(a.data)
        predci = None if osoby is None else {k: unicodedata.normalize("NFC", str(o.get("n") or "?")) for k, o in osoby.items()}
        if a.osoba and a.osoba.isdecimal():
            print(popis(int(a.osoba), predci))
            return 0
        if a.osoba:
            if predci is None:
                raise ChybaDat(f"Hledání podle jména potřebuje data projektu: zadej --data <projekt>/data nebo nastav proměnnou {PROMENNA}.")
            shody = [k for k in sorted(predci) if unicodedata.normalize("NFC", a.osoba).lower() in predci[k].lower()]
            if not shody:
                print(f"žádný předek přímé linie se jménem obsahujícím „{a.osoba}“", file=sys.stderr)
            for k in shody:
                print(popis(k, predci))
            return 0 if shody else 1
        osoba_1 = ""
        if a.osoba_1 is not None:
            jmeno, pohlavi = unicodedata.normalize("NFC", a.osoba_1.strip()), ((osoby or {}).get(1) or {}).get("sex")
            osoba_1 = privlastneni(jmeno, pohlavi == "F" if pohlavi in ("M", "F") else jmeno.endswith(("a", "e")))
        texty = [(cesta, unicodedata.normalize("NFC", cti_text(Path(cesta)))) for cesta in a.text]
    except (ChybaDat, ValueError) as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 2
    if predci is None:
        print("bez dat projektu (--data) kontroluju jen slova s číslem předka v závorce, jména ne", file=sys.stderr)
    nalezu, celkem, jinde = 0, 0, []
    for cesta, text in texty:
        nalezy, overeno, jiny_vztah = kontrola_textu(text, predci or {}, osoba_1)
        nalezu, celkem = nalezu + len(nalezy), celkem + overeno
        if jiny_vztah:
            jinde.append(f"{cesta}: řádek {', '.join(map(str, dict.fromkeys(jiny_vztah)))}")
        for radek, popis_nalezu in nalezy:
            print(f"{cesta}:{radek}: {popis_nalezu}")
    if jinde:
        print("nejspíš vztah k někomu jinému než k osobě č. 1 (otec, babička… postavy v textu), projdi očima – " + "; ".join(jinde))
    print(f"kontrola příbuzenských slov: {nalezu} nesouladů z {celkem} ověřených slov, souborů {len(texty)}"
          + ("" if celkem else " – nebylo co ověřit: u žádného příbuzenského slova nestojí číslo předka v závorce ani jméno s přivlastněním"))
    return 1 if nalezu else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

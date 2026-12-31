#!/usr/bin/env python3
"""Kontrola faktů v textu kapitoly proti listu faktů – první, strojová vrstva (po ní čte text kritik).

  python3 kontrola_faktu.py --fakta <list.txt> --text <text.txt> [--slovnik <složka nebo soubor> …] [--json]

Vypíše každé číslo, datum, měsíc, den v týdnu, roční dobu, vlastní jméno, místo a citaci v uvozovkách, které v listu faktů
nejsou, i s větou, kde stojí. Zná skloňování jmen, číslovky slovem („sedmnáctiletý“) a měsíce slovem („3. března 1801“).
Raději planě upozorní, než aby chybu přehlédl. Návratový kód: 0 bez nálezu, 1 nález, 2 chyba vstupu.

List faktů (UTF-8), jeden fakt na řádek; delší fakt smí pokračovat na dalším řádku, řádek „# …“ je poznámka:
  F1 [jisté] Václav Novák se narodil 3. 3. 1801 ve Lhotě č. 12.
  F2 [pravděpodobné] Otec byl nejspíš mlynář.
  NEVÍME: Kdy se oženil.                       (nepovinné)
  POZOR: Rok 1802 v opisu je omyl.             (nepovinné)
  === ZDROJE ===                               (nepovinné; nic pod tímto řádkem se neporovnává)
  F1: matrika narozených, snímek 14
Jistota v hranaté závorce je libovolná, kontrola ji nečte.

Text je holý text kapitoly bez značek sazby; odstavce dělí prázdný řádek.

Slovník (nepovinný) jsou tvoje další české texty (.md, .txt), čím víc, tím méně planých hlášení. Slovo, které v nich stojí
malým písmenem, se na začátku věty nehlásí jako jméno. A tvar jména, který v nich ani v listu není („z Kolíny“ místo
„z Kolína“), se hlásí k ověření. Bez slovníku zná kontrola jen nejběžnější začátky vět a slova, která text sám píše
i malým písmenem.

Co nevidí a musí najít člověk nebo druhý model:
- číslo nebo jméno, které v listu je, ale patří k něčemu jinému, nebo stojí jen za NEVÍME: a POZOR:,
- jméno se stejným kořenem (Jan a Jana, Novák a Nováková),
- příjmení nebo místo na začátku věty, které je i běžným slovem (Kovář, Skála),
- domyšlenou příčinu, pocit a zesílenou jistotu,
- jednotku a slova „jeden, první, druhý, jednou, poprvé“,
- zlomky (polovina, třetina), „dvojice, trojice, desítky“, hovorové „pětka, sedmička“,
- den slovem u měsíce („čtrnáctého března“: zná 14 i březen, ne to, že patří k sobě) a dlouhá čísla slovem, která porovnává
  po částech („osmnáct set padesát“ = 1800 a 50),
- svátky a části dne psané malým písmenem („o velikonocích“, „ráno“).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path

DELICI = re.compile(r"^[\s=#-]*ZDROJE[\s=:-]*$", re.M)
UVOZOVKY = (r"„([^„“”\"]+)[“”\"]", r",,((?:(?!,,|'')[^\"“”])+)(?:[\"“”]|'')", r"“([^“”]+)”", r"»([^«»]+)«", r"«([^«»]+)»",
            r"‚([^‚‘’]+)[‘’]", r"\"([^\"]+)\"")
FAKT= re.compile(r"^F\d+\s*\[[^\]]+\]\s*(\S.*)$")
ODDIL = re.compile(r"^(?:NEVÍME|POZOR):\s*(.*)$")

MESICE = ("led(?:en|na|nu|nem)", "únor(?:a|u|em)?", "březe?n(?:a|u|em)?", "dub(?:en|na|nu|nem)", "květe?n(?:a|u|em)?",
          "červ(?:en|na|nu|nem)", "červen(?:ec|ce|ci|cem)", "srpe?n(?:a|u|em)?", "září", "říje?n(?:a|u|em)?",
          "listopad(?:u|em)?", "prosine?c(?:e|i|em)?")
MESIC = {i: re.compile(rf"^{v}$", re.I) for i, v in enumerate(MESICE, 1)}
CAS = {druh: [re.compile(rf"^(?:{v})$", re.I) for v in vzory] for druh, vzory in {
    "den v týdnu": ("pondělí", "úter(?:ý|ek|ka|ku)", "střed(?:a|y|u|ou)", "čtvrt(?:ek|ka|ku|kem)", "pát(?:ek|ku|kem)",
                    "sobot(?:a|y|u|ě|ou)", "neděl(?:e|i|í)"),
    "roční doba": (r"jar(?:o|a|u|em|ní\w{0,3})|jaře", r"lét(?:o|em|ě)|letní\w{0,3}", r"podzim(?:u|em|ní\w{0,3})?",
                   r"zim(?:a|y|u|ou|ě|ní\w{0,3})"),
}.items()}

JEDNOTKY = {2: "dva|dvě|dvou|dvěma", 3: "tři|tří|třem|třemi|třech|třetí\\w{0,3}", 4: "čtyři|čtyř\\w{0,3}|čtvrt(?:ý|á|é|ou|ého|ém)",
            5: "pět|pěti|pát(?:ý|á|é|ou|ého|ém)", 6: "šest|šesti|šest(?:ý|á|é|ou|ého|ém)", 7: "sedm|sedmi|sedm(?:ý|á|é|ou|ého|ém)",
            8: "osm|osmi|osm(?:ý|á|é|ou|ého|ém)", 9: "devět|devíti|devát(?:ý|á|é|ou|ého|ém)", 10: "deset|deseti|desát(?:ý|á|é|ou|ého|ém)",
            12: "tucet|tuctu",
            1.5: "půldruh\\w{1,3}", 2.5: "půltřet\\w{1,3}", 3.5: "půlčtvrt\\w{1,3}", 4.5: "půlpát\\w{1,3}"}
SOUBOROVE = {2: "dvoj(?:e|í\\w{0,2}|čat\\w{1,3})", 3: "troj(?:e|í\\w{0,2}|čat\\w{1,3})", 4: "čtver[oýáé]", 5: "pater[oýáé]",
             6: "šester[oýáé]", 7: "sedmer[oýáé]", 8: "osmer[oýáé]", 9: "devater[oýáé]", 10: "desater[oýáé]"}  # bez -a: Patera, Sedmera jsou příjmení
NACTE = {11: "jedenáct", 12: "dvanáct", 13: "třináct", 14: "čtrnáct", 15: "patnáct", 16: "šestnáct", 17: "sedmnáct", 18: "osmnáct",
         19: "devatenáct"}
DESITKY = {20: "dvac[eáí]t", 30: "třic[eáí]t", 40: "čtyřic[eáí]t", 50: "padesát", 60: "šedesát", 70: "sedmdesát", 80: "osmdesát",
           90: "devadesát"}
KONEC_CISLOVKY = r"(?:i|ý|á|é|ého|ému|ém|ou|ým|ých|ými|k[ayu]|kou|ce)?"       # dvanácti, dvanáctého, dvanáctka
PREDPONY = {1: "jed(?:en|na|n)", 2: "dva", 3: "tři", 4: "čtyři", 5: "pět", 6: "šest", 7: "sedm", 8: "osm", 9: "devět"}
STA = re.compile(r"^(sto|sta|stě|set|stovk\w+|tisíc\w{0,3})$", re.I)

KONCOVKY = sorted(("", "a", "e", "i", "y", "o", "u", "ou", "em", "om", "ovi", "ove", "ova", "ovo", "ovu", "ovou", "ovy", "ovych", "ovym",
                   "ovymi", "uv", "in", "ina", "iny", "inu", "inou", "ine", "ino", "ach", "am", "ami", "ech", "ich", "um", "ym", "ymi", "ych",
                   "eho", "emu", "ho", "mu", "im", "imi", "iho", "imu", "ovic"), key=len, reverse=True)
SLOVO = re.compile(r"[^\W\d_]+")
PRIVLASTEK = re.compile(r".{3,}(?:ův|ov(?:a|o|y|i|u|ě|é|ou|ým|ých|ými)|in(?:a|o|y|i|u|ě|ou|ým|ých|ými)?)$")   # Janova, Annině
ZKRATKY = {"č", "čp", "čís", "sv", "ing", "mudr", "judr", "dr", "prof", "st", "ml", "roz", "nar", "zem", "tzv", "tj", "např", "mj",
           "zl", "kr", "p", "r", "s", "str", "sl", "c", "k", "u", "okr", "fol", "inv", "kpt", "por", "plk"}
# slova, kterými české věty začínají nejčastěji: na začátku věty nejsou vlastní jméno, i když je list ani slovník nezná
BEZNA = frozenset("""
a aby ač ale ani anebo ano asi až ať během bez blízko brzy buď by byl byla byli bylo byly být celá celé celý co což často či
dal dala dali dále další dcera děti díky do dodnes dohromady dokud dokonce doma domů dva dvě ho hned chtěl chtěla i ihned já
jak jako jakmile je jeden jedna jedno jeho jejich její jen jenom jenže ještě jestli jestliže ji jiné jiný jinak již jsou k kam
kde kdo kdy kdyby když ke kolem kolik konečně která které který kromě krom kvůli lidé má mají málo manžel manželka matka mezi
měl měla měli mělo místo mladší mnozí mnoho možná mohl mohla mohli muž my na nad nakonec narodil narodila narodili naše našel
navíc ne nebo nebyl nebyla nebylo nebyli nedaleko něco nejdřív nejen nejprve nejspíš nejstarší nejmladší někde někdo někdy
některé několik nemá neměl neměla nevíme není než nic nikdo nikdy no noviny nyní o oba obě od odešel odešla odtud on ona oni
opět otec oženil oženili pak po pod podle pokud pokřtěn pokřtěna pokřtili poprvé později poslední potom pozůstalý právě proč
pro proto protože před předtím přece přes přesto při přišel přišla rod rodiče rodina rodinu rok roku roky s sám sama se sestra
si skoro snad sňatek spolu stál stála stálo starší stejně stejný svatba svatbu svědek svědci svůj syn synové ta tady tak
takové taky také tam tato te tedy tehdy ten tenhle tento též těsně těžko ti tím to toho tohle toto totéž tu tuto ty týden u už
uprostřed v ve vedle velmi ves vesnice víc více víme vlastně však všechny všichni všude vůbec vzal vzala vzali vždy vždyť z za
začátkem zápis zápisy zase zatím zatímco zato zda zde ze zemřel zemřela zemřeli zpátky zpět zřejmě zůstal zůstala zůstali
zůstalo že žádný žádná žádné žena ženich žije žil žila žili sto provdala vdala vdova vdovec babička dědeček maminka tatínek
bral brala dne dole nahoře dožil dožila jemu jí jim jmenoval jmenovala koupil koupila mladí oběma patřil patřila patřilo
patřili pravděpodobně pracoval pracovala společně stal stala stalo stejné tentokrát zrovna
""".split())


class ChybaVstupu(ValueError):
    """Soubor chybí, je prázdný nebo nemá tvar listu faktů; zpráva říká, co opravit."""


@dataclass(frozen=True)
class Nalez:
    druh: str        # číslo · datum · měsíc · den v týdnu · roční doba · jméno nebo místo · tvar jména · citace
    co: str
    odstavec: int    # pořadí odstavce v textu od 1
    veta: str


def slozene(s: str) -> str:
    """Písmeno s háčkem jako jeden znak (NFC): macOS a některé programy ukládají písmeno a háček zvlášť."""
    return unicodedata.normalize("NFC", s)


# --- jména -------------------------------------------------------------------------------------------------------
def bez_hacku(s: str) -> str:
    return "".join(z for z in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(z))


def koreny(slovo: str) -> set[str]:
    """Možné kořeny jména bez pádové koncovky; hlásky, které se skloňováním mění (h/z, k/c, g/z, ch/š, ů/o), se slévají."""
    ven = set()
    for w in {bez_hacku(slovo), bez_hacku(slovo.lower().replace("ů", "o"))}:       # Dvůr, Dvora
        for k in KONCOVKY:
            if w.endswith(k):
                koren = w[: len(w) - len(k)] if k else w
                kratke = len(w) <= 4 and len(koren) == 2 and len(k) <= 2           # Eva, Evy, Evou
                if len(koren) >= 3 or koren == w or kratke:
                    ven.add(koren)
        m = re.match(r"^(.{2,})e([^aeiouy])$", w)        # Karel → Karl-, Hradec → Hradc-
        if m:
            ven.add(m.group(1) + m.group(2))
        if w == "vsi":                                   # Nová Ves, v Nové Vsi
            ven.add("ves")
    return {k.replace("ch", "s").translate(str.maketrans("hgk", "zzc")) for k in ven}


# --- čísla a data ------------------------------------------------------------------------------------------------
def cislo_slovem(slovo: str) -> float | None:
    """Hodnota číslovky; slovo, které číslovkou není, a „jeden, první, druhý“ dají None."""
    w = slovo.lower()
    if re.search(r".{3}let\w+$", w):                     # sedmnáctiletý → sedmnácti
        w = re.sub(r"let(?:ý|á|é|ého|ém|ému|ou|ým|í)$", "", w)
    w = re.sub(r"(?<=.{3})kráte?$", "", w)               # dvakrát → dva
    for vzory in (JEDNOTKY, SOUBOROVE):
        for hodnota, vzor in vzory.items():
            if re.fullmatch(vzor, w):
                return hodnota
    for hodnota, vzor in NACTE.items():
        if re.fullmatch(vzor + KONEC_CISLOVKY, w):
            return hodnota
        if w == vzor + "set":                            # dvanáctset
            return hodnota * 100
    for hodnota, vzor in DESITKY.items():
        m = re.fullmatch(rf"(?:(.+)a)?{vzor}{KONEC_CISLOVKY}", w)
        if m and m.group(1) is None:
            return hodnota
        if m:                                            # dvaatřicet
            return next((hodnota + j for j, predpona in PREDPONY.items() if re.fullmatch(predpona, m.group(1))), None)
        m = re.fullmatch(rf"{vzor}(\w+)", w)
        if m:                                            # dvacetpět
            jednotka = 1 if re.fullmatch("jed(?:en|na|no)", m.group(1)) else cislo_slovem(m.group(1))
            return hodnota + jednotka if jednotka in range(1, 10) else None
    return None


def spoj_cislovky(text: str) -> str:
    """„dvacet sedm“ → „27“ a „osmnáct set“ → „1800“, aby se porovnalo celé číslo, ne jeho části."""
    def cislo(m: re.Match) -> str:
        a, b = cislo_slovem(m.group(1)), cislo_slovem(m.group(2)) or (1 if m.group(2).lower().startswith("jed") else None)
        return str(a + b) if a and b and a >= 20 and a % 10 == 0 and b < 10 else m.group(0)
    text = re.sub(rf"(?i)\b({'|'.join(NACTE.values())})[ \u00a0]set\b", lambda m: f"{cislo_slovem(m.group(1)) * 100}", text)
    return re.sub(r"(?i)\b((?:dva|tři|čtyři)c[eá]t\w?|(?:pa|še|sedm|osm|deva)desát\w?)[ \u00a0]([^\W\d_]+)", cislo, text)


def cisla(text: str) -> list[tuple[str, float]]:
    """Čísla číslicemi; „12 345“ (i s pevnou mezerou) a „12.345“ je jedno číslo, „27,5“ také."""
    return [(m.group(0), float(m.group(0).replace(",", ".")) if "," in m.group(0) else int(re.sub(r"\D", "", m.group(0))))
            for m in re.finditer(r"(?<!\d)\d{1,3}(?:[ \u00a0\u202f.]\d{3})+(?!\d)|\d+,\d+|\d+", text)]


def cislo_mesice(slovo: str) -> int | None:
    return next((i for i, v in MESIC.items() if v.match(slovo)), None)


def data_v_textu(text: str) -> list[tuple[str, int | None, int, int | None]]:
    """Data (doslova, den, měsíc, rok): „3. 3. 1801“, „3/3 1801“, „3. března 1801“, „v březnu 1801“."""
    ven, obsazeno = [], []
    for m in re.finditer(r"\b(\d{1,2})(?:\.\s*|/)(\d{1,2})(?:\.|\b)(?:\s*(\d{4})\b)?", text):
        den, mesic = int(m.group(1)), int(m.group(2))
        if 1 <= den <= 31 and 1 <= mesic <= 12 and ("." in m.group(0)[len(m.group(1)):] or "/" in m.group(0)):
            ven.append((m.group(0).strip(), den, mesic, int(m.group(3)) if m.group(3) else None))
            obsazeno.append(m.span())
    for m in re.finditer(r"(?:\b(\d{1,2})\.\s*)?([^\W\d_]+)(?:\s+(?:roku\s+)?(\d{4})\b)?", text):
        mesic = cislo_mesice(m.group(2))
        if mesic and not any(a <= m.start() < b for a, b in obsazeno):
            ven.append((m.group(0).strip(), int(m.group(1)) if m.group(1) else None, mesic, int(m.group(3)) if m.group(3) else None))
    return ven


# --- věty a citace -----------------------------------------------------------------------------------------------
def vety(odstavec: str) -> list[str]:
    """Rozdělí odstavec na věty; tečka za číslem dne a za zkratkou větu nekončí."""
    ven, start = [], 0
    for m in re.finditer(r"[.!?…][“”\"»«‘’)\]\d]*\s+(?=(?:,,|[„\"»«‚“(])?[^\W\d_a-záčďéěíňóřšťúůýž])", odstavec):
        pred = re.search(r"([^\W_]+)$", odstavec[start: m.start()])
        if pred and pred.group(1).lower() in ZKRATKY:
            continue
        ven.append(odstavec[start: m.end()].strip())
        start = m.end()
    ven.append(odstavec[start:].strip())
    return [v for v in ven if v]


def odstavce_textu(text: str) -> list[str]:
    """Odstavce dělí prázdný řádek, zalomení uvnitř odstavce je mezera; nadpis „# …“ stojí sám. Značky poznámek [1] a [^a] pryč."""
    text = re.sub(r"\[(?:\d+|\^[^\]\s]+)\]", "", text)
    text = re.sub(r"(?m)^(#+ .*)$", r"\n\1\n", text)
    return [" ".join(o.split("\n")).strip() for o in re.split(r"\n\s*\n", text) if o.strip()]


def citace_v_textu(text: str) -> tuple[list[str], str]:
    """Citace ve všech běžných uvozovkách a znak uvozovky, která zbyla bez páru (prázdný = všechny mají pár)."""
    ven = []

    def vyjmi(m: re.Match) -> str:
        ven.append(m.group(1))
        return " "
    for vzor in UVOZOVKY:
        text = re.sub(vzor, vyjmi, text)
    zbyla = re.search(r",,|[„“”»«‚\"]", text)
    return ven, zbyla.group(0) if zbyla else ""


def srovnej_citaci(s: str) -> str:
    """Citace bez velkých písmen, interpunkce a uvozovek, s mezerou na obou koncích (porovnávají se celá slova)."""
    return " " + " ".join(re.findall(r"\w+", s.lower())) + " "


# --- vstup -------------------------------------------------------------------------------------------------------
def nacti_list(text: str) -> list[str]:
    """List faktů → věty faktů a oddílů NEVÍME a POZOR bez označení a jistoty; řádky zdrojů se vynechají."""
    ven, faktu = [], 0
    for cislo, radek in enumerate(DELICI.split(slozene(text))[0].splitlines(), 1):
        s = radek.strip()
        if not s or s.startswith("#"):
            continue
        fakt, oddil = FAKT.match(s), ODDIL.match(s)
        if fakt or oddil:
            ven.append((fakt or oddil).group(1))
            faktu += bool(fakt)
        elif re.match(r"F\d+\b", s):
            raise ChybaVstupu(f"list faktů, řádek {cislo}: „{s[:60]}“ nemá tvar „F1 [jistota] věta“")
        elif ven:
            ven[-1] += " " + s
        else:
            raise ChybaVstupu(f"list faktů, řádek {cislo}: list má začínat faktem ve tvaru „F1 [jistota] věta“, ne „{s[:60]}“")
    if not faktu:
        raise ChybaVstupu("list faktů neobsahuje žádný fakt ve tvaru „F1 [jistota] věta“")
    return [re.sub(r"\bF\d+\b", " ", v) for v in ven]    # odkaz „viz F2“ není číslo 2


def nacti_soubor(cesta: Path) -> str:
    if not cesta.is_file():
        raise ChybaVstupu(f"soubor neexistuje: {cesta}")
    try:
        text = cesta.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ChybaVstupu(f"soubor není v kódování UTF-8, ulož ho znovu jako UTF-8: {cesta}")
    if not text.strip():
        raise ChybaVstupu(f"soubor je prázdný: {cesta}")
    return text


def nacti_slovnik(cesty: list[Path], vynechat: tuple = ()) -> set[str]:
    """Slova ze souborů a ze složek (.md, .txt, i podsložky); kontrolovaný text a list faktů se do slovníku neberou."""
    vynechat = {Path(v).resolve() for v in vynechat}
    slova: set[str] = set()
    for cesta in cesty:
        soubory = sorted(p for p in cesta.rglob("*") if p.suffix.lower() in (".md", ".txt") and p.is_file()) if cesta.is_dir() else [cesta]
        soubory = [p for p in soubory if p.resolve() not in vynechat]
        if not soubory:
            raise ChybaVstupu(f"slovník {cesta} neobsahuje žádný soubor .md ani .txt (kontrolovaný text a list faktů se nepočítají)")
        for soubor in soubory:       # ze složky se bere, co jde přečíst; soubor zadaný jménem musí být v pořádku
            text = nacti_soubor(soubor) if soubor == cesta else soubor.read_text(encoding="utf-8-sig", errors="replace")
            slova.update(SLOVO.findall(slozene(text)))
    return slova


# --- kontrola ----------------------------------------------------------------------------------------------------
def kontrola(text: str, fakta: list[str], slovnik: set[str] = frozenset()) -> list[Nalez]:
    """Porovná text s fakty z nacti_list(); vrací nálezy v pořadí textu."""
    text = slozene(text)
    slova_faktu = [s for f in fakta for s in SLOVO.findall(f)]
    male_faktu = {s.lower() for s in slova_faktu}
    bezna = BEZNA | male_faktu | {s for s in slovnik if s.islower()} | {s for s in SLOVO.findall(text) if s.islower()}
    tvary = {s for s in slovnik if s[0].isupper()}
    tvary = tvary | set(slova_faktu) if tvary else set()
    spojene = [spoj_cislovky(f) for f in fakta]
    znama_cisla = {h for f in spojene for _, h in cisla(f)} | {cislo_slovem(s) for f in spojene for s in SLOVO.findall(f)}
    znama_data = {(d, m, r) for f in fakta for _, d, m, r in data_v_textu(f)}
    zname_mesice = {(m, r) for _, m, r in znama_data} | {(m, None) for _, m, _ in znama_data}
    zname_dny = {(d, m) for d, m, _ in znama_data if d}
    zname_koreny = {k for s in slova_faktu if s[0].isupper() for k in koreny(s)}
    zname_citace = [srovnej_citaci(f) for f in fakta]
    ven: list[Nalez] = []

    for poradi, odstavec in enumerate(odstavce_textu(text), 1):
        vety_odstavce = vety(odstavec)
        citovano, bez_paru = citace_v_textu(odstavec)
        for citace in citovano:
            hledana = srovnej_citaci(citace)
            if hledana.strip() and not any(hledana in f for f in zname_citace):
                veta = next((v for v in vety_odstavce if citace[:20] in v), odstavec[:160])
                ven.append(Nalez("citace", citace, poradi, veta))
        if bez_paru:
            veta = next((v for v in vety_odstavce if bez_paru in v and citace_v_textu(v)[1]), odstavec[:160])
            ven.append(Nalez("citace", "uvozovky nemají pár, citaci nejde porovnat", poradi, veta))
        for puvodni in vety_odstavce:
            veta = zbytek = spoj_cislovky(puvodni)
            for doslova, den, mesic, rok in data_v_textu(veta):
                if den and rok:
                    zname = (den, mesic, rok) in znama_data
                elif den:
                    zname = (den, mesic) in zname_dny
                else:
                    zname = (mesic, rok) in zname_mesice
                if not zname:
                    ven.append(Nalez("datum" if den else "měsíc", doslova, poradi, puvodni))
                zbytek = zbytek.replace(doslova, " ", 1)
            ven += [Nalez("číslo", doslova, poradi, puvodni) for doslova, hodnota in cisla(zbytek) if hodnota not in znama_cisla]
            for i, m in enumerate(SLOVO.finditer(veta)):
                slovo = m.group(0)
                hodnota = cislo_slovem(slovo)
                if hodnota is not None and hodnota not in znama_cisla or STA.match(slovo) and slovo.lower() not in male_faktu:
                    ven.append(Nalez("číslo", slovo, poradi, puvodni))
                casove = [(druh, v) for druh, vzory in CAS.items() for v in vzory if v.match(slovo)]
                ven += [Nalez(druh, slovo, poradi, puvodni) for druh, v in casove if not any(v.match(s) for s in male_faktu)]
                if not slovo[0].isupper() or casove or cislo_mesice(slovo) or hodnota is not None:
                    continue
                zacatek = i == 0 or veta[: m.start()].rstrip().endswith(("„", "“", "»", "«", "‚", ",,", '"', ":", "?", "!", "…"))
                if zacatek and slovo.lower() in bezna:
                    continue                             # běžné slovo na začátku věty
                if not koreny(slovo) & zname_koreny:
                    ven.append(Nalez("jméno nebo místo", slovo, poradi, puvodni))
                elif tvary and slovo not in tvary and not PRIVLASTEK.match(slovo):
                    ven.append(Nalez("tvar jména", slovo, poradi, puvodni))
    return list(dict.fromkeys(ven))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0],
                                epilog="Návratový kód: 0 bez nálezu, 1 nález, 2 chyba vstupu. Tvar listu a meze kontroly jsou v hlavičce skriptu.")
    p.add_argument("--fakta", required=True, type=Path, help="list faktů: řádky „F1 [jistota] věta“")
    p.add_argument("--text", required=True, type=Path, help="holý text kapitoly")
    p.add_argument("--slovnik", nargs="+", action="extend", default=[], type=Path, metavar="CESTA",
                   help="složky nebo soubory s dalšími českými texty (.md, .txt); méně planých hlášení")
    p.add_argument("--json", action="store_true", help="nálezy jako JSON")
    a = p.parse_args(argv)
    try:
        fakta = nacti_list(nacti_soubor(a.fakta))
        text = nacti_soubor(a.text)
        for cesta in a.slovnik:
            if not cesta.exists():
                raise ChybaVstupu(f"slovník neexistuje: {cesta}")
        slovnik = nacti_slovnik(a.slovnik, (a.fakta, a.text))
    except ChybaVstupu as e:
        print(f"CHYBA: {e}", file=sys.stderr)
        return 2
    nalezy = kontrola(text, fakta, slovnik)
    if a.json:
        print(json.dumps([asdict(n) for n in nalezy], ensure_ascii=False, indent=1))
        return 1 if nalezy else 0
    for n in nalezy:
        print(f"odstavec {n.odstavec} · {n.druh} · „{n.co}“ · {n.veta}")
    if nalezy:
        print(f"Míst k ověření: {len(nalezy)}")
        if not a.slovnik and any(n.druh == "jméno nebo místo" for n in nalezy):
            print("Hlásí se i běžná slova na začátku vět? Přidej --slovnik se složkou svých dalších textů.")
    else:
        print("Nenašel jsem nic navíc proti listu faktů. Jestli údaje k sobě patří, ověří čtenář.")
    return 1 if nalezy else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Převod rukopisu knihy rodu (Markdown se značkami) na Typst pro sablona.typ.

Kniha se skládá stranu po straně jako ukázka podoby: každá strana je blok pevné výšky a rukopis říká, co na ní stojí.
Strana začíná nadpisem kapitoly `# Název`, začátkem části `::: cast Název` nebo předělem `---` (další strana téže
kapitoly). Svislé mezery mezi bloky se počítají jako okraje v CSS ukázky: sousední okraje se slévají, větší vyhrává.

Hlavička kapitoly (hned pod `# Název`, nejdřív nepovinný podtitul `*…*`):
  rod: rod-2                  barva rodu z BARVY_RODU v sablona.typ (bez řádku neutral)
  zahlavi: Vlevo | Vpravo      živé záhlaví strany; ikona: cesta.svg [4.2mm] = ikona před levou částí
  strana: 61                  číslo strany (bez řádku o jedna víc než předchozí); sudá strana = vnitřní okraj vpravo
  okraje: suda | licha        okraje sudé nebo liché strany bez ohledu na číslo (jen první strana kapitoly)
  okraj: ne                   bez postranního sloupce (celá šíře 170 mm); okraj-nahore: 26mm = odsazení postranního sloupce
  iniciala: ne                první odstavec bez iniciály
  obdobi: 1848–1914           nesází se, čte ho kontrola znaků
Bloky: odstavec; `## Oddíl`; `![popisek](cesta){atributy}`; `::: druh …` … `:::` (seznam DRUHY); `[^a]: text` poznámka
(značka poznámky je její jméno: `[^a]` → a). Atributy `{nahore=4mm dole=4mm}` za `## Oddíl`, za obrázkem a za řádkem `::: druh`
mění okraj bloku. Na postranní sloupec jdou glosa, vypravi, ramecek-okraj a strom-okraj, vedle úseku, u kterého v rukopisu
stojí; obrázek, mapa, letopis a fotky se `sirka=170mm` jdou přes celou šíři, ostatní do hlavního sloupce. Obrázek
`{strana=zbytek}` vyplní zbytek strany (s `vyrez=50` se ořízne), `{strana=nalezato}` se otočí o čtvrt kruhu. Řádkové
značky: `**tučně**` (v odstavci s iniciálou kapitálky), `*kurzíva*` (nezavřená hvězdička před číslicí, `*1801`, je značka narození),
`[^a]` odkaz na poznámku, `^a^` horní index, `{{1}}` číslo špendlíku, `{{ikona cesta.svg [4.2mm]}}`, `\\` na konci řádku.
`<!-- … -->` je kotva (nesází se); oddíl `## Pro řídící session` a vše za ním se nesází.
Chyba rukopisu (neznámá značka, neuzavřený blok, poznámka bez definice …) převod zastaví s číslem řádku.

Použití: python3 md_na_typst.py <rukopis.md> <výstup.typ> [--sablona <sablona.typ>]
"""

import argparse
import re
import sys
from pathlib import Path

NBSP = " "
PREDLOZKA = re.compile(r"(?<![\w.])([vkszouaiVKSZOUAI]) ")
CISLO_DOMU = re.compile(r"(?<![\w])(č\.|c\.) (?=[\w])")
MESICE = "ledna|února|března|dubna|května|června|července|srpna|září|října|listopadu|prosince"
DEN = re.compile(rf"(?<![\d.])(\d{{1,2}}\.) (?=(?:{MESICE})\b)")

KLICE_HLAVICKY = ("rod", "obdobi", "zahlavi", "ikona", "strana", "okraje", "okraj", "okraj-nahore", "iniciala")
RE_KLIC = re.compile(r"^(" + "|".join(re.escape(k) for k in KLICE_HLAVICKY) + r"):\s*(.*?)\s*$")
RE_BLOK = re.compile(r"^:::\s*([a-z-]+)\s*(.*?)\s*$")
RE_ATRIBUTY = re.compile(r"\s*\{([^{}]*)\}\s*$")
RE_OBRAZEK = re.compile(r"^!\[(.*)\]\(([^)\s]+)\)(?:\{([^{}]*)\})?\s*$")
RE_POZNAMKA = re.compile(r"^\[\^([^\]]+)\]:\s*(.+)$")
RE_DELKA = re.compile(r"^\d+(\.\d+)?mm$")
RE_PODTITUL = re.compile(r"^\*[^*].*\*$")

JEDNORADKOVE = {"vineta", "znak"}
DRUHY = {"cast", "citat", "glosa", "vypravi", "ramecek", "ramecek-okraj", "rodinny-list", "osa", "cesta", "strom",
         "strom-okraj", "legenda", "barvy", "galerie", "poznamka", "tabulka", "mapa", "dvojice", "letopis",
         "fotky"} | JEDNORADKOVE
S_TEXTEM = {"cast", "glosa", "ramecek", "ramecek-okraj", "mapa"} | JEDNORADKOVE   # za názvem bloku stojí nadpis nebo soubor
NA_OKRAJ = {"glosa", "vypravi", "ramecek-okraj", "strom-okraj"}
ATRIBUTY_OBRAZKU = {"sirka", "vyska", "vyrez", "nahore", "dole", "strana"}


class ChybaRukopisu(ValueError):
    """Rukopis nejde převést; zpráva začíná „Řádek N:“, když je jasné kde."""


def nacti_text(cesta) -> str:
    """Obsah souboru v UTF-8 (i se značkou BOM na začátku); chybějící soubor nebo jiné kódování je chyba s radou."""
    try:
        return Path(cesta).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise ChybaRukopisu(f"soubor neexistuje: {cesta}") from None
    except UnicodeDecodeError:
        raise ChybaRukopisu(f"soubor není v kódování UTF-8, ulož ho znovu jako UTF-8: {cesta}") from None
    except OSError as e:
        raise ChybaRukopisu(f"soubor nejde otevřít: {cesta} ({e.strerror})") from None


# --- šablona ---------------------------------------------------------------------------------------------------
def barvy_rodu(sablona: str) -> dict:
    """Jména a barvy rodů ze slovníku BARVY_RODU v sablona.typ (pořadí jako v souboru)."""
    m = re.search(r"#let BARVY_RODU = \((.*?)\n\)", sablona, re.S)
    if not m:
        raise ChybaRukopisu("V sablona.typ chybí slovník BARVY_RODU.")
    return dict(re.findall(r'"([^"]+)":\s*rgb\("(#[0-9a-fA-F]{6})"\)', m.group(1)))


def barva(sablona: str, nazev: str) -> str:
    """Barva konstanty šablony (#let NAZEV = … rgb("#…")); u podmíněné hodnoty poslední rgb na řádku."""
    m = re.search(rf"^#let {re.escape(nazev)} = (.*)$", sablona, re.M)
    hodnoty = re.findall(r'rgb\("(#[0-9a-fA-F]{6})"\)', m.group(1)) if m else []
    if not hodnoty:
        raise ChybaRukopisu(f"V sablona.typ chybí barva {nazev}.")
    return hodnoty[-1]


def formaty(sablona: str) -> dict:
    """Formáty strany ze slovníku FORMATY v sablona.typ: jméno → (šířka ořezu, výška ořezu, spadávka) v mm."""
    m = re.search(r"#let FORMATY = \((.*?)\n\)", sablona, re.S)
    if not m:
        raise ChybaRukopisu("V sablona.typ chybí slovník FORMATY: šablona je ze starší verze (do 1.4.0) než skripty – přenes i novou "
                            "sablona.typ a vlastní barvy rodů do ní zapiš znovu.")
    radky = re.findall(r'"([^"]+)":\s*\(sirka: ([\d.]+)mm, vyska: ([\d.]+)mm, spadavka: ([\d.]+)mm\)', m.group(1))
    if len(radky) != m.group(1).count("sirka:"):
        raise ChybaRukopisu("Slovník FORMATY v sablona.typ má mít na řádku „\"jméno\": (sirka: 210mm, vyska: 297mm, "
                            "spadavka: 0mm),“ – rozměry piš v milimetrech a v tomhle pořadí.")
    return {jmeno: tuple(float(x) for x in rozmery) for jmeno, *rozmery in radky}


# --- text --------------------------------------------------------------------------------------------------------
def nbsp(text: str) -> str:
    """Nezlomitelná mezera za jednopísmennou předložkou a spojkou, za „č.“ a mezi dnem a měsícem."""
    text = CISLO_DOMU.sub(lambda m: m.group(1) + NBSP, text)
    text = DEN.sub(lambda m: m.group(1) + NBSP, text)
    return PREDLOZKA.sub(lambda m: m.group(1) + NBSP, text)


def q(t: str) -> str:
    return '"' + t.replace("\\", "\\\\").replace('"', '\\"').replace(NBSP, "\\u{a0}") + '"'


def cesta_obr(c: str) -> str:
    """Cesta obrázku od složky sazby → cesta od kořene projektu Typstu (--root = složka sazby)."""
    return q("/" + c.lstrip("/"))


def mm(hodnota: str, radek: int, co: str) -> float:
    if not RE_DELKA.match(hodnota):
        raise ChybaRukopisu(f"Řádek {radek}: {co} „{hodnota}“ – čekám délku v milimetrech, např. 4mm.")
    return float(hodnota[:-2])


def atributy(text: str, radek: int, povolene: set) -> dict:
    """„sirka=170mm dole=3mm“ → slovník; neznámý atribut je chyba."""
    vysledek = {}
    for kus in text.split():
        k, _, v = kus.partition("=")
        if k not in povolene or not v:
            raise ChybaRukopisu(f"Řádek {radek}: atribut „{kus}“ neznám – povolené jsou {', '.join(sorted(povolene))} "
                                f"ve tvaru jmeno=hodnota (např. sirka=170mm, vyska=60mm, vyrez=56, nahore=3mm).")
        vysledek[k] = v
    return vysledek


def odtrhni_atributy(text: str, radek: int, povolene: set) -> tuple:
    m = RE_ATRIBUTY.search(text)
    if not m:
        return text, {}
    return text[:m.start()], atributy(m.group(1), radek, povolene)


# --- řádkový obsah: běhy (druh, hodnota, obaly) -------------------------------------------------------------------
# druh "t" text, "k" hotový kód Typstu, "br" zalomení řádku; obaly = jména funkcí šablony (kurziva_, kap_ …)
# Hvězdička před číslicí na začátku, po mezeře a po závorce je značka narození (*1801): kurzívu nezačíná ani nekončí.
# Výjimka: zavírá-li ji nejbližší další hvězdička hned za slovem (*1848*, *3. března 1801*), je to kurzíva.
NAROZENI = r"(?<![^\s(\[])\*(?=\d)"
ZAVRENA = r"(?=\*[^*]*[^*\s(\[]\*(?![\d*]))"
RE_RADKOVE = re.compile(r"\*\*(?P<b>.+?)\*\*|(?:(?!" + NAROZENI + r")|" + ZAVRENA + r")\*(?P<i>[^*\s](?:(?:[^*]|" + NAROZENI + r")*[^*\s(\[])?)\*"
                        r"|\[\^(?P<fn>[^\]]+)\]|\^(?P<sup>[a-z0-9]+)\^"
                        r"|\{\{ikona (?P<ik>[^}\s]+)(?:\s+(?P<ikv>[\d.]+mm))?\}\}|\{\{(?P<pin>\d+)\}\}|(?P<br>\\\n)")
TUCNE = {"glosa": "gb", "popisek": "fb", "osa": "rodb", "cs": "kurziva", "iniciala": "kap"}


class Kontext:
    """Poznámky kapitoly a odkazy na ně na právě sázené straně."""

    def __init__(self):
        self.definice = {}
        self.na_strane = []
        self.pouzite = set()

    def odkaz(self, jmeno: str, radek: int) -> str:
        if jmeno not in self.definice:
            raise ChybaRukopisu(f"Řádek {radek}: odkaz [^{jmeno}] nemá v kapitole definici „[^{jmeno}]: text“.")
        if jmeno not in self.na_strane:
            self.na_strane.append(jmeno)
        self.pouzite.add(jmeno)
        return jmeno


def behy(s: str, kde: str, ctx: Kontext, radek: int, obaly: tuple = ()) -> list:
    ven, pos = [], 0
    for m in RE_RADKOVE.finditer(s):
        if m.start() > pos:
            ven.append(("t", nbsp(s[pos:m.start()]), obaly))
        if m["b"] is not None:
            ven += behy(m["b"], kde, ctx, radek, obaly + (TUCNE.get(kde, "tucne"),))
        elif m["i"] is not None:
            ven += behy(m["i"], kde, ctx, radek, obaly + ("kurziva",))
        elif m["fn"] is not None:
            ven.append(("k", f"sup_(rod, {q(ctx.odkaz(m['fn'], radek))})", obaly))
        elif m["sup"] is not None:
            ven.append(("k", f"sup_(rod, {q(m['sup'])})", obaly))
        elif m["ik"] is not None:
            vel = float((m["ikv"] or "3.6mm")[:-2])
            ven.append(("k", f"box(baseline: {vel * 0.19:.2f}mm, ikona({cesta_obr(m['ik'])}, rod, height: {vel}mm))", obaly))
        elif m["pin"] is not None:
            ven.append(("k", f"jcko(rod, {q(m['pin'])})", obaly))
        else:
            ven.append(("br", "", obaly))
        pos = m.end()
    if pos < len(s):
        ven.append(("t", nbsp(s[pos:]), obaly))
    return ven


def srovnej(b: list) -> list:
    """Sloučí bílé znaky jako prohlížeč: běhy mezer na jednu, pryč na začátku, na konci a za zalomením."""
    ven, mezera = [], True
    for druh, h, ob in b:
        if druh != "t":
            ven.append((druh, h, ob))
            mezera = druh == "br"
            continue
        h = re.sub(r"[ \t\r\n]+", " ", h)
        if mezera:
            h = h.lstrip(" ")
        if not h:
            continue
        mezera = h.endswith(" ")
        ven.append((druh, h, ob))
    while ven and ven[-1][0] == "t" and ven[-1][1].strip(" ") == "":
        ven.pop()
    if ven and ven[-1][0] == "t":
        ven[-1] = ("t", ven[-1][1].rstrip(" "), ven[-1][2])
    return ven


def beh_kod(druh: str, h: str, ob: tuple) -> str:
    k = q(h) if druh == "t" else ("linebreak()" if druh == "br" else h)
    for o in reversed(ob):
        k = f"{o}_(rod, {k})"
    return k


def kod_behu(b: list) -> str:
    kusy = [beh_kod(*x) for x in srovnej(b)]
    if not kusy:
        return '""'
    return kusy[0] if len(kusy) == 1 else "(" + " + ".join(kusy) + ")"


def slova(b: list) -> list:
    """Běhy → slova (v obyčejných mezerách); každé slovo je kód Typstu."""
    ven, tady = [], []
    for druh, h, ob in srovnej(b):
        if druh != "t":
            tady.append((druh, h, ob))
            continue
        for i, c in enumerate(h.split(" ")):
            if i > 0:
                if tady:
                    ven.append(tady)
                tady = []
            if c:
                tady.append(("t", c, ob))
    if tady:
        ven.append(tady)
    return [beh_kod(*sl[0]) if len(sl) == 1 else "(" + " + ".join(beh_kod(*x) for x in sl) + ")" for sl in ven]


# --- rozklad rukopisu na položky ----------------------------------------------------------------------------------
def polozky(md: str) -> list:
    """Rukopis → [(druh, data, číslo řádku)] v pořadí; komentáře a oddíl pro řídící session pryč."""
    md = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), md, flags=re.S)
    radky = md.split("\n")
    for i, r in enumerate(radky):
        if r.strip() == "## Pro řídící session":
            radky = radky[:i]
            break
    ven, i, hlavicka = [], 0, False
    while i < len(radky):
        r, n = radky[i].rstrip(), i + 1
        s = r.strip()
        if not s:
            i += 1
            continue
        if s.startswith("# "):
            ven.append(("kapitola", s[2:].strip(), n))
            hlavicka = True
            i += 1
            continue
        if hlavicka and RE_PODTITUL.match(s) and not any(d == "podtitul" for d, _, _ in ven[-1:]) \
                and ven[-1][0] == "kapitola":
            ven.append(("podtitul", s[1:-1], n))
            i += 1
            continue
        if hlavicka and RE_KLIC.match(s):
            ven.append(("klic", RE_KLIC.match(s).groups(), n))
            i += 1
            continue
        hlavicka = False
        if s == "---":
            ven.append(("zlom", None, n))
            i += 1
        elif s.startswith("## "):
            text, attr = odtrhni_atributy(s[3:].strip(), n, {"nahore", "dole"})
            ven.append(("nadpis", (text, attr), n))
            i += 1
        elif s.startswith("!["):      # odstavec níž na „![“ a „[^“ končí: co nemá správný tvar, musí skončit chybou tady
            ven.append(("obrazek", obrazek(s, n), n))
            i += 1
        elif s.startswith("[^"):
            m = RE_POZNAMKA.match(s)
            if not m:
                raise ChybaRukopisu(f"Řádek {n}: poznámka „{s}“ nejde přečíst – čekám „[^a]: text“. Odkaz na poznámku "
                                    f"v odstavci nesmí stát na začátku řádku, připoj ho na konec předchozího.")
            ven.append(("poznamka", m.groups(), n))
            i += 1
        elif s.startswith(":::"):
            m = RE_BLOK.match(s)
            if not m or m.group(1) not in DRUHY:
                raise ChybaRukopisu(f"Řádek {n}: neznámá značka „{s}“ – povolené: {', '.join('::: ' + d for d in sorted(DRUHY))}.")
            druh = m.group(1)
            arg, attr = odtrhni_atributy(m.group(2), n, {"nahore", "dole", "sirka"})
            if arg and druh not in S_TEXTEM:
                raise ChybaRukopisu(f"Řádek {n}: blok „::: {druh}“ nadpis nemá, text „{arg}“ by se nevytiskl – dej ho nad blok "
                                    f"jako „## {arg}“.")
            if druh == "cast":
                hlavicka = False
            obsah = []
            if druh not in JEDNORADKOVE:
                j = i + 1
                while j < len(radky) and radky[j].strip() != ":::":
                    obsah.append((j + 1, radky[j].rstrip()))
                    j += 1
                if j >= len(radky):
                    raise ChybaRukopisu(f"Řádek {n}: blok „::: {druh}“ není uzavřený řádkem „:::“.")
                i = j + 1
            else:
                i += 1
            ven.append(("blok", (druh, arg, attr, obsah), n))
        else:
            kusy = []
            while i < len(radky) and radky[i].strip() and not radky[i].strip().startswith((":::", "## ", "# ", "![", "[^")) \
                    and radky[i].strip() != "---":
                if RE_KLIC.match(radky[i].strip()):
                    raise ChybaRukopisu(f"Řádek {i + 1}: „{radky[i].strip()}“ patří hned pod název kapitoly (pod podtitul), "
                                        f"ne do textu.")
                kusy.append(radky[i].strip())
                i += 1
            ven.append(("odstavec", "\n".join(kusy), n))
    return ven


def obrazek(s: str, n: int) -> dict:
    m = RE_OBRAZEK.match(s)
    if not m:
        raise ChybaRukopisu(f"Řádek {n}: obrázek „{s}“ nejde přečíst – čekám ![popisek](cesta){{atributy}} na vlastním řádku; "
                            f"cesta je bez mezer a kulatých závorek (soubor přejmenuj).")
    popisek, cesta, attr = m.groups()
    a = atributy(attr or "", n, ATRIBUTY_OBRAZKU)
    if "sirka" in a and a["sirka"] not in ("170mm", "120mm"):
        raise ChybaRukopisu(f"Řádek {n}: sirka={a['sirka']} – obrázek je buď přes celou šíři (sirka=170mm), nebo v hlavním "
                            f"sloupci (sirka=120mm nebo bez atributu).")
    for k in ("vyska", "nahore", "dole"):
        if k in a:
            mm(a[k], n, k)
    if "vyrez" in a and not re.fullmatch(r"\d{1,2}|100", a["vyrez"]):
        raise ChybaRukopisu(f"Řádek {n}: vyrez={a['vyrez']} – čekám polohu výřezu v procentech výšky snímku 0–100.")
    if "strana" in a:
        if a["strana"] not in ("zbytek", "nalezato"):
            raise ChybaRukopisu(f"Řádek {n}: strana={a['strana']} – čekám zbytek (obraz vyplní zbytek strany) nebo "
                                f"nalezato (ležatý obraz otočený na výšku strany).")
        if "vyska" in a or a.get("sirka") == "120mm":
            raise ChybaRukopisu(f"Řádek {n}: obraz se strana={a['strana']} jde přes celou šíři a výšku si bere sám; "
                                f"atributy vyska a sirka=120mm k němu nepatří.")
        if a["strana"] == "nalezato" and "vyrez" in a:
            raise ChybaRukopisu(f"Řádek {n}: obraz naležato se neořezává (vyrez k němu nepatří).")
    if "vyrez" in a and "vyska" not in a and "strana" not in a:
        raise ChybaRukopisu(f"Řádek {n}: vyrez potřebuje i vyska (obrázek oříznutý na pevnou výšku).")
    return {"popisek": popisek, "cesta": cesta, "attr": a, "radek": n}


# --- bloky ------------------------------------------------------------------------------------------------------
def okraje(attr: dict, vychozi: tuple, n: int) -> tuple:
    nah = mm(attr["nahore"], n, "nahore") if "nahore" in attr else vychozi[0]
    dol = mm(attr["dole"], n, "dole") if "dole" in attr else vychozi[1]
    return nah, dol


def radky_klicu(obsah: list, klice: tuple, druh: str, n: int) -> list:
    """Řádky bloku „klíč: hodnota“ → [(klíč, hodnota, řádek)]; jiný řádek je chyba."""
    ven = []
    for r, t in obsah:
        if not t.strip():
            continue
        m = re.match(r"^([a-z-]+):\s*(.*)$", t.strip())
        if not m or m.group(1) not in klice:
            raise ChybaRukopisu(f"Řádek {r}: v bloku „::: {druh}“ čekám řádky {', '.join(k + ':' for k in klice)}, ne „{t.strip()}“.")
        ven.append((m.group(1), m.group(2), r))
    return ven


def jeden(hodnoty: list, klic: str, druh: str, n: int, povinny: bool = True):
    h = [x for x in hodnoty if x[0] == klic]
    if len(h) > 1:
        raise ChybaRukopisu(f"Řádek {h[1][2]}: v bloku „::: {druh}“ smí být řádek „{klic}:“ jen jednou.")
    if not h and povinny:
        raise ChybaRukopisu(f"Řádek {n}: v bloku „::: {druh}“ chybí řádek „{klic}:“.")
    return h[0] if h else None


def pole(t: str, r: int, kolik: tuple, co: str) -> list:
    casti = [c.strip() for c in t.split("|")]
    if len(casti) not in kolik:
        raise ChybaRukopisu(f"Řádek {r}: {co} – čekám {' nebo '.join(map(str, kolik))} části oddělené „|“, ne „{t.strip()}“.")
    return casti


class Sazec:
    """Převede položky jedné strany na kód Typstu."""

    def __init__(self, rody: dict):
        self.rody = rody
        self.ctx = Kontext()

    def r(self, text: str, kde: str, n: int) -> str:
        return kod_behu(behy(text, kde, self.ctx, n))

    # -- obrázky
    def figura(self, o: dict, sirka_sloupce: bool = True) -> str:
        a, c = o["attr"], cesta_obr(o["cesta"])
        popisek = self.r(o["popisek"], "popisek", o["radek"]) if o["popisek"].strip() else "none"
        if a.get("strana") == "nalezato":
            return f"obraz_nalezato({c}, {popisek})"
        if a.get("strana") == "zbytek":
            vy = f', vyrez_y: {int(a["vyrez"]) / 100}' if "vyrez" in a else ""
            return f"obraz_zbytek({c}, {popisek}{vy})"
        if "vyska" in a and "vyrez" in a:
            telo = f'vyrez({c}, {a["vyska"]}, 0.5, {int(a["vyrez"]) / 100})'
        elif "vyska" in a and "sirka" in a:
            telo = f'vyrez({c}, {a["vyska"]}, 0.5, 0.5)'
        elif "vyska" in a:
            telo = f'align(center, obr({c}, height: {a["vyska"]}))'
        else:
            telo = f"obr({c}, width: 100%)"
        return f"figura({telo}, {popisek})"

    def mapa(self, arg: str, obsah: list, n: int) -> str:
        body, popisek = [], "none"
        for r, t in obsah:
            s = t.strip()
            if not s:
                continue
            if s.startswith("bod:"):
                c = s[4:].split()
                if len(c) != 3:
                    raise ChybaRukopisu(f"Řádek {r}: špendlík „{s}“ – čekám „bod: x y číslo“ (x a y v procentech šířky a výšky).")
                if not all(re.fullmatch(r"\d+(\.\d+)?", x) for x in c[:2]):
                    raise ChybaRukopisu(f"Řádek {r}: špendlík „{s}“ – x a y jsou čísla v procentech s desetinnou tečkou, "
                                        f"např. „bod: 10.5 20 1“.")
                body.append(f"(x: {float(c[0]) / 100}, y: {float(c[1]) / 100}, c: {q(c[2])})")
            elif s.startswith("znak:"):
                soubor, text = pole(s[5:], r, (2,), "znak v rohu mapy")
                body.append(f'(vpravo: 3mm, nahore: 3mm, co: align(center, obr({cesta_obr(soubor)}, height: 12mm) + v(0.7mm) + '
                            f'tb(6.6pt, 1.2, {self.r(text, "mapa", r)}, fill: POPIS, zarovnani: center)))')
            elif s.startswith("popisek:"):
                popisek = self.r(s[8:].strip(), "popisek", r)
            else:
                raise ChybaRukopisu(f"Řádek {r}: v bloku „::: mapa“ čekám řádky bod:, znak:, popisek:, ne „{s}“.")
        if not arg:
            raise ChybaRukopisu(f"Řádek {n}: „::: mapa“ potřebuje cestu k obrázku mapy na stejném řádku.")
        c = cesta_obr(arg)
        return f"figura(mapa({c}, rod, ({', '.join(body)}{',' if body else ''})), {popisek})"

    # -- jednotlivé druhy bloků → (nahoře mm, kód, dole mm)
    def blok(self, druh: str, arg: str, attr: dict, obsah: list, n: int, na_okraji: bool) -> tuple:
        text = "\n".join(t for _, t in obsah)
        if druh == "citat":
            h = radky_klicu(obsah, ("orig", "cs", "pramen"), druh, n)
            o, c, p = (jeden(h, k, druh, n) for k in ("orig", "cs", "pramen"))
            return (*okraje(attr, (4.5, 4.5), n)[:1],
                    f'citat(rod, {self.r(o[1], "orig", o[2])}, {self.r(c[1], "cs", c[2])}, {self.r(p[1], "pramen", p[2])})',
                    okraje(attr, (4.5, 4.5), n)[1])
        if druh == "glosa":
            znaky = [pole(t.strip()[5:], r, (2,), "znak v glose")[0] for r, t in obsah if t.strip().startswith("znak:")]
            radky = [(r, t) for r, t in obsah if not t.strip().startswith("znak:")]
            zalom = bool(radky) and not radky[0][1].strip()
            telo = "\n".join(t for _, t in radky).strip()
            b = behy(telo, "glosa", self.ctx, n)
            if arg:
                b = [("k", f"gb_(rod, {q(nbsp(arg))})", ())] + ([("br", "", ())] if zalom else [("t", " ", ())]) + b
            zn = f", znaky: ({', '.join(cesta_obr(z) for z in znaky)},)" if znaky else ""
            return (*okraje(attr, (0, 5), n)[:1], f"glosa(rod, {kod_behu(b)}{zn})", okraje(attr, (0, 5), n)[1])
        if druh == "vypravi":
            kdo = [t.strip()[4:].strip() for _, t in obsah if t.strip().startswith("kdo:")]
            if len(kdo) != 1:
                raise ChybaRukopisu(f"Řádek {n}: „::: vypravi“ potřebuje jeden řádek „kdo: kdo a kdy to řekl“.")
            telo = "\n".join(t for _, t in obsah if not t.strip().startswith("kdo:")).strip()
            return (*okraje(attr, (0, 5), n)[:1], f'vypravi(rod, {self.r(telo, "vypravi", n)}, {self.r(kdo[0], "vypravi", n)})',
                    okraje(attr, (0, 5), n)[1])
        if druh in ("ramecek", "ramecek-okraj"):
            if not arg:
                raise ChybaRukopisu(f"Řádek {n}: rámeček potřebuje nadpis na řádku „::: {druh} Nadpis“.")
            casti, tabulka, sloupcu = [], [], None
            for r, t in obsah + [(0, "")]:
                if "|" in t:
                    bunky = pole(t, r, (2, 4), "řádek tabulky v rámečku")
                    if sloupcu and len(bunky) != sloupcu:
                        raise ChybaRukopisu(f"Řádek {r}: řádky tabulky v rámečku mají mít stejný počet sloupců.")
                    sloupcu = len(bunky)
                    tabulka += [self.r(b, "ramecek", r) for b in bunky]
                    continue
                if tabulka:
                    casti.append(f"ramecek_tabulka(rod, {sloupcu}, ({', '.join(tabulka)},))")
                    tabulka, sloupcu = [], None
                if t.strip():
                    casti.append(f'ramecek_text({self.r(t.strip(), "ramecek", r)})')
            vych = (0, 5) if na_okraji else (4, 0)
            kod = (f'ramecek(rod, {self.r(arg, "ramecek", n)}, {{\n' + "\n".join(casti) + "\n}"
                   + (", na_okraji: true)" if na_okraji else ")"))
            return (*okraje(attr, vych, n)[:1], kod, okraje(attr, vych, n)[1])
        if druh == "rodinny-list":
            h = radky_klicu(obsah, ("vpravo", "muz", "zena", "snatek"), druh, n)
            vpravo, muz, zena, snatek = (jeden(h, k, druh, n) for k in ("vpravo", "muz", "zena", "snatek"))

            def clovek(x):
                casti = [c.strip() for c in x[1].split("|")]
                udaje = "\\\n".join(casti[1:])
                return f'({self.r(casti[0], "list", x[2])}, {self.r(udaje, "list", x[2])})'
            return (*okraje(attr, (5, 3), n)[:1],
                    f'rodinny_list(rod, {self.r(vpravo[1], "list", vpravo[2])}, {clovek(muz)}, {clovek(zena)}, '
                    f'{self.r("⚭ " + snatek[1], "list", snatek[2])})', okraje(attr, (5, 3), n)[1])
        if druh == "osa":
            pol, pozn = [], None
            for r, t in obsah:
                s = t.strip()
                if not s:
                    continue
                if s.startswith("pozn:"):
                    pozn = self.r(s[5:].strip(), "osa", r)
                    continue
                m = re.match(r"^(rodina\s+)?([^|]+?)\s*\|\s*(.+)$", s)
                if not m:
                    raise ChybaRukopisu(f"Řádek {r}: v ose čekám „1848 | text“ nebo „rodina 1850 | text“, ne „{s}“.")
                pol.append(f'({q(m.group(2))}, {self.r(m.group(3), "osa", r)}, {"true" if m.group(1) else "false"})')
            kod = f"osa(rod, ({', '.join(pol)},))"
            if pozn:
                kod = f"osa_pozn({pozn}) + v(2mm) + {kod}"
            return (*okraje(attr, (2, 2), n)[:1], kod, okraje(attr, (2, 2), n)[1])
        if druh == "cesta":
            kusy, nadpis = [], ""
            for r, t in obsah:
                s = t.strip()
                if not s:
                    continue
                if s.startswith("nadpis:"):
                    if nadpis:
                        raise ChybaRukopisu(f"Řádek {r}: v bloku „::: cesta“ smí být řádek „nadpis:“ jen jednou.")
                    text = s[7:].strip().rstrip(":").strip()
                    if not text:
                        raise ChybaRukopisu(f"Řádek {r}: „nadpis:“ v bloku „::: cesta“ je prázdný – napiš např. „nadpis: Cesta "
                                            f"k Janovi“, nebo řádek smaž (pak se vysází „Cesta k autorovi knihy:“).")
                    nadpis = f", nadpis: {self.r(text + ':', 'cesta', r)}"
                    continue
                if kusy:
                    kusy.append(q("⚭") if s.startswith("⚭") else q("–"))
                kusy.append(self.r(s.lstrip("⚭").strip(), "cesta", r))
            if not kusy:
                raise ChybaRukopisu(f"Řádek {n}: blok „::: cesta“ nemá žádné jméno – piš každou osobu na vlastní řádek, "
                                    f"od předka k osobě č. 1.")
            return (*okraje(attr, (0, 5), n)[:1], f"cesta(rod, ({', '.join(kusy)},){nadpis})", okraje(attr, (0, 5), n)[1])
        if druh in ("strom", "strom-okraj"):
            natah = druh == "strom-okraj"
            rady = []
            for r, t in obsah:
                s = t.strip()
                if not s:
                    continue
                rada = []
                for bunka in s.split("||"):
                    bunka = bunka.strip()
                    if "|" not in bunka and bunka.startswith("⚭"):
                        rada.append(f'snatek_ve_stromu(rod, {self.r(bunka, "strom", r)})')
                        continue
                    druh_o = "nej" if bunka.startswith("? ") else ("zde" if bunka.startswith("! ") else "")
                    bunka = bunka[2:] if druh_o else bunka
                    jm, _, poz = bunka.partition("|")
                    pozn = self.r(poz.strip(), "strom", r) if poz.strip() else "none"
                    rada.append(f'osoba(rod, {self.r(jm.strip(), "strom", r)}, {pozn}, {q(druh_o)}, {"true" if natah else "false"})')
                rady.append(f"({', '.join(rada)},)")
            return (*okraje(attr, (2, 5) if natah else (2, 1), n)[:1], f"strom(rod, ({', '.join(rady)},))",
                    okraje(attr, (2, 5) if natah else (2, 1), n)[1])
        if druh == "legenda":
            pol = []
            for r, t in obsah:
                if not t.strip():
                    continue
                z, txt = pole(t, r, (2,), "položka legendy")
                if z.endswith(".svg"):
                    zk = f"ikona({cesta_obr(z)}, rod, height: 5mm)"
                elif z.endswith((".png", ".jpg", ".jpeg")):
                    zk = f"obr({cesta_obr(z)}, height: 5.4mm)"
                else:
                    zk = f"ti(13pt, 1, {q(z)}, fill: rod)"
                pol.append(f'({zk}, {self.r(txt, "legenda", r)})')
            return (*okraje(attr, (0, 0), n)[:1], f"legenda(({', '.join(pol)},))", okraje(attr, (0, 0), n)[1])
        if druh == "barvy":
            pol = []
            for r, t in obsah:
                if not t.strip():
                    continue
                rod, txt = pole(t, r, (2,), "položka barev rodů")
                if rod not in self.rody:
                    raise ChybaRukopisu(f"Řádek {r}: rod „{rod}“ není v BARVY_RODU; povolená jména: {', '.join(self.rody)}.")
                pol.append(f'(BARVY_RODU.at({q(rod)}), {self.r(txt, "barvy", r)})')
            return (*okraje(attr, (2, 0), n)[:1], f"barvy(({', '.join(pol)},))", okraje(attr, (2, 0), n)[1])
        if druh == "galerie":
            pol = []
            for r, t in obsah:
                if not t.strip():
                    continue
                casti = pole(t, r, (2, 3, 4), "znak v galerii (soubor | název | podtitul | 2)")
                dva = len(casti) == 4 and casti[3] == "2"
                if len(casti) == 4 and not dva:
                    raise ChybaRukopisu(f"Řádek {r}: čtvrtá část znaku v galerii smí být jen „2“ (přes dva sloupce).")
                popisek = self.r(casti[1], "galerie", r)
                if len(casti) >= 3 and casti[2]:
                    popisek = f'{popisek} + linebreak() + sedy_(rod, {self.r(casti[2], "galerie", r)})'
                k = f'znak_v_galerii({cesta_obr(casti[0])}, {popisek}{", vyska: 13mm" if dva else ""})'
                pol.append(f"grid.cell(colspan: 2, {k})" if dva else k)
            return (*okraje(attr, (1, 2), n)[:1], f"galerie(({', '.join(pol)},))", okraje(attr, (1, 2), n)[1])
        if druh == "poznamka":
            return (*okraje(attr, (0, 0), n)[:1], f'odstavec({self.r(text.strip(), "poznamka", n)}, vel: 9pt, fill: POPIS)',
                    okraje(attr, (0, 0), n)[1])
        if druh == "tabulka":
            radky = [(r, t) for r, t in obsah if t.strip()]
            if not radky or not radky[0][1].strip().startswith("sirky:"):
                raise ChybaRukopisu(f"Řádek {n}: tabulka začíná řádkem „sirky: 44% 1fr auto“ (šířky sloupců; poslední "
                                    f"auto = sloupec podle obsahu, nezalamuje se).")
            sirky = radky[0][1].strip()[6:].split()
            if sirky and sirky[-1] == "auto":
                sirky = [s.replace("%", "fr") for s in sirky[:-1]] + ["auto"]
            zahl = pole(radky[1][1], radky[1][0], (len(sirky),), "záhlaví tabulky") if len(radky) > 1 else []
            if not zahl:
                raise ChybaRukopisu(f"Řádek {n}: tabulka nemá záhlaví.")
            telo = [pole(t, r, (len(sirky),), "řádek tabulky") for r, t in radky[2:]]
            kod = (f"tabulka(rod, ({', '.join(sirky)},), ({', '.join(self.r(z, 'tabulka', n) for z in zahl)},), ("
                   + ", ".join("(" + ", ".join(self.r(b, "tabulka", n) for b in rr) + ",)" for rr in telo) + ",))")
            return (*okraje(attr, (2, 0), n)[:1], kod, okraje(attr, (2, 0), n)[1])
        if druh == "mapa":
            return (*okraje(attr, (4, 4), n)[:1], self.mapa(arg, obsah, n), okraje(attr, (4, 4), n)[1])
        if druh == "dvojice":
            obr_ = [obrazek(t.strip(), r) for r, t in obsah if t.strip()]
            if len(obr_) != 2:
                raise ChybaRukopisu(f"Řádek {n}: „::: dvojice“ nese právě dva obrázky.")
            for o in obr_:
                if "strana" in o["attr"]:
                    raise ChybaRukopisu(f"Řádek {o['radek']}: strana={o['attr']['strana']} patří k samostatnému obrázku, "
                                        f"ne do „::: dvojice“.")
            bunky = [f"{self.figura(o)} + v({okraje(o['attr'], (0, 3), o['radek'])[1]}mm)" for o in obr_]
            return (*okraje(attr, (0, 0), n)[:1], f"grid(columns: (1fr, 1fr), column-gutter: 6mm, align: top, {', '.join(bunky)})",
                    okraje(attr, (0, 0), n)[1])
        if druh in ("letopis", "fotky") and attr.get("sirka", "170mm") not in ("170mm", "120mm"):
            raise ChybaRukopisu(f"Řádek {n}: sirka={attr['sirka']} – „::: {druh}“ je buď přes celou šíři (sirka=170mm), nebo "
                                f"v hlavním sloupci (sirka=120mm nebo bez atributu).")
        if druh == "letopis":
            # řádky „rok | obec ~~ pramen | rodina ~~ pramen“, první „hlava: Rok | V obci | V rodině“; prázdná část = nic
            radky, hlava = [], None
            for r, t in obsah:
                s = t.strip()
                if not s:
                    continue
                if s.startswith("hlava:"):
                    if hlava:
                        raise ChybaRukopisu(f"Řádek {r}: v bloku „::: letopis“ smí být řádek „hlava:“ jen jednou.")
                    hlava = [self.r(h, "letopis", r) for h in pole(s[6:], r, (3,), "záhlaví letopisu")]
                    continue
                rok, *sloupce = pole(s, r, (3,), "řádek letopisu (rok | obec | rodina)")
                bunky = [q(nbsp(rok))]
                for sloupec in sloupce:
                    text, _, pramen = (x.strip() for x in sloupec.partition("~~"))
                    if pramen and not text:
                        raise ChybaRukopisu(f"Řádek {r}: pramen „{pramen}“ v letopisu nemá před „~~“ žádný text.")
                    bunky += [self.r(x, "letopis", r) if x else "none" for x in (text, pramen)]
                radky.append(f"({', '.join(bunky)})")
            if not hlava or not radky:
                raise ChybaRukopisu(f"Řádek {n}: „::: letopis“ potřebuje řádek „hlava: Rok | V obci | V rodině“ a pod ním aspoň "
                                    f"jeden řádek „1790 | co se stalo v obci ~~ pramen | co v rodině ~~ pramen“.")
            return (*okraje(attr, (3, 3), n)[:1], f"letopis(rod, ({', '.join(hlava)},), ({', '.join(radky)},))",
                    okraje(attr, (3, 3), n)[1])
        if druh == "fotky":
            # řady obrázků „![popisek](cesta)“ oddělené řádkem „--“; „strop: 80mm“ = nejvyšší výška řad (bez něj 120 mm)
            rady, tady, strop = [], [], ""
            for r, t in obsah + [(0, "--")]:
                s = t.strip()
                if not s:
                    continue
                if s.startswith("strop:"):
                    if not mm(s[6:].strip(), r, "strop"):
                        raise ChybaRukopisu(f"Řádek {r}: {s} – výška řady musí být větší než nula.")
                    strop = f", strop: {s[6:].strip()}"
                elif s == "--":
                    if tady:
                        rady.append(f"({', '.join(tady)},)")
                    tady = []
                elif s.startswith("!["):
                    o = obrazek(s, r)
                    if o["attr"]:
                        raise ChybaRukopisu(f"Řádek {r}: obrázek v bloku „::: fotky“ nemá atributy – výšku řady počítá šablona "
                                            f"(nejvyšší dovolenou dá řádek „strop: 80mm“).")
                    popisek = self.r(o["popisek"], "popisek", r) if o["popisek"].strip() else "none"
                    tady.append(f"({cesta_obr(o['cesta'])}, {popisek})")
                else:
                    raise ChybaRukopisu(f"Řádek {r}: v bloku „::: fotky“ čekám obrázek ![popisek](cesta), předěl řad „--“ nebo "
                                        f"„strop: 80mm“, ne „{s}“.")
            if not rady:
                raise ChybaRukopisu(f"Řádek {n}: „::: fotky“ potřebuje aspoň jeden obrázek.")
            return (*okraje(attr, (2, 2), n)[:1], " + v(4mm) + ".join(f"fotky_rada({rada}{strop})" for rada in rady),
                    okraje(attr, (2, 2), n)[1])
        if druh == "vineta":
            znak = f", znak: {cesta_obr(arg)}" if arg else ""
            return (*okraje(attr, (8, 0), n)[:1], f"vineta(rod{znak})", okraje(attr, (8, 0), n)[1])
        raise ChybaRukopisu(f"Řádek {n}: značku „::: {druh}“ tady použít nejde.")


# --- strany ------------------------------------------------------------------------------------------------------
def tok(polozky_: list, je_okraj: bool = False, cela_vyska: bool = False) -> str:
    """Položky (nahoře, kód, dole) pod sebou; sousední okraje se slévají (větší vyhrává), krajní zůstávají uvnitř.
    cela_vyska = blok přes celou výšku strany (obraz, který vyplní zbytek)."""
    ven, pred_dole = [], None
    for nah, k, dol in polozky_:
        mez = nah if pred_dole is None else max(nah, pred_dole)
        if mez:
            ven.append(f"v({mez}mm)")
        ven.append(k)
        pred_dole = dol
    if pred_dole:
        ven.append(f"v({pred_dole}mm)")
    vyska = ", height: 100%" if cela_vyska else ""
    return f"block(width: 100%{vyska}, {{\n" + "\n".join(ven) + "\n})"


class Strana:
    """Jedna strana knihy: hlavička kapitoly (sdílená stranami téže kapitoly), poznámky kapitoly a bloky v pořadí rukopisu."""

    def __init__(self, druh: str, cislo: int, kap: dict, ctx: Kontext, n: int):
        self.druh, self.cislo, self.kap, self.ctx, self.radek = druh, cislo, kap, ctx, n
        self.bloky = []
        self.suda = None  # okraje sudé/liché strany; None = podle čísla strany


def nova_kapitola(cast: bool) -> dict:
    return {"rod": "neutral", "zahlavi": None, "ikona": None, "okraj": not cast, "okraj_nahore": "0mm",
            "iniciala": True, "nazev": None, "podtitul": None, "cast": None}


def klic_hlavicky(kap: dict, klic: str, hodnota: str, n: int, rody: dict) -> None:
    if klic == "rod":
        if hodnota not in rody:
            raise ChybaRukopisu(f"Řádek {n}: rod „{hodnota}“ není v BARVY_RODU; povolená jména: {', '.join(rody)}.")
        kap["rod"] = hodnota
    elif klic == "zahlavi":
        kap["zahlavi"] = pole(hodnota, n, (2,), "záhlaví (vlevo | vpravo)")
    elif klic == "ikona":
        c = hodnota.split()
        if not c:
            raise ChybaRukopisu(f"Řádek {n}: „ikona:“ je prázdná – doplň cestu k obrázku SVG, nebo řádek smaž.")
        vel = mm(c[1], n, "velikost ikony") if len(c) > 1 else 3.6
        kap["ikona"] = f"ikona({cesta_obr(c[0])}, rod, height: {vel}mm)"
    elif klic in ("okraj", "iniciala"):
        if hodnota not in ("ne", "ano"):
            raise ChybaRukopisu(f"Řádek {n}: „{klic}: {hodnota}“ – čekám ano nebo ne.")
        kap[klic] = hodnota == "ano"
    elif klic == "okraj-nahore":
        mm(hodnota, n, "okraj-nahore")
        kap["okraj_nahore"] = hodnota


def rozdel_na_strany(pol: list, rody: dict) -> list:
    """Položky rukopisu → strany; poznámky se přiřadí kapitole (definice může stát kdekoli v kapitole)."""
    strany, kap, ctx, cislo = [], None, None, 0
    for druh, data, n in pol:
        if druh == "kapitola" or (druh == "blok" and data[0] == "cast"):
            cast = druh == "blok"
            kap, ctx = nova_kapitola(cast), Kontext()
            if cast:
                kap["cast"] = (data[1], data[2], data[3], n)
            else:
                kap["nazev"] = (data, n)
            cislo += 1
            strany.append(Strana("cast" if cast else "kapitola", cislo, kap, ctx, n))
            if cast:
                for k, h, r in radky_klicu(data[3], ("poradi", "leta", "rod", "strana", "mapa", "popisek", "znak", "fakt",
                                                     "obdobi"), "cast", n):
                    if k == "rod":
                        klic_hlavicky(kap, k, h, r, rody)
                    elif k == "strana":
                        if not h.isdigit():
                            raise ChybaRukopisu(f"Řádek {r}: „strana: {h}“ – čekám číslo strany.")
                        cislo = strany[-1].cislo = int(h)
            continue
        if kap is None:
            raise ChybaRukopisu(f"Řádek {n}: rukopis začíná textem – první musí být „# Název kapitoly“ nebo „::: cast Název“.")
        if druh == "podtitul":
            kap["podtitul"] = (data, n)
        elif druh == "klic":
            klic, hodnota = data
            if klic == "strana":
                if not hodnota.isdigit():
                    raise ChybaRukopisu(f"Řádek {n}: „strana: {hodnota}“ – čekám číslo strany.")
                cislo = strany[-1].cislo = int(hodnota)
            elif klic == "okraje":
                if hodnota not in ("suda", "licha"):
                    raise ChybaRukopisu(f"Řádek {n}: „okraje: {hodnota}“ – čekám suda nebo licha.")
                strany[-1].suda = hodnota == "suda"
            else:
                klic_hlavicky(kap, klic, hodnota, n, rody)
        elif druh == "zlom":
            if kap["cast"]:
                raise ChybaRukopisu(f"Řádek {n}: strana části (::: cast) je jedna – další stranu začni kapitolou „# Název“.")
            cislo += 1
            strany.append(Strana("pokracovani", cislo, kap, ctx, n))
        elif druh == "poznamka":
            jmeno, text = data
            if jmeno in ctx.definice:
                raise ChybaRukopisu(f"Řádek {n}: poznámka [^{jmeno}] je v kapitole dvakrát.")
            ctx.definice[jmeno] = (text, n)
        else:
            strany[-1].bloky.append((druh, data, n))
    return strany


def je_sire(druh: str, data) -> bool:
    if druh == "obrazek":
        return data["attr"].get("sirka") == "170mm" or "strana" in data["attr"]
    return druh == "blok" and data[0] in ("mapa", "letopis", "fotky") and data[2].get("sirka") == "170mm"


def sazej_stranu(sazec: Sazec, s: Strana) -> str:
    """Strana → `#strana(…)`: záhlaví, pak úseky přes celou šíři a sloupce (hlavní + okraj), nakonec poznámky."""
    kap, ctx = s.kap, s.ctx
    sazec.ctx = ctx
    ctx.na_strane = []
    polozky_strany = []
    if kap["zahlavi"] and s.druh != "cast":
        vl, vp = kap["zahlavi"]
        polozky_strany.append((0, f'zahlavi(rod, {kap["ikona"] or "none"}, {sazec.r(vl, "zahlavi", s.radek)}, '
                                  f'{sazec.r(vp, "zahlavi", s.radek)})', 6))
    hlavicka = []
    if s.druh == "kapitola":
        nazev, n = kap["nazev"]
        hlavicka.append((0, f"nadpis_kapitoly(rod, {sazec.r(nazev, 'nadpis', n)})", 1))
        if kap["podtitul"]:
            hlavicka.append((0, f"podtitul({sazec.r(kap['podtitul'][0], 'podtitul', kap['podtitul'][1])})", 4.5))
    if s.druh == "cast":
        polozky_strany += polozky_casti(sazec, kap)

    bloky = list(s.bloky)
    okraj_na_strane = kap["okraj"]
    # nadpis vedle znaku obce (`::: znak` hned pod hlavičkou)
    if hlavicka and bloky and bloky[0][0] == "blok" and bloky[0][1][0] == "znak":
        _, (_, arg, attr, _), n = bloky.pop(0)
        soubor, popisek = pole(arg, n, (2,), "znak u nadpisu (soubor | popisek s roky)")
        polozky_strany.append((0, f"nadpis_se_znakem({tok(hlavicka)}, {cesta_obr(soubor)}, {sazec.r(popisek, 'znak', n)})", 0))
        hlavicka = []
    elif hlavicka and (not okraj_na_strane or (bloky and je_sire(bloky[0][0], bloky[0][1]))):
        polozky_strany += hlavicka
        hlavicka = []

    hlavni, okraj, okraj_hotov = list(hlavicka), [], False
    pred = None
    prvni_odstavec = s.druh in ("kapitola", "cast") and kap["iniciala"]

    def zavri_sloupce():
        nonlocal hlavni, okraj, okraj_hotov
        if not hlavni:
            return
        if okraj_na_strane:
            # poznámky na okraji patří k úseku, u kterého v rukopisu stojí: úsek pod širokým obrazem má vlastní okraj
            polozky_strany.append((0, f"sloupce({tok(hlavni)}, {tok(okraj)}, okraj_nahore: {kap['okraj_nahore']})"
                                  if not okraj_hotov else f"sloupce({tok(hlavni)}, {tok(okraj) if okraj else '[]'})", 0))
            okraj, okraj_hotov = [], True
        else:
            polozky_strany.extend(hlavni)
        hlavni = []

    for druh, data, n in bloky:
        if druh == "blok" and data[0] in NA_OKRAJ:
            if not okraj_na_strane:
                raise ChybaRukopisu(f"Řádek {n}: „::: {data[0]}“ patří na postranní sloupec, strana ho ale nemá (okraj: ne).")
            okraj.append(sazec.blok(data[0], data[1], data[2], data[3], n, True))
            continue
        if druh == "blok" and data[0] == "znak":
            raise ChybaRukopisu(f"Řádek {n}: „::: znak“ stojí hned pod hlavičkou kapitoly (vedle nadpisu).")
        if druh == "odstavec":
            odsad = pred == "odstavec"
            if prvni_odstavec:
                polozka = (0, iniciala_kod(sazec, data, n, odsad), 0)
                prvni_odstavec = False
            else:
                polozka = (0, f'odstavec({sazec.r(data, "odstavec", n)}, odsad: {"true" if odsad else "false"})', 0)
        elif druh == "nadpis":
            text, attr = data
            polozka = (*okraje(attr, (5, 1.5), n)[:1], f"oddil(rod, {sazec.r(text, 'nadpis', n)})", okraje(attr, (5, 1.5), n)[1])
        elif druh == "obrazek":
            polozka = (*okraje(data["attr"], (4, 4), n)[:1], sazec.figura(data), okraje(data["attr"], (4, 4), n)[1])
        else:
            polozka = sazec.blok(data[0], data[1], data[2], data[3], n, False)
        pred = "odstavec" if druh == "odstavec" or (druh == "blok" and data[0] == "poznamka") else druh
        if okraj_na_strane and je_sire(druh, data):
            zavri_sloupce()
            polozky_strany.append(polozka)
        else:
            hlavni.append(polozka)
    if okraj and not hlavni:
        hlavni = [(0, "[]", 0)]
    zavri_sloupce()

    if ctx.na_strane:
        pozn = ", ".join(f'({q(j)}, {sazec.r(ctx.definice[j][0], "pata", ctx.definice[j][1])})' for j in sorted(ctx.na_strane))
        polozky_strany.append((4, f"pata(rod, ({pozn},))", 0))
    suda = "true" if (s.cislo % 2 == 0 if s.suda is None else s.suda) else "false"
    zbytek_strany = any(druh == "obrazek" and "strana" in data["attr"] for druh, data, _ in s.bloky)
    return (f"// ===== strana {s.cislo} (řádek {s.radek}) =====\n"
            f'#strana({suda}, "{s.cislo}", {{\nlet rod = BARVY_RODU.at({q(kap["rod"])})\n'
            f'{tok(polozky_strany, cela_vyska=zbytek_strany)}\n}})\n')


def iniciala_kod(sazec: Sazec, text: str, n: int, odsad: bool) -> str:
    b = behy(text, "iniciala", sazec.ctx, n)
    sl = slova(b)
    b0 = srovnej(b)
    if not sl or b0[0][0] != "t" or b0[0][1].startswith("*"):
        raise ChybaRukopisu(f"Řádek {n}: první odstavec kapitoly má začínat písmenem (iniciála).")
    prvni_slovo = b0[0][1].split(" ")[0]
    pismeno = prvni_slovo[0]
    prvni = sl[0].replace(q(prvni_slovo), q(prvni_slovo[1:]), 1)
    return f'iniciala(rod, {q(pismeno)}, ({", ".join([prvni] + sl[1:])},), odsad: {"true" if odsad else "false"})'


def polozky_casti(sazec: Sazec, kap: dict) -> list:
    """Strana části: štítek, název a léta, mapa doby s popiskem, znaky států a tři údaje o době."""
    nazev, attr, obsah, n = kap["cast"]
    h = radky_klicu(obsah, ("poradi", "leta", "rod", "strana", "mapa", "popisek", "znak", "fakt", "obdobi"), "cast", n)
    poradi, leta = jeden(h, "poradi", "cast", n), jeden(h, "leta", "cast", n)
    mapa_, popisek = jeden(h, "mapa", "cast", n, False), jeden(h, "popisek", "cast", n, False)
    fakta_ = [x for x in h if x[0] == "fakt"]
    if len(fakta_) > 3:
        raise ChybaRukopisu(f"Řádek {fakta_[3][2]}: strana části nese nejvýš tři údaje o době (fakt:).")
    ven = [(2, f'titul(rod, {q(poradi[1])}, {sazec.r(nazev, "nadpis", n)}, {q(leta[1])})', 5)]
    if mapa_:
        pop = sazec.r(popisek[1], "popisek", popisek[2]) if popisek else "none"
        ven.append((0, f"titulni_mapa({cesta_obr(mapa_[1])}, {pop})", 0))
    znaky = [(pole(x[1], x[2], (2,), "znak části (soubor | popisek)"), x[2]) for x in h if x[0] == "znak"]
    if znaky:
        kusy = [f"({cesta_obr(z)}, {sazec.r(p, 'znaky', r)})" for (z, p), r in znaky]
        ven.append((4, f"znaky_casti(({', '.join(kusy)},))", 0))
    if fakta_:
        kusy = []
        for x in fakta_:
            heslo, text = pole(x[1], x[2], (2,), "údaj o době (Heslo | text)")
            kusy.append(f"({q(heslo)}, {sazec.r(text, 'fakta', x[2])})")
        ven.append((4, f"fakta(rod, ({', '.join(kusy)},))", okraje(attr, (0, 5), n)[1]))
    else:
        ven[-1] = (*ven[-1][:2], okraje(attr, (0, 5), n)[1])
    return ven


def preved(md: str, rody: dict = None) -> str:
    """Rukopis → zdroj Typstu (strany voláním strana(…) ze sablona.typ)."""
    if rody is None:
        rody = barvy_rodu((Path(__file__).resolve().parent / "sablona.typ").read_text(encoding="utf-8"))
    sazec = Sazec(rody)
    strany = rozdel_na_strany(polozky(md), rody)
    if not strany:
        raise ChybaRukopisu("Rukopis nemá žádnou stranu – začni řádkem „# Název kapitoly“ nebo blokem „::: cast Název“.")
    kod = ['#import "sablona.typ": *', ""] + [sazej_stranu(sazec, s) for s in strany]
    for ctx in {id(s.ctx): s.ctx for s in strany}.values():
        nepouzite = sorted((n, j) for j, (_, n) in ctx.definice.items() if j not in ctx.pouzite)
        if nepouzite:
            raise ChybaRukopisu(f"Řádek {nepouzite[0][0]}: poznámka [^{nepouzite[0][1]}] nemá v kapitole žádný odkaz.")
    return "\n".join(kod)


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description="Převod rukopisu knihy rodu na Typst.")
    parser.add_argument("rukopis")
    parser.add_argument("vystup")
    parser.add_argument("--sablona", default=str(Path(__file__).resolve().parent / "sablona.typ"))
    arg = parser.parse_args(argv[1:])
    try:
        typ = preved(nacti_text(arg.rukopis), barvy_rodu(nacti_text(arg.sablona)))
    except ChybaRukopisu as e:
        print(f"CHYBA {arg.rukopis}: {e}", file=sys.stderr)
        return 1
    try:
        Path(arg.vystup).write_text(typ, encoding="utf-8")
    except OSError as e:
        print(f"CHYBA {arg.rukopis}: výstup nejde zapsat: {arg.vystup} ({e.strerror})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

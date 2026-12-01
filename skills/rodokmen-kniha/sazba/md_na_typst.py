#!/usr/bin/env python3
"""Převod rukopisu kapitoly knihy rodu (Markdown kronikáře) na Typst pro šablonu sablona.typ.

Značky rukopisu (stejné dostává agent, který kapitolu píše):
- `# Název` kapitola, `## Oddíl` oddíl, řádek `*…*` hned pod názvem = podtitul, řádek `rod: <jméno>` pod názvem
  nebo podtitulem = barva rodu kapitoly (jméno z BARVY_RODU v sablona.typ), řádek `obdobi: 1848–1914` tamtéž = léta
  kapitoly pro kontrolu znaků (kontrola_znaku.py; nesází se); první odstavec kapitoly dostane iniciálu,
- poznámka `[^a]` v textu, definice `[^a]: text` pod odstavcem,
- glosa `::: glosa [Heslo]` … `:::` a vzpomínka rodiny `::: vypravi` … `:::` (patří k nejbližšímu předchozímu odstavci),
- citace `::: citat` s řádky `orig:`, `cs:`, `pramen:` … `:::`,
- rámeček `::: ramecek <Nadpis>` … `:::` (řádek `a | b` = řádek tabulky, jinak odstavce),
- rodinný list `::: rodinny-list` s řádky `muz:`, `zena:`, `snatek:`, `dum:`, `dite:` (opakovaný; `jméno | údaje`) … `:::`,
- osa doby `::: osa` s řádky `1848 | text` (událost rodiny `rodina 1850 | text`) … `:::`,
- cesta k autorovi `::: cesta` se jménem na řádek (`⚭ Jméno` = připojeno sňatkem) … `:::`,
- začátek části `::: cast <Název>` s řádky `mapa: <soubor>` a `fakt: Heslo | text` (nejvýš tři) … `:::`,
- jednořádkové: koncová viněta `::: vineta [<soubor znaku>]`, znak u nadpisu `::: znak <soubor> | <popisek s roky>`,
- obrázek `![popisek](cesta od kořene projektu (--root)){sirka=170mm}` na vlastním řádku (plovoucí; `{sirka=170mm plovouci=ne}`
  ho ukotví na místo v textu, např. pod nadpis oddílu),
- `<!-- … -->` kotvy se nesázejí, oddíl `## Pro řídící session` a vše za ním se nesází,
- uvnitř textu `**tučně**` a `*kurzíva*`.
Neznámá značka, neuzavřený blok nebo rod mimo BARVY_RODU převod zastaví s číslem řádku.

Text se do Typstu vkládá jako řetězcové literály `#"…"`, takže znaky, které Typst čte jako
syntaxi (#, $, *, _, @, <, >, [, ], `, ~, /, =, -), se vysází doslova; escapují se jen \\ a ".
Za jednopísmennými předložkami a spojkami (v, k, s, z, o, u, a, i) a za „č.“ před číslem se
mezera mění na nezlomitelnou (česká sazba).

Použití: python3 md_na_typst.py <rukopis.md> <výstup.typ>
"""

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

NBSP = " "
KONEC_SAZBY = re.compile(r"^##\s+Pro řídící session\s*$", re.MULTILINE)
KOMENTAR = re.compile(r"<!--.*?-->", re.DOTALL)
DEFINICE = re.compile(r"^\[\^([A-Za-z0-9]+)\]:\s*(.*)$")
OBRAZEK = re.compile(r"^!\[(.*)\]\(([^)]+)\)(\{([^}]*)\})?\s*$")
ODKAZ_POZNAMKY = re.compile(r"\[\^([A-Za-z0-9]+)\]")
INLINE = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*|\[\^([A-Za-z0-9]+)\]")
PREDLOZKA = re.compile(r"(?<![\w])([vkszouaiVKSZOUAI]) ")
CISLO_DOMU = re.compile(r"\b(č\.|čp\.|s\.|sv\.|No) (?=\d)")
ZNACKA = re.compile(r"^:::\s*(\S*)\s*(.*?)\s*$")
ROD = re.compile(r"^rod:\s*(\S+)\s*$")
OBDOBI = re.compile(r"^obdobi:\s*\d{4}\s*[–-]\s*\d{4}\s*$")
SABLONA = Path(__file__).resolve().parent / "sablona.typ"
BLOKOVE = {"glosa", "vypravi", "citat", "ramecek", "rodinny-list", "osa", "cesta", "cast"}
JEDNORADKOVE = {"vineta", "znak"}
SLOV_INICIALY = 3


class ChybaRukopisu(ValueError):
    """Rukopis porušuje značky kronikáře (chybějící poznámka, neuzavřená glosa…)."""


@dataclass
class Odstavec:
    text: str
    glosy: list = field(default_factory=list)
    iniciala: bool = False
    radek: int = 0


@dataclass
class Nadpis:
    uroven: int
    text: str


@dataclass
class Kapitola:
    nazev: str
    podtitul: str = None
    rod: str = None


@dataclass
class Obrazek:
    popisek: str
    cesta: str
    sirka_mm: float
    plovouci: bool = True


@dataclass
class Znacka:
    """Prvek řádu podoby knihy (citace, rámeček, rodinný list, osa, cesta, část, viněta, znak)."""
    druh: str
    hlavicka: str
    radky: list
    radek: int


def barvy_rodu(sablona: str) -> dict:
    """Slovník BARVY_RODU ze sablona.typ: jméno rodu → "#rrggbb"."""
    blok = re.search(r"#let BARVY_RODU = \((.*?)\n\)", sablona, re.DOTALL)
    barvy = dict(re.findall(r'"([^"]+)":\s*rgb\("(#[0-9a-fA-F]{6})"\)', blok.group(1))) if blok else {}
    if not barvy:
        raise ChybaRukopisu("V sablona.typ chybí slovník „#let BARVY_RODU = (…)“ s barvami rgb(\"#rrggbb\").")
    return barvy


def barva(sablona: str, nazev: str) -> str:
    """Jedna pojmenovaná barva ze sablona.typ (INKOUST, SEDA, LINKA) jako "#rrggbb"."""
    m = re.search(rf'#let {nazev} = rgb\("(#[0-9a-fA-F]{{6}})"\)', sablona)
    if not m:
        raise ChybaRukopisu(f"V sablona.typ chybí barva „#let {nazev} = rgb(\"#rrggbb\")“.")
    return m.group(1)


def nbsp(text: str) -> str:
    """České nezlomitelné mezery za jednopísmennými předložkami a za „č.“ před číslem."""
    text = CISLO_DOMU.sub(lambda m: m.group(1) + NBSP, text)
    return PREDLOZKA.sub(lambda m: m.group(1) + NBSP, text)


def typst_retezec(text: str) -> str:
    """Typst řetězcový literál s českými nezlomitelnými mezerami."""
    escap = nbsp(text).replace("\\", "\\\\").replace('"', '\\"')
    return f'#"{escap}"'


def inline(text: str, poznamky: dict, pouzite: set) -> str:
    """Řádkový Markdown (tučně, kurzíva, odkazy na poznámky) → Typst markup."""
    vystup, pozice = [], 0
    for m in INLINE.finditer(text):
        if m.start() > pozice:
            vystup.append(typst_retezec(text[pozice:m.start()]))
        if m.group(1) is not None:
            vystup.append("#strong[" + inline(m.group(1), poznamky, pouzite) + "]")
        elif m.group(2) is not None:
            vystup.append("#emph[" + inline(m.group(2), poznamky, pouzite) + "]")
        else:
            klic = m.group(3)
            if klic not in poznamky:
                raise ChybaRukopisu(f"Poznámka [^{klic}] nemá definici „[^{klic}]: …“ – doplň ji do rukopisu.")
            pouzite.add(klic)
            vystup.append("#footnote[" + inline(poznamky[klic], poznamky, pouzite) + "]")
        pozice = m.end()
    if pozice < len(text):
        vystup.append(typst_retezec(text[pozice:]))
    return "".join(vystup)


def sirka_obrazku(atributy: str) -> float:
    m = re.search(r"sirka\s*=\s*([\d.]+)\s*mm", atributy or "")
    return float(m.group(1)) if m else 170.0


def rozloz(md: str) -> tuple:
    """Rukopis → (seznam bloků, slovník poznámek). Nesází kotvy ani oddíl pro řídící session."""
    konec = KONEC_SAZBY.search(md)
    if konec:
        md = md[:konec.start()]
    md = KOMENTAR.sub(lambda m: "\n" * m.group(0).count("\n"), md)   # čísla řádků v hláškách sedí s rukopisem
    radky = md.splitlines()

    poznamky, bloky, odstavec = {}, [], []
    posledni_odstavec = None
    ceka_iniciala = False
    zacatek_odstavce = 0
    i = 0

    def uzavri():
        nonlocal odstavec, posledni_odstavec, ceka_iniciala
        if odstavec:
            o = Odstavec(" ".join(s.strip() for s in odstavec), iniciala=ceka_iniciala, radek=zacatek_odstavce)
            bloky.append(o)
            posledni_odstavec = o
            ceka_iniciala = False
            odstavec = []

    while i < len(radky):
        radek = radky[i]
        s = radek.strip()
        if not s:
            uzavri()
        elif ROD.match(s):
            if odstavec or not bloky or not isinstance(bloky[-1], Kapitola):
                raise ChybaRukopisu(f"Řádek {i + 1}: „{s}“ patří hned pod název kapitoly (nebo pod podtitul).")
            bloky[-1].rod = ROD.match(s).group(1)
        elif OBDOBI.match(s):
            if odstavec or not bloky or not isinstance(bloky[-1], Kapitola):
                raise ChybaRukopisu(f"Řádek {i + 1}: „{s}“ patří hned pod název kapitoly (nebo pod podtitul).")
        elif s.startswith(":::"):
            uzavri()
            druh, hlavicka = ZNACKA.match(s).groups()
            cislo = i + 1
            if druh not in BLOKOVE | JEDNORADKOVE:
                povolene = ", ".join(sorted(BLOKOVE | JEDNORADKOVE))
                raise ChybaRukopisu(f"Řádek {cislo}: neznámá značka „{s}“; povolené: {povolene}.")
            obsah = []
            if druh in BLOKOVE:
                i += 1
                while i < len(radky) and radky[i].strip() != ":::":
                    if radky[i].strip().startswith(":::"):
                        raise ChybaRukopisu(f"Řádek {i + 1}: značka „{radky[i].strip()}“ uvnitř bloku „::: {druh}“ "
                                            f"z řádku {cislo} – blok nejdřív uzavři řádkem „:::“.")
                    obsah.append(radky[i].strip())
                    i += 1
                if i >= len(radky):
                    raise ChybaRukopisu(f"Řádek {cislo}: blok „::: {druh}“ není uzavřený řádkem „:::“.")
            if druh in ("glosa", "vypravi"):
                if posledni_odstavec is None:
                    raise ChybaRukopisu(f"Řádek {cislo}: glosa stojí před prvním odstavcem – nemá k čemu patřit.")
                posledni_odstavec.glosy.append((druh, hlavicka, "\n".join(obsah).strip()))
            else:
                bloky.append(Znacka(druh, hlavicka, obsah, cislo))
        elif DEFINICE.match(s):
            uzavri()
            klic, text = DEFINICE.match(s).groups()
            while i + 1 < len(radky) and radky[i + 1].startswith("    ") and radky[i + 1].strip():
                i += 1
                text += " " + radky[i].strip()
            if klic in poznamky:
                raise ChybaRukopisu(f"Poznámka [^{klic}] je definovaná dvakrát.")
            poznamky[klic] = text
        elif s.startswith("#"):
            uzavri()
            m = re.match(r"^(#+)\s+(.*)$", s)
            if len(m.group(1)) == 1:
                bloky.append(Kapitola(m.group(2).strip()))
                ceka_iniciala = True
            else:
                bloky.append(Nadpis(len(m.group(1)), m.group(2).strip()))
        elif OBRAZEK.match(s):
            uzavri()
            m = OBRAZEK.match(s)
            for atribut in (m.group(4) or "").split():
                if not re.fullmatch(r"sirka=[\d.]+mm|plovouci=ne", atribut):
                    raise ChybaRukopisu(f"Řádek {i + 1}: neznámý atribut obrázku „{atribut}“; povolené: "
                                        "sirka=<číslo>mm, plovouci=ne.")
            bloky.append(Obrazek(m.group(1), m.group(2), sirka_obrazku(m.group(4)),
                                 not re.search(r"plovouci\s*=\s*ne\b", m.group(4) or "")))
        elif (re.fullmatch(r"\*[^*].*[^*]\*", s) and not odstavec and bloky and isinstance(bloky[-1], Kapitola)
              and bloky[-1].podtitul is None):
            bloky[-1].podtitul = s[1:-1]
        else:
            if not odstavec:
                zacatek_odstavce = i + 1
            odstavec.append(s)
        i += 1
    uzavri()
    return bloky, poznamky


def glosa_typst(text: str, t) -> str:
    odstavce = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    return "[" + "#parbreak()".join(t(" ".join(p.split())) for p in odstavce) + "]"


def retezec(text: str) -> str:
    """Typst řetězec v kódu (argument funkce), ne v textu."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def cesta_typst(cesta: str) -> str:
    """Cesta k obrázku od kořene projektu (--root)."""
    return retezec("/" + cesta.strip().lstrip("/"))


def klicove_radky(z: Znacka, klice: tuple) -> list:
    """Řádky bloku `klíč: hodnota` → [(klíč, hodnota)]; řádek bez klíče pokračuje předchozí hodnotou."""
    vysledek = []
    for n, r in enumerate(z.radky):
        if not r:
            continue
        m = re.match(r"^(\w+):\s*(.*)$", r)
        if m and m.group(1) in klice:
            vysledek.append([m.group(1), m.group(2)])
        elif m or not vysledek:
            raise ChybaRukopisu(f"Řádek {z.radek + 1 + n}: v bloku „::: {z.druh}“ čekám řádek "
                                f"{', '.join(k + ':' for k in klice)} – „{r}“ mezi nimi není.")
        else:
            vysledek[-1][1] += " " + r
    return [tuple(v) for v in vysledek]


def nejvys_jednou(hodnoty: list, klic: str, z: Znacka) -> str:
    vybrane = [h for k, h in hodnoty if k == klic]
    if len(vybrane) > 1:
        raise ChybaRukopisu(f"Řádek {z.radek}: v bloku „::: {z.druh}“ je řádek „{klic}:“ víckrát (smí jednou).")
    return vybrane[0] if vybrane else None


def povinne(hodnoty: list, klic: str, z: Znacka) -> str:
    hodnota = nejvys_jednou(hodnoty, klic, z)
    if hodnota is None:
        raise ChybaRukopisu(f"Řádek {z.radek}: v bloku „::: {z.druh}“ chybí řádek „{klic}:“.")
    return hodnota


def dvojice(text: str, z: Znacka, co: str) -> tuple:
    casti = [c.strip() for c in text.split("|", 1)]
    if len(casti) != 2 or not all(casti):
        raise ChybaRukopisu(f"Řádek {z.radek}: v bloku „::: {z.druh}“ čekám {co} oddělené svislítkem „|“, ne „{text}“.")
    return casti[0], casti[1]


def znacka_typst(z: Znacka, t) -> str:
    """Prvek řádu podoby knihy → volání funkce šablony."""
    if z.druh == "citat":
        h = klicove_radky(z, ("orig", "cs", "pramen"))
        orig, cs, pramen = povinne(h, "orig", z), nejvys_jednou(h, "cs", z), nejvys_jednou(h, "pramen", z)
        return (f"#citat([{t(orig)}]" + (f", preklad: [{t(cs)}]" if cs else "")
                + (f", pramen: [{t(pramen)}]" if pramen else "") + ")")
    if z.druh == "ramecek":
        if not z.hlavicka:
            raise ChybaRukopisu(f"Řádek {z.radek}: rámeček potřebuje nadpis („::: ramecek Míry a peníze“).")
        casti, tabulka, odstavec = [], [], []

        def uzavri():
            if tabulka:
                casti.append("#ramecek_tabulka((" + "".join("(" + ", ".join(f"[{t(c.strip())}]" for c in r) + ",), "
                                                            for r in tabulka) + "))")
                tabulka.clear()
            if odstavec:
                casti.append(t(" ".join(odstavec)))
                odstavec.clear()
        for r in z.radky:
            if not r:
                uzavri()
            elif " | " in r:
                if odstavec:
                    uzavri()
                tabulka.append(r.split("|"))
            else:
                if tabulka:
                    uzavri()
                odstavec.append(r)
        uzavri()
        if not casti:
            raise ChybaRukopisu(f"Řádek {z.radek}: rámeček „{z.hlavicka}“ je prázdný.")
        return f"#ramecek([{t(z.hlavicka)}])[" + "#parbreak()".join(casti) + "]"
    if z.druh == "rodinny-list":
        h = klicove_radky(z, ("muz", "zena", "snatek", "dum", "dite"))

        def osoba(text, oddelovac):
            if "|" not in text:
                return f"[{t(text)}]"
            jmeno, udaje = dvojice(text, z, "jméno a údaje")
            return f"[{t(jmeno)}{oddelovac}{t(udaje)}]"
        muz, zena = osoba(povinne(h, "muz", z), "#linebreak()"), osoba(povinne(h, "zena", z), "#linebreak()")
        snatek, dum = nejvys_jednou(h, "snatek", z), nejvys_jednou(h, "dum", z)
        deti = [osoba(v, '#", "') for k, v in h if k == "dite"]
        return (f"#rodinny_list({muz}, {zena}" + (f", snatek: [{t(snatek)}]" if snatek else "")
                + (f", dum: [{t(dum)}]" if dum else "") + (", deti: (" + ", ".join(deti) + ",)" if deti else "") + ")")
    if z.druh == "osa":
        polozky = []
        for n, r in enumerate(z.radky):
            if not r:
                continue
            m = re.match(r"^(rodina\s+)?([^|]+?)\s*\|\s*(.+)$", r)
            if not m:
                raise ChybaRukopisu(f"Řádek {z.radek + 1 + n}: v ose čekám „1848 | text“ nebo „rodina 1850 | text“, ne „{r}“.")
            rodina = "true" if m.group(1) else "false"
            polozky.append(f"(rok: {retezec(m.group(2))}, text: [{t(m.group(3))}], rodina: {rodina}),")
        if not polozky:
            raise ChybaRukopisu(f"Řádek {z.radek}: osa doby je prázdná.")
        return "#osa((" + " ".join(polozky) + "))"
    if z.druh == "cesta":
        jmena = []
        for r in (r for r in z.radky if r):
            m = re.match(r"^⚭\s*(.+)$", r)
            jmena.append(f'("⚭", [{t(m.group(1))}])' if m else f"[{t(r)}]")
        if not jmena:
            raise ChybaRukopisu(f"Řádek {z.radek}: cesta k autorovi je prázdná.")
        return "#cesta((" + ", ".join(jmena) + ",))"
    if z.druh == "cast":
        if not z.hlavicka:
            raise ChybaRukopisu(f"Řádek {z.radek}: část knihy potřebuje název („::: cast Z poddaných občané“).")
        h = klicove_radky(z, ("mapa", "fakt"))
        mapa = nejvys_jednou(h, "mapa", z)
        fakta = [dvojice(v, z, "heslo a text") for k, v in h if k == "fakt"]
        if len(fakta) > 3:
            raise ChybaRukopisu(f"Řádek {z.radek}: začátek části nese nejvýš tři údaje o době, tady jich je {len(fakta)}.")
        return (f"#cast([{t(z.hlavicka)}]" + (f", mapa: {cesta_typst(mapa)}" if mapa else "")
                + (", fakta: (" + "".join(f"([{t(a)}], [{t(b)}]), " for a, b in fakta) + ")" if fakta else "") + ")")
    if z.druh == "vineta":
        return f"#vineta(znak: {cesta_typst(z.hlavicka)})" if z.hlavicka else "#vineta()"
    # znak
    soubor, popisek = dvojice(z.hlavicka, z, "soubor znaku a popisek s roky")
    return f"#znak({cesta_typst(soubor)}, [{t(popisek)}])"


def glosy_typst(glosy: list, t) -> str:
    vystup = []
    for druh, heslo, text in glosy:
        if druh == "vypravi":
            vystup.append(f"#vypravi{glosa_typst(text, t)}")
        elif heslo:
            vystup.append(f"#glosa(heslo: [{t(heslo)}]){glosa_typst(text, t)}")
        else:
            vystup.append(f"#glosa{glosa_typst(text, t)}")
    return "".join(vystup)


def iniciala_typst(o: Odstavec, t) -> str:
    """První odstavec kapitoly: první slova (nejvýš tři, bez značek) nesou iniciálu a kapitálky."""
    slova = o.text.split(" ")
    k = 0
    while k < min(SLOV_INICIALY, len(slova)) and not re.search(r"[*\[\]]", slova[k]):
        k += 1
    while k > 1 and PREDLOZKA.fullmatch(slova[k - 1] + " "):   # kapitálky nekončí předložkou („Od patentu z“)
        k -= 1
    if k == 0:
        raise ChybaRukopisu(f"Řádek {o.radek}: první odstavec kapitoly nese iniciálu – musí začínat obyčejným slovem, "
                            f"ne „{slova[0]}“.")
    prvni, zbytek = " ".join(slova[:k]), " ".join(slova[k:])
    mezera = ""
    if zbytek:
        mezera = nbsp(slova[k - 1] + " " + slova[k])[len(slova[k - 1])]
    return f"#iniciala({retezec(nbsp(prvni))}, [{typst_retezec(mezera) if mezera else ''}{t(zbytek)}])"


def preved(md: str, rody: dict = None) -> str:
    """Čistá funkce: text rukopisu → text souboru .typ pro šablonu sablona.typ.
    `rody` = povolená jména rodů (BARVY_RODU); bez něj se čtou ze sablona.typ vedle skriptu."""
    if rody is None:
        rody = barvy_rodu(SABLONA.read_text(encoding="utf-8"))
    bloky, poznamky = rozloz(md)
    pouzite: set = set()

    def t(text):
        return inline(text, poznamky, pouzite)
    vystup = ['// VYGENEROVÁNO skriptem md_na_typst.py – needitovat ručně, opravy patří do rukopisu.',
              '#import "sablona.typ": *', ""]
    for b in bloky:
        if isinstance(b, Kapitola):
            if b.rod is not None and b.rod not in rody:
                raise ChybaRukopisu(f"Kapitola „{b.nazev}“: rod „{b.rod}“ není v BARVY_RODU (sablona.typ); "
                                    f"povolená jména: {', '.join(rody)}.")
            vystup.append(f"#kapitola([{t(b.nazev)}]" + (f", podtitul: [{t(b.podtitul)}]" if b.podtitul else "")
                          + (f", rod: {retezec(b.rod)}" if b.rod else "") + ")\n")
        elif isinstance(b, Nadpis):
            znacky = "=" * b.uroven
            vystup.append(f"{znacky} {t(b.text)}\n")
        elif isinstance(b, Obrazek):
            cesta = "/" + b.cesta.lstrip("/")
            ukotveni = "" if b.plovouci else ", plovouci: false"
            vystup.append(f'#obrazek("{cesta}", {b.sirka_mm}mm{ukotveni})[{t(b.popisek)}]\n')
        elif isinstance(b, Znacka):
            vystup.append(znacka_typst(b, t) + "\n")
        else:
            telo = iniciala_typst(b, t) if b.iniciala else t(b.text)
            vystup.append(glosy_typst(b.glosy, t) + telo + "\n")
    nepouzite = sorted(set(poznamky) - pouzite)
    if nepouzite:
        raise ChybaRukopisu("Definované, ale v textu nepoužité poznámky: " + ", ".join(nepouzite))
    return "\n".join(vystup)


def main(argv: list) -> int:
    if len(argv) != 3:
        print("Použití: python3 md_na_typst.py <rukopis.md> <výstup.typ>", file=sys.stderr)
        return 2
    zdroj, cil = Path(argv[1]), Path(argv[2])
    try:
        typ = preved(zdroj.read_text(encoding="utf-8"))
    except ChybaRukopisu as e:
        print(f"{zdroj.name}: {e}", file=sys.stderr)
        return 1
    cil.write_text(typ, encoding="utf-8")
    print(f"{zdroj.name} → {cil.name} ({len(typ.splitlines())} řádků)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

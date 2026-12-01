#!/usr/bin/env python3
"""Převod rukopisu kapitoly knihy rodu (Markdown kronikáře) na Typst pro šablonu sablona.typ.

Značky rukopisu (stejné dostává agent, který kapitolu píše):
- `# Název` kapitola, `## Oddíl` oddíl, řádek `*…*` hned pod názvem = podtitul,
- poznámka `[^a]` v textu, definice `[^a]: text` pod odstavcem,
- glosa `::: glosa` … `:::` (patří k nejbližšímu předchozímu odstavci textu),
- obrázek `![popisek](cesta od kořene projektu (--root)){sirka=170mm}` na vlastním řádku,
- `<!-- … -->` kotvy se nesázejí, oddíl `## Pro řídící session` a vše za ním se nesází,
- uvnitř textu `**tučně**` a `*kurzíva*`.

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


class ChybaRukopisu(ValueError):
    """Rukopis porušuje značky kronikáře (chybějící poznámka, neuzavřená glosa…)."""


@dataclass
class Odstavec:
    text: str
    glosy: list = field(default_factory=list)


@dataclass
class Nadpis:
    uroven: int
    text: str


@dataclass
class Podtitul:
    text: str


@dataclass
class Obrazek:
    popisek: str
    cesta: str
    sirka_mm: float


def typst_retezec(text: str) -> str:
    """Typst řetězcový literál s českými nezlomitelnými mezerami."""
    text = CISLO_DOMU.sub(lambda m: m.group(1) + NBSP, text)
    text = PREDLOZKA.sub(lambda m: m.group(1) + NBSP, text)
    escap = text.replace("\\", "\\\\").replace('"', '\\"')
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
    md = KOMENTAR.sub("", md)
    radky = md.splitlines()

    poznamky, bloky, odstavec = {}, [], []
    posledni_odstavec = None
    i = 0

    def uzavri():
        nonlocal odstavec, posledni_odstavec
        if odstavec:
            o = Odstavec(" ".join(s.strip() for s in odstavec))
            bloky.append(o)
            posledni_odstavec = o
            odstavec = []

    while i < len(radky):
        radek = radky[i]
        s = radek.strip()
        if not s:
            uzavri()
        elif DEFINICE.match(s):
            uzavri()
            klic, text = DEFINICE.match(s).groups()
            while i + 1 < len(radky) and radky[i + 1].startswith("    ") and radky[i + 1].strip():
                i += 1
                text += " " + radky[i].strip()
            if klic in poznamky:
                raise ChybaRukopisu(f"Poznámka [^{klic}] je definovaná dvakrát.")
            poznamky[klic] = text
        elif s.startswith(":::"):
            uzavri()
            obsah = []
            i += 1
            while i < len(radky) and radky[i].strip() != ":::":
                obsah.append(radky[i].strip())
                i += 1
            if i >= len(radky):
                raise ChybaRukopisu("Glosa „::: glosa“ není uzavřená řádkem „:::“.")
            if posledni_odstavec is None:
                raise ChybaRukopisu("Glosa stojí před prvním odstavcem – nemá k čemu patřit.")
            posledni_odstavec.glosy.append("\n".join(obsah).strip())
        elif s.startswith("#"):
            uzavri()
            m = re.match(r"^(#+)\s+(.*)$", s)
            bloky.append(Nadpis(len(m.group(1)), m.group(2).strip()))
        elif OBRAZEK.match(s):
            uzavri()
            m = OBRAZEK.match(s)
            bloky.append(Obrazek(m.group(1), m.group(2), sirka_obrazku(m.group(4))))
        elif re.fullmatch(r"\*[^*].*[^*]\*", s) and bloky and isinstance(bloky[-1], Nadpis) and bloky[-1].uroven == 1:
            bloky.append(Podtitul(s[1:-1]))
        else:
            odstavec.append(s)
        i += 1
    uzavri()
    return bloky, poznamky


def glosa_typst(text: str, poznamky: dict, pouzite: set) -> str:
    odstavce = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    return "[" + "#parbreak()".join(inline(" ".join(p.split()), poznamky, pouzite) for p in odstavce) + "]"


def preved(md: str) -> str:
    """Čistá funkce: text rukopisu → text souboru .typ pro šablonu sablona.typ."""
    bloky, poznamky = rozloz(md)
    pouzite: set = set()
    vystup = ['// VYGENEROVÁNO skriptem md_na_typst.py – needitovat ručně, opravy patří do rukopisu.',
              '#import "sablona.typ": *', ""]
    for b in bloky:
        if isinstance(b, Nadpis):
            znacky = "=" * b.uroven
            vystup.append(f"{znacky} {inline(b.text, poznamky, pouzite)}\n")
        elif isinstance(b, Podtitul):
            vystup.append(f"#podtitul[{inline(b.text, poznamky, pouzite)}]\n")
        elif isinstance(b, Obrazek):
            cesta = "/" + b.cesta.lstrip("/")
            vystup.append(f'#obrazek("{cesta}", {b.sirka_mm}mm)[{inline(b.popisek, poznamky, pouzite)}]\n')
        else:
            glosy = "".join(f"#glosa{glosa_typst(g, poznamky, pouzite)}" for g in b.glosy)
            vystup.append(glosy + inline(b.text, poznamky, pouzite) + "\n")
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

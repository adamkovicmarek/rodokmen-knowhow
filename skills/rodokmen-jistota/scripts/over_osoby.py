#!/usr/bin/env python3
"""Ověří `data/osoby.py` dřív, než ho někdo spustí: smí obsahovat jen data a žádné číslo osoby dvakrát.

Šablona pluginu (`tools/kontrola.py`, `export_web.py`) i `spolecne.nacti_py` soubor vykonávají přes `exec`. Tento skript ho
jen čte jako text (modul `ast`), nic nespouští. Povolené je jen přiřazení na nejvyšší úrovni a uvnitř něj konstanty, seznamy,
n-tice, slovníky a volání `dict(...)` s pojmenovanými argumenty. Zavedeno 5. 11. 2026 – při ruční úpravě se tehdy přepsalo
číslo jedné osoby na číslo jiné a Python by druhou osobu tiše zahodil.

Spouštění: `python3 <SKILL_DIR>/scripts/over_osoby.py --data <projekt>/data` (rc 1 při nálezu, 2 při chybějící složce).
"""
from __future__ import annotations

import ast
import sys

POVOLENE_UZLY = (
    ast.Module, ast.Assign, ast.Name, ast.Store, ast.Load, ast.Constant, ast.List, ast.Tuple, ast.Dict,
    ast.Call, ast.keyword, ast.UnaryOp, ast.USub,
)


def nepovolene(zdroj: str) -> list[str]:
    """Vrátí popisy míst, která nejsou čistá data."""
    strom = ast.parse(zdroj)
    nalezy: list[str] = []
    for uzel in strom.body:
        if not isinstance(uzel, ast.Assign):
            nalezy.append(f"ř. {uzel.lineno}: na nejvyšší úrovni smí být jen přiřazení, je tu {type(uzel).__name__}")
    for uzel in ast.walk(strom):
        radek = getattr(uzel, "lineno", "?")
        if not isinstance(uzel, POVOLENE_UZLY):
            nalezy.append(f"ř. {radek}: nepovolený prvek {type(uzel).__name__}")
        elif isinstance(uzel, ast.Call):
            if not (isinstance(uzel.func, ast.Name) and uzel.func.id == "dict"):
                nalezy.append(f"ř. {radek}: volání jiné funkce než dict(): {ast.unparse(uzel.func)}")
            elif uzel.args or any(k.arg is None for k in uzel.keywords):
                nalezy.append(f"ř. {radek}: dict() smí mít jen pojmenované argumenty")
        elif isinstance(uzel, ast.Name) and isinstance(uzel.ctx, ast.Load) and uzel.id != "dict":
            nalezy.append(f"ř. {radek}: odkaz na jméno {uzel.id} (data nesmí číst proměnné)")
    return nalezy


def opakovane_klice(zdroj: str) -> list[str]:
    """Klíče, které se ve slovníku zapsaném složenými závorkami opakují – Python by tiše nechal jen poslední."""
    nalezy: list[str] = []
    for uzel in ast.walk(ast.parse(zdroj)):
        if isinstance(uzel, ast.Dict):
            videne: set[object] = set()
            for klic in uzel.keys:
                if isinstance(klic, ast.Constant):
                    if klic.value in videne:
                        nalezy.append(f"ř. {klic.lineno}: klíč {klic.value!r} je ve slovníku dvakrát")
                    videne.add(klic.value)
    return nalezy


def main(argv: list[str]) -> int:
    from spolecne import ChybaDat, cti_text, slozka_dat

    try:
        data, _ = slozka_dat(argv)
        zdroj = cti_text(data / "osoby.py")
    except ChybaDat as chyba:
        print(f"CHYBA: {chyba}", file=sys.stderr)
        return 2
    osoby = data / "osoby.py"
    try:
        nalezy = nepovolene(zdroj) + opakovane_klice(zdroj)
    except SyntaxError as chyba:
        nalezy = [f"ř. {chyba.lineno}: chyba zápisu ({chyba.msg}) – zkontroluj na tom řádku a nad ním závorky, uvozovky a čárky"]
    if nalezy:
        print(f"CHYBA: {osoby} není čistý soubor dat – nespouštím ho:", file=sys.stderr)
        print("\n".join(nalezy[:30]), file=sys.stderr)
        return 1
    print(f"{osoby}: jen data, žádné číslo dvakrát.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

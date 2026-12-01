"""Stránka k poslechu ukázek hlasů a čtení výsledku, který z ní uživatel vloží zpět.

Stránka je jeden HTML soubor; mp3 výřezy leží vedle ní. Výběr se ukládá v prohlížeči (localStorage)
a tlačítko „Zkopírovat výsledek“ vyrobí text, který čte `nacti_vysledek`.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from mluvci import NEOSOBY, osoba_klic

OKRAJ_VYREZU = 0.3
_RADEK = re.compile(r"^\s*(\d+)\s+(.+?)\s*$")
_PRAZDNY_JINY = re.compile(r"^\s*\d+\s+jiný:\s*$")
_PREFIX_JINY = "jiný:"
_VOLBY_NAVIC = ["televize / rádio", "víc lidí", "nevím"]


@dataclass(frozen=True)
class Polozka:
    id: int
    nadpis: str
    text: str
    navrh: str | None
    soubor: str
    volby: tuple[str, ...] | None = None  # nastavené: sekce nabídne jen tyto volby, bez pole „jiný“


def vyrez_audio(audio: Path, start: float, konec: float, cil: Path) -> None:
    """Výřez s okrajem 0,3 s na obě strany (začátek nejméně 0), mono, mp3 96 kbit/s."""
    od = max(0.0, start - OKRAJ_VYREZU)
    delka = (konec + OKRAJ_VYREZU) - od
    r = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{od:.3f}", "-t", f"{delka:.3f}",
         "-i", str(audio), "-ac", "1", "-b:a", "96k", str(cil)],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg nevyřízl {audio} ({od:.1f}–{konec:.1f} s): {r.stderr.strip()}")


_CSS = """:root{--bg:#fafaf8;--fg:#1d1d1b;--mut:#6b6b66;--card:#fff;--line:#e3e3de;--acc:#2a5d8f;--on-acc:#fff}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#161615;--fg:#ececea;--mut:#a0a09a;--card:#21211f;--line:#353532;--acc:#7fb0e0;--on-acc:#101010}}
:root[data-theme="dark"]{--bg:#161615;--fg:#ececea;--mut:#a0a09a;--card:#21211f;--line:#353532;--acc:#7fb0e0;--on-acc:#101010}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--fg);font:16px/1.5 -apple-system,system-ui,sans-serif;margin:0;padding:24px 16px}
main{max-width:820px;margin:auto}h1{font-size:22px}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:12px 0}
h2{font-size:17px;margin:0 0 6px}.tx{margin:6px 0;overflow-wrap:anywhere}.navrh{color:var(--mut);margin:4px 0}
.v{display:flex;flex-wrap:wrap;gap:6px 14px}label{cursor:pointer}
.jiny input{font:inherit;width:9em;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:1px 6px}
audio{width:100%;max-width:420px;height:34px}#stav{color:var(--mut)}
button{font:inherit;padding:10px 16px;border-radius:8px;border:1px solid var(--acc);background:var(--acc);color:var(--on-acc);cursor:pointer}
#vys{width:100%;min-height:120px;font:14px monospace;margin-top:10px;background:var(--card);color:var(--fg);border:1px solid var(--line)}"""

_JS = """const KLIC=__KLIC__,TITULEK=__TITULEK__;
const sekce=()=>[...document.querySelectorAll('section')];
const jmeno=s=>{const e=s.querySelector('input[type=text]');return e?e.value.trim():''};
const volba=s=>s.querySelector('input[type=radio]:checked');
function uloz(){const d={};sekce().forEach(s=>{const v=volba(s),t=jmeno(s);if(v||t)d[s.dataset.i]={v:v?v.value:'',t}});try{localStorage.setItem(KLIC,JSON.stringify(d))}catch(e){}stav()}
function stav(){const h=sekce().filter(s=>volba(s)||jmeno(s)).length;document.getElementById('stav').textContent='Vyplněno '+h+' z '+sekce().length+'.'}
try{const d=JSON.parse(localStorage.getItem(KLIC)||'{}');for(const[i,x] of Object.entries(d)){const s=sekce().find(e=>e.dataset.i===i);if(!s)continue;if(x.v){const r=[...s.querySelectorAll('input[type=radio]')].find(e=>e.value===x.v);if(r)r.checked=true}const t=s.querySelector('input[type=text]');if(t)t.value=x.t||''}}catch(e){}
document.addEventListener('change',uloz);document.addEventListener('input',uloz);stav();
function hotovo(){const r=sekce().map(s=>{const v=volba(s),t=jmeno(s);return s.dataset.i+' '+(t?'jiný: '+t:(v?v.value:'-'))});const t=TITULEK+':\\n'+r.join('\\n');document.getElementById('vys').value=t;const nejde=()=>{document.getElementById('stav').textContent='Schránka nejde – zkopíruj text z pole níž.'};try{navigator.clipboard.writeText(t).catch(nejde)}catch(e){nejde()}}"""


def _e(s: str) -> str:
    return html.escape(s, quote=True)


def _js_retezec(s: str) -> str:
    return json.dumps(s, ensure_ascii=False).replace("</", "<\\/")


def _sekce(p: Polozka, volby: list[str], jiny: bool) -> str:
    if p.volby is not None:
        volby, jiny = list(p.volby), False
    radio = "".join(
        f'<label><input type="radio" name="v{p.id}" value="{_e(v)}"> {_e(v)}</label>' for v in volby)
    navrh = f'<p class="navrh">návrh: {_e(p.navrh)}</p>' if p.navrh is not None else ""
    pole_jiny = (f'<label class="jiny">jiný: <input type="text" name="t{p.id}" placeholder="jméno"></label>'
                 if jiny else "")
    return (f'<section data-i="{p.id}"><h2>{_e(p.nadpis)}</h2>'
            f'<audio controls preload="none" src="{_e(p.soubor)}"></audio>'
            f'<p class="tx">„{_e(p.text)}“</p>{navrh}'
            f'<div class="v">{radio}{pole_jiny}</div></section>')


def html_stranky(titulek: str, uvod: str, polozky: list[Polozka], osoby: list[str],
                 klic_uloziste: str, jen_volby: bool = False) -> str:
    """`jen_volby=True`: nabídne jen `osoby` (např. „schválit“ / „zamítnout“) – bez „televize / rádio“,
    „víc lidí“, „nevím“ a bez pole „jiný“."""
    volby = osoby if jen_volby else osoby + _VOLBY_NAVIC
    return _dokument(titulek, uvod, "".join(_sekce(p, volby, not jen_volby) for p in polozky),
                     klic_uloziste, _CSS)


def html_skupin(titulek: str, uvod: str, skupiny: list[tuple[str, list[Polozka]]], osoby: list[str],
                klic_uloziste: str) -> str:
    """Jako `html_stranky`, ale položky po skupinách: před každou neprázdnou skupinou nadpis
    `<h2 class="skupina">`. Položka bez vlastních `volby` nabídne osoby, neosoby a pole „jiný“."""
    volby = osoby + _VOLBY_NAVIC
    telo = "".join(f'<h2 class="skupina">{_e(nazev)}</h2>' + "".join(_sekce(p, volby, True) for p in polozky)
                   for nazev, polozky in skupiny if polozky)
    return _dokument(titulek, uvod, telo, klic_uloziste, _CSS + _CSS_SKUPIN)


_CSS_SKUPIN = "\nh2.skupina{font-size:19px;margin:28px 0 4px}"


def _dokument(titulek: str, uvod: str, telo: str, klic_uloziste: str, css: str) -> str:
    js = _JS.replace("__KLIC__", _js_retezec(klic_uloziste)).replace("__TITULEK__", _js_retezec(titulek))
    return (f'<!doctype html><html lang="cs"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{_e(titulek)}</title><style>{css}</style>'
            f'<main><h1>{_e(titulek)}</h1><p>{_e(uvod)}</p><p id="stav"></p>'
            f'{telo}'
            f'<button onclick="hotovo()">Zkopírovat výsledek</button>'
            f'<textarea id="vys" readonly></textarea></main>'
            f'<script>{js}</script></html>')


def rozdel_vysledek(text: str, id_mluvci: set[int], id_jmen: set[int]) -> tuple[str, str]:
    """Rozdělí výsledek jedné stránky na část mluvčích a část jmen podle čísla řádku „<číslo> <volba>“.

    Řádek s titulkem (první neprázdný, končí dvojtečkou) zůstane v obou částech; prázdné řádky se vynechají.
    Číslo mimo obě množiny i řádek bez čísla je ValueError s číslem řádku."""
    hlavicka: list[str] = []
    mluvci: list[str] = []
    jmena: list[str] = []
    prvni = True
    for cislo, radek in enumerate(text.splitlines(), start=1):
        if not radek.strip():
            continue
        if prvni:
            prvni = False
            if radek.rstrip().endswith(":") and not _PRAZDNY_JINY.match(radek):
                hlavicka.append(radek.strip())
                continue
        m = _RADEK.match(radek)
        if not m:
            raise ValueError(f"Řádek {cislo}: čekám „<číslo> <volba>“, je tam „{radek}“.")
        i = int(m.group(1))
        if i in id_mluvci:
            mluvci.append(radek.strip())
        elif i in id_jmen:
            jmena.append(radek.strip())
        else:
            raise ValueError(f"Řádek {cislo}: číslo {i} na stránce není.")
    return "".join(f"{r}\n" for r in hlavicka + mluvci), "".join(f"{r}\n" for r in hlavicka + jmena)


def nacti_vysledek(text: str, platna_id: set[int], osoby: list[str], jen_volby: bool = False) -> dict[int, str]:
    """Přečte text z tlačítka „Zkopírovat výsledek“; každá chyba je ValueError s číslem řádku.

    `jen_volby=True` (stránka z `html_stranky(…, jen_volby=True)`): platí jen `osoby`, neosoby
    a „jiný: …“ jsou neznámá volba."""
    tvary = {osoba_klic(o): o for o in osoby}
    if not jen_volby:
        tvary.update({osoba_klic(n): n for n in NEOSOBY})
    vysledek: dict[int, str] = {}
    videna: set[int] = set()
    hlavicka_prosla = False
    for cislo, radek in enumerate(text.splitlines(), start=1):
        if not radek.strip():
            continue
        if not hlavicka_prosla:
            hlavicka_prosla = True
            if radek.rstrip().endswith(":") and not _PRAZDNY_JINY.match(radek):
                continue
        m = _RADEK.match(radek)
        if not m:
            raise ValueError(f"Řádek {cislo}: čekám „<číslo> <volba>“, je tam „{radek}“.")
        i, volba = int(m.group(1)), m.group(2)
        if i not in platna_id:
            raise ValueError(f"Řádek {cislo}: číslo {i} mezi ukázkami není.")
        if i in videna:
            raise ValueError(f"Řádek {cislo}: číslo {i} je tam podruhé.")
        videna.add(i)
        if volba == "-":
            continue
        if volba.startswith(_PREFIX_JINY) and not jen_volby:
            hodnota = volba[len(_PREFIX_JINY):].strip()
            if not hodnota:
                raise ValueError(f"Řádek {cislo}: „jiný:“ bez jména.")
        elif osoba_klic(volba) in tvary:
            hodnota = tvary[osoba_klic(volba)]
        else:
            raise ValueError(f"Řádek {cislo}: neznámá volba „{volba}“.")
        vysledek[i] = hodnota
    return vysledek

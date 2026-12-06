#!/usr/bin/env python3
"""Galerie podob stromku příbuzenství pro knihu rodu. Výstup: galerie.html vedle skriptu.

Čtrnáct podob na vymyšlené rodině: osm kreslí přímo tento skill (moduly stromek_jednoduchy a stromek_kartuse,
dají se pustit nad vlastními daty), šest je předloh vzhledu od jiných modelů ve složce predlohy/.
Použití: python3 galerie.py
"""
from pathlib import Path

import stromek_jednoduchy as j
import stromek_kartuse as k

SLOZKA = Path(__file__).parent

# (označení, název, svg, popis, kam se hodí a co nesnese)
STRIDME = [
    ("1", "Jména na lince", j.svisly(j.osoba_linka, "kruhy"),
     "Bez rámečku. Jméno stojí na tenké lince v barvě rodu, pod ní roky. Manželství značí dva propojené kroužky na spojnici.",
     "Nejlehčí na pohled, vejde se i do úzkého místa a neruší text. Nevejde se celé datum ani vztah k autorovi; "
     "u pěti a více dětí vedle sebe linky splývají."),
    ("2", "Tenký rámeček", j.svisly(j.osoba_ramecek, "rovna"),
     "Rámeček jednou linkou 0,25 mm, uvnitř vztah k autorovi drobnými verzálkami, jméno a celá data. "
     "Manželství značí dvojitá čárka (rovnítko), jak se kreslí v rodokmenech.",
     "Nejvíc údajů a nejpřehlednější při víc generacích. Je to několik rámečků na straně – platí-li v knize pravidlo "
     "jednoho rámečku na stranu, počítá se stromek jako jeden celek."),
    ("3", "Okrasný rámeček", j.svisly(j.osoba_okrasny, "kosoctverec"),
     "Rámeček s vykrojenými rohy a vnitřní vlasovou linkou, jméno kapitálkami, pod krátkou linkou data kurzívou. "
     "Manželství značí kosočtverec.",
     "Působí slavnostně, hodí se na úvod kapitoly rodu nebo na rodinný list. Na každé straně by ho bylo moc."),
    ("4", "Vývod zleva doprava", j.vodorovny(),
     "Ležatá podoba pro cestu k předkům: osoba vlevo, vpravo rodiče a prarodiče, jména na lince. Dá se spojit s kteroukoli "
     "podobou jména.",
     "Hodí se tam, kde jde jen o přímé předky jedné osoby. Sourozence neukáže."),
]
KARTUSE = [
    ("5", "Barokní kartuše s mušlí", k.k_barok,
     "Rámeček s vykrojenými rohy a vnitřní vlasovou linkou, nahoře mušle mezi dvěma volutami, dole přívěsek. "
     "Vychází z rytých rodových tabulí 18. století.",
     "Nejbohatší z kreslených kartuší. Ozdoba je nad a pod rámečkem, boky jsou čisté, takže se vedle sebe vejdou "
     "čtyři osoby i znak manželství."),
    ("6", "Klasicistní tabulka s perlovcem", k.k_klasicismus,
     "Rovný rámeček, uvnitř řada perel, nahoře rozeta s vavřínovými snítkami, dole girlanda.",
     "Klidná a slavnostní. Z kartuší má nejméně drobné kresby, takže by měla nejlíp snést zmenšení na 80 mm – v tisku nevyzkoušeno."),
    ("7", "Rolverk – svinuté rohy", k.k_rolverk,
     "Rohy rámečku jsou svinuté do závitů jako okraje kůže na renesančních kartuších starých map; uvnitř vlasová linka, "
     "nahoře a dole kosočtverec.",
     "Výrazný a přitom úsporný na výšku – stromek tří generací je nejnižší ze všech kartuší."),
    ("8", "Medailon s vavřínem a stuhou", k.k_oval,
     "Ovál s vnitřní vlasovou linkou, zespodu ho objímá vavřínový věnec svázaný stuhou.",
     "Portrétní, hodí se k osobě, o které je celá strana. Ovál má méně místa na dlouhé jméno a celé datum."),
]
OBRAZKY = [
    ("9", "Rokoková mušle", "obrazek-rokokova-musle.jpg",
     "Zvlněný obrys s rokaji u každé osoby, osoba strany má kartuši větší a s mušlí; kolem celého stromku okrasný rám."),
    ("10", "Renesanční rolverk", "obrazek-renesancni-rolverk.jpg",
     "Pevné štítky s vykrajovanými rohy, osoba strany má dvojitý obrys; rám ze svinutých pásů."),
    ("11", "Kartuše jen pro manžele", "obrazek-kartuse-jen-pro-manzele.jpg",
     "Kartuši má manželský pár dohromady a osoba strany; sourozenci stojí bez rámečku na společné ratolesti."),
]
VEKTORY = [
    ("12", "Barokní volutová kartuše", "vektor-barokni-volutova.html",
     "Dvojité voluty, akantové cípy a osová korunka. Hodí se k úvodnímu příběhu větve rodu; při častém opakování může "
     "množství závitů přebíjet okolní sazbu."),
    ("13", "Rokoková mušlová kartuše", "vektor-rokokova-muslova.html",
     "Mušle, zvlněný obrys a drobné rokaje, srovnané do souměrnosti. Vynikne na slavnostní rodové stránce; drobné záhyby "
     "mušle jsou ze všech podob nejcitlivější na kvalitu tisku."),
    ("14", "Klasicistní vavřín a stuha", "vektor-klasicistni-vavrin-a-stuha.html",
     "Tabulku obepínají dvě vavřínové ratolesti, nahoře svázané a dole zakončené přehnutou stuhou. Vhodná pro opakované "
     "stromky v knize s klasickou serifovou sazbou; věnec potřebuje po stranách více místa než samotný text."),
]

CSS = f"""
body {{ margin:0; background:#eee; font-family:{j.PISMO}; color:{j.INK}; }}
.list {{ background:#fff; width:190mm; margin:8mm auto; padding:10mm; box-sizing:border-box; }}
h1 {{ font-size:20pt; font-weight:normal; color:{j.ROD}; margin:0 0 3mm; }}
h2 {{ font-size:14pt; font-weight:normal; color:{j.ROD}; margin:0 0 1mm; }}
h2 b {{ font-weight:normal; font-size:22pt; margin-right:3mm; }}
p {{ font-size:10.5pt; line-height:1.45; margin:2mm 0; max-width:165mm; }}
.pro, .mer {{ color:{j.SEDY}; font-size:9.5pt; }}
svg, img {{ display:block; margin:5mm auto 3mm; height:auto; max-width:100%; }}
img {{ width:170mm; }}
img.maly {{ width:80mm; margin:2mm 0 0; }}
iframe {{ width:100%; height:245mm; border:0; }}
"""

UVOD = """<div class="list"><h1>Stromek příbuzenství v knize rodu – galerie podob</h1>
<p>Čtrnáct podob malého stromku (jedna až tři generace), který v knize stojí u příběhu osoby nebo na úvodu kapitoly rodu.
Všechny ukazují vymyšlenou rodinu Novákových. Šířka je 170 mm jako sazba knihy, papír je bílý; v kresbách 1–8 mají linky sílu 0,12 mm (vlasové linky ozdoby) až 0,55 mm (osoba strany).</p>
<p>V podobách 1–8 a 12–14 jsou stejná tři rozlišení: <b>osoba, o které strana mluví</b> (Karel – silnější linka a barva rodu),
<b>nejistý údaj</b> (Marie – přerušovaná linka nebo kurzíva) a <b>ostatní</b>. Obrázkové předlohy 9–11 nejistou osobu neodlišují. Děti jsou zleva podle věku.</p>
<p><b>1–8</b> kreslí skripty tohoto skillu jako vektory (<code>stromek_jednoduchy.py</code>, <code>stromek_kartuse.py</code>) –
dají se pustit nad vlastními daty. <b>9–11</b> nakreslil obrázkový model: jsou to předlohy vzhledu, ne hotová grafika; vybraný
styl se překreslí jako vektor v písmu knihy. <b>12–14</b> nakreslil jazykový model jako SVG podle slovního zadání.</p>
<p class="mer">Vzory: rodokmenová kresba „drop-line“ (potomci pod vodorovnou linkou, manželé spojeni rovnítkem), německé rodové
tabulky se znakem dvou propojených kroužků, ryté rodové tabule 18. století a kartuše starých map.</p></div>"""

casti = [UVOD]
for ozn, nazev, svg, popis, pro in STRIDME:
    casti.append(f'<div class="list"><h2><b>{ozn}</b>{nazev}</h2><p>{popis}</p>{svg}<p class="pro">{pro}</p></div>')
for ozn, nazev, fce, popis, pro in KARTUSE:
    hlavni, detail = k.strom(fce)
    casti.append(f'<div class="list"><h2><b>{ozn}</b>{nazev}</h2><p>{popis}</p>{hlavni}<p class="pro">{pro}</p>'
                 f'<p class="mer">Jedna kartuše zvětšená asi 2,3×:</p>{detail}</div>')
for ozn, nazev, soubor, popis in OBRAZKY:
    assert (SLOZKA / "predlohy" / soubor).is_file(), soubor
    casti.append(f'<div class="list"><h2><b>{ozn}</b>{nazev} <span class="mer">(předloha od obrázkového modelu)</span></h2><p>{popis}</p>'
                 f'<img src="predlohy/{soubor}" alt="{nazev}"><p class="mer">Zmenšeno na 80 mm – tak malý je stromek vedle textu:</p>'
                 f'<img class="maly" src="predlohy/{soubor}" alt=""></div>')
for ozn, nazev, soubor, popis in VEKTORY:
    assert (SLOZKA / "predlohy" / soubor).is_file(), soubor
    casti.append(f'<div class="list"><h2><b>{ozn}</b>{nazev} <span class="mer">(SVG od jazykového modelu)</span></h2><p>{popis}</p>'
                 f'<iframe src="predlohy/{soubor}" title="{nazev}"></iframe></div>')

(SLOZKA / "galerie.html").write_text(
    f'<!doctype html><html lang="cs"><meta charset="utf-8"><title>Stromek příbuzenství – galerie podob</title>'
    f'<style>{CSS}</style><body>{"".join(casti)}</body></html>\n', encoding="utf-8")
print("galerie.html:", len(casti) - 1, "podob")

# Stromek příbuzenství v knize rodu – galerie podob

Malý stromek (jedna až tři generace) stojí v knize u příběhu osoby, na okraji strany nebo na úvodu kapitoly rodu. Tahle složka
drží čtrnáct podob na vymyšlené rodině, aby si uživatel vybral očima, a skripty, které osm z nich kreslí.

| Soubor | K čemu |
|---|---|
| `galerie.html` | všech čtrnáct podob na jedné stránce; otevři ji uživateli v prohlížeči |
| `galerie.py` | sestaví `galerie.html` (`python3 galerie.py` ve složce) |
| `stromek_jednoduchy.py` | střídmé podoby: jména na lince, tenký rámeček, okrasný rámeček, vývod zleva doprava |
| `stromek_kartuse.py` | okrasné ryté kartuše: barokní s mušlí, klasicistní s perlovcem, rolverk, medailon s vavřínem |
| `predlohy/` | tři obrázky od obrázkového modelu a tři SVG od jazykového modelu – předlohy vzhledu |

## Jak vybrat podobu
1. Otevři uživateli `galerie.html` a nech ho vybrat. Popis slovy nestačí – u nás se podoba vybrala až ve třetím kole obrázků
   (5. 12. 2026: první kolo střídmé podoby, druhé rámečky a stuhy, třetí ryté kartuše; z 35 návrhů zůstalo 14).
2. Zeptej se, kde stromek bude: u každého příběhu (pak střídmá podoba 1–4), nebo jen na slavnostních stranách – úvod kapitoly
   rodu, rodinný list (pak kartuše 5–8).
3. Vybranou podobu nakresli. Skript vypíše SVG na výstup:
   `python3 stromek_kartuse.py barok > stromek.svg` (podoby `barok`, `klasicismus`, `rolverk`, `medailon`) nebo
   `python3 stromek_jednoduchy.py linka > stromek.svg` (`linka`, `ramecek`, `okrasny`, `vyvod`). SVG je v milimetrech
   (šířka 170 mm = sazební obrazec šablony) a do rukopisu se vkládá jako obrázek na celou šíři.
4. **Skripty kreslí jeden tvar rodiny:** dva páry prarodičů, pár rodičů a dvě děti. Pro stejný tvar stačí přepsat slovník `OSOBY`.
   Pro jiný tvar (víc dětí, jeden pár prarodičů, jiná hlavní osoba) uprav v modulu tři místa: slovník `OSOBY`, středy `CX`
   s řadami (`Y` nebo `RADA`) a trojice „otec, matka, děti“ ve funkci `svisly()` nebo `strom()`. Vývod zleva doprava má vlastní
   rozložení (slovník `sl` a trojice „dítě, otec, matka“ ve funkci `vodorovny()`). Výška plátna je ve `svisly()` a `vodorovny()`
   pevná (tři řady), čtvrtá generace by se ořízla; `strom()` potřebuje osoby s klíči `"V"` (z ní bere výšku kartuše) a `"P"`
   (spodní řada). Je to předloha kresby, ne nástroj nad daty projektu.
5. Před sazbou zkus stromek zmenšený na 80 mm (šířka vedle textu) a vytiskni jednu stranu doma.

## Co doporučujeme (v tisku zatím nevyzkoušeno)
Podobu jsme vybírali na obrazovce; do sazby knihy kartuše převedená není a zkušební výtisk nemáme. Doporučení níž jsou z kreslení
a výběru, ne z tisku.
- **Tři rozlišení v každé podobě:** osoba, o které strana mluví (silnější obrys, jméno v barvě rodu), nejistá osoba
  (přerušovaný obrys nebo kurzíva) a ostatní. Bez nich stromek jen opakuje jména z textu.
- **Znak manželství jedním způsobem v celé knize:** dva propojené kroužky, rovnítko, nebo kosočtverec.
- **Ozdoba nad a pod rámečkem, boky čisté:** vedle sebe se pak vejdou čtyři osoby a spojnice vstupují do rámečku mimo ozdobu.
- **Vztah k autorovi jen z dat** (číslo osoby ve vývodu), nikdy z hlavy – „praděd“ a „děd“ se v ručně psaném stromku pletou.
- **Ovál a medailon** mají méně místa na dlouhé jméno a celé datum; hodí se k jedné osobě spíš než ke třem generacím.
- **Kartuše nejspíš není na každou stranu.** Stromek tří generací má osm zdobených rámečků; vedle textu běžné strany by sazbu
  přebíjely. Počítáme s kartuší na slavnostních stranách a se stromkem „jména na lince“ jinde – rozhodne zkušební sazba.
- **Tenké linky ozdoby** (vlasové linky 0,12–0,15 mm) jsou pod mezí, kterou pro tisk doporučuje text o knize
  (`znalosti/kniha-rodu.md`, oddíl o kontrastu a tenkých čarách); při zmenšení na 80 mm je čekej jako první, co se ztratí.

## Předlohy od jiných modelů
Obrázkový model nakreslí bohatší ornament než vektor psaný po bodech, ale plete spojnice (dítě připojené k jednomu rodiči,
linka vedoucí doprostřed páru), nejistou osobu neodliší a písmo není písmo knihy. Jeho obrázek je proto předloha: vybraný styl
se překreslí jako vektor.

Modelu mimo vlastní počítač posílej jen vymyšlenou rodinu – a vymysli ji celou, i data. Jiná jména nestačí: náš první vzor měl
vymyšlená jména, ale data odvozená od skutečných příbuzných, a přišlo se na to až při kontrole před sdílením. Rodina v této
složce je proto nová: v kresbách a vektorech jsou data přepsaná a na třech obrázcích jsou roky přemalované (písmo roků se od
původní kresby mírně liší).

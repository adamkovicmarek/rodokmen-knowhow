# Šablony zápisů

## Stavy údajů (povinné u každého údaje)
| kód | význam | osoby (`x.st`, `x.link`) | zápisy (`stav`) | stav šablony u osoby (`st`) |
|---|---|---|---|---|
| `doc` | doloženo (přečteno na snímku matriky) | ano | ano | `doc` |
| `lst` | doloženo listinou (úřední nebo rodinný doklad) | ano | ano | `prob` |
| `evid` | doloženo z evidence hřbitova / sčítání 1930 | ano | ano | `prob` |
| `prob` | pravděpodobné | ano | ano | `prob` |
| `ded` | dedukce | ano | ano | `prob` |
| `kand` | kandidát (zápis existuje, ztotožnění slabé) – **ne do dat**, jen řádek `research_log.md` | ne | ne | – |
| `cizi` | z cizího stromu | ano | ne | `mh` |
| `fam` | od rodiny / rodinný strom | ano | ne | `fam` |
| `spor` | nerozhodnuto, zdroje si odporují | ano | ne | `prob` |

U `prob` napsat proč a co by to vyvrátilo; u `ded` řetěz úsudku; u kandidáta v deníku proč je ztotožnění slabé (jiná manželka, věk,
dům) a film/signaturu, číslo snímku, stranu, polohu zápisu a plné čtení – povýšení na zápis je pak jen stažení snímku a šest kroků.
Cizí strom a rodina jsou vodítko, nikdy doklad.
Tohle je stav osoby a zápisu. **Jistota jednotlivého údaje osoby** (`x.udaje[].u`) je jiná stupnice o sedmi stavech
(`dolozeno`, `precteno`, `nejiste_cteni`, `odvozeno`, `od_rodiny`, `hypoteza`, `rozpor`) – tabulka v `SKILL.md`, oddíl Jistota u každého údaje.

## Zápis do `data/zaznamy.json` (autoritativní seznam nálezů)
```json
{"klic": "obec_druh_kdo_rok", "svazek": "<film>", "snimek": "<číslo v celém filmu>", "druh": "N", "datum": "14. 2. 1810",
 "nazev": "Křest: Jméno, rok", "shrnuti": "* datum, křest datum obec, dům, rodiče", "odkaz": "<ark>", "osoby": [16],
 "nejiste": false, "stav": "doc", "stav_pozn": "", "trida_pramene": "kniha",
 "overeni": {"cteni": 2, "naslepo": true, "kdy": "5. 11. 2026", "kde": "<protokol>"}}
```
`trida_pramene` (u nás povinné od 13. 12. 2026, řídí stav „doloženo“; zápis bez pole skript bere jako knihu): `list` = rodný, oddací,
úmrtní list, výpis, sken zápisu od matričního úřadu (matrika 20. století nalezená v archivu zůstává `kniha`) · `listina` = jiná úřední
listina v rodině (pas, průkaz, vysvědčení, výuční a propouštěcí list, smlouva) · `doklad` = dotazník, posudek, parte,
sčítání, přihláška, odvodní karta, hrob, seznam ztrát, noviny · `kniha` = matrika, gruntovní kniha, soupis, urbář · `rejstrik`
(zápis druhu `I` bez pole skript bere jako rejstřík).
Opis jiného zápisu v knihách (druhá řada matriky, opis do jiné farnosti; na listy se to nevztahuje) nese `"opis_z": "<klíč originálu>"` – opis a originál jsou pro stav
„doloženo“ jeden zápis.
Pole `osoby`, `nejiste`, `stav`, `stav_pozn` a `overeni` jsou naše rozšíření; šablona webu je ignoruje (na web nejdou).
Kekulého číslo: výchozí osoba 1, otec 2n, matka 2n+1. Zápis přidávej přes `python3 -I tools/zapis.py` pluginu.
**Doplnění pole do existujícího zápisu** (`overeni`, `stav_pozn`, `osoby`) vždy
`python3 -I tools/zapis.py zaznamy <klíč> '<json>' --sloucit` – bez `--sloucit` zapis.py položku nahradí celou a ostatní pole zmizí.

## Protokol běhu (`docs/beh-<datum>/NN-nazev.md`)
1. Zadání (film, rozsah snímků, hledaná jména, výstup). 2. Tabulka snímků: snímek → rok/měsíce · počet zápisů · hledaná jména ano/ne.
3. Nálezy: přepis po sloupcích (název sloupce → text), výřez (cesta), odkaz. 4. Negativní rozsahy (co prošlo bez nálezu, se zvětšením ano/ne).
5. Otevřené otázky a doporučení dalšího kroku. 6. Co se nestihlo (poslední prohlédnutý snímek).

## Řádek deníku
```
- <co se hledalo> (film, sn. A–B): <nálezy se stavem>; výřezy N; agenti: K (model); oponentura <předmět>: N nálezů, Z zásadních, X zapracováno, Y zamítnuto (kritik <model>); validace GPT: N zápisů, S shod, X neshod.
```

## Údaj od rodiny (`data/udaje_od_rodiny.md`)
```
## <datum> – <kdo> (<kanál>)
- <osoba>: <co řekl>, stav *od rodiny*; co z toho plyne pro hledání.
```

## Obrazový pramen (`ZDROJE.md` ve složce obrázků)
```
| Soubor | Co zobrazuje | Rok vzniku | Autor / zdroj | URL | Licence |
```
Název souboru `rok_misto-co-zobrazuje_zdroj.jpg`; licence ověřená na stránce souboru; výřez = neretušovaný ořez s uvedenými souřadnicemi.

## Celá strana a původ obrázku (u nás od 1. 11. 2026; plugin to nezná)
Ke každému novému zápisu vedle výřezu i celou stranu knihy (nebo novin) do `strany/<klic>.jpg` a záznam původu do
`data/rozsireni/strany.json`: archiv a město, fond/farnost, druh knihy a roky, signatura nebo číslo filmu, strana v knize,
číslo snímku, přesný odkaz ke stažení, datum stažení. Bez celé strany nejde později ověřit záhlaví ani jinou ruku na téže straně.

## Žádost o doklad z matričního úřadu
Kdo žádá (jméno, datum narození, vztah – vnuk/pravnuk), koho se doklad týká (jméno, datum a místo události, rodiče), co se žádá (rodný /
oddací / úmrtní list, nebo výpis), proč (rodopis – doložení příbuzenství), přílohy (kopie dokladů příbuzenství), kontakt, podpis.
Právní základ: Slovensko zákon 154/1994 Z. z., Česko zákon 301/2000 Sb. (stav 10/2026).

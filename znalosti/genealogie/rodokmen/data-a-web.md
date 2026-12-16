---
tema: Rodokmen s Claude Code – jak máme postavená data, třídění a web
autor: Marek
vytvoreno: 2026-11-14
aktualizovano: 2026-12-16
platnost_do: 2027-05
jistota: vyzkouseno
tagy: [genealogie, rodokmen, data, wiki, markdown, yaml, astro, web, lint, testy]
---

# Jak máme postavená data, třídění a web (stav 14. 11. 2026)

## TL;DR

Za 18 dní se nám rodokmen přestěhoval z několika souborů skillu sarsonj do **wiki: jeden soubor Markdown na jednu věc**
(osoba, obec, dům, povolání, vojenský útvar, desetiletí, pramen). Zápisy z matrik zůstaly v JSON skillu. Web si z toho
skládá stránky sám; osoby, místa a karty se upravují jen ve wiki, zápisy skriptem skillu. Každý údaj o osobě nese **stav** (odkud je)
a **stav jistoty** (jak moc mu věříme; do 11. 12. 2026 číslo 1–7), každé tvrzení v kartách doby **štítek** a každá citace pramene „co dokládá“.
Hlídá to **lint** (kontrola souborů), který při chybě zastaví obnovu webu, a sada **2 013 testů** (poslední zapsaný celý běh 14. 11.: 1 935 prošlo, sada od té doby narostla).
**Verdikt:** pro strom nad ~100 osob a s více sessions najednou se to vyplatilo. Pro malý strom stačí formát skillu
a jeden soubor osob – wiki dělej, až ti začne vadit, že dvě session přepisují tentýž soubor.

| Co | Kolik (14. 11. 2026) |
|---|---|
| osoby přímé linie / boční příbuzní | 171 / 97 (soubor na osobu) |
| zápisy z matrik a dokladů | 265 ze 74 svazků, u každého výřez, celá strana a původ obrázku, přepis u 264 |
| obce a hřbitovy / domy s dějinami | 66 / 19 (stránek domů na webu 92 k 14. 11. – i domy bez vlastní historie, skládané z údajů osob) |
| hesla povolání a stavů / vojenské útvary | 77 / 9 |
| desetiletí a témata doby | 27 + 10 |
| prameny | 300: 108 Wikipedie a 76 webů (vodítko, ne doklad), 36 článků, 24 slovníků, 20 knih, 10 novin, 9 databází, 7 předpisů, 10 ostatních a interních |
| katalog obrázků kontextu (mapy, pohlednice, noviny, skici) | 383 řádků |
| naše skripty / nástroje skillu | 16 400 / 5 100 řádků Pythonu |

## 1. Proč wiki a jak jsme k ní došli

| Kdy | Co bylo | Proč jsme to změnili |
|---|---|---|
| 28.–31. 10. | Tabulka v textu + data skillu vedle sebe | Rozjížděly se; převod na jediný zdroj (data webu) stál jednu noc. **Zdroj pravdy urči první den.** |
| 31. 10.–7. 11. | Data skillu (`osoby.py`, `zaznamy.json`, `svazky.json`, `prepisy.json`) + naše pole `x` u osoby (jemnější stav a jistota, které formát skillu nemá) | 191 osob v jednom pythonovém souboru se špatně upravovalo, dvě session si přepisovaly práci. |
| od 7. 11. | **Soubor na osobu** (`wiki/osoby/*.md`), `osoby.py` se z nich generuje | Úprava jedné osoby = jeden soubor; souběžná práce bez kolizí. |
| 9.–14. 11. | Wiki rozšířená na místa, domy, pojmy, útvary, dobu, prameny; web oddělen od šablony skillu | Podklady pro knihu ležely v tabulkách a kartách bez vazeb; nešlo se zeptat „co všechno víme o tomhle domě“. |

Plugin sarsonj dál dodává **řemeslo**: stahování snímků přes brzdu (skript, který hlídá odstupy a mezipaměť, aby nás archiv nezablokoval), výřezy, zápis zápisu do JSON, kontrolu dat, převod pro web.
Naše je obsah a všechno nad kostrou (víc kódu než má plugin).

## 2. Vrstvy dat

```
web-rodiny/
  data/                     ← formát skillu: zápisy, svazky, přepisy, místa (souřadnice), dokumenty
    zaznamy.json            ← zápis = jedna událost z jedné knihy (klíč, svazek, strana, stav, ověření čtení)
    rozsireni/strany.json   ← původ každé celé strany: archiv, fond, signatura/film, snímek, odkaz, datum stažení
    osoby.py                ← GENEROVANÝ z wiki osob (hlavička + otisk = kontrolní součet obsahu; ruční zásah obnova odmítne)
    osoby_spolecne.py       ← ruční: rody, otevřené otázky, hypotézy (jen data, ne kód – hlídá test)
    research_log.md         ← deník hledání: i negativní výsledky, kandidáti, prošlý rozsah
    STAV.md                 ← fronta: co dál, co čeká na člověka
  vyrezy/  zdroje/  strany/ ← výřez zápisu, záhlaví strany, celá strana (vše v gitu)
  wiki/
    osoby/   mista/   domy/   pojmy/   utvary/   doba/   prameny/
    REJSTRIK.md  K-OVERENI.md          ← generované (needitovat)
    fronta-*.json                      ← co přibylo při souběžné práci a čeká na převod do souboru
kontext/katalog.jsonl       ← (v kořeni projektu) obrázky kontextu: soubor, zdroj, licence, místa (id), pramen
```

### Soubor osoby (vymyšlený příklad)

```markdown
---
id: 37                      # číslo předka (Kekulé: já 1, otec 2n, matka 2n+1), u bočního příbuzného název souboru
n: Jan Novák (1801–1866)
st: doc                     # stav osoby (tabulka v oddílu 3)
r: [lhota_krty_1801, lhota_umrti_1866]   # zápisy, které jsou VLASTNÍ události osoby
zije: ne
stav_k: '2026-11-14'        # kdy byla osoba naposledy celá revidována
udaje:                      # věty se stavem jistoty a zápisy, o které se opírají
- {u: precteno, t: '* 3. 3. 1801 Lhota č. 12', z: [lhota_krty_1801]}
zakl:                       # strukturované údaje – z nich se skládá tahák, mapa, stránky obcí a domů
  narozeni: {datum: '1801-03-03', presnost: den, misto: Lhota, dum: lhota-c12, jistota: precteno, zdroje: [lhota_krty_1801]}
  povolani: [{pojem: chalupnik, od: '1830', jistota: precteno, zdroje: [...]}]
  bydliste: [{misto: Lhota, dum: lhota-c12, radky_domu: [...], jistota: precteno}]
  sluzba:  [{sekce: rakousko, utvar: pesi-pluk-18, jistota: nejiste_cteni, zdroje: [...]}]
---
## Co víme
- Narodil se v [[m:Lhota|Lhotě]] v domě [[d:lhota-c12|č. 12]] jako syn [[o:74|Josefa]]; byl [[chalupník|chalupnik]].

## Poznámka
víme: …
nejisté: rok sňatku čten nejistě (?)
ověřování: čteno třikrát, naslepo 5. 11. 2026
```

- **Odkazy mají předponu podle druhu cíle:** `o:` předek, `s:` boční příbuzný, `z:` zápis, `m:` místo, `d:` dům, `p:` pramen;
  bez předpony je to glosa slovníčku (vysvětlivka povolání po najetí myší). Mrtvý odkaz = chyba lintu.
- **Každý fakt má jedno místo.** Kdo kde bydlel, narodil se nebo vlastnil dům, se píše **jen do souboru osoby**; stránka domu
  i obce si to spočítá. Kde se pramen cituje, se do souboru pramene nepíše – počítá se z citací. Dřívější ruční tabulky
  (osoby domů, domy, slovníček, doba) jsou zmrazené v archivu a nikdo do nich nepíše.
- **Pole `r` nese jen vlastní události osoby.** Zápis křtu dítěte patří do poznámky; jinak ho šablona ukáže jako narození rodiče.
- **Poznámka má tři části se značkou řádku** (`víme: `, `nejisté: `, `ověřování: ` – přesně tak). Bez toho se poznámky
  měnily ve výzkumný deník a čtenář nepoznal, co je výsledek.

### Ostatní soubory wiki

| Druh | Co nese hlavička | Co je v těle |
|---|---|---|
| místo | název, druh (obec, hřbitov), nadřazená obec, farnost, **rok přečíslování domů** a převodní tabulka čísel | Co víme, Co zbývá zjistit, u 12 obcí Dějiny a poměry, Prameny, Pro knihu |
| dům | obec, číslo, soustava číslování, kde je dům dnes, doklad, co chybí | časová osa domu (řádky, na které odkazují osoby) |
| pojem (povolání, stav, matriční a vojenský výraz) | název, skupina (Uhry, Čechy, řemesla, železnice, armáda), krátké heslo „název – výklad“ | karta povolání s prameny a štítky jistoty |
| útvar | název, stav kontroly karty | karta útvaru; vojáci se připojí ze služby v souborech osob |
| desetiletí | události s rokem, přesností, územím, druhem (válka, hranice, sčítání, hospodářství, doprava, společnost, neštěstí) a pramenem | co v té době víme o rodině |
| pramen | název, druh (kniha, článek, slovník, Wikipedie, web, noviny, zákon, databáze, interní), adresy, uložení | volný popis |

**Číslování domů:** obce domy přečíslovávaly (u nás 1811 a 1930). Číslo domu bez roku přečíslování není opora pro
ztotožnění osob; dům proto nese soustavu („před 1930“) a obec rok přečíslování. Kde ho nevíme, stránka domu to napíše.

### Generované soubory a obnova

Jeden příkaz (`obnov.sh`) udělá po řadě: lint wiki → generování `osoby.py`, rejstříku a fronty k ověření → kontrola
osob → **kontrola návaznosti stromu** (rodič mladší než dítě, úmrtí před narozením, číslo předka × pohlaví) → export
našich dat pro web → data šablony. Chyba v kterémkoli kroku obnovu zastaví s hláškou, varování se jen vypíšou.
Generované soubory nesou otisk (kontrolní součet obsahu); když do nich někdo sáhne ručně, obnova to odmítne.

### Lint: chyby a varování

- **Chyba (zastaví):** porušené schéma hlavičky, mrtvý odkaz, žijící × datum úmrtí, rok v hlavičce × přesné datum v údajích,
  povolání bez hesla ve slovníčku, údaj bez zdroje, rodič nebo partner neexistuje, pramen bez jediné citace, citace bez
  „čteno / štítek / dokládá“, obec osoby bez stránky, odkaz na řádek domu, který na ose domu není.
- **Varování (fronta údržby):** osoba narozená před 1926 bez údaje o úmrtí, údaj jen ve větě a ne ve strukturovaných
  údajích, štítek „doloženo“ bez pramene, karta bez proběhlé kontroly, obec bez textu, voják bez útvaru.
- Varování nečistíme naráz; zpracovává je údržbový skill (u nás „zahradník“) po dávkách, se zdrojem u každé opravy.

### Souběžná práce

Běžně jedou 2–3 session nad jedním repem (hledání v archivech, web, kniha). Pravidla, která to udržela:
- obec, dům, pojem, útvar nebo pramen nalezený při jiné práci jde do **fronty** (`fronta-*.json`), ne rovnou do souboru;
  lint frontu zná a odkaz na položku ve frontě hlásí jen jako varování;
- soubory se upravují po jednom nástrojem na přesnou náhradu textu, nikdy přepsáním celého souboru (přepis smaže komentáře
  a cizí rozdělanou změnu);
- commit vždy jen s vyjmenovanými soubory.

## 3. Jak třídíme

| Vrstva | Na čem | Hodnoty |
|---|---|---|
| **Stav osoby / zápisu** | osoba, zápis | doloženo matrikou · doloženo listinou (rodný, oddací, úmrtní list, parte) · evidence hřbitova nebo sčítání · pravděpodobné · dedukce · od rodiny · z cizího stromu · spor. **Kandidát do dat nejde**, jen do deníku s filmem, snímkem, stranou a plným čtením. |
| **Stav jistoty údaje** (do 11. 12. 2026 číslo 1–7) | každý údaj osoby i strukturovaný údaj | doloženo · přečteno · nejisté čtení · odvozeno · od rodiny · hypotéza (smí jmenovat kandidáta) · zápisy si odporují. Pravidla hlídá skript (doloženo jen z listu, dokladu, evidence nebo dvou nezávislých zápisů v knihách podle pole zápisu `trida_pramene`; jediná matrika = přečteno; text s „(?)“ nejvýš nejisté čtení) – [`jistota-a-kontrola.md`](jistota-a-kontrola.md), oddíl 2. |
| **Ověření čtení zápisu** | zápis | počet čtení, zda naslepo, kdy a kde je protokol; na webu u roku značka „3×◦“ |
| **Štítek výkladu** | tvrzení v kartách doby, povolání, obcí | doloženo · dobový kontext · pravděpodobné · domněnka · nevíme |
| **Citace pramene** | každý řádek oddílu Prameny | adresa, kdy čteno, štítek, co přesně dokládá; tvrzení opřená jen o Wikipedii nebo druhou ruku se sama sepíšou do fronty k ověření (u nás 202 tvrzení na 39 stránkách) |
| **Vztah bočního příbuzného** | boční příbuzný | mimo jiné sourozenec · manžel · dítě · tchán · švagr · prarodič manželky · hypotetický sourozenec · nejasný |
| **Zajímavost** | položka zajímavostí | rod, známka 1–3 (překvapí každého / pro rodinu / pro badatele), krátký úvod se stavem údaje; karty na úvodu webu se z toho vyberou samy |
| **Do knihy ne / po souhlasu** | údaj, obrázek | u nás nemanželský původ, obrázky bez licence, hárky sčítání s cizími rodinami |

Dvě rozhodnutí, která se osvědčila:
- **Stav se nepřehání.** „Doloženo“ jen to, co je přečtené na snímku; jinak to na webu vypadá jako doklad.
- **Výjimka pro údaje ze zápisu označeného jako nejistě čtený** (14. 11.; jiné pravidlo než „(?)“ v textu údaje, to dál znamená nejvýš 3): strop jistoty 4 jen tehdy, když nejisté slovo nese ztotožnění osoby;
  nejisté povolání v jinak jasném zápisu jistotu jména nesnižuje.

## 4. Co sbíráme a odkud

| Druh | Odkud | Co ukládáme |
|---|---|---|
| matriky narozených, oddaných, zemřelých; rejstříky | ARON (SOA Hradec Králové), FamilySearch (Slovensko, Uhry) | celou stranu, výřez zápisu a záhlaví, rámeček čteného místa, přepis po sloupcích, překlad, původ obrázku |
| rodinné listiny | rodina, matriční úřady (doslovné výpisy) | sken, stav „listinou“; údaje o jiných osobách v listině bereme jako psané z paměti |
| sčítání 1869–1921, soupisy | ARON (okresní úřady), slovakiana.sk | hárek domu; cizí rodiny na hárku nejdou do knihy |
| mapy, skici katastru 1841, vojenská mapování | ČÚZK, Arcanum (jen ručně) | výřez s domem, vazba na obec a dům |
| noviny, seznamy raněných a ztrát | Kramerius (přes prohlížeč), Hungaricana | celou stranu, pramen ve wiki |
| hroby | evidence hřbitovů | stav „evidence“; nájemce hrobu je žijící – nikam ven |
| vojáci | VÚA, kartotéky legionářů, seznamy ztrát | služba ve struktuře (útvar, období, jistota), karta útvaru |
| lodní seznamy, americké prameny | Ellis Island, Brémy, sčítání USA | viz [`usa-vystehovalci-a-lode.md`](usa-vystehovalci-a-lode.md) |
| kontext doby a míst | knihy obcí, odborné články, Wikipedie (jen jako vodítko) | karta se štítky a citacemi |
| rodinné vyprávění | rozhovor s rodinou | stav „od rodiny“, nikdy jako doklad |

Jak to sbíráme, popisuje [`postup.md`](postup.md). Zápis nálezů jde od 5. 11. **po malých dávkách**: každou dávku
oponuje kritik (jiný agent bez kontextu autora) a teprve další dávka zapracuje jeho nálezy; nové zápisy procházejí
čtením naslepo. Rozhoduje čerstvý kontext kritika, ne jiný model (u nás píše i oponuje Opus). V deseti dávkách 13.–14. 11. našel kritik tři zabijáky (chyby, které by šly do dat jako špatný údaj),
mimo jiné rozpor věku zahlazený do jednoho data a sňatek vedený jako „doloženo“ místo „pravděpodobné“.

## 5. Web

- **Astro + Pagefind (hledání) + Leaflet (mapa)**, vznikl ze šablony skillu sarsonj. Od 10. 11. 2026 jsou **stránky
  a vzhled naše** a upravují se přímo; nástroje a návody skillu bereme od autora dál skriptem aktualizace. Autorovy změny
  webu si jen zapisujeme jako inspiraci (převzít ano / ne).
- **Logika je v Pythonu, Astro jen vypisuje.** Každý náš pohled dostane data z jednoho exportu (`rozsireni.json`);
  kresby (vějíř, osa života) vznikají jako SVG už v exportu. Neznámý odkaz, osoba nebo útvar export zastaví.
- **Stránky (1 378 vygenerovaných, 14. 11. 2026):** předek se „taháky“ (narození až bydliště se značkou jistoty), Co víme, Co je
  nejisté a co hledáme, malý rodokmen, časová osa života s událostmi doby; boční příbuzný; zápis s výřezem; obec; dům
  s časovou osou obyvatel; heslo slovníčku; vojenský útvar; téma doby; pramen; Osa životů všech předků; Vojáci;
  Co hledáme; Deník hledání jako tabulka se sloupcem osob a míst; mapa; hledání s filtrem podle druhu stránky.
- **Pravidla, která držíme u každého pohledu:** test „sestaví se a ukazuje N položek z dat“; měření na šířce telefonu
  390 px (stránka nesmí přetékat; největší průchod 0 přetékajících z 453 stránek); srovnání sestaveného webu před a po větší změně
  (nečekané změněné soubory = zastavit); interní cesty k souborům se po sestavení z HTML odstraní.
- **Soukromí:** web běží jen lokálně (náhled na počítači), repozitář nemá vzdálené úložiště. Zveřejnění, které skill
  nabízí, nespouštíme.

## 6. Co nás to naučilo (kontrola 14. 11. 2026)

Po týdnu stavby jsme celé dílo nechali zkontrolovat čtyřmi kritiky (data, struktura, web, kniha). Strom bez chyby
návaznosti, žádný z 61 715 vnitřních odkazů webu mrtvý. Slabá místa:

- **Tatáž informace o osobě byla vedená třikrát** (strukturované údaje, věty s jistotou, věty „Co víme“) a časová osa
  osoby se skládala z vět. Oprava bydliště změnila stránku obce, ale ne osu života. → Události osoby z jednoho zdroje.
- **Nový tvar dat dostal stránky, ale ne ostatní čtenáře** (nástroje knihy, kontrolu stromu). Podle zdroje vycházelo
  9, 13, nebo 16 vojáků. → Ke každé změně tvaru dat seznam všech, kdo ten tvar čtou.
- **Vazby byly jednosměrné:** zápis neukazoval polovinu osob, kterých se týká (262 z 526 vazeb).
- **Kniha neměla z čeho skládat kapitoly:** žádná osoba, obec ani obrázek neměly vazbu na kapitolu. → Soubor kapitol
  a skript „balíček kapitoly“, který vypíše všechno k jedné kapitole včetně zakázaných údajů.
- **Vlastní pravidla bez testu se nedodržela:** 97 ze 133 zápisů před rokem 1850 nemělo zapsané čtení naslepo
  (u části proběhlo a jen se nezapsalo). Co nemá test, za týden neplatí.
- **Šest etap webu se stavělo bez prohlídky nad náhledem.** Prošlo to, ale při odmítnutí by se přepisovalo všech šest.
  → Po každé viditelné změně krátká prohlídka, další etapa až potom.

## 6b. Co přibylo 15.–23. 11. 2026

Stav 23. 11. 2026: **204 osob přímé linie a 378 zápisů** (14. 11.: 171 a 265).

### Události osoby z jednoho zdroje
Na kontrolu 14. 11. (tatáž informace třikrát) jsme odpověděli tak, že **roky života, sňatky, bydliště, povolání a vojenská služba
se odvozují jen ze strukturovaných údajů** a čte je odtud všechno: osa životů, časová osa osoby, stránky obcí a domů, balíček
kapitoly knihy, lint, kontrola stromu i export GEDCOM. Věty a pole roku jsou už jen záloha. Věty „Co víme“ jsme pak přepsali u všech
171 tehdejších předků tak, aby neopakovaly přehled údajů (659 → 507 vět; zůstávají rodiče, okolnosti, citace, rozpory). Každá
z deseti dávek prošla kritikem.

### Kontrola dat ve větách
- **Měření před stavbou (17. 11.):** ve větách „Co víme“ bylo 128 úplných dat, 119 z nich nesedělo s údajem osoby. Pravidla výjimek
  (datum zápisu osoby, datum příbuzného, datum z deníku, datum naší práce) pokryla 111, zbylých 8 doplnily řádky deníku.
- **Kritik našel zásadní slabinu první verze návrhu:** kontrola „datum ve větě = údaj“ by na opravy dat zabrala jen u 4 z 20 skutečných
  změn a hlídá 128 z asi 2 900 úplných dat v textech. Proto k ní přibyl **výpis dopadu změny** (níž).
- **Co dnes zastaví obnovu:** úplné datum ve větě bez dokladu (údaj osoby, zápis, deník) a údaj s datem na den, jehož zdroj takové
  datum nenese. Kandidát, který do dat nesmí, ale jeho datum ve větě stojí, má na konci věty „(deník ř. N)“ a řádek N deníku to datum nese.
- **Výpis dopadu změny po každé dávce:** skript porovná data před dávkou a po ní a vypíše všechna místa, kde se změněný údaj objevuje.
  Každé místo se opraví, nebo se napíše, proč platí dál; kritik dávky dostane výpis jako kritérium. Obnova se kvůli výpisu nezastavuje.
- Kontrola návaznosti stromu bere roky taky ze strukturovaných údajů, s tolerancí podle přesnosti (rozpětí, „asi“, „před“, „po“);
  „† po 1850“ je dolní mez, ne rok úmrtí.

### Kolize klíče, skeny a seznamy
- **Kolize klíče zápisu:** stejnojmenní v jednom roce dostanou jiný klíč; před zápisem se ověří, že klíč neexistuje. Nástroj skillu
  s přepínačem slučování nevaruje vůbec, takže by tiše přepsal cizí zápis ([`postup.md`](postup.md), Co vždy uložit k nálezu).
- **Skeny od rodiny:** originály TIFF v projektu mimo git (velikost), číslo skenu v názvu souboru zachované, otisk MD5 po kopii,
  `ZDROJE.md` ke složce. Do dat jde výřez, celá strana, přepis a původ jako u matriky; kvalitnější sken nahrazuje fotku z mobilu.
- **Nové ruční seznamy vedle deníku hledání:** seznam nenalezeného se stupněm ověření 0–3 (co se hledalo, čím, co na tom visí, jak
  zkusit jinak – [`postup.md`](postup.md), oddíl 2) a seznam údajů od rodiny s datem rozhovoru a mluvčím
  ([`rozhovory-s-rodinou-nahravky.md`](rozhovory-s-rodinou-nahravky.md)).
- Originály celých stran (plné rozlišení) ukládáme do projektu mimo git; zmenšené strany pro web zůstávají v gitu.

## 7. Jak začít, když to chceš taky

1. Začni formátem skillu sarsonj. Zdroj pravdy (data webu) urči první den.
2. Stav osoby a zápisu zaveď hned; stav jistoty údajů (podle druhu pramene, ne podle počtu čtení) aspoň u nových osob.
3. Soubor na osobu, až budeš mít ~100 osob nebo dvě session najednou. Převod udělej skriptem, s testem, že generovaný
   soubor sedí znak po znaku se starým.
4. Lint pusť do obnovy webu od prvního dne wiki – chyby zastavují, varování jsou fronta.
5. Místa a domy převeď, až budeš chtít stránky obcí; pojmy, doba a prameny až pro knihu.
6. Každý nový pohled webu: data v Pythonu, test, šířka telefonu.

## Otevřené otázky

- ~~Zda věty „Co víme“ generovat ze strukturovaných údajů, nebo je dál psát ručně.~~ Rozhodnuto 16.–17. 11.: věty píšeme ručně, ale
  neopakují údaje; události osoby se skládají jen ze strukturovaných údajů (oddíl 6b).
- Jak web převede celé strany matrik (280 souborů) – zatím nejsou na webu, jen v repozitáři.

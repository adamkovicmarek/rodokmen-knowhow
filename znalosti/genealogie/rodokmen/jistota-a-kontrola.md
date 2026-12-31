---
tema: Rodokmen s Claude Code – stavy údajů, stavy jistoty a kontrola
autor: Marek
vytvoreno: 2026-11-05
aktualizovano: 2026-12-31
platnost_do: 2027-11
jistota: vyzkouseno         # stupnice 1–7 na celém stromu od 6. 11. 2026, sedm pojmenovaných stavů podle zdroje od 13. 12. 2026
tagy: [genealogie, jistota, dukazy, kontrola, oponentura]
---

# Stavy údajů, stavy jistoty a kontrola

## 1. Stav osoby a zápisu

Skill sarsonj zná u osoby jen „doloženo" a „pravděpodobné". To nám nestačilo, vedeme jemnější stav ve vlastním poli:

| Stav | Význam | Poznámka |
|---|---|---|
| doloženo | přečteno na snímku matriky, s odkazem na snímek | nikdy se nepřehání: „doloženo" jen když je zápis v datech |
| doloženo listinou | úřední nebo rodinný doklad (rodný, oddací, úmrtní list, parte, kádrový dotazník) | údaje o jiných osobách v listině psal vyplňující z paměti |
| doloženo evidencí | evidence hřbitova, sčítání 1930 | |
| pravděpodobné | shoda jména a doby bez přímého dokladu | vždy s poznámkou proč |
| dedukce | odvozeno z jiných údajů | |
| kandidát | zápis existuje, ztotožnění slabé | **ne do dat**, jen řádek deníku: film, snímek, strana, souřadnice, plné čtení |
| od rodiny | vyprávění, rodinný strom; osoba z parte nebo listiny uložené v rodině | parte uložené v rodině dokládá příbuzného (otevřené je jen, jaké příbuzenství); stav jistoty „od rodiny“ nese jen to, co rodina skutečně řekla |
| cizí strom | Smart Match, stromy jiných lidí | jen vodítko, nikdy doklad |
| sporné | zdroje si odporují | otevřená otázka na stránce „Co hledáme" |

Nejisté čtení se značí „(?)", nečitelné „[…]". Nic se nedomýšlí.

## 2. Jistota u každého údaje: sedm stavů podle zdroje

Osoba nese seznam údajů (narození, dům, rodiče, povolání…), každý se stavem jistoty a seznamem zápisů, o které se opírá.
Do 11. 12. 2026 jsme psali číslo 1–7 (stupnici jsme převzali z jiného rodokmenového projektu a upravili); od 12. 12. píšeme
název stavu (kód do dat, název do vět). Starší odstavce níž čísla ještě nesou –
převod: 1 = doloženo · 2 = přečteno · 3 = nejisté čtení · 4 = odvozeno · 5 = od rodiny · 6 = hypotéza · 7 = zápisy si odporují.

| Stav | Kdy |
|---|---|
| doloženo | údaj stojí v úředním listu (rodný, oddací, úmrtní list, výpis z matriky i opis), v jiné úřední listině v rodině, v dokladu psaném lidmi nebo v evidenci (dotazník, parte, sčítání, hrob, seznam ztrát, noviny) – i jediném; nebo ho shodně říkají **dva nezávislé zápisy v knihách** |
| přečteno | stojí v **jednom** zápisu v matrice, gruntovní knize, knize smluv, soupisu nebo urbáři – i když je čtení bez chyby |
| nejisté čtení | v zápisu je, ale sporné je čtení právě té hodnoty |
| odvozeno | rok z věku, ztotožnění osoby, úsudek z jiných údajů |
| od rodiny | vyprávění, rodinný strom – jen to, co rodina skutečně řekla |
| hypotéza | návrh k ověření; smí jmenovat kandidáta i s datem a domem |
| zápisy si odporují | např. dům 13 ve dvou zápisech, dům 14 ve třech; rozpor křtu a věku o 2 roky a víc |

Pravidlo sepsal uživatel 13. 12. 2026 po dvou chybách řídící konverzace v jednom dni: nejdřív snížila údaje z rodných listů
(„jen opis“) – to uživatel vrátil, list dokládá sám i jako opis; v noci naopak vlastním výkladem zvedla na „doloženo“ 2 566 údajů,
z nich 2 153 jen z matrik, z toho 1 322 z jediného zápisu. Tu část uživatel odmítl, zvýšení z listů a dokladů pravidlo potvrdilo.
Jediná matrika je od té doby vždy „přečteno“. **Rozpory** se řeší podle váhy pramene: list má přednost před dotazníkem, parte a sčítáním (údaj
zůstane doložený a dostane větu „v … je jinak, pravděpodobně chyba“); proti zápisu v knize platí list jen pro událost, kterou sám
osvědčuje; při stejné váze dva proti jednomu, jinak „zápisy si odporují“. Plné znění s pořadím řádků je ve skillu
[`rodokmen-jistota`](../../../skills/rodokmen-jistota/SKILL.md), oddíl Jistota u každého údaje.

**Převod dat podle zdroje (13. 12. 2026 odpoledne):** 2 618 údajů posoudili pomocníci podle přepisů zápisů, 299 údajů s jediným
zápisem stroj a 37 srovnáním s týmž údajem jinde; čtyři oponentury s 19 zásadními nálezy, všechny opravené.

| Stav | Před | Po |
|---|---|---|
| doloženo | 3 231 (před nocí 13. 12. 491, po nočním zvýšení 3 057) | 1 375 |
| přečteno | 122 | 1 934 |
| odvozeno | 2 014 | 2 044 |
| nejisté čtení | 466 | 497 |

Ostatní stavy se změnily nejvýš o jeden údaj. Výklady, které jsme k pravidlu přidali sami: sporné čtení se nepočítá jako druhý
zápis; víc dokladů téhož pisatele je jeden hlas; den narození a den křtu jsou dva údaje a dům má vlastní stav; rodiče mají stav
slabšího z obou; dva zápisy téže knihy jsou nezávislé až s odstupem pěti let podle celých dat.

**Pravidlo opisu (11. 12. 2026, platí jen pro zápisy v knihách):** opis potvrzuje čtení, ne událost. Druhá řada matriky, opis do
jiné farnosti nebo novější kniha přebírající starší je s originálem **jeden** zápis (u nás pole `opis_z` s klíčem originálu).
Na listy se nevztahuje: 12. 12. jsme kvůli opisu snížili i údaje z rodinných listin (rodný list dítěte opisuje rodiče z dokladů)
a uživatel to 13. 12. vrátil – úřední list dokládá sám, i jako opis. Plošné pravidlo „dvě listiny nikdy“ jsme zkusili už 12. 12.
a vrátili – shodilo by 37 údajů včetně nezávislých (povolání, bydliště, manžel).

Co hlídá stroj (skript `jistota_udaju.py` ve skillu [`rodokmen-jistota`](../../../skills/rodokmen-jistota/), porušení zastaví export webu):
- „doloženo“ cituje zápis třídy list, listina nebo doklad (pole zápisu `trida_pramene`), nebo dva zápisy v knihách z **různých
  svazků nebo s odstupem aspoň 5 let**; rejstřík a opis (`opis_z`) se do dvojice nepočítají,
- „přečteno“ cituje aspoň jeden zápis, „zápisy si odporují“ aspoň dva,
- text s „(?)" není „doloženo“ ani „přečteno“,
- číslo staré stupnice skript odmítne s návodem k převodu.

Co stroj nepozná: „doloženo“ opřené o zápis, kde je právě ten údaj čten nejistě, nebo o druhý zápis, který nenese přesné datum,
jen věk. Oponent takových našel 6 ze 72 údajů, které první
větev tehdy měla (dnes 76); pomohl vždy další, čistý zápis. Proto úrovně přidělujeme podle přepisu (skript `podklad_jistot.py` vypíše přepisy
zápisů osoby), ne podle poznámky u osoby, a oponent je prochází řádek po řádku.

**Celý strom (noc 5.–6. 11. 2026):** 100 osob, 965 údajů, přidělováno v 11 dávkách po zhruba deseti osobách; každou dávku
oponoval kritik (celkem 100 nálezů, z toho 4 zásadní, mezi nimi nerozhodnuté povolání „pekaře" × „sedláka", neúplný průchod křtů
jednoho roku, místo narození). Rozhodnutí z běhu tehdy: rodiče uvedení v listině, kterou vydal matriční úřad z matriky, mají
úroveň 2 (přečteno), ne 5 (od rodiny); od 13. 12. 2026 platí silněji – úřední list dokládá i rodiče, které jmenuje (doloženo).

Zkušenosti ze zkoušky na první větvi (8 osob, 76 údajů: 18 potvrzených druhým zápisem, 25 z jednoho zápisu, 12 nejistě
čtených, 12 odvozených, 9 hypotéz):
- Původní jednička „ověřeno nezávislým druhým čtením" byla moc měkká – tři čtení téhož výřezu se nám shodla na téže chybě
  (viz [`cteni-a-ocr.md`](cteni-a-ocr.md), oddíl 3). Jednička je až jiný zápis jinou rukou nebo pramen jiného druhu.
- Stupnici chyběla úroveň „zápisy si odporují", přidali jsme sedmičku.
- Na webu je u osoby blok „Jak jisté jsou údaje" a u zápisu počet čtení (kolikrát a zda naslepo).

**Co přibylo 9.–14. 11. 2026:**
- **Jistota i u strukturovaných údajů.** Každá osoba (9. 11. všech 200, dnes 268) má strukturované údaje – narození, křest,
  sňatky, úmrtí, hrob, rodiče, povolání, bydliště, vojenská služba – a každý nese stav jistoty (tehdy číslo 1–7), zdroje a případnou poznámku.
  Z nich se skládá „tahák“ nahoře na stránce osoby, stránky obcí a domů i seznam vojáků. Dávky po zhruba 13 osobách,
  každou oponoval kritik: 110 nálezů, z toho 14 zásadních, vše zapracováno.
- **Na webu** od 12. 11. místo samostatného bloku: „Co víme“ se značkou jistoty u každého údaje, „Co je nejisté a co hledáme“
  a sbalená „Poznámka badatele“. Značka jistoty jen u údaje, ne u vět poznámky – jinak jí byla půlka stránky.
- **Výjimka pro údaje ze zápisu označeného jako nejistě čtený** (rozhodnutí 14. 11.; „(?)“ přímo v textu údaje dál znamená nejvýš „nejisté čtení“): strop „odvozeno“ platí, jen když nejisté slovo nese ztotožnění
  osoby. Nejistě čtené povolání v jinak jasném zápisu nesnižuje jistotu jména a data.
- Jak to celé drží pohromadě (soubory, lint, web): [`data-a-web.md`](data-a-web.md).

**Co přibylo 15.–23. 11. 2026:**
- **Jednička jen z nezávislých dokladů.** Rejstřík z knihy, vlepený výpis, tři čtení téhož výřezu a kruh (zápis nalezený podle
  pramene A a pak pramenem A „potvrzený“) druhým dokladem nejsou. Od 13. 12. 2026 to celé nahradilo pravidlo podle zdroje (výš):
  úřední list, i opis, dokládá sám; dvojici tvoří jen dva nezávislé zápisy v knihách.
- **Parte a listiny uložené v rodině mají velkou váhu.** Rodina neschovává parte cizích lidí: osoba z rodinného parte je přímý nebo
  nepřímý příbuzný a data, věk a jména pozůstalých z parte jsou doložené listinou. Otevřené zůstává jen, jaké příbuzenství to přesně je.
- **Údaje z rozhovorů s rodinou:** „od rodiny“ jen pro to, co mluvčí řekl; vývod z výpovědi je odvozeno nebo hypotéza; dohad
  mluvčího („asi“, „myslím“) je hypotéza s tím, čí dohad to je. Podrobně [`rozhovory-s-rodinou-nahravky.md`](rozhovory-s-rodinou-nahravky.md).
- **Kdo rozhoduje sporná čtení písma** (od 22. 11. 2026): člověk nad stránkou v prohlížeči – výřez s rámečkem, zvětšenina, poloha na
  straně, srovnávací tvary písmen, náš názor a co četl který model. Kde si je jistý, dá verdikt a ten se zapíše s poznámkou „rozhodl
  člověk, ne znalec písma“ vedle čtení modelů; kde neví, spor zůstává. Kritik spory čtení nerozhoduje (oddíl 3).
  **Od 29. 11. 2026 dostává k místům i názory dalších čtenářů s doporučením:** nejdřív se oddělí spory, které rozhodne jiný doklad
  (7 z 61), zbytek nese sílu doporučení silné / slabé / žádné (8 / 31 / 15 z 54) a větu, co se v datech změní. Doporučení je rada;
  přejmenování osoby a sloučení při ztrátě předků (stejný pár ve dvou větvích stromu) jen po verdiktu člověka. Postup:
  [`skills/rodokmen-jistota/reference/sporna-mista.md`](../../../skills/rodokmen-jistota/reference/sporna-mista.md).
- **Komise tří modelů (od 13. 12. 2026, na výslovné rozhodnutí uživatele před uzávěrkou prvního vydání):** tři silné modely,
  z toho jeden jiného výrobce, hlasují nad kartou sporného místa a rozhodnou, co se píše; přejmenování, sloučení, odpojení
  a nový předek jen 3 : 0. Rozhodnutí není doklad a stav jistoty nezvedá; uživatel ho může zvrátit. V jednom běhu 666 rozhodnutí,
  data změnilo 174. Shoda modelů nad stejným podkladem není nezávislé ověření – chyba v podkladu karty projde všemi třemi.

### Cizí stromy (MyHeritage): od 27. 11. 2026 fronta k ověření, ne hypotézy u osoby

Do 27. 11. 2026 jsme shody s cizími stromy zapisovali jako údaje **úrovně 6 (hypotéza)** přímo u osoby (první kolo 6.–7. 11.:
43 osob se 122 shodami → 24 nových údajů u 14 osob). Tenhle postup jsme opustili: návrh z cizího stromu jde do **fronty k ověření
v matrikách** a do dat až přečtený zápis; dřívější hypotézy úrovně 6 jsme vrátili do fronty taky. Stromy se navzájem opisují,
takže počet stromů se stejným údajem není počet dokladů. Co odporuje doloženému zápisu, se nezapisuje a vede se jako chyba cizího
stromu. Postup, čtení shod v prohlížeči a změřený výtěžek: [`myheritage-shody.md`](myheritage-shody.md).

## 3. Kontrola po každé dávce

1. **Kontrola dat skillu** sarsonj (formát, odkazy, výřezy).
2. **Kontrola návaznosti stromu** (`kontrola_stromu.py` ve skillu): Kekulého čísla a pohlaví (sudé číslo muž, liché žena),
   věk rodičů při narození dítěte (mladší 15, matka starší 60, otec starší 75), rodič zemřelý před narozením dítěte,
   dítě před sňatkem rodičů (jen upozornění), odkazy osoba ↔ zápis, slovo „doloženo" u nedoloženého stavu.
   Vrací chybový kód, takže jde zařadit do automatického běhu.
   **Kontrola souboru stromu podle častých chyb cizích stromů (2.–3. 12. 2026):** při nahrání stromu na web, který stromy
   porovnává a hlásí nesrovnalosti, jsme dostali seznam, který naše kontrola exportu (GEDCOM) neznala. V projektu jsme ji rozšířili
   ve třech vrstvách: **chyby, které soubor nepustí ven** (jméno osoby zapsané v poli místa, pohlaví proti tvaru příjmení),
   **upozornění, která se jen čtou** (sňatek před 18. rokem, stejnojmenní sourozenci, dítě před sňatkem rodičů) a **testy exportu**
   (místo nese stát, sňatek neztratí partnera). Upozornění vyšlo 25; u stejnojmenných sourozenců z nich vzniklo pravidlo ve skillu
   (`reference/cteni-zapisu.md`, Stejnojmenný sourozenec). Od verze 1.5.0 (31. 12. 2026) je dělá i skript
   `kontrola_gedcom.py` ve skillu, jen jméno v místě a pohlaví proti příjmení jsou v něm upozornění (cizí strom mívá jiná pravidla
   zápisu než náš); testy exportu jsou svázané s naší strukturou dat a sdílené nejsou.
3. **Test, že osoby nikdo nepřepsal:** při ruční úpravě `osoby.py` se přepsalo číslo následující osoby (426 → 423)
   a osoba by tiše zmizela. Chytil to test rozsahu; dnes skript hlídá opakovaná čísla před každou obnovou webu.
4. **Oponentura agentem s čerstvým kontextem** (do 10. 11. 2026 jsme chtěli jiný model než autor dávky; zrušeno – rozhoduje
   kontext bez autorových úvah, kritik smí být stejný model, nikdy slabší), se zadáním „najdi, co je špatně", ne „zkontroluj". Je součást zápisu dávky,
   ne volitelný krok. U ztotožnění se ptá: sedí manželka, věk a dům? Je číslo domu ze stejné číselné řady?
5. **Doplňkové kolo** (sčítání, mapy, kniha obce, tisk, legie, hřbitov, vystěhovalci) – viz [`postup.md`](postup.md).
6. **Výpis dopadu změny** (od 17. 11. 2026): skript porovná data před dávkou a po ní a vypíše věty, stránky obcí a domů, kde se změněný
   údaj objevuje; každé místo se opraví, nebo se napíše, proč platí dál. Kontrolu „datum ve větě odpovídá údaji“ samu o sobě jsme
   změřili jako slabou: na opravy dat by zabrala jen u 4 z 20 skutečných změn ([`data-a-web.md`](data-a-web.md), oddíl „Kontrola dat ve větách“).

### Co po revizi 24. 11. 2026 hlídá stroj místo kritika
Kritik na silném modelu našel od 18. 11. zásadní chybu nejméně v 8 z 21 oponentur dávek, takže oponentura zůstává u každé dávky.
Většinu ostatních nálezů ale tvořily dva druhy, které jde hlídat strojem: úroveň 1 bez dvou nezávislých zápisů a opora vedená níž,
než data dovolují. Proto:
- **rejstřík se nepočítá jako nezávislý doklad úrovně 1** (dnes: rejstřík sám „doloženo“ nedá) – je to opis téže knihy (kontrola našla 12 z 526 údajů úrovně 1, 11 jsme snížili na úroveň 2 a u jednoho doplnili druhý doklad);
- **zápis, který necituje žádná osoba, zastaví obnovu dat** (jmenovité výjimky s důvodem);
- **úplnost dávky podle protokolu** a výpis výsledků pomocníků, které nejsou v deníku, je povinný krok konce dávky.

Čtení naslepo u zápisů před rokem 1850 končí sporem ve 204 případech a shodou ve 49: spor je pravidlo, ne signál. Čtenář naslepo
čte kurentová příjmení jinak skoro vždy a rozhodují rejstříky a druhé zápisy. Návrh z revize, zatím nezavedený: značit u sporu
jeho druh (pravopis / jméno nesoucí ztotožnění / věcný – datum, dům, vztah) a uživateli a kritikovi předkládat jen druhé dva. Sporná místa rozhoduje uživatel nad stránkou
v prohlížeči (výřez s rámečkem, zvětšenina, srovnávací tvary téže ruky, co četl který čtenář); verdikt se zapisuje s poznámkou, že
rozhodl člověk, ne znalec paleografie.

### Zadání kritika oběma směry (revize 23. 11. 2026)

Kritik nám shodil oporu „parte je uložené v rodině“ jako nic nerozlišující a my ji při zapracování vyřadili celou. Námitka platila
jen napůl: parte nerozhodne, **které** příbuzenství to je, ale silně dokládá, **že** jde o příbuzného. Inventura všech oponentur
nad daty (čísla sečetl skript pomocníka, jsou přibližná; ručně přečteno asi 15 protokolů a 5 zadání) ukázala systémovou příčinu:

| Co jsme zjistili | Číslo |
|---|---|
| zadání kritika nad daty | 154; 46 s výslovným kritériem proti přehánění, **jediné** se ptalo, zda něco není podceněné |
| nálezy kritika nad daty | asi 790; zamítnuto 19 (10 z nich v jediném běhu) – co navrhl snížit, se snížilo |
| čtení písma, ve kterém se kritik otočil (čte se znalostí všech předchozích čtení) | 4 |

Opačná chyba (přecenění) existuje taky: skript pustí „doloženo“ i za dva zápisy, z nichž jeden vznikl opsáním z druhého, když
opis nikdo neoznačil.
Definici agenta-kritika jsme neměnili (slouží i jiným projektům); váhu dokladů mu dává **zadání**, které od 23. 11. 2026 obsahuje:

1. **Nález má dva směry:** nálezem je i podceněná nebo vyřazená opora; verdikt může být „zvýšit na N“. Zásadní nález je i doložený
   údaj shozený na domněnku.
2. **Tabulka opor z rodinného archivu** (parte, fotka, listina v rodině; data na parte; označení „sestra“, „strýc“; svědek a kmotr;
   shodná adresa; údaj od rodiny; dvě listiny o téže věci) – u každé, co dokládá a co ne.
3. **„Nerozlišuje“ není „nemá váhu“:** opora, která nerozhodne mezi dvěma kandidáty, zůstává jako opora příbuzenství; řídící session ji
   při zapracování neodstraní, jen zpřesní, co nese.
4. **Váha pramene oběma směry** u každého údaje „doloženo“ (list, doklad, nebo opravdu dva nezávislé zápisy? opis, kruh – oddíl 2)
   a u každého „přečteno“ a „odvozeno“ (neleží v datech doklad, který údaj potvrzuje?).
5. **Obě otázky ke ztotožnění:** co by ho vyvrátilo i co by ho potvrdilo, a které z toho už v datech leží.
6. **Čtení písma kritik nerozhoduje** – rozhodne druhý zápis jinou rukou, pramen jiného druhu, nebo člověk nad stránkou sporných míst.
7. **Kandidáti jen v deníku:** u každého věta, co chybí k zápisu; s druhou oporou se povyšují (u nás tak vyšly dva křty z let 1782 a 1787).
8. **Každé „není“ má stupeň ověření 0–3** ([`postup.md`](postup.md), oddíl 2); stupeň 0 nebo 1 vydaný za „není“ je zásadní nález.
   Totéž platí pro skrytý negativ „jediný“, „žádný jiný“, „první“ – věta bez stupně „není / nenalezen / jediný“ byla u nás 26.–29. 11.
   2026 nejčastější zásadní nález (14 za čtyři dny).

Řídící session do deníku vedle počtu nálezů píše i „zvýšeno N“ – když je to dlouhodobě nula, zadání je zase jednostranné. Spor o váhu
opory, kterou zná jen rodina (kdo co schovává, kdo komu říkal strýc), je otázka pro člověka, ne pro kritika.
Celé zadání: [`skills/rodokmen-jistota/reference/zadani-oponenta.md`](../../../skills/rodokmen-jistota/reference/zadani-oponenta.md).

## 4. Výklad doby se štítky jistoty

U knihy o rodu a u textů na webu nese každé tvrzení o době a povolání štítek: **doloženo · dobový kontext · pravděpodobné ·
domněnka · nevíme**. Slovo, které doklad neobsahuje, smí do věty jen se štítkem.

Náš přešlap: z listu, který uváděl „vojín v záloze" u jezdeckého pluku, jsme napsali, že předek „byl jezdec", a domněnku
„do zálohy jezdectva se zařazovali muži, kteří u jízdy sloužili" jsme podali jako pravidlo. Pluk měl i kováře, písaře
a kulometčíky. Správně: „List ho vede jako vojína v záloze u jezdeckého pluku; jakou funkci měl, nevíme."

Opačná chyba: značit nejistotou všechno. Spolehlivý dopočet (věk z data narození a úmrtí) není chybějící vstup – značí se
jako výpočet, ne jako nejistota.

U každého povolání a stavu (sedlák, podruh, želiar, plebejus…) uvádíme do závorky, co tehdy znamenal (slovníček).

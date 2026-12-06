---
tema: Rodokmen s Claude Code – kniha rodu (styl psaní, zajímavosti, vojáci, povolání, sazba)
autor: Marek
vytvoreno: 2026-11-08
aktualizovano: 2026-12-06
platnost_do: 2027-11
jistota: vyzkouseno         # pravidla vznikla z korektury tří zkušebních sazeb (poslední 33 stran A4); celá kniha ještě vytištěná není
tagy: [genealogie, kniha, typst, sazba, styl, vojaci, povolani]
---

# Kniha rodu z rodokmenu

## TL;DR

Z rodokmenu děláme tištěnou knihu rodu jako dárek pro rodinu (1. vydání, pevná vazba, několik kusů). Za dva dny (7.–8. 11. 2026)
vznikl koncept, styl psaní s 15 pravidly, zkušební sazba 10 stran A4 v Typstu, 45 karet doby (povolání, vojenské útvary, obce,
události) a scénář rozhovoru s rodinou. **Verdikt: stojí to za to, ale kniha je jiná práce než rodokmen.** Data (osoby, zápisy,
výřezy) jsou hotová, kniha potřebuje navíc kontext doby, vyprávění rodiny a fotky, které archiv nemá. Nejvíc se vyplatilo nechat
model napsat tutéž látku ve třech stylech a vybrat, a pak každou korekturu proměnit v pravidlo, které hlídá skript nebo kritik.
Celá kniha zatím napsaná ani vytištěná není – co platí pro tisk, je odhad, ne zkušenost. Do 26. 11. 2026 přibyly třetí zkušební
sazba (33 stran A4 se dvěma kapitolami, převod rukopisu a kontrola PDF skriptem), ukázka podoby knihy na 15 stranách a průzkum
cen tisku; šablonu a skripty sdílíme ve skillu [`rodokmen-kniha`](../../../skills/rodokmen-kniha/), složka `sazba/`. Od 19. 11. psaní a sazba stojí, dokud nejsou hotové podklady.

## K čemu je

Rodinný web ukazuje data; kniha je vypráví. Čtenář (rodiče, sourozenci, děti) nechce stavy a čísla zápisů, chce příběh: kdo
s kým, kde, z čeho žil, co ho potkalo – a přitom věřit, že to není vymyšlené. Tahle stránka popisuje, jak jsme knihu postavili
z dat webu tak, aby kniha a web říkaly totéž a aby text netvrdil nic, co doklad nenese.

## Co neumí / na co pozor

- **Kniha je psaná z dat webu, nikdy naopak.** Jména, data, čísla osob a jistoty skládá skript z dat; kapitola, která si údaj
  vymyslí nebo opíše z hlavy, se rozejde s webem. Každou kapitolu kontroluje kritik s čerstvým kontextem, nikdy slabší model než autor (do 10. 11. 2026 jsme chtěli jiný model), proti datům.
- **Model rád „líčí".** Věty jako „ať už k tomu vedla láska" nebo „s těžkým srdcem" jsou domněnky převlečené za styl. V knize, která
  stojí na dokladech, kazí důvěru. Zakázali jsme je pravidlem (níže, pravidla 1 a 5).
- **Příbuzenský vztah z hlavy je častá chyba.** V ukázce stála prababička jako „babička". Vztah k autorovi se počítá jen z čísla
  osoby ve stromu (Kekulého číslování: otec = dvojnásobek čísla dítěte), skriptem; kritik kontroluje každé slovo „babička/pra-".
- **Inventář z dat chytá jen to, co zná regulární výraz.** Inventář vojáků napoprvé vynechal dva muže: neznal slovo „kanonýr"
  a zajetí bylo u bočního příbuzného bez slova „voják". Inventář se spouští znovu před každým psaním a výraz se rozšiřuje.
- **Obrázky z digitálních knihoven bývají v rozlišení pro obrazovku.** Na šířku 170 mm je potřeba aspoň 2 000 px (300 dpi);
  z 267 obrázků jich na to 91 (asi třetina) nestačilo a musí se stáhnout znovu. Fotka dokladu mobilem se před tiskem skenuje znovu.
- **Vějíř předků není na tisk celého stromu.** Vnější generace mají i na formátu A0 písmo pod 4 body. Celý strom jsme proto
  vysázeli jako vývod (generace ve sloupcích) – A2 vyjde na 6 bodů, A1 na 9, A0 na 13. Vějíř jen jako ozdoba prvních 6 generací.
- **Termín tisku:** výroba fotoknih s pevnou vazbou trvá podle webů firem od několika pracovních dnů po 21 pracovních dnů
  (průzkum 19. 11. 2026, oddíl Tisk); hotové PDF je proto potřeba mít týdny před dnem, kdy má kniha ležet doma.

## Jak začít

1. **Rozhodnutí na začátku** (nám zabrala jedno odpoledne): kolik knih (my: jedna pro všechny čtenáře – dvě by znamenaly dvojí
   sazbu a 40–50 % opakovaného obsahu), řazení (my: po epochách, uvnitř po místech; čistě po rodech by se kontext doby psal
   šestkrát), formát (my: A4 jako kroniky obcí), co z citlivých údajů do tištěné knihy (my: skoro vše, kromě údajů, které rodina tisknout nechce).
2. **Ukázka tří stylů na stejné látce** (oddíl Styl níže) – vybrat a pak korigovat zkušební sazbu 6–10 stran.
3. **Karty doby** dopředu (oddíl Karty doby): levnější model sbírá, silnější syntetizuje, kritik kontroluje. Kronikář pak nehledá.
4. **Rozhovor s rodinou a fotky** (oddíl Rozhovor) – jediné, co archiv nenahradí. Dejte si termín před začátkem sazby.
5. Psaní po kapitolách: kronikář (Opus) → kritik → oprava → sazba (Typst) → korektura autora.
6. **Pořadí: text, průběžně obrázky, stránky až nakonec** (6. 12. 2026). Text kapitoly se píše hned, jakmile je výzkum
   její větve hotový. Fotky od rodiny a nové podrobnosti se přidávají průběžně – Typst sestaví PDF znovu za pár vteřin, nic
   se nepřekresluje ručně. **Uzávěrka obsahu** se odvodí zpětně od dodací lhůty tiskárny (oddíl Tisk); teprve po ní se ladí
   stránky (zalomení, sirotci, umístění fotek) a jde se do tisku. Ruční doladění stran před uzávěrkou rozbije každá nová fotka.

## Struktura knihy (náš návrh)

- Předsádka: vývod nebo vějíř předků.
- Úvod: proč a pro koho, jak číst (poznámky pod čarou, čísla osob), mapa všech míst, jak kniha vznikla (matriky, staré písmo,
  co dělal počítač a co člověk).
- Části po epochách, každá začne rámečkem **Doba** (3–5 stran): Poddaní (asi 1740–1848) · Z poddaných občané (1848–1914) ·
  Válka a republika (1914–1945) · Rozdělení a setkání (1945–1988) · Dnes. Uvnitř epochy po místech („Na Slovensku", „V Podkrkonoší").
- Vložené kapitoly tam, kam patří časem: **Amerika** (vystěhovalci, lodě – výslovně jako stopy, ne doložené osudy), **Vojáci v rodině**.
- Přílohy: seznam předků s jistotou údajů, prameny (archiv, kniha, snímek ke každému zápisu), slovníček povolání a pojmů, rejstřík
  jmen a míst, obrazová příloha zápisů s přepisem. **Příloha Co hledáme se ruší** (6. 12. 2026): otevřené otázky stojí
  v rámečku Co hledáme na místě, kterého se týkají (oddíl Zajímavosti).
- Odhad rozsahu: 150–190 stran A4. Je to odhad z množství látky, ne měření.

**Z korektury první celé zkušební knihy (6. 12. 2026).** Uživatel ji nazval „dobrý základ, ale hodně nedotažené“; tyhle
čtyři věci chyběly nejvíc:

- **Doklady v obraze, ne jen v popisu.** Kniha má ukazovat výřezy a snímky skutečných matrik, kronik, listin a map – čitelně
  (170 mm nebo půl strany) a s popiskem, kde na nich je hledané jméno. Ke každé kapitole se vypíše, které snímky v datech
  už jsou; chybí-li snímek zápisu, o který se text opírá, jde na seznam ke stažení dřív, než se kapitola sází.
- **Vějíř předků ukazuje, co data mají.** Prázdnější vějíř, než je strom v datech, čtenář bere jako chybu. Počet osob ve vějíři
  se skriptem porovná s počtem předků v datech pro tytéž generace a rozdíl se vypíše. Nejistý předek ve vějíři zůstane
  a odliší se stylem (čárkovaně, šedě), nevynechá se. Celý strom dál jen jako vývod (oddíl Co neumí).
- **Rodinné listy uvnitř kapitol, ne blok poloprázdných stran.** Rodinný list stojí v kapitole u generace, o které vypráví,
  a je plný: rodiče, všechny děti s daty a místy, sňatky, domy, povolání, prameny. List s jedním dvěma údaji na celé straně
  nepatří do knihy; jeho údaje jdou do textu nebo do stromku.
- **Jedna číselná řada generací v celé knize.** Vějíř, rodinné listy, nadpisy a rejstřík počítají generace stejně, od osoby
  č. 1 a skriptem z čísla osoby; dvě různá číslování (jedno ve vějíři, jiné v kapitolách) čtenáře zmate.

## Styl psaní

Nechali jsme model napsat tentýž sňatek (1833, podruh a dcera sedláka, smíšené vyznání) třemi způsoby:

- **A. Kronikářský** – věcný, datum napřed, krátké věty. Přesný, ale suchý.
- **B. Vyprávěcí** – souvislý, doba vpletená do věty („podruh, tedy muž bez vlastní usedlosti, který bydlel a pracoval u sedláka").
  **Vybrali jsme B**, s tím, že z A bere „každý odstavec nese aspoň jeden přesný údaj" a z C nic.
- **C. Esejistický** – obraz a úvaha („kostel toho dne spojil, co matriky rozdělovaly"). Hezké a nepoctivé: tvrdí, co doklad nenese.

### Pravidla stylu (vznikla z korektury; každé má za sebou konkrétní chybu)

1. **Tvrdit prostě.** Věta tvrdí; jistota a pramen jdou do poznámky pod čarou označené písmenem (a, b, c… od začátku v každé
   kapitole, 1–2 věty: pramen, jistota, nebo „dobový kontext"). V textu nikdy „pravděpodobně", „(?)", „ztotožnění stojí na…".
2. **Co nevíme, nepíšeme** do hlavního textu; otázka jde do rámečku Co hledáme na místě, kterého se týká (oddíl Zajímavosti).
3. **Doba do věty, ne do přednášky.** Krátké vysvětlení hned za pojmem; delší výklad do rámečku Doba nebo do glosy.
4. **Lidé jednají** (vedl k oltáři, koupil, odešel); věk, dům a povolání jsou kostra každé životní zastávky.
5. **Bez citů, které doklad nenese.** Smí být „podruhé ovdověla ve 28 letech", nesmí „s těžkým srdcem".
6. **Jedna generace = jeden souvislý oddíl** (3–8 odstavců): svatba → děti → práce a dům → smrt.
7. Věty střídavě 12–28 slov (odstavec smí mít nejvýš jednu kratší větu, když nese pointu), odstavce 4–8 vět, žádné odrážky v příběhových kapitolách.
8. **Jména podle zápisu.** Bez umělého přechylování (Catharina Figura, „s Annou Rosztás"); pravopis podle doby (Adamkovits →
   Adamkovics → Adamkovič), v rejstříku všechny podoby.
9. **Vztah ke čtenáři jen z čísla osoby** (viz výše).
10. **Obrázek čitelný, nebo žádný.** Přes celou šířku 170 mm, půl strany nebo celou stranu, s popiskem, kde na něm hledané jméno
    je. Postranní sloupec jen text – miniatury map a zápisů v něm nikdo nepřečte (zjištěno na ukázce).
11. **Zajímavosti jsou kostra kapitol, ne příloha** (oddíl níže).
12. **Listina se vytěží celá, ne její shrnutí.** Z kupní nebo trhové smlouvy jdou do textu věci, které ukážou život: 60 čtverečních
    sáhů za 42 zlatých, tři křížky místo podpisu, výměnek vyjmenovaný položku po položce (společná světnice, postel, koza v chlévě,
    praní prádla, náhradní světnička s okny na jih). Kronikář čte celý přepis, ne pole se shrnutím.
13. **Z rodinných dokladů se cituje doslova** tam, kde to zní dobově, s poznámkou, odkud citace je.
14. **Vojáci s úplnými podrobnostmi** (oddíl níže).
15. **Povolání v původním tvaru, překlad a výklad** (oddíl níže).
16. **Bez slova „autor“ v tištěném textu** (6. 12. 2026, z korektury první celé zkušební knihy): „Cesta k autorovi“ a „vztah
    k autorovi“ nahradí jméno osoby, pro kterou kniha vzniká („Cesta k Janovi“, „prapraděd Jana“), nebo vztah. Osoba č. 1
    zůstává „autorem“ jen v datech a v zadání pro pisatele.

## Zajímavosti

**Definice, která se osvědčila:** zajímavost je doložený nebo pravděpodobný konkrétní údaj o jedné osobě, domě nebo události,
který čtenář bez zájmu o genealogii sám převypráví – překvapí ho (nevěsta v necelých šestnácti), ukáže život doby (výměnek
s kozou), nebo změní osud rodiny (z podruha sedlákem, odchod do Ameriky). Číslo samo zajímavost není. Bez zdrojového zápisu
do knihy nejde.

Každá zajímavost má v knize jedno ze čtyř míst (vedeme to v JSON, skript hlídá, že žádná nechybí):

| Místo | Co tam patří |
|---|---|
| hlavní text | osud, životní událost, vše vojenské, dům jako kotva rodu, Amerika – jako důvod, proč odstavec vzniká |
| postranní sloupec | drobnost dokladu nebo zvyku: křížky místo podpisu, pravopis jména v čase, přečíslování domu, farář, který zapsal půl rodu |
| rámeček Co hledáme na místě | otázka bez odpovědi (dvě kandidátky křtu, neznámé úmrtí): co chybí, co ověřit, kde nemáme data, co chceme potvrdit |
| vynechat | bez výpovědi, nebo zakázané rozhodnutím rodiny |

Test definice na 51 zajímavostech: hlavní text 30, postranní sloupec 14, příloha 3, vynechat 4. Příloha Co hledáme na konci
knihy se v první celé zkušební knize neosvědčila (6. 12. 2026): otázky čtenář nehledá vzadu a text kvůli ní nesl záporné věty.
Proto rámeček na místě a kladný hlavní text. Kritik pak kontroluje seznam
„zajímavost → odstavec nebo glosa" a hlásí, co vypadlo.

## Vojáci v rodině

Každý voják jde do hlavního textu, i sourozenec nebo boční příbuzný. Ke každému kapitola vyplní **devítibodovou osnovu**
a co chybí, řekne jednou větou („setninu seznam ztrát neuvádí") a otázku dá do přílohy:

1. útvar v celé hierarchii (pluk, prapor, setnina / eskadrona / baterie, u 20. století divize a sbor, posádka, doplňovací okres);
2. hodnost a funkce – jen doložená (pluk měl i kováře, písaře, kulometčíky; „vojín v záloze u jezdeckého pluku" neznamená „jezdec");
3. odvod a služba; 4. co útvar v té době dělal (karta útvaru); 5. zranění, zajetí, nemoc; 6. záložní nemocnice a lazarety
   s daty a s tím, proč tam; 7. smrt a hrob; 8. propuštění, záloha; 9. doklady a obrazy pro tisk (řádek ze seznamu ztrát,
   propouštěcí list, úmrtní zápis nemocnice, novinový výstřižek).

Kde jsme vojáky hledali a co z toho vyšlo: [`kontext-doby-a-vojaci.md`](kontext-doby-a-vojaci.md).

## Povolání a stavy

Každé povolání jde do knihy **v podobě zápisu** (*colonus*, *zsellér*, *inquilinus*, *ludimagister*, *Schuhmacher*, „železniční
zřízenec"), za ním překlad a výklad: co člověk vlastnil, z čeho žil, postavení ve vsi (nad kým, pod kým), stálé místo nebo
sezónní práce, bydlení, penze. Tři délky: jedna věta v textu za prvním výskytem; glosa 3–8 vět v postranním sloupci; vlastní
odstavec u povolání, které charakterizuje celou větev (u nás železničářská rodina: stupně drážních zaměstnanců od dělníka na
trati přes stálého zřízence po úředníka, kdo měl drážní domek a penzi). Výklad smí pocházet jen z karty doby s pramenem, nikdy
z hlavy. Inventář povolání z dat (130 osob, 33 povolání, 14 bez hesla ve slovníčku) vypsal skript dřív, než kronikář začal.

## Karty doby

Karta = jedno téma (povolání, útvar, událost, obec) s 5–15 tvrzeními; každé má pramen a štítek **doloženo / dobový kontext /
pravděpodobné / domněnka / nevíme**. Osnova karty povolání: dobové podoby názvu (s odkazy na naše zápisy) · co člověk dělal ·
z čeho žil · postavení · stálé místo nebo sezónní práce · jak se do toho dostal · co se změnilo (1848, 1868, 1918, 1948) · naši lidé
v tom povolání · **Pro knihu** (hotová věta, glosa, odstavec) · prameny (tabulka s datem čtení) · **co se nenašlo**.
Pravidlo: číslo, které v prameni není, se nepíše; „obvykle" a „často" jen s pramenem, který to říká.

Máme 45 karet: 15 povolání, 9 vojenských útvarů, 10 témat doby (poddanství v Čechách a v Uhrách, časová osa 1740–1993,
epidemie a požáry, vystěhovalectví, zajetí v Rusku, vojenské sňatky, příjmení a panství…), 11 obcí (stav 8. 11. 2026). K 29. 11. 2026 sdílíme 56 karet a slovníček ([`karty-doby/`](karty-doby/)) – karty, které by prozradily příbuzné z 20. století, ne.
Rozdělení práce: sběr Sonnet (do vlastní složky, nic do dat); karty povolání napsala hlavní session a kontrolovala je sama;
30 karet doby, útvarů a obcí z jedné noci napsal Opus a každou prošel kritik. **Zkušenost:** sběrači Sonnet dali u povolání slabé výsledky,
mimo jiné proto, že nástroj na čtení webu nečte PDF – hlavní session pak železnici dohledala sama v primárních pramenech
(dobová encyklopedie drah 1912, diplomová práce o sociálních dějinách drah, vládní nařízení 1927; odkazy v [`zdroje.md`](zdroje.md)).
U zedníka, krejčího, čeledi a dělostřelce kolem 1848 zůstalo hodně „nevíme" – a karta to tak říká.

**Kontext doby u každého období, i ve 20. století** (6. 12. 2026, z korektury první celé zkušební knihy). Jedna slabá časová
osa na začátku knihy nestačila. Každá kapitola a každé období, ve kterém předkové žili, dostane kontext ve třech úrovních:
**země** (Čechy, Uhry, republika), **Evropa** a **svět** – války, robota a její zrušení, hlad, epidemie, reformy, průmysl
a železnice, odchody za prací, a ve 20. století obě války, okupace, odsun, 1948, kolektivizace. U každé události věta, jak
dopadla na lidi v té obci a v tom povolání, jen z karty doby s pramenem. **Časová osa ve dvou sloupcích:** vlevo rodina
(sňatky, narození, stěhování, koupě domu), vpravo doba (země, Evropa, svět) na stejné řádce roku, takže čtenář vidí, co
se dělo kolem. Šablona zatím sází osu v jednom sloupci (`::: osa`, události rodiny kurzívou); dvousloupcová podoba je
otevřená.

**Jedna databáze doby pro všechny knihy jedné rodiny.** Když z jednoho výzkumu vzniká víc knih (po větvích nebo pro různé
části rodiny), píše se kontext doby jednou, ne v každé knize znovu:

- **jedna karta = jedno téma nebo událost** (zrušení roboty 1848, válka 1914–1918, odsun 1945), ne kapitola jedné knihy;
- karta nese rok nebo rozsah, úroveň (místní / země / Evropa / svět), místa a kraje, kterých se týká, prameny s adresou
  a doslovnou citací, štítek jistoty a **seznam knih a kapitol, které ji používají**;
- **index karet** (jeden soubor), který čte každý pisatel dřív, než napíše novou kartu – aby téma nevzniklo dvakrát;
- **jeden správce** databázi vede a zapisuje do ní; pisatelé kapitol z ní jen čtou a o novou kartu ho požádají.

## Rozhovor s rodinou

Archiv nedá 20. století: proč se kdo odstěhoval, jak se kdo poznal, fotky, uniformy. Připravili jsme scénář po osobách
(nejstarší žijící svědek první). Rozhovory zatím neproběhly – tohle je postup, který jsme si připravili, **nevyzkoušený**:
- **nahrávat na telefon**, každého zvlášť 45–60 minut, na začátku datum a kdo mluví; přepis lokálně, do knihy jen doslovný přepis;
- **ptát se přes fotky** („kdo to je, kde, kdy") – nad obrázkem si lidé vybaví víc; fotit i zadní stranu (datum, ateliér, věnování);
- otázky otevřené, a u každého příběhu „to jste zažili, nebo vám to kdo vyprávěl?" – do knihy se štítkem vlastní vzpomínka × slyšel od;
- otázky stavět na konkrétních údajích ze stromu (číslo domu, rok sňatku, útvar), ne obecně;
- na konci vždy „kdo další by věděl víc a máte ještě papíry nebo fotky?".

## Sazba

**Typst** (otevřený sázecí systém: text ve zdrojovém souboru, výstup PDF) a na úplný konec ruční doladění hotového PDF
v Affinity (od Canvy zdarma s účtem). Proč: kniha vzniká z dat automaticky a model ji vysází celou sám; ruční zásahy až do
finálního PDF, protože každé přesázení je přepíše. Srovnání cest, které jsme zvažovali:

| Cesta | Cena | Kdo sází | Oprava ke 2. vydání |
|---|---|---|---|
| **Typst + Affinity na závěr (zvolili jsme)** | 0 Kč | Claude, člověk dolaďuje PDF | snadná, přesází se z dat |
| Typst a člověk upravuje zdroj v editoru typst.app | 0 Kč (bezplatný účet má strop 200 MB a 100 souborů – na knihu s fotkami málo) | Claude + člověk | nejsnazší |
| Affinity nebo InDesign jako hlavní nástroj (klasické DTP) | 0 Kč / předplatné | člověk nebo grafik, ručně 200 stran | každá oprava ručně |
| LaTeX | 0 Kč (instalace kolem 4 GB) | Claude | snadná, zdroj nečitelný pro laika |
| HTML → PDF z Chrome | 0 Kč | Claude | snadná; slabé poznámky pod čarou, rejstřík a dělení slov |
| Word / Pages | 0 Kč | – | odmítli jsme: dlouhý dokument s fotkami je nestabilní |

Specializovaný skill na rodinnou knihu jsme nenašli (hledáno 7. 11. 2026 na GitHubu, skills.cat a Typst Universe).

**Rozvržení A4, které prošlo korekturou:** hlavní sloupec 120 mm, písmo 11 b., proklad 1,45 – změřeno 70–75 znaků na řádek,
44–46 řádků, asi 3 300 znaků na stranu; vedle postranní sloupec 42 mm na glosy a popisky; mapy a velké obrázky přes 170 mm nebo
celou stranu. Typografické pravidlo pro souvislé čtení je 45–75 znaků na řádek (optimum kolem 66), takže A4 jedním sloupcem
přes celou šířku nejde (přes 100 znaků). **Šířka sloupce počet stran prakticky neřídí** (širší varianta 135 mm dala o 3 % víc
textu na stranu); řídí ho obrázky. Chce-li se kniha hutnější, je lepší menší proklad (1,35 = +6 % textu) než širší sloupec.

**Plovoucí obrázky vyřešily prázdné půlstrany** (třetí zkouška, 18. 11. 2026): široký obrázek, který se nevešel na zbytek strany,
ve druhé zkoušce nechal půl strany prázdnou; v Typstu `figure` s `placement: auto` ho posune nahoru nebo dolů na stranu a text pokračuje nad ním nebo pod ním.

### Sazba podle ukázky podoby (Typst, od 1. 12. 2026)

Podobu knihy jsme ladili v HTML (ukázka podoby, oddíl níž) a sázet ji budeme Typstem. **Tisk HTML z prohlížeče na knihu nestačí:**
Chrome při toku textu přes strany neumí poznámky pod čarou ani živé záhlaví (jméno kapitoly a rodu na každé straně) a text, který
se do strany pevné výšky nevejde, tiše ořízne – nikdo se nedozví, že kus chybí. Šablona `sazba/sablona.typ` ve skillu
`rodokmen-kniha` proto skládá stranu po straně jako ukázka: každá strana je blok pevné výšky a rukopis říká, co na ní stojí
(nová strana kapitoly je `---`). Přetečení hlídá měřicí skript na hotovém PDF.

**Sedm zjištění z převodu HTML ukázky do Typstu** (19 stran, uživatel výsledek schválil):

1. Značka sňatku ⚭ potřebuje záložní písmo Apple Symbols hned za Iowan Old Style; jinak ji Typst vezme z jiného písma a rozhodí řádek.
2. Výška řádku jako v prohlížeči: horní a dolní hrana písma (stoupání 1,036 em, klesání 0,329 em, zbytek řádkování napůl nahoru
   a dolů), mezery mezi odstavci a řádky nulové a svislé mezery psané výslovně podle CSS – včetně slévání sousedních okrajů
   (větší vyhrává), které převodní skript počítá sám.
3. Odsazení prvního řádku: od Typstu 0.13 není text v bloku bez předělu odstavec, takže nastavení odsazení se neuplatní – odsazuje se mezerou na začátku.
4. Fotky uložené naležato s příznakem otočení (EXIF): poměr stran až po otočení (`measure` na obrázku), jinak výřez ukáže jinou část snímku.
5. Tabulka, jejíž poslední sloupec se nemá zalamovat: poslední sloupec podle obsahu (`auto`), ostatní poměrem.
6. Poznámky hned pod textem strany (ne u paty), stromek na okraji s řádkováním okraje 1,42, zalomení strany nikdy uvnitř rámečku či jiného kontejneru.
7. Strana = blok pevné výšky, aby obsah nepřetekl na další stranu a nerozhodil číslování.

**Písma (rozhodnutí 1. 12. 2026, „Mac písma, jinak volné“):** šablona sází Iowan Old Style, iniciály Hoefler Text a značku ⚭
Apple Symbols jako ukázka podoby. Když některé z nich v systému chybí (Linux, Windows), `sestav.sh` to jednou větou oznámí
a sází volně šiřitelným Libertinus Serif, které má Typst vestavěné; vzhled se pak od ukázky mírně liší (jiná šíře písma, jiné
zalomení řádků). Písma se do repozitáře nepřibalují – písma Applu šířit nesmíme. Mapy SVG z ukázky si písmo popisků berou
ze systému (Iowan Old Style, Palatino, Georgia).

**Přejímka strana po straně:** ukázková sazba šablony (15 stran) se porovnává s PDF ukázky podoby vedle sebe ve stejném měřítku;
rozdíl smí být nejvýš v zalomení řádku nebo šířce sloupce, ostatní se vypisuje jménem. Měřicí skript na hotovém PDF kontroluje
písmo (Iowan nebo Libertinus podle `pdffonts`), velikost hlavního textu 10,6 b. (výška slova z `pdftotext -bbox` je u Iowan Old Style
1,365 × velikost, u Libertinus 1,14 ×), slova mimo sazební obrazec a řád čárové grafiky (nejvýš jeden rámeček na straně, žádné
podbarvení, síly linek 0,2–0,45 mm, barvy jen z palety šablony).

Oddíly „Jak sazba běží“ a „Rozvržení strany“ níž popisují třetí zkoušku z 18. 11. 2026 (11 b., plovoucí obrázky, glosy
rozmisťované šablonou); rozměry a písma se od 1. 12. 2026 řídí ukázkou podoby a jsou popsané v hlavičce `sablona.typ`.

### Jak sazba běží (třetí zkouška, 33 stran A4 se dvěma kapitolami)

Šablona, oba skripty a ukázková kapitola jsou ve skillu `rodokmen-kniha`, složka [`sazba/`](../../../skills/rodokmen-kniha/sazba/) –
pustí se jedním příkazem `bash sestav.sh` v kopii té složky v projektu knihy (návod v [README skillu](../../../skills/rodokmen-kniha/README.md)).

1. **Rukopis kapitoly je Markdown se značkami**, které píše agent kronikář: `[^a]` poznámka pod čarou, `::: glosa … :::` text do
   postranního sloupce k předchozímu odstavci, `![popisek](cesta){sirka=170mm}` obrázek, `<!-- osoby: …; zapisy: … -->` neviditelná
   kotva na osoby a zápisy (ke 2. vydání: po změně dat skript najde odstavce k přepsání), oddíl „Pro řídící session“ se nesází.
2. **Převodní skript** (`md_na_typst.py`) udělá z rukopisu soubor Typstu. Text vkládá jako řetězce, takže znaky `# $ * _ @ < [ ]`
   v citacích nerozbijí sazbu. Za jednopísmennými předložkami a spojkami a za „č.“ před číslem dá nezlomitelnou mezeru. Chyba
   v rukopisu (poznámka bez definice, neuzavřená glosa) převod zastaví s hláškou, co opravit.
3. **Typst přeloží PDF** a vypíše polohy glos a obrázků. Glosy rozmisťuje šablona sama: každá začíná u prvního řádku svého odstavce,
   nekryje se s předchozí glosou ani se širokým obrázkem a co by přeteklo dolní okraj, posune výš.
4. **Měřicí skript** (`mereni.py`) kontroluje hotové PDF přes `pdftotext -bbox`: velikost písma, nic mimo sazební obrazec, glosy
   a obrázky na místě. Poslední řádek „Nic nepřetéká; písmo hlavního textu 11 b.“ = v pořádku, jinak návratový kód 1.

**Proč měřit hotové PDF:** velikost písma a šířku tvrdit jen z výstupu, ne ze zdrojového souboru. V jiném projektu tiskový export
Chromu kvůli jedné tabulce širší než strana tiše zmenšil celý dokument na 66 % a třikrát za sebou zaznělo „písmo zvětšeno“, které čtenář neviděl.

### Rozvržení strany (šablona `sazba/sablona.typ` ve skillu `rodokmen-kniha`)

| Co | Hodnota |
|---|---|
| Formát | A4, oboustranně |
| Hlavní sloupec | 120 mm, 11 b., do bloku, dělení slov česky, odstavce s odsazením prvního řádku |
| Postranní sloupec | 42 mm na vnější straně, mezera 8 mm; glosy a popisky 8,5 b. tmavě šedě, na prapor |
| Okraje | vnitřní 20 mm, vnější 70 mm (s postranním sloupcem), horní 24 mm, dolní 26 mm |
| Široké obrázky a mapy | 170 mm (sloupec + mezera + postranní sloupec) nebo celá strana; vysoký obrázek s popiskem nejvýš 205 mm |
| Poznámky pod čarou | písmeny a, b, c… od začátku v každé kapitole, za z pokračuje aa, ab; 8,5 b. |
| Záhlaví a čísla stran | lichá strana název kapitoly verzálkami s prostrkáním v barvě rodu, sudá „Kniha rodu“ šedě (ukázka podoby má jméno rodu v záhlaví každé strany), 8,5 b., pod nimi linka 0,25 mm přes 170 mm; číslo strany na vnější straně |
| Začátek kapitoly | nová strana, drobné „KAPITOLA“ s prostrkáním, název 26 b., podtitul kurzívou 12,5 b. |

### Písmo a česká typografie

- **Libertinus Serif** (volně dostupné, plná čeština, kurzíva i polotučný řez). Při měření pozor: výška slova v `pdftotext -bbox`
  je u něj 1,14 × velikost písma (změřeno: 11 b. → 12,54 b., 8,5 b. → 9,69 b.); obecné „0,9 ×“ pro něj neplatí.
- Ukázku podoby knihy v HTML jsme sázeli systémovými písmy Macu (Iowan Old Style, Hoefler Text, Palatino) – jen na obrazovku.
- České uvozovky „“ a pomlčky zůstávají; interpunkce a dělicí znaménko smí na konci řádku viset do okraje (Typst `overhang`); měřicí skript to toleruje do 1,2 mm.
- Česká příjmení na -ová se skloňují („s Alžbětou Nálevkovou“); cizí tvary jmen podle zápisu ne („s Annou Rosztás“).

### Podoba strany – jeden řád prvků (vybráno 29. 11. 2026, ukázka doplněna 30. 11. 2026)

Před ostrou sazbou jsme podobu knihy ladili v HTML na ukázce, která narostla ze 13 na 19 stran, a každé kolo ukázali uživateli jako PDF. Patnáct z těch stran
je ve složce [`kniha-sazba/ukazka-podoby/`](kniha-sazba/ukazka-podoby/) (strany s rodinou z druhé půle 20. století nesdílíme,
řádek cesty k autorovi je vzor se zástupnými jmény a skutečnou linii nenese; mapy, znaky a výřezy z matrik, kroniky a novin v ukázce jsou a jejich původ
popisuje soubor `PUVOD-OBRAZKU.md` tamtéž). Řád prvků vybralo prvních sedm kol, dalších osm doplnilo strany se skeny, mapami a znaky: druhá verze byla podle uživatele „moc holá“, třetí až pátá měly ozdobné citace,
čelní linky, kosočtverce a štít pluku a uživatel je nazval „cirkus“; šestá zavedla jeden řád prvků a sedmá v něm nahradila
dvojlinku rámečku jednou linkou – tu uživatel vybral. Pomohla až pravidla sazby, ne další nápady: Butterick, *Practical
Typography* (practicaltypography.com, čteno 29. 11. 2026) – „Things that are the same should look the same. Things that look
different should actually be different.“ (stejné věci mají vypadat stejně; co vypadá jinak, má být opravdu něco jiného), linky
a rámečky „use sparingly“ (šetrně) a nejdřív zkusit víc místa, žádné vzorované a dvojité linky, citace jen odsazením.

Řád, který z toho vyšel:

1. **Nový druh prvku jen pro nový druh obsahu.** Dvě podoby citace nebo dva druhy rámečku čtenář čte jako dva různé významy.
2. **Zakázaný vzor:** podbarvený rámeček se silnější linkou zleva (podoba, kterou modely dávají samy od sebe; uživatel ji poznal
   na první pohled), podbarvení vůbec, stíny, zaoblené rohy.
3. **Citace má jedinou podobu:** odsazený blok, originál kurzívou o něco menší než text (10,6 b. při textu 11 b. v sazbě; v HTML
   ukázce má 10,6 b. i text), pod ním překlad
   nebo výklad, pod ním pramen 8 b. Bez linky, znaku a rámečku.
4. **Rámeček je jeden druh:** jedna tenká linka 0,25 mm v barvě rodu, bez výplně, nadpis uvnitř vlevo kapitálkami s vlasovou linkou.
   Na straně nejvýš jeden; **rodinný list** (karta manželů s daty, domem a sňatkem) se počítá jako rámeček. Do rámečku patří
   tabulka nebo přehled („Míry a peníze“, „Dům v čase“, „Služba a práce“), ne běžný text.
5. **Linky jedné síly** (0,25 mm) v záhlaví, u poznámek na okraji a v obrysu rámečku; oddělovač poznámek pod čarou a linka
   pod nadpisem rámečku jsou vlasové (0,15–0,2 mm), jak je sází šablona Typstu.
6. **Poznámka na okraji:** tenká linka nahoře, heslo kapitálkami, 1–3 věty. Poznámek smí být na straně víc – uživateli nevadily,
   vadily ozdoby. **Značka „Vypráví rodina“** na okraji odlišuje vzpomínky z nahrávek od dokladů.
7. **Předěl uvnitř kapitoly je prázdný řádek.** Jediná ozdoba knihy je **koncová viněta** na konci kapitoly (dvě zúžené linky
   a mezi nimi znak rodu, u nás lípa).
8. **Nadpis kapitoly všude stejný** (název, podtitul kurzívou, iniciála a první slova kapitálkami) – ani kapitola o pluku nemá vlastní.
9. **Barva podle rodu:** každý rod má jednu tlumenou tmavou barvu (například vínová #7a2e2e nebo lahvově zelená #2f5d46) – v záhlaví,
   nadpisu, iniciále a linkách. Jiná barva v sazbě není. Strana „Jak knihu číst“ vysvětlí jen barvy a značky, které kniha používá.
10. **Stejný údaj jen jednou na straně:** stromek větve a tabulka generací říkaly totéž – zůstal stromek. **Osa doby** je prostý
    seznam let; události rodiny jsou v ní kurzívou, bez podbarvení.
11. **Nejistý údaj se značí jen v poznámce pod čarou** (rozhodnuto 29. 11. 2026): text tvrdí prostě, nejistota a pramen jdou do poznámky.
12. **Začátek části knihy:** mapa tehdejšího státu s tečkami míst rodiny a tři údaje o době (stát, panovník, peníze a úřední řeč);
    **cesta k osobě č. 1** (řádek jmen od předka k té, pro kterou kniha vzniká; v knize nadpis jejím jménem, ne „k autorovi“)
    pod nadpisem kapitoly rodu.
13. **Papír je bílý i na obrazovce a v PDF** (1. 12. 2026). Kniha se tiskne na bílý papír a náhled má ukazovat výsledek tisku.
    Do 30. 11. měla ukázka nažloutlý tón (#fbf8f1) a mapy i šedé písmo na něm vypadaly jinak než na bílé. Nažloutlé pozadí
    patří jen do obrázků, kterými se kniha ukazuje na webu.
14. **Znaky států, zemí a měst:** řada znaků států na začátku části knihy, znak města, panství nebo župy u nadpisu obce a útvaru
    a jedna přehledová strana všech znaků. Jedno místo má na straně jeden znak.

### Znaky, mapy a fakta doby – platnost v čase i na území (30. 11. 2026)

Chyba, která prošla až do ukázky pro uživatele: u slovenské větve stál znak Slovenského státu 1939–1945, ačkoli ves té větve
patřila v letech 1938–1945 Maďarsku; znak župy vzniklé roku 1882 stál bez roku na straně o letech 1848–1914; jedno město mělo
na straně dva znaky. Příčina: evidence znaků hlídala jen roky platnosti, ne území – znak se vybral podle let části knihy
a podle větve („slovenská větev, tedy slovenský znak“). Chybu našel uživatel, ne kontrola.

1. **Znak, mapa, měna, hlava státu, úřední řeč a název státu nebo obce se vybírá dvěma otázkami: kdy platil a kde.** Na otázku
   „kde“ odpovídá karta obce (ke kterému státu, zemi a župě nebo okresu obec v kterých letech patřila), ne dnešní hranice.
2. **Znak smí na stranu jen z evidence** (u nás soubor JSON: soubor znaku, platnost od–do, původ a licence, ke kterým obcím patří,
   a pole „nepoužívat, protože“ pro stát, pod kterým rodina nežila).
3. **Popisek znaku, který platil jen část období strany, říká roky** („od roku 1882“, „1938–1945“).
4. **Novodobý znak obce** (udělený po roce 1990) u starší doby jen s rokem udělení v popisku.
5. **Strojová kontrola před každou ukázkou a před sazbou:** skript projde strany a hlásí znak mimo evidenci, zakázaný znak,
   rok v popisku mimo platnost, znak mimo období strany, znak platný jen část období bez roků a dva znaky téhož místa.
   Hlídá roky; území hlídá jen u znaku, který má v evidenci ruční značku – proto bod 6.
6. **Věcná oponentura ukázky a každé vysázené kapitoly** vedle kontroly sazby: kritik dostane PDF, evidenci znaků a karty obcí
   a u každého znaku, mapy, hranice, měny, panovníka, názvu státu a letopočtu odpoví, zda to v té době pro tu obec platilo.

Jak ukázku kontrolovat: každé kolo pod novým názvem souboru (uživatel srovnává verze vedle sebe), PDF tisknout z prohlížeče bez
záhlaví a zápatí a přečíst po stranách – co přeteče přes výšku strany, se v HTML tiše ořízne. Šablona pro Typst ve skillu
`rodokmen-kniha` (složka `sazba/`) nese od 1. 12. 2026 hlavní prvky tohoto řádu, ne všechny; měřicí skript na hotovém PDF hlídá
jeden rámeček na straně, žádné podbarvení, sílu linek a paletu barev. Co v šabloně chybí a sází se ručně, vypočítává `SKILL.md`
skillu `rodokmen-kniha`, oddíl Sazba, odrážka „V šabloně zatím není“.

### Mapy

- **Jen přes celou šířku (170 mm) nebo celou stranu.** Miniatury map a zápisů v postranním sloupci nikdo nepřečte (zjištěno na ukázce).
- **Vektorově** (SVG nebo PDF), ať jsou ostré v jakékoli velikosti.
- Každá část knihy začíná mapou tehdejšího státu; protože každá část má jiný stát (Rakouské císařství, Rakousko-Uhersko, Československo…), je vidět, jak se měnilo území.
- **Indikační skica stabilního katastru** (kolem 1840): výřez s vyznačenými pozemky rodiny, vedle fakta o vsi. U nás ukázala na pásech
  polí jméno rodu a hned vedle pole domu, ze kterého si rod vzal nevěstu.
- **Mapa vojenské služby:** místa odvodu, posádky, zranění, nemocnice a smrti.
- **Vlastní mapa státu nemá podklad ani rámeček** (1. 12. 2026): sousední státy i moře jsou bílé, podbarvené je jen území
  státu, o kterém kapitola mluví, a mapa splývá se stranou. Se světlým
  podkladem vypadala mapa na bílé straně jako nalepený obdélník; rámeček kolem ní uživatel odmítl. Výřez staré mapy nebo
  skici (rastr) si svůj papír nese a zůstává, jak je.
- **Hranice a názvy sousedních států musí přežít tisk.** Po přechodu na bílý papír jsme je ztmavili a zesílili: hranice
  z 0,35 b. světle béžové (#b9b09d, kontrast k bílé 2,2 : 1) na 0,5 b. tmavší (#7d7566, 4,6 : 1), názvy z 5,6–6,5 b. (#8b8372,
  3,8 : 1) na jednotných 6,5 b. (#4a443b, 9,6 : 1). Míry platí pro mapu širokou 153 mm; užší mapa služby u pluku (120 mm)
  má stejným postupem čáru 0,54 b. a písmo 6,7 b. Při jiné šířce se čára i písmo mění s ní, proto je přepočítej. Pravidla jsou v oddílu Tisk.

### Fotky a skeny

- **Na šířku 170 mm je potřeba aspoň 2 000 px** (300 dpi); u nás to hlídá skript projektu při každé obnově dat (ve sdílené složce není).
- **Fotka s popiskem vepsaným do obrázku není pro tisk** (6. 12. 2026). Od rodiny si vyžádej čistý sken bez popisku a ve vyšším
  rozlišení; popisek jde jako text pod fotku, kde ho jde opravit a kde má písmo knihy.
- Fotka dokladu mobilem se před tiskem skenuje znovu; kvalitnější sken nahrazuje starší fotku. Originály skenů (TIFF) ukládáme a čísla
  skenů zachováváme – autor na ně odkazuje v nahrávkách rozhovorů.
- **Popisek říká, co na obrázku je a kde na něm najít hledané jméno** („zápis je třetí na levé straně dole, ve sloupci ženicha…“).
- Obrázek širší než sloupec vybíhá do postranního sloupce na vnější straně; glosy se mu vyhnou samy.
- Ke každému zápisu z matriky ukládáme vedle výřezu i celou stranu knihy s původem (archiv, signatura, snímek, odkaz) – do knihy jde
  strana s vyznačeným zápisem, nebo výřez.

### Místní dějiny, obrazy doby a mosty v čase (2.–6. 12. 2026)

- **Místní události patří do knihy vedle velkých dějin.** Co se stalo ve vsi předků (průjezd panovníka, vojsko v kraji, hlad,
  epidemie s počtem mrtvých, požár), říká o jejich životě víc než obecná věta o době. Karta obce nese tabulku místních událostí
  (rok · druh · doslovná citace pramene · štítek jistoty) a řádek „hledáno“, kde se nenašlo nic; 3. 12. 2026 jsme tak prošli 30 obcí.
- **Věta o rodině u místní události stojí jen na datech:** kdo v obci v tom roce podle zápisů bydlel a kdo patřil do farnosti.
  „Zažili“ bez zápisu se nepíše; „nikdo z předků podle dat“ znamená, že se o rodině u události nepíše nic. Kritik kapitoly
  kontroluje, že každý řádek tabulky obce je v textu, nebo vynechán s důvodem, a že štítek jistoty nebyl zesílen.
- **Žádné obrázky vyrobené umělou inteligencí, které by předstíraly rodinu nebo její dům.** Jak dům a předci vypadali, nevíme.
  Dobu a obec ukazují jen skutečné dobové obrazy – pohlednice, kresby, plány, portréty panovníků – a každý nese v popisku rok,
  původ a **platnost** (kdy a kde to, co ukazuje, platilo: kostel před přestavbou, mapa před založením pevnosti). V nočním běhu
  5.–6. 12. 2026 jich přibylo 71.
- **Mosty v čase:** u předka lze zmínit, co se týž rok dělo na místě, kam rodina přišla až o generace později – jen když data
  dokládají obojí a čtenáři to dává smysl.
- **Kontext doby smí knihu rozšířit** („rodokmen a zároveň dějepis“): panovník, doprava před železnicí a po ní, plat povolání
  a co znamenal. Karty povolání stavíme na Slovníku spisovného jazyka českého a Ottově slovníku naučném (28 karet), karty vojenských útvarů na
  schematismech z let 1897, 1907 a 1914; 308 tvrzení převzatých z druhé ruky jsme prošli a označili doloženo / opraveno / jen sekundární.
- **Vztah k osobě č. 1 u prvního představení předka v kapitole**, jménem („prapraděd Jana“, ne „prapraděd autora“ – pravidlo
  stylu 16); čtenáři z rodiny si vztah k sobě odvodí.
- **Stromek příbuzenství:** podobu jsme vybírali ve třech kolech obrázků; čtrnáct podob na vymyšlené rodině je ve skillu
  `rodokmen-kniha` (`sazba/stromky/`), osm z nich kreslí přiložené skripty. Kartuši čekáme jen na slavnostních stranách, ne
  u každého příběhu – v sazbě ani v tisku zatím nevyzkoušeno.

### Tisk (průzkum 19. 11. 2026, nic neobjednáno)

Zadání: A4, asi 200 stran barevně, pevná vazba, 4 kusy, Česko. Ceny s DPH z webů firem:

| Nabídka | Cena za kus | Poznámka |
|---|---|---|
| copyshop s tuhými deskami | 1 129 Kč (1 229 Kč při jediném kusu) | z ceníku 4,90 Kč za stranu + vazba; výklad „za stranu“ nepotvrzený, lhůta 1 týden |
| tisk 120 g + pevné desky s ražbou | 2 339 Kč | většinu dělá barevný tisk (200 × 10,20 Kč), vazba 299 Kč |
| fotoknihy digitálním tiskem | „od“ 299–699 Kč, pro 200 stran jen v konfigurátoru | většina má strop 132–160 stran; 200 stran umí CEWE (202), Happy Foto (300), CDSM (304, výroba 21 pracovních dnů) |

Fotokniha podle průzkumu nebere hotové PDF knihy: stránky se do editoru vkládají jako obrázky, u 200 stran pracně (v editoru jsme to nezkoušeli).
Zkušenost někoho s podobnou zakázkou (150–250 stran, barevně, do 10 kusů) jsme na fórech nenašli. Neověřené zůstává: export
pro tiskárnu (PDF/X, CMYK, spadávka 3–5 mm), výpočet hřbetu obálky a lhůty konkrétní tiskárny.

### Tisk: hotové PDF, nebo fotokniha po stranách (průzkum 6. 12. 2026)

Z webů tiskáren a fotoslužeb, čteno 6. 12. 2026; nic z toho jsme zatím nevytiskli.

- **Česká CEWE hotové PDF nebere.** Služba „PDF to Book“ běží jen u zahraničních CEWE (Maďarsko, Velká Británie); česká
  adresa té služby vrací chybu 404 a stránky fotoknih o PDF nic nepíšou. Kniha jde do českého programu CEWE fotosvět jen
  **po stranách jako obrázky**: každá strana PDF jako obrázek 300 dpi (např. `pdftoppm -r 300 -png kniha.pdf strana`)
  vložený přes celou stranu i se spadávkou. Text se tím stane obrázkem; ostrost ověř na zkušební straně.
- **Formát:** CEWE „Velká A4“ je přibližně 21 × 28 cm, ne A4 – sazba se přepne (`FORMAT=fotokniha`, ořez 210 × 280 mm,
  spadávka 3 mm) a strany se zalomí znovu. Přesný rozměr v milimetrech na webu není; odečti ho v programu po založení knihy.
- **Počet stran:** nejméně 26, přidává se po 4 stranách. První strana leží vpravo, poslední vlevo, dvojstrany mezi tím jako
  v knize – sudá strana sazby je levá. Krátkou knihu doplň stranami (poznámky, prázdný list), ne roztažením textu.
- **Obálka** se dělá přímo v editoru (fotka a název); hřbet podle počtu stran dopočítá program sám.
- **Návody k PDF službě** (britský a maďarský) chtějí spadávku 3 mm, obálku s přesahem 10 mm, sRGB a 300–360 dpi; hodí se
  jako vodítko i pro cestu přes obrázky.
- **Copy centra s pevnými deskami** berou hotové PDF A4, ale požadavky na data většinou nezveřejní. Bezpečné PDF pro ně:
  přesně A4 bez spadávky a bez ořezových značek, fotky, mapy a barevné plochy nejméně 10 mm od kraje (tisknou na list A4
  bez ořezu), obrázky 300 dpi ve výsledné velikosti, sRGB, sudý počet stran (u tiskárny knih s šitou vazbou dělitelný 4).
  Nátisk nenabízejí; kvalitu ukáže jen zkušební kus.
- **Tiskárny knih** (šitá vazba V8, PUR) mají lhůty v týdnech, ne dnech – na termín (Vánoce, výročí) počítej s nimi včas.

### Kontrast, tenké čáry a drobné písmo v tisku (1. 12. 2026)

Co vypadá na monitoru jemně, tiskárna umí ztratit: světle šedou čáru nebo drobné písmo skládá z rastru a domácí inkoustová
tiskárna je navíc rozpije. Držíme se těchto mezí; u každé je napsáno, co říkají návody tiskáren pro přípravu podkladů
(čteno 1. 12. 2026) a co je naše vlastní opatrnost:

- **Tmavá čára nejméně 0,25 b., tónovaná (šedá, barevná) 0,5 b.** Návody: 0,25 b. pro tmavou čáru v ofsetu (Tradeprint,
  Onlineprinters, Jukebox Print), 0,5 b. pro světlou čáru na tmavém podkladu (Onlineprinters) a pro digitální tisk (Jukebox
  Print). Pro tónovanou čáru návody číslo nedávají, jen varují, že se rozpadne na tečky; 0,5 b. je u ní naše volba.
- **Písmo nejméně 6 b., tónované raději 8 b. a drobný text tmavý.** Návody: text v 50–60% šedé se v malé velikosti
  nedoporučuje (PrintIndustry.com), 6 b. uvádí Jukebox Print jako příklad nejmenšího písma. Hranice 8 b. pro tónované písmo
  je naše volba, v návodech není.
- **Kontrast měř číslem proti bílé**, ne od oka na monitoru (poměr jasů jako u pravidel přístupnosti webu). U nás: text
  #26221c 15,8 : 1, popisky #3f392f a #4a443a nad 9 : 1, šedá záhlaví a čísel stran #6b6459 5,8 : 1, linky #d9cfbd 1,5 : 1.
- **Náhled kontroluj na bílém pozadí** (pravidlo 13 řádu podoby) a ve skutečné velikosti, ne zvětšený.
- **Před objednávkou vytiskni doma několik stran ve skutečné velikosti:** stranu s mapou státu, stranu s rodinným listem
  a poznámkami a stranu s fotografií. Co se ztratí na domácí tiskárně, je kandidát na ztmavení nebo zesílení.

Co jsme upravili a co ne: hranice a názvy států v mapách jsou ztmavené a zesílené (oddíl Mapy). **Šedé drobné písmo
(#6b6459, 7,5–9 b.) a světlé linky šablony (#d9cfbd, 0,2–0,3 mm, tedy 0,57–0,85 b.) jsme neměnili a v tisku nezkoušeli** –
linky jsou tloušťkou nad mezí, ale s kontrastem 1,5 : 1 jsou přesně ta světlá tónovaná čára, před kterou návody varují;
rozhodne zkušební výtisk.
Zdroje: Tradeprint (help.tradeprint.co.uk, heslo Hairlines), Onlineprinters (onlineprinters.ie, Line weight), Jukebox Print
(support.jukeboxprint.com, nejmenší velikost písma), PrintIndustry.com (blog, p=10842).

### Zásobník střípků (příprava, 24. 11. 2026)

Aby se při psaní a sazbě nemusely znovu procházet všechny podklady, vedeme předem jeden seznam **střípků**: nejmenší kus, který
v knize může stát sám (osud, drobnost dokladu, doslovná citace zápisu, citace z rozhovoru s rodinou, obrázek s popiskem, číslo doby).
Každý střípek má pevný odkaz do zdroje a knižní údaje (kam v knize, tón, stav). Co už žije jinde (zajímavost, otázka, voják, pojem),
nese střípek jen jako odkaz, ne jako kopii – jinak by vznikl druhý zdroj pravdy, který se rozejde s daty.

## Modely a role

| Krok | Kdo |
|---|---|
| ladění stylu, koncept, šablona sazby | hlavní session s autorem (silný model, jen tahle fáze) |
| sběr kontextu doby | Sonnet, výstup do vlastní složky, stránkovat do konce, „hotovo" až s výčtem, co se nenašlo |
| karty doby, psaní kapitol (plán) | Opus (vlastní agent „kronikář" se zadáním: každé tvrzení buď v datech, nebo v kartě doby, nebo v poznámce jako otázka) |
| faktická kontrola kapitoly | kritik s čerstvým kontextem, nikdy slabší model než autor, proti datům webu a kartám; u zkušebních kapitol dvě kola |
| stylistická revize | druhý model (GPT) jen u kapitol bez žijících osob |
| sazba podle hotové šablony | Sonnet |

## Otevřené otázky

- Kolik práce dá celá kniha (máme 33 stran zkušební sazby se dvěma kapitolami; odhad 10–12 kapitol × kronikář + kritik + oprava).
- Jak dopadne tisk: export pro tiskárnu (PDF/X, CMYK, spadávka 3–5 mm, hřbet podle počtu stran) jsme zatím nezkoušeli.
- Zda Sonnet zvládne souvislý text kapitoly stejně jako Opus – nemáme měření.

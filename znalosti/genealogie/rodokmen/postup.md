---
tema: Rodokmen s Claude Code – postup práce
autor: Marek
vytvoreno: 2026-11-05
aktualizovano: 2026-12-16
platnost_do: 2027-05
jistota: vyzkouseno
tagy: [genealogie, rodokmen, postup, agenti, familysearch, aron, negativni-vysledek, skeny]
---

# Postup práce

## 1. Zásady, které se nám vyplatily

1. **Rodokmen je důkazní řetěz.** Každý údaj má stav a odkaz na pramen (snímek, film, výřez na disku). Stav osoby a zápisu
   i stav jistoty každého údaje popisuje [`jistota-a-kontrola.md`](jistota-a-kontrola.md).
2. **Kandidát nepatří do dat.** Zápis, u kterého je ztotožnění slabé, žije jen v deníku hledání: film, snímek, strana,
   souřadnice zápisu a plné čtení. Povýšení na zápis je pak jen stažení snímku. Na webu by kandidát vypadal jako doklad.
3. **Hledá se od nejmladší události zpět** (úmrtí → sňatek → křest). Křest naslepo bez rejstříku nehledej.
4. **Číslo domu je kotva identity, ale jen uvnitř jedné číselné řady.** Tři stejnojmenné rodiny v jedné slovenské vsi
   1833–1847 rozlišilo jen číslo domu a jména dětí. Naopak ztotožnění „podle shody domů" přes přečíslování nám kritik
   vrátil: převodní tabulka dala staré číslo 27 → nové 49. Nejdřív zjistit rok nové řady, do té doby ztotožňovat jmény a původem.
5. **Dvě osoby stejného jména se spojí, až když sedí manželka, věk a dům.** Signál omylu: „téže" dvojici se rodí děti
   10 měsíců po sobě.
6. **„Nenalezen" není „nebyl".** Do deníku se píše prošlý rozsah (které snímky, které roky) a co zbývá.
7. **Výklad doby se štítkem jistoty u každé věty** (doloženo · dobový kontext · pravděpodobné · domněnka · nevíme).
   Příklad přešlapu je v [`chyby-a-pouceni.md`](chyby-a-pouceni.md).
8. **Ke každému zápisu celá strana knihy a původ obrázku** (archiv, fond, signatura nebo film, strana, snímek, odkaz,
   datum stažení). Výřez bez záhlaví strany je pro druhého čtenáře slepý – neurčí rok ani sloupce.
9. **Každé povolání a stav s vysvětlením, co tehdy znamenal** (slovníček; na webu jako vysvětlivka po najetí myší).
10. **Rozhovory s rodinou jen z doslovného přepisu**, ne z převyprávění ([`rozhovory-s-rodinou-nahravky.md`](rozhovory-s-rodinou-nahravky.md)).
11. **„Není“ platí až po druhé cestě** (od 23. 11. 2026). Že pramen neexistuje, není online nebo že v něm osoba není, se smí napsat
    až po ověření dvěma nezávislými cestami. Jeden dotaz nebo jeden pomocník dává jen „dotazem X nenalezeno“ a položku seznamu
    nenalezeného, kterou zopakuje někdo jiný jiným postupem (oddíl 2, „Negativní výsledek“).
12. **Před hledáním v nové obci řetězec obec → fara → panství → okres → archiv a fond**, s roky – farnost se měnila. U nás se
    třikrát ukázalo, že obec patřila (aspoň v některých letech) k jiné faře nebo panství, než jsme předpokládali; pravidlo jsme
    převzali od druhého rodokmenu (projekt kamaráda).

## 2. Jak procházíme knihy

### FamilySearch (přihlášený prohlížeč uživatele)

1. **Katalog farnosti → tabulka filmů a kde v nich začínají roky.** Ulož ji hned první den; nám vznikla až třetí a stála hodiny.
2. **Rejstřík vždy s hvězdičkou a zkráceným kmenem** (`Adamkovi*`, `Ros*`, `Vasz*` i `Vas*`). Pravopis se měnil
   (Adamkovits asi do 1850, pak Adamkovics); indexátor čte koncové -s jako -r; dvojí příjmení dělí.
3. **Listuje se od nejmladší události.** Adresa snímku `…/search/film/<číslo filmu>?i=<index>&cat=<katalog>`; index je od
   nuly a počítá se z celého filmu, ne z položky. Pořadí položek na filmu nemusí odpovídat katalogu (ověřit podle značek END).
4. **Snímek je dvojstrana**, často nafocená dvakrát. Čísla stran navazují – duplikát není mezera.
5. **Čtení se zvětšením:** nejdřív přehled v měřítku 0,6 (rozvržení, rok v záhlaví), pak svislé pruhy v měřítku 1; na sloupec
   jmen stačí pás asi 300 px. Průchod „přehledem" bez zvětšení přehlédne – úmrtí z roku 1895 jsme našli až napodruhé.
6. **U smíšených manželství obě knihy** (římskokatolická i řeckokatolická). Sňatek bývá u nevěsty, děti podle otce.
7. Trvalý odkaz u snímku začíná `3:1:`, u záznamu rejstříku `1:1:`. Citujeme obojí, k tomu film, snímek, stranu a číslo zápisu.
8. **Když tlačítko „Stáhnout" nic neuloží:** obrázek v plném rozlišení otevřít v přihlášeném prohlížeči, skriptem ve stránce
   zapsat do schránky a ze schránky uložit na disk (skript `schranka_png.sh` ve skillu). Zápis do schránky
   (`clipboard.write`) visí, dokud stránka nedostane klik – klikni do stránky těsně před zápisem.

### ARON a české knihy

1. Svazek najde `aron_search.py "Obec"`, snímek stáhne `aron_img.py` (nástroje skillu sarsonj). Síť jen přes brzdu
   `slusne.py` ze skillu sarsonj, i u pomocníků.
   **Ověř souvislost čísel stran.** U jednoho svazku v nasnímání chyběly strany 182–189; bez kontroly by z toho byl
   negativní výsledek „zápis tu není". Mezeru zapiš a nahlas archivu.
2. **Pramen hledej i názvem původce, ne jen druhu.** Sčítání 1921 našich vsí leželo ve fondu „Okresní úřad", hledání slova
   „sčítání" ho minulo: `aron_search.py "<obec>" "Okresní úřad"`.
3. **Rejstřík nejdřív, ale rok ověřit na každé straně.** Některé rejstříky nemají roky v souvislém pořadí a řadí se po
   písmenech ženicha.
4. **U dvoustrany s rodiči vpravo zarovnat řádky čísly domů na obou stranách.** Pomocník nám četl sousední řádek jako hledaný.
5. Co je jen popsané a nemá snímky (prázdné `digitalObjects` v detailu záznamu), jde do seznamu žádostí na archiv.
6. **Ruční rejstřík knihy čti po sloupcích** (od 18. 11. 2026): plné rozlišení rozřezané na svislé pruhy a každý pruh shora dolů
   (`tools/mapa_knihy.py … --sloupce 4`, skill sarsonj od 0.10.x). Autor skillu má doklad „v rejstříku oddaných není – a bylo tam
   třikrát“. Projdi i písmena, pod která mohl písař jméno zařadit: Š psané „St“, W místo V a O, C/K, G/K. Negativ bez čtení po sloupcích
   je jen orientační. První den po zavedení pravidlo chybělo v zadání pomocníků a žádný ze sedmi nástroj nespustil – negativy toho dne
   vedeme jako orientační.

### Negativní výsledek: „není“ až po druhé cestě (od 23. 11. 2026)

Pomocník po jednom dotazu do katalogu městského archivu napsal, že civilní matrika pro roky 1909–1919 „není online“, a navrhl žádost
na archiv. Druhý pomocník ji týž den našel dotazem na zkratku s číslem svazku. Stejně dopadlo „sčítání pro naše obce online není“
(leželo ve fondu okresního úřadu). Celý deník hledání jsme proto prošli:

| Co | Kolik (23. 11. 2026) |
|---|---|
| tvrzení „pramen neexistuje / není online / je bez snímků“ | 40: na jednom dotazu 16, na dvou dotazech téhož nástroje 14, na dvou nezávislých cestách 4, potvrzeno archivem 0, **už vyvrácených 5** (zbytek mezi stupni) |
| hledání osoby v prameni bez nálezu | 290: s dokladem rozsahu 62, kniha po zápisech bez kontrolního zápisu 103, orientačně nebo zmenšeně 60, jen rejstřík 30, databáze, tisk a mapy 35 |

Skoro všechna „svazek v archivu není“ stála na jediném způsobu hledání (dotaz podle názvu obce); strom fondu v prohlížeči ani soupis
matrik archivu jsme do té doby nepoužili ani jednou. Čísla sečetl skript pomocníka nad 491 řádky deníku, stupně jsou jeho úsudek.

| Stupeň | Co znamená | Jak se to smí napsat |
|---|---|---|
| 0 | jeden dotaz nebo jeden pomocník | „dotazem X nenalezeno“ |
| 1 | dva různé dotazy téhož nástroje (jiný tvar, zkratka, číslo svazku, bez diakritiky) | „v katalogu nenalezeno (dotazy X, Y)“ |
| 2 | dvě nezávislé cesty (jiný portál, strom fondu v prohlížeči, soupis knih na webu archivu, katalog FamilySearch) | „online není (cesty X a Y, datum)“ |
| 3 | potvrzeno archivem | „archiv potvrdil“ |

- Stupeň 0 a 1 není výsledek, ale **položka seznamu nenalezeného** (co se hledalo, čím, stupeň, co na tom visí, jak zkusit jinak).
  Druhou cestu dělá jiný pomocník s jiným zadáním, který dostane, co zkoušel první.
- Žádost na úřad ani odložení větve nevzniká na stupni 0 a 1. Každý běh hledání vezme ze seznamu aspoň pět položek své větve.
- **Diakritika oběma směry:** některé portály ji ignorují (Kramerius vrátí u příjmení shodného s obecným slovem každý výskyt), jiné
  hledají doslova – dotaz bez háčku v policejních přihláškách Národního archivu nepokryl tvar s háčkem.
- U osoby v prameni (druh B): negativ „zápis z data D v úseku není“ platí, jen když D leží mezi prvním a posledním zápisem prošlého
  úseku a měsíce jsou přečtené, ne odhadnuté.
- Zadání pomocníka: „Když pramen nenajdeš, napiš přesně, jakými dotazy a cestami jsi hledal, a navrhni dvě další cesty. Nepiš, že
  pramen není.“ Kritik bere stupeň 0 nebo 1 vydaný za „není“ jako zásadní nález.
- Návod se seznamem cest podle archivu: [`skills/rodokmen-jistota/reference/negativ-a-opakovani.md`](../../../skills/rodokmen-jistota/reference/negativ-a-opakovani.md).

### Co vždy uložit k nálezu

Celou stranu, výřez zápisu, výřez záhlaví, rámeček čteného místa, přepis po sloupcích a překlad, původ obrázku.
Šest kroků skillu (svazek, zápis, výřez, rámeček, přepis, osoba) děláme vždy celé. Po dávce pouštíme kontrolu dat skillu
a vlastní kontrolu návaznosti stromu (viz [`jistota-a-kontrola.md`](jistota-a-kontrola.md)).

- **Kolize klíče:** před zápisem nového zápisu ověř, že jeho klíč v datech ještě není (stejnojmenní v jednom roce dostanou jiný klíč).
  Skript skillu `zapis.py` ve verzi 0.10.2 přepis odmítne jen tehdy, když by se ztratilo pole; s přepínačem `--sloucit` nevaruje
  vůbec (ověřeno v kódu 23. 11. 2026). Když u nového zápisu vypíše „změněno“, obnov jen přepsanou položku z gitu, nikdy celý soubor –
  při souběžné práci by návrat smazal cizí necommitnuté zápisy.
- **Skeny od rodiny** (od 23. 11. 2026, první sada deset skenů TIFF 300 dpi): originál do projektu mimo git, číslo skenu v názvu
  souboru zachovat (rodina na čísla odkazuje v rozhovorech), po kopii porovnat otisk MD5, ke složce soubor `ZDROJE.md` (odkud, kdy,
  kdo). Kvalitnější sken nahrazuje starší fotku z mobilu – i s údaji o původu obrázku. Originály u člověka, který je dodal, nemazat.
- **Nedotažené výsledky pomocníků:** na začátku každé dávky projít výsledky pomocníků od začátku minulého běhu a porovnat je
  s deníkem a daty. Jednou jsme tak našli 22 přečtených a nezaložených zápisů, podruhé 11 kandidátů, kteří leželi jen v pracovních složkách.

### Doplňkové kolo po každé dávce

Kontrolní seznam, který jsme převzali z jiného rodokmenového projektu: sčítání (1921, 1930), mapy (stabilní katastr,
vojenská mapování), kniha nebo monografie obce, regionální tisk, legionáři, hřbitov, vystěhovalci. Řádek v deníku
se píše i pro negativní výsledek. Hned první průchod našel sčítání 1921 pro tři vsi, které naše dřívější rešerše minula.

### Plošný průchod rejstříků malých farností (8. 11. 2026)

Místo hledání jednoho jména projdou pomocníci rejstříky (abecední seznamy, které vedl farář) malých farností celé, po
desetiletích, a opíšou každý řádek s příjmením rodů ze stromu; teprve potom se výsledek porovná se stromem a nejcennější
řádky se ověří v knize. Rozdělení 8. 11. 2026: čeština levnější model, kurent (latinsko-německý rukopis před 1858) nejsilnější model, porovnání se stromem
nejsilnější model. Od 20. 11. 2026 dáváme levnějšímu modelu jen tištěné nebo dobře čitelné česky psané prameny; čtení rukopisu
a ztotožnění nejsilnějšímu (pomocníci na levnějším modelu končili na rejstřících s kurentem a na hustých indexech po jednom písmenu,
pět zbytečných kol).
- **Výnos:** 2 065 řádků ze tří farností; 60 řádků přehledu navázaných na 34 osob přímé linie. Přinesl hlavně **sourozence
  a rodiny kolem známých předků** (u tří párů po 9–10 dětech a sedm jejich úmrtí), novou generaci jen tam, kde se zápis potom
  otevřel: z osmi ověřovaných kroků vyšly tři (sňatek 1844 = tři generace výš, křest 1855, sňatek bratra 1904), pět bylo negativních.
- Žádný řádek rejstříku nezměnil údaj doložený z knihy; našlo se 9 rozporů rejstřík × kniha nebo mezi dvěma čteními rejstříku.
- **Rejstřík je ukazatel, ne zápis.** Do dat jde až po otevření zápisu v knize. U každého řádku značka, jak byl čten
  (výřez v plném rozlišení × zmenšená strana, kde mohou být čísla domů o řádek vedle).
- Výsledek zapisuj s tím, co **nepokryl** (svazky, písmena, roky) – jinak se příště začne znovu od začátku.
- **Negativ z rejstříku podle písmene** platí jen s opsanými prvními a posledními třemi příjmeními strany: 13. 12. 2026 dva pomocníci
  četli stranu jiného písmene a vyvodili, že křest v rejstříku chybí a rejstřík je neúplný.

### Kmotři a svědci jako stopy (8. 12. 2026)

Kmotři, svědci a porodní báby v už přečtených zápisech jsou levný zdroj stop: rodiny si kmotrovaly navzájem a příbuzný se v nich
objeví dřív, než ho najdeš ve vlastním zápisu. Nápad jsme převzali z jiného rodokmenového projektu, kód je náš a vázaný na naše
data (není součástí skillu): skript prošel přepisy 774 zápisů, vytáhl 1 674 osob ve vedlejších rolích a navrhl 58 hypotéz,
kdo z nich je příbuzný (shoda příjmení, obce a domu s osobou ve stromu). Ruční kontrola dvou vzorků po 15: obstálo 12 a 11.
Nejcennější výsledek byla opora k otevřené otázce, která ze dvou kandidátek je předek – dvě rodiny si kmotrovaly navzájem.
Hypotéza o kmotrovi je stopa do deníku a otázka pro další hledání, ne údaj ve stromu; 58 hypotéz zatím nikdo neověřil v zápisech.

## 3. Pomocníci a dlouhé běhy

- **Prohlížečový agent:** strop asi 150 volání, vlastní karta, výstupní soubor psaný průběžně (tabulka snímek → rok, počet
  zápisů, hledaná jména ano / ne). Drahé je opakované posílání dlouhého kontextu s obrázky, ne přemýšlení.
  Proto krátcí agenti a obrázky předávané cestou k souboru, hlavní session bez obrázků.
- **Na FamilySearch jeden prohlížečový agent v celé session.** Agenti sdílejí skupinu karet a při úklidu je zavírají.
- **Přihlášení ověřit v prohlížeči před startem**, ne z paměti. Drží hodiny, ne dny.
- **Pomocník nepíše do dat.** Zapisuje hlavní session s výřezy a protokolem; stav „doloženo" až po ověření na snímku.
- **Pojistky pro pomocníky, kteří čtou obrázky:** jeden obrázek na jedno čtení, dávka nejvýš asi 20 výřezů (autor čísla ho
  21. 11. opravil z 35 – v kontextu pomocníka se drží asi 20 obrázků a starší vypadnou bez chyby), konec po dvou nezobrazených
  obrázcích, kontrolní známý zápis v dávce, žádné čekací smyčky, rejstřík po sloupcích, u ztotožnění vyjmenovat opory i protiklady.
- **Kritik je součást zápisu dávky**, ne volitelný krok na konci. Jeden noční běh skončil dřív, než kritik viděl dva zápisy;
  od té doby fronta jmenuje, co ještě oponenturou neprošlo. Zadání kritika chce oba směry – viz [`jistota-a-kontrola.md`](jistota-a-kontrola.md), oddíl 3.
- **Výpis dopadu změny po dávce:** skript porovná data před dávkou a po ní a vypíše všechna místa, kde se změněný údaj objevuje
  (věty o osobě, stránky obcí a domů). Každé místo se opraví, nebo se napíše, proč platí dál; kritik dostane výpis jako kritérium.
- **Před nočním během zkontroluj volné místo na disku**, když pomocníci stahují velká PDF (kroniky, knihy): u druhého rodokmenu
  došel disk uprostřed noci. Převzaté meze: pod 10 GB volna nestahovat, soubor nad 200 MB jen po ohlášení.
- **Před dlouhým během:** kontrola dat a testy jako výchozí stav (ať se pozná, co rozbil běh), plán běhu se stropem
  spotřeby, pravidla pro pomocníky v jednom souboru. **Strop limitu předplatného určuje uživatel při spuštění** a stojí v plánu
  běhu (u nás 26. a 27. 11. 2026 „nejvýš 80 % týdne, od 75 % nové pomocníky nespouštět“, 28. 11. „neřešit“) – běh ho sám nemění.
- **Souběžně nejvýš 3–4 pomocníci na nejsilnějším modelu.** Při 4–6 souběžných se pětihodinový limit předplatného (tarif Max 20×)
  vyčerpal dvakrát za noc, podruhé už se čtyřmi (25. 11. 2026); strop 3–4 je odhad, ne změřená mez. Úsporu nehledáme v levnějším modelu u čtení rukopisu a ztotožnění, ale v tom, že řídící
  konverzace čte jen závěry pomocníků a zadání nese kritéria kritika předem. Změřené tempo: při 3–4 souběžných roste pětihodinový
  limit asi o 1 % za minutu (26. 11. 2026) – na noc stačí 3; když limit zastaví víc pomocníků najednou, souběh snížit na 3.
- **Souběh se počítá i po archivech** (28.–29. 11. 2026): ARON nejvýš 2, Porta fontium 1, Archiv hl. m. Prahy 1 a jeden pomocník
  v prohlížeči, o kterého se střídají FamilySearch, eBadatelna SOA Praha, MyHeritage a PERO.
- **Pomocníka, kterého přerušil limit, po obnovení probudit zprávou**, ne spouštět nového – pokračuje ve vlastní rozdělané práci
  a nic se nečte dvakrát (27. 11. 2026 takto dokončili dva zapisovatelé a dva pomocníci).
- **Větev bez výtěžku odložit:** po několika pomocnících bez nálezu za sebou zapsat, co prošlo a se kterým stupněm, a uvolnit místo
  jiné větvi (28. 11. 2026 jedna větev po sedmi pomocnících, poslední čtyři bez nálezu).
- **Dávka zápisu nejvýš 15 zápisů, uložení po každé.** Před uložením a při každém zastavení běhu strojová kontrola úplnosti
  (každý klíč z protokolu je v datech a má obrázky; žádný výsledek pomocníka neleží jen v pracovní složce) a celá sada testů.
- **Kontrola průběhu po každé dávce jiným modelem** (od 28. 11. 2026 na pokyn uživatele), vedle oponentury obsahu. Ptá se na
  jiné věci než kritik zápisů: jsou převzaté všechny složky pomocníků (počet řádků deníku ve složce proti deníku u **všech** složek
  běhu), má každý negativ položku seznamu nenalezeného a stupeň, proběhlo doplňkové kolo, jsou opravy z oponentury opravdu v datech,
  držel se souběh. Čtyři kontroly 28.–29. 11. 2026 našly: u jedné složky převzaty jen 4 z 12 řádků deníku, jinde 10 nepřevzatých
  složek, chybějící doplňkové kolo, opravy po oponentuře zapsané jen zčásti (3 ze 13) a jeden zásadní nález („jediný“ na stupni 0;
  ten našla i oponentura obsahu). Nepřevzaté složky, chybějící doplňkové kolo a nedotažené opravy oponentura obsahu nevidí – čte
  zápisy, ne složky pomocníků.
- **Celá sada testů ne souběžně se zapisovatelem.** Trvá u nás 17–20 minut (28. 11. 2026); puštěná ve chvíli, kdy zapisovatel mění
  data a sestavuje web, padá (25. 11. 2026: 19 neúspěšných) a není to doklad vady. Po dávce cílené kontroly, celá sada mezi dávkami
  a vždy před koncem běhu.
- **Pomocník spory nerozhoduje.** Věta „spor rozhodnut“ nebo „rozhoduji pro…“ ve výsledku pomocníka se nepřebírá; přejmenování osoby
  a sloučení stejného páru ve dvou větvích (ztráta předků) až po verdiktu uživatele
  ([`skills/rodokmen-jistota/reference/sporna-mista.md`](../../../skills/rodokmen-jistota/reference/sporna-mista.md)).
- **Na noční dávku druhého modelu a strojového čtení nespoléhat:** 29. 11. 2026 GPT přes Codex vyčerpal limit předplatného ChatGPT
  ve 3:16 (13 z 51 výřezů) a úloha PERO čekala ve frontě služby do konce běhu; čtení naslepo samostatným procesem doběhlo 51 z 51.
- **Časy a data z příkazu `date`.** Milníky psané z hlavy se rozešly se skutečností o desítky minut.
- **Skripty, které si pomocník napíše v dočasné složce, hned zkopírovat do projektu** (rejstřík ztrát se stránkováním,
  volání databáze VÚA) – po skončení session se ztratí.
- **Sběrači bez prohlížeče nečtou PDF** (nástroj na čtení webu PDF neotevře). Odborné PDF stáhnout a převést `pdftotext`, ne
  spoléhat na shrnutí.

### Co jsme převzali od druhého rodokmenu a co vědomě ne (23. 11. 2026)

Druhý rodokmen (projekt kamaráda; jeho návrhy z 21. 11. 2026 na pojistky a vlastní rozšíření skillu) jsme prošli bod po bodu; výběr i jeho
zapracování oponoval kritik (výběr: 6 vážných výhrad, žádná zásadní; zapracování: 1 zásadní – pravidlo pro sdílení ven bylo volnější
než naše –, 6 vážných, 4 menší; vše zapracováno).

**Převzali jsme:** řetězec obec → fara → panství před hledáním; záměnu sloupců jako typickou chybu (data ohlášek čtená jako datum
sňatku, svědek nebo kmotr jako hledaná osoba – u nich 4 případy za týden); negativ jen s datem uvnitř prošlého úseku; dávku výřezů
asi 20; kontrolu místa na disku; diakritiku dotazu oběma směry; toleranci věku (u dětí ±2 roky, u starých lidí ±5 a víc); tři písařské
pasti s čísly (samotné „X.“ je obvykle říjen, „Xbris“ prosinec; číslo zápisu u data se plete se dnem; jméno přes zlom řádku);
kontrolu nezávislosti dokladů (vlepený výpis z matriky je opis; zápis nalezený podle pramene A a pramenem A „potvrzený“ je kruh);
postup pro sdílení know-how ven (seznam zakázaných slov z dat a nezávislý čtenář).

**Vědomě jsme nepřevzali** – a proč, ať se to příště neposuzuje znovu:

| Jejich řešení | Proč ne u nás |
|---|---|
| kontrola `osoby.py` jako spustitelného kódu | `osoby.py` se u nás generuje z wiki a test hlídá, že nese jen data |
| GEDCOM z volného textu | máme strukturované údaje osob, GEDCOM se skládá z nich |
| brána před pushem | náš repozitář nemá vzdálené úložiště |
| kopie skillu připnutá na verzi | aktualizujeme vlastním skriptem s kontrolou rozdílů |
| stupnice jistoty u1–u6 | máme sedm pojmenovaných stavů (do 11. 12. 2026 čísla 1–7; navíc „zápisy si odporují“) |
| hlídač Moravského zemského archivu | Moravu zatím neprocházíme; otevřít znovu, povede-li tam některá větev |
| lokální strojové čtení rukopisu | zkoušeli jsme PERO přes web; jako čtenář nestačí, jen detektor |
| jejich náhled webu, sazba a katalog | máme vlastní web a sazbu |
| kandidáti zapsaní do dat | u nás jen deník; na webu by kandidát vypadal jako doklad |
| pomocníci a kritik na levnějším modelu | kontrola nikdy slabší model než autor; tam, kde hrozí ztráta kvality, silnější model |
| výtěžek MyHeritage mimo osoby | **převzato 27. 11. 2026** v podobě fronty k ověření v matrikách – do dat až přečtený zápis ([`myheritage-shody.md`](myheritage-shody.md)); do té doby jsme vedli hypotézy úrovně 6 přímo u osoby |
| „shoda tří cizích stromů je silná stopa“ | cizí strom u nás nikdy není opora |

Montáž výřezů do jednoho obrázku jsme převzali jen nástrojem skillu sarsonj a jen na hledání, ne na čtení.

## 4. Šetrnost k serverům archivů

| Server | Co se stalo nebo jaký je limit | Jak to děláme |
|---|---|---|
| **ARON** (SOA Hradec Králové) | V noci 5.–6. 11. 2026 trvalo stažení jednoho snímku 9–14 minut – počítej s tím při plánu běhu. 1. 11. 2026 jsme pustili čtyři pomocníky po pěti stahováních a portál byl 6,5 hodiny nedostupný (padl i web archivu; zda šlo jen o nás, nevíme). | Nejvýš 2 souběžná stahování, všechno přes brzdu `slusne.py` (mezipaměť snímků, odstupy). |
| **FamilySearch** | Podle dokumentace skillu sarsonj hrozí blokace po zhruba 1 000 požadavcích. Za měsíc běhů jsme na ni nenarazili, **27. 11. 2026 v 1:51 přišla první CAPTCHA** po 20 minutách práce pomocníka (117 archů sčítání) a od té doby u nás FamilySearch stojí, dokud ji uživatel nevyřeší. Bez přihlášení vrací hledání nulu, i když záznamy existují; výzvu k přihlášení a CAPTCHA rozliš podle textu stránky (27. 11. v 1:20 se CAPTCHA jen „zdála“). | Jen cílené listování v přihlášeném prohlížeči uživatele, žádné hromadné stahování. |
| **slovakiana.sk** | Bez limitu, který bychom narazili. | 80 sčítacích archů vsi s odstupem 6 s. |
| **Hungaricana, Library of Congress, HathiTrust, Ancestry, BillionGraves** | Bez prohlížeče 403 nebo ochrana proti robotům. | Jen prohlížeč; skripty ne. |
| **Arcanum** | Podmínky zakazují skripty a skládání dlaždic map. | Jen ruční prohlížení; uživateli připravíme přesné adresy. |
| **MyHeritage, Ancestry** (placené) | Podmínky MyHeritage zakazují skripty i nástroje s umělou inteligencí; riziko zrušení účtu a právních kroků. | Bez rozhodnutí uživatele je agent neprochází; přihlašuje se a CAPTCHA řeší uživatel. Cesta, kterou jsme zkusili a o které rozhoduje uživatel po přečtení podmínek: shody s cizími stromy na MyHeritage čte pomocník s umělou inteligencí v přihlášeném prohlížeči skriptem v kartě – to je automatizovaný přístup, který podmínky MyHeritage zakazují; jen čtení, 10 s mezi stránkami, jeden pomocník v prohlížeči najednou (28. 11. 2026: 851 shod za 5 h 40 min bez CAPTCHA – [`myheritage-shody.md`](myheritage-shody.md)). |
| **eBadatelna SOA Praha** | Dvakrát v noci HTTP 503 (26. 11. 2026 4:51, 29. 11. 2026 4:45). | Jen v prohlížeči, jeden pomocník; po 503 brzda pro ten den stop. |
| **Archiv hl. m. Prahy** | 28. 11. 2026 43 snímků jedním pomocníkem, brzda nezasáhla; starý katalog jen do 30. 11. 2026, pak nový katalog v prohlížeči. | Jeden pomocník. |
| **Porta fontium** (SOA Plzeň) | Zkušenost zatím jen z 28.–29. 11. 2026; limit neznáme. | Nástroj skillu sarsonj přes brzdu, jeden pomocník. |
| **Kramerius (SVK Hradec Králové, NK ČR), Wikipedia/Commons** | 6. 11. 2026 za jedno dopoledne 403 a 429; OCR SVK HK odmítá tempo dotazu za 2–4 s. | Web, který dvakrát odmítl, se ten den nezkouší; Kramerius SVK HK a Hungaricana pak šly v prohlížeči ([`kontext-doby-a-vojaci.md`](kontext-doby-a-vojaci.md)). |

**Pravidlo od 6. 11. 2026:** když archiv nebo knihovna odmítne skript (403, ochrana proti robotům, JavaScript), pokračuje se
přes Claude in Chrome v přihlášeném prohlížeči uživatele – šetrně, stránku po stránce. Když odmítne i prohlížeč, ten den konec.

## 5. Evidence a web

**Aktuální stav (14. 11. 2026, doplněno 23. 11.) je v [`data-a-web.md`](data-a-web.md)**: wiki osob, obcí, domů, pojmů, útvarů, doby a pramenů,
třídění, lint, web oddělený od šablony. Odrážky níž jsou historie do 8. 11.; kde se liší, platí `data-a-web.md`
(zejména: od 10. 11. 2026 záplaty šablony skončily, stránky webu upravujeme přímo).

- **Od 7. 11. 2026 je každá osoba jeden soubor Markdown** (hlavička YAML s poli, tělo „Co víme" a „Poznámka"); `osoby.py`
  formátu skillu se z nich generuje a ruční zásah do něj obnova odmítne. Před generováním běží kontrola souborů (chyby zastaví
  obnovu). Důvod: 191 osob v jednom pythonovém souboru se špatně upravovalo a dvě session si přepisovaly práci.
- Data vedeme ve formátu skillu sarsonj (`osoby.py`, `zaznamy.json`, `svazky.json`, `prepisy.json`); osoby mají navíc
  vlastní pole `x` s jemnějším stavem a stavy jistoty u údajů. Zdroj pravdy je od začátku v datech webu, ne v tabulce v textu
  (převod po čtyřech dnech nás stál jednu noc).
- Web šablony doplňujeme vlastními stránkami: Doba (události doby u života osoby, se zdrojem), Prameny, Sourozenci,
  Americká větev, Osa životů, Rodina kolem osoby, blok „Jak jisté jsou údaje". Od 7.–8. 11. 2026 navíc: časová osa života
  na stránce osoby (období, místa ze zápisů, události doby, partner a děti), dějiny domů (kdo kdy v domě žil, mapy, kresba
  z knihy obce), stránka Vojáci, slovníček povolání (57 hesel), zajímavosti podle rodů a poznámky osob ve třech částech
  (co víme / co je nejisté a proč / sbalené „jak jsme to ověřovali" – poznámky se jinak mění ve výzkumný deník).
- ~~**Šablonu skillu neupravujeme ručně.**~~ *(Dřív platilo, do 10. 11. 2026; dnes jsou stránky webu naše a upravují se přímo, nástroje skillu dál jen skriptem aktualizace.)* Naše změny jsou záplaty, jedna záplata na jeden soubor šablony, a aktualizace
  běží skriptem (záloha, nová šablona, záplaty, sestavení, kontrola). Aktualizace 0.5.0 → 0.7.0 proběhla s jediným ručním zásahem, 0.7.0 → 0.9.2 bez ručního zásahu do stránek.
  Dvě poučení z ní: (1) skill od 0.8.0 ukládá kopii šablony do `.skill_sablona/` a změnu autora v upraveném souboru jen odloží
  „ke kontrole" – náš skript by hlásil „beze změny", proto tu složku maže (chytily to testy); (2) **co autor ze skillu odebere
  (u nás nástroj k jednomu archivu, stažený na žádost archivu), u nás nemažeme bez otázky** – skript to vypíše a rozhodne člověk.
- Export do GEDCOM 5.5.1 pro MyHeritage vlastním skriptem: přímá linie i boční příbuzní; nejistí předci s poznámkou, u zemřelých
  fakta a prameny; žijící jen jméno, datum a místo narození a sňatek (bez poznámek, rodných čísel a adres); u narozených po 1900
  bez řádku úmrtí a volné poznámky.
- Test, že `osoby.py` obsahuje jen data (soubor se načítá jako Python, takže by v něm mohl být kód).
- Deník hledání, seznam žádostí na úřady (hotová PDF k odeslání), zajímavosti a poznámky pro autora skillu vedeme jako on.
- **Žádosti a e-maily úřadům** (od 26. 11. 2026): matriční úřad podle místa události a přílohy vyhlášky 207/2001 Sb., ne podle
  bydliště (zásadní nález kritika nad našimi koncepty); adresa ověřená na webu adresáta; jeden e-mail na adresáta se vším a před
  konceptem hledání domény adresáta v odeslané i přijaté poště; forma podle toho, co uživatel skutečně odeslal. Agent píše jen
  koncepty, odesílá uživatel. Postup: [`skills/rodokmen-jistota/reference/zadosti-uradum.md`](../../../skills/rodokmen-jistota/reference/zadosti-uradum.md).

## 6. Soukromí

- Repozitář rodokmenu je jen místní, bez vzdáleného úložiště. Do místního webu jde všechno; omezení (žijící jen jménem
  a rokem, citlivé údaje se souhlasem) platí pro cokoli, co opouští počítač.
- K druhému modelu (GPT) jdou jen výřezy zápisů, nikdy údaje o žijících.
- Čtení naslepo běží jako samostatný proces mimo repozitář. Pomocník spuštěný ve složce projektu má v kontextu jména
  z dat a čtení pak není slepé (podrobně v [`cteni-a-ocr.md`](cteni-a-ocr.md)).
- Před oslovením nalezených příbuzných v cizině musí být spojení doložené dokladem; píše uživatel, jedním dopisem jednomu člověku.
- Nájemce hrobu v evidenci hřbitova je žijící osoba – nepatří do sdílených výstupů.
- **Sdílení know-how ven (i tohle repo):** historická jména a události starší 100 let ano, žijící a události mladší 100 let ne – ani
  jménem, ani obcí s číslem domu. Před předáním seznam zakázaných slov vygenerovaný z dat (jména a příjmení žijících a všech osob
  s událostí po roce 1925, i ženské tvary), `grep -i` celého balíčku a nezávislý čtenář. Strojový sken u druhého rodokmenu minul
  19 zbytků, které čtenář našel; u nás kritik 8. 11. chytil tři úniky.
- Z přepisů rozhovorů s rodinou vynecháváme napomínání dětí a soukromé pasáže bez přínosu; nahrávku bez přínosu mažeme.

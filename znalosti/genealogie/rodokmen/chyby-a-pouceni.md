---
tema: Rodokmen s Claude Code – časté chyby a poučení
autor: Marek
vytvoreno: 2026-11-05
aktualizovano: 2026-12-31
platnost_do: 2027-11
jistota: vyzkouseno         # každá chyba se nám skutečně stala, s datem
tagy: [genealogie, chyby, pouceni, validace]
---

# Časté chyby a poučení

Každý řádek se nám skutečně stal (28. 10. – 13. 12. 2026). Většinu chytil kritik (agent s čerstvým kontextem; do 10. 11. jsme
chtěli jiný model než autor dávky), druhé čtení naslepo nebo test. Chyby z nahrávání a přepisu rozhovorů jsou
v [`rozhovory-s-rodinou-nahravky.md`](rozhovory-s-rodinou-nahravky.md), oddíl Pasti.

## 1. Chyby v pramenech a ve čtení

| Chyba | Případ | Jak se jí vyhnout |
|---|---|---|
| Rejstřík zaměnil sloupce | křest 1815: rejstřík FamilySearch udělal z kmotrů (kněz s manželkou) rodiče; cizí strom chybu převzal | rejstřík je jen ukazatel; čte se snímek |
| Špatný film nebo položka | křest 1846 hledán v římskokatolické knize sousední farnosti, byl v řeckokatolické knize vsi | u smíšených manželství obě knihy; pořadí položek na filmu ověřit podle značek END |
| Přehlédnutí bez zvětšení | úmrtí 1895 přehlédnuto, při druhém průchodu nalezeno | negativní průchod platí jen se zvětšením na sloupec jmen |
| Číslo domu čteno jako věk | úmrtí 1852–1853 | vždy uložit záhlaví sloupců a číst podle něj |
| Měsíce 7bris–Xbris | 7bris čteno jako červenec, je září | tabulka zkratek; čtenář napíše, jak zkratku vyložil |
| Číslice 4 × 11 | sňatek 1845 čten 4. 5. místo 11. 5., narození 1848 4. 6. místo 11. 6. | porovnat s jinou čtyřkou nebo jedenáctkou téže ruky na téže straně |
| Shoda tří čtení jednoho výřezu vydaná za doklad | rodné příjmení 1839 čtené třikrát shodně a špatně, správně Hrnčířová podle křtu 1818 jinou rukou | nezávislý je jiný zápis jinou rukou, ne jiný čtenář téhož výřezu ([`cteni-a-ocr.md`](cteni-a-ocr.md)) |
| Pomocník slil dva řádky a spletl měsíc | 1809 „Pudluka (?)" = „Pilaře / Sedlaka" přes zlom řádku; 1846 „18. ledna" místo „18. února" s poznámkou „kniha je správně" | čtení pomocníka je jen nález a souřadnice; do dat až druhé čtení naslepo a třetí zvětšení, i když pomocník píše „jasné" |
| Pomocník opsal otce z očekávání a spletl řádek | křest 1819: četl 5. řádek jako hledaný a dosadil očekávané jméno; správně 6. řádek | zarovnat řádky čísly domů; jméno rodiče rozhodovat tvarem písmen, ne shodou se stromem |
| GPT jako hlas u kurentu i u tištěných formulářů | 5 z 9 výřezů kurentu 1792–1818 a 4 z 5 latinských formulářů 1852–1864 s chybou v údaji do dat | GPT jen jako levný detektor míst k prověření |
| Druhý čtenář bez záhlaví | u křtu 1884 nemohl určit rok, výřez neměl záhlaví | k výřezu řádku vždy výřez záhlaví a celou stranu |
| Datum razítka čtené jako datum události | na rodinné listině je datum u razítka datem vystavení výpisu, ne úmrtí | u listiny odlišit datum události od data vystavení a ověření |
| Duplicitní snímky čteny jako mezera | dvojstrany nafocené dvakrát | čísla stran navazují, duplikát přeskočit |
| Velké T čtené jako F | matka dětí čtena dvěma čtenáři shodně Farkas, správně Takács | iniciálu porovnat s písmenem téže ruky ve známém slově |
| Čtení naslepo nebylo slepé | výřezy pojmenované jménem osoby, čtenář jako pomocník s kontextem projektu | anonymizovaná dávka mimo repozitář, čtenář jako samostatný proces |
| Čtenář naslepo přenesl jméno mezi výřezy | příjmení z křtu 1754 přeneseno do sňatku 1778 téže rodiny, kde na snímku stojí jiný tvar | do jedné dávky nejvýš jeden zápis téže rodiny nebo domu |
| Iniciála čtená špatně | příjmení zapsané jako „Krymund“, kritik ho opravil na Reymund (18. 11.) | iniciálu porovnat s písmenem téže ruky ve známém slově |
| Číslo převzaté od pomocníka bez vlastního čtení | přípis u křtu 1841 čtený „860“, spíš „850“ (zásadní nález kritika) | čtení pomocníka je nález, ne hodnota do dat; řídící session ho čte sama na snímku |
| Zmínka bez křížku vzata za doklad, že osoba žila | předek veden jako „žil 1878“, zemřel 1848 | chybějící křížek u jména v pozdějším zápisu (otec nevěsty, rodič) neznamená, že osoba žila; před „žil v roce X“ hledat úmrtí |
| Údaj o službě převzatý bez zápisu | „14 let služby“, úmrtní zápis 1848 uvádí 19 | délku a místo služby brát ze zápisu, který je uvádí |
| Městský obvod z pozdější listiny čtený podle staršího členění | „Praha VIII“ z listiny vydané po roce 1949 jsme četli podle členění roku 1909 a prošli několik farností, civilní i evangelické matriky; narození 1909 bylo v obci, která k Praze tehdy nepatřila | u obvodu nebo okresu z listiny zjistit, k jakému roku členění platí, a hledat ve všech obcích dnešního obvodu |
| Rok narození rodiče opsaný v matrice chybně | křest dítěte 1909 i úmrtí otce 1914 mají u otce stejný chybný rok narození (o pět let); křest otce, jeho sňatek a úmrtí děda dávají jiný | rok narození z pozdějšího zápisu je vodítko; hledat ±5 let a opřít se o sňatek a úmrtí rodičů |
| Kniha oddaných řazená podle obce nevěsty | sňatek hledán v oddílu obce ženicha, oddíl bez nálezu; kniha řadí podle obce nevěsty | sňatek hledat nejdřív v oddílu a farnosti nevěsty |
| C. a k. pluk hledaný pod svým číslem | „matriky pluku online nejsou“; byly, vedené pod nástupnickým československým plukem („matriky pěšího pluku 22 a předchůdců“) | útvar hledat i pod nástupcem a předchůdci |
| Hledání bez diakritiky | databáze policejních přihlášek hledá doslova; dotaz bez háčku nositele s háčkem nenašel | dotaz vždy s diakritikou i bez ní a ve všech pravopisech |
| Rejstřík s chybným datem | rejstřík uváděl křest k 14. lednu 1789; v sedmi oddílech knihy k tomu dni zápis není, křest téhož jména byl 17. června jiným rodičům (28. 11. 2026) | nález i negativ z rejstříku potvrdit v knize |
| Rejstřík čtený na straně jiného písmene | dva pomocníci četli stranu písmene R jako P a vyvodili „křest v rejstříku chybí“ a „rejstřík je neúplný“ (13. 12. 2026) | k negativu opsat první a poslední tři příjmení strany |
| Tvar téhož jména vzatý za spor | latinský, německý a český tvar jedné vsi a jednoho příjmení (Omplotz × Amplotz) snížil jistotu údaje; kritik to vrátil u tří osob (12. 12. 2026) | pravopisné a jazykové podoby téhož jména spor nejsou |

## 2. Chyby v úsudku

| Chyba | Případ | Jak se jí vyhnout |
|---|---|---|
| „Nenalezen" vydáno za „nebyl" | předek nenalezen v křtech 1797–1816 → „musel být pokřtěn jinde" | psát rozsah, který prošel, a co zbývá; absence v rejstříku není absence v knize |
| Cizí strom jako doklad | spojení dvou generací ze stromu bez zdrojů; sčítání 1930 ho pak zpochybnilo | stav „cizí strom"; rozhodne doklad (rodný list) |
| Sloučení dvou osob podle jména | dvě osoby stejného jména † 1846 s manželkou „Mária" a s manželkou Anna | ztotožnění otevřené, dokud nesedí manželka, věk a dům |
| Ztotožnění podle shody čísel domů přes přečíslování | sňatek 1809 „doloženo shodou domů" s rokem 1841; převodní tabulka dala staré 27 → nové 49 | číslo domu je opora jen uvnitř jedné číselné řady |
| Pramen hledán jen názvem druhu | rešerše hledala v ARON slovo „sčítání" a uzavřela, že sčítání online není; svazky 1921 ležely ve fondu „Okresní úřad" | hledat i podle původce; „není online" až po kontrole detailu svazku |
| Ztotožnění podle podobného jména obce | dvě obce s podobným jménem (Vidoň a Vidonice) brané jako jedna; vazba rodu padla | obec ověřit v soupisu obcí a farností, ne podobností názvu |
| Slovo, které doklad neobsahuje | „vojín v záloze u jezdeckého pluku" → „byl jezdec" | štítky jistoty u výkladu doby ([`jistota-a-kontrola.md`](jistota-a-kontrola.md)) |
| Příbuzenský vztah z hlavy | v ukázce knihy prababička jako „babička" | vztah počítat z čísla osoby skriptem, kritik kontroluje každé „pra-" |
| Osoby domu z názvů souborů | dějiny domů: 41 z 97 dvojic dům × osoba chybných | osobu k domu brát z obsahu zápisu |
| Jedno číslo, dva významy | „(č. 26)" v poznámkách jednou číslo osoby, jindy domu | před strojovým vytěžením textu ověřit, co číslo znamená |
| Poslední zápis jako konec života | osa života by u 32 osob tvrdila úmrtí, které nemáme | konec osy jen z úmrtního zápisu, jinak otevřený |
| Závěr z úzkého inventáře | „nikdo z rodiny nebyl zajatý" platilo hodinu – inventář neznal slovo „kanonýr" a zajetí bočního příbuzného | inventář spouštět znovu a výraz rozšiřovat; závěr „nikdo" jen s výčtem, co se hledalo |
| Úrovně jistoty z poznámky místo z přepisu | šest jedniček se opíralo o zápis, kde byl údaj čten s „(?)" | úroveň podle přepisu, oponent řádek po řádku |
| „Pramen není online“ po jednom dotazu | civilní matrika velkého města „není online“ – jiný pomocník ji týž den našel dotazem na číslo svazku; při inventuře 5 takových „není“ už vyvrácených | „není“ až po dvou nezávislých cestách; do té doby „dotazem X nenalezeno“ a položka seznamu nenalezeného ([`postup.md`](postup.md), oddíl 2) |
| Opora shozená celá, ač nerozhodovala jen část | kritik: parte uložené v rodině „nic nerozlišuje“ (mezi dvěma kandidáty téhož jména); my oporu vyřadili úplně – a tím i doklad, že jde o příbuzného | zadání kritika oběma směry; „nerozlišuje“ není „nemá váhu“ ([`jistota-a-kontrola.md`](jistota-a-kontrola.md), oddíl 3) |
| Kritik rozhodoval čtení písma | jeho „třetí zvětšení“ se čtyřikrát otočilo (obec 1839, rodné příjmení, číslo domu 1788, číslo na razítku) | kritik čte se znalostí předchozích čtení; spor rozhodne druhý zápis, jiný pramen nebo člověk nad stránkou sporných míst |
| Úmrtí připsané předkovi, který později žije | † 1869 připsáno muži, který 1872 dával svolení ke sňatku syna (zemřel muž téhož jména z jiné rodiny) | před připojením úmrtí projít pozdější události osoby; shoda s cizím stromem je podnět, ne opora |
| Předek zaměněn za staršího sourozence téhož jména | předek veden jako narozený 1818 – ten zemřel týž rok; předek je bratr narozený 1820 | dva křty téhož jména týmž rodičům → hledat úmrtí staršího |
| Kruhová opora | číslo domu podpíralo ztotožnění, ale samo bylo z téhož ztotožnění odvozené (zásadní nález kritika, 21. 11.) | u každé opory se zeptat, zda nevznikla z věci, kterou podpírá |
| Skrytý negativ „jediný“ | „jediný ženich toho jména v rejstřících oddaných 1711–1806“ jako opora ztotožnění, ač rejstřík byl čtený zčásti; s větami „není / nenalezen“ bez stupně 14 zásadních nálezů kritika za 26.–29. 11. 2026 – nejčastější zásadní nález vůbec | „jediný“, „žádný jiný“, „první“ potřebují doklad rozsahu a stupeň ověření jako „není“; ztotožnění opřít o jiný doklad (`skills/rodokmen-jistota/reference/negativ-a-opakovani.md`, bod 8) |
| Návrh cizího stromu zapsaný k osobě | do 27. 11. jsme shody z MyHeritage vedli jako hypotézy úrovně 6 u osoby; z návrhů ověřených v matrikách bylo pak vyvrácených 191 a potvrzených 94 (řádky návrhů, 29. 11. 2026) | návrhy do fronty k ověření, do dat až přečtený zápis ([`myheritage-shody.md`](myheritage-shody.md)) |
| Sloučení páru ve dvou větvích bez dokladu | pomocník navrhl, že stejný manželský pár ve dvou liniích je jedna dvojice předků (ztráta předků); opora jen stav „odvozeno“ a kontrola průběhu našla výklad, na který věk seděl lépe (29. 11. 2026) | obě osoby, oba výklady, otázka a sporné místo; slučuje až člověk ([`skills/rodokmen-jistota/reference/sporna-mista.md`](../../../skills/rodokmen-jistota/reference/sporna-mista.md)) |
| Pomocník „rozhodl“ spor | výsledek pomocníka nesl „rozhoduji pro…“ u sporu dvou příjmení matky (29. 11. 2026) | rozhodnutí pomocníka se nepřebírá; nové doklady do dávky, přejmenování až po verdiktu člověka |
| „Doloženo“ z matrik vlastním výkladem | řídící konverzace v noci zvedla na „doloženo“ 2 566 údajů; 2 153 z nich jen z matrik, 1 322 z jediného zápisu – tuhle část uživatel odmítl, zvýšení z listů a dokladů pravidlo potvrdilo (13. 12. 2026) | pravidlo jistoty podle zdroje schvaluje uživatel a řídící konverzace ho nerozšiřuje ([`jistota-a-kontrola.md`](jistota-a-kontrola.md), oddíl 2) |
| Údaje z rodinných listin snížené jako „opis“ | rodný list dítěte opisuje rodiče z dokladů – 12. 12. 2026 sníženo 12 údajů; uživatel pravidlo 13. 12. zrušil, snížení jsme vraceli (deník uvádí 11 opravených poznámek o snížení) | list dokládá sám, i jako opis, i rodiče a děti, které jmenuje; pravidlo opisu (opis a originál jsou jeden zápis) platí jen pro zápisy v knihách |
| Výpočet sporu bral starší čtení proti novému | verdikt „spor potvrzen“ počítal i dvojici starších čtení proti novému a u 10 ze 41 polí snižoval neprávem (zásadní nález kritika, 12. 12. 2026) | rozchod potvrzuje jen dvojice, v níž je nové čtení, a žádné nové čtení nesmí číst jako my |
| Tabulka „kdo co četl“ psaná z hlavy | na stránce sporných míst prohozené „náš přepis × čtenář bez nápovědy“, čtení jiného křtu připsané sousednímu, úmrtí syna vydané za úmrtí otce (13. 12. 2026) | řádky „kdo co četl“ skládat skriptem z přepisů a souborů čtení podle klíče zápisu; stránku dostane kritik před otevřením uživateli |
| Plán, který měnil data podle shody čtení | první verze plánu dovolovala sundat značku nejistoty po shodě nového čtení s naším a brala zápisy citované u doloženého údaje za pravdu i pro jiné pole (dva zásadní nálezy kritika, 10. 12. 2026) | shoda čtení jednoho výřezu není doklad; zkušební sadu se „známou pravdou“ ověřit po polích, ne po zápisech |
| Matriční úřad podle bydliště | koncepty e-mailů úřadům určily obvod podle bydliště rodiny, ne podle místa události; obec vedená jako část sousední byla samostatná (zásadní nález kritika, 26. 11. 2026) | obvod z přílohy vyhlášky 207/2001 Sb. podle místa události ([`skills/rodokmen-jistota/reference/zadosti-uradum.md`](../../../skills/rodokmen-jistota/reference/zadosti-uradum.md)) |

## 3. Chyby v provozu

| Chyba | Případ | Jak se jí vyhnout |
|---|---|---|
| Možné přetížení archivu | během čtyř souběžných pomocníků po pěti stahováních byl ARON 6,5 hodiny nedostupný; padl i web archivu, příčinu neznáme | nejvýš 2 souběžná stahování, brzda `slusne.py` ze skillu sarsonj |
| Číslo z hlavy | věk, roky, počty v próze bez kopie ze zápisu | číslo kopírovat ze záznamu; po přepočtu najít a opravit starou hodnotu ve všech výstupech |
| Čas a datum z hlavy | milníky 17:35–18:35 psané odhadem, skutečnost 17:20–17:51 | čas vždy z příkazu `date` |
| Ruční úprava datového souboru přepsala sousední osobu | číslo jedné osoby přepsáno číslem sousední, osoba by tiše zmizela | do nahrazovaného úseku nebrat řádek další osoby; test na opakovaná čísla |
| Běh skončil před oponenturou | kritik neviděl dva zápisy noční dávky | kritik je součást zápisu dávky; fronta jmenuje, co ještě neprošlo |
| Aktualizace skillu odebrala nástroj | autor stáhl nástroj k jednomu archivu na jeho žádost, my ho při aktualizaci smazali bez otázky | co autor odebere, vypsat a rozhodnout ručně; staré návody každé verze schovávat |
| Aktualizace hlásila „beze změny" | nová verze skillu odkládala změny autora do kopie šablony; chytily to až testy | po aktualizaci porovnat počty (osoby, rodiny, zápisy, místa) a pustit testy |
| Pět webů odmítlo skript za jedno dopoledne | Kramerius, Hungaricana, Wikipedia (403, 429) | dvakrát odmítl = ten den ne; pak prohlížeč, ne konec |
| Skripty pomocníka v dočasné složce | rejstřík ztrát a volání VÚA by se po session ztratily | hned zkopírovat do projektu |
| Přihlášení vypršelo uprostřed běhu | dva prohlížečoví pomocníci přerušeni odhlášením z FamilySearch, běh čekal přes 20 minut na přihlášení | přihlášení ověřit v prohlížeči před startem; drží hodiny, ne dny |
| Tatáž informace o osobě na třech místech | strukturované údaje, věty s jistotou a věty „Co víme“; oprava bydliště změnila stránku obce, ale ne osu života | každý fakt na jednom místě, ostatní se z něj generuje ([`data-a-web.md`](data-a-web.md)) |
| Nový tvar dat bez ostatních čtenářů | strukturované údaje dostaly stránky webu, ale ne nástroje knihy; vojáků podle zdroje 9, 13, nebo 16 | ke každé změně tvaru dat seznam všech skriptů, které ho čtou, a test na shodu |
| Pravidlo bez testu se přestalo dodržovat | 97 ze 133 zápisů před 1850 nemělo zapsané povinné čtení naslepo (u části proběhlo, jen se nezapsalo) | co se má dodržovat, má test; jinak za týden neplatí |
| Šest etap webu bez prohlídky | stavělo se dál na návrhu, který nikdo neviděl nad náhledem | po každé viditelné změně krátká prohlídka, další etapa až po ní |
| Nové pravidlo chybělo v zadání pomocníků | první den po zavedení čtení rejstříků po sloupcích nástroj nespustil žádný ze sedmi pomocníků | pravidlo zapsat i do souboru pravidel pomocníků běhu a dát kritikovi jako kritérium |
| Doslovná oprava od kritika vnesla novou chybu | ve třech ze šesti druhých kol oponentury karet doby našel kritik chybu, kterou do karty vnesla jeho vlastní oprava z prvního kola | doslovné znění opravy od kritika je návrh; kartu po opravách vždy pustit do druhého kola |
| Pomocník neuložil výsledek | nástroj Write v Claude Code odmítá podagentovi soubor `report.md` (i `summary`, `findings`, `analysis`); dva čtenáři tak přišli o výstup | výstup pojmenovat `vysledek-<úkol>.md` a v zadání napsat, že zápis je výslovně požadovaný |
| Dávka obrázků přes kapacitu pomocníka | převzaté číslo 35 výřezů na pomocníka; autor ho opravil na asi 20 – starší obrázky z kontextu vypadnou bez chyby | dávka asi 20 výřezů, 10 celých stran; pomocník vypíše, co neviděl |
| Přečtené a nezaložené zápisy | 22 zápisů přečtených pomocníky a nezapsaných do dat; jindy 11 kandidátů jen v pracovních složkách | na začátku dávky porovnat výsledky pomocníků od minulého běhu s deníkem a daty |
| Příliš mnoho souběžných pomocníků na nejsilnějším modelu | při 4–6 souběžných se pětihodinový limit předplatného (Max 20×) vyčerpal dvakrát za noc, podruhé už se čtyřmi; všichni stáli | držet 3–4, zapisovatel a kritik se počítají; změřené tempo při 3–4 je asi 1 % pětihodinového limitu za minutu (26. 11. 2026), na noc stačí 3; přerušené pomocníky po obnovení probudit zprávou, ne spouštět nové |
| Zastavený běh bez převzetí | dva pomocníci doběhli až po zastavení, jejich čtyři nálezy nikdo nepřevzal; 15 padajících testů se našlo až večer při revizi | při zastavení vypsat běžící pomocníky do fronty, strojově ověřit úplnost dávky, pustit celou sadu testů |
| Příliš velká dávka zápisu | zapisovatel dostal 37 zápisů, opravy dvou oponentur, deník a seznam negativů najednou; po zastavení 290 neuložených souborů a protokol se zástupnými slovy | dávka nejvýš 15 zápisů, uložení po každé; opravy z oponentury zvlášť |
| Výsledky pomocníků nepřevzaté do deníku | ze složky pomocníka s 12 řádky deníku převzaty 4; jinde 10 nepřevzatých složek (28.–29. 11. 2026); oponentura obsahu to neviděla, čte zápisy | po každé dávce kontrola průběhu jiným modelem: počet řádků deníku u všech složek běhu, negativy, doplňkové kolo ([`postup.md`](postup.md), oddíl 3) |
| Vlastní hook měnil čtení naslepo | hook kontroly závěrečné zprávy běžel i v samostatných procesech čtení naslepo: 122 z 285 odpovědí vráceno k přepsání, ve 27 ubyly značky nejistého čtení (?), v 5 zmizely všechny (28. 11. 2026) | hook strojové běhy přeskakuje; po změně hooků zkušební čtení s otazníkem ([`cteni-a-ocr.md`](cteni-a-ocr.md), oddíl 4) |
| CAPTCHA, která nebyla | 27. 11. 2026 v 1:20 se zdálo, že FamilySearch chce CAPTCHA, a běh ho vynechal; šlo to (skutečná CAPTCHA přišla v 1:51); 28. 11. šlo jen o odhlášení | text stránky přečíst, nehádat; přihlášení i CAPTCHA řeší uživatel |
| Celá sada testů souběžně se zapisovatelem | 19 neúspěšných testů, protože zapisovatel zrovna měnil data a sestavoval web (25. 11. 2026) | po dávce cílené kontroly, celá sada (u nás 17–20 minut) mezi dávkami a před koncem běhu |
| Noční plán stál na druhém modelu | GPT přes Codex vyčerpal ve 3:16 limit předplatného (13 z 51 výřezů), úloha PERO čekala ve frontě služby do konce běhu (29. 11. 2026) | na noční dávku GPT a PERO nespoléhat; u každého čtenáře psát, kolik výřezů skutečně četl |
| Starý katalog archivu končí | katalog pražského archivu oznámil ukončení k 30. 11. 2026; nástroje na něm postavené od 1. 12. 2026 nefungují a zbývá pomalejší cesta prohlížečem | při každé aktualizaci skillu sarsonj přečíst změny návodů k archivům a rozdělanou práci v končícím katalogu dodělat včas |
| Test, který kopíruje celý projekt | jeden běh sady testů zapsal 79 GB (3,6 GB na test) a disk počítače došel uprostřed nočního běhu (5. 12. 2026) | test, který potřebuje kopii projektu, bere klon jedné vzorové kopie za běh, uklízí hned po sobě a má strop velikosti |
| Hledání v gitu přes skeny | `git grep` se vzorem přes repozitář se skeny vyčerpalo paměť počítače a systém ukončil 509 procesů (macOS, 5. 12. 2026); paměť ztrácí knihovna macOS pro hledání vzorů na řádcích binárních souborů, git ji volá na každý řádek | hledat jen v textových souborech (`git grep -I`, hledání změn vzorem v historii nikdy s přepínačem, který čte binární soubory jako text); u nás to od 6. 12. 2026 hlídá hook, který `git grep` bez `-I` zablokuje |
| Vlastní strop počtu snímků | řídící konverzace si do plánu dopsala strop 150 snímků jednoho portálu a v souhrnu ho vydávala za strop portálu; celodenní běh skončil kolem 14:00 místo nejpozději ve 23:10 (11. 12. 2026) | stropy počtu snímků a stažení jen se souhlasem uživatele; platí tempo brzdy a odmítnutí archivem |
| Čtenář naslepo s příkazovým řádkem | `--allowedTools "Read"` čtenáře neomezilo, při zkoušce si pouštěl příkazový řádek na ořez obrázků (10. 12. 2026) | spouštět s `--tools "Read"` ([`cteni-a-ocr.md`](cteni-a-ocr.md), oddíl 4) |
| Limit nejsilnějšího modelu došel uprostřed běhu | samostatný týdenní limit jednoho modelu došel ve 23:50 a zastavil poslední třetí zvětšení 39 polí (12. 12. 2026) | před během zjistit limit každého modelu, na kterém plán stojí, a v plánu napsat, co se při jeho vyčerpání odloží |
| Oponentura souhrnu před hotovými výstupy | kritik souhrnu běhu nenašel stránku sporných míst a výsledek testů – v době kontroly ještě nebyly (zásadní nález, 11. 12. 2026) | souhrn dát kritikovi až po vzniku všech výstupů, na které odkazuje |
| „Vymyšlená“ rodina se skutečnými daty | vzorová rodina pro obrázkový i jazykový model mimo počítač měla jiná jména, ale data narození a úmrtí odvozená od skutečných příbuzných (5. 12. 2026); přišlo se na to až při kontrole před sdílením | vzor pro model mimo počítač vymyslet celý, i data; před sdílením porovnat každé datum vzoru – den, měsíc i rok zvlášť – s daty v projektu |
| Soubor stromu prošel kontrolou, a přesto byl vadný | kontrola konzistence hledala rozpory v letech; ručním srovnáním s daty se našla obec zaměněná za jinou, přídomek „ml.“ jako příjmení, místa sňatku a úmrtí ze zápisu někoho jiného, hypotézy podané jako fakt a interní poznámky (25. 12. 2026) | hotový soubor porovnat s daty osobu po osobě, po každé změně čištění textu znovu – první oprava zahodila věty 34 lidem |
| Čištění textu tiše mazalo skutečné údaje | filtr interních odkazů nechal u 16 poznámek čísla řádků deníku a na 9 místech smazal skutečné roky (30. 12. 2026) | export hlídá obojí: interní slovo ven nejde a každá ztráta slova musí mít zapsaný důvod, jinak se soubor nezapíše |
| Smyčka dotazů do databáze | pomocník poslal asi 2 000 dotazů po 0,3 s; pravidla běhu tempo pro databáze s vyhledávacím polem neuváděla (21. 12. 2026) | v pravidlech pomocníků tempo pro každý web zvlášť, zákaz smyčky ze stránky, první kontrola tempa už na prvním milníku |
| Kopie projektu a zálohy po testech | po jedné noci 36 kopií projektu a 15 GB mezipaměti, za tři dny přes 450 záložních složek (22.–29. 12. 2026) | nástroj, který kopii po úspěchu, chybě i přerušení smaže; úklid jako poslední krok běhu |
| Dopis za uživatele s vymyšleným údajem | místo úmrtí předka vydané za bydliště pisatele; jiný dopis nabízel doklady, které projekt nemá jako předatelné (23. 12. 2026, obojí našel uživatel před odesláním) | údaj o pisateli jen z toho, co o sobě řekl; u každého nabízeného dokladu ověřit, že soubor existuje a smí ven |
| Vlastní návod se dvěma opačnými větami | jeden oddíl návodu k mapám říkal, že otisky nesou jen parcely, druhý že nesou čísla domů; chyba v něm byla od začátku a našlo ji až čtení cizího skillu (18. 12. 2026) | rozpor ověřit na vlastní mapě; po opravě pravidla projít návod celý a starou větu smazat |
| Obecný dotaz odepsaný jako „hledání k ničemu“ | dotaz jen na jméno dal 63 milionů výsledků; formulář s rokem, místem a rodiči našel rodinu hned (23. 12. 2026) | než se hledání odepíše, vyplnit rok, místo, rodiče a druh události |

## 4. Co bychom příště udělali jinak

1. Tabulku filmů a začátků roků a zadání pro pomocníky sepsat první den.
2. Záhlaví strany a celou stranu ukládat od prvního zápisu – zpětné doplňování je samostatný velký úkol (u nás 78 zápisů).
3. Rodné a úmrtní listy z matričních úřadů žádat první den. Spojení mezi křtem v 19. století a dědečkem z 20. století
   online doložit nejde a visí na něm všechno ostatní. Americký úmrtní list má lhůtu osm měsíců.
4. Registrace do archivů a knihoven (čtenářský průkaz pro neveřejný Kramerius, účty) vyřídit předem podle plánu,
   ne až když pomocník narazí na stěnu.
5. Druhé čtení naslepo zavést od první dávky – první neshoda přišla hned u prvního zápisu (den křtu).
6. Zdroj pravdy mít od začátku v datech webu, ne v tabulce v textu.
7. Stupnici jistoty a stavy údajů zavést od první osoby; zpětné přidělování na 100 osob je celonoční běh.
8. Obrázky (mapy, noviny, fotky) stahovat rovnou v tiskovém rozlišení (aspoň 2 000 px) a s licencí – pro knihu jsme je stahovali znovu.
9. Osoby vést od začátku jako soubor na osobu, ne v jednom velkém datovém souboru.
10. Rozhovor s rodinou a sběr fotek začít hned; vyprávění 20. století v archivu není.
11. Vazby (osoba ↔ zápis, osoba ↔ kapitola knihy, voják ↔ útvar) vést oboustranně od začátku, ne dopisovat po týdnu.
12. Ke každému negativnímu výsledku od první dávky psát, čím se hledalo, a stupeň ověření – zpětná inventura 491 řádků deníku
    našla 30 tvrzení „pramen není“ na jednom nebo dvou dotazech téhož nástroje.
13. Zadání kritika psát oběma směry od první oponentury a dát mu tabulku, co která rodinná listina dokládá.
14. Rozhovory s rodinou nahrávat a přepisovat s mluvčími hned; fakta brát jen z doslovného přepisu po poslechu.
15. Pravidlo, co je „doloženo“ (podle druhu pramene, ne podle počtu čtení), sepsat a nechat schválit dřív, než dostane stav první
    údaj – převod 2 954 údajů podle nového pravidla byl u nás samostatný běh se čtyřmi oponenturami a 19 zásadními nálezy.
16. U každé otevřené otázky hned napsat, **který pramen ji rozhodne**. Otázka bez toho se vrací k dalšímu hlasování nad týmiž doklady;
    s ním je z ní úkol pro příští hledání.
17. Orientaci v knize („snímek 224 = ves X, roky 1821–1832“) ukládat jako data u knihy, ne do vět deníku. U nás jsme 53 knih zmínili
    v deseti a více řádcích deníku; dnes na to má plugin společný přehled `knihy.py`.

## 5. Kde jsme byli nejúspěšnější a kde ne

Nejvíc výnosu:
1. Snímky matrik na FamilySearch – celá slovenská větev, sedm generací hlavní linie.
2. ARON s nástroji skillu sarsonj – česká větev do let 1792–1809 během několika dní.
3. Sčítání 1930 na slovakiana.sk – celá ves najednou, zdarma.
4. Lodní seznamy a americké sbírky FamilySearch – vystěhovalci a jejich stopa.
5. Rodinné listiny – 17 osob doložených listinou, nejrychlejší cesta k nejmladším generacím.
6. Evidence hřbitova – první doklad mimo cizí strom.

Nejmenší výnos: hledání bez prohlížeče (403 a stránky vykreslované skriptem), druhý model (GPT) jako čtenář,
pražské policejní přihlášky, cizí stromy.

# Autonomní běh nad rodokmenem (bez dozoru, např. přes noc) – kontrolní seznam

Vzniklo 3. 11. 2026 z poučení pěti autonomních běhů 28. 10. – 3. 11. 2026. Každý bod má doklad, proč tu je. Obecné věci autonomního
běhu (Mac nesmí usnout, strop spotřeby, závěrečné upozornění) si řeš svým postupem; tady je jen to, co je specifické pro rodokmen.

## Před startem (jediné místo pro otázky uživateli)
1. **Přihlášení do FamilySearch ověř v prohlížeči, ne z paměti:** otevři `https://www.familysearch.org/en/home/` a hledej text
   „Research Portal“ / „Recently Viewed“; stránka s „Sign In“ = nepřihlášeno. Přihlášení drží hodiny, ne dny (3. 11. 2026 ráno
   nepřihlášeno, ač poznámka z minulé session tvrdila opak). Bez přihlášení úkoly z FamilySearch do dávky nedávej – zeptej se hned
   v první otázce.
   **Rozliš výzvu k přihlášení a CAPTCHA – přečti text stránky, nehádej:** 27. 11. 2026 v 1:20 se „zdálo“, že FamilySearch chce
   CAPTCHA, a běh ho vynechal, dokud uživatel nenapsal „zkus“ (šlo to; skutečná CAPTCHA přišla v 1:51 po 20 minutách práce pomocníka
   a od té doby u nás stojí slovenská větev); 28. 11. ve 22:03 šlo jen o odhlášený prohlížeč. Přihlášení i CAPTCHA řeší uživatel;
   náhradní cesty viz `negativ-a-opakovani.md` (index MyHeritage ani jiné portály nám snímky slovenských farností nedaly).
2. **Místo na disku:** `df -h /` jednou na startu; plánuje-li běh stahovat PDF kronik nebo knih nad 200 MB, dej pomocníkovi do zadání
   kontrolu volného místa před stažením: pod 10 GB volna nestahovat a ohlásit, soubor nad 200 MB jen po ohlášení (meze převzaté
   od druhého rodokmenu, neměřené; tam došel disk uprostřed noční dávky).
2b. **ARON odpovídá?** `curl -s -o /dev/null -w "%{http_code}" https://aron.vychodoceskearchivy.cz/` = 200 (u jiného archivu jeho portál).
   1.–2. 11. 2026 byl ARON 6,5 h nedostupný (padl i web archivu).
3. **Strop spotřeby patří do plánu běhu a určuje ho uživatel při spuštění** – měř ho, ne odhaduj (u nás procento limitu ukládá
   stavový řádek do souboru, který autonomní běh čte). U nás 3. 11. 2026 „týdenní využití do 50 %“, 26. a 27. 11. „nejvýš 80 %, od 75 %
   nové pomocníky nespouštět“, 28. 11. „týdenní limit neřešit“ – bez jeho slova strop neměň.
   **Vlastní stropy počtu snímků, stran nebo stažení nezaváděj** (pravidlo uživatele od 11. 12. 2026). Běh má neomezený počet
   snímků; platí jen tempo brzdy (`slusne.py`) a odmítnutí archivem (403/429/503, CAPTCHA = na tom webu ten den konec). Chceš-li
   strop zavést, zeptej se uživatele předem. Doklad: celodenní běh 11. 12. 2026 skončil kolem 14:00 na stropu 150 snímků jednoho
   portálu, který si řídící konverzace dopsala do plánu sama, a v souhrnu ho vydávala za strop portálu.
4. **Výchozí stav dat:** `python3 -I tools/kontrola.py` (plugin), `python3 <SKILL_DIR>/scripts/kontrola_stromu.py --data data`,
   případné testy projektu – ať se pozná, co rozbil běh a co bylo rozbité před ním.
5. Z fronty (`data/STAV.md`) vypiš, **co ještě neprošlo kritikem** – běh 2.–3. 11. 2026 skončil dřív, než kritik viděl dva zápisy;
   oponentura je součást zápisu, ne volitelný krok na konci.
6. Založ plán běhu (zadání, kritérium hotovosti, strop spotřeby, vlny, průběh) a aktuální pravidla pomocníků pro tento běh
   (nový běh = kopie posledních pravidel) – stará verze z 1. 11. dovolovala paralelní stahování `xargs -P 5` (bod Souběh níže).
   Pravidla vyjmenují **tempo pro každý web v prohlížeči, i pro vyhledávací databáze**, a zákaz smyčky dotazů ze stránky: jeden dotaz
   najednou, 5 s při hledání a 10 s při listování, po každých 15 minutách práce 3 minuty pauza. Doklad: 21. 12. 2026 je pravidla
   neuváděla a pomocník poslal do jedné databáze asi 2 000 dotazů po 0,3 s.
7. **Plán, který mění data podle nového čtení:** nejdřív si v pravidlech najdi „shoda čtení jednoho výřezu není doklad“
   (`validace-druhym-modelem.md`, bod 4) a zkušební sadu se „známou pravdou“ ověř po polích (na tom poli opravdu doložená hodnota),
   ne po zápisech. Doklad: 10. 12. 2026 první verze plánu dovolovala sundat značku nejistoty po shodě nového čtení s naším a brala
   zápisy citované u doloženého údaje za pravdu i pro jiné, sporné pole – dva zásadní nálezy kritika.

## Souběh a modely
- **ARON: nejvýš 2 pomocníci najednou, každý po jednom snímku s pauzou 3 s.** ARON byl 6,5 h nedostupný v době, kdy běželi čtyři pomocníci po
  pěti stahováních (1. 11. 2026); padl i web archivu, příčinu neznáme – držíme nejvýš 2 souběžná stahování.
- **Souběžně nejvýš 3–4 pomocníci na nejsilnějším modelu** (zapisovatel a kritik se počítají). Při 4–6 souběžných se nám pětihodinový limit předplatného (tarif Max 20×) vyčerpal dvakrát za noc – poprvé necelou hodinu
  po startu se šesti pomocníky, podruhé po hodině a půl se čtyřmi – a všichni stáli (25. 11. 2026). Strop 3–4 je odhad, ne změřená mez.
  Změřené tempo: při 3–4 souběžných roste pětihodinový limit asi o 1 % za minutu (26. 11. 2026) – na noc stačí 3. Když limit zastaví
  víc pomocníků najednou, sniž souběh na 3 (28. 11. 2026 v 17:00 stáli tři).
- **Souběh se počítá i po archivech** (28.–29. 11. 2026): ARON nejvýš 2, Porta fontium 1, Archiv hl. m. Prahy 1 a jeden pomocník
  v prohlížeči (FamilySearch, eBadatelna SOA Praha, MyHeritage a PERO se o něj střídají). Každý archiv tak má nejvýš jednoho až dva
  čtenáře s pauzami brzdy `tools/slusne.py`; kontrola průběhu (níž) to umí ověřit z časů souborů.
- **Pomocníka přerušeného limitem po obnovení probuď zprávou** (zpráva na jeho jméno), nový se nespouští – pokračuje ve vlastní
  rozdělané práci a nic se nečte dvakrát (27. 11. 2026: zapisovatel a dva pomocníci přerušení asi ve 2:45 a další zapisovatel v 9:13 takto dokončili).
- **Větev, která nic nedává, odlož:** po několika pomocnících bez nálezu za sebou zapiš, co prošlo a se kterým stupněm, a uvolni místo
  jiné větvi (28. 11. 2026: jedna větev odložena po sedmi pomocnících, poslední čtyři bez nálezu; zbytek do fronty).
- **Pojistky pomocníků čtoucích obrázky** (jeden obrázek na volání, dávka asi 20 výřezů, konec po dvou nezobrazených, kontrolní
  známý zápis, žádné čekací smyčky, rejstřík po sloupcích, ztotožnění podle `metodika.md` pluginu) vlož do pravidel pomocníků běhu
  doslova z `brief-agent-snimky.md`. Kritik dávky dostane kritérium „každý negativ z rejstříku má ‚čteno po sloupcích: ano‘, jinak
  se v deníku vede jako orientační“ (18. 11. 2026 to chybělo a sedm pomocníků nástroj nespustilo) a „každé ‚není‘ má stupeň ověření“
  (`negativ-a-opakovani.md`).
- **Seznam nenalezeného:** z každého běhu hledání se ze seznamu vezme aspoň pět položek větve, na které se pracuje, a zkusí se
  druhou cestou (`negativ-a-opakovani.md`, pravidlo 7).
- **Druhé čtení naslepo jen samostatným procesem mimo repozitář** (`scripts/slepa_davka.py` do složky mimo repozitář, pak `claude -p`
  v té složce) – podagent má jména v kontextu; `validace-druhym-modelem.md`.
- **Po každé dávce zápisů doplňkové kolo** pro nové osoby, domy a obce – `doplnkove-kolo.md`; řádek do `research_log.md`.
- **FamilySearch: jeden prohlížečový agent v celé session** (sdílí skupinu karet s řídící session; při úklidu zavírá karty).
  Karta „Research Portal“ řídící session zůstává otevřená – ověřuje přihlášení.
- **Modely – kvalita před úsporou (od 20. 11. 2026):** čtení rukopisu, hledání v knihách psaných kurentem, výklad doby, ztotožnění,
  zápis do dat a FamilySearch (listování je zároveň čtení) nejsilnější model. Levnější model jen na práci, která jistě nic neztratí
  (mechanické opravy podle hotového seznamu, vyhledání v katalogu bez čtení rukopisu, česky psané tištěné prameny) – levnější
  pomocníci na rejstřících s kurentem a hustých indexech končili po jednom písmenu, čtení nespolehlivé (8. 11. 2026, pět zbytečných kol).
- **Kontrola průběhu po každé dávce jiným modelem** (u nás na pokyn uživatele od 28. 11. 2026: „důležité milníky kontrolovat“ –
  proces, úplnost, zápis, nic nepřeskočeno). Je to druhý kritik vedle oponentury obsahu a ptá se na jiné věci: (1) jsou převzaté
  všechny složky pomocníků – počet řádků deníku ve složce proti deníku **u všech složek běhu**, ne jen u těch, které vypadají
  nepřevzaté; (2) má každý negativ položku seznamu nenalezeného a stupeň; (3) proběhlo doplňkové kolo; (4) jsou opravy z oponentury
  opravdu v datech; (5) držel se souběh a tempo v prohlížeči (tempo poprvé už na prvním milníku pomocníka). Běží po opravách dávky a před koncem běhu. Výtěžek čtyř kontrol 28.–29. 11. 2026: první
  0 zásadních a 4 vážné nálezy (u jedné složky převzaty 4 z 12 řádků deníku, chybělo doplňkové kolo), druhá 4 vážné (ze 13 oprav
  po oponentuře bylo v souborech 10 celých a 3 jen zčásti), třetí 4 vážné (10 nepřevzatých složek), čtvrtá 15 nálezů a 1 zásadní
  („jediný“ na stupni 0 – ten našla i oponentura obsahu). Nepřevzaté složky, chybějící doplňkové kolo a nedotažené opravy oponentura
  obsahu nevidí – čte zápisy, ne složky pomocníků.
- **Řídící konverzace čte jen závěry:** pomocník píše výsledek do souboru, řídící čte oddíl s verdiktem, ne celé výpisy (při jednom
  běhu dělal kontext řídící konverzace pětinu spotřeby). Zadání pomocníka nese kritéria kritika předem (štítky jistoty u každého
  tvrzení, testy, které má výstup projít, zákaz „doloženo“ bez pramene) – jinak 2–3 opravná kola na kartu.
- **Dávka zápisu nejvýš 15 zápisů, uložení po každé;** opravy z oponentury jsou vlastní malá dávka.
  **Kritik je agent s čerstvým kontextem, nikdy slabší model než autor dávky** (do 10. 11. 2026 jsme chtěli jiný model; rozhoduje
  kontext bez autorových úvah). Zadání podle `zadani-oponenta.md`.
- Nezávislé čtení nejistých jmen: silný model **naslepo** (samostatný proces, viz výš) + GPT přes `scripts/cti-vyrez-gpt.sh`
  s vlastním `prompt.txt` dávky (otázka k poli, ne „přepiš zápis“). Neshody rozhoduje třetí zvětšení, ne hlasování.

## Během běhu
- Každý nález: 6 kroků pluginu + pole `x` + celá strana a původ + `kontrola_stromu.py`.
  Zápis do dat dělá silný model s výřezy a protokolem pomocníka; řídící session ověří čtení na snímku před stavem `doc`.
- Po každé dávce zápisů: kritik + GPT na zápisy nesoucí strom; `stav_pozn` nese výsledek validace.
- Číslice **4 × 11** u otevřené čtyřky (dva písaři východočeských far 1840. let) – porovnat s jinou čtyřkou téže ruky na téže straně
  (2. 11. 2026 dvě chyby, které by změnily rok, chycené až třetím čtením).
- Rejstříky oddaných bývají řazené po písmenech ženicha a nemají roky v souvislém pořadí – ověřit rok na každé straně.
- Python s diakritikou nikdy heredokem do příkazu – skript do souboru v pracovní složce (heredok ze stdin padal na kódování).
- Pole `r` osoby jen její vlastní události; doklad o jiné osobě do `note`.
- Milníky do plánu běhu (čas, co doběhlo, spotřeba). **Čas milníku z příkazu `date` v témže volání, které milník zapisuje** –
  časy psané z hlavy se nám dvakrát rozešly s časy uložení.
- **Doslovná oprava navržená kritikem je návrh, ne ověřený text:** po zapracování jde karta nebo zápis do druhého kola. Bez druhého
  kola jen opravy, které nic nového netvrdí (překlep, tečka). Tři ze šesti druhých kol našla chybu vnesenou opravou z kola 1 (20. 11. 2026).
- **Při zastavení běhu** (uživatel, limit, konec noci): vypiš do fronty pomocníky, kteří ještě běží, s cestou jejich složky, ověř
  úplnost dávky (krok 7c skillu) a pusť celou sadu testů. Dva pomocníci nám doběhli až po zastavení a jejich nálezy nikdo nepřevzal.
- **Celá sada testů trvá u nás 17–20 minut (28. 11. 2026) a nesmí běžet souběžně se zapisovatelem:** sada puštěná ve chvíli, kdy
  zapisovatel mění data a sestavuje web, padá na testech sestaveného webu a počtů osob (25. 11. 2026: 19 neúspěšných) – to není doklad
  vady. Zapisovatel po dávce pouští cílené testy a kontroly (`kontrola_stromu.py`, `tools/kontrola.py`), celá sada běží mezi dávkami
  a pokryje i dávku předchozí; před koncem běhu a při zastavení vždy.
- **Pomocník spory nerozhoduje:** věta „spor rozhodnut“ nebo „rozhoduji pro…“ ve výsledku pomocníka se nepřebírá jako rozhodnutí –
  nové doklady jdou do dávky po čtení naslepo, přejmenování osoby až po verdiktu uživatele (29. 11. 2026 u sporu dvou příjmení matky).
  Postup sporných míst: `sporna-mista.md`.
- **Na druhé modely a strojové čtení v noci nespoléhej:** 29. 11. 2026 GPT přes Codex vyčerpal limit předplatného ChatGPT ve 3:16
  (přečetl 13 z 51 výřezů, obnova v 8:09) a úloha PERO se 49 výřezy čekala ve frontě služby od 3:12 do konce běhu bez výsledku.
  Čtení naslepo samostatným procesem doběhlo (51 z 51). Plán běhu proto nesmí stát na tom, že noční dávka GPT nebo PERO doběhne.
- **Napájení:** před startem ověř, že počítač není na baterii (`pmset -g batt` na Macu) – jeden běh startoval se 4 %.

## Na konci
`kontrola_stromu.py` (rc 0), `tools/kontrola.py`, testy projektu; řádek do deníku (osoby/zápisy před × po, agenti podle modelů,
oponentura N nálezů / zásadních / model); `STAV.md` = nová fronta (včetně „neoponováno“); commit; poučení do projektu a sem.

**Úklid po běhu (od 25. 12. 2026).** Po testech a skriptech nesmí zůstat gigabajty. U nás za tři dny zbylo přes 450 záložních složek
a 5 GB, po jiné noci 36 kopií projektu a 15 GB mezipaměti; velký úklid 25. 12. 2026 zvedl volné místo z 11 na 166 GB.
- Skript, který si před zápisem dělá zálohu do dočasné složky, ji po úspěchu smaže; test bere dočasnou složku jen z testovacího
  nástroje (`tmp_path`), ne vlastní.
- Celá sada testů běží v kopii, kterou nástroj po úspěchu, chybě i přerušení smaže; kopie projektu ručně nezakládat.
- Skripty, které potřebuje další běh, ulož před závěrečným commitem do složky běhu v projektu – dočasná složka restart nepřežije.
- Snímek strany, který už na disku je, nestahuj ani nekopíruj znovu.
- Do závěru napiš volné místo na začátku a na konci a jeden příkaz na úklid; mazání pouští uživatel. Neuvolní-li se na Macu místo ani
  po smazání, drží ho místní snímky Time Machine (`tmutil listlocalsnapshots /`).

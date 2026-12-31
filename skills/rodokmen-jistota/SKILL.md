---
name: rodokmen-jistota
description: Use when uživatel hledá předky nebo rozvíjí rodokmen, i u úvodní otázky po konkrétním předkovi – vždy ve dvojici, nejdřív obecný skill `rodokmen:rodokmen` (sarsonj/rodokmen-skill), hned po něm tento. Situace – „najdi předky“, „pokračuj v rodokmenu“, „přečti matriku“; matriky končí a není jasné, kam dál; latinský, maďarský, německý nebo cyrilský zápis; předek jako vystěhovalec do Ameriky (lodní seznamy, sčítání USA); „jak jisté to je“, „ověř zápis“, „zkontroluj strom“; noční běh, kdy hledání pokračuje samo bez uživatele; zápis nálezu do data/. Umí důkazní stavy údajů, sedm pojmenovaných stavů jistoty u každého údaje (doloženo jen doklad nebo dva nezávislé zápisy), čtení naslepo druhým čtenářem, prameny mimo matriky (sčítání, pozemkové knihy, vojenské prameny), zdroje pro Česko, Slovensko, Uhry, USA a FamilySearch a kontrolu návaznosti stromu. NEPOUŽÍVEJ na psaní a sazbu knihy rodu (rodokmen-kniha) ani na přepis nahraných rozhovorů (rodokmen-rozhovory).
---

# Rodokmen – doplněk: důkazní řetěz, Slovensko a Uhry, ověřování čtení

**Povinný první krok: není-li v této session ještě načtený obecný skill `rodokmen:rodokmen` (plugin sarsonj), načti ho teď
nástrojem Skill a teprve pak pokračuj tady.** Tento soubor plugin jen doplňuje; postup zápisu nálezu, nástroje `tools/` a pravidla
kvality jsou v pluginu a bez něj chybí. Doklad: jedna z pěti sessions s načteným doplňkem obecný skill nenačetla (2. 11. 2026).

`<SKILL_DIR>` níže = složka, ze které je tento skill načtený. Cesty `data/`, `tools/`, `vyrezy/`, `zdroje/` jsou relativní ke složce
projektu pluginu (ta, kterou založil `novy_projekt.py`). Naše skripty berou složku dat argumentem `--data <projekt>/data` nebo
z proměnné `RODOKMEN_DATA`; žádnou výchozí cestu nemají. Spouštěj je `python3` **bez `-I`** (importují sousední `spolecne.py`).

## Přehled
Rodokmen stavíme jako **důkazní řetěz**: každý údaj má stav (doloženo / doloženo listinou / pravděpodobné / dedukce / od rodiny /
cizí strom), odkaz na pramen (snímek, film, ark, výřez na disku) a druhé čtení (kritik s čerstvým kontextem + čtenář naslepo).
Hledá se **od nejmladší známé události předka zpět** (úmrtí → sňatek → křest), protože sňatky a úmrtí uvádějí věk, rodiče a číslo
domu. Číslo domu je kotva identity (pozor na přečíslování). Nic se nedomýšlí; nejisté čtení „(?)", nečitelné „[…]".

## Spolupráce s pluginem
- **Plugin dělá:** formát dat v `data/` (`osoby.py`, `zaznamy.json`, `svazky.json`, `prepisy.json`, `dokumenty.json`, `mista.json`,
  texty), nástroje `tools/` – `zapis.py` (změna jedné položky JSON beze změny formátu), `vyrez.py`, `ramecek.py`, `kontrola.py`,
  `mista.py`, `export_web.py`, `aron_*.py`, `kramerius.py`, brzda sítě `slusne.py` – a web (Astro, `web/`; vějíř, osoby, zápisy,
  mapa). Postup pro české archivy (ARON, Třeboň, Plzeň, Praha) ber z pluginu; jeho nástroje mají přednost před vlastním `curl`.
  Soubory `tools/` a `web/` jsou ze šablony – neupravovat, aktualizace pluginu je přepíše (vlastní úpravy webu drž jako záplaty).
- **Tento skill přidává:** pole `x` v `osoby.py` a rozšíření zápisů (`stav`, `stav_pozn`, `osoby`, `overeni`); stavy jistoty
  (`x.udaje`, třída pramene zápisu `trida_pramene`); čtení uherských matrik (`reference/cteni-zapisu.md`); zdroje pro Slovensko, Uhry a USA
  (`reference/zdroje-a-archivy.md`); FamilySearch jen v přihlášeném prohlížeči uživatele; nezávislé čtení naslepo a GPT;
  doplňkové kolo; skripty v `<SKILL_DIR>/scripts/`.
- **Pořadí:** nejdřív plugin, pak tento skill. Kde se liší, platí tento skill (pole `x`, stav `lst`).
- Šablona webu pole `x`, `x.udaje` ani rozšíření zápisů **nezobrazuje** – žijí v datech a hlídají je naše skripty.
- **Aktualizace pluginu (zkušenost 0.7.0 → 0.9.2):** od 0.8.0 si plugin ukládá kopii šablony do `.skill_sablona/` a změnu autora
  v souboru, který máš upravený, jen odloží „ke kontrole" – kdo drží vlastní úpravy jako záplaty, musí tu složku před aktualizací
  smazat, jinak se změna tiše nepropíše. Po aktualizaci porovnej počty (osoby, rodiny, zápisy, místa) a pusť testy.
  **Co autor z pluginu odebere** (nástroj, návod, plán procházení archivu – i na žádost archivu), nemaž bez otázky uživateli;
  staré návody si schovej. Zveřejnění webu (fáze 5 pluginu, od 0.9.0 Cloudflare) spouštěj jen na výslovný pokyn.
- **Plugin 0.10.x (stav 23. 11. 2026):** přibyl návod `reference/metodika.md` (spojování záznamů, ztotožnění,
  typické chyby) a nástroj `tools/mapa_knihy.py … --sloupce` na čtení rejstříku po svislých pruzích. Obojí tenhle skill používá
  v krocích 3 a 4 postupu; `zapis.py` od 0.10.x tiše nepřepíše položku se ztrátou pole, ale se `--sloucit` nevaruje vůbec (oddíl Zápis nálezu).
- **Plugin 0.12.1** převzat 3. 12. 2026 (podle přehledu změn pluginu: export a kontrola souboru GEDCOM; v práci jsme nové nástroje zatím nevyzkoušeli).
- **Plugin 0.12.3** převzat 10. 12. 2026: `tools/portafontium.py` stahuje v plném rozlišení i gruntovní knihy a urbáře na Porta fontium
  (adresa knihy `…/amtsbuch/…`; použili jsme ho 11.–13. 12. 2026 na gruntovní knihy, soupisy a knihy listin plzeňských panství) a návod „Když se zápis nedaří přečíst“
  (`reference/matriky.md` pluginu, 0.12.2: nejdřív zjistit příčinu – rozlišení, kontrast, písmo, kontext). Rada pluginu číst husté
  písmo z úzkých pruhů se zvýšeným kontrastem nám nepomohla: na 47 polích se známou pravdou čtenáři s pruhy nepřečetli nic navíc,
  čteme výřez bez úprav (10. 12. 2026). Web beze změny.
- **Plugin 0.13.1** převzat 28. 12. 2026: společný přehled far a knih mimo projekt (`tools/fary.py`, `tools/knihy.py`, složka
  `.rodokmen_sdilene` v domovské složce) – do které fary ves patřila, na kterém snímku začíná který rok, kde je rejstřík. Naplnili jsme ho ze svých
  dat (114 obcí, 341 knih) a před otevřením knihy se díváme nejdřív tam. Podle výpisu `aron_img.py odkazy` jsme opravili odkazy ARON ve svých datech.
  Návod ke sčítání 1857–1921 (`reference/scitani.md` pluginu) a nástroje na židovské matriky a hroby na Slovensku (`zayt.py`,
  `cintoriny.py`) jsme zatím v práci nezkoušeli. Od 0.13.1 jde plugin podle svého přehledu změn zkušebně pustit i v Codexu; naše
  skilly jsme tam nezkoušeli.
- **Plugin 0.11.x (poslední verze 0.11.1 převzata 25. 11. 2026; nástroje níž jsme zatím v práci nevyzkoušeli, popis je z přehledu změn a kódu pluginu) – co přebíráme:** `tools/folio.py` (ze 2–3 známých dvojic snímek=folio
  dopočítá snímek hledaného folia nebo strany, `--pagina`; místo listování naslepo, když rejstřík nebo jiný zápis uvádí folio),
  `mista.py pridej "Název" --souradnice <šířka>,<délka>` pro osadu, kterou OpenStreetMap nenajde, pojistku `vyrez.py` (odmítne
  vstup, který je zároveň jeho výstupem – výřez dělej vždy ze snímku celé strany, i při opravě) a `cache.py z-chromu` (celý snímek
  složený z dlaždic, které si prohlížeč sám načetl; archiv nedostane dotaz navíc).
  **AHMP Praha:** starý katalog `katalog.ahmp.cz` běžel jen do 30. 11. 2026 (oznámení na jeho úvodní stránce, čteno 25. 11. 2026) a s ním
  nástroje `ahmp_search.sh` a `ahmp_scan.py` – od 1. 12. 2026 je nepoužívej; platí jen nový katalog `digi.ahmp.cz/pragapublica` v Claude in Chrome tempem člověka
  (`portaly.md` pluginu). Staré odkazy v datech má archiv přesměrovat – ověř to na jednom zápisu, než se na ně spolehneš.
  **Pozor, máš-li osoby jinde než v `osoby.py`** (u nás wiki, `osoby.py` generovaný): `zapis.py ged` a `ged_import.py --ged-id --zapsat`
  zapisují pole `ged`/`uid` přímo do `osoby.py` – nejdřív je doplň do svého zdroje osob a generátoru. Rozdílové sloučení se stromem
  na MyHeritage (`ged_export.py --rozdil`) jsme nezkoušeli.
- **U nás se data od 7. 11. 2026 vedou jako wiki (soubor Markdown na osobu, obec, dům, pramen) a `osoby.py` se z nich generuje** –
  popis ve znalostech `znalosti/data-a-web.md`. Tenhle skill dál popisuje formát pluginu (`osoby.py` s polem `x`),
  protože s ním začíná každý; pravidla (stavy, jistota, ověření čtení) platí v obou formátech stejně.

## Když zdroj odmítá skript → prohlížeč
Když archiv, knihovna nebo databáze odmítne skript či nástroj (403, zastavení v brzdě `slusne.py`, ověření „jste člověk", stránka
jen v JavaScriptu), **pokračuj přes Claude in Chrome v přihlášeném prohlížeči uživatele** – ne „stop a hlásit". Pomocník bez
prohlížeče odmítnutí zapíše a předá úkol hlavní session nebo jedinému prohlížečovému pomocníkovi.
- V prohlížeči šetrně: jeden prohlížeč najednou, 5 s mezi stránkami (listování 10 s), žádné smyčky `fetch` ani `Promise.all`;
  dlouhý skript v kartě vyprší (asi 45 s) – text stránky čti po částech.
- **Hranice:** když odmítne i prohlížeč (403/429/503 přímo ve stránce), na tom webu ten den končíš a zapíšeš to brzdě
  (`slusne.py zastav <web> "… v prohlížeči"`). Web, který dvakrát odmítl skript, se ten den skriptem nezkouší.
- Doklad (6. 11. 2026): Kramerius SVK Hradec Králové a Hungaricana vracely skriptu 403, v prohlížeči šly.
  Obrázek z prohlížeče se ukládá přes schránku (`scripts/schranka_png.sh`).

## Soukromí rodiny – povinný krok na začátku běhu
Rodinná data jsou osobní údaje. Kde výstup zůstává na počítači uživatele (repozitář bez vzdáleného úložiště, lokální web), rozhoduje
uživatel, co tam smí být. Pro výstup, který počítač opouští (nasazený web, kniha pro příbuzné, zpráva cizímu člověku, sdílené repo,
Artifacty), platí test, ne katalog: **žijící osoba** ⇒ jen jméno a rok narození; **citlivý údaj** (příčina úmrtí, nemanželské dítě,
spor, trestní věc, nemoc, oběť války) ⇒ jen s výslovným souhlasem; **kontakt** (adresa, telefon, e-mail, profil, nájemce hrobu) ⇒
nikdy. Při zadání výstupu, který opustí počítač, polož na začátku (ne uprostřed) jedinou otázku: **„O žijících: JMÉNO A ROK /
CELÉ ÚDAJE (jen soukromý soubor) / VYNECHAT?"** – bez odpovědi platí JMÉNO A ROK.
Cizí služby: FamilySearch jen čtení v prohlížeči uživatele, MyHeritage jen podle rozhodnutí uživatele (odstavec o podmínkách níže); výřezy zápisů starších 100 let smějí k druhému modelu
(OpenAI přes Codex), údaje o žijících ne; texty žádostí úřadům s rodinnými daty k druhému modelu nejdou. Archivy šetrně – žádné
hromadné stahování (u FamilySearch podle dokumentace pluginu hrozí blokace po ~1 000 požadavcích; u nás první CAPTCHA 27. 11. 2026
po měsíci běhů, `reference/zdroje-a-archivy.md`), bez rozhodnutí uživatele se placené služby neprocházejí – čtení shod na MyHeritage
pomocníkem v prohlížeči je automatizovaný přístup, který podmínky služby zakazují; agent ho použije jen tehdy, když se pro to
uživatel po přečtení podmínek sám rozhodne, a jen ke čtení
(`znalosti/myheritage-shody.md`).
**Podmínky archivů a služeb: popisujeme, co jsme zkusili; rozhoduje uživatel.** Některé archivy a služby automatizované čtení
omezují nebo zakazují (úvodní stránka badatelny, robots.txt, podmínky užití; u MyHeritage výslovný zákaz skriptů a nástrojů
s umělou inteligencí). Postupy v tomto skillu a ve znalostech jsou naše zkušenost – že to technicky jde, jak dlouho to trvalo
a na co jsme narazili –, ne svolení provozovatele ani doporučení. Než agent takový postup použije u zdroje poprvé, řekne
uživateli znění podmínek (odkaz a klíčovou větu), riziko (blokace adresy, zrušení účtu, u MyHeritage
podle podmínek i právní kroky) a cestu, při které agent na web nepřistupuje (uživatel čte sám a posílá snímky obrazovky nebo
uložené stránky; u MyHeritage podmínky zakazují i používat obsah služby k provozu umělé inteligence – jestli se to týká uložených
stránek, posoudí uživatel), a nechá rozhodnout jeho; rozhodnutí zapíše do pokynů projektu. Stejný postup – říct znění a nechat
rozhodnout – má plugin rodokmen u archivů (verze 0.11.1, `reference/portaly.md`: „Je to výklad, ne svolení archivu: řekni ho
uživateli i se zněním oznámení a nech rozhodnout jeho.“). Výklad pluginu ale počítá jen se čtením jednotlivých snímků tempem
uživatele, ne se skripty a dávkami; čtení shod na MyHeritage skriptem v kartě pod něj nespadá. Blokaci, CAPTCHA a hlášku o omezení agent neobchází – skončí a řekne to uživateli.

## Postup (jeden cyklus = jedna „dávka")
1. **Stav a fronta.** Přečíst frontu v `data/STAV.md`; vybrat blok (hloubka / šířka / jiná větev / kontext).
   **Nedotažené výsledky pomocníků:** projdi výsledky pomocníků od začátku minulého běhu (ne podle posledního řádku deníku – do deníku
   se během běhu dál píše) a porovnej je podle snímku nebo ark s deníkem a `zaznamy.json`. Co chybí: zápis = šest kroků zápisu,
   kandidát = jen řádek deníku (9. 11. 2026 jsme tak našli 22 přečtených a nezaložených zápisů, 17. 11. 11 kandidátů jen v pracovních složkách).
   **Zkušenosti:** co a kdy číst ve `znalosti/` ukazuje oddíl „Zkušenosti a know-how – čti, až je potřebuješ“ (za Rychlým přehledem).
2. **Zdroje a registrace.** Pro novou obec nebo zemi: `reference/zdroje-a-archivy.md` → katalog farnosti (FamilySearch Catalog
   podle obce), tabulka filmů a kde v nich začínají roky (zapsat do fronty). Chybí-li registrace, napsat uživateli přesně kam
   a proč – nepřeskakovat na jiný zdroj mlčky. **Před hledáním v nové obci** zjisti řetězec obec → fara (s roky, farnost se měnila)
   → panství → okres → archiv a fond a zapiš ho do plánu hledání nebo do deníku. Doklady, že řetězec chyběl: obec patřila v různých
   letech ke dvěma farám, ves k faře sousední obce, obec k jinému panství, než jsme předpokládali (převzato od druhého rodokmenu, projektu kamaráda, 23. 11. 2026).
3. **Hledání.** **„Není“ platí až po druhé cestě** (od 23. 11. 2026): že pramen neexistuje, není online nebo že v něm osoba není, se
   píše až po ověření dvěma nezávislými cestami; jeden dotaz nebo jeden pomocník dává jen „dotazem X nenalezeno“ a položku seznamu
   nenalezeného se stupněm ověření 0–3 (`reference/negativ-a-opakovani.md`). Nejdřív rejstřík (vždy s hvězdičkou: `Novak*`), pak
   listování filmem od nejmladší události. Rejstřík je jen ukazatel: negativní výsledek nic nedokazuje, zápis se vždy čte ze snímku.
   Ruční rejstřík knihy se čte **po sloupcích** (`tools/mapa_knihy.py … --sloupce`, `reference/cteni-zapisu.md`, oddíl Rejstříky
   v knihách) – negativ bez toho je jen orientační. Ztotožnění osob a spojování generací podle `reference/metodika.md` pluginu; obě
   pravidla patří do pravidel pomocníků běhu i do zadání prohlížečového agenta (`reference/brief-agent-snimky.md`, pojistky 8 a 9).
4. **Čtení snímků agenty.** Prohlížečový agent dostane zadání podle `reference/brief-agent-snimky.md` + projektový brief; model
   podle role (čtení rukopisu: nejsilnější; klikání bez čtení: levnější), strop ~150 tahů, snímek nálezu **a záhlaví strany**
   na disk; výřez a záhlaví pak `tools/vyrez.py` pod klíčem zápisu a `<klic>_zahlavi`; výstupní protokol psaný průběžně.
   Negativní průchod platí jen se zvětšením. **Pojistky z `brief-agent-snimky.md`** (jeden obrázek na volání, dávka, konec po dvou
   nezobrazených, kontrolní zápis, výpis neviděných snímků) patří do zadání **každého** pomocníka, který čte obrázky.
5. **Dvojí kontrola.** (a) Kritik nad přepisy a závěry – opravuje závěry (ztotožnění, „nenalezen" ≠ „nebyl"). Rozhoduje čerstvý
   kontext bez autorových úvah; kritik smí být stejný model jako autor dávky, nikdy slabší (od 10. 11. 2026; dřív jsme chtěli jiný model).
   **Zadání kritika piš podle `reference/zadani-oponenta.md`** (od 23. 11. 2026): nálezem je i podceněná nebo vyřazená opora,
   parte a listiny uložené v rodině dokládají příbuzného, váha pramene u každého údaje „doloženo“ (i zbytečně nízký stav je nález),
   spory čtení kritik nerozhoduje.
   (b) Klíčové zápisy přímé linie čte **druhý čtenář naslepo** (`reference/validace-druhym-modelem.md`); neshody se
   rozhodují třetím zvětšením snímku, ne hlasováním. **Čtenář naslepo je samostatný proces mimo repozitář** (`claude -p` ve složce
   připravené `scripts/slepa_davka.py`), ne podagent: podagent dostává do kontextu poslední zprávy uložení v gitu, seznam souborů,
   `CLAUDE.md` projektu a paměť, tedy jména (oponentura 5. 11. 2026).
6. **Zápis.** Podle oddílu „Zápis nálezu“ níže; protokol běhu do `docs/beh-<datum>/`; povolání a stavy vždy s vysvětlením v závorce
   (co to tehdy znamenalo). Stránky webu se generují z dat, ne naopak.
7. **Doplňkové kolo.** Pro každou novou osobu, dům a obec z dávky projít prameny mimo matriky podle `reference/doplnkove-kolo.md`
   (sčítání ve fondech okresních úřadů, mapy, kniha obce, tisk, legie, hřbitov, vystěhovalci) a zapsat do `research_log.md` řádek
   „doplňkové kolo“ s dotazy a výsledky, i negativními. Údaje od rodiny jen z doslovného přepisu rozhovoru, ne ze shrnutí; fakta
   z nahrávek rozhovorů do stromu podle `reference/fakta-z-nahravek.md`.
7b. **Dopad změny.** Po dávce vypiš všechna místa, kde se změněný údaj objevuje nebo cituje (věty o osobě, poznámky příbuzných,
   stránky obcí a domů, kapitoly) – u nás skript, který porovná data před dávkou a po ní. Každé místo z výpisu oprav, nebo napiš,
   proč platí dál; výpis dostane kritik dávky jako kritérium (od 17. 11. 2026: oprava data v údaji jinak nechala starou hodnotu ve větách).
7c. **Úplnost dávky a převzetí výsledků pomocníků (od 24. 11. 2026).** Před uložením dávky a při každém zastavení běhu ověř strojově:
   každý klíč z protokolu dávky je v zápisech, přepisech a celých stranách, má obrázky, záznam o ověření čtení a osobu; protokol
   nenese zástupná slova („doplnit“, „TODO“); nic z dávky není neuložené; a žádná pracovní složka pomocníka od začátku běhu nemá
   výsledek, který není v deníku (převzetí bez řádku deníku = poznámka s důvodem ve složce). Potom celá sada testů, ne jen cílené
   soubory. U nás to dělá skript nad daty projektu (`kontrola_davky.py`, není součástí tohoto skillu – je svázaný s naší strukturou).
   Doklad: po přerušené dávce padalo 15 testů a čtyři nálezy pomocníka, který doběhl až po zastavení běhu, nebyly v datech ani v deníku.
7d. **Drobná pravidla zápisu (revize 24. 11. 2026):** dávka zápisu nejvýš 15 zápisů a uložení po každé, opravy z oponentury jako
   vlastní malá dávka (zapisovatel s 37 zápisy, opravami dvou oponentur a deníkem najednou po sobě nechal 290 neuložených souborů) ·
   osoba narozená v Česku před rokem 1921, známá jen dnem narození a obcí: zkus nejdřív sčítání 1921 té obce (dá rodiče a dům), pak
   matriku (nám u jedné větve nepomohlo ani jedno) · když z věku při úmrtí dopočítáváš nejzazší datum narození (den úmrtí minus
   věk), nesmí vyjít 29. 2. v nepřestupném roce · zápis, který necituje žádná osoba, je chyba, ne varování (výjimky
   jmenovitě s důvodem) · rejstřík sám stav „doloženo“ nedá – je to výtah z knihy.
8. **Deník a poučení.** Řádek do deníku projektu (co, kolik osob a zápisů, kolik agentů, oponentura: N nálezů / zásadních / model);
   nová chyba nebo trik do poučení projektu.

## Zápis nálezu
0. **Celá strana + původ (od 1. 11. 2026):** vedle výřezu uložit celou stranu knihy (ARON: `aron_img.py <apu> <n> 0`; FamilySearch:
   tlačítko „Stáhnout“ v prohlížeči snímku – náhradní cesta přes schránku v `brief-agent-snimky.md`; noviny: celá strana z ANNO/Krameria)
   do `strany/<klic>.jpg` a původ do `data/rozsireni/strany.json` (`reference/sablony.md`). **Souběh na ARON: nejvýš 2 stahování
   najednou v celém běhu** – 1. 11. 2026 byl ARON 6,5 h nedostupný v době, kdy běželi čtyři pomocníci po pěti stahováních; padl
   i web archivu, příčinu neznáme – držíme nejvýš 2 souběžná stahování.
   **Skeny od rodiny (od 23. 11. 2026):** originál (u nás TIFF 300 dpi) ulož do projektu mimo git, číslo skenu v názvu souboru
   zachovej (uživatel na čísla odkazuje v nahrávkách rozhovorů), po kopii porovnej otisk MD5 a ke složce zapiš soubor `ZDROJE.md`
   (odkud, kdy, kdo skenoval); originály u uživatele nemaž. Kvalitnější sken nahrazuje starší fotku z mobilu – s obrázkem přepiš
   i údaje o původu (`strany.json` a odkazy zápisu na obrázek).
1. **Kolize klíče:** před zápisem nového zápisu `grep '"klic": "<klíč>"' data/zaznamy.json` – klíč nesmí existovat (stejnojmenní
   v jednom roce dostanou jiný klíč). Plugin 0.10.2 přepis odmítne jen při ztrátě pole, se `--sloucit` nevaruje vůbec (ověřeno v kódu
   23. 11. 2026). Když `zapis.py` u nového zápisu vypíše „změněno“, obnov jen přepsanou položku z `git show HEAD:…` přes `zapis.py`,
   nikdy celý soubor – při souběžné práci by návrat smazal necommitnuté zápisy jiné session.
   **Šest kroků pluginu:** svazek (`zapis.py svazky`), zápis (`zapis.py zaznamy`; `stav` = kód z tabulky níže, `stav_pozn` = vlastní
   slova o ztotožnění, `overeni` = kolikrát čteno; `snimek` = číslo snímku **v celém filmu**, ne v položce – pozor na čísla v názvech
   souborů), výřez a záhlaví (`vyrez.py`), rámeček (`ramecek.py`), přepis (`zapis.py prepisy`), osoba (`osoby.py`: `n`, `y`, `st`,
   `f`, `r`, `note`, `x`).
   **Doplnění pole do existujícího zápisu** (`overeni`, `stav_pozn`, `osoby`) vždy
   `python3 -I tools/zapis.py zaznamy <klíč> '<json>' --sloucit` – bez `--sloucit` zapis.py položku nahradí celou a ostatní pole zmizí
   (plugin 0.7.0, `tools/zapis.py`, řádek s `sloucit`).
   **Pole `r` osoby nese jen zápisy jejích vlastních událostí:** šablona (`export_web.py`) bere zápis druhu `O` z `r` rodičů jako
   sňatek jejich rodiny a zápis `N` z `r` dítěte jako jeho narození – sňatek syna v `r` rodičů se na webu ukáže jako jejich událost.
   Doklad o jiné osobě zmiň v `note`; zápis navaž přes `osoby` a `r` té osoby.
2. **Kontroly:** `python3 <SKILL_DIR>/scripts/over_osoby.py --data data` (osoby.py jsou jen data), `python3 -I tools/kontrola.py`,
   `python3 <SKILL_DIR>/scripts/kontrola_stromu.py --data data` (rc 1 = rozpor roků, pohlaví podle Kekulého čísla, odkaz `r`),
   `python3 <SKILL_DIR>/scripts/jistota_udaju.py --data data` (pravidla stavů jistoty a třídy pramene), případné testy projektu.
3. **Ručně se píše** `osoby.py` (po jedné osobě – řádek další osoby neměnit; 5. 11. 2026 se tak přepsalo číslo osoby a druhá by
   tiše zmizela, chytí to `over_osoby.py`) a texty; JSON dat jen přes `zapis.py`.
4. **Stav `lst` („doloženo listinou")** pro údaje z rodinných a úředních listin (rodné, oddací, úmrtní listy, kádrové dotazníky,
   parte), ne z matriky. Údaje o jiných osobách v listině psal vyplňující z paměti – rozpor s matrikou zapsat, ne přepsat.
   **Osoba z parte uloženého v rodině je příbuzný** (stav „od rodiny“; otevřené je jen, jaké přesně příbuzenství); data, věk a jména
   pozůstalých z parte jsou doložené listinou (od 23. 11. 2026 – rodina neschovává parte cizích lidí; kritik takovou oporu předtím
   shodil jako „nic nerozlišující“, `reference/zadani-oponenta.md`). Šablona
   stav pro listinu nemá, takže u osoby je `st="prob"` s poznámkou „Doloženo listinou (…), ne matrikou.“ (`doc` = „doloženo
   matrikou“ by byla nepravda). „Doloženo" se v našich textech nikdy nepíše u stavů `prob` / `ded` / `cizi` / `fam` / `spor`
   (hlídá `kontrola_stromu.py` jako upozornění).

## Pole x (rozšíření osob)
| kód | význam | osoby (`x.st`, `x.link`) | zápisy (`stav`) | stav šablony u osoby (`st`) |
|---|---|---|---|---|
| `doc` | doloženo (přečteno na snímku matriky) | ano | ano | `doc` |
| `lst` | doloženo listinou (úřední nebo rodinný doklad) | ano | ano | `prob` |
| `evid` | doloženo z evidence hřbitova / sčítání 1930 | ano | ano | `prob` |
| `prob` | pravděpodobné | ano | ano | `prob` |
| `ded` | dedukce | ano | ano | `prob` |
| `kand` | kandidát (zápis existuje, ztotožnění slabé) – **ne do dat**: jen řádek `research_log.md` s filmem, snímkem, stranou, polohou a plným čtením | ne | ne | – |
| `cizi` | z cizího stromu | ano | ne | `mh` |
| `fam` | od rodiny / rodinný strom | ano | ne | `fam` |
| `spor` | nerozhodnuto, zdroje si odporují | ano | ne | `prob` |

- Stav šablony se nikdy nepřehání: `st == "doc"` právě když `x.st == "doc"`.
- Šablona pluginu má navíc vlastní stavy `mh` (jen z cizího rodokmenu na internetu, neověřeno) a `unk` (neznámé, jen místo
  v rodokmenu – např. neznámý otec nemanželského dítěte: `dict(n="otec neuveden", st="unk", f=[])`; podle `template/data/osoby.py`
  pluginu 0.7.0). U obou, stejně jako u `prob`/`ded`/`cizi`/`fam`/`spor`, `kontrola_stromu.py` hlídá slovo „doloženo“ v textu.
- U osoby přímé linie `x=dict(st=…, link=…, udaje=[…])`; `link` = jak jistá je vazba na rodiče. Text žije v `f` a `note`.
- Kandidát nikdy nedostane zápis ani číslo osoby: web stav zápisu nerozlišuje, kandidát by vypadal jako doklad.

## Jistota u každého údaje (od 5. 11. 2026; od 12. 12. 2026 sedm pojmenovaných stavů, od 13. 12. 2026 podle zdroje)
Vedle stavu osoby (`x.st`) nese každý údaj osoby jeden ze **sedmi stavů jistoty**. Kód se píše do dat, název do vět; číslo
skript odmítne:

| kód | název | kdy se přiděluje | co potřebuje |
|---|---|---|---|
| `dolozeno` | doloženo | údaj stojí v listu, rodinném dokladu, sčítání nebo na hrobě (i jediném), nebo ho shodně říkají dva nezávislé zápisy v knihách; nic silnějšího mu neodporuje | zápis třídy list / listina / doklad, nebo dva zápisy třídy kniha (skript hlídá); v textu nesmí být „(?)“ |
| `precteno` | přečteno | stojí v jednom zápisu v matrice, gruntovní knize, knize smluv, soupisu poddaných, urbáři; nebo jen v rejstříku (pak v textu „jen rejstřík“) | aspoň jeden zápis; v textu nesmí být „(?)“ |
| `nejiste_cteni` | nejisté čtení | v zápisu je, ale sporné je čtení právě té hodnoty, nebo má „(?)“ | zápis (zvyklost, skript nehlídá) |
| `odvozeno` | odvozeno | věk → rok, ztotožnění osoby, úsudek z jiných údajů | v poznámce, z čeho je odvozeno |
| `od_rodiny` | od rodiny | vyprávění, rodinný strom | kdo to řekl |
| `hypoteza` | hypotéza | kandidát, návrh k ověření; smí jmenovat kandidáta i s datem a domem | důvod, proč je jen hypotéza |
| `rozpor` | zápisy si odporují | zápisy si odporují (rozpor křtu a věku o 2 roky a víc je rozpor) | aspoň dva různé zápisy (skript hlídá); co rozhodne |

**Převod staré stupnice 1–7** (do 11. 12. 2026 jsme psali číslo; starší texty ve `znalosti/` ho ještě nesou): 1 → `dolozeno` ·
2 → `precteno` · 3 → `nejiste_cteni` · 4 → `odvozeno` · 5 → `od_rodiny` · 6 → `hypoteza` · 7 → `rozpor`. Bývalou jedničku po převodu
ověř podle pravidla níž.
**Jistota podle zdroje (pravidlo uživatele od 13. 12. 2026; mění ho jen uživatel).** Čte se shora, platí první řádek, který sedí;
hodnota s „(?)“ je vždy nejisté čtení:
1. Rodný, oddací, úmrtní list, výpis z matriky i opis, sken zápisu od matričního úřadu (`list`) → doloženo, nejvyšší váha, i jediný –
   i pro rodiče, děti a prarodiče, které jmenuje (jména, vztah, data, domy). Totožnost jmenovaného s osobou ze staršího zápisu je odvozeno.
   Matrika 20. století, kterou najdeš v archivu, zůstává `kniha`; váhu listu má jen sken nebo výpis, který vydal matriční úřad.
2. Jiná úřední listina v rodině – pas, průkaz, vysvědčení, výuční a propouštěcí list, smlouva (`listina`) → doloženo.
3. Dotazník, posudek, parte, sčítání, přihláška, odvodní karta, hrob, seznam ztrát, noviny (`doklad`) → doloženo, neodporuje-li listu
   nebo zápisu v knize.
4. Dva nezávislé zápisy v knihách (`kniha`; jiný svazek nebo odstup aspoň 5 let), které údaj **oba samy říkají** → doloženo. Nepočítá se
   rejstřík ani druhá řada téže matriky (opis); oddací zápis opisující křestní list se počítá.
5. Sporné čtení právě té hodnoty → nejisté čtení. 6. Jediný zápis v knize → **přečteno**. 7. Rok z věku a ztotožnění → odvozeno.
**Rozpory:** list × dotazník, parte, sčítání → platí list, doloženo + věta „v … je jinak, pravděpodobně chyba“ · list × kniha → list jen
pro událost, kterou sám osvědčuje, jinak zápis té události, a vždy ukázat uživateli · kniha × doklad psaný lidmi → kniha, stav podle
počtu knih + poznámka · stejná váha → dva proti jednomu, jinak `rozpor` · křest × věk → křest, sedí-li rodiče a dům. Spor o jiné slovo
téhož zápisu údaj nesnižuje; mlčení a různé domy v různých letech nejsou rozpor.
**Omyl může být v kterémkoli z odporujících si zápisů (pravidlo uživatele od 22. 12. 2026).** Písař, farář i sčítací komisař se pletli,
nebo jim to někdo špatně nahlásil. Jeden nesedící údaj proto vazbu sám nevyvrací. Postup: (1) vypsat, co který zápis říká a kdo to
hlásil; (2) u každého se ptát „co když je chybný právě tento“; (3) hledat souvislosti v dalších zápisech (dům, kmotři, řemeslo,
sourozenci, vdova, jiná kniha); (4) přiklonit se k výkladu, který drží nejvíc nezávislých zápisů, a nesedící údaj zapsat vedle jako
pravděpodobný omyl i s důvodem. Dva zápisy pro a jeden proti = vazba drží, ne „nejde rozhodnout“. Meze: opis téhož zdroje není druhý
hlas; jiný otec, jiný manžel nebo událost po smrti není drobná odchylka, tam prověř, jestli nejde o dva lidi; stav jistoty se tím
nezvedá. Platí pro hledače, kritika i karty komise.
**Výklady, které jsme k pravidlu přidali při převodu dat** (rozhodla je řídící konverzace bez uživatele; drž je jako návrh): sporné čtení
se nepočítá jako druhý zápis; víc dokladů téhož pisatele je jeden hlas; den narození a den křtu jsou dva údaje a dům má vlastní stav;
rodiče mají stav slabšího z obou; dva zápisy téže knihy jsou nezávislé až s odstupem pěti let podle celých dat; že někdo žil, protože
u jména chybí křížek, je odvozeno.
**Nový zápis dostane `trida_pramene` hned při založení** (`reference/sablony.md`); opis jiného zápisu v knihách (druhá řada matriky,
opis do jiné farnosti) nese `opis_z` s klíčem originálu – opis a originál jsou jeden zápis. Na listy se pravidlo opisu nevztahuje.
**Pravidlo nevylepšuj vlastním výkladem.** Doklad: 12. 12. 2026 řídící konverzace snížila údaje z rodných listů jako „opis“ – uživatel
to 13. 12. zrušil (list dokládá sám, i jako opis). V noci 13. 12. pak zvedla na „doloženo“ 2 566 údajů; 2 153 z nich stálo jen na
matrikách, z toho 1 322 na jediném zápisu. Tu část uživatel odmítl (jediná matrika je „přečteno“); zvýšení z listů a dokladů pravidlo
potvrdilo. „Doloženo“ bylo před nocí 491 údajů, po nočním zvýšení 3 057, ráno před převodem 3 231, po převodu podle pravidla 1 375;
„přečteno“ stouplo ze 122 na 1 934.
**Co stroj nepozná a hlídá zapisovatel s kritikem dávky:** že zápis nese právě ten údaj, že je sporné právě to pole a že údaji
neodporuje silnější pramen.
- Zápis: `x.udaje=[dict(u='precteno', t='…', z=['klíč zápisu', …])]`; pravidla a funkce pro export `scripts/jistota_udaju.py`; co zbývá:
  `python3 <SKILL_DIR>/scripts/podklad_jistot.py --data data --zbyva`.
- **Jak spolehlivě je přečten sám zápis**, nese pole `overeni` zápisu v `zaznamy.json` (`cteni` = počet čtení, `naslepo`, `kdy`,
  `kde`); k existujícímu zápisu se přidává `python3 -I tools/zapis.py zaznamy <klíč> '{"overeni": {…}}' --sloucit` (bez
  `--sloucit` zapis.py zápis nahradí celý). Čtení naslepo je povinné u zápisů před rokem 1850 (převzaté pravidlo) a u každého jména, které nese přímou linii.
- Stavy se přidělují podle **přepisu zápisu** (podklad: `python3 <SKILL_DIR>/scripts/podklad_jistot.py --data data <čísla osob>`),
  ne podle poznámky. „Doloženo“ jen když citované zápisy nesou právě ten údaj bez „(?)“ – to stroj nepozná, hlídá kritik řádek po řádku.
- Nový nález = šest kroků pluginu + `overeni` + `trida_pramene` + stavy u všech osob, kterých se zápis týká (i dříve zapsaných:
  nový zápis může údaj povýšit z „přečteno“ na „doloženo“).
- Čtení podagentem se do `overeni.naslepo` nepočítá (krok 5 postupu).
- Hypotéza smí jmenovat kandidáta i s datem a domem; kandidát přitom dál nedostane zápis ani číslo osoby.
- **Kruh** (zápis nalezený podle pramene A a pak pramenem A „potvrzený“) druhým dokladem není; ptá se na to kritik
  (`reference/zadani-oponenta.md`, bod 4).
- **„Od rodiny“ jen pro to, co rodina skutečně řekla;** vývod z výpovědi je „odvozeno“ nebo hypotéza (`reference/fakta-z-nahravek.md`).
- **Komise tří modelů** smí na výslovné rozhodnutí uživatele rozhodnout, co se píše, ale stav jistoty nezvedá (`reference/sporna-mista.md`).

## Výklad doby a štítky jistoty (od 1. 11. 2026)
Když vykládáš povolání, stav, dobu nebo život předka, uživatel musí u každého tvrzení vidět, jak jisté je. Doklad: z „Vojín v zál.“
u jezdeckého pluku vznikl „jezdec“, domněnka o zařazení do zálohy byla podaná jako pravidlo a z povolání dvou nepřipojených mužů
„rodina blízká železnici“; uživatel to musel vyptat.
- **Štítky v chatu i v dokumentech:** *doloženo* (pramen: doklad, zápis, snímek) · *dobový kontext* (platí obecně pro dobu,
  o konkrétním předkovi nic nedokazuje) · *pravděpodobné* (víc nepřímých opor, přímý doklad chybí) · *domněnka* (návrh k ověření) ·
  *nevíme*. Štítek u každého interpretačního tvrzení, ne jednou na konci.
- **Než napíšeš výklad, odděl, co doklad doslova říká** (citace pole, např. „Vojín v zál.“), od toho, co z toho vyvozuješ.
  Slovo, které v dokladu není (jezdec, strážní domek, vážené místo), smí do věty jen se štítkem.
- **Hypotézu prověř, než ji podáš:** jaká jiná vysvětlení existují (pluk měl i kováře, písaře; záložníka mohl jen evidovat),
  a napiš je. Obecné tvrzení o době s číslem nebo pravidlem (věková hranice, kdo kam patřil) ověř v prameni, jinak *domněnka*.
- **Vztah k rodině vždy se stavem:** osoba nepřipojená ke stromu je „stopa“, ne „rodina“; u předka se stavem `prob` piš
  „pravděpodobně dědeček“.
- Na konci výkladu jedna věta, co by věc rozhodlo (konkrétní doklad nebo archiv).
- V textu pro rodinu (zajímavosti, příběh) neznač všechno: spolehlivý dopočet (věk → rok narození) uveď jako výpočet bez štítku.

## Co posílat autorovi pluginu
Technické poznámky (chyby nástrojů, nápady, nové archivy) do `poznamky_pro_skill.md` projektu (šablona ho zakládá) – jen technické
věci, žádné údaje o rodině. Nic se neposílá automaticky; odesílá uživatel.

**Sdílení know-how ven** (společné repo, dokument pro jiný projekt) má přísnější pravidlo než výstup pro příbuzné: **historická
jména a události starší 100 let ano, žijící a události mladší 100 let ne** – ani jménem, ani obcí s číslem domu, ani podrobností,
podle které by šel člověk poznat. Před předáním (1) seznam zakázaných slov vygenerovaný z dat: jména a příjmení všech osob, které
žijí nebo o nich nevíme, a všech osob s jakoukoli událostí mladší 100 let, i v ženských tvarech, jejich obce a čísla domů z té doby,
adresy, rodná čísla, kontakty – a `grep -i` celého balíčku (`-w` nestačí kvůli skloňování); (2) nezávislý čtenář celého balíčku
(kritik), výstup `soubor:řádek`. U druhého rodokmenu (projekt kamaráda) strojový sken minul 19 zbytků a čtenář je našel (10. 11. 2026);
u nás kritik 8. 11. 2026 chytil tři úniky (adresář z roku 1929, odkazy mezi kartami). Pozor: příjmení předků bývají i příjmení
žijících – u historické osoby je nech, ale nikdy je nespojuj s ničím po roce 1925.

## Rychlý přehled
| Potřebuji | Kde |
|---|---|
| sloupce formulářů, měsíce (7bris = září), stavy (colonus, inquilinus, zsellér), příčiny smrti | `reference/cteni-zapisu.md` |
| portály, ceny a registrace (Slovensko/Uhry, Čechy, USA, mapy) | `reference/zdroje-a-archivy.md` |
| zadání pro agenta listujícího filmem + pojistky pomocníků čtoucích obrázky (dávka asi 20 výřezů, konec po dvou nezobrazených, kontrolní zápis, rejstřík po sloupcích, ztotožnění) | `reference/brief-agent-snimky.md` |
| čtení naslepo a nezávislé čtení GPT | `reference/validace-druhym-modelem.md`, `scripts/slepa_davka.py`, `scripts/cti-vyrez-gpt.sh` |
| zadání kritika: váha dokladů, opory z rodinného archivu, nezávislost, nález oběma směry | `reference/zadani-oponenta.md` |
| „není online / v prameni není“: stupně ověření 0–3, kontrolní dotaz, pasti portálů, druhá cesta jiným postupem, seznam nenalezeného, skrytý negativ „jediný“, rejstřík není kniha | `reference/negativ-a-opakovani.md` |
| sporná místa: oddělit spory rozhodnutelné z dat, názory čtenářů, síla doporučení, stránka pro uživatele, co se bez něj nedělá (přejmenování, sloučení při ztrátě předků), komise tří modelů | `reference/sporna-mista.md` |
| vystěhovalec do Ameriky: kde začít, čísla sbírek, sčítání, vojáci, fary, úmrtí, databáze, mapy, jména | `reference/usa.md` |
| žádosti a e-maily matrikám, archivům, obcím a cizím institucím: úřad podle místa události a vyhlášky 207/2001 Sb., jeden e-mail na adresáta, kontrola duplicit | `reference/zadosti-uradum.md` |
| návrhy z cizích stromů na MyHeritage: fronta k ověření, čtení shod v prohlížeči, výtěžek | `znalosti/myheritage-shody.md` |
| fakta z nahrávek rozhovorů s rodinou do stromu (kandidáti, poslech, od rodiny × hypotéza, kontrola úplnosti, kritik) | `reference/fakta-z-nahravek.md` |
| čísla domů → katastr a vojenská mapování | `reference/cisla-domu-a-mapy.md` |
| zkušenosti jiných uživatelů pluginu z hlášení 24.–28. 11. 2026 (cizí, námi neověřené: ztotožnění, rejstříky, sčítání v ARON, FamilySearch, noční smyčka, podmínky archivů, chyby nástrojů 0.11.1) | `reference/zkusenosti-jinych-uzivatelu.md` |
| prameny mimo matriky po každé dávce | `reference/doplnkove-kolo.md` |
| šablony: zápis do zaznamy.json, protokol běhu, řádek deníku, stavy údajů, žádost na matriku | `reference/sablony.md` |
| autonomní běh: kontrolní seznam před startem, souběh po archivech, tempo limitu, kontrola průběhu po dávce, modely rolí, konec běhu | `reference/nocni-beh.md` |
| pravidla stavů jistoty a třídy pramene (doloženo jen z dokladu nebo dvou nezávislých zápisů, opis, rejstřík) | `scripts/jistota_udaju.py --data data` |
| návaznost stromu (Kekulého čísla, roky rodičů a dětí, úmrtí před narozením, odkazy `r` ↔ zápisy) | `scripts/kontrola_stromu.py --data data` |
| osoby.py obsahuje jen data, žádné číslo dvakrát | `scripts/over_osoby.py --data data` |
| příbuzenský vztah z čísla předka (č. 31 = praprababička) a kontrola slov „babička/pra-“ s číslem v závorce v textu | `scripts/vztah.py` |
| kontrola hotového souboru stromu (GEDCOM) před nahráním na MyHeritage nebo Rodokmeny Online | `scripts/kontrola_gedcom.py <soubor.ged>` |
| obrázek FamilySearch ze schránky (macOS) | `scripts/schranka_png.sh` |

## Zkušenosti a know-how – čti, až je potřebuješ
Obecný seznam archivů a pořadí kroků u mrtvého bodu nese plugin rodokmen v souborech `reference/portaly.md`
a `reference/metodika.md` (plugin rodokmen); texty ve `znalosti/` jsou zkušenost nad ním. Cesty v tabulce jsou relativní ke složce tohoto skillu
(ze které je načtený tento `SKILL.md`), ne ke kořeni pluginu ani projektu: `<složka skillu>/znalosti/postup.md`; výjimkou
jsou cesty označené „(plugin rodokmen)“, ty leží ve složce skillu pluginu rodokmen.

| Situace | Soubor | Kdy |
|---|---|---|
| první čtení zápisu v projektu nebo první dávka pomocníků | `znalosti/chyby-a-pouceni.md` (oddíly 1 a 2) | povinně, jednou na začátku práce |
| matriky končí, osoba v nich není, mrtvý bod, gruntovní knihy a urbáře | `znalosti/postup.md`, `znalosti/archivy-cesko-slovensko.md` | povinně před první radou, kde hledat dál, a před větou „dál to nejde“; nejdřív pořadí kroků z `reference/metodika.md` (plugin rodokmen) |
| příbuzný odjel do Ameriky | `reference/usa.md` (kde začít a tabulka pramenů), `znalosti/usa-vystehovalci-a-lode.md` (jak jsme to dělali my) | povinně před prvním hledáním v amerických pramenech a před první radou, kde začít |
| latinský, maďarský nebo řeckokatolický zápis | `znalosti/cteni-uherskych-matrik.md` | povinně, jakmile uživatel takový zápis zmíní, i dřív, než pošle snímek; krátký tahák `reference/cteni-zapisu.md` ho nenahrazuje |
| návrhy z cizích stromů | `znalosti/myheritage-shody.md` | povinně a s varováním o podmínkách služby |
| volba čtenáře, druhé čtení, OCR | `znalosti/cteni-a-ocr.md` | před rozhodnutím, kdo čte |
| otázka „jak jisté to je“, spor o stav jistoty, co je doloženo | `znalosti/jistota-a-kontrola.md` | podle potřeby |
| formát dat, wiki osob, web | `znalosti/data-a-web.md` | podle potřeby |
| fakta z rozhovorů | `znalosti/rozhovory-s-rodinou-nahravky.md`, `reference/fakta-z-nahravek.md` | před zápisem údaje z vyprávění |

## Časté chyby (doložené 28. 10. – 30. 12. 2026)
| Chyba | Jak se jí vyhnout |
|---|---|
| rejstřík zaměnil kmotry za rodiče (1815) | číst snímek, ne index |
| hledáno ve špatné knize (smíšené manželství 1846) | u smíšených manželství obě knihy (římskokat. i řeckokat.) |
| přehlédnutí bez zvětšení (úmrtí 1895) | zoom na pruh jmen; „přehledem" není negativní doklad |
| číslo domu čteno jako věk (1852–53) | uložit záhlaví sloupců a číst podle něj |
| „nenalezen" vydáno za „nebyl pokřtěn" | psát prošlý rozsah snímků a co zbývá |
| cizí strom jako doklad spojení generací | stav „cizí strom"; rozhodne doklad (rodný list z matričního úřadu) |
| dvě osoby sloučené podle jména (János 1846) | ztotožnění otevřené, dokud nesedí manželka, věk a dům |
| druhý čtenář bez záhlaví nemůže určit rok (GPT, křest 1884) | k řádku vždy výřez záhlaví |
| čísla a data z hlavy | kopírovat ze zápisu; datum z `date` |
| číslice 4 × 11 (sňatek 1845, narození 1848) | otevřenou čtyřku porovnat s jinou čtyřkou nebo jedenáctkou téže ruky na téže straně |
| zápis bez oponentury vydaný za hotový (2 zápisy, 3. 11. 2026) | kritik je součást zápisu dávky; neoponované zápisy jmenovat ve frontě STAV.md |
| „FamilySearch je přihlášený“ z paměti (3. 11. 2026 nebyl) | ověřit v prohlížeči na `familysearch.org/en/home/` před první otázkou uživateli (`reference/nocni-beh.md`) |
| ARON 6,5 h nedostupný v době, kdy běželi čtyři pomocníci po pěti stahováních (1. 11. 2026); padl i web archivu, příčinu neznáme | držíme nejvýš 2 souběžná stahování, po jednom snímku, pauza 3 s |
| „ověřeno třemi nezávislými čteními“ – tři čtenáři téhož výřezu se shodli na téže chybě v rodném příjmení (3. 11. 2026) | shoda čtení jednoho výřezu není doklad; rodné příjmení z jediného zápisu zůstává (?) do nálezu druhého zápisu jinou rukou (křest dítěte, druhý sňatek) |
| GPT-Astra u těsného kurentu čte jiný řádek či jiná jména (5 z 9 výřezů, 3. 11. 2026) | u kurentu 1790–1820 je nezávislý čtenář Claude naslepo + třetí zvětšení; GPT brát jako hlas jen tam, kde sedí na tvar |
| „sčítání pro naše obce online není“ – hledáno slovem „sčítání“ (3. 11. 2026); svazky 1921 ležely ve fondu okresního úřadu se snímky (nalezeno 5. 11. 2026) | pramen hledat i názvem fondu původce (`aron_search.py "<obec>" "Okresní úřad"`), ne jen názvem druhu pramene; „není online“ až po `aron_img.py <apu> info` |
| čtení „naslepo“ podagentem: výřez pojmenovaný podle osoby, v kontextu podagenta zprávy uložení, seznam souborů, `CLAUDE.md` a paměť se jmény (do 5. 11. 2026) | anonymizovaná dávka `slepa_davka.py` ve složce mimo repozitář a čtenář jako samostatný proces `claude -p`; ověřit otázkou „co znáš z kontextu“ |
| obec stejného jména: dotaz na Vidoň vrátil svazek „Vidonice čp. 1–43“ (jiná obec, 5. 11. 2026) | u každého svazku z hledání ověřit okres a panství; do zadání pomocníka napsat i obce, se kterými se hledaná plete |
| čísla domů přes přečíslování brána jako opora ztotožnění (3. 11. 2026) | číslo domu z jiné doby neztotožňuje bez dokladu o přečíslování (`reference/cisla-domu-a-mapy.md`) |
| úmrtí připsané předkovi, který je v pozdějším zápisu živ († 1869 × svolení ke sňatku syna 1872, 7. 11. 2026) | před připojením úmrtí projít všechny pozdější události osoby v datech; shoda s cizím stromem je podnět, ne opora (může nést totéž chybné ztotožnění) |
| předek zaměněn za staršího sourozence téhož jména (předek veden jako * 1818, ten † 1818; předek je bratr * 1820, 13.–14. 11. 2026) | dva křty téhož jména týmž rodičům → před ztotožněním hledat úmrtí staršího; opakované jméno dítěte obvykle znamená, že starší zemřel |
| „civilní matrika velkého města pro roky 1909–1919 online není“ po jednom dotazu na zkratku řady (23. 11. 2026); týž den ji jiný pomocník našel dotazem na konkrétní svazek | „není“ až po dvou nezávislých cestách; do té doby „dotazem X nenalezeno“ a položka seznamu nenalezeného; opakuje jiný pomocník jiným postupem (`reference/negativ-a-opakovani.md`) |
| nález v rejstříku nebo knize ze záměny sloupců: data ohlášek čtená jako datum sňatku, svědek nebo kmotr jako hledaná osoba (u druhého rodokmenu 4 případy za týden, převzato) | nález pomocníka je podezření; zápis přečte jiný čtenář než nálezce podle záhlaví sloupců |
| kritik shodil oporu „parte je uložené v rodině“ jako nic nerozlišující a my ji vyřadili celou (23. 11. 2026) | opora, která nerozhodne mezi dvěma kandidáty, dál dokládá příbuzenství; zadání kritika podle `reference/zadani-oponenta.md` |
| „jediný Václav Horák v rejstřících oddaných 1711–1806“ jako opora ztotožnění, ač rejstřík byl čtený zčásti (29. 11. 2026; s větou „není“ bez stupně 14 zásadních nálezů kritika za čtyři dny) | „jediný“, „žádný jiný“, „první“ je skrytý negativ: stupeň ověření a položka seznamu, jinak „dotazem nenalezen jiný“ (`reference/negativ-a-opakovani.md`, bod 8) |
| výsledky pomocníků nepřevzaté do deníku: ze složky s 12 řádky převzaty 4 (28. 11. 2026); oponentura obsahu to nevidí | po každé dávce kontrola průběhu – počet řádků deníku u všech složek běhu, negativy, doplňkové kolo (`reference/nocni-beh.md`) |
| vlastní hook přepisoval odpovědi čtení naslepo: 122 z 285 běhů vráceno k přepsání, ve 27 ubyly značky (?) (zjištěno 28. 11. 2026) | hooky nesmějí zasahovat do samostatných procesů; po změně hooků zkušební čtení (`reference/validace-druhym-modelem.md`) |
| matriční úřad určený podle bydliště rodiny místo místa události (zásadní nález kritika nad koncepty e-mailů, 26. 11. 2026) | obvod z přílohy vyhlášky 207/2001 Sb. podle místa události (`reference/zadosti-uradum.md`) |
| stejný pár ve dvou větvích stromu sloučen bez dokladu (ztráta předků; 29. 11. 2026 návrh pomocníka, opora jen stav „odvozeno“) | oba výklady, otázka a sporné místo; slučuje se až po verdiktu uživatele (`reference/sporna-mista.md`) |
| PERO OCR s jazykovým modelem nebo modelem Kurrent (zkouška 28. 11. 2026) | rozložení Handwritten + Universal Transformer bez jazykového modelu; PERO jen detektor (`reference/validace-druhym-modelem.md`) |
| „doloženo“ z matrik vlastním výkladem řídící konverzace: z 2 566 zvednutých údajů 2 153 jen z matrik, 1 322 z jediného zápisu (13. 12. 2026) – tuhle část uživatel odmítl | jediný zápis v knize je „přečteno“; „doloženo“ jen list, rodinný doklad, evidence nebo dva nezávislé zápisy (oddíl Jistota) |
| údaje z rodinných listin snížené jako „opis“ (12. 12. 2026: rodný list dítěte opisuje rodiče z dokladů) – uživatel to 13. 12. vrátil | list dokládá sám, i jako opis, i rodiče a děti, které jmenuje; pravidlo opisu platí jen pro zápisy v knihách |
| vlastní strop 150 snímků v plánu běhu vydaný v souhrnu za strop portálu; běh skončil kolem 14:00 místo nejpozději ve 23:10 (11. 12. 2026) | stropy počtu snímků jen se souhlasem uživatele (`reference/nocni-beh.md`, bod 3) |
| negativ z rejstříku, který pomocník četl na straně jiného písmene (13. 12. 2026) | opsat první a poslední tři příjmení strany (`reference/negativ-a-opakovani.md`, bod 10) |
| čtenář naslepo měl příkazový řádek, ač `--allowedTools "Read"` (zkouška 10. 12. 2026) | pouštět s `--tools "Read"` (`reference/validace-druhym-modelem.md`) |
| číslo z císařského otisku čtené jako číslo domu (náš návod to do 19. 12. 2026 sám tvrdil) | otisk a originální mapa nesou jen parcely; číslo popisné je na indikační skice a které to je, určí srovnání s otiskem (`reference/cisla-domu-a-mapy.md`) |
| vazba na rodiče zrušená kvůli jedinému nesedícímu údaji (22. 12. 2026) | dva nezávislé zápisy pro a jeden proti vazbu drží; omyl může být v kterémkoli (oddíl Jistota) |
| nula z nedonačtené stránky nebo z filtru, který portál nepřevzal | kontrolní dotaz na záznam, který tam určitě je (`reference/negativ-a-opakovani.md`, bod 4a) |
| pomocník poslal do databáze asi 2 000 dotazů po 0,3 s smyčkou ze stránky (21. 12. 2026) | tempo pro každý web i databázi patří do pravidel běhu (`reference/nocni-beh.md`) |
| soubor stromu prošel kontrolou, a přesto nesl místa z cizích zápisů, hypotézy jako fakt a interní poznámky (25. a 30. 12. 2026) | hotový soubor porovnat s daty osobu po osobě; interní slova hlídat vlastním seznamem (`znalosti/myheritage-shody.md`) |
| prapředek v textu o generaci blíž („prababička“ místo „praprababička“, opakovaně do 20. 12. 2026) | vztah jen z čísla: `scripts/vztah.py` |

## Co jsme od druhého rodokmenu vědomě nepřevzali (návrh kamaráda, posouzeno 23. 11. 2026)
Ať se to příště neposuzuje znovu: kontrola `osoby.py` jako spustitelného kódu (u nás generovaný z wiki a hlídaný testem, že nese
jen data), GEDCOM z volného textu (máme strukturované údaje osob), brána před pushem (náš repozitář nemá vzdálené úložiště), kopie
skillu připnutá na verzi (aktualizujeme vlastním skriptem), stupnice u1–u6 (máme sedm pojmenovaných stavů), hlídač Moravského zemského archivu (Moravu
zatím neprocházíme – otevřít znovu, povede-li tam některá větev), lokální strojové čtení rukopisu (PERO zkoušíme přes web), jejich
náhled webu, sazba a katalog, kandidáti zapsaní do dat (u nás jen deník), pomocníci a kritik na levnějším modelu (u nás kontrola nikdy
slabší model než autor) a „shoda tří cizích stromů je silná stopa“ (u nás cizí strom nikdy opora). **Převzato 27. 11. 2026:** výtěžek
MyHeritage mimo osoby – návrhy z cizích stromů jdou do fronty k ověření v matrikách, ne jako hypotézy k osobě; do dat až
přečtený zápis (`znalosti/myheritage-shody.md`). Montáž výřezů do jednoho obrázku: jen nástrojem pluginu `mapa_knihy.py --vedle` a jen na hledání
(`matriky.md` pluginu, oddíl Montáž sloupců). Převzali jsme: řetězec obec–fara–panství před hledáním, záměnu sloupců jako typickou
chybu, negativ jen s datem uvnitř prošlého úseku, diakritiku dotazu oběma směry, toleranci věku, tři písařské pasti s čísly, kontrolu
místa na disku před nočním během, dávku výřezů asi 20, kontrolu nezávislosti dokladů (výpis z matriky, kruh).

## Odhad a limity
Prohlížečový agent 95–270 volání; GPT čtení 1–4 min na výřez (dávku pouštět na pozadí); čtenář naslepo ~40 s na výřez; rešerše bez
prohlížeče narazí na 403 (Ancestry, Forebears, MACSE; Hungaricana jen bez hlavičky prohlížeče) nebo na JavaScript (Stoplight,
formuláře Národního archivu) – pak jen prohlížeč uživatele. Plán s víc než 5 prohlížečovými agenty: napsat uživateli odhad
(agenti × tahy) a nechat rozhodnout. Čísla k 5. 11. 2026.

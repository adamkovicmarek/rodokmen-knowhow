---
tema: Rodokmen s Claude Code – shody s cizími stromy na MyHeritage jako fronta k ověření v matrikách
autor: Marek
vytvoreno: 2026-11-29
aktualizovano: 2026-12-31
platnost_do: 2027-05        # stránky MyHeritage a jejich podmínky se mění; pravidlo „návrh není doklad“ vydrží
jistota: vyzkouseno         # jedno čtení všech shod (28. 11. 2026) a ověřování v matrikách 28.–29. 11. 2026
tagy: [genealogie, rodokmen, myheritage, cizi-stromy, smart-matches, fronta, overeni, claude-code]
---

# Shody s cizími stromy na MyHeritage

## TL;DR

Když nahraješ strom na MyHeritage, služba nabídne shody s cizími stromy („Smart Matches“): data, místa, rodiče a sourozence,
které tam jiní lidé zapsali. **Návrh z cizího stromu je ukazatel, kam se v matrice podívat, nikdy doklad.** Stromy se navzájem
opisují (6. 11. 2026 stálo totéž chybné datum křtu v pěti stromech), takže počet stromů se stejným údajem není počet dokladů.
Od 27. 11. 2026 proto návrhy nezapisujeme k osobě, ale do **fronty k ověření v matrikách**; do dat jde až přečtený zápis.
Z návrhů, které už mají výsledek, je vyvrácených dvakrát víc než potvrzených (191 × 94, stav 29. 11. 2026). Cenné je, kam návrhy
ukazují: 301 návrhů nového předka na konci linie u 27 osob.

## Co jsme dělali dřív a proč už ne

Do 27. 11. 2026 jsme shody zapisovali jako údaje úrovně 6 (hypotéza) přímo u osoby, s textem „podle cizího stromu na MyHeritage,
N stromů; neověřeno“ (první kolo 6.–7. 11. 2026: 43 osob se 122 shodami → 24 údajů u 14 osob). Hypotéza u osoby ale vypadá jako
součást stromu, ověřit ji nikdo nemusí a mezi stovkami návrhů se ztratí, co je ověřené. Fronta je místo, kde návrh nezapadne,
a každý řádek má stav. Dřívější hypotézy z MyHeritage jsme do fronty vrátili taky; po ověření se údaj přepíše na doložený,
po vyvrácení odstraní s poznámkou.

Jediná výjimka, kterou jsme udělali: na výslovný pokyn uživatele u stromu příbuzného, který rodinu zná (27. 11. 2026: provdaná jména
a rodiny sourozenců u jedné osoby, bez nových osob), šly údaje rovnou jako úroveň 6.

## Než se shody čtou: strom musí být aktuální

Shody se počítají k nahranému stromu. Aktualizaci děláme **nahráním celého stromu jako nového** (export GEDCOM z našich dat;
27. 11. 2026 strom se 450 osobami), ne ručními opravami na webu služby. **Starý strom se nemaže, dokud se u nového neobjeví
shody**; před smazáním zálohuj fotky starého stromu (u nás 20) a přeřaď sady DNA – maže uživatel.

**Export musí nést místa a povolání jako události, ne jako poznámky.** Náš první export (27. 11. 2026) měl místo jen u obcí
z vlastního seznamu a údaje sourozenců a manželů bral jen ze souhrnné věty, ne z polí – strom šel do služby zčásti bez míst
a služby pak mají podle čeho párovat jen jméno, rok a příbuzné. Po opravě 29. 11. 2026 má místo 997 z 1 080 událostí (92 %):
událost bez místa ho dostane z obce zdrojového matričního zápisu, zemřelí mají povolání (OCCU), bydliště s obdobím a číslem domu
(RESI) a místo pohřbu (BURI); žijící jen jméno, narození a sňatek, bez poznámek a adres. Stejný soubor (562 osob) jsme nahráli
na MyHeritage i na Rodokmeny Online. Export, který dává narození, úmrtí a místa jen do poznámek, dopadl hůř: Rodokmeny Online
z něj nerozpoznaly ani jedno místo. Před nahráním si proto spočítejte, kolik událostí v souboru místo má – jinak čekáte na shody,
které nemají z čeho vzniknout.

**Hotový soubor zkontrolujte dřív, než ho uvidí cizí služba.** Ten soubor s 562 osobami měl chyby, které v datech projektu nebyly:
vznikly až při exportu. Kontrola konzistence na MyHeritage u něj ohlásila 31 problémů (dítě narozené po smrti matky, matka mladší
13 let, sourozenci blíž než devět měsíců). Tři příčiny: dítě předka se připojilo k rodině o generaci výš, nevlastní sourozenec
se dostal k matce z jiného manželství otce a narození dopočítané z věku při úmrtí stálo vedle staršího křtu téže osoby. Naše
kontrola stromu to neviděla, protože hlídala data, ne soubor – a stejně vadný soubor mezitím šel i na Rodokmeny Online. Po opravě
exportu a novém nahrání (567 osob) hlásila služba 23 položek a žádná z nich nebyla chyba exportu: dva skutečné rozpory v pramenech,
sourozenci stejného jména (starší dítě zpravidla zemřelo) a různé tvary příjmení v rodině. Pojistky, které jsme si z toho vzali:

- kontrola běží nad **hotovým souborem**, ne nad daty, a hlídá totéž co služba: dítě po smrti rodiče, rodič mladší 13 let,
  matka starší 50 a otec starší 75 let, událost před narozením, sourozenci blíž než devět měsíců, sňatek před 15. rokem, úmrtí
  před narozením, osoba jako dítě ve dvou rodinách (skript [`kontrola_gedcom.py`](../../../skills/rodokmen-jistota/scripts/kontrola_gedcom.py),
  návratový kód 1 = nenahrávat);
- export ji pouští sám a při nálezu soubor vůbec nezapíše – vadný soubor tak nemá jak odejít;
- výjimka je jen jmenovitá a s důvodem (u nás dvě, obě skutečné rozpory zápisů); výjimka, která už nic nekryje, je chyba;
- rodiče sourozence nebo manžela se berou z jeho vlastního záznamu, ne z toho, u koho je v datech zmíněný;
- po nahrání si v službě otevřete její vlastní kontrolu konzistence a položky projděte: co je chyba exportu, opravte v exportu
  a nahrajte znovu – ruční oprava na webu služby se při dalším nahrání ztratí.

**Soubor, který projde kontrolou konzistence, může být pořád vadný (25.–30. 12. 2026).** Kontrola hledá rozpory v letech; chybu
v obsahu nevidí. Srovnání hotového souboru s daty osobu po osobě našlo jednu obec zaměněnou za jinou, „ml.“ jako příjmení, 12 míst
sňatku a úmrtí převzatých ze zápisu někoho jiného, hypotézy v povolání a bydlišti jako fakt, 126 dávno mrtvých bez úmrtí a jednu možná
žijící osobu vedenou jako mrtvou. Co jsme z toho zavedli:

- místo jen z vlastního zápisu osoby; hypotézy do souboru nejdou; kdo může žít, má jen jméno, narození a sňatek;
- interní slova (čísla řádků deníku, klíče zápisů, čísla karet) hlídá vlastní seznam – v `kontrola_gedcom.py` přepínač
  `--zakazana-slova <soubor>`;
- čištění textu nesmí nic zahodit potichu: export porovná text před a po a bez zapsaného důvodu ztráty soubor nezapíše;
- upozornění, která jsou po ověření v pořádku, mají seznam s důvodem (`--overena <soubor>`); když se údaj změní, kontrola to ohlásí.

**Místa pište do souboru plným názvem: obec, případně část obce, okres, stát** (zkušenost z 29.–30. 11. 2026). MyHeritage žádný
krok pro určení míst nemá, holý název vsi tam zůstane bez okresu. Rodokmeny Online holé názvy určují samy a dvě naše vsi přiřadily
ke stejnojmenným obcím v jiném kraji. Pomohla převodní tabulka z holého názvu na plný, kterou export použije u každého místa,
a test nad hotovým souborem, že každé místo nese okres nebo stát. **Historická obec se přitom nepřevádí na dnešní část:** ves,
která se roku 1849 rozdělila na horní a dolní, jsme u starého zápisu omylem zapsali jako dnešní dolní část, ačkoli to matrika
nedokládá; správný tvar je „Kalná (dnes Dolní a Horní Kalná), okres Trutnov, Česko“. Převodní tabulku proto ověřujte podle dějin
obce, ne podle dnešního seznamu obcí.

**Formát souboru zkontrolujte proti normě GEDCOM 5.5.1**, opět nad hotovým souborem:

- data odpovídají gramatice normy (ABT, BEF, AFT, BET … AND, FROM … TO);
- žádný řádek není delší než 255 znaků; pokračovací řádek CONC nezačíná mezerou a řádek před ním mezerou nekončí;
- odkazy mezi osobami a rodinami vedou oběma směry (FAMS a FAMC proti HUSB, WIFE a CHIL);
- hlavička má povinný odkaz na odesílatele (HEAD.SUBM) – nám chyběl a služby soubor přesto přijaly.

**Co která služba udělá s novým souborem a co po nahrání ověřit:**

- **MyHeritage** z importu vždy založí nový strom, starý maže člověk. Po nahrání ověřte počet lidí na webu (dva stromy vedle sebe
  znamenají dvojnásobek), místa na jednom otevřeném profilu a kontrolu konzistence služby. Číslo domu zapsané v ADDR se zobrazí
  jako samostatný řádek bydliště s číslem.
- **Rodokmeny Online** mají tlačítko „Nahrát novou verzi“, které nahradí verzi téhož stromu, takže se nic nemaže. Na stránce
  „Určit lokality“ projděte položky „Pravděpodobné“ jednu po druhé a „Skoro jisté“ stránku po stránce; hromadně potvrzujte až
  potom. Portál si potvrzení pamatuje pro další nahrání.
- **„Nahráno v pořádku“ tvrďte až po kontrole míst na profilu v cílové službě.** Poprvé jsme to napsali jen podle počtu osob
  a kontroly konzistence; názvy míst nikdo neotevřel a nahrávalo se znovu.

## Čtení shod

- **Podmínky služby to zakazují – jestli tuhle cestu použít, rozhoduje uživatel.** Podmínky MyHeritage (stránka podmínek na webu
  služby, „last updated on April 19, 2026“, čteno 29. 11. 2026) říkají doslova: „It is strictly prohibited to run scripts to automate any activity on the Website“ (je přísně zakázáno spouštět skripty, které
  na webu cokoli automatizují), „The use of AI agents, bots, automated systems, or any other artificial intelligence technology
  (“AI Tools”) to access, scrape, crawl, harvest, or collect data from the Website or Service (including but not limited to family
  trees, historical records, photographs, and DNA results) is strictly prohibited“ (je přísně zakázáno, aby agenti s umělou
  inteligencí, boti a automatické systémy na web nebo do služby přistupovali nebo z nich stahovali a sbírali data, včetně
  rodokmenů, historických záznamů, fotografií a výsledků DNA – zakázaný je tedy už sám přístup), „Furthermore, you may not use AI
  Tools to interact with the Website’s features, automated workflows, or messaging systems“ (nástroji s umělou inteligencí nesmíte ani pracovat s funkcemi webu, jeho automatickými postupy a zprávami), „You must not facilitate access to your MyHeritage account by any AI Tool or third-party automated
  interface. This includes, without limitation, arranging for an AI Tool to access the Service to provide a derivative service,
  search function, or data summary for yourself, other users, or any other third party“ (nesmíte nástroji s umělou inteligencí
  zpřístupnit svůj účet; patří sem i zařídit, aby takový nástroj přistupoval ke službě a připravoval odvozenou službu, vyhledávání
  nebo souhrn dat pro vás samotné) a „You are expressly forbidden from using any content, data, or information from the Website or
  Service to train, develop, improve, or operate any artificial intelligence model, machine learning system, large language model
  (LLM), or similar technology“ (výslovně se zakazuje používat jakýkoli obsah, data nebo informace z webu či služby k trénování,
  vývoji, zlepšování nebo provozu modelu umělé inteligence).
  Za porušení hrozí zrušení účtu a právní kroky. U obcházení předplatného a neoprávněného zpřístupnění databáze nástroji s umělou inteligencí podmínky píšou „is a
  material breach of these Terms and will result in the immediate termination of your account and potential legal action“
  (podstatné porušení podmínek, které povede k okamžitému zrušení účtu a možným právním krokům), u zákazu skriptů „may result in
  the immediate termination of your membership and may result in a legal action for a restraining order, compensation and/or any
  other fair alternative“ (může vést k okamžitému ukončení členství a k žalobě o soudní zákaz, náhradu škody nebo jinou nápravu).
  Že se zrušeným účtem přijdete o přístup ke stromu, předplatnému i výsledkům DNA, je náš odhad důsledku – v podmínkách to takhle
  nestojí.
  Mez naší kontroly: jako text šla přečíst jen verze s hlavičkou „Terms of Use for Residents of the State of Israel“ (podmínky pro
  obyvatele Izraele) se stejným datem; verzi platnou pro sebe si přečtěte sami. Čtení shod agentem jsme přesto zkusili a níže
  popisujeme, jak proběhlo – jako zkušenost, že to technicky jde, ne jako doporučení ani jako výklad, že je to dovoleno.
  **Agent tuhle cestu nenabízí jako samozřejmost:** uživateli nejdřív řekne znění podmínek a riziko a nechá rozhodnout jeho;
  bez výslovného souhlasu v té konverzaci nečte. Cesta, při které agent na web služby vůbec nepřistupuje: uživatel si stránky shod
  otevře a uloží sám a agent čte uložené soubory (z uložených stránek vznikla i část naší fronty). Bez rizika není ani ta: zákaz
  používat obsah služby k provozu modelu umělé inteligence se dá vztáhnout i na uložené stránky. Jestli se jich týká, rozhodnout
  neumíme – posuďte sami.
- **Jen na výslovný pokyn uživatele** a v rozsahu, který určil. MyHeritage je placená služba a automatické procházení může
  zablokovat účet.
- Jak jsme to dělali (je to automatizovaný přístup nástroje s umělou inteligencí, tedy to, co podmínky výš zakazují): pomocník
  čte stránky „Prohlédnout shodu“ v **přihlášeném prohlížeči uživatele** (Claude in Chrome), **jen čtení**, **10 s mezi
  stránkami**, **jeden pomocník v prohlížeči najednou**. Nic neklikat, co mění data: Potvrdit, Odmítnout, Uložit do rodokmenu,
  Extrahovat, zprávy správcům, nákupy. CAPTCHA, „neobvyklá aktivita“, výzva k přihlášení nebo 403/429 → okamžitě konec a hlášení.
- Stránku čte krátký skript v kartě (vrátí jeden řádek JSON: naše osoba, cizí strom, fakta se štítkem „Nové info“ / „Obohacené
  info“, příbuzní). Výstup nástroje se u dlouhé shody ořezává, proto druhý skript vloží na stránku tlačítko, které JSON zkopíruje
  do schránky – nic se neopisuje ručně. Skripty jsou ve složce `skills/rodokmen-jistota/scripts/myheritage/`; platí pro ně totéž – použití rozhoduje uživatel.
- **Rozsah**, který jsme zvolili: přímí předci a vedlejší osoby do 4. generace; sourozenci, manželé a děti od 5. generace jsou
  mimo rozsah (hledat sourozence v 18. století jen proto, že je cizí strom nabízí, se nevyplácí).
- **Délka:** 28. 11. 2026 jsme přečetli 851 z 851 shod u 133 osob za 5 hodin 40 minut (0:40–6:21), bez CAPTCHA. Mechanické čtení
  skriptem zvládl levnější model: 11 pomocníků po sobě, každý asi 12 osob a 60–90 shod, končili stropem asi 110 volání; další
  navázal, kde předchozí skončil. Prvních 23 shod se přepisovalo ručně, ráno je skript přečetl znovu – shoda 23 z 23.
- **Jména správců cizích stromů a jejich stromy jsou cizí osobní údaje:** zůstávají v interních souborech projektu, nikam ven.

## Fronta

Jeden řádek = jeden údaj nebo příbuzný, který cizí strom přidává (u nás soubor JSON Lines). U nás řádky z uložených stránek nebo
z výstupu skriptu dělá převodník svázaný s daty projektu; tvar řádku: adresa shody, název cizího stromu, naše osoba (jméno, roky,
číslo osoby, případně seznam kandidátů), druh údaje (fakt × příbuzný), co (pole), náš údaj, cizí údaj, štítek MyHeritage,
priorita, stav, výsledek (klíč zápisu nebo co zápis říká jinak).

| priorita | co | stav na začátku |
|---|---|---|
| 1 | rodič předka, kterému v datech rodič chybí (konec linie) | čeká |
| 2 | datum nebo místo události předka; rodič, kterého máme, s daty navíc | čeká |
| 3 | sourozenec, manžel, dítě | čeká do 4. generace, od 5. mimo rozsah |
| 4 | ostatní | čeká do 4. generace, od 5. mimo rozsah |

- Mimo rozsah se vrací na „čeká“ jen tehdy, když zápis sourozence pomůže najít rodiče předka (křest sourozence s rodiči a domem).
- Rozpor návrhu s naším přečteným zápisem se znovu nehledá. Výjimka: náš zápis je čtený nejistě nebo je sporný – pak priorita 2,
  ale návrh spor nerozhoduje (cizí strom mohl číst tutéž knihu).
- **Stejnojmenné osoby převodník nepřiřadí.** U 21 osob jsme je přiřadili ručně podle manžela, rodičů a dětí na stránce shody
  (793 návrhů); 94 návrhů zůstalo bez osoby.
- **Ověření** běžným cyklem (nejmladší událost napřed, celá strana, čtení naslepo, dávka nejvýš 15 zápisů, oponentura). Zadání
  pomocníka z řádku fronty: osoba, událost, obec a roky z návrhu ±3, jména, která má zápis obsahovat, a věta „návrh je z cizího
  stromu, neopisuj ho, čti zápis“. Řádky seskup po obci a knize – jedna kniha, víc návrhů.
- **Výsledek zpět do fronty:** ověřeno + klíč zápisu · vyvráceno + co zápis říká jinak · nenalezeno + rozsah a stupeň ověření
  („není“ platí až po druhé cestě) · mimo rozsah + důvod. U zapsaného údaje poznámka „vodítko: cizí strom na MyHeritage“.

## Co fronta dala (stav 29. 11. 2026)

| | řádků návrhů |
|---|---|
| celkem ve frontě | 5 709 (z toho 5 698 z nočního čtení 28. 11., z 243 cizích stromů) |
| mimo rozsah | 3 692 |
| čeká | 1 691 |
| **ověřeno** | **94** |
| **vyvráceno** | **191** |
| nenalezeno | 41 |

**Pozor při čtení čísel:** počítají se řádky návrhů, ne stromy. Jeden přečtený zápis často vyvrátí celou skupinu návrhů najednou
(jedna dávka: 10 ověřeno, 62 vyvráceno), takže poměr neříká, kolik stromů je chybných. Říká, že návrh cizího stromu bez přečteného
zápisu do dat nepatří. Příklad vyvrácení (28. 11. 2026): cizí strom nabízel jako naši předkyni dívku pokřtěnou roku 1770 – matrika
ukázala, že zemřela ve třech týdnech; předkyní je stejnojmenná dívka, dcera jiného otce, pokřtěná o čtyři roky dřív.

## Index matrik na MyHeritage není náhrada snímků

MyHeritage nabízí i index slovenských matrik. 28. 11. 2026, když FamilySearch stál za CAPTCHA, byl index pro naše dvě farnosti
jen převzatý index FamilySearch bez snímků – ověření v matrice jím nenahradíš. Dřív nám výzkum osoby na MyHeritage našel klíčový
křest dřív než FamilySearch; jak je to u jiných farností, nevíme.

## Hroby a přepsané záznamy (první běh 4. 12. 2026)

Weby s fotkami hrobů a přepsanými nápisy (u nás jeden hřbitov, 137 přepsaných záznamů) a indexy matrik bez snímku matriky jsou
stejný druh pramene jako cizí strom: přepis dělal dobrovolník, ne matrikář.
- **Náhrobek je evidence, ne matrika.** Zapisuje se jako zápis hrobu se stavem „z evidence“. Přepis hrobu a index matriky
  jdou k osobě jako hypotéza a do fronty k ověření jen tam, kde matrika k osobě online není; kde je, čte se matrika.
- **K osobě ve stromu se hrob připojí jen při shodě celého data narození** (den, měsíc, rok), **nebo když leží ve
  společném hrobě s doloženými příbuznými.** Jméno a rok nestačí: u jednoho náhrobku se jménem a rokem úmrtí jsme našli ve
  sčítání druhého muže téhož jména v téže vsi – hrob zůstal nepřipojený, dokud další pramen neřekne, který z nich to je.
- **Kámen proti našemu údaji:** když náhrobek říká jiné datum než zápis v datech, nic se nepřepisuje – rozpor se zapíše jako
  rozpor (stav „zápisy si odporují“) a rozhodne matrika.
- Cizí stromy u hrobů a záznamů jdou jen do fronty, stejně jako shody stromů výš.

## Časté chyby

| Chyba | Jak se jí vyhnout |
|---|---|
| údaj z cizího stromu zapsaný rovnou jako hypotéza k osobě, „aby nezapadl“ | do fronty; tam nezapadne |
| stromy se shodným údajem počítané jako nezávislé doklady | stromy se opisují; doklad je zápis |
| čtení shod bez pokynu uživatele nebo mimo jeho rozsah; klik na „Potvrdit“ či „Uložit do rodokmenu“ | jen čtení, rozsah z pokynu |
| index matrik MyHeritage brán jako náhrada snímků | ověřit v matrice |
| starý strom smazaný před objevením shod u nového | mazat až po shodách, po záloze fotek a přeřazení DNA |
| náhrobek připojený k osobě podle jména a roku | jen shoda celého data narození nebo společný hrob s doloženými příbuznými; jinak fronta |

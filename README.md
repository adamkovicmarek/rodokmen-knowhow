# Rodokmen s Claude Code: od matrik ke knize rodu

![Otevřená kniha rodu: vlevo úvod části „Z poddaných občané, 1848–1914“ s mapou Rakouska-Uherska a znaky, vpravo strana Josefy a Františka Lelkových se dvěma kabinetními fotografiemi a průkazem státních drah z roku 1913](docs/kniha-dvoustrana.jpg)

*Ilustrační ukázka: dvě strany z knihy rodu, kterou takhle skládáme.*

Zkušenosti z intenzivní stavby rodokmenu z matrik s Claude Code od října 2026 a tři skilly, které doplňují veřejný plugin
[rodokmen od J. Šaršona](https://github.com/sarsonj/rodokmen-skill). Plugin vás provede od rodinných vzpomínek přes matriky
k rodinnému webu. Tady je to, co jsme k němu dopsali a co jsme se při práci naučili. Většina platí pro každý rodokmen z matrik:
jak poznat, čemu ve stromu věřit, jak kontrolovat čtení starého písma, jak nechat agenta pracovat přes noc, jak přepsat a vytěžit
vyprávění rodiny a jak z toho vysázet knihu. Jednou z částí jsou i Slovensko, bývalé Uhry a vystěhovalci do USA.

**Bez pluginu rodokmen skill `rodokmen-jistota` nedává smysl. Začněte jím.** Skilly `rodokmen-kniha` a `rodokmen-rozhovory`
fungují i samostatně.

**Autor:** Marek Adamkovič · **Stav:** verze 1.5.0, 31. 12. 2026 · návody ověřené s pluginem rodokmen 0.7.0–0.10.2, běžíme na 0.13.1

> **Než začnete**
>
> Umělá inteligence staré písmo čte s chybami. V našem měření na 65 údajích potvrzených jiným zápisem měl nejlepší čtenář
> správně 94 % a další dva 72 % a 58 % ([měření](<znalosti/genealogie/rodokmen/cteni-a-ocr.md>)). Tři čtení téhož výřezu se navíc umějí splést stejně.
> Většina toho, co tu najdete, proto řeší kontrolu: čemu ve stromu věřit a jak poznat, že se čtení spletlo.
> Genealoga to nenahrazuje a za správnost rodokmenu ručíte vy.

## Začínáte od nuly?

Nepotřebujete znát celý rod. Stačí jeden předek, u kterého víte tři věci: jméno, přibližné datum jedné události
(narození, svatba nebo úmrtí) a obec, kde se stala. Od něj se dá jít zápis po zápisu dál do minulosti.

1. **Sepište, co ví rodina.** Rodné, oddací a úmrtní listy, parte, staré fotky s popisky a vyprávění nejstarších příbuzných.
2. **V každé větvi najděte prvního předka, který je už v matrikách na webu.** Větev je každý z vašich prarodičů.
   Archivy zveřejňují zhruba narození starší 100 let, svatby starší 75 let a úmrtí starší 30 let. Mladší zápisy vydává
   matriční úřad jen blízkým příbuzným.
3. **Podle obce najděte farnost a archiv.** Knihy narozených, oddaných a zemřelých vedla farnost, pod kterou obec patřila.
   Dnes je má oblastní archiv a většinou jsou na webu. Plugin rodokmen pozná, který archiv to je a kde knihy hledat.
4. **Čtěte od nejmladší události.** Úmrtí uvádí věk, svatba rodiče obou snoubenců, křest rodiče, často i prarodiče a číslo domu.
   Každý zápis tak dá jména a obec pro další generaci.
5. **Opakujte to pro každou větev zvlášť.** Každá vede do jiné obce, často do jiného archivu a někdy do jiné země.

V Claude Code na začátek stačí napsat třeba:

> Chci začít rodokmen. Vím, že pradědeček Josef Novák se narodil kolem roku 1895 v Lomnici nad Popelkou.

## Jak to do sebe zapadá

Plugin rodokmen je základ: vede projekt od rodinných vzpomínek přes matriky k rodinnému webu a nese seznam archivů a pořadí
kroků, když matriky nestačí. Naše tři skilly jsou vrstva nad ním – `rodokmen-jistota` na jistotu údajů a kontrolu čtení,
`rodokmen-kniha` na knihu rodu a `rodokmen-rozhovory` na přepis rozhovorů s rodinou. Každý skill má ve své složce `znalosti/`
i texty našich zkušeností a Claude je má otevřít, když na danou situaci dojde – třeba když matriky skončí nebo když příbuzný odjel
do Ameriky. Skilly se spouštějí podle toho, co napíšete (oddíl „Jak se skilly pouštějí“ níž).

## Tři skilly

| Skill | Co umí | Co potřebuje | Kde začít |
|---|---|---|---|
| `rodokmen-jistota` | stav jistoty u každého údaje podle druhu pramene (sedm pojmenovaných stavů; „doloženo“ jen úřední nebo rodinný doklad, nebo dva nezávislé zápisy), čtení naslepo, zadání kritika, kontrola návaznosti stromu, noční běh, „není“ až po druhé cestě, kontrola souboru stromu před nahráním na MyHeritage, žádosti úřadům, uherské a slovenské matriky, návod pro hledání v USA | plugin rodokmen, Python 3.9+, bash | [`skills/rodokmen-jistota/README.md`](<skills/rodokmen-jistota/README.md>) |
| `rodokmen-kniha` | pravidla psaní knihy rodu (zajímavosti, vojáci, povolání, vztahy, kotvy), zadání pro pisatele kapitoly, kontrola textu proti listu faktů, kontrolní seznam kritika pro kapitolu i celou knihu, sazba v Typstu na A4 nebo fotoknihu 21 × 28 cm s měřením PDF | na sazbu Typst 0.15+, Python 3.9+ a `pdftotext`; plugin rodokmen není nutný | [`skills/rodokmen-kniha/README.md`](<skills/rodokmen-kniha/README.md>) |
| `rodokmen-rozhovory` | přepis nahrávky rozhovoru s rodinou se jmény mluvčích podle otisku hlasu, banka hlasů, opravy jmen, jedna stránka ke kontrole | Mac s Apple Silicon na lokální přepis, `ffmpeg`, Python 3.10+ ve dvou prostředích, účet na Hugging Face pro model rozdělení mluvčích | [`skills/rodokmen-rozhovory/README.md`](<skills/rodokmen-rozhovory/README.md>) |

Shody s cizími stromy na MyHeritage vlastní skill nemají. Postup je popsaný v textu s varováním o podmínkách služby
([`myheritage-shody.md`](<znalosti/genealogie/rodokmen/myheritage-shody.md>)); skill `rodokmen-jistota` k němu nese dva skripty
pro čtení stránek shod v prohlížeči jako doklad cesty, kterou jsme zkusili. Podmínky MyHeritage skripty zakazují; použít je
rozhoduje uživatel na vlastní riziko ([`scripts/myheritage/README.md`](<skills/rodokmen-jistota/scripts/myheritage/README.md>)).

## Co tu najdete podle toho, co řešíte

| Řešíte | Začněte tady |
|---|---|
| otázku, čemu ve stromu věřit | [jistota a kontrola](<znalosti/genealogie/rodokmen/jistota-a-kontrola.md>): sedm stavů jistoty podle pramene, čtení naslepo, kritik; skill [`rodokmen-jistota`](<skills/rodokmen-jistota/SKILL.md>) |
| staré písmo, které modely čtou s chybami | [čtení a OCR](<znalosti/genealogie/rodokmen/cteni-a-ocr.md>): co který model umí a kde se plete; [čtení zápisu](<skills/rodokmen-jistota/reference/cteni-zapisu.md>) |
| kde hledat dál, když matriky nestačí | seznam archivů a pořadí kroků: plugin [rodokmen](https://github.com/sarsonj/rodokmen-skill); naše zkušenosti: [postup](<znalosti/genealogie/rodokmen/postup.md>), [archivy v Česku a na Slovensku](<znalosti/genealogie/rodokmen/archivy-cesko-slovensko.md>); po každé dávce: [doplňkové kolo](<skills/rodokmen-jistota/reference/doplnkove-kolo.md>) (sčítání, mapy, kroniky, tisk, legie) |
| agenta, který pracuje přes noc bez vás | [kontrolní seznam nočního běhu](<skills/rodokmen-jistota/reference/nocni-beh.md>) |
| tvrzení „v archivu to není“ | [negativ platí až po druhé cestě](<skills/rodokmen-jistota/reference/negativ-a-opakovani.md>) |
| vyprávění babičky nahrané na telefon nebo diktafon | skill [`rodokmen-rozhovory`](<skills/rodokmen-rozhovory/README.md>) na přepis se jmény mluvčích, [rozhovory s rodinou a nahrávky](<znalosti/genealogie/rodokmen/rozhovory-s-rodinou-nahravky.md>), [fakta z nahrávek do stromu](<skills/rodokmen-jistota/reference/fakta-z-nahravek.md>) |
| návrhy shod z cizích stromů | [shody na MyHeritage](<znalosti/genealogie/rodokmen/myheritage-shody.md>) |
| knihu rodu pro rodinu | skill [`rodokmen-kniha`](<skills/rodokmen-kniha/README.md>), [psaní knihy](<znalosti/genealogie/rodokmen/kniha-rodu.md>), [šablona sazby](<skills/rodokmen-kniha/sazba/>), [čeština vyprávění](<skills/rodokmen-kniha/reference/cestina-vypraveni.md>), [kontrola kapitoly a celé knihy](<skills/rodokmen-kniha/reference/zadani-pisatele-kapitoly.md>) |
| žádost na matriční úřad o mladší zápis | [žádosti úřadům](<skills/rodokmen-jistota/reference/zadosti-uradum.md>) |
| dobu, ve které předci žili | [doba, povolání a vojáci](<znalosti/genealogie/rodokmen/kontext-doby-a-vojaci.md>) |
| předky na Slovensku nebo v bývalých Uhrách | [čtení uherských matrik](<znalosti/genealogie/rodokmen/cteni-uherskych-matrik.md>): latinské, maďarské a řeckokatolické zápisy |
| předky před začátkem matrik nebo jejich dům a grunt | [gruntovní knihy, urbáře a soupisy](<znalosti/genealogie/rodokmen/archivy-cesko-slovensko.md>) (oddíl z prosince 2026): co z nich jde do stromu a s jakou jistotou |
| dům předků na staré mapě | [od čísla domu k mapě](<skills/rodokmen-jistota/reference/cisla-domu-a-mapy.md>): která mapa nese čísla domů a která jen parcely |
| příbuzné, kteří odjeli do Ameriky | [jak hledat v USA](<skills/rodokmen-jistota/reference/usa.md>): kde začít, čísla sbírek, pasti; [jak jsme své vystěhovalce našli my](<znalosti/genealogie/rodokmen/usa-vystehovalci-a-lode.md>) |
| chuť poučit se z cizích chyb | [chyby a poučení](<znalosti/genealogie/rodokmen/chyby-a-pouceni.md>) |

## Instalace

**1. Nejdřív plugin rodokmen – jako plugin.** V Claude Code napište:

```
/plugin marketplace add sarsonj/rodokmen-skill
/plugin install rodokmen@rodokmen-skill
```

**2. Pak naše skilly – pluginem, nebo kopií složky.**

Pluginem, v Claude Code:

```
/plugin marketplace add adamkovicmarek/rodokmen-knowhow
/plugin install rodokmen-knowhow@rodokmen-knowhow
```

Skilly se pak jmenují `rodokmen-knowhow:rodokmen-jistota`, `rodokmen-knowhow:rodokmen-kniha` a `rodokmen-knowhow:rodokmen-rozhovory`.

Kopií jedné složky, v terminálu, třeba pro `rodokmen-jistota`:

```
git clone https://github.com/adamkovicmarek/rodokmen-knowhow.git
mkdir -p ~/.claude/skills
cp -R rodokmen-knowhow/skills/rodokmen-jistota ~/.claude/skills/
bash ~/.claude/skills/rodokmen-jistota/scripts/selftest.sh
```

Složka skillu je úplná včetně znalostí: texty zkušeností, které skill potřebuje, nese ve své podsložce `znalosti/`, takže
z repozitáře nic dalšího kopírovat nemusíte. U ostatních skillů napište místo `rodokmen-jistota` jejich název;
`rodokmen-rozhovory` potřebuje před kontrolou proměnnou `PYTHON` s Pythonem svého prostředí přepisu (postup
v [jeho README](<skills/rodokmen-rozhovory/README.md>)). Poslední řádek kontroly:

| Skill | Poslední řádek kontroly |
|---|---|
| `rodokmen-jistota` | `SELFTEST PROŠEL (45 kontrol)`; bez `zsh` kontrola přeskočí syntaxi skriptu pro schránku macOS a počet je o jednu menší |
| `rodokmen-kniha` | `SELFTEST PROŠEL (12 kontrol)`; bez Typstu, `pdftotext` nebo `pdftocairo` kontrola sazbu přeskočí a počet je nižší (bez Typstu 9) |
| `rodokmen-rozhovory` | `SELFTEST PROŠEL (262 testů)` (v této verzi) |

Pak Claude Code restartujte. Při opakované instalaci starou složku skillu v `~/.claude/skills/` nejdřív smažte: `cp -R` přepíše
jen soubory, které nová verze má, a soubory, které z ní zmizely, nechá ležet.
Do 30. 11. 2026 se skill jmenoval `rodokmen-sk`; kdo má z první verze složku `rodokmen-sk`, smaže ji a zkopíruje `rodokmen-jistota`.

**Aktualizace.** Katalogy pluginů třetích stran se samy neaktualizují. V `/plugin` → Marketplaces zapněte automatickou
aktualizaci u `rodokmen-skill` i `rodokmen-knowhow`, nebo aktualizujte ručně: v Claude Code `/plugin marketplace update rodokmen-skill`
a `/plugin marketplace update rodokmen-knowhow`, pak v terminálu `claude plugin update rodokmen@rodokmen-skill`
a `claude plugin update rodokmen-knowhow@rodokmen-knowhow` a Claude Code restartujte. U kopie složky smažte starou složku skillu
v `~/.claude/skills/` a zkopírujte novou (příkazy výš).

**Pak otevřete Claude Code ve složce svého rodokmenu** a napište třeba:

> Pokračuj v rodokmenu a použij i skill rodokmen-jistota. U každého nového údaje chci vidět, jak je jistý.

Nechcete nic instalovat? Texty ve složce [`znalosti`](<znalosti/genealogie/rodokmen/README.md>) se dají číst samostatně, jako návod.

## Jak se skilly pouštějí

Skill se spustí sám, když zpráva odpovídá situaci, na kterou je napsaný. Zprávy z naší zkoušky, u kterých se spustil:

| Napíšete | Spustí se |
|---|---|
| „U prapradědy mám datum narození, které jsem kdysi opsal od vzdáleného příbuzného. Jak poznám, nakolik se na to dá spolehnout?“ | `rodokmen-jistota` |
| „Farnost má záznamy jen od roku 1720 a tam jsme došli. Dá se jít ještě dál do minulosti?“ | `rodokmen-jistota` |
| „Jdu spát a ráno do práce. Pátrej po pradědových rodičích dál sám, odpovídat nebudu.“ | `rodokmen-jistota` |
| „Chci k Vánocům dát rodičům svázaný výtisk o historii naší rodiny. Jak to celé připravit?“ | `rodokmen-kniha` |
| „Mám krabici starých snímků z alba po babičce a chci k nim popisky do toho svazku o naší rodině, co chystáme do tisku.“ | `rodokmen-kniha` |
| „Strany našeho rodinného sborníku vypadají amatérsky – špatné uvozovky, rozsypané odstavce, osamocené řádky. Jak to vyladit, než to dám vytisknout?“ | `rodokmen-kniha` |
| „Teta mi u kávy dvě hodiny líčila, jak žila prababička, mám to v mobilu jako zvukový soubor. Potřebuju to mít napsané slovo od slova.“ | `rodokmen-rozhovory` |
| „Mám zvukový záznam z návštěvy u dědy, hovoří tam čtyři lidi přes sebe. Jde z toho dostat text, kde bude u každé věty, kdo ji řekl?“ | `rodokmen-rozhovory` |
| „Mám pět souborů m4a, jak se strýcem probíráme příbuzné. Jak je převést na text, aniž bych je posílal někam na internet?“ | `rodokmen-rozhovory` |

**Jak spolehlivě se spouštějí.** Vyzkoušeli jsme to 1. 12. 2026 na 18 zprávách o rodokmenu a na 6 zprávách o něčem jiném:

| Model | Spustil správný skill | Spustil skill, kde neměl |
|---|---|---|
| Opus | u 18 z 18 zpráv | u žádné ze 6 |
| Sonnet | u 17 z 18 zpráv | u žádné ze 6 |

Berte to jako orientační výsledek. Byla to jedna zkouška, zprávy jsme psali sami a popisy skillů jsme na nich ladili.
U vás, s jinou formulací a vedle desítek dalších skillů, může vyjít hůř.

Když se skill nespustí, jmenujte ho: u pluginu `/rodokmen-knowhow:rodokmen-jistota`, u kopie složky `/rodokmen-jistota`
(u ostatních skillů jejich název).

## Jak může vypadat kniha rodu

<p>
<img src="docs/kniha-3d-rod.jpg" width="32%" alt="Strana rodu Lelků z Vřesníku: chalupa č. 26, stromek rodu od roku 1768, citace ze zápisu sňatku z roku 1792 a rodinný list">
<img src="docs/kniha-3d-pluk.jpg" width="32%" alt="Strana pěšího pluku 74: služební list vojáka, mapa cesty pluku na srbskou frontu a výřez matriky zemřelých pluku z roku 1915">
<img src="docs/kniha-3d-dum.jpg" width="32%" alt="Strana domku u potoka Javorky: dobová kresba domu, citace z kupní smlouvy a osa domu v čase">
</p>
<p>
<img src="docs/kniha-3d-svatba.jpg" width="32%" alt="Strana o svatbě v červenci 1792: výřez zápisu z knihy oddaných, výklad sloupců zápisu a výřez vojenské mapy vsi">
<img src="docs/kniha-3d-pozar.jpg" width="32%" alt="Strana o požáru v červnu 1888: výřez obecní kroniky, tabulka shořelých stavení a výřez indikační skici z roku 1841">
<img src="docs/kniha-3d-ves.jpg" width="32%" alt="Strana vsi Zdoba u Košic: vojenská mapa, domy rodiny podle sčítání a přehled států, ke kterým ves patřila">
</p>

*Obrázky jsou ilustrační: strany z knihy rodu autora, zveřejněné s jeho souhlasem.*

Patnáct stran ukázky je ve složce [`ukazka-podoby`](<znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/>)
([PDF](<znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/ukazka-podoby.pdf>)). Šablona sazby pro Typst se skripty je ve skillu
[`rodokmen-kniha`](<skills/rodokmen-kniha/sazba/>) a týchž 15 stran vysází v podobě ukázky (rozdíly v zalomení řádků a z nich svislé posuny obsahu o několik milimetrů; popisek jednoho znaku má navíc
rok platnosti; na Macu písmy ukázky, jinde volně šiřitelnou náhradou); pravidla, podle kterých se strany skládají (výřez pramene, citace, rámeček,
mapa a znaky států s roky platnosti), jsou v [psaní knihy](<znalosti/genealogie/rodokmen/kniha-rodu.md>).

**Stromek příbuzenství** má vlastní galerii: čtrnáct podob na vymyšlené rodině, od jmen na lince po barokní kartuši s mušlí –
[`skills/rodokmen-kniha/sazba/stromky/`](<skills/rodokmen-kniha/sazba/stromky/README.md>). Osm podob kreslí přiložené skripty,
šest je předloh od jiných modelů; v tisku zatím nevyzkoušeno.

<p>
<img src="docs/stromek-kartuse.jpg" width="70%" alt="Stromek tří generací vymyšlené rodiny Novákových: jména v barokních kartuších s mušlí, manželé spojeni dvěma kroužky, osoba strany se silnějším obrysem, nejistá osoba s přerušovaným">
</p>

## Co umí a co ne

- **Umí:** vést u každého údaje stav jistoty podle druhu pramene, pustit druhé čtení naslepo, zadat kritika, hlídat návaznost
  stromu i hotový soubor pro MyHeritage skriptem, vytěžit nahrávku rozhovoru, připravit žádost na matriční úřad, číst uherské a slovenské
  matriky a hledat vystěhovalce v USA (`rodokmen-jistota`); napsat a vysázet kapitolu knihy rodu, porovnat její text s listem
  faktů a změřit hotové PDF (`rodokmen-kniha`); přepsat rozhovor s rodinou
  se jmény mluvčích v počítači uživatele, bez odesílání zvuku (`rodokmen-rozhovory`).
- **Neumí:** `rodokmen-jistota` nic bez pluginu rodokmen. Nenahradí genealoga. Nepřečte knihy, které archiv nemá online.
- **Kniha:** šablona Typst sází podobu ukázky podoby – 15 stran jsme srovnali strana po straně; rozdíly jsou v zalomení
  řádků a z nich svislé posuny obsahu o několik milimetrů, popisek jednoho znaku má navíc rok platnosti. Na Macu sází písmy ukázky, jinde volně šiřitelnou náhradou. Strany se rozvrhují v rukopisu, automatický tok přes
  strany a rejstřík šablona nemá ([README skillu](<skills/rodokmen-kniha/README.md>), oddíl Co neumí). Tisk jsme jen zkoumali, export pro
  tiskárnu jsme nezkoušeli a naše kniha zatím napsaná ani vytištěná není. První celou zkušební knihu podle šablony sestavil
  Michal ([krutis](https://github.com/krutis)) a poslal zpět opravy, které jsou ve verzi 1.5.0.
- **Rozhovory:** lokální přepis běží jen na počítači Apple Silicon (jinde jde dodat soubor slov z jiného přepisovače). Cesta
  z telefonu je vyzkoušená na pětiminutovém výřezu jedné nahrávky, ne změřená; přesnost textu ani mluvčích jsme na ní neměřili.
- **Počítejte s časem.** U nás to jsou od října 2026 večery a noci a nejvíc času spolklo ověřování, ne hledání.
- **Některé archivy strojové čtení omezují nebo zakazují** a nasazují ochranu proti robotům. Čtěte oddíl o podmínkách níž.

## Co tu je

| Složka | Co v ní je |
|---|---|
| [`skills/`](skills/) | tři skilly pro Claude Code: `rodokmen-jistota`, `rodokmen-kniha`, `rodokmen-rozhovory`; každý s README, postupem, skripty a kontrolou `scripts/selftest.sh` |
| [`znalosti/genealogie/rodokmen/`](znalosti/genealogie/rodokmen/) | texty: postup, chyby a poučení, jistota a kontrola, archivy, čtení a OCR, uherské matriky, shody na MyHeritage, rozhovory s rodinou, data a web, kniha rodu, karty doby (obce, povolání, vojenské útvary) |
| [`znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/`](znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/) | ukázka podoby knihy: patnáct stran v HTML a PDF a původ obrázků |
| [`docs/`](docs/) | ilustrační obrázky úvodní stránky: dvoustrana a šest stran knihy rodu autora, stromek příbuzenství s vymyšlenou rodinou |
| [`.claude-plugin/`](.claude-plugin/) | soubory pluginu pro instalaci příkazem `/plugin` |

Kde začít: [`znalosti/genealogie/rodokmen/README.md`](znalosti/genealogie/rodokmen/README.md) (shrnutí a verdikt),
pak README skillu, který potřebujete (tabulka Tři skilly). Změny mezi verzemi: [`CHANGELOG.md`](CHANGELOG.md).

## Podmínky archivů a služeb – rozhodnutí je na vás

Některé archivy a služby automatizované čtení omezují nebo zakazují. Popisujeme, co jsme zkusili, jak dlouho to trvalo a na co
jsme narazili. Je to zkušenost, že postup technicky jde – ne svolení provozovatele a ne doporučení. Dvě místa, kde je zákaz
výslovný:

- **MyHeritage** v podmínkách služby zakazuje skripty i nástroje s umělou inteligencí a zakazuje zpřístupnit takovému nástroji
  účet; hrozí zrušení účtu a právní kroky. Čtení shod agentem v prohlížeči jsme přesto zkusili – je to automatizovaný přístup,
  který podmínky zakazují. Doslovné znění a cesta, při které agent na web nepřistupuje (stránky si uložíte sami a agent čte
  uložené soubory; ani ta nemusí být bez rizika, podmínky zakazují i používat obsah služby k provozu umělé inteligence):
  [`myheritage-shody.md`](znalosti/genealogie/rodokmen/myheritage-shody.md).
- **Některé archivy** nástroje výslovně odmítají nebo zakazují; čtou se jen v prohlížeči, tempem člověka. Co jsme zjistili sami
  a co hlásí jiní uživatelé pluginu: [`skills/rodokmen-jistota/README.md`](skills/rodokmen-jistota/README.md), oddíl Podmínky archivů
  a služeb, a [`zkusenosti-jinych-uzivatelu.md`](skills/rodokmen-jistota/reference/zkusenosti-jinych-uzivatelu.md).

Skill `rodokmen-jistota` je napsaný tak, že agent takový postup nenabízí jako samozřejmost: nejdřív řekne znění podmínek a riziko a nechá rozhodnout
vás. Stejný postup má plugin rodokmen u archivů; jeho výklad ale
počítá jen se čtením jednotlivých snímků tempem uživatele, ne se skripty a dávkami. Podmínky se mění; verzi platnou pro sebe si přečtěte.

## Soukromí

Soubory s daty našeho stromu, snímky matrik ani přepisy rozhovorů tu nejsou. Karty doby jmenují jen
osoby a události ze zápisů starších 100 let, ostatní příklady jsou vymyšlené; o žijících lidech tu nejsou jména ani údaje. Ukázka podoby
knihy nese patnáct stran tak, jak je kniha má: mapy s místy, kde rodina žila, znaky, výřezy z pramenů, jednu stranu s fotografiemi
z doby kolem roku 1913 a stranu o domě, který je v rodině od roku 1877. Jména žijících lidí ani jejich údaje nenese, kromě jména autora; řádek
cesty od předka k autorovi je vzor se zástupnými jmény a skutečnou linii nenese.
Ilustrační obrázky na této stránce jsou strany z knihy rodu autora a nesou údaje jeho rodiny; zveřejnil je sám.

## Licence

Texty: CC BY 4.0 (soubor `LICENSE-texty.md`). Skripty a šablona sazby: MIT (soubor `LICENSE`); totéž platí pro skripty a testy
všech tří skillů. Tři mapy v ukázce podoby knihy (`ukazka-podoby/obr/mapa-*.svg`) vznikly
z hranic projektu [aourednik/historical-basemaps](https://github.com/aourednik/historical-basemaps) a šíří se pod jeho licencí
GPL-3.0 (text licence je ve složce map, soubor `COPYING`). Ostatní obrázky ukázky (znaky, výřezy map, matrik, kroniky a novin a kresba domu)
pod licencí tohoto repozitáře nejsou; jejich původ je v souboru `PUVOD-OBRAZKU.md` ve složce ukázky.
Obrázky ve složce `docs/` jsou strany vykreslené z PDF ukázky podoby knihy a platí pro ně totéž: mapy na nich vznikly z dat
pod GPL-3.0 ([text licence](<znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/obr/COPYING>)), ostatní obrázky mají
původ a licenci podle [`PUVOD-OBRAZKU.md`](<znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/PUVOD-OBRAZKU.md>)
(například znak Jičína na straně pluku: public domain). Pod licencí tohoto repozitáře nejsou.

## Zpětná vazba

Opravy a vlastní zkušenosti vítám – založte hlášení (issue) nebo návrh změny.

**Děkuju:** Michalovi ([krutis](https://github.com/krutis)) za opravu dvou chyb šablony, formát fotoknihy, kontrolní seznam celé knihy
a průzkum tisku ([návrh č. 1](https://github.com/adamkovicmarek/rodokmen-knowhow/pull/1)).

Marek Adamkovič

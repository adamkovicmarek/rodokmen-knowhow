# Změny

## 1.5.0 – 31. 12. 2026

**Opravy šablony knihy, oprava návodu ke starým mapám, návod pro hledání v USA a nové kontrolní skripty.** Část změn navrhl
Michal ([krutis](https://github.com/krutis)), který podle šablony sestavil první celou zkušební knihu
([návrh č. 1](https://github.com/adamkovicmarek/rodokmen-knowhow/pull/1)).

**Opravy – týkají se i toho, co už máte hotové**

- **Ztracená poznámka na okraji** (`sazba/md_na_typst.py`): glosa, vzpomínka, rámeček nebo stromek na okraji, které v rukopisu stály až za
  obrázkem nebo mapou přes celou šířku, z knihy bez hlášky zmizely. Teď stojí vedle textu pod nimi. **Kdo sázel verzí 1.4.0 a starší, ať knihu znovu
  vysází a zkontroluje, že mu na stranách nic nechybí** – strana, na kterou se text vrátil, může být plnější.
- **Hvězdička narození** (`sazba/md_na_typst.py`): „Jan (*1801) a Anna (*1805)“ se vysázelo bez hvězdiček a zčásti kurzívou. Teď hvězdičky zůstávají
  a `*1848*` je dál kurzíva.
- **Iniciála u krátkého začátku kapitoly** (`sazba/sablona.typ`): má-li první odstavec jediný řádek, velké písmeno už nezasahuje do obrázku pod ním.
  Text pod ním se posune asi o 6 mm, takže plná strana může přetéct; měření to ohlásí.
- **Text za názvem bloku** (`sazba/md_na_typst.py`): nadpis napsaný například za `::: osa` se do knihy nedostal a převod nic nehlásil. Teď převod
  skončí chybou s číslem řádku; nadpis patří nad blok jako `## Nadpis`.
- **Měření hotového PDF** (`sazba/mereni.py`) hlídá i obrázky přesahující sazební obrazec, dřív jen slova. Kniha, která měřením dřív prošla,
  proto teď může mít nález.
- **Zdvojené uvozovky** v bloku „Vypráví rodina“ (`sazba/sablona.typ`): citát vycházel jako „„…““. Našel a opravil Michal. Kdo blok
  použil, ať knihu znovu vysází.
- **Zacyklení převodu rukopisu** (`sazba/md_na_typst.py`): obrázek s mezerou v cestě nebo poznámka bez dvojtečky převod nikdy
  nedokončily. Teď skončí chybou s číslem řádku. Našel a opravil Michal.
- **Staré mapy** (`rodokmen-jistota`): návod tvrdil, že čísla domů nesou i císařské otisky. Nesou jen čísla parcel; čísla domů jsou na
  indikačních skicách a každý kraj je zapisoval jinak. Kdo podle otisku určoval dům, ať to ověří na skice.
- **`kontrola_gedcom.py`:** soubor, ze kterého se nepřečetla žádná osoba, prošel jako bez nálezu. Teď je to chyba a výpis vždy začíná počtem osob
  a rodin. Skript nově čte i děti zapsané jen ve vlastním záznamu a křest se značkou BAPM.
- **`kontrola_stromu.py`:** „ml.“ a „st.“ už nejsou příjmení, sňatek s jiným partnerem není sňatek rodičů, léta se spojovníkem se čtou jako s pomlčkou
  a rozpětí narození („* 1810–1812“) se už nečte jako rok úmrtí.

**`rodokmen-kniha`**

- Formát `FORMAT=fotokniha` (ořez 210 × 280 mm, spadávka 3 mm) vedle A4; výchozí A4 se nemění (Michal).
- Nové nepovinné prvky šablony: `::: letopis` (rok, obec a rodina vedle sebe), `::: fotky` (řady fotografií stejné výšky) a obraz přes
  zbytek strany nebo naležato (`{strana=zbytek}`, `{strana=nalezato}`). Rukopis bez nových prvků se sází jako dřív, až na opravy výš; některé dřív tiché
  chyby rukopisu (prázdná `ikona:`, výřez nad 100, prázdný blok `::: cesta`) teď převod zastaví.
- Nový skript `scripts/kontrola_faktu.py` a postup psaní z listu faktů: vypíše každé číslo, datum, jméno, místo a citaci v textu,
  které v podkladech nejsou.
- Kontrolní seznam celé knihy nad hotovým PDF, pravidlo „bez slova autor v tištěném textu“, vějíř a rodinné listy, kontext doby ve
  20. století a průzkum tisku fotoknihy (Michal). Otevřené otázky smějí stát v příloze, nebo v rámečku přímo u odstavce.
- Rozpětí 12–28 slov na větu už nepředepisujeme; délka vět se jen střídá.
- Nejmenší velikosti obrazů podle druhu, co dělat, když se obraz nevejde, a kolik listů unese která vazba.

**`rodokmen-jistota`**

- Nový návod `reference/usa.md`: kde začít, čísla sbírek, sčítání, občanství, úmrtí, fary, nekrology a pasti.
- Odporující si zápisy: chybný může být kterýkoli, jeden nesedící údaj vazbu neruší.
- „Není“ až po kontrolním dotazu na záznam, který v portálu určitě je; čtyři pasti falešné nuly; FamilySearch a Kramerius podrobněji.
- `scripts/kontrola_gedcom.py` hlídá i chyby, které hlásí Rodokmeny Online a MyHeritage; přepínače `--overena` a `--zakazana-slova`. Je přísnější,
  takže soubor, který dřív prošel, teď může mít nálezy, hlavně v poznámkách.
- Nový skript `scripts/vztah.py`: příbuzenský vztah z čísla předka a kontrola slov „babička / pra-“ v textu.
- Mapa matrik a Index matrik jako nápověda, tempo a úklid nočního běhu, dopisy cizím institucím, měření zesílení vybledlého písma.
- Plugin rodokmen 0.13.1: co z něj používáme.

**`rodokmen-rozhovory`** beze změny.

**Aktualizace z 1.4.0:** v Claude Code `/plugin marketplace update rodokmen-knowhow`, pak v terminálu
`claude plugin update rodokmen-knowhow@rodokmen-knowhow` a Claude Code restartujte; kdo skilly kopíroval ručně, smaže staré tři složky a zkopíruje nové
ze `skills/`. Nic se nepřejmenovalo ani neodebralo. Máte-li vlastní kopii složky `sazba/`, vyměňte ji celou, ne jen jednotlivé skripty. **Předtím
si z ní odložte svůj rukopis, obrázky a ze `sablona.typ` slovník `BARVY_RODU`** (barvy rodů) i další vlastní úpravy a po výměně je vraťte, jinak dostanete barvy ukázky.

## 1.4.0 – 16. 12. 2026

- **Jistota podle zdroje místo stupnice 1–7** (`rodokmen-jistota`, `SKILL.md` a `znalosti/jistota-a-kontrola.md`): sedm
  pojmenovaných stavů (doloženo, přečteno, nejisté čtení, odvozeno, od rodiny, hypotéza, zápisy si odporují). „Doloženo“ dává
  úřední list nebo výpis (i opis; dokládá i rodiče a děti, které jmenuje), jiná listina v rodině, dotazník, parte, sčítání, hrob –
  nebo dva nezávislé zápisy v knihách. Jediný zápis v matrice nebo gruntovní knize je „přečteno“.
- **Skript `jistota_udaju.py` stará čísla 1–7 odmítne.** Čte nová pole zápisu `trida_pramene` a `opis_z` a „doloženo“ z jediné
  knihy nepustí; selftest má 22 kontrol. **Máte-li data se starými čísly, nejdřív je převeďte, pak skill aktualizujte** –
  postup ve čtyřech krocích je v `skills/rodokmen-jistota/README.md`, oddíl Co je nového 7.–16. 12. 2026.
- **Čtení naslepo:** samostatný čtenář se omezí jen s `--tools "Read"`; samotné `--allowedTools "Read"` ho neomezí. Čtení
  puštěná podle starší verze návodu přečtěte znovu, nebo jim sundejte značku „naslepo“.
- **Nové znalosti:** gruntovní knihy, urbáře a soupisy poddaných (co dávají a s jakou jistotou), kmotři a svědci jako stopy,
  komise tří modelů pro sporná čtení (rozhoduje, co se píše, stav jistoty nezvedá), měření modelu jiného výrobce jako čtenáře
  sporných polí, další řádky chyb a poučení (negativ z rejstříku podle písmene, tabulka „kdo co četl“ jen skriptem, plán měnící
  data podle nového čtení).
- **Kniha:** tabulka, jak se v textu knihy píšou jednotlivé stavy jistoty (`rodokmen-kniha`, `SKILL.md`).
- **Plugin rodokmen 0.12.3:** co z něj bereme (Porta fontium i pro gruntovní knihy a urbáře).
- **Aktualizace z 1.3.0:** `/plugin marketplace update rodokmen-knowhow`; kdo skilly kopíroval ručně, zkopíruje znovu tři složky
  ze `skills/`. Nic se nepřejmenovalo ani neodebralo.

## 1.3.0 – 6. 12. 2026

- **Galerie stromků příbuzenství** ve skillu `rodokmen-kniha` (`sazba/stromky/`): čtrnáct podob malého rodového stromku na
  vymyšlené rodině – od jmen na lince po barokní kartuši s mušlí. Osm podob kreslí přiložené skripty jako SVG v milimetrech
  (`stromek_jednoduchy.py`, `stromek_kartuse.py`; kreslí jeden tvar rodiny, úpravu pro jiný popisuje README složky), šest je
  předloh vzhledu od jiných modelů. Podoby jsme vybírali na obrazovce; v sazbě ani v tisku zatím vyzkoušené nejsou.
- **Čtení zápisů** (`rodokmen-jistota`, `reference/cteni-zapisu.md`): tabulkové doklady – mapa sloupců ze záhlaví před čtením;
  stejnojmenný sourozenec – průchod křtů týchž rodičů, strop jistoty a doklady, které předka rozliší; zmínka osoby v zápisu
  potomka – kdy dokládá, že žila a kde bydlela.
- **Sporná místa** (`reference/sporna-mista.md`): jiný doklad smí spor rozhodnout za tří podmínek, jinak je jen oporou;
  u tabulkových dokladů záhlaví s čísly sloupců a barevné rámečky; čtení uživatele se cituje jen ze souboru jeho odpovědí.
- **Znalosti:** kontrola souboru stromu podle chyb, které hlásí web porovnávající stromy (popis; skript ve skillu je dál verze
  z 29. 11. 2026 bez těchto kontrol); hroby a přepsané záznamy jako evidence; místní dějiny obcí, obrazy doby s rokem, původem
  a platností a mosty v čase v knize rodu; tři provozní poučení (test kopírující celý projekt, hledání v gitu přes skeny,
  vzorová rodina s daty odvozenými od skutečných).
- **Rozhovory:** dva řádky častých chyb (banka hlasů bez měření, nedoložené slovo v nápovědě přepisovače).
- **Aktualizace z 1.2.0** stejně jako u 1.1.0 níže; nic se nepřejmenovalo ani neodebralo.

## 1.2.0 – 1. 12. 2026

- **Bílý papír.** Ukázka podoby knihy i šablona sazby mají bílou stranu místo nažloutlé: kniha se tiskne na bílý papír
  a náhled má ukazovat výsledek tisku. Přepínač šablony `--input tisk=1` zanikl, bílá je vždy.
- **Mapy států bez podkladu a rámečku.** Sousední státy i moře jsou bílé, podbarvené je jen území státu kapitoly, a mapa splývá se stranou; hranice a názvy sousedních států
  jsou tmavší a silnější (čára 0,5 b., písmo 6,5 b. při šířce mapy 153 mm; mapa služby u pluku 0,54 b. a 6,7 b.).
- **Pravidla pro tisk** ve znalostech skillu `rodokmen-kniha` (`znalosti/kniha-rodu.md`, oddíly Mapy a Tisk): nejmenší
  tloušťka čáry, nejmenší písmo, kontrast měřený číslem proti bílé a zkušební výtisk doma před objednávkou. U každé meze
  je napsáno, co říkají návody tiskáren a co je naše opatrnost; vlastní výtisk knihy zatím nemáme.
- **Ukázka podoby:** řádek cesty od předka k autorovi je vzor se zástupnými jmény zakončený jménem autora; tabulky na straně
  o mírách a penězích mají těsnější řádky.
- **Aktualizace z 1.1.0** stejně jako u 1.1.0 níže. Kdo si šablonu sazby zkopíroval a volal ji s `--input tisk=1`, přepínač vynechá.

## 1.1.0 – 1. 12. 2026

- **Zkušenosti uvnitř skillů.** Každý skill nese ve své podsložce `znalosti/` kopie textů zkušeností, které potřebuje
  (`rodokmen-jistota` jedenáct textů od postupu a archivů po vystěhovalce do USA, `rodokmen-kniha` psaní knihy, dobu a vojáky
  a vzory karet doby, `rodokmen-rozhovory` text o rozhovorech s rodinou). Složka skillu je tak úplná i po kopii samotné;
  zdrojem textů zůstává `znalosti/genealogie/rodokmen/`.
- **Tabulka „kdy co číst“.** `SKILL.md` skillů `rodokmen-jistota` a `rodokmen-kniha` má tabulku situace → soubor → kdy; u některých
  situací tabulka ukládá text otevřít povinně, jakmile na situaci dojde (matriky končí, příbuzný odjel do Ameriky, latinský nebo maďarský zápis,
  otázka, jak knihu udělat). Cesty v tabulce jsou relativní ke složce skillu.
- **Popisy skillů** jmenují situace a věty uživatele, podle kterých se skill spouští. Výsledek zkoušky spouštění a její meze
  jsou na úvodní stránce, oddíl „Jak se skilly pouštějí“.
- **Šablona sazby knihy:** šablona Typst sází podobu ukázky podoby – všech 15 stran ukázky je vysázených šablonou
  a srovnaných se vzorem strana po straně, rozdíly jsou v zalomení řádků a z nich svislé posuny obsahu o několik milimetrů; popisek jednoho znaku má
  navíc rok platnosti. Na Macu sází písmy ukázky (Iowan Old Style,
  Hoefler Text, Apple Symbols), jinde volně šiřitelným Libertinus Serif. Strany se rozvrhují v rukopisu
  ([README skillu](skills/rodokmen-kniha/README.md), oddíl Co neumí). Měření PDF měří i linky, výplně a barvy a přibyla kontrola
  znaků proti evidenci (`sazba/kontrola_znaku.py`). Na straně 121 ukázky je průkaz z roku 1913 po retuši škrtů (originál
  zůstává vedle). Kontrola skillu: `SELFTEST PROŠEL (8 kontrol)`
  (bez Typstu 6); u `rodokmen-jistota` `SELFTEST PROŠEL (15 kontrol)`.
- **Aktualizace z 1.0.0.** Pluginem: v Claude Code `/plugin marketplace update rodokmen-knowhow`, v terminálu
  `claude plugin update rodokmen-knowhow@rodokmen-knowhow` a restart Claude Code; automatickou aktualizaci zapnete v `/plugin`
  → Marketplaces. Kopií složky: starou složku skillu v `~/.claude/skills/` smažte, zkopírujte novou a pusťte její
  `scripts/selftest.sh`.

## 1.0.0 – 1. 12. 2026

- **Tři skilly a plugin.** Repozitář nese tři skilly – `rodokmen-jistota`, `rodokmen-kniha` a `rodokmen-rozhovory` – a dá se
  nainstalovat jako plugin `rodokmen-knowhow` (`/plugin marketplace add adamkovicmarek/rodokmen-knowhow`,
  `/plugin install rodokmen-knowhow@rodokmen-knowhow`); skilly se pak jmenují `rodokmen-knowhow:<název skillu>`. Instalace
  kopií jedné složky do `~/.claude/skills/` funguje dál.
- **Přejmenování `rodokmen-sk` → `rodokmen-jistota`.** Obsah skillu zůstal, název teď říká, co skill dělá. Kdo má starou kopii,
  smaže složku `~/.claude/skills/rodokmen-sk`, zkopíruje `skills/rodokmen-jistota` a pustí jeho kontrolu
  `scripts/selftest.sh` (poslední řádek `SELFTEST PROŠEL (14 kontrol)`). Ve vlastních zadáních a poznámkách přepište název skillu.
- **Šablona sazby přesunuta.** Šablona Typst, převod rukopisu, měření PDF a ukázková kapitola jsou nově ve skillu `rodokmen-kniha`,
  složka `skills/rodokmen-kniha/sazba/`; ve `znalosti/genealogie/rodokmen/kniha-sazba/` zůstala ukázka podoby knihy.
- **Nový skill `rodokmen-rozhovory`:** přepis rozhovorů s rodinou se jmény mluvčích podle otisku hlasu, v počítači uživatele.

## První veřejná verze – 30. 11. 2026

Znalosti ze stavby rodokmenu z matrik, skill `rodokmen-sk`, šablona sazby knihy a ukázka podoby knihy.

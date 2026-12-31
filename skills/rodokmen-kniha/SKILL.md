---
name: rodokmen-kniha
description: Use when se z rodokmenu plánuje, píše, kontroluje nebo sází tištěná kniha rodu – „chci z rodokmenu udělat knihu“, „zkontroluj kapitolu“, plán a rozsah knihy, psaní kapitoly nebo příběhu předka, kapitola o vojácích, třídění zajímavostí, povolání s výkladem, staré fotky a doklady v knize, mapy obcí a území rodů, znaky a fakta doby, typografie (pomlčky, mezery, zalomení, sirotci), zadání pro pisatele a kritika, sazba v Typstu podle přiložené šablony a měření hotového PDF před tiskem. Pracuje nad daty projektu založeného pluginem rodokmen (sarsonj/rodokmen-skill), ale pravidla psaní a šablona fungují i samostatně. NEPOUŽÍVEJ na hledání v matrikách a zápis nálezů (plugin rodokmen, skill rodokmen-jistota) ani na přepis rozhovorů (rodokmen-rozhovory).
---

# Kniha rodu – psaní, kontrola a sazba

Kniha se skládá z dat rodokmenu, nikdy naopak: jména, data, čísla osob a jistoty se berou z dat projektu, kapitola si nic
nedomýšlí. Pravidla vznikla z korektury tří zkušebních sazeb (poslední 33 stran A4 se dvěma kapitolami) a z ukázky podoby
knihy; naše kniha podle nich zatím vytištěná není, první celou zkušební sestavil jiný uživatel (6. 12. 2026). Zkušenosti, čísla a srovnání cest sazby:
[znalosti/kniha-rodu.md](znalosti/kniha-rodu.md).

`<SKILL_DIR>` níže = složka, ze které je tento skill načtený. Pravidla češtiny pro každý text knihy:
[reference/cestina-vypraveni.md](reference/cestina-vypraveni.md) – přečti je před psaním i před kontrolou. Zadání pro pomocníka,
který píše jednu kapitolu, a kontrolní seznam kritika: [reference/zadani-pisatele-kapitoly.md](reference/zadani-pisatele-kapitoly.md).

## Kdy použít
- Píše se, kontroluje nebo sází kapitola knihy rodu; třídí se zajímavosti; připravuje se kapitola o vojácích nebo výklad povolání.
- Zadává se práce pisateli kapitoly (pomocník na silném modelu) a kritikovi (čerstvý kontext, nikdy slabší model než autor).
- Ověřuje se hotové PDF před ukázkou rodině nebo před tiskem.

## Co potřebuješ
- **Data rodokmenu:** osoby s čísly (Kekulého číslování, autor knihy = 1), zápisy s přepisem (v projektu pluginu rodokmen
  `data/osoby.py`, `data/zaznamy.json`, `data/prepisy.json` s poli `orig` a `cs`) a karty doby s prameny. Bez dat fungují
  pravidla psaní a šablona, ale kapitolu není z čeho psát.
- **Sazba:** Typst 0.15 nebo novější (příkazová řádka), Python 3.9+, `pdftotext`, `pdftocairo`, `pdffonts` (balík poppler);
  písma Iowan Old Style, Hoefler Text a Apple Symbols (macOS), jinak volně šiřitelné Libertinus Serif, které má Typst vestavěné. Doporučený cizí skill pro jazyk Typstu:
  [lucifer1004/claude-skill-typst](https://github.com/lucifer1004/claude-skill-typst) – jen odkaz, s tímto skillem ho nepřibalujeme.
- Kontrola, že sazba na tvém stroji běží: `bash <SKILL_DIR>/scripts/selftest.sh` (poslední řádek `SELFTEST PROŠEL (12 kontrol)`;
  bez Typstu, `pdftotext` nebo `pdftocairo` sazbu přeskočí a vypíše méně kontrol – bez Typstu 9).

## 🔒 Vyhrazené informace — povinný krok
Kniha rodu obvykle nese žijící osoby, příčiny smrti a další citlivé údaje. Před psaním se zeptej uživatele, co z toho do knihy
smí (žijící osoby a jejich údaje, příčiny smrti, nemanželský původ, údaje z úředních spisů), a otázku zopakuj se seznamem
žijících osob a citlivých údajů v knize před tiskem. Kapitolu se žijícími osobami neposílej do cizí služby (jiný model, překladač,
online kontrola pravopisu) bez jeho souhlasu. Nic z knihy – kapitola, PDF, ukázka strany – neodchází ven bez otázky; o tom,
komu kniha půjde, rozhoduje uživatel.

## Zkušenosti a know-how – čti, až je potřebuješ
Cesty v tabulce jsou relativní ke složce tohoto skillu (`<SKILL_DIR>`), ne ke kořeni pluginu ani projektu:
`<SKILL_DIR>/znalosti/kniha-rodu.md`.

| Situace | Soubor | Kdy |
|---|---|---|
| psaní kapitoly a sazba: pravidla stylu, zkušební sazby, cesty sazby, tisk | `znalosti/kniha-rodu.md` | povinně před první odpovědí na otázku, jak knihu udělat (plán, rozsah, termín, tisk), před psaním první kapitoly a před sazbou |
| kapitola o vojácích, výklad povolání | `znalosti/kontext-doby-a-vojaci.md` | před kapitolou o vojácích a výkladem povolání |
| vzor karty doby, povolání a útvaru | `znalosti/karty-doby/README.md` | před psaním první karty; karty obcí jsou příklad z jedné rodiny, ne data uživatele |
| podoba stromku příbuzenství (jména na lince, rámeček, okrasná kartuše) | `sazba/stromky/README.md` | než navrhneš nebo změníš podobu stromku v knize, a když uživatel chce ozdobnější rodový stromek nebo kartuši |

## Postup v sedmi krocích
1. **Dohoda s uživatelem:** rozsah (jedna kniha pro všechny čtenáře, nebo víc), řazení (po epochách, uvnitř po místech; čistě
   po rodech by se kontext doby psal opakovaně), formát (A4, nebo fotokniha 21 × 28 cm), počet kusů a vazba (kolik listů unese:
   `znalosti/kniha-rodu.md`, oddíl Tisk), kam půjdou otázky bez odpovědi (příloha, nebo rámeček u odstavce), soukromí podle oddílu výš. Zapiš to.
2. **Podklady kapitoly:** osoby kapitoly, jejich zápisy s celým přepisem, zajímavosti, vojáci, povolání, domy, obrázky a karty doby.
   Podklad dej dohromady skriptem nad daty projektu (u nás to dělá skript, který vypíše balíček kapitoly), ne ručním výběrem –
   ruční výběr vynechává.
3. **Třídění zajímavostí** do čtyř míst (oddíl níže); každá zajímavost má místo, žádná nechybí.
4. **Psaní kapitoly:** pisatel dostane podklady, seznam zajímavostí, pravidla stylu a češtiny a vrátí rukopis v Markdownu
   se značkami (zadání v [reference/zadani-pisatele-kapitoly.md](reference/zadani-pisatele-kapitoly.md)).
   Přísnější a u nás dnes výchozí cesta je **list faktů**: pisatel vidí jen očíslované věty s jistotou, tón a pár obecných pravidel
   (`znalosti/kniha-rodu.md`, oddíl Psaní z listu faktů).
5. **Kontrola kritikem** s čerstvým kontextem proti datům a kartám: každé tvrzení, každá zajímavost, osnova vojáka, povolání,
   vztahy a jména; po opravě druhé kolo.
   Psal-li pisatel z listu faktů, pusť před kritikem `python3 <SKILL_DIR>/scripts/kontrola_faktu.py --fakta list.txt --text kapitola.txt`:
   vypíše každé číslo, datum, jméno, místo a citaci, které v listu nejsou (rc 1 = nález, rc 2 = chyba vstupu). Čte holý text bez značek
   sazby; běžná slova z tvých starších textů mu dá `--slovnik <složka>`. Nevidí číslo přiřazené k jiné osobě, domyšlenou příčinu,
   den vypsaný slovem ani zlomek (úplný seznam v hlavičce skriptu) – to je na kritikovi.
6. **Sazba:** složku `<SKILL_DIR>/sazba/` zkopíruj do projektu knihy, v kopii nahraď `ukazka.md` vlastní kapitolou a tam spusť
   `bash sestav.sh`. Ve složce skillu se sazba nikdy nespouští – `sestav.sh` má natvrdo `ukazka.md` → `ukazka.pdf` a zapisuje vedle
   sebe `ukazka-kapitola.typ` a `ukazka.pdf`, takže by přepsal ukázku v instalaci skillu.
   ```bash
   mkdir -p <projekt knihy>/sazba
   cp -R <SKILL_DIR>/sazba/. <projekt knihy>/sazba/
   cp <rukopis kapitoly>.md <projekt knihy>/sazba/ukazka.md
   bash <projekt knihy>/sazba/sestav.sh
   ```
7. **Měření hotového PDF a příprava tisku:** poslední řádek sazby „Nic nepřetéká; hlavní text 10.6 b. (…)“, jinak oprava.
   Pak věcná kontrola stran (znaky, mapy a fakta doby – oddíl Časté chyby), korektura autora a před tiskem otázka na soukromí.
   **Ladění stran až po uzávěrce obsahu:** fotky a podrobnosti se přidávají průběžně, zalomení a umístění obrázků se dolaďuje až
   naposled; uzávěrku odvoď od dodací lhůty tiskárny. Celou knihu pak projde kritik po stranách hotového PDF podle kontrolního seznamu
   celé knihy v [reference/zadani-pisatele-kapitoly.md](reference/zadani-pisatele-kapitoly.md).
   Export PDF/X a CMYK ani hřbet obálky jsme nezkoušeli.

## Co je zajímavost
Zajímavost je **doložený nebo pravděpodobný konkrétní údaj o jedné osobě, domě nebo události, který čtenář bez zájmu o genealogii
sám převypráví**: překvapí ho (nevěsta v necelých šestnácti), ukáže život doby (výměnek s kozou, tři křížky místo podpisu),
nebo změní osud rodiny (z podruha sedlákem, odchod do Ameriky). Číslo samo o sobě (malý rozdíl věku manželů) zajímavost není. Bez zdrojového zápisu nebo listiny do knihy nejde; nejistota jde do poznámky, ne do věty.

| Místo | Co tam patří | Jak se píše |
|---|---|---|
| `příběh` – hlavní text | osud nebo životní událost (sňatek, ovdovění, smrt a příčina, stěhování, koupě domu, sirotek), vše vojenské a válečné i u sourozenců a bočních příbuzných, dům jako kotva rodu, první doklad rodu, Amerika | jako důvod, proč odstavec vzniká, ne jako rámeček „zajímavost“; nejistota v poznámce pod čarou |
| `okraj` – postranní sloupec | drobnost dokladu nebo zvyku: tři křížky místo podpisu, pravopis jména v čase, přízvisko, přečíslování domu, farář, který zapsal půl rodu; glosy k pojmům | 1–3 věty drobným písmem vedle odstavce, ke kterému patří; pramen v závorce |
| `příloha` – Co hledáme, nebo rámeček na místě | badatelská otázka bez odpovědi (dvě kandidátky křtu, neznámé úmrtí) | dvě možnosti, vyber jednu pro celou knihu: (a) v textu nejvýš jedna věta („úmrtí nemáme“), otázka a stav hledání v příloze; (b) `::: ramecek Co hledáme` přímo u odstavce a hlavní text o mezeře mlčí |
| `vynechat` | bez výpovědi (malý rozdíl věku) nebo zakázané rozhodnutím rodiny | nepíše se |

**Třídění v pěti otázkách:** (1) Má zdrojový zápis nebo listinu? Ne → do knihy nejde. (2) Je to osud, událost, dům, voják,
Amerika? → `příběh`. (3) Je to drobnost dokladu, jazyka nebo čísla? → `okraj`. (4) Je to otázka bez odpovědi? → `příloha` (podle zvolené varianty příloha, nebo rámeček).
(5) Nic z toho → `vynechat`. Umístění veď v jednom souboru (JSON nebo tabulka) s kapitolou a důvodem a skriptem hlídej, že žádná
zajímavost nezůstala bez místa. Pisatel musí každou položku `příběh` vpravit do vyprávění a každou `okraj` dát jako glosu;
kritik kontroluje seznam „zajímavost → odstavec nebo glosa“ a hlásí, co vypadlo. Zkouška definice na 51 zajímavostech dala
30 do hlavního textu, 14 na okraj, 3 do přílohy a 4 vynechat.
Variantu (b) přinesla první celá zkušební kniha (Michal, `krutis`, 6. 12. 2026): příloha otázek na konci čtenáře nezajímala a text kvůli ní nesl
záporné věty. Rámeček má jeden až čtyři body, na straně smí být jen jeden a rodinný list se počítá. My jsme ji v sazbě nezkoušeli.

## Vojáci
Každý voják v datech jde do hlavního textu, i sourozenec nebo boční příbuzný. Seznam vojáků vypiš z dat před každým psaním znovu
a hledací výraz rozšiřuj: napoprvé nám vypadli dva muži, protože výraz neznal slovo „kanonýr“ a zajetí stálo u bočního
příbuzného bez slova „voják“. Ke každému vojákovi kapitola dodá všechny podrobnosti, které prameny dávají, podle osnovy:
1. **útvar v celé hierarchii:** pluk (číslo, název, doplňovací okres), prapor nebo oddíl, setnina, eskadrona nebo baterie,
   u 20. století divize a sbor, posádkové město;
2. **hodnost a funkce** – jen doložená (pluk měl i kováře, písaře, kulometčíky; „vojín v záloze u jezdeckého pluku“ neznamená „jezdec“);
3. **odvod a služba:** rok, délka, kde cvičil;
4. **co útvar dělal** v době jeho služby (karta útvaru: bojiště, ztráty, velitel);
5. **co se mu stalo:** raněn kam a kdy, zajat kde a kým, nemocen čím;
6. **záložní nemocnice a lazarety** s daty a s tím, proč pluk posílal raněné právě tam;
7. **smrt a hrob:** kde, na co, kdo zapsal, kde pohřben;
8. **propuštění, záloha, vysloužilec;**
9. **doklady a obrazy pro tisk:** řádek seznamu ztrát, propouštěcí list, úmrtní zápis nemocnice, novinový výstřižek, fotografie
   vojáka nebo útvaru – přes 170 mm nebo celou stranu.

**Co z osnovy nemáme:** ve variantě (a) to text řekne jednou větou („setninu seznam ztrát neuvádí“) a otázka jde do přílohy; ve variantě (b)
stojí jen v rámečku Co hledáme u vojákova odstavce. Vzor
v dřívějším ukázkovém rukopisu `sazba/test_data/ukazka-1-12-2026.md`: o vojákovi z roku 1817 věta „Pluk, hodnost, délku služby, co jeho útvar dělal, zranění,
nemocnici ani propuštění zápis neuvádí.“ Sousedé u téhož pluku jsou dobový kontext („muži ze vsi u téhož pluku…“), nikdy rodina.

## Povolání a stavy
- **Každé povolání nebo stav jde do knihy v podobě zápisu** (*colonus*, *zsellér*, *inquilinus*, *ludimagister*, *Schuhmacher*,
  „Pod: Mlad: chalup:“), hned za ním český překlad a výklad: co člověk vlastnil, z čeho žil, postavení ve vsi (nad kým, pod kým),
  stálé místo nebo sezónní práce, bydlení, penze.
- **Tři délky výkladu:** jedna věta v hlavním textu za prvním výskytem (vždy); glosa 3–8 vět v postranním sloupci u odstavce,
  kde se povolání objeví poprvé; vlastní odstavec u povolání, které charakterizuje celou rodinu nebo větev (například
  železničářská rodina: stupně drážních zaměstnanců od dělníka na trati přes stálého zřízence po úředníka, kdo měl drážní domek a penzi).
- **Výklad doby se nikdy nepíše jako tvrzení o konkrétním předkovi.** Odstavec o povolání popisuje, jak to v té době obvykle bylo,
  s pramenem a rokem předpisu; co z toho platilo pro předka, smí stát jen s dokladem (listina, sčítání), jinak věta „jaké místo
  zastával on, listiny neříkají“.
- **Výklad jen z karty doby** s pramenem a štítkem (doloženo / dobový kontext / pravděpodobné / domněnka / nevíme), nikdy z hlavy.
  Řádek karty s jediným pramenem z otevřené encyklopedie a karta bez nezávislé kontroly nejdou do knihy jako fakt.
- Inventář povolání z dat (kdo, jaké povolání, má heslo ve slovníčku?) vypiš dřív, než pisatel začne; chybějící hesla jdou do rešerše.

## Vztah, jména, poznámky, obrázky
- **Vztah k autorovi jen z čísla osoby**, nikdy z hlavy (v ukázce stála prababička jako „babička“):

  | Číslo osoby | Vztah k autorovi (č. 1) |
  |---|---|
  | 2–3 | rodiče |
  | 4–7 | děda, babička |
  | 8–15 | pradědeček, prababička |
  | 16–31 | prapra- |
  | 32–63 | praprapra- |
  | 64 a výš | „předek v N. generaci“ |

  Spočítá ho `vztah.py` skillu `rodokmen-jistota` (`vztah.py 31` → praprababička; `--text kapitola.md` najde slova, která s číslem nesedí).
  Generace se číslují jednou řadou v celé knize: osoba č. 1 je první, rodiče druhá, č. 64 je „předek v 7. generaci“.
- **Slovo „autor“ do tištěné knihy nepatří.** Osobu č. 1 zná čtenář jménem: „Janův prapraděd“, „Cesta k Janovi“ (řádek `nadpis:` v bloku
  `::: cesta`), ne „Cesta k autorovi“. Kniha je pro někoho, ne od někoho.
- **Jména podle zápisu:** cizí příjmení bez umělého přechýlení a bez skloňování (Catharina Figura, „s Annou Rosztás“), křestní jméno
  v podobě prvního zápisu, pravopis podle doby (Adamkovits → Adamkovics → Adamkovič), v rejstříku všechny podoby. Česká příjmení
  na -ová se skloňují („s Alžbětou Nálevkovou“).
- **Text tvrdí prostě; nejistota a pramen jdou do písmenné poznámky pod čarou** (a, b, c… od začátku v každé kapitole, 1–2 věty).
  V textu nikdy „(?)“ ani „ztotožnění stojí na…“; „pravděpodobně“ jen u stavů jistoty v tabulce níž. Bez citů, které doklad
  nenese („s těžkým srdcem“ ne, „podruhé ovdověla ve 28 letech“ ano).
- **Stav jistoty údaje a jak ho kniha tiskne** (sedm stavů skillu `rodokmen-jistota`; měkké slovo „pravděpodobně“ je věc sazby, ne dat):

  | stav | v knize |
  |---|---|
  | doloženo, přečteno | věta bez poznámky o jistotě (pramen v poznámce jako jindy) |
  | nejisté čtení | „pravděpodobně“ a poznámka o čtení (co je nečitelné, co stojí v zápisu) |
  | odvozeno | „pravděpodobně“ a poznámka, z čeho je odvozeno (věk → rok, ztotožnění) |
  | od rodiny | řečeno ve větě („podle vyprávění rodiny“, kdo to řekl) |
  | hypotéza | netiskne se jako fakt; jen v příloze nebo rámečku „Co hledáme“, nebo jako řečená domněnka s označením |
  | zápisy si odporují | obě hodnoty a co rozhodne (zápisy, které si odporují) |
- **Kniha doklady ukazuje, ne jen popisuje:** výřezy matrik, kronik, listin a map stojí u textu, který se o ně opírá. Chybějící snímek jde
  na seznam ke stažení před sazbou kapitoly. Vějíř ukazuje všechny předky, které data mají (nejistého čárkovaně), a rodinné listy stojí
  uvnitř kapitol, plné.
- **Nejmenší velikost podle druhu obrazu:** portrét 56 mm, skupina 120 mm, pohled na obec 70 mm ve dvojici přes 170 mm, jinak 120 mm, celá mapa
  170 mm; malý smí být jen znak nebo značka. Nevejde-li se obraz: méně obrazů a větší, další strana, nebo vynechat – nikdy zmenšit
  pod mez ani kvůli němu potichu krátit text. Tabulka: `znalosti/kniha-rodu.md`, oddíl Velikost obrazů.
- **Obrázek čitelný, nebo žádný:** přes 170 mm, půl strany nebo celou stranu, s popiskem, co na něm je a kde na něm najít hledané
  jméno. Postranní sloupec nese jen text – miniatury map a zápisů v něm nikdo nepřečte. Na šířku 170 mm je potřeba aspoň
  2 000 px (300 dpi). **Popisek a glosa tvrdí jen to, co je na obrázku nebo v dokladu vidět:** název úřadu na razítku není osoba,
  každé sloveso děje (vydal, podepsal, sloužil) potřebuje oporu v dokladu, cizí slovo se překládá podle slovníku, ne podle podoby.
  Dobu odvozenou z razítka, jazyka formuláře nebo ateliéru popisek říct smí, pokud nepředstírá přímý doklad.
- **Úpravy obrázků uživateli sám navrhuj.** Při výběru obrázků kapitoly projdi každou fotku a každý sken a vypiš, co by šlo zlepšit;
  ke každému návrhu řekni, co se změní a co se tím ztratí, a zeptej se, jestli to uživatel chce – bez souhlasu neupravuj nic.
  Na co se dívat: utržený roh nebo díra · škrty a pozdější čmáranice přes doklad · snímek nakřivo (narovnat podle okraje karty nebo
  řádků) · snímek otočený o čtvrt kruhu · okraj skeneru nebo stůl kolem dokladu (oříznout) · vybledlost, barevný nádech, slabý kontrast ·
  skvrny, přehyby, prach a škrábance · odlesk nebo stín u fotky z mobilu (naskenovat znovu, retuš nepomůže) · malé rozlišení.
  Výsledek ukaž před a po: zvětšený obrázek i celou stranu knihy. **Pravidla retuše:** původní sken se nemění, upravený soubor má nový
  název; odstraní-li retuš stopu, která něco říká (škrt zneplatnění, přípis, razítko), popisek to řekne („Originál je křížem
  přeškrtnutý, nejspíš když průkaz přestal platit. Pro knihu jsme škrty vyretušovali.“); obličej, razítko, podpis ani písmo se
  nedokreslují z hlavy; písmo dopočítané pod škrtem je odhad pro vzhled – čte se vždy z původního skenu a nejistota čtení zůstává
  v poznámce; výřezy matričních zápisů a celé strany knih jsou doklad a neretušují se; slabá místa retuše uživateli řekni.
  Jak na škrty barevnou tužkou bez grafického programu: barvu papíru odhadni z okolí, podle podílu barevných složek odliš škrt od
  černého tisku a hnědého inkoustu, škrt poznej jako dlouhý rovný tah (razítko a podpis téže barvy tak zůstanou), pod škrt vrať papír
  z okolí se zrnem. Kde škrt kříží razítko nebo podpis stejné barvy, oddělit je spolehlivě nejde – tahy pod ním zůstanou přerušené.
- **Listina se vytěží celá** z přepisu (`orig`, `cs`), ne z pole se shrnutím: z trhové smlouvy jdou do textu 60 čtverečních sáhů
  za 42 zlatých, tři křížky místo podpisu, výměnek vyjmenovaný položku po položce. Dobové obraty doslova v uvozovkách.

## Kotvy v rukopisu
U každého odstavce stojí neviditelný komentář s čísly osob a klíči zápisů, ze kterých odstavec vznikl:
`<!-- osoby: 12, 13; zapisy: obec_krest_jmeno_1768, obec_snatek_jmeno_1792 -->`. Převod do Typstu ho nesází. Když se po vytištění
změní data (nový zápis, oprava čtení), stačí vypsat změněné osoby a zápisy a vyhledat je v kotvách – výsledek je seznam odstavců
k přepsání pro další vydání. Data pro jedno vydání zmraz (značka verze v gitu) a do vytištění je neměň.

## Sazba
Šablona a skripty jsou ve složce [sazba/](sazba/); spouští se jen v kopii (krok 6). Sází se **Typstem**, ne tiskem HTML
z prohlížeče: Chrome při toku přes strany neumí poznámky pod čarou ani živé záhlaví a text, který se do strany pevné výšky
nevejde, tiše ořízne. Závazný vzor podoby je ukázka podoby knihy (15 stran, `ukazka-podoby.pdf` a `index.html`): není ve složce skillu, při instalaci
pluginem leží v kořeni pluginu mezi znalostmi o rodokmenu (složka `kniha-sazba/ukazka-podoby/`), jinak
[na GitHubu](https://github.com/adamkovicmarek/rodokmen-knowhow/tree/main/znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby). Ukázková
sazba šablony (`sazba/ukazka.md` → `ukazka.pdf`) sází tytéž strany. Sedm zjištění z převodu HTML do Typstu (⚭ z Apple Symbols,
výška řádku jako v prohlížeči, odsazení mezerou, výřez otočené fotky, tabulka s posledním sloupcem `auto`, poznámky pod textem
strany, strana jako blok pevné výšky) a výklad: `znalosti/kniha-rodu.md`, oddíl „Sazba podle ukázky podoby“.
**Podoba stromku příbuzenství:** čtrnáct podob na vymyšlené rodině je v galerii `sazba/stromky/galerie.html` (otevři ji uživateli
v prohlížeči a nech ho vybrat); osm z nich kreslí skripty `sazba/stromky/stromek_jednoduchy.py` a `sazba/stromky/stromek_kartuse.py` jako SVG
v milimetrech, šest je předloh od jiných modelů. Postup výběru a meze (čitelnost na 80 mm, kolik ozdoby strana unese):
`sazba/stromky/README.md`.
- **Rozvržení (`sablona.typ`):** A4 (výchozí) nebo fotokniha se spadávkou (odrážka Formát níž), sazební obrazec 170 mm (vnitřní okraj 24 mm, vnější 16 mm, nahoře 17 mm, dole 16 mm);
  hlavní sloupec 120 mm, 10,6 b. s řádkem 15,9 b. (1,5), do bloku, dělení slov česky; postranní sloupec 42 mm vpravo (glosy 8,8–9,4 b., rámeček a stromek na okraji)
  nebo celá šíře; poznámky písmeny hned pod textem strany. **Strana je blok pevné výšky** – co stojí na které straně, říká rukopis
  (`---` = další strana kapitoly); nic nepřeteče na další stranu, přetečení hlásí `mereni.py`.
- **Písma:** Iowan Old Style, iniciály Hoefler Text, ⚭ Apple Symbols (macOS). **Když Mac písma chybí, `sestav.sh` vypíše „Písmo …
  v systému chybí, sázím volně šiřitelným písmem Libertinus Serif“ a sází jím** (Typst ho má vestavěné; zalomení řádků se pak
  od ukázky liší). Písma se do repozitáře nepřibalují. Ručně: `typst compile --input pismo=volne …`. Mapy SVG nesou vlastní
  písmo (v ukázce Iowan Old Style), volba písma sazby na jejich popisky nepůsobí.
- **`md_na_typst.py`** převede rukopis na Typst (značky v tabulce níž a v hlavičce skriptu). Hlavička kapitoly pod `# Název`
  a `*podtitul*`: `rod:`, `zahlavi: Vlevo | Vpravo`, `ikona: soubor.svg`, `strana: 61` (sudá strana = vnitřní okraj vpravo),
  `okraje: suda | licha` (okraje sudé nebo liché strany bez ohledu na číslo – když má strana v knize stát jinde, než říká její
  číslo, např. po vložené příloze), `okraj: ne`, `okraj-nahore:`, `iniciala: ne`, `obdobi:`. Obrázek `![popisek](cesta){sirka=170mm vyska=68mm vyrez=56}`
  (bez `sirka=170mm` v hlavním sloupci; `vyrez` = poloha výřezu v % výšky). Svislé mezery jsou jako okraje CSS ukázky a sousední
  se slévají; atributy `{nahore=3mm dole=0mm}` za obrázkem, `## Oddíl` nebo řádkem `::: …` je mění. Poznámka `[^a]` nese písmeno,
  které se vytiskne. Chyba rukopisu (neznámá značka nebo atribut, neuzavřený blok, poznámka bez definice či bez odkazu, obrázek
  s mezerou v cestě, rod mimo `BARVY_RODU`) převod zastaví s číslem řádku.
  **Hvězdička přímo před číslicí** na začátku, po mezeře nebo po závorce je značka narození (`*1801`), ne kurzíva; kurzívou
  je jen tehdy, když ji nejbližší další hvězdička zavírá hned za slovem (`*1848*`). **Text za názvem bloku** smí stát jen u `cast`, `glosa`, `ramecek`, `ramecek-okraj`, `mapa`, `znak`
  a `vineta`; u ostatních bloků patří nadpis nad blok jako `## Nadpis`.
- **`mereni.py`** změří hotové PDF: písmo (`pdffonts`), velikost hlavního textu 10,6 b. (výška slova z `pdftotext -bbox` je
  u Iowan Old Style 1,365 × velikost, u Libertinus 1,14 ×), slova i obrázky mimo sazební obrazec (přesah obrázku do zhruba 0,8 mm nemusí zachytit), číslo každé strany; na druhé sazbě bez
  obrázků (`--input bez-obrazku=1`, `pdftocairo -svg`) nejvýš jeden rámeček na straně (0,25 mm), žádné podbarvení, linky jen
  0,2 / 0,25 / 0,3 / 0,4 / 0,45 mm, barvy jen z palety šablony. Velikost tvrď jen z hotového PDF. Okraje stran s `okraje:`
  zná z převedeného rukopisu (`--kapitola`, `sestav.sh` ho předá; při ručním spuštění ho předej vždy). Linky a obrysy rámečků, které by
  přesáhly dolní okraj bez textu, měření nehlídá.
- **`sestav.sh`** udělá vše jedním příkazem (volba písma, převod, obě sazby, měření). Typst mimo `PATH`: `TYPST=/cesta/k/typst bash sestav.sh`.
  Testy: `python3 sazba/test_sazba.py`.
- **Formát:** `FORMAT=fotokniha bash sestav.sh` sází fotoknihu na výšku (ořez 210 × 280 mm, spadávka 3 mm na každé straně, strana PDF
  216 × 286 mm); bez proměnné vyjde A4 bez spadávky. Ručně `typst compile --input format=fotokniha …` a `mereni.py` se stejnou
  proměnnou `FORMAT`. Fotokniha je o 17 mm nižší než A4, takže strany zalomené pro A4 přetečou a měření to hlásí – strany rozvrhuj až pro
  zvolený formát. Rozměr ořezu a spadávky odečti v programu tiskárny a změň ho v `sablona.typ` (`FORMATY`, jediné místo; šířka musí zůstat 210 mm).
- **Bílý papír a tisk:** šablona sází na bílou i na obrazovce, mapa státu nemá podklad ani rámeček. Tónovaná čára nejméně
  0,5 b., písmo v mapě a popiscích nejméně 6 b. a tmavé, kontrast měřený číslem proti bílé; před objednávkou tisku zkušební
  výtisk několika stran doma ve skutečné velikosti. Meze, naše hodnoty a zdroje: `znalosti/kniha-rodu.md`, oddíly Mapy a Tisk.
- **Přejímka strana po straně:** po změně šablony vykresli ukázku i PDF ukázky podoby (`pdftoppm -r 80`) a porovnej je vedle sebe;
  rozdíl smí být nejvýš zalomení řádku nebo šířka sloupce, jiný rozdíl vypiš jménem. Známé rozdíly textu: vzor jmenuje autora
  a vztah předků k němu, ukázka šablony má na těch místech obecné tvary (strany 58, 61, 88, 112 a 121: věty o vztahu, řádek cesty,
  záhlaví rodinného listu, zvýraznění ve stromku), a na straně 74 má popisek znaku župy navíc rok.
- **Prvky řádu podoby knihy** (znalosti `kniha-rodu.md`, oddíl „Podoba strany – jeden řád prvků“):

  | Značka v rukopisu | Prvek (funkce šablony) | Kdy použít |
  |---|---|---|
  | `# Název`, `*podtitul*`, hlavička | `nadpis_kapitoly`, `podtitul`, `zahlavi`; `iniciala` u prvního odstavce (`**slova**` kapitálkami) | každá kapitola; barva rodu z `BARVY_RODU` |
  | `::: cast Název` (`poradi:`, `leta:`, `rod:`, `mapa:`, `popisek:`, `znak:`, `fakt: Heslo \| text` nejvýš 3×) | `titul`, `titulni_mapa`, `znaky_casti`, `fakta` | strana začátku části: mapa státu, znaky a tři údaje o době |
  | `::: cesta` (jméno na řádek, `⚭ Jméno`; nepovinně `nadpis: Cesta k Janovi`) | `cesta` | pod nadpisem kapitoly rodu, od předka k osobě č. 1; bez `nadpis:` se vytiskne „Cesta k autorovi knihy:“ jako v ukázce |
  | `::: znak soubor \| popisek s roky` hned pod hlavičkou | `nadpis_se_znakem` | znak obce nebo župy vedle nadpisu; jen znak z evidence |
  | `::: glosa Heslo` (`znak:` řádky) · `::: vypravi` (`kdo:`) | `glosa`, `vypravi` | na postranním sloupci strany |
  | `::: citat` (`orig:`, `cs:`, `pramen:`) | `citat` | jediná podoba citace z listiny |
  | `::: ramecek Nadpis` / `::: ramecek-okraj Nadpis` (`a \| b` = řádek tabulky) | `ramecek` | tabulka nebo přehled, v hlavním sloupci nebo na okraji |
  | `::: rodinny-list` (`vpravo:`, `muz:`, `zena:` = `jméno \| údaj \| údaj`, `snatek:`) | `rodinny_list` | karta manželů; počítá se jako rámeček |
  | `::: osa` (`pozn:`, `1848 \| text`, `rodina 1850 \| text`) | `osa` | seznam let; události rodiny kurzívou |
  | `::: letopis` (první řádek `hlava: Rok \| V obci \| V rodině`, dál `1790 \| text obce ~~ pramen \| text rodiny ~~ pramen`; nepovinně `{sirka=170mm}`) | `letopis` | co se dělo ve vsi nebo ve světě a v rodině vedle sebe; prázdná část = nic, obě svislice zůstávají |
  | `::: fotky` (řádky `![popisek](cesta)`, řady dělí `--`, nepovinně `strop: 80mm` a `{sirka=170mm}`) | `fotky_rada` | řady fotografií stejné výšky zarovnané do šířky |
  | `![popisek](cesta){strana=zbytek}` · `{strana=nalezato}` | `obraz_zbytek`, `obraz_nalezato` | obraz přes zbytek strany (s `vyrez=50` oříznutý) · ležatá mapa otočená o čtvrt kruhu i s popiskem |
  | `::: strom-okraj` (`? jméno \| pozn.` = nejistý předek) · `::: strom` (`\|\|` mezi osobami, `⚭ 1879`) | `strom` | stromek větve na okraji nebo v textu |
  | `::: mapa soubor` (`bod: x y číslo`, `znak:`, `popisek:` s `{{1}}`) | `mapa` | mapa nebo skica s očíslovanými špendlíky |
  | `::: tabulka` (`sirky: 44% 1fr auto`, záhlaví, řádky) · `::: legenda` · `::: barvy` · `::: galerie` · `::: dvojice` · `::: poznamka` | `tabulka`, `legenda`, `barvy`, `galerie` … | úvodní strany (značky, barvy rodů, znaky, míry) a dvojice fotografií |
  | `::: vineta` nebo `::: vineta soubor-znaku` | `vineta` | jednou na konci kapitoly |

  Jména rodů (`rod-1` … `rod-8`, `doba` pro úvod části a stránky o době, `neutral`) a jejich barvy uživatel přepíše na jednom místě, ve slovníku `BARVY_RODU` v `sablona.typ`.
- **`kontrola_znaku.py`** (`python3 sazba/kontrola_znaku.py <evidence.json> <rukopis.md>`, rc 1 = chyba) projde značky
  `::: znak` a řádky `znak:` v blocích `cast`, `mapa` a `glosa` proti evidenci znaků (vzor `sazba/znaky-vzor.json`: soubor,
  platnost od–do, území, původ, licence, `nepouzivat_proto`): znak mimo evidenci, zakázaný znak, rok v popisku mimo platnost,
  znak mimo období kapitoly nebo části, znak platný jen část období bez let v popisku, dva znaky téhož místa. Období bere z řádku
  `obdobi:` kapitoly, jinak z řádku `leta:` části; přehledovou galerii znaků nekontroluje. **U kapitoly bez období a mimo část
  neproběhnou pravidla o období** – proto každé kapitole se znakem `obdobi:` dej.
- **Zákazy řádu:** nový druh prvku jen pro nový druh obsahu (druhá podoba citace nebo rámečku čte čtenář jako jiný význam);
  žádný podbarvený rámeček se silnější linkou zleva, žádné podbarvení, stíny ani zaoblené rohy; rámeček jen jeden druh a na straně
  nejvýš jeden (rodinný list se počítá); předěl uvnitř kapitoly je prázdný řádek, jediná ozdoba je koncová viněta.
- **V šabloně zatím není:** automatický tok dlouhé kapitoly přes strany – rozdělení na strany (`---`) dělá pisatel nebo řídící
  podle měření (přetečení hlásí `mereni.py`); rejstřík; obraz přes dvoustranu a na spad; export pro tiskárnu (PDF/X, CMYK). Prvky ukázky podoby (stromek,
  znaky na straně části, galerie znaků, strana „Jak knihu číst“, zapuštěná iniciála, záhlaví s rodem na každé straně) šablona
  od 1. 12. 2026 sází.

## Hotovo je, když
Každé tvrzení kapitoly je buď v datech, nebo v kartě doby, nebo v poznámce jako otázka; všechny zajímavosti kapitoly jsou
vpravené nebo vypsané jako vynechané s důvodem; každý voják má vyplněnou devítibodovou osnovu nebo chybějící body
vyřešené podle zvolené varianty (věta a příloha, nebo rámeček); každé povolání má původní tvar, překlad a výklad z karty; vztahy a jména prošly kontrolou proti číslům osob;
sazba skončila řádkem „Nic nepřetéká“; `sazba/kontrola_znaku.py` nad rukopisem skončila rc 0; znaky, mapy a fakta doby na stranách prošly věcnou kontrolou; uživatel před tiskem odpověděl
na otázku o soukromí.

## Časté chyby
| Chyba | Případ | Obrana |
|---|---|---|
| Vztah z hlavy | prababička v ukázce jako „babička“ | vztah jen z čísla osoby; kritik kontroluje každé „babička/pra-“ |
| Model „líčí“ | „ať už k tomu vedla láska“, „s těžkým srdcem“ | pravidlo bez citů, které doklad nenese; kritik je škrtá |
| Inventář vynechá vojáka | dva muži chyběli: neznámé slovo „kanonýr“, zajetí bez slova „voják“ | inventář znovu před každým psaním, výraz rozšiřovat |
| Znak nebo mapa podle větve, ne podle území | u vsi, která v letech 1938–1945 patřila Maďarsku, stál znak Slovenského státu; znak župy vzniklé 1882 bez roku na straně o letech 1848–1914 | dvě otázky: kdy platil a kde (karta obce); popisek s roky; věcná kontrola každé strany |
| Náhled laděný na tónovaném pozadí | na nažloutlé straně vypadaly mapy s krémovým podkladem a světle šedé hranice dobře, na bílé jako nalepený obdélník s čarami o kontrastu 2,2 : 1 | náhled jen na bílém; mapa bez podkladu a rámečku; čáry a drobné písmo podle mezí pro tisk (`znalosti/kniha-rodu.md`, oddíl Tisk) |
| Obrázek nečitelný v tisku | z 267 obrázků 91 pod 2 000 px pro šířku 170 mm | kontrola rozlišení před sazbou; fotka dokladu mobilem se skenuje znovu |
| Velikost písma tvrzená ze zdroje | tiskový export prohlížeče zmenšil celý dokument na 66 % a „písmo zvětšeno“ zaznělo třikrát | měřit hotové PDF (`mereni.py`) |
| Jazyková úprava změní fakt | z „rejstříku narozených“ se stal „křestní zápis“, z nájmu v cizím domě „u sedláka“ | po úpravě porovnat verze po větách a každé změněné jméno, číslo a pramen ověřit ve zdroji |
| Prázdné půlstrany nebo přetečení | široký obrázek, který se nevešel, nechal půl strany prázdnou | rozvrhnout stranu v rukopisu (`---`, menší `vyska=`) a změřit `mereni.py` |
| Text krácený potichu, aby se vešel na stranu | ze stránky letopisu vypadlo 38 z 62 řádků, jinde výhrady k jistotě (6. 12. 2026) | škrty vypsat uživateli; zajímavost a výhradu k jistotě neškrtat, raději další strana |
| Převod rukopisu nikdy neskončil | obrázek s mezerou v názvu souboru (šablona do verze 1.4.0) | od 1.5.0 skončí chybou s číslem řádku; soubor přejmenuj bez mezer |
| Chyba šablony opravená jen u sebe | zdvojené uvozovky ve vzpomínce jsme ve vlastní kopii opravili 6. 12. 2026, sdílená šablona je nesla dál, dokud je nenahlásil jiný uživatel | opravu šablony hned přenést do společné verze |

Sazbu nespouštěj ve složce skillu: `sestav.sh` by přepsal `ukazka.pdf` a vedle něj zapsal generované soubory – jen v kopii složky
`sazba/` (krok 6).

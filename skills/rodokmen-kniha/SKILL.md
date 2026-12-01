---
name: rodokmen-kniha
description: Use when se z rodokmenu píše, kontroluje nebo sází tištěná kniha rodu – třídění zajímavostí, psaní kapitoly, kapitola o vojácích, povolání s výkladem, zadání pro pisatele a kritika, sazba v Typstu podle přiložené šablony a měření hotového PDF. Pracuje nad daty projektu založeného pluginem rodokmen (sarsonj/rodokmen-skill), ale pravidla psaní a šablona fungují i samostatně. NEPOUŽÍVEJ na hledání v matrikách a zápis nálezů (plugin rodokmen, skill rodokmen-jistota) ani na přepis rozhovorů (rodokmen-rozhovory).
---

# Kniha rodu – psaní, kontrola a sazba

Kniha se skládá z dat rodokmenu, nikdy naopak: jména, data, čísla osob a jistoty se berou z dat projektu, kapitola si nic
nedomýšlí. Pravidla vznikla z korektury tří zkušebních sazeb (poslední 33 stran A4 se dvěma kapitolami) a z ukázky podoby
knihy; celá kniha podle nich zatím vytištěná není. Zkušenosti, čísla a srovnání cest sazby:
[kniha-rodu.md](https://github.com/adamkovicmarek/rodokmen-knowhow/blob/main/znalosti/genealogie/rodokmen/kniha-rodu.md).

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
- **Sazba:** Typst 0.15 nebo novější (příkazová řádka), Python 3.9+, `pdftotext` (balík poppler) a písmo Libertinus Serif
  (Typst ho má vestavěné). Doporučený cizí skill pro jazyk Typstu:
  [lucifer1004/claude-skill-typst](https://github.com/lucifer1004/claude-skill-typst) – jen odkaz, s tímto skillem ho nepřibalujeme.
- Kontrola, že sazba na tvém stroji běží: `bash <SKILL_DIR>/scripts/selftest.sh` (poslední řádek `SELFTEST PROŠEL (5 kontrol)`;
  bez Typstu nebo `pdftotext` sazbu přeskočí a vypíše méně kontrol).

## 🔒 Vyhrazené informace — povinný krok
Kniha rodu obvykle nese žijící osoby, příčiny smrti a další citlivé údaje. Před psaním se zeptej uživatele, co z toho do knihy
smí (žijící osoby a jejich údaje, příčiny smrti, nemanželský původ, údaje z úředních spisů), a otázku zopakuj se seznamem
žijících osob a citlivých údajů v knize před tiskem. Kapitolu se žijícími osobami neposílej do cizí služby (jiný model, překladač,
online kontrola pravopisu) bez jeho souhlasu. Nic z knihy – kapitola, PDF, ukázka strany – neodchází ven bez otázky; o tom,
komu kniha půjde, rozhoduje uživatel.

## Postup v sedmi krocích
1. **Dohoda s uživatelem:** rozsah (jedna kniha pro všechny čtenáře, nebo víc), řazení (po epochách, uvnitř po místech; čistě
   po rodech by se kontext doby psal opakovaně), formát (A4), počet kusů a vazba, soukromí podle oddílu výš. Zapiš to.
2. **Podklady kapitoly:** osoby kapitoly, jejich zápisy s celým přepisem, zajímavosti, vojáci, povolání, domy, obrázky a karty doby.
   Podklad dej dohromady skriptem nad daty projektu (u nás to dělá skript, který vypíše balíček kapitoly), ne ručním výběrem –
   ruční výběr vynechává.
3. **Třídění zajímavostí** do čtyř míst (oddíl níže); každá zajímavost má místo, žádná nechybí.
4. **Psaní kapitoly:** pisatel dostane podklady, seznam zajímavostí, pravidla stylu a češtiny a vrátí rukopis v Markdownu
   se značkami (zadání v [reference/zadani-pisatele-kapitoly.md](reference/zadani-pisatele-kapitoly.md)).
5. **Kontrola kritikem** s čerstvým kontextem proti datům a kartám: každé tvrzení, každá zajímavost, osnova vojáka, povolání,
   vztahy a jména; po opravě druhé kolo.
6. **Sazba:** složku `<SKILL_DIR>/sazba/` zkopíruj do projektu knihy, v kopii nahraď `ukazka.md` vlastní kapitolou a tam spusť
   `bash sestav.sh`. Ve složce skillu se sazba nikdy nespouští – `sestav.sh` má natvrdo `ukazka.md` → `ukazka.pdf` a zapisuje vedle
   sebe `ukazka-kapitola.typ`, `ukazka.pdf` a dva soubory JSON, takže by přepsal ukázku v instalaci skillu.
   ```bash
   mkdir -p <projekt knihy>/sazba
   cp -R <SKILL_DIR>/sazba/. <projekt knihy>/sazba/
   cp <rukopis kapitoly>.md <projekt knihy>/sazba/ukazka.md
   bash <projekt knihy>/sazba/sestav.sh
   ```
7. **Měření hotového PDF a příprava tisku:** poslední řádek sazby „Nic nepřetéká; písmo hlavního textu 11 b.“, jinak oprava.
   Pak věcná kontrola stran (znaky, mapy a fakta doby – oddíl Časté chyby), korektura autora a před tiskem otázka na soukromí.
   Export pro tiskárnu (PDF/X, CMYK, spadávka, hřbet) jsme nezkoušeli.

## Co je zajímavost
Zajímavost je **doložený nebo pravděpodobný konkrétní údaj o jedné osobě, domě nebo události, který čtenář bez zájmu o genealogii
sám převypráví**: překvapí ho (nevěsta v necelých šestnácti), ukáže život doby (výměnek s kozou, tři křížky místo podpisu),
nebo změní osud rodiny (z podruha sedlákem, odchod do Ameriky). Číslo samo o sobě (malý rozdíl věku manželů) zajímavost není. Bez zdrojového zápisu nebo listiny do knihy nejde; nejistota jde do poznámky, ne do věty.

| Místo | Co tam patří | Jak se píše |
|---|---|---|
| `příběh` – hlavní text | osud nebo životní událost (sňatek, ovdovění, smrt a příčina, stěhování, koupě domu, sirotek), vše vojenské a válečné i u sourozenců a bočních příbuzných, dům jako kotva rodu, první doklad rodu, Amerika | jako důvod, proč odstavec vzniká, ne jako rámeček „zajímavost“; nejistota v poznámce pod čarou |
| `okraj` – postranní sloupec | drobnost dokladu nebo zvyku: tři křížky místo podpisu, pravopis jména v čase, přízvisko, přečíslování domu, farář, který zapsal půl rodu; glosy k pojmům | 1–3 věty drobným písmem vedle odstavce, ke kterému patří; pramen v závorce |
| `příloha` – Co hledáme | badatelská otázka bez odpovědi (dvě kandidátky křtu, neznámé úmrtí) | v textu nejvýš jedna věta („úmrtí nemáme“), otázka a stav hledání v příloze |
| `vynechat` | bez výpovědi (malý rozdíl věku) nebo zakázané rozhodnutím rodiny | nepíše se |

**Třídění v pěti otázkách:** (1) Má zdrojový zápis nebo listinu? Ne → do knihy nejde. (2) Je to osud, událost, dům, voják,
Amerika? → `příběh`. (3) Je to drobnost dokladu, jazyka nebo čísla? → `okraj`. (4) Je to otázka bez odpovědi? → `příloha`.
(5) Nic z toho → `vynechat`. Umístění veď v jednom souboru (JSON nebo tabulka) s kapitolou a důvodem a skriptem hlídej, že žádná
zajímavost nezůstala bez místa. Pisatel musí každou položku `příběh` vpravit do vyprávění a každou `okraj` dát jako glosu;
kritik kontroluje seznam „zajímavost → odstavec nebo glosa“ a hlásí, co vypadlo. Zkouška definice na 51 zajímavostech dala
30 do hlavního textu, 14 na okraj, 3 do přílohy a 4 vynechat.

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

**Co z osnovy nemáme, text řekne jednou větou** („setninu seznam ztrát neuvádí“) a otázka jde do přílohy Co hledáme. Vzor
v ukázkovém rukopisu `sazba/ukazka.md`: o vojákovi z roku 1817 věta „Pluk, hodnost, délku služby, co jeho útvar dělal, zranění,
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

- **Jména podle zápisu:** cizí příjmení bez umělého přechýlení a bez skloňování (Catharina Figura, „s Annou Rosztás“), křestní jméno
  v podobě prvního zápisu, pravopis podle doby (Adamkovits → Adamkovics → Adamkovič), v rejstříku všechny podoby. Česká příjmení
  na -ová se skloňují („s Alžbětou Nálevkovou“).
- **Text tvrdí prostě; nejistota a pramen jdou do písmenné poznámky pod čarou** (a, b, c… od začátku v každé kapitole, 1–2 věty).
  V textu nikdy „pravděpodobně“, „(?)“ ani „ztotožnění stojí na…“. Bez citů, které doklad nenese („s těžkým srdcem“ ne,
  „podruhé ovdověla ve 28 letech“ ano).
- **Obrázek čitelný, nebo žádný:** přes 170 mm, půl strany nebo celou stranu, s popiskem, co na něm je a kde na něm najít hledané
  jméno. Postranní sloupec nese jen text – miniatury map a zápisů v něm nikdo nepřečte. Na šířku 170 mm je potřeba aspoň
  2 000 px (300 dpi). **Popisek a glosa tvrdí jen to, co je na obrázku nebo v dokladu vidět:** název úřadu na razítku není osoba,
  každé sloveso děje (vydal, podepsal, sloužil) potřebuje oporu v dokladu, cizí slovo se překládá podle slovníku, ne podle podoby.
  Dobu odvozenou z razítka, jazyka formuláře nebo ateliéru popisek říct smí, pokud nepředstírá přímý doklad.
- **Listina se vytěží celá** z přepisu (`orig`, `cs`), ne z pole se shrnutím: z trhové smlouvy jdou do textu 60 čtverečních sáhů
  za 42 zlatých, tři křížky místo podpisu, výměnek vyjmenovaný položku po položce. Dobové obraty doslova v uvozovkách.

## Kotvy v rukopisu
U každého odstavce stojí neviditelný komentář s čísly osob a klíči zápisů, ze kterých odstavec vznikl:
`<!-- osoby: 12, 13; zapisy: obec_krest_jmeno_1768, obec_snatek_jmeno_1792 -->`. Převod do Typstu ho nesází. Když se po vytištění
změní data (nový zápis, oprava čtení), stačí vypsat změněné osoby a zápisy a vyhledat je v kotvách – výsledek je seznam odstavců
k přepsání pro další vydání. Data pro jedno vydání zmraz (značka verze v gitu) a do vytištění je neměň.

## Sazba
Šablona a skripty jsou ve složce [sazba/](sazba/); spouští se jen v kopii (krok 6).
- **Rozvržení strany (`sablona.typ`):** A4 oboustranně; hlavní sloupec 120 mm, 11 b., do bloku, dělení slov česky; postranní
  sloupec 42 mm na vnější straně pro glosy a popisky (8,5 b.); široké obrázky a mapy 170 mm nebo celá strana, vysoký obrázek
  s popiskem nejvýš 205 mm; obrázky plovoucí (`figure` s `placement: auto`), aby nevznikaly prázdné půlstrany; poznámky pod čarou
  písmeny od začátku v každé kapitole; kapitola začíná na nové straně.
- **`md_na_typst.py`** převede rukopis na Typst. Značky: `# Název` kapitola, `## Oddíl`, řádek `*…*` pod názvem = podtitul,
  `[^a]` a `[^a]: text` poznámka, `::: glosa` … `:::` glosa k předchozímu odstavci, `![popisek](cesta){sirka=170mm}` obrázek
  (cesta od složky sazby), `<!-- … -->` kotva, oddíl `## Pro řídící session` a vše za ním se nesází. Text vkládá jako řetězce,
  za jednopísmenné předložky dává nezlomitelnou mezeru; chyba rukopisu (poznámka bez definice, neuzavřená glosa) převod zastaví.
- **`mereni.py`** změří hotové PDF přes `pdftotext -bbox`: velikost písma hlavního textu, nic mimo sazební obrazec, glosy a obrázky
  na místě. Velikost a šířku tvrď jen z hotového PDF, ne ze zdrojového souboru. U Libertinus Serif je výška slova 1,14 × velikost
  písma; pro jiné písmo poměr změř znovu a přepiš `POMER_VYSKA`.
- **`sestav.sh`** udělá vše jedním příkazem: převod, překlad PDF, polohy glos a obrázků, měření. Typst mimo `PATH`:
  `TYPST=/cesta/k/typst bash sestav.sh`.
- **Šablona je starší než ukázka podoby knihy.** Nese rozvržení třetí zkušební sazby, ne celý řád prvků (jeden druh rámečku, jedna
  podoba citace, koncová viněta, barva podle rodu), který jsme vyladili na patnáctistránkové ukázce:
  [ukazka-podoby](https://github.com/adamkovicmarek/rodokmen-knowhow/tree/main/znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby).
  Převod toho řádu do Typstu je další krok; co v řádu není (podbarvené rámečky, stíny, ozdobné citace), do knihy nepřidávej.

## Hotovo je, když
Každé tvrzení kapitoly je buď v datech, nebo v kartě doby, nebo v poznámce jako otázka; všechny zajímavosti kapitoly jsou
vpravené nebo vypsané jako vynechané s důvodem; každý voják má vyplněnou devítibodovou osnovu nebo u chybějících bodů větu
a otázku do přílohy; každé povolání má původní tvar, překlad a výklad z karty; vztahy a jména prošly kontrolou proti číslům osob;
sazba skončila řádkem „Nic nepřetéká“; znaky, mapy a fakta doby na stranách prošly věcnou kontrolou; uživatel před tiskem odpověděl
na otázku o soukromí.

## Časté chyby
| Chyba | Případ | Obrana |
|---|---|---|
| Vztah z hlavy | prababička v ukázce jako „babička“ | vztah jen z čísla osoby; kritik kontroluje každé „babička/pra-“ |
| Model „líčí“ | „ať už k tomu vedla láska“, „s těžkým srdcem“ | pravidlo bez citů, které doklad nenese; kritik je škrtá |
| Inventář vynechá vojáka | dva muži chyběli: neznámé slovo „kanonýr“, zajetí bez slova „voják“ | inventář znovu před každým psaním, výraz rozšiřovat |
| Znak nebo mapa podle větve, ne podle území | u vsi, která v letech 1938–1945 patřila Maďarsku, stál znak Slovenského státu; znak župy vzniklé 1882 bez roku na straně o letech 1848–1914 | dvě otázky: kdy platil a kde (karta obce); popisek s roky; věcná kontrola každé strany |
| Obrázek nečitelný v tisku | z 267 obrázků 91 pod 2 000 px pro šířku 170 mm | kontrola rozlišení před sazbou; fotka dokladu mobilem se skenuje znovu |
| Velikost písma tvrzená ze zdroje | tiskový export prohlížeče zmenšil celý dokument na 66 % a „písmo zvětšeno“ zaznělo třikrát | měřit hotové PDF (`mereni.py`) |
| Jazyková úprava změní fakt | z „rejstříku narozených“ se stal „křestní zápis“, z nájmu v cizím domě „u sedláka“ | po úpravě porovnat verze po větách a každé změněné jméno, číslo a pramen ověřit ve zdroji |
| Prázdné půlstrany | široký obrázek, který se nevešel, nechal půl strany prázdnou | plovoucí obrázky (`placement: auto`) |

Sazbu nespouštěj ve složce skillu: `sestav.sh` by přepsal `ukazka.pdf` a vedle něj zapsal generované soubory – jen v kopii složky
`sazba/` (krok 6).

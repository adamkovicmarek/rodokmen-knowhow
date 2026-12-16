---
tema: Rodokmen s Claude Code – rozhovory s rodinou, přepis s mluvčími a fakta do stromu
autor: Marek
vytvoreno: 2026-11-23
aktualizovano: 2026-12-16
platnost_do: 2027-05        # Plaud, modely Whisper a pyannote se rychle mění; postup kontroly a pasti vydrží déle
jistota: vyzkouseno         # sedm nahrávek jedné návštěvy, jeden zlatý vzorek; čísla jsou z toho, ne obecná
tagy: [genealogie, rodokmen, nahravky, prepis, plaud, whisper, pyannote, mluvci, otisk-hlasu, oponentura]
---

# Rozhovory s rodinou: nahrávka → přepis s mluvčími → fakta do stromu

## TL;DR

Vyprávění 20. století v archivu není, takže jsme při návštěvě u rodičů nahráli rozhovory nad fotkami a listinami (sedm nahrávek,
dohromady přes 2 300 replik) a udělali z nich přepis se skutečnými jmény mluvčích a pak fakta do stromu.
**Text přepisu dělá Plaud** (diktafon s přepisem v aplikaci) – v hovorové češtině dával smysl častěji než všechny tři slepě hodnocené
lokální varianty Whisperu; zbylé dvě zkoušené byly zjevně horší i bez hodnocení. **Mluvčí určuje Claude podle otisku hlasu** (pyannote), protože Plaud slévá podobné ženské hlasy.
Člověk kontroluje na jedné stránce v prohlížeči jen rizikové repliky, slepý vzorek a sporná jména. **Fakta do stromu jen
z doslovného přepisu, po poslechu a s oponenturou** – i po 66 potvrzeních poslechem našel kritik 5 vážných výhrad.
**Verdikt:** vyplatí se; nejvíc času podle odhadu (neměřeno) ušetří úzká stránka kontroly, nejvíc chyb chytí poslech a kritik. Čísla níž jsou z jedné
návštěvy a jednoho zlatého vzorku – ber je jako řád, ne jako zákon.

## K čemu je

Dostat z rozhovoru s rodinou údaje, které v matrikách nejsou (kde kdo pracoval a bydlel, jak se poznali, kdo je na fotce), tak,
aby u každého šlo dohledat: kdo to řekl, v které replice, jak jistě, a jestli to nebyl jen dohad nebo otázka tazatele.

## 1. Plaud × lokální Whisper: co který umí lépe

**Co jsme měřili:** jedna nahrávka (asi 20 minut, 4 mluvčí). Plaud (export s mluvčími ručně opravenými) proti Whisperu large-v3
na Macu (knihovna mlx) a dalším lokálním variantám. Rozdíly mezi přepisy posoudil **slepě** hodnotitel (Opus), který nevěděl, která
varianta je čí, a **nahrávku neslyšel** – soudí tedy podle smyslu věty, ne podle zvuku. Jeden hodnotitel, jeden průchod.
**Věrnost zvuku jsme neměřili:** plynulá, ale nevyslovená věta se hodnotiteli může jevit jako lepší.

| Varianta proti Plaudu | Plaud lepší | Varianta lepší | Poznámka |
|---|---|---|---|
| Whisper large-v3 (mlx, výchozí nastavení) | 129 | 42 | dále 152× stejně, 169× bez poslechu nerozhodnutelné; vymyslel počítání „3, 4, 5 … 53“, čtyři úseky vrátil jen jako „…“ |
| large-v3 + prohledávání 5 variant věty + filtr ticha + slovníček jmen (faster-whisper) | 99 | 37 | nejvíc správně napsaných domácích jmen (24 výskytů proti 16 u výchozího), ale filtr ticha vyhodil celé pasáže |
| large-v3 doladěný na češtinu (komunitní model) | 188 | 22 | smyčky „může být, může být…“ |
| Parakeet v3 (NVIDIA) | – | – | nehodnoceno, zjevně horší, třetina slov chybí |
| Whisper po kusech řeči + slovníček | – | – | nehodnoceno, vymyšlené „titulky“ („Titulky vytvořil …“, adresa webu) a smyčka „ne, ne, ne“ |

Přepisy Plaudu a výchozího Whisperu se shodovaly v 71 % slov Plaudu. Chyby Whisperu: 104 zkomolených slov, 7 vynechávek, 2 vymyšlené
pasáže; chyby Plaudu: 25 zkomolených slov, 8 vynechávek, 1 vymyšlená věta.

| | Plaud | Lokální Whisper |
|---|---|---|
| text hovorové češtiny | **lepší** ve všech srovnáních výš | víc zkomolenin a vymyšlených pasáží |
| mluvčí | **slévá podobné ženské hlasy** (u nás dvě ženy z rodiny; podobnost otisků hlasu 0,66, u dvou mužů rodiny 0,36) | Whisper mluvčí neurčuje vůbec – my na to používáme otisk hlasu (oddíl 2) |
| soukromí | nahrávka jde do cloudu výrobce | běží celý na počítači |
| k čemu ho tedy máme | hlavní text přepisu | **nezávislý druhý přepis** krátkých úseků při kontrole jmen (bez promptu a slovníčku) a záloha bez Plaudu |

Plaud jsme ovládali přes jeho MCP server: přepis s časy v milisekundách a odkaz na audio. **Odkaz na audio platí 5 minut** – stahuj hned.

## 2. Kdo mluví: otisk hlasu

- **Model:** pyannote, model community-1. Z každé repliky (nejvýš 20 s) se spočítá otisk hlasu; replika pod 0,8 s otisk nemá a zdědí
  souseda téhož mluvčího Plaudu s příznakem rizika. Prostředí s pyannote držíme odděleně od přepisu (potřebuje jinou verzi knihovny torch).
- **Vzory z téže nahrávky:** člověk na stránce pojmenuje krátké ukázky hlasů (nejdelší čisté repliky); každá replika dostane nejbližší vzor.
- **Hlasová banka napříč nahrávkami:** do banky jdou jen repliky **potvrzené člověkem**, aspoň 3 s, bez příznaku „dvě osoby“ – nikdy
  vlastní jistý odhad stroje (chyba by se sama potvrzovala). Banka zatím jen radí; přiřazovat podle ní smí až po třech nahrávkách,
  kde nevyjde hůř než vzory (deník kvality má na to dva sloupce).
- **Kde hlas chybuje:** krátké repliky 1–2 s („No“, „Co?“, číslo) a repliky, ve kterých Plaud slil dva mluvčí. Dětský hlas bez vlastního
  vzoru vyjde nejblíž ženě – děti je potřeba ohlásit jmenovitě a dát jim vzor.

**Přesnost (jedna nahrávka, 244 replik s otiskem):**

| Co | Výsledek |
|---|---|
| otisk hlasu souhlasí s ručně opraveným označením Plaudu | 211 z 244 (86 %); start jen ze 2 nejdelších replik na osobu 85 % |
| 33 neshod si autor poslechl naslepo (bez obou návrhů) | rozhodl 24: **pravdu měl hlas 18×, ruční označení 4×, ani jeden 2×**; 9 nechal bez odpovědi nebo „víc lidí“. 9 z 18 oprav byla řeč jedné ženy označená jako řeč druhé – slití podobných hlasů přežilo i ruční opravu |
| odhad přesnosti | hlas (211 + 18) / 244 = **94 %**, ručně opravený Plaud (211 + 4) / 244 = **88 %** – za předpokladu, že shodné repliky jsou správně (neověřeno, nikdo je neposlouchal) |
| kontrola mluvnickým rodem („byla“ × „byl“) | levná, chytí málo: ve 20 minutách 24 replik s rodem; ručně opravený Plaud nesedí u 2 z 24, automatické přiřazení u 6 z 28 |

## 3. Jak kontrolujeme: jedna stránka v prohlížeči

Po třech nahrávkách zpracovaných ručně (asi 250 odpovědí člověka na stránkách) jsme přešli na postup **„skoro sám“**:

1. **Kdo mluví** – jedna otázka; děti jmenovitě. Bez odpovědi se nic nezužuje.
2. **Ukázky hlasů zúžené:** 1 na každého mluvčího Plaudu se 3 a více replikami (chytí nového člověka i slitý hlas) + 2 na každou ohlášenou
   osobu, vybrané z míst, kde banka váhá mezi ní a sousedem. Na zlatém vzorku 11 ukázek.
3. **Přiřazení** jen mezi ohlášenými osobami + „neznámý hlas“ (práh podobnosti 0,25).
4. **Soukromé pasáže pryč:** napomínání dětí a jiné pasáže bez přínosu se nahradí značkou `[vynecháno]` ve všech souborech přepisu;
   nahrávka, která nic nepřináší, se maže.
5. **Jména** (oddíl 4).
6. **Jedna stránka:** neznámé hlasy, nejvýš 10 nejrizikovějších replik, **slepý vzorek 6 replik bez návrhu mluvčího** losovaný ze všech
   ostatních, a sporná jména s výřezem zvuku. Člověk vloží výsledek jedním blokem do chatu. Stránka ukázek nese název nahrávky (dvě stránky
   po 17 ukázkách ze dvou nahrávek nešly od sebe rozlišit); výsledek jiné nahrávky nástroj odmítne u obou stránek; titulek stránky
   kontroly zatím nese jen otisk (otevřený nález).
7. **Deník kvality:** řádek na nahrávku – délka, repliky, neznámý hlas, chyby ve slepém vzorku, kolik rizikových replik člověk potvrdil
   a změnil, kolik oprav jmen bylo navrženo, prošlo kritikem, schváleno, vráceno a použito automaticky.

**Proč ukázky jen zúžit, ne vynechat** (zlatý vzorek 236 replik, banka bez otisků téže nahrávky):

| Varianta | Správně |
|---|---|
| vzory z téže nahrávky od člověka (ruční postup) | 223 (94,5 %) |
| banka, všech 6 osob rodiny | 200 (84,7 %) |
| banka, jen 4 osoby, které mluví | 206 (87,3 %) |
| + „samoučení“ (nejjistější repliky stroje jako nové vzory) | 210 (89,0 %) |

Kritik čísla zopakoval a **samoučení vyvrátil:** vzory ze samoučení dostanou jen osoby s jistými replikami; jedna z mluvčích žádnou neměla
a po druhém přiřazení měla správně **0 ze svých 20 replik** – zisk 206 → 210 byl artefakt. Neohlášený člověk se bez ukázek tiše přiřadí
někomu z rodiny. **Celková přesnost skryje, že metoda úplně vyřadí málo zastoupenou osobu – vždy vypiš přesnost po osobách.**

**Zúžený postup na zlatém vzorku:** 221 z 236 (93,6 %), nejslabší osoba 85 % (brána: celkem nejvýš 3 body pod ručním postupem
a žádná osoba pod 80 %). V ostrém nastavení 18 chyb, stránka z nich chytí 10, **8 zůstane tiše**. Číslo je vyladěné na téže jediné
zlaté nahrávce, je to horní mez. Zlatý vzorek není nezávislý (211 replik, kde se hlas shodl s ručním označením, nikdo neposlouchal).

**Slepý vzorek v provozu:** tři nahrávky postupem „skoro sám“, **2 chyby z 16 replik**, horní mez chybovosti 34,4 % (95 %). O dalším
zmenšení stránky rozhodneme až od 30 replik ve vzorku bez chyby (horní mez pak asi 9,5 %). Odhad práce člověka: 20–30 odpovědí na
nahrávku místo 60–80 (odhad z návrhu, neměřeno).

## 4. Jména: slovníček zkomolenin, který se zlepšuje v čase

Přepis komolí jména rodiny a obcí (vymyšlený příklad: „Novákovi“ místo Nováčkovi, „pan Bárta“ místo Bartoš). Text přepisu nikdo
nepřepisuje celý – opravují se jednotlivé výskyty:

1. **Dva slovníčky u projektu (mimo sdílené repo):** jména pro model generovaná z wiki osob (žijící příbuzní s přezdívkami, předci
   do 4. generace, obce, které v rozhovorech padají; strop 4 000 znaků) a **doložené zkomoleniny** – řádek „X“ → **Y** (nástroj,
   nahrávka, kdo potvrdil). Nová zkomolenina do slovníčku **jen po schválení člověkem**.
2. **Model navrhne opravy** jako seznam náhrad (původní tvar, nový tvar, replika), ne jako nový text.
3. **Nezávislý druhý přepis:** Whisper **bez promptu a bez slovníčku** přepíše úsek ± 10 s kolem každého návrhu. Neshoda = nepotvrzeno,
   ne vyvráceno.
4. **Kritik** posoudí každý návrh: je původní slovo běžné slovo? je nové jméno jiná osoba nebo obec? dává věta smysl s opravou i bez?
   slyšel totéž Whisper?
5. **Automaticky** se oprava použije, jen když platí vše: nové jméno je položka slovníčku (ne běžné slovo – příjmení jako Kovář, Sedlák,
   Mlynář nebo obec, která je zároveň běžné slovo, nikdy automaticky), původní slovo není běžné slovo ani jiné skutečné jméno, kritik ji ponechal, a Whisper
   nové jméno slyšel, nebo je dvojice doložená ve slovníčku zkomolenin. Všechno ostatní jde na stránku ke schválení.

Výsledek prvních šesti nahrávek: navrženo 87 oprav jmen, kritikem prošlo 78, člověk schválil 71 a nevrátil žádnou; automaticky se
použilo 7 (jen ve třech nahrávkách postupu „skoro sám“). U jedné nahrávky označil kritik 2 z 35 návrhů za zásadní chyby (špatné
jméno nebo tvar, který by šel do přepisu).

## 5. Pasti

| Past | Co se stalo | Obrana |
|---|---|---|
| **Slovo v promptu Whisperu, které v nahrávce nepadlo** | do slovníčku v promptu jsme dali slovo „výhybkář“ ze zkušební ukázky; Whisper ho do přepisu dosadil („jako výhybka“) | do promptu jen jména doložená z podkladů k té nahrávce; každé slovo dohledatelné ke zdroji |
| **Celková přesnost skryje vyřazenou osobu** | samoučení zvedlo součet z 206 na 210, ale jedna osoba měla 0 z 20 | u přiřazování do tříd vždy přesnost po osobách, ne jen součet |
| **Mluvčí podle obsahu věty** | věta, kterou podle obsahu mohla říct jen jedna z žen, přisouzená jí; otisk hlasu ji správně dal druhé | vzory potvrzuje poslech, obsah klame |
| **Dítě bez vzoru** | dětský hlas bez vlastního vzoru vyšel nejblíž ženě | děti ohlásit jmenovitě, dát jim ukázku |
| **Neohlášený člověk** | bez osoby v bance se jeho repliky tiše rozdělí mezi rodinu (u jedné osoby 17 z 18) | otázka „kdo mluví“, práh neznámého hlasu, kolo ukázek pro nepojmenovaného mluvčího Plaudu |
| **Whisper vymýšlí** | počítání do 53, „titulky“ a adresy webů při přepisu po kouscích; filtr ticha vyhodil celé pasáže | Whisper jen jako druhý přepis krátkých úseků, ne jako hlavní text |
| **Odkaz na audio vyprší** | odkaz z Plaudu platí 5 minut | stáhnout hned v témže kroku |
| **Soukromé pasáže** | napomínání dětí, hovor mimo rodinu | z přepisu vynechat (`[vynecháno]`), nahrávku bez přínosu smazat; otisky hlasu jsou biometrický údaj – my je vedeme jen pro vlastní rodinu a právní posouzení jsme nedělali |
| **Dvě stránky kontroly vedle sebe** | dvě stránky po 17 ukázkách ze dvou nahrávek nešly od sebe rozlišit | název nahrávky na stránce ukázek, nástroj výsledek jiné nahrávky odmítne u obou stránek; titulek stránky kontroly zatím jen otisk |

## 6. Z přepisu fakta do stromu

Podrobný postup je ve skillu [`rodokmen-jistota`](../../../skills/rodokmen-jistota/), návod
[`reference/fakta-z-nahravek.md`](../../../skills/rodokmen-jistota/reference/fakta-z-nahravek.md). Jádro:

1. **Seznam všech nahrávek a zdroj přepisu u každé** – jedna nahrávka nám v prvním sběru chyběla celá a nesla hlavní nový příběh.
2. **Kandidát na fakt** nese nahrávku, čísla replik, mluvčího a **druh zdroje:** čteno (mluvčí předčítá papír), vyprávění, z doslechu,
   dohad („asi“, „myslím“), tazatel z paměti, tazatel z dat (to není nový zdroj – vynechat). Na začátku tabulka, koho který mluvčí
   myslí slovy babička, děda – u matky tazatele je „babička“ jiná osoba než u otce.
3. **Citovaná replika musí nést celé tvrzení** a musí patřit skutečnému mluvčímu: otázka tazatele s přitakáním není výpověď rodiče.
4. **Poslech člověkem** na stránce s přehrávačem úseku. **Poslech potvrzuje, že věta zazněla – ne vývod z ní.** Stav jistoty,
   mluvčího a vývod kontroluje kritik.
5. **Zápis:** stav „od rodiny“ jen pro to, co mluvčí řekl; vývod z výpovědi je „odvozeno“ nebo hypotéza; dohad mluvčího
   je hypotéza s tím, čí dohad to je. Údaj rozděl na pevnou a domnělou část („podruhé vdaná“ = od rodiny, „po smrti prvního manžela“ = hypotéza). Rozpor
   paměti s dokladem: platí doklad, rozpor do poznámky osoby. Zkomolená čísla a data se nezapisují – jdou k ověření ze skenu.
6. **Kontrola úplnosti jako samostatný krok:** samostatný pomocník přečte všechny repliky a vypíše, co v kandidátech ani v datech není.
   U nás: **2 357 replik** sedmi nahrávek, **53 chybějících informací** (příběhy, kde kdo pracoval, jak se poznali), 10 míst se špatným
   výkladem (věta tazatele připsaná rodiči, míra jistoty) a 41 míst „na hraně“ k poslechu.
7. **Oponentura:** zadání oběma směry ([`jistota-a-kontrola.md`](jistota-a-kontrola.md), oddíl 3) plus kritéria: „od rodiny“ jen pro
   doslova řečené, vývod oddělený, mluvčí ověřený u každé citace, citace nese celé tvrzení.

**Výsledek první dávky:** 66 kandidátů, **66 z 66 potvrzeno poslechem**, a kritik přesto našel **5 vážných výhrad** a 4 drobné opravy
citací (žádnou zásadní): vazba manželství z parte vedená jako doložená listinou, ač ji určila rodina; „bydlela tam“ odvozené z „jezdila
tam o prázdninách“; seznámení rodičů vydané za výpověď, ač to byla domněnka tazatele; cesty do města, které žádná citace nenesla;
druhý sňatek a jeho domnělý důvod v jednom údaji. Všechno zapracováno.

### Kdo je kdo: z jedné repliky závěr nedělat (25. 11. 2026)
V rozhovoru se mluví o víc lidech najednou a téma skáče s fotkou na stole. Z jediné repliky nám vyšlo, že strýc z jedné obce je
bratr jiné babičky; všechny přepisy dohromady ukázaly jednoho člověka. Postup, který se osvědčil: prohledat všechny přepisy na
jméno, přezdívky i poznávací znaky (obec, chalupa, povolání), každý výskyt číst s okolím aspoň 15 replik, příbuzenská slova
přepočítat podle mluvčího (matčina „babička“ je moje prababička), znaky sepsat vedle sebe a porovnat s doklady, hledat i druhého
nositele téhož jména. Výsledek se stupněm: řečeno v nahrávce / odvozeno / otázka pro rodinu.

## Co neumí / na co pozor

- **Jedna návštěva, jeden zlatý vzorek.** Přenos hlasu mezi dny, místnostmi a mikrofony jsme zatím neměřili.
- **Plaud „lepší“ znamená lepší smysl věty podle jednoho hodnotitele bez poslechu**, ne věrnější zvuk.
- **Slovníček opravuje jména, ne obsah.** Údaj, který jde z přepisu do stromu, se vždy ověří poslechem výřezu.
- Kód je ve skillu [`rodokmen-rozhovory`](../../../skills/rodokmen-rozhovory/) (návod v jeho README, včetně cesty z telefonu
  bez Plaudu); hlasy a jména rodiny ve sdíleném repozitáři nejsou. Tady jsou zkušenosti a čísla.

## Otevřené otázky

- Kdy přepnout přiřazování z vzorů téže nahrávky na hlasovou banku (rozhodne deník po třech nahrávkách s bankou nehorší).
- Zda zmenšit stránku kontroly dál (až po 30 replikách slepého vzorku bez chyby).

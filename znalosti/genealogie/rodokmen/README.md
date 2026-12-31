---
tema: Rodokmen s Claude Code (Česko, Slovensko a Uhry, USA)
autor: Marek
vytvoreno: 2026-11-05
aktualizovano: 2026-12-31
platnost_do: 2027-05        # portály, ceny a modely se mění; postup a pasti čtení vydrží déle
jistota: vyzkouseno
tagy: [genealogie, rodokmen, matriky, familysearch, aron, ocr, claude-code, kniha, typst, wiki, astro, nahravky, plaud, oponentura]
---

# Rodokmen s Claude Code

## TL;DR

Za devět dní (28. 10. – 5. 11. 2026) jsme s Claude Code postavili rodokmen o 100 osobách přímé linie a 136 zápisech
z matrik, každý s výřezem snímku, přepisem a odkazem na pramen. Základem je veřejný skill
[sarsonj/rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) (začínali jsme na verzi 0.7.0, dnes 0.13.1), ke kterému jsme dopsali doplněk
pro Slovensko, bývalé Uhry, USA a FamilySearch ([`skills/rodokmen-jistota`](../../../skills/rodokmen-jistota/)), skill na psaní
a sazbu knihy rodu ([`skills/rodokmen-kniha`](../../../skills/rodokmen-kniha/)) a skill na přepis rozhovorů s rodinou se jmény
mluvčích ([`skills/rodokmen-rozhovory`](../../../skills/rodokmen-rozhovory/)).
**Verdikt: stojí to za to**, pokud rodokmen vedeš jako důkazní řetěz. Model najde zápis rychleji než člověk,
ale samotné čtení rukopisu není spolehlivé bez druhého čtení naslepo a bez kontroly druhým zápisem jinou rukou.
Nejvíc času nám ušetřily snímky matrik na FamilySearch a portál ARON s nástroji skillu. Nejvíc ho stály chyby čtení,
které tři čtenáři zopakovali shodně, a nedostupný archivní server.
Do 8. 11. 2026 strom vyrostl na 131 osob přímé linie a 182 zápisů a z rodokmenu začala vznikat tištěná kniha rodu
([`kniha-rodu.md`](kniha-rodu.md)) a karty doby; k 29. 11. 2026 jich sdílíme 58 a slovníček 63 hesel (kartu o městech 20. století jsme stáhli 23. 11. 2026 a kartu jedné obce 29. 11. 2026, obě kvůli soukromí) ([`karty-doby/`](karty-doby/)).
Do 14. 11. 2026 jsme data přestavěli na **wiki – jeden soubor Markdown na osobu, obec, dům, povolání, útvar, desetiletí
a pramen** (171 předků, 97 bočních příbuzných, 265 zápisů, 300 pramenů) a web oddělili od šablony skillu; jak je to postavené,
jak třídíme a co sbíráme, je v [`data-a-web.md`](data-a-web.md).
**Stav 25. 11. 2026: 252 osob přímé linie a 496 zápisů** (23. 11.: 204 a 378). Od 14. 11. přibyly hlavně předci o jednu až tři generace výš a tři
změny postupu, které stojí za převzetí: **„není“ platí až po druhé cestě** (pět našich „pramen není online“ se ukázalo jako omyl),
**kritik dostává zadání oběma směry** (do té doby shazoval i dobré opory, například parte uložené v rodině) a **rozhovory s rodinou
nahráváme a přepisujeme s mluvčími** ([`rozhovory-s-rodinou-nahravky.md`](rozhovory-s-rodinou-nahravky.md)).
**Stav 29. 11. 2026: 341 osob přímé linie a 678 zápisů.** Od 26. 11. přibyli předci, u jednoho rodu až do 8.–9. generace, a další tři změny
postupu: **návrhy z cizích stromů na MyHeritage jdou do fronty k ověření v matrikách** (z 5 709 řádků návrhů zatím 94 ověřeno
a 191 vyvráceno – [`myheritage-shody.md`](myheritage-shody.md)), **po každé dávce běží vedle oponentury obsahu kontrola průběhu**
jiným modelem (našla nepřevzaté výsledky pomocníků, které oponentura obsahu nevidí – [`postup.md`](postup.md), oddíl 3)
a **věta „jediný / žádný jiný“ je skrytý negativ** se stejnými pravidly jako „není“ ([`chyby-a-pouceni.md`](chyby-a-pouceni.md)).
**Stav 31. 12. 2026: 880 osob přímé linie a 2 358 zápisů.** Předci přibývali hlavně o generace dál, a jsou proto většinou jen „odvozeno“:
zápis máme, ale že jde o našeho předka, plyne z více údajů. Změny postupu od 16. 12.: **odporující si zápisy** (chybný může být
kterýkoli, jeden nesedící údaj vazbu neruší), **kontrolní dotaz před každým „není“**, **návod pro hledání v USA**
([`reference/usa.md`](../../../skills/rodokmen-jistota/reference/usa.md)), oprava návodu ke starým mapám a **psaní knihy z listů faktů**
([`kniha-rodu.md`](kniha-rodu.md)).
Podrobnosti jsou v dalších souborech tématu – [rozcestník](#rozcestník) a stav našeho stromu jsou na konci této stránky.

## K čemu je

Postavit rodokmen z primárních pramenů (matriky, sčítání, lodní seznamy, rodinné listiny) tak, aby každý údaj šel
dohledat ke snímku a aby bylo vidět, jak moc je jistý. Hodí se pro české, slovenské a uherské předky a pro vystěhovalce
do USA kolem roku 1900. Výstupem je rodinný web ze šablony skillu (vějíř předků, mapa, zápisy s výřezy) a podklad
pro knihu o rodu.

## Co neumí / na co pozor

- **Čtení rukopisu modelem není doklad.** Jeden průchod pomocníka (Sonnet) nad kurentem udělal 3 vážné chyby ve 3 zápisech (takové, které by šly do dat jako špatný údaj).
  GPT (GPT-6-Astra přes Codex CLI) se spletl na 5 z 9 výřezů kurentu a na 4 z 5 výřezů tištěných latinských formulářů.
  A **shoda tří čtení téhož výřezu není nezávislé potvrzení**: tři čtenáři shodně a chybně přečetli rodné příjmení,
  správně ho dal až jiný zápis jinou rukou. Podrobně v [`cteni-a-ocr.md`](cteni-a-ocr.md).
- **Archivní servery šetři.** ARON byl 6,5 hodiny nedostupný v době, kdy běželi čtyři naši pomocníci po pěti stahováních;
  padl i web archivu, takže příčinu neznáme. Držíme nejvýš 2 souběžná stahování, síť jen přes brzdu `slusne.py` ze skillu sarsonj.
- **FamilySearch a většina amerických a maďarských zdrojů nejdou bez prohlížeče** (403, ochrana proti robotům, JavaScript).
  Pracuje se v přihlášeném prohlížeči uživatele přes Claude in Chrome, cíleně a pomalu.
- **„Nenalezen" není „nebyl".** Rejstříky FamilySearch jsou děravé a komolí jména; zapisuj prošlý rozsah.
- **„Pramen není online“ po jednom dotazu je omyl častěji, než čekáš.** Při inventuře 23. 11. jsme našli 40 takových tvrzení, 30 z nich
  stálo na jednom nebo dvou dotazech téhož nástroje a 5 už se ukázalo nepravdivých. Platí až po dvou nezávislých cestách
  ([`postup.md`](postup.md), oddíl 2).
- **Online se nedá doložit 20. století.** Spojení mezi křtem v 19. století a dědečkem z 20. století visí na rodných
  a úmrtních listech z matričních úřadů. Ty žádej první den, americký úmrtní list má lhůtu osm měsíců.
- **Cizí stromy (MyHeritage, Geni, Find a Grave) jsou jen vodítko.** Jeden bez zdrojů nám určoval spojení generací,
  které pak zpochybnilo sčítání 1930. Z návrhů cizích stromů, které jsme už ověřili v matrikách, bylo vyvrácených dvakrát víc než
  potvrzených (191 × 94 řádků návrhů, 29. 11. 2026; řádky návrhů, ne stromy – [`myheritage-shody.md`](myheritage-shody.md)).
- **Placené služby (Ancestry, Arcanum) agent automaticky neprochází** – hrozí zablokování účtu. Podmínky MyHeritage skripty
  i přístup nástrojů s umělou inteligencí k účtu zakazují. Čtení stránek shod pomocníkem v přihlášeném prohlížeči jsme přesto zkusili
  (jen čtení, pauza 10 s mezi stránkami) a popisujeme ho jako možnou cestu se zněním podmínek – jestli ji použít, rozhoduje uživatel
  ([`myheritage-shody.md`](myheritage-shody.md)).
- **Strojové čtení kurentu (PERO OCR) nestačí.** Na 5 výřezech se známým správným čtením přečetlo u čitelného zápisu 3 z 5 polí
  a ze tří míst, kde se spletli naši čtenáři, trefilo jedno. Slouží nejvýš jako detektor; ani nejlepší ze čtyř nastavení zkoušených
  28. 11. 2026 nerozhodlo sám žádný ze 6 sporů ([`cteni-a-ocr.md`](cteni-a-ocr.md)).
- **FamilySearch umí zastavit CAPTCHA.** Za měsíc běhů poprvé 27. 11. 2026, po 20 minutách práce pomocníka; náhradní portály snímky
  našich slovenských farností nedaly ([`archivy-cesko-slovensko.md`](archivy-cesko-slovensko.md)).
- **Ani čtení naslepo silnějším modelem není hlas.** Z 61 sporných míst ve 48 zápisech kurentu platilo 55× naše původní čtení
  a jen jednou čtení naslepo; neshodu nejdřív prověří třetí čtení tvaru písmen na snímku, a kde ani to nedá jistotu, rozhoduje uživatel.
- Spotřeba: prohlížečoví agenti s obrázky jsou nejdražší část. Za jednu noc 13 agentů po 95–268 voláních.

## Jak začít

1. Nainstaluj skill [sarsonj/rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) podle jeho README a nech ho založit projekt.
2. Přidej skill [`skills/rodokmen-jistota`](../../../skills/rodokmen-jistota/) (návod v jeho README) – stavy a jistota údajů,
   čtení naslepo, kontrola stromu; navíc pokrývá Slovensko, Uhry a USA.
3. **První den** (tohle jsme udělali pozdě a stálo nás to nejvíc):
   - posbírej rodinné listiny (rodné, oddací, úmrtní listy, parte) a zažádej na matričních úřadech o **doslovné výpisy**
     zápisů nejmladších generací;
   - sepiš tabulku: farnost → svazky nebo filmy → kde v nich začínají roky;
   - založ si účet FamilySearch (zdarma) a přihlas se v prohlížeči, který ovládá Claude;
   - zaveď druhé čtení naslepo a stavy údajů hned od první dávky, ne zpětně.
4. Hledej od nejmladší známé události předka zpět (úmrtí → sňatek → křest). Sňatek a úmrtí dávají věk, rodiče a číslo domu.
5. Po každé dávce zápisů: kontrola dat skillu, kontrola návaznosti stromu, oponentura agentem s čerstvým kontextem
   (zadání oběma směry – [`jistota-a-kontrola.md`](jistota-a-kontrola.md)) a doplňkové kolo (sčítání, mapy, kniha obce, tisk,
   legie, hřbitov, vystěhovalci).
6. Chystáš-li knihu pro rodinu, začni rozhovory s rodinou a sběrem fotek hned – archiv 20. století nedá a tiskárna
   potřebuje hotové PDF týdny předem ([`kniha-rodu.md`](kniha-rodu.md)). Psaní a sazbu vede skill
   [`skills/rodokmen-kniha`](../../../skills/rodokmen-kniha/) (návod v jeho README).

## Srovnání s alternativami

| Cesta | Kdy dává smysl | Naše zkušenost |
|---|---|---|
| **sarsonj/rodokmen-skill** (Claude Code) | české matriky, rodinný web | Základ, používáme. Dobrý seznam českých portálů, nástroje na ARON a pražské přihlášky, šablona webu. Datový model jen pro předky a boční příbuzné, bez exportu GEDCOM (převod do GEDCOM 5.5.1 pro MyHeritage jsme si dopsali sami). |
| **Strom Research + aplikace Strom** (github.com/ACiDekCZ/strom-research) | strom jako aplikace s pohledy | Neinstalovali jsme; převzali jsme od nich nápady na pohledy webu a postavili je na vlastním webu (osa životů, rodina kolem osoby, časová osa života osoby). |
| **MyHeritage** (předplatné) | rychlý start, shody s cizími stromy jako seznam míst, kam se v matrice podívat | Výzkum osoby našel klíčový křest dřív než FamilySearch; u dvou slovenských farností byl ale index jen převzatý index FamilySearch bez snímků (28. 11. 2026). Jako zdroj pravdy ne: cizí stromy bez zdrojů. |
| **Ručně v rodokmenovém programu** | malý strom, jedna země | Rychlejší na zápis, pomalejší na hledání a bez kontroly čtení. |

## Otevřené otázky

- Zda PERO OCR s nastavením z 28. 11. 2026 (Handwritten + Universal Transformer, bez jazykového modelu) obstojí i na větším
  vzorku než 6 sporů; jazykový model a model Kurrent čtení zhoršily ([`cteni-a-ocr.md`](cteni-a-ocr.md)).
- Kdy archiv ve východních Čechách zveřejní snímky matrik sňatků a úmrtí do roku 1949 (ohlášeno na přelom 2026/2027).
- Sčítání 1921 v ARON (fondy okresních úřadů): otevřeno 5.–6. 11. 2026, tři domy zapsány; pro další obce jen stopy.
- Jak dopadne tisk knihy (export pro tiskárnu, lhůty) – zatím tři zkušební sazby (poslední 33 stran) a průzkum cen tisku; psaní a sazba od 19. 11. 2026 stojí.

## Kam jsme se dostali (stav 5. 11. 2026)

Doplněk 23. 11. 2026: **204 osob přímé linie a 378 zápisů**. Česká větev místy o další generaci výš (nejstarší sňatky 1739 a 1745,
křest 1752). Žádosti na úřady máme připravené (37 řádků seznamu), žádná zatím neodešla – část z nich vznikla z „není online“, které
teprve prověřujeme druhou cestou.
Doplněk 14. 11. 2026: **171 osob přímé linie, 97 bočních příbuzných, 265 zápisů ze 74 svazků**, u každého zápisu celá strana
a původ obrázku; 66 obcí a hřbitovů, 19 domů s dějinami, 77 hesel povolání a stavů, 9 vojenských útvarů, 300 pramenů;
web s 1 378 stránkami (jen lokálně). U dalších českých rodů o 1–2 generace výš (sňatky 1780–1834, křty od 1767).

Doplněk 6. 11. 2026: 148 zápisů; jistota u každého údaje u všech 100 osob přímé linie (965 údajů).
Doplněk 8. 11. 2026: **131 osob přímé linie, 69 bočních příbuzných, 182 zápisů**; česká větev místy do let 1741–1757,
slovenská o generaci výš (rodiče předků narozených 1837–1838); dva noví vojáci 1. světové války (zajatec v Tomsku, raněný dělostřelec).

| Co | Kolik |
|---|---|
| osoby v přímé linii | 100 (65 doloženo matrikou, 17 listinou, 3 evidencí hřbitova nebo sčítáním, 10 pravděpodobných, 5 dedukcí) |
| boční příbuzní (sourozenci, vystěhovalci) | 65 |
| zápisy s výřezem, přepisem a odkazem | 136 ze 39 svazků |
| místa na mapě | 34 |

- **Slovensko** (Zdoba a Krásna u Košic, bývalá Abovská župa): hlavní linie doložená do 7. generace (sňatek 1833), vedlejší
  rody do sňatků 1852–1864. Všechno ze snímků FamilySearch.
- **Východní Čechy** (Bělohradsko, Miletínsko, Novopacko): rody doložené do let 1792–1809. Všechno z ARON nástroji skillu.
- **USA:** čtyři lodní seznamy 1899–1912 a stopa jedné větve v Pensylvánii a státě New York do poloviny 20. století.

## Rozcestník

| Soubor | O čem |
|---|---|
| [`data-a-web.md`](data-a-web.md) | **jak máme postavená data a web (14. 11., doplněno 23. 11.)**: wiki soubor na věc, ukázka souboru osoby, třídění (stav, stav jistoty, štítky, citace), co sbíráme a odkud, lint, kontrola dat ve větách, výpis dopadu změny, kolize klíče, web, poučení z kontroly |
| [`postup.md`](postup.md) | jak pracujeme: zásady, procházení knih, „není“ až po druhé cestě, rejstříky po sloupcích, skeny od rodiny, co uložit k nálezu, pomocníci a dlouhé běhy, šetrnost k serverům archivů |
| [`rozhovory-s-rodinou-nahravky.md`](rozhovory-s-rodinou-nahravky.md) | **nové 23. 11.**: nahrávání rozhovorů s rodinou, Plaud × lokální Whisper (měřeno), mluvčí podle otisku hlasu, kontrola na stránce v prohlížeči, slovníček zkomolenin, pasti, fakta do stromu; postup a kód jako skill [`rodokmen-rozhovory`](../../../skills/rodokmen-rozhovory/) (i pro nahrávku z telefonu) |
| [`archivy-cesko-slovensko.md`](archivy-cesko-slovensko.md) | zdroje pro Česko, Slovensko a Uhry: co dávají, co stojí, co nefunguje; mapy, pohlednice, erby |
| [`usa-vystehovalci-a-lode.md`](usa-vystehovalci-a-lode.md) | jak jsme našli vystěhovalce, lodní seznamy, Brémy a Ellis Island, americké prameny; kde začít a čísla sbírek: [`reference/usa.md`](../../../skills/rodokmen-jistota/reference/usa.md) |
| [`cteni-a-ocr.md`](cteni-a-ocr.md) | čtení rukopisu modely: co jsme změřili, čtení naslepo, třetí čtení, písařské pasti, strojové čtení (PERO) |
| [`myheritage-shody.md`](myheritage-shody.md) | **nové 29. 11.**: shody s cizími stromy na MyHeritage jako fronta k ověření v matrikách, čtení shod v prohlížeči, třídění, změřený výtěžek, nahrání stromu jako nového |
| [`jistota-a-kontrola.md`](jistota-a-kontrola.md) | stavy údajů, sedm stavů jistoty podle zdroje (doloženo jen doklad nebo dva nezávislé zápisy, pravidlo opisu, komise tří modelů), kandidát mimo data, kontrola stromu, kritik a jeho zadání oběma směry (parte v rodině, nezávislost dokladů, kdo rozhoduje spory čtení), výklad doby se štítky |
| [`chyby-a-pouceni.md`](chyby-a-pouceni.md) | tabulka chyb, které se nám staly, s obranou; co bychom příště udělali jinak |
| [`cteni-uherskych-matrik.md`](cteni-uherskych-matrik.md) | příručka ke čtení latinských a maďarských matrik z okolí Košic 1770–1910 (sloupce, stavy, příčiny úmrtí, měsíce, řeckokatolický kalendář) |
| [`kniha-rodu.md`](kniha-rodu.md) | kniha rodu: struktura, styl psaní a jeho pravidla, zajímavosti, vojáci, povolání, karty doby, rozhovor s rodinou; sazba v Typstu (jak běží, rozvržení strany, písmo, okrasné prvky, mapy, fotky, kontrola PDF), ceny tisku, zásobník střípků; postup psaní a sazby jako skill [`rodokmen-kniha`](../../../skills/rodokmen-kniha/) |
| [`kniha-sazba/`](kniha-sazba/) | ukázka podoby knihy na patnácti stranách (HTML a PDF); šablona sazby v Typstu, převod rukopisu, měření PDF a ukázková kapitola jsou od 1. 12. 2026 ve skillu [`rodokmen-kniha`](../../../skills/rodokmen-kniha/), složka `sazba/` |
| [`kontext-doby-a-vojaci.md`](kontext-doby-a-vojaci.md) | noviny, mapy a skici katastru, dějiny domů, kde nás weby zastavily a jak dál přes prohlížeč, vojáci (seznamy ztrát, VÚA, legionáři) |
| [`karty-doby/`](karty-doby/) | 56 karet doby s prameny a štítky jistoty a slovníček 63 hesel: dějiny a časová osa států, poddanství, míry a váhy, měny a ceny, nemoci a příčiny smrti, epidemie, vystěhovalectví, zajetí, železničáři, vojenské útvary, povolání, obce |
| [`cestina-vypraveni.md`](../../../skills/rodokmen-kniha/reference/cestina-vypraveni.md) (ve skillu `rodokmen-kniha`) | pravidla češtiny pro text knihy, hesla a karty doby: stavba věty, návaznost, slova, krátké texty, kontrola hotového textu a vzor před úpravou a po ní |
| [`zdroje.md`](zdroje.md) | odkazy s datem čtení |

---
tema: Rodokmen s Claude Code – kontext doby a míst, dějiny domů, vojáci
autor: Marek
vytvoreno: 2026-11-08
aktualizovano: 2026-11-08
platnost_do: 2027-05        # portály a jejich limity se mění
jistota: vyzkouseno
tagy: [genealogie, noviny, kramerius, hungaricana, mapy, katastr, vojaci, verlustlisten, vua]
---

# Kontext doby a míst, dějiny domů, vojáci

Co jsme 6.–8. 11. 2026 sbírali kolem holých dat: noviny, adresáře, mapy, fotky, dějiny domů a vojenské osudy. Účel je dvojí –
rodinný web a kniha rodu ([`kniha-rodu.md`](kniha-rodu.md)) – a občas z toho vypadne i nový doklad.

## 1. Kontext doby a míst – co se vyplatilo

Za jedno dopoledne s pomocníky jsme posbírali 218 položek (noviny a adresáře, fotky, vojenská mapování 17 obcí, pozemkový katastr,
skici stabilního katastru) a do večera 223. Ke každé položce řádek v katalogu (JSON Lines: obec, druh, rok, URL, licence, datum
stažení, jak jistě je text přečtený). Tři úrovně čtení textu se osvědčily: **ověřeno na obrázku** (čteno na snímku strany) ·
**z OCR** (strojový text, plete písmena) · **z indexu** (jen úryvek z vyhledávání). A tři úrovně vztahu k rodině: **shoda**
(jméno, místo i doba sedí na osobu ze stromu) · **stopa** (příjmení předků ve stejné obci, neztotožněno) · **jmenovec**.

Nejcennější kusy (všechny nečekané):
- **Indikační skica stabilního katastru 1841–1842** (mapa všech pozemků s čísly domů a jmény držitelů, archiv ČÚZK): u dvou polí
  nápis „N° 26 Lellek Josef" – první obrazový doklad, kde rod hospodařil. Skici jsou pro české obce kolem 1840 a stojí za to
  projít je pro každý dům předků.
- **Adresáře měst a okolí** (u nás Košice 1929) mají oddíly po obcích se jmény hospodářů, rychtářů a hostinských.
- **Požár vsi 1907** – čtyři vídeňské a pražské listy přebírají tutéž depeši („shořela většina obce"). U malé vsi se zprávy
  najdou spíš v cizích velkých listech než v regionálních.
- Místní zprávy z regionálních novin (požár usedlosti, soud v hostinci, sebevražda bývalého starosty) – pro knihu živější než
  cokoli z matriky, ale ke stromu je to většinou jen stopa.
- **Názvy obce v čase** z maďarské literatury (u nás Zdoba 1873 → Izdoba 1905 podle místopisné literatury, úředně až od 1913 → Zdoba 1920 → Izdoba 1938 → Zdoba 1945;
  zdroje se v roce změny rozcházejí): bez nich
  vyhledávání v maďarských zdrojích mlčí.

## 2. Kde nás zastavili a jak dál

Skripty jdou přes brzdu `slusne.py` ze skillu sarsonj (tempo dotazů, zastavení po odmítnutí). Za jedno dopoledne odmítly:

| Zdroj | Co se stalo | Co zabralo |
|---|---|---|
| Kramerius SVK Hradec Králové | 403 po dvou kolech; OCR server odmítá tempo dotazu za 2–4 s | **v prohlížeči funguje**; skriptem nejvýš asi 30 dotazů za hodinu s pauzou 6 s |
| Kramerius NK ČR | odmítnutí po hodině a půl provozu | ten den už ne |
| Hungaricana | 403 na první dotaz | **v prohlížeči funguje, jen pomalu** (každé hledání 5–10 s přes přesměrování) |
| Wikipedia, Commons, Wikidata | 429 dvakrát za dopoledne | jen jako rozcestník k pramenům, ne zdroj; čekat |
| Mapire / Arcanum | odmítnutí, placené | ručně, předplatné |
| Slovakiana, portál Východoslovenského muzea | podmínky zakazují strojové procházení | jen prohlížeč |

**Pravidla, která z toho vznikla:**
- Web, který **dvakrát** odmítl, se ten den už nezkouší – pokusy blokaci prodlužují.
- **Odmítne-li zdroj skript, pokračuje se přes Claude in Chrome** v přihlášeném prohlížeči uživatele, ne „stop a hlásit".
  Šetrně: jeden prohlížeč najednou, 5 s mezi stránkami, žádné smyčky dotazů v JavaScriptu; dlouhý skript v kartě vyprší (asi 45 s),
  text stránky číst po částech. Když odmítne i prohlížeč (403/429 přímo ve stránce), ten den na tom webu končíš.
- **Kramerius SVK HK v prohlížeči:** obrázek strany a OCR jdou přes rozhraní knihovny volané z otevřené stránky
  (`/search/api/client/v7.0/items/<pid>/image`, `…/ocr/text`, `…/ocr/alto`; jedno volání na stranu, obrázek 2 600–2 900 × 4 000 px).
  Uložení na disk: canvas → schránka → skript, který schránku uloží jako PNG (stejně jako u FamilySearch, `schranka_png.sh` ve skillu).
- **Neveřejný tisk** (mladší asi 100 let) je v Krameriu jen po registraci nebo v badatelně – čtenářský průkaz vyřídit předem.

## 3. Dějiny domů

Na webu jsme přidali stránky domů: osa domu (kdo v něm kdy žil podle zápisů), mapy, výřezy, kresba domu z knihy obce.
Tři chyby, které chytil kritik ještě v plánu:
- **Osoby domu odvozené z názvů souborů zápisů** – 41 z 97 dvojic dům × osoba bylo chybných. Osobu k domu je třeba brát z obsahu
  zápisu (kdo v něm bydlí), ne z toho, pod jakým klíčem je zápis uložený.
- **Číslo v závorce** „(č. 26)" v poznámkách znamenalo jednou číslo osoby, jindy číslo domu. Než z textu cokoli strojově vytáhneš,
  ověř, co které číslo znamená.
- **Poslední zápis není konec života.** Osa života končící posledním nalezeným zápisem by u 32 osob tvrdila úmrtí, které nemáme.

Čísla domů přes přečíslování nejsou opora ztotožnění (převodní tabulka nám dala staré 27 → nové 49); osa domu proto drží číslo
jen uvnitř jedné číselné řady.

## 4. Vojáci – kde hledat a co z toho vyšlo

Za jedno kolo (7. 11. 2026, pomocník Opus, 107 volání) jsme prošli muže ze stromu narozené zhruba 1855–1925 a jejich bratry (1. i 2. světová válka).
Dva noví vojáci: bratr předka **v ruském zajetí, tábor Tomsk 1915** (pěší pluk 34, pochodová setnina) a pravděpodobný bratr předka
**raněný dělostřelec 1917** (polní kanónový pluk). U většiny mužů „nenalezen" – a **nenalezen neznamená nesloužil**.

| Zdroj | Co dává | Jak k němu |
|---|---|---|
| **Rejstřík seznamů ztrát 1914–1918 (CompGen, des.genealogy.net)** | jméno, ročník, domovská obec, pluk a setnina, raněn / zajat / padl, číslo a strana seznamu | hledání podle příjmení s hvězdičkou i podle obce; **stránkovat do konce** (výsledky po stránkách; `Vasz*` 670 záznamů, `Čerm*` 784); pokrývá hlavně 1914–1917 |
| **Seznamy ztrát ve skenech (ANNO, Rakouská národní knihovna)** | sken řádku – doklad pro knihu | odkaz z rejstříku (číslo seznamu a datum) |
| **Databáze VÚA Praha (vuapraha.cz)** | padlí 1. a 2. světové války, legionáři, čs. jednotky v zahraničí | stránka databáze stojí na rozhraní `wp-json/mo/v1/archive-database/html`, které jde volat skriptem; dřívější kola ho neznala a hledala jen ve formuláři |
| **Legionářská databáze ČsOL (csol.cz)** | legionáři s jednotkou a místem zajetí | vyhledávání na webu |
| Hungaricana; maďarské databáze padlých (militaria.hu) | uherské útvary | databáze padlých byly 28. 10. i 7. 11. 2026 bez spojení (asi vypnuté, ne blokace); v prohlížeči jsme je nezkoušeli |
| Vojenské matriky, kmenové listy | celá služba | VÚA–VHA na žádost; podle vhu.sk jsou ročníky 1887–1900 skartované (neověřili jsme u archivu) – dotaz jen „zda se dochoval" |

**Pasti:**
- **Rejstřík umí jiného muže téhož jména.** Číslo pluku a ročník vždy z výřezu skenu, ne z rejstříku; „zajatý" i „raněný" výše
  jsou ztotožnění na jméno, ročník a obec – proto „pravděpodobné".
- **Jmenovci z rodné obce u stejného pluku** (sousedé zajatí v Srbsku, raněni v Rusku) jsou skvělý kontext pro knihu („muži z vsi
  u téhož pluku…"), ale nikdy ne rodina. Vedeme je jako stopy s odkazem.
- Seznamy raněných (Verwundetenlisten) jsou přepsané jen asi z 21 %, fulltext ANNO jsme v tomhle kole nezkoušeli.
- Slovo z dokladu nerozšiřovat: „vojín v záloze u jezdeckého pluku" není „jezdec" (pluk měl i kováře, písaře, kulometčíky).
- Skripty, které pomocník napíše ve svém dočasném adresáři (rejstřík se stránkováním, volání databáze VÚA), **hned zkopírovat do
  projektu** – jinak se ztratí.

Ke každému útvaru vzniká karta doby (bojiště po letech, posádky, nadřízené svazky, proč pluk posílal raněné do které záložní
nemocnice); osnova karty je v [`kniha-rodu.md`](kniha-rodu.md#karty-doby).

---
tema: Rodokmen s Claude Code – archivy a zdroje pro Česko, Slovensko a Uhry
autor: Marek
vytvoreno: 2026-11-05
aktualizovano: 2026-12-31
platnost_do: 2027-05        # adresy portálů a ceny ověřit před použitím
jistota: vyzkouseno         # řádky označené „jen přečteno" jsme sami nepoužili
tagy: [genealogie, archivy, aron, familysearch, slovensko, uhry, mapy]
---

# Archivy a zdroje: Česko, Slovensko, Uhry

Čísla platí k datu, které u nich stojí. Ceny, adresy a pravidla portálů se mění – před použitím je ověř na webu provozovatele.

## Slovensko a bývalé Uhry

| Zdroj | Co dává | Naše zkušenost |
|---|---|---|
| **FamilySearch** – sbírka „Slovakia Church and Synagogue Books, 1592–1935" (číslo 1554443), účet zdarma | snímky církevních matrik podle katalogu farnosti | Jediný online zdroj matrik našich vsí. Rejstřík indexuje hlavně křty a je děravý; sňatky a úmrtí se listují. Jen v přihlášeném prohlížeči, jen cílené listování (podle dokumentace skillu sarsonj hrozí blokace po zhruba 1 000 požadavcích; za měsíc běhů jsme na ni nenarazili, **27. 11. 2026 v 1:51 přišla první CAPTCHA** po 20 minutách práce pomocníka a od té doby u nás slovenská větev stojí – náhradní cesty viz oddíl „Doplněno 26.–29. 11. 2026“). |
| **MyHeritage** (předplatné) | strom, index slovenských matrik, shody s cizími stromy | Funkce „Výzkum této osoby" našla klíčový křest 1884 dřív než FamilySearch. U našich dvou farností byl ale index 28. 11. 2026 jen převzatý index FamilySearch bez snímků – když FamilySearch stojí, náhradou není; jak je to jinde, nevíme. Cizí stromy jsou jen vodítko – jdou do fronty k ověření ([`myheritage-shody.md`](myheritage-shody.md)). |
| **slovakiana.sk** | sčítací archy 1930 po obcích a domech, zdarma, bez účtu | Nejlepší poměr výnosu a práce: čísla domů, data sňatků, počty dětí. Prošli jsme všech 80 archů vsi s odstupem 6 s. |
| **virtualnycintorin.sk** | evidence hřbitovů: hrob, zemřelí, nájemce, fotky náhrobků | První stopa mimo cizí strom. Nájemce hrobu je žijící osoba – nepatří do sdílených výstupů. |
| **MNL – celozemský soupis 1828** (adatbazisokonline.mnl.gov.hu) | hospodáři jménem po obcích | Zdarma. Strojový přepis komolí jména (Rosztás → „Kostás"), procházet obec po stranách. |
| **Hungaricana** – urbář 1767–1774, katastrální mapy, schematismy | jména sedláků a želiarů; mapy | Čitelné jen v prohlížeči; bez hlavičky prohlížeče vrací 403; publikace chce svolení archivu. |
| **Arcanum** (ADT a Maps) | maďarský a slovenský tisk, 1. a 2. vojenské mapování | Placené (12,90 € měsíčně, obnovuje se samo). Podmínky zakazují skripty a skládání dlaždic – jen ruční prohlížení. |
| **Ztrátové seznamy 1914–1918** (des.genealogy.net) | raněný, padlý, zajatý: domovská obec, ročník, pluk | Bez přihlášení. Pomohly zúžit kraj, když jsme znali jen „od Košic". Absence nic neznamená. |
| **Databáza priezvisk 1995** (slovnik.juls.savba.sk) | počty nositelů příjmení po obcích | Dobré na první hypotézu o kraji; hledat slovenským tvarem příjmení. |
| **Státní archiv Košice, matriční úřady, farnost** | knihy po roce 1905, státní matriky od 1. 10. 1895 | Online nic. Jen přečteno, žádost jsme ještě neposlali: ceník státních archivů MV SR (od 1. 1. 2024) – jednoduchá genealogická rešerše 15 €/h, složitá 23 €/h, nahlédnutí 3 € za svazek; matriční úřad 7 € za výpis, první úřední výpis zdarma (zákon 145/1995 Z. z., ověřeno 1. 11. 2026). |
| **ZBGIS** (zbgis.skgeodesy.sk) | historické mapy a dnešní adresy přes mapové služby | *Jen přečteno.* Zdarma; hodí se na test, jestli dnešní číslování domů navazuje na historické. |
| **Schematismy diecézí** (digitální knihovna ŠVK Košice, archive.org) | farní příslušnost, kněží, filiálky | Odtud víme, ve které faře hledat a kdo byl farář (kněz jako kmotr). |

Jak číst latinské a maďarské formuláře, stavy a příčiny úmrtí: [`cteni-uherskych-matrik.md`](cteni-uherskych-matrik.md).

## Česko

| Zdroj | Co dává | Naše zkušenost |
|---|---|---|
| **ARON** (SOA Hradec Králové, východní Čechy) | matriky, rejstříky; popisy dalších fondů | Nástroje skillu sarsonj `aron_search.py` a `aron_img.py` fungují bez prohlížeče. **Nejvýš 2 souběžná stahování.** Portál byl 6,5 hodiny nedostupný v době, kdy běželi čtyři naši pomocníci; padl i web archivu, takže příčinu neznáme. |
| **ARON – veřejné rozhraní** | hledání napříč všemi fondy, test „je to online" | `POST /api/aron/apu/listview?listType=SEARCH` s filtry `name` a `description`; detail `GET /api/aron/apu/<id>` má pole `digitalObjects` – prázdné znamená, že svazek není digitalizovaný. Tak jsme zjistili, že gruntovní knihy, soupisy duší a obecní kroniky našich obcí jsou popsané, ale snímky nemají. |
| **Sčítání lidu v ARON** | celé domácnosti po číslech popisných | Hledat obec ve fondu „Okresní úřad", ne slovo „sčítání": `aron_search.py "<obec>" "Okresní úřad"` vrátil pro tři naše vsi svazky z roku 1921 tvaru „Brtev čp. 1-73" se 146, 86 a 182 snímky online. Naše dřívější rešerše je minula. |
| **Staré mapy ČÚZK** (stabilní katastr, indikační skici) | domy a držitelé kolem 1840 | Cizí nástroj `cuzk_archiv.py` (github.com/vzoha/dejiny-domu-skill, MIT): pro jednu ves vrátil originální mapu 1842, opravu 1878 a indikační skicu. Kód jsme před spuštěním přečetli. |
| **Mapa matrik a Index matrik** (veřejné, od dobrovolníků) | který snímek je který rok a ves; výtahy přečtených zápisů | Mapa znala 43 z našich 283 knih a k cíli do dvou snímků by dovedla u 17 z 235 zápisů; Index je z 92,5 % jedno čtení modelem bez doslovného textu (19. 12. 2026). Dobré jako nápověda, kam skočit, zápis se vždy čte ze snímku. Víc v `skills/rodokmen-jistota/reference/zdroje-a-archivy.md`. |
| **Josefský katastr 1785–1789** | držitel každého domu | *Jen přečteno:* podle cizího skillu má SOA Třeboň archy po domech online; u jiných archivů hledat ve fondu velkostatku. |
| **Legionáři** (csol.cz/legionar) | datum a místo narození, okres | Adresa s parametry `firstname` a `lastname` vrací výsledky přímo v HTML, jde číst bez prohlížeče; hledat i jen příjmením. |
| **Soupis poddaných podle víry 1651** (Národní archiv, e-knihy) | celé domácnosti s věkem | Hradecko-Bydžovsko je celé online jako PDF s textovou vrstvou; kódování je pokažené, převádí se cp1252 → cp1250. |
| **Berní rula 1654** v Krameriu | hospodáři kolem 1654 | Svazky jsou neveřejné, ale fulltextový dotaz omezený na jeden svazek vrátí číslo strany, kde se příjmení vyskytuje. Víme tedy, které strany číst v knihovně. |
| **Pražské policejní přihlášky 1850–1914** (nástroj skillu) | rodiny s adresami v Praze | U nás negativní výsledek. |
| **ANNO, Kramerius** | ztrátové seznamy, regionální tisk | Použito pro vojáky 1914. Část Krameria je jen v knihovně (čtenářský průkaz). |
| **Digitální studovna Ministerstva obrany** (digitalnistudovna.army.cz) | úmrtní matriky pluků 1914–1920, veřejný fulltext | *Jen přečteno.* Jen pro zemřelé; bez znalosti pluku nízký výnos. |
| **VÚA – kmenové listy, kartotéky** | útvar a doba služby | *Jen přečteno.* Jen žádostí; formuláře databází na webu nejdou číst bez prohlížeče. |
| **Matriční úřady** | zápisy mladší 100 / 75 / 30 let | Žádat **doslovný výpis** (celý zápis i s poznámkami), ne jen rodný list. Kontakty úřadů před odesláním ověřit jeden po druhém. |
| **Rodinné listiny** | rodné, oddací a úmrtní listy, parte, kádrové dotazníky | 17 osob máme doložených právě listinou. Číst celé včetně okrajů a rubu. Údaje o jiných osobách v listině psal vyplňující z paměti. |

Archiv ve východních Čechách v roce 2026 přebírá matriky sňatků a úmrtí do roku 1949; zveřejnění snímků ohlásil až na přelom
2026/2027. Před žádostí na úřad ověř, kde kniha zrovna je.

## Mapy, pohlednice, fotografie, erby

Rešerše se týkala slovenské vsi a Košic; staženo 40 obrázků (15 map, 14 znaků, 11 fotografií a vedut), u každého licence
v souboru `ZDROJE.md` (autor, adresa, licence, datum stažení).

| Co | Kde | Poznámka |
|---|---|---|
| mapy 1802–1806 (Görög, Lipszky) | David Rumsey Map Collection | nekomerční licence |
| speciální mapy 1:75 000 (3. vojenské mapování) | NYPL, Wikimedia Commons | CC0 |
| 3. vojenské mapování 1:25 000, reambulace 1920–1934, státní mapa 1:5 000 | ZBGIS (export přes mapové služby), Mapster | nejlépe ukazuje domy, kostel, hřbitov; licence vrstev jsme neověřili – jen soukromě |
| 1. a 2. vojenské mapování | Arcanum Maps | detail placený, skripty zakázané |
| katastrální mapy 1913–1914 | Hungaricana (maps.hungaricana.hu, hledat maďarským názvem obce) | plné rozlišení jen v prohlížeči |
| pohlednice | Hungaricana Képcsarnok (gallery.hungaricana.hu) | pro Košice 3 200 položek, pro malou ves nic; hledat i sousední obce a starý maďarský název |
| fotografie | Fortepan (fortepan.hu, CC BY-SA 3.0) | 448 snímků Košic, k vsím nic |
| barevné fotochromy měst 1890–1900 | Library of Congress | volné |
| znaky států, žup a měst | Wikimedia Commons | erb malé obce volně není (obec si vyhrazuje souhlas) |
| šlechtické erby stejného příjmení | Kempelen, Magyar nemes családok (archive.org) | rod stejného jména z jiné stolice – spojení nic nedokládá; do knihy jen s popiskem „stejné příjmení, spojení nedoloženo" |

Pasti:
- **Dnešní kostel nemusí být kostel předků.** Farní kostel, kde byl 1884 křest, dnes stojí z let 1934–1935. Fotka jen s popiskem.
- **Souřadnice sloučené obce na Wikipedii** ukazovaly na sousední část, 1,2 km vedle. Střed vsi brát z OpenStreetMap.
- **Katastrální mapy nesou čísla parcel, ne domů; vojenská mapování jen obrysy.** Spojku číslo domu ↔ parcela dává pozemková
  kniha nebo písemný operát katastru. Dům předka se „podle čísla na mapě" přímo nenajde.
- **Čísla domů se přečíslovávala.** V naší slovenské vsi držela 1860–1908, mezi 1908 a 1930 se pravděpodobně změnila a po
  roce 1953 jistě. Pozná se to tak, že všechny rody najednou změní číslo.

## Doplněno 6.–8. 11. 2026

- **Indikační skici stabilního katastru 1841–1842** (archiv ČÚZK): u pole nápis „N° 26 Lellek Josef" – číslo domu a jméno
  držitele. Pro české obce kolem 1840 nejlepší obrazový doklad, kde rod hospodařil. Cizí nástroj `cuzk_archiv.py` (řádek výše)
  automatický režim agenta spustit nedovolí ani s pravidlem oprávnění – spouští ho uživatel sám.
- **Sčítání 1921** je v ARON pod fondy okresních úřadů (ne pod slovem „sčítání"); tři domy zapsány, rodiče jedné předkyně poprvé doloženi.
- **Kramerius SVK Hradec Králové a Hungaricana** odmítly skript, v prohlížeči fungují; postup a další zdroje kontextu v
  [`kontext-doby-a-vojaci.md`](kontext-doby-a-vojaci.md).
- **Adresář Košic a okolí 1929** má oddíly po obcích s hospodáři; maďarská literatura dává názvy obce v čase (bez nich
  hledání mlčí).
- **FamilySearch:** křty jedné východoslovenské farnosti před 1839 vůbec neexistují, úmrtí 1843–1948 jsou zamčená
  online – „nenalezeno" tam neznamená nic; zbývá žádost na archiv.

## Doplněno 24.–25. 11. 2026
- **Archiv hl. m. Prahy:** starý katalog `katalog.ahmp.cz` běžel jen do 30. 11. 2026 (oznámení na jeho úvodní stránce, čteno 25. 11. 2026);
  nástroje skillu sarsonj na něj (`ahmp_*`) od 1. 12. 2026 nepoužívej.
  Nový Archivní katalog `digi.ahmp.cz/pragapublica` nástroje nepouští; čte se v prohlížeči uživatele tempem člověka (postup má
  skill sarsonj od verze 0.11.0 v `portaly.md`). Pražské matriky 1890–1940 většinou nemají rejstříky – bez farnosti a data nehledat.
- **Praha před rokem 1922 není dnešní Praha:** narození „v Praze VIII“ podle pozdější listiny jsme našli v obci, která roku 1909
  k Praze nepatřila a měla faru jinde. Seznamy farností podle obcí a čísel popisných má web archivu.
- **Vojenské matriky c. a k. pluků** hledej i pod nástupnickým československým plukem.

## Doplněno 26.–29. 11. 2026
- **Slovensko, když FamilySearch stojí za CAPTCHA:** 28. 11. 2026 nám dotazy na Slovakianu, EAS (elektronický archív MV SR),
  Hungaricanu a MACSE snímky matrik našich dvou farností nedaly (zapsáno se stupněm ověření 1) a index
  MyHeritage byl jen převzatý index FamilySearch bez snímků. Katalog matrik Štátneho archívu Košice ale dá čísla knih podle
  farnosti, druhu a let (u nás tři farnosti i s duplikáty), takže další cesta je **objednávka kopií konkrétních stran** místo
  placené rešerše (posílá uživatel).
- **SOA Praha – eBadatelna** (matriky středních Čech): jen v prohlížeči, jeden pomocník. Dvakrát v noci HTTP 503 (26. 11. 2026
  4:51, 29. 11. 2026 4:45) – brzdu pro ten den zastavit a ráno ověřit její stav.
- **Porta fontium** (matriky SOA Plzeň, západní Čechy): jde nástrojem skillu sarsonj `tools/portafontium.py` přes brzdu, jeden
  pomocník. Jedna naše větev leží ve třech archivech s různým přístupem (Porta fontium skriptem, eBadatelna a pražský archiv jen
  v prohlížeči) – do plánu běhu patří souběh po archivech ([`postup.md`](postup.md), oddíl 3).
- **Rejstřík může nést chybné datum:** v rejstříku křest k 14. lednu 1789, v sedmi oddílech knihy k tomu dni zápis není; křest
  téhož jména byl 17. června jiným rodičům. Nález i negativ z rejstříku se potvrzuje v knize.
- **Matriční úřad pro žádost** se určuje podle místa události (příloha vyhlášky 207/2001 Sb.), ne podle bydliště rodiny; soupis
  knih na webu státního archivu říká, co už archiv převzal ([`skills/rodokmen-jistota/reference/zadosti-uradum.md`](../../../skills/rodokmen-jistota/reference/zadosti-uradum.md)).

- **Rodokmeny Online** (beta.rodokmeny-online.cz, český komunitní portál ve zkušebním provozu; čteno 29. 11. 2026). Badatelé tam
  nahrávají stromy jako GEDCOM (portál uváděl 1 920 uživatelů, 1 013 rodokmenů a 924 705 osob) a nad nimi běží shody mezi badateli
  a přes 30 map a pomůcek pro české archivy. Co se tam dá najít a co nám to dalo:
  - **shody s cizími stromy** – po nahrání celého stromu 184 shod, z nich 18 vodítek k ověření v matrikách; ostatní byli jmenovci
    (jiný manžel, jiní rodiče, jiná obec). Ověřené je zatím jedno vodítko, jiné rodné příjmení matky – vyvrátily ho tři naše zápisy;
    ostatní čekají. Platí totéž co u každého cizího stromu: je to tip, kam se podívat, ne doklad;
  - **popisy obcí ze starých knih** (Schaller 1790, Sommer 1835, Palacký 1848, Ottův slovník, Sedláček) s citací strany – ukazatel
    na originál; do karty obce citujte originál, ne přepis nebo překlad portálu (ten mívá chyby čtení). U dvou našich vsí jsme
    z nich zjistili, že patřily k více panstvím; každý díl mohl mít vlastní řadu čísel domů a vlastní pozemkové knihy – to jsme
    zatím neověřovali;
  - **adresáře 1912–1939** podle příjmení a okresu (dospělý jmenovec známého potomka v téže nebo sousední farnosti = kandidát
    na jeho otce), **mapa sčítacích operátů** a **vyhledávač matrik** podle obce a roku (jiný katalog jako druhá cesta k tvrzení
    „není online“; odkud portál data bere, jsme neověřovali), odkazy na matriky 24 pěších pluků ve vojenském archivu, tratě
    železnice podle roku;
  - **u pěti zkoušených obcí (hledáno podle názvu) zatím nic:** kroniky, soupisy poddaných a urbáře (portál je má zatím hlavně
    ze středních, jižních a západních Čech, kroniky i z Moravy).

  Na co si dát pozor: portál nabízí k názvu obce nejpravděpodobnější místo a u nás se spletl u obce stejného jména v jiném okrese
  (82 událostí tří rodů) a u jedné další obce – určení míst po nahrání projděte ručně. Osoby narozené před méně než 100 lety
  portál podle svých zásad ukládá jen s pohlavím, prvním křestním jménem a vazbami a původní soubor po zpracování maže; sdílení
  jsme nechali na možnosti „jen shody“ s jinými badateli.

  **Podmínky portálu – rozhodnutí je na vás.** Obchodní podmínky účinné od 21. 11. 2026 v článku 9.1 zakazují mimo jiné
  „automatizované nebo hromadné stahování obsahu portálu (map, slovníku, rejstříků, Příběhu místa, shod) roboty, skripty nebo
  jinými nástroji, a jeho další šíření nebo prodej“; za porušení hrozí omezení nebo zrušení účtu (článek 9.2). Zásady ochrany
  osobních údajů dodávají, že „při překročení hodinového limitu kliknutí nebo jiném zjevně automatizovaném používání systém účet
  dočasně omezí (obvykle na 60 minut)“. Nástroje s umělou inteligencí podmínky ani zásady výslovně nejmenují. U nás všechno
  popsané výš – čtení shod, popisů obcí, adresářů, map a soupisů i určení míst – dělal pomocník s umělou inteligencí v našem
  přihlášeném prohlížeči; podmínky jsme si přečetli až potom, jestli to pod zákaz spadá, jsme neověřovali a provozovatele jsme
  se neptali. Je to zkušenost, ne doporučení ani výklad, že je to dovoleno. Poučení: podmínky čtěte před prvním přístupem
  pomocníka. Cesta, při které pomocník na portál vůbec nepřistupuje: portál čtete sami a pomocníkovi předáte jen svoje výpisky.
  Plný tarif pro českou verzi webu byl ve zkušebním provozu do 31. 12. 2026 zdarma, potom 799 Kč ročně.

## Doplněno 6.–13. 12. 2026: gruntovní knihy, urbáře, soupisy
Kde matriky končí (u nás kolem let 1790–1810) nebo mlčí o domě, pokračují **gruntovní knihy** (převody usedlostí, „vlastnímu synu“,
výměnek, pozůstalost), **knihy listin** (svatební smlouvy, kvitance, obligace), **soupisy poddaných** (domácnost s dětmi), **urbáře**
(tereziánské 1767–1774) a soupis poddaných 1651. Tři běhy 11.–13. 12. 2026 (knihy a s nimi matriky, na které knihy ukázaly)
přidaly 16, 15 a 84 zápisů a 24 předků.
- **Co z nich plyne pro jistotu:** gruntovní kniha je kniha jako matrika – jediný zápis je „přečteno“, ztotožnění osoby z knihy
  „odvozeno“ nebo hypotéza. Knihy a listiny jedné kanceláře nejsou dva nezávislé doklady. Vlastní kvitance osoby dokládá, že k jejímu
  datu žila (u nás vlastní kvitance jedné předkyně z roku 1842).
- **Čtení:** u všech 15 zápisů z knih jedné noci se čtení naslepo s naším v něčem rozcházelo (u zápisů celého stromu, převážně
  matrik, byl po noci 10.–11. 12. spor u 550 ze 767 zápisů se sporem nebo shodou, 72 %; přímo srovnané to není)
  a jedno příjmení přečetl ve třech zápisech pokaždé jinak. Spor jen v první hlásce německého tvaru příjmení (R × K) při shodě domu,
  křestních jmen a vztahu je hraniční: řídící konverzace ho vedla jako přečtené, pravidlo běhu o den dřív by ho počítalo jako spor –
  rozhoduje uživatel.
- **Porta fontium (SOA Plzeň a okresní archivy kraje):** gruntovní knihy, urbáře a knihy listin plzeňských panství mají snímky;
  od pluginu 0.12.3 je stahuje nástroj `portafontium.py` v plném rozlišení (adresa knihy `…/amtsbuch/…`). Tempo 10 s mezi
  požadavky (robots.txt „Crawl-delay: 10“); 147 snímků za den bez odmítnutí. Pozemkové knihy po roce 1850 bývají u okresních soudů.
- **Východní Čechy (SOA Hradec Králové):** snímky gruntovních knih panství na ARON ani na FamilySearch dotazem nenalezeny
  (12 svazků z 8 fondů otevřeno, ostatní jen filtrem „Digitální podoba: Ano“ – zda je to druhá cesta, nerozhodli jsme). Na FamilySearch
  jsou ale **urbáře Zámrsku** (sbírka „Urbarios“) a některé gruntovní knihy; popis svazku může mást – kniha vedená pod jednou vsí
  byla gruntovní knihou sousedního městečka.
- **Soupisy a urbáře na Slovensku** (urbář 1772, soupis 1828) jsou na Hungaricaně – u nás čekají na přihlášení v prohlížeči.
- **Hromadné stahování z FamilySearch v Chromu** se po asi 60 souborech zastavilo – prohlížeč blokuje automatické stahování;
  povol ho pro familysearch.org předem. Kontrola oprávnění v automatickém režimu Claude Code nám jindy stažení stran zamítla –
  domluv si stahování s uživatelem před nočním během.

## Co nám nefungovalo bez prohlížeče

FamilySearch, Hungaricana, Forebears, Ancestry, Library of Congress včetně Chronicling America, HathiTrust,
NYS Historic Newspapers, BillionGraves (403 nebo ochrana proti robotům, stránky vykreslované JavaScriptem).

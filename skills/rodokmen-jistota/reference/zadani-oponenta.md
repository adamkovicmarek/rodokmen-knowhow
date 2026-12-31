# Zadání kritika (oponenta) v rodokmenu – jak vážit doklady (od 23. 11. 2026)

Proč: revize 23. 11. 2026 ukázala, že kritik dostával zadání jen jedním směrem – hledat, co je přehnané. Ze 154 zadání
nad daty se jediné ptalo, zda něco není podhodnocené; opora „listina je uložená v rodině“ nestála v žádném zadání ani pravidle
a 23. 11. ji kritik u dvou parte vyřadil z výčtu. Uživatel: „Parte nemáme v rodině jen tak, jsou to nějakým způsobem přímí či nepřímí
příbuzní. Bral bych informace na parte s velkou vahou.“ Ze zhruba 790 nálezů kritika nad daty jsme zamítli 19 (10 z nich v jediném
běhu) – co navrhne snížit, se sníží. Proto musí zadání chtít oba směry.

Definice agenta-kritika je obecná (výchozí postoj „závěr neplatí, dokud se neukáže opak“) a neměníme ji – slouží i jiným projektům.
Váhu dokladů mu proto musí dát **zadání**. Každé zadání kritika nad daty rodokmenu obsahuje těchto osm bodů a oddíl Odporující si zápisy na konci.

## 1. Nález má dva směry
Do zadání napiš: „Nálezem je i **podceněná nebo vyřazená opora** – údaj vedený níž, než pravidla dovolují, opora vynechaná z výčtu,
ztotožnění shozené důvodem, který jen nerozlišuje mezi kandidáty.“ Verdikt u každé položky: sedí / snížit na <stav> / **zvýšit na <stav>**
(název stavu, ne číslo) / přeformulovat. Zásadní nález („zabiják“) je nepravdivý údaj v datech, ztotožnění vydané za doklad **a také doložený údaj shozený na domněnku**.

## 2. Opory z rodinného archivu a jejich váha
| Opora | Co dokládá | Co nedokládá |
|---|---|---|
| parte, fotka nebo listina uložená v rodině | osoba je přímý nebo nepřímý příbuzný – stav „od rodiny“ | které příbuzenství to přesně je |
| data, věk a jména pozůstalých na parte | doloženo; místo vydání = bydliště pozůstalých (odvozeno) | místo úmrtí; příbuzenství nejmenovaných |
| označení na parte („sestra“, „švagr“, „strýc“, „bratr“) | doloženo | že sourozenec v té době žil (odvozeno) |
| svědek na rodinné svatbě, kmotr | blízký člověk rodiny; s jinou oporou (parte v rodině, příjmení) příbuzný | příbuzenství samo o sobě |
| shodná adresa s příbuzným v jiné listině | tatáž domácnost nebo dům (odvozeno) | – |
| údaj od rodiny (rozhovor, zpráva uživatele) | od rodiny; nesnižovat na hypotézu a nevydávat za domněnku | – |
| dvě listiny o téže věci | doloženo (stačí i jedna) | víc dokladů téhož pisatele je jeden hlas |

## 3. „Nerozlišuje“ není „nemá váhu“
Když opora nerozhodne mezi dvěma kandidáty (bratr × bratranec téhož jména), **zůstává v datech jako opora příbuzenství** a jako
důvod, proč je ztotožnění nejpravděpodobnější; otevřená zůstane jen ta část, kterou nerozhoduje. Kritik má napsat, co opora dokládá
a co ne – ne ji škrtnout. Řídící session při zapracování nálezu oporu neodstraňuje, jen zpřesní, co nese.

## 4. Váha pramene je povinná otázka – oběma směry
Dej kritikovi celé platné pravidlo jistoty podle zdroje (`SKILL.md`, oddíl Jistota u každého údaje). U každého údaje ve stavu
„doloženo“ se ptá: stojí na listu, rodinném dokladu nebo evidenci, nebo ho opravdu říkají **oba** zápisy v knihách (nejčastější chyba:
druhý zápis nenese přesné datum, jen věk)? Je sporné čtení právě té hodnoty? Odporuje mu silnější pramen? Vznikl druhý zápis
nezávisle, nebo opsáním (druhá řada matriky, opis do jiné farnosti, rejstřík z knihy, tři čtení
téhož výřezu)? Oddací zápis, který opisuje křestní list, se jako druhý zápis počítá (pravidlo uživatele 13. 12. 2026). U každého „přečteno“, „odvozeno“ a „rozpor“ se ptá opačně: neleží v datech doklad nebo druhý zápis, který údaj potvrzuje?
Jediná matrika nebo gruntovní kniha je vždy „přečteno“, i když je čtení bez chyby. Kruh (zápis nalezený podle údaje z pramene A
a pramenem A „potvrzený“) zůstává chybou; výpis a kruh jsme převzali od druhého rodokmenu (projekt kamaráda) 23. 11. 2026.
Skript `scripts/jistota_udaju.py` hlídá jen nutnou podmínku (třída pramene, různé svazky nebo odstup, opis, rejstřík), ne obsah zápisu.

## 5. Obě otázky ke ztotožnění
„Co by ztotožnění vyvrátilo“ i „co by ho potvrdilo“ – a které z těch dokladů už v datech nebo v deníku leží. U snížené hypotézy
(stav „hypotéza“) vypsat námitky jednotlivě; když námitka odpadne (rozhodnutí uživatele, nový zápis), stav se přepočítá, ne nechá být.

## 6. Čtení písma kritik nerozhoduje
Výjimka: rozhodnutí komise tří modelů, kterou uživatel výslovně zavedl (`sporna-mista.md`). U nich kritik nehlásí jako porušení, že
rozhodly modely; kontroluje, že poměr hlasů sedí s pravidly, že stav jistoty nestoupl, že u údaje stojí poznámka o komisi a že se
oprava promítla všude.

Kritik čte sporné místo se znalostí všech předchozích čtení – jeho „třetí zvětšení“ není nezávislé čtení a u nás se čtyřikrát otočilo
(obec matky ve sňatku 1839, rodné příjmení, číslo domu 1788 a číslo na jednom razítku). Spor čtení rozhodne druhý zápis jinou rukou,
pramen jiného druhu, nebo uživatel nad stránkou sporných míst v prohlížeči (výřez, zvětšenina, poloha na straně, co četl který model;
verdikt se zapisuje s poznámkou, že rozhodl člověk, ne znalec písma). Kritik smí říct „čtení je sporné“ a navrhnout, čím ho rozhodnout;
zrušit ztotožnění jen kvůli vlastnímu čtení nesmí.

## 7. Kandidáti zapsaní jen v deníku
Pravidlo „kandidát jen do deníku“ platí, ale je formální: v zadání chtěj seznam kandidátů z dávky a u každého větu, co chybí k zápisu.
Kandidát, kterého později podpoří druhá opora (rodina v obci, dům, kmotr), se povyšuje na zápis se stavem pravděpodobné (u nás tak
vyšly dva křty z let 1782 a 1787).

## 8. Každé „není“ má stupeň ověření
Tvrzení „pramen není online / neexistuje“ nebo „osoba v prameni není“ musí v dávce nést, čím se hledalo, a stupeň ověření 0–3
(`negativ-a-opakovani.md`). Stupeň 0 nebo 1 vydaný za „není“ je zásadní nález; správně je „dotazem X nenalezeno“ a položka seznamu
nenalezeného.

## Co dělá řídící session
- Nálezy nepřebírá mechanicky: u každého snížení zapíše, **která opora zůstává** a proč je výklad pořád nejpravděpodobnější.
- Doslovné znění opravy od kritika bere jako návrh: po zapracování jde text do druhého kola, pokud oprava tvrdí něco nového
  (20. 11. 2026: tři ze šesti druhých kol našla chybu, kterou vnesla oprava navržená kritikem v kole 1).
- Do deníku práce vedle počtu nálezů a zásadních nálezů píše i „zvýšeno N“ – když je to dlouhodobě nula, zadání je zase jednostranné.
- Spor o váhu opory, kterou zná jen rodina (kdo co schovává, kdo komu říkal strýc), je otázka pro uživatele, ne pro kritika.

## Odporující si zápisy (od 22. 12. 2026)
Jeden nesedící údaj (věk, jméno, dům) není sám důvod vazbu zrušit: chybný může být právě ten zápis, který nesedí. Nálezem je i vazba
odmítnutá kvůli jedinému rozporu, když ji drží dva a víc nezávislých zápisů. Plné znění: `SKILL.md`, oddíl Jistota u každého údaje.

# Rodokmen s Claude Code – know-how a doplněk k pluginu rodokmen

Zkušenosti z necelých pěti týdnů stavby rodokmenu z matrik s Claude Code (28. 10. – 30. 11. 2026) a skill `rodokmen-sk`, který doplňuje
veřejný plugin [rodokmen od J. Šaršona](https://github.com/sarsonj/rodokmen-skill). Plugin zakládá projekt, drží formát dat,
nástroje pro české archivy a rodinný web. Tady je to, co jsme k němu dopsali a co jsme se při práci naučili: Slovensko, bývalé
Uhry, vystěhovalci do USA, FamilySearch, úrovně jistoty u každého údaje, čtení naslepo, práce s kritikem, noční běhy, rozhovory
s rodinou a sazba tištěné knihy rodu.

Bez pluginu rodokmen skill nedává smysl. Začněte jím.

## Co tu je

| Složka | Co v ní je |
|---|---|
| [`znalosti/genealogie/rodokmen/`](znalosti/genealogie/rodokmen/) | texty: postup, chyby a poučení, jistota a kontrola, archivy, čtení a OCR, uherské matriky, shody na MyHeritage, rozhovory s rodinou, data a web, kniha rodu, karty doby (obce, povolání, vojenské útvary) |
| [`znalosti/genealogie/rodokmen/kniha-sazba/`](znalosti/genealogie/rodokmen/kniha-sazba/) | šablona a skripty sazby knihy v Typstu a ukázka podoby strany (HTML a PDF) |
| [`skills/rodokmen-sk/`](skills/rodokmen-sk/) | skill pro Claude Code: postup, návody v `reference/`, skripty a jejich selftest |

Kde začít: [`znalosti/genealogie/rodokmen/README.md`](znalosti/genealogie/rodokmen/README.md) (shrnutí a verdikt),
pak [`skills/rodokmen-sk/README.md`](skills/rodokmen-sk/README.md) (instalace skillu).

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
  a co hlásí jiní uživatelé pluginu: [`skills/rodokmen-sk/README.md`](skills/rodokmen-sk/README.md), oddíl Podmínky archivů
  a služeb, a [`zkusenosti-jinych-uzivatelu.md`](skills/rodokmen-sk/reference/zkusenosti-jinych-uzivatelu.md).

Skill je napsaný tak, že agent takový postup nenabízí jako samozřejmost: nejdřív řekne znění podmínek a riziko a nechá rozhodnout
vás. Stejný postup má plugin rodokmen u archivů; jeho výklad ale
počítá jen se čtením jednotlivých snímků tempem uživatele, ne se skripty a dávkami. Podmínky se mění; verzi platnou pro sebe si přečtěte.

## Soukromí

Soubory s daty našeho stromu, snímky matrik ani přepisy rozhovorů tu nejsou. Karty doby jmenují jen
osoby a události ze zápisů starších 100 let, ostatní příklady jsou vymyšlené; o žijících lidech tu nejsou jména ani údaje. Ukázka podoby
knihy nese patnáct stran tak, jak je kniha má, včetně map, znaků, výřezů z pramenů a jedné strany s fotografiemi z doby kolem roku 1913;
z mladší doby v ní jsou jen jména zemřelých předků u dějin domu a obce a řádek „cesta k autorovi“ je šablona bez jmen.

## Licence

Texty: CC BY 4.0 (soubor `LICENSE-texty.md`). Skripty a šablona sazby: MIT (soubor `LICENSE`). Tři mapy v ukázce podoby knihy (`ukazka-podoby/obr/mapa-*.svg`) vznikly
z hranic projektu [aourednik/historical-basemaps](https://github.com/aourednik/historical-basemaps) a šíří se pod jeho licencí
GPL-3.0 (text licence je ve složce map, soubor `COPYING`). Ostatní obrázky ukázky (znaky, výřezy map, matrik, kroniky a novin a kresba domu)
pod licencí tohoto repozitáře nejsou; jejich původ je v souboru `PUVOD-OBRAZKU.md` ve složce ukázky.

## Zpětná vazba

Opravy a vlastní zkušenosti vítám – založte hlášení (issue) nebo návrh změny.

Marek Adamkovič

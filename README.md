# Rodokmen s Claude Code – know-how a tři skilly k pluginu rodokmen

![Strana knihy rodu „Požár v červnu 1888“: výřez obecní kroniky se zápisem o požáru, tabulka shořelých stavení, výklad kronikáře s citací a výřez indikační skici sousední vsi z roku 1841 s číslovanými poli](docs/kniha-strana-pozaru.jpg)

Zkušenosti z měsíce intenzivní stavby rodokmenu z matrik s Claude Code a tři skilly, které doplňují veřejný plugin
[rodokmen od J. Šaršona](https://github.com/sarsonj/rodokmen-skill). Plugin vás provede od rodinných vzpomínek přes matriky
k rodinnému webu. Tady je to, co jsme k němu dopsali a co jsme se při práci naučili. Většina platí pro každý rodokmen z matrik:
jak poznat, čemu ve stromu věřit, jak kontrolovat čtení starého písma, jak nechat agenta pracovat přes noc, jak přepsat a vytěžit
vyprávění rodiny a jak z toho vysázet knihu. Jednou z částí jsou i Slovensko, bývalé Uhry a vystěhovalci do USA.

**Bez pluginu rodokmen skill `rodokmen-jistota` nedává smysl. Začněte jím.** Skilly `rodokmen-kniha` a `rodokmen-rozhovory`
fungují i samostatně.

**Autor:** Marek Adamkovič · **Stav:** verze 1.0.0, 1. 12. 2026 · vyzkoušeno s pluginem rodokmen 0.7.0–0.10.2

> **Než začnete**
>
> Umělá inteligence staré písmo čte s chybami. V našem měření na 65 údajích potvrzených jiným zápisem měl nejlepší čtenář
> správně 94 % a další dva 72 % a 58 % ([měření](<znalosti/genealogie/rodokmen/cteni-a-ocr.md>)). Tři čtení téhož výřezu se navíc umějí splést stejně.
> Většina toho, co tu najdete, proto řeší kontrolu: čemu ve stromu věřit a jak poznat, že se čtení spletlo.
> Genealoga to nenahrazuje a za správnost rodokmenu ručíte vy.

## Tři skilly

| Skill | Co umí | Co potřebuje | Kde začít |
|---|---|---|---|
| `rodokmen-jistota` | stav a úroveň jistoty 1–7 u každého údaje, čtení naslepo, zadání kritika, kontrola návaznosti stromu, noční běh, „není“ až po druhé cestě, žádosti úřadům, uherské a slovenské matriky | plugin rodokmen, Python 3.9+, bash | [`skills/rodokmen-jistota/README.md`](<skills/rodokmen-jistota/README.md>) |
| `rodokmen-kniha` | pravidla psaní knihy rodu (zajímavosti, vojáci, povolání, vztahy, kotvy), zadání pro pisatele kapitoly a kontrolní seznam kritika, sazba A4 v Typstu s měřením PDF | na sazbu Typst 0.15+, Python 3.9+ a `pdftotext`; plugin rodokmen není nutný | [`skills/rodokmen-kniha/README.md`](<skills/rodokmen-kniha/README.md>) |
| `rodokmen-rozhovory` | přepis nahrávky rozhovoru s rodinou se jmény mluvčích podle otisku hlasu, banka hlasů, opravy jmen, jedna stránka ke kontrole | Mac s Apple Silicon na lokální přepis, `ffmpeg`, Python 3.10+ ve dvou prostředích, účet na Hugging Face pro model rozdělení mluvčích | [`skills/rodokmen-rozhovory/README.md`](<skills/rodokmen-rozhovory/README.md>) |

Shody s cizími stromy na MyHeritage vlastní skill nemají. Postup je popsaný v textu s varováním o podmínkách služby
([`myheritage-shody.md`](<znalosti/genealogie/rodokmen/myheritage-shody.md>)); skill `rodokmen-jistota` k němu nese dva skripty
pro čtení stránek shod v prohlížeči jako doklad cesty, kterou jsme zkusili. Podmínky MyHeritage skripty zakazují; použít je
rozhoduje uživatel na vlastní riziko ([`scripts/myheritage/README.md`](<skills/rodokmen-jistota/scripts/myheritage/README.md>)).

## Co tu najdete podle toho, co řešíte

| Řešíte | Začněte tady |
|---|---|
| otázku, čemu ve stromu věřit | [jistota a kontrola](<znalosti/genealogie/rodokmen/jistota-a-kontrola.md>): sedm úrovní jistoty, čtení naslepo, kritik; skill [`rodokmen-jistota`](<skills/rodokmen-jistota/SKILL.md>) |
| staré písmo, které modely čtou s chybami | [čtení a OCR](<znalosti/genealogie/rodokmen/cteni-a-ocr.md>): co který model umí a kde se plete; [čtení zápisu](<skills/rodokmen-jistota/reference/cteni-zapisu.md>) |
| kde hledat dál, když matriky nestačí | [postup](<znalosti/genealogie/rodokmen/postup.md>), [archivy v Česku a na Slovensku](<znalosti/genealogie/rodokmen/archivy-cesko-slovensko.md>), [doplňkové kolo](<skills/rodokmen-jistota/reference/doplnkove-kolo.md>): sčítání, mapy, kroniky, tisk, legie |
| agenta, který pracuje přes noc bez vás | [kontrolní seznam nočního běhu](<skills/rodokmen-jistota/reference/nocni-beh.md>) |
| tvrzení „v archivu to není“ | [negativ platí až po druhé cestě](<skills/rodokmen-jistota/reference/negativ-a-opakovani.md>) |
| vyprávění babičky nahrané na telefon nebo diktafon | skill [`rodokmen-rozhovory`](<skills/rodokmen-rozhovory/README.md>) na přepis se jmény mluvčích, [rozhovory s rodinou a nahrávky](<znalosti/genealogie/rodokmen/rozhovory-s-rodinou-nahravky.md>), [fakta z nahrávek do stromu](<skills/rodokmen-jistota/reference/fakta-z-nahravek.md>) |
| návrhy shod z cizích stromů | [shody na MyHeritage](<znalosti/genealogie/rodokmen/myheritage-shody.md>) |
| knihu rodu pro rodinu | skill [`rodokmen-kniha`](<skills/rodokmen-kniha/README.md>), [psaní knihy](<znalosti/genealogie/rodokmen/kniha-rodu.md>), [šablona sazby](<skills/rodokmen-kniha/sazba/>), [čeština vyprávění](<skills/rodokmen-kniha/reference/cestina-vypraveni.md>) |
| žádost na matriční úřad o mladší zápis | [žádosti úřadům](<skills/rodokmen-jistota/reference/zadosti-uradum.md>) |
| dobu, ve které předci žili | [doba, povolání a vojáci](<znalosti/genealogie/rodokmen/kontext-doby-a-vojaci.md>) |
| předky na Slovensku nebo v bývalých Uhrách | [čtení uherských matrik](<znalosti/genealogie/rodokmen/cteni-uherskych-matrik.md>): latinské, maďarské a řeckokatolické zápisy |
| příbuzné, kteří odjeli do Ameriky | [vystěhovalci a lodní seznamy](<znalosti/genealogie/rodokmen/usa-vystehovalci-a-lode.md>) |
| chuť poučit se z cizích chyb | [chyby a poučení](<znalosti/genealogie/rodokmen/chyby-a-pouceni.md>) |

## Instalace

**Pluginem.** V Claude Code napište:

```
/plugin marketplace add sarsonj/rodokmen-skill
/plugin install rodokmen@rodokmen-skill
/plugin marketplace add adamkovicmarek/rodokmen-knowhow
/plugin install rodokmen-knowhow@rodokmen-knowhow
```

První dva řádky přidají plugin rodokmen, další dva tyto tři skilly. Skilly se pak jmenují `rodokmen-knowhow:rodokmen-jistota`,
`rodokmen-knowhow:rodokmen-kniha` a `rodokmen-knowhow:rodokmen-rozhovory`. Aktualizace: `/plugin marketplace update rodokmen-knowhow`
a znovu instalace nebo aktualizace pluginu v nabídce `/plugin`.

**Kopií jedné složky.** V terminálu, třeba pro `rodokmen-jistota`:

```
git clone https://github.com/adamkovicmarek/rodokmen-knowhow.git
mkdir -p ~/.claude/skills
cp -R rodokmen-knowhow/skills/rodokmen-jistota ~/.claude/skills/
bash ~/.claude/skills/rodokmen-jistota/scripts/selftest.sh
```

U ostatních skillů napište místo `rodokmen-jistota` jejich název; `rodokmen-rozhovory` potřebuje před kontrolou proměnnou
`PYTHON` s Pythonem svého prostředí přepisu (postup v [jeho README](<skills/rodokmen-rozhovory/README.md>)). Poslední řádek kontroly:

| Skill | Poslední řádek kontroly |
|---|---|
| `rodokmen-jistota` | `SELFTEST PROŠEL (14 kontrol)` |
| `rodokmen-kniha` | `SELFTEST PROŠEL (5 kontrol)`; bez Typstu nebo `pdftotext` kontrola sazbu přeskočí a počet je nižší (bez Typstu 3) |
| `rodokmen-rozhovory` | `SELFTEST PROŠEL (<N> testů)`, kde `<N>` je počet testů skillu |

Pak Claude Code restartujte. Při opakované instalaci starou složku skillu v `~/.claude/skills/` nejdřív smažte: `cp -R` přepíše
jen soubory, které nová verze má, a soubory, které z ní zmizely, nechá ležet.
Do 30. 11. 2026 se skill jmenoval `rodokmen-sk`; kdo má z první verze složku `rodokmen-sk`, smaže ji a zkopíruje `rodokmen-jistota`.

**Pak otevřete Claude Code ve složce svého rodokmenu** a napište třeba:

> Pokračuj v rodokmenu a použij i skill rodokmen-jistota. U každého nového údaje chci vidět, jak je jistý.

Další věty, na které skill slyší: „ověř čtení zápisu“, „zkontroluj strom“, „jak jisté jsou údaje u pradědy“, „připrav noční běh“.

Nechcete nic instalovat? Texty ve složce [`znalosti`](<znalosti/genealogie/rodokmen/README.md>) se dají číst samostatně, jako návod.

## Jak může vypadat kniha rodu

<p>
<img src="docs/kniha-strana-rodu.jpg" width="32%" alt="Strana rodu Lelků z Vřesníku: chalupa č. 26, stromek rodu od roku 1768, citace ze zápisu sňatku z roku 1792 a rodinný list">
<img src="docs/kniha-strana-pluku.jpg" width="32%" alt="Strana pěšího pluku 74: služební list vojáka, mapa cesty pluku na srbskou frontu a výřez matriky zemřelých pluku z roku 1915">
<img src="docs/kniha-strana-svatby.jpg" width="32%" alt="Strana o svatbě v červenci 1792: výřez zápisu z knihy oddaných, výklad skupin sloupců zápisu, citace podpisu kněze a výřez vojenské mapy vsi z let 1842–1852">
</p>

Patnáct stran ukázky je ve složce [`ukazka-podoby`](<znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/>)
([PDF](<znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/ukazka-podoby.pdf>)). Šablona sazby pro Typst se skripty je ve skillu
[`rodokmen-kniha`](<skills/rodokmen-kniha/sazba/>); pravidla, podle kterých se strany skládají (výřez pramene, citace, rámeček,
mapa a znaky států s roky platnosti), jsou v [psaní knihy](<znalosti/genealogie/rodokmen/kniha-rodu.md>).

## Co umí a co ne

- **Umí:** vést u každého údaje stav a úroveň jistoty, pustit druhé čtení naslepo, zadat kritika, hlídat návaznost
  stromu skriptem, vytěžit nahrávku rozhovoru, připravit žádost na matriční úřad a číst uherské a slovenské matriky
  (`rodokmen-jistota`); napsat a vysázet kapitolu knihy rodu a změřit hotové PDF (`rodokmen-kniha`); přepsat rozhovor s rodinou
  se jmény mluvčích v počítači uživatele, bez odesílání zvuku (`rodokmen-rozhovory`).
- **Neumí:** `rodokmen-jistota` nic bez pluginu rodokmen. Nenahradí genealoga. Nepřečte knihy, které archiv nemá online.
- **Kniha:** šablona Typst je starší než ukázka podoby knihy a její řád prvků zatím nenese. Tisk jsme jen zkoumali, export pro
  tiskárnu jsme nezkoušeli a celá kniha podle těchto pravidel zatím napsaná ani vytištěná není.
- **Rozhovory:** lokální přepis běží jen na počítači Apple Silicon (jinde jde dodat soubor slov z jiného přepisovače). Cesta
  z telefonu je vyzkoušená na pětiminutovém výřezu jedné nahrávky, ne změřená; přesnost textu ani mluvčích jsme na ní neměřili.
- **Počítejte s časem.** U nás to byl měsíc večerů a nocí a nejvíc času spolklo ověřování, ne hledání.
- **Některé archivy strojové čtení omezují nebo zakazují** a nasazují ochranu proti robotům. Čtěte oddíl o podmínkách níž.

## Co tu je

| Složka | Co v ní je |
|---|---|
| [`skills/`](skills/) | tři skilly pro Claude Code: `rodokmen-jistota`, `rodokmen-kniha`, `rodokmen-rozhovory`; každý s README, postupem, skripty a kontrolou `scripts/selftest.sh` |
| [`znalosti/genealogie/rodokmen/`](znalosti/genealogie/rodokmen/) | texty: postup, chyby a poučení, jistota a kontrola, archivy, čtení a OCR, uherské matriky, shody na MyHeritage, rozhovory s rodinou, data a web, kniha rodu, karty doby (obce, povolání, vojenské útvary) |
| [`znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/`](znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby/) | ukázka podoby knihy: patnáct stran v HTML a PDF a původ obrázků |
| [`docs/`](docs/) | obrázky úvodní stránky: čtyři strany ukázky podoby knihy vykreslené z jejího PDF |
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
z doby kolem roku 1913 a stranu o domě, který je v rodině od roku 1877. Jména žijících lidí ani jejich údaje nenese; řádek
„cesta k autorovi“ je šablona bez jmen.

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

Marek Adamkovič

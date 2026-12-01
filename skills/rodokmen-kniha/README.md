# rodokmen-kniha

Claude Code skill na **psaní, kontrolu a sazbu tištěné knihy rodu** z dat rodokmenu. Vznikl při přípravě knihy z rodokmenu
postaveného pluginem [rodokmen](https://github.com/sarsonj/rodokmen-skill) od J. Šaršona; pravidla psaní a šablona sazby fungují
i bez něj, pokud máš osoby, zápisy s přepisem a karty doby v jiné podobě. Příklady jmen a obcí jsou historické (zápisy starší
100 let) nebo vymyšlené.

## Co umí

- **zajímavosti** – definice, čtyři místa v knize (hlavní text, postranní sloupec, příloha Co hledáme, vynechat) a třídění
  v pěti otázkách;
- **vojáci** – devítibodová osnova (od útvaru v celé hierarchii po doklady pro tisk) a pravidlo, že co nemáme, text řekne jednou větou;
- **povolání a stavy** – původní tvar ze zápisu, překlad a výklad ve třech délkách, výklad doby jen z karty s pramenem;
- **vztah, jména, poznámky a obrázky** – vztah k autorovi z čísla osoby, jména podle zápisu, nejistota do písmenné poznámky,
  obrázek čitelný nebo žádný;
- **kotvy v rukopisu** – čísla osob a klíče zápisů u každého odstavce, aby šlo po změně dat najít odstavce k přepsání;
- **zadání pro pisatele kapitoly a kontrolní seznam kritika** (`reference/zadani-pisatele-kapitoly.md`);
- **pravidla češtiny vyprávění** (`reference/cestina-vypraveni.md`);
- **sazba v Typstu** – šablona A4 (hlavní sloupec 120 mm, postranní 42 mm na glosy, obrázky přes 170 mm) s řádem prvků
  z [ukázky podoby](https://github.com/adamkovicmarek/rodokmen-knowhow/tree/main/znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby)
  (jeden druh rámečku, jedna podoba citace, glosy s heslem, koncová viněta, barva podle rodu), převod rukopisu z Markdownu,
  měření hotového PDF včetně linek, výplní a barev a ukázka o šesti stranách se smyšleným rodem, která použije každý prvek
  šablony (`sazba/`);
- **kontrola znaků** – skript projde znaky v rukopisu proti evidenci (platnost od–do, území, původ, „nepoužívat, protože“)
  a hlásí znak mimo evidenci, zakázaný znak, rok v popisku mimo platnost, znak mimo období kapitoly nebo části, znak platný
  jen část období bez let v popisku a dva znaky téhož místa (`sazba/kontrola_znaku.py`, vzor evidence `sazba/znaky-vzor.json`).

## Co neumí

- Nehledá v matrikách a nezapisuje nálezy – to dělá plugin rodokmen a skill `rodokmen-jistota`.
- Nepřepisuje rozhovory s rodinou – to dělá skill `rodokmen-rozhovory`.
- **Šablona nenese celý řád ukázky podoby.** Stromek větve, řadu znaků států na začátku části, přehledovou stranu znaků a stranu
  „Jak knihu číst“ zatím nemá – ty se sázejí ručně. Iniciála je zvýšená (stojí na prvním řádku), ne zapuštěná do dvou řádků
  jako v HTML ukázce. Chybí také nápis „Část druhá“ s roky nad mapou části, popisek pod mapou části, větší jména manželů
  v rodinném listu, jméno rodu v záhlaví každé strany (šablona ho má jen na liché) a heslo na začátku popisku obrázku.
  Šablona se předělává, aby co nejvěrněji odpovídala ukázce podoby; dnešní podoba je přechodná.
- **Tisk jsme jen zkoumali, nic neobjednali.** Export pro tiskárnu (PDF/X, CMYK, spadávka, hřbet obálky) jsme nezkoušeli;
  ceny a lhůty z průzkumu jsou ve znalostech
  ([znalosti/kniha-rodu.md](znalosti/kniha-rodu.md), oddíl Tisk).
- Celá kniha podle těchto pravidel zatím napsaná ani vytištěná není.
- Nic necommituje, neposílá ani nepublikuje. Soukromí rodiny (žijící osoby, citlivé údaje) řeší povinný krok v `SKILL.md` – otázka
  uživateli před psaním a před tiskem, ne technická zábrana.

## Požadavky

- Claude Code.
- Pro sazbu: [Typst](https://typst.app) 0.15 nebo novější (příkazová řádka; na Macu `brew install typst`), Python 3.9+
  (jen standardní knihovna), `pdftotext`, `pdfinfo` a `pdftocairo` z balíku poppler (na Macu `brew install poppler`;
  `pdftocairo` převádí PDF na SVG pro měření linek, výplní a barev) a písmo Libertinus Serif
  (Typst ho má vestavěné; jinak [alerque/libertinus](https://github.com/alerque/libertinus)).
- Pro kontrolu znaků jen Python 3.9+ (standardní knihovna); Typst ani poppler nepotřebuje.
- Doporučený cizí skill pro jazyk Typstu: [lucifer1004/claude-skill-typst](https://github.com/lucifer1004/claude-skill-typst)
  (jen odkaz, nepřibalujeme ho).

Vyzkoušeno s Typstem 0.15.1 a Pythonem 3.9 na macOS.

## Instalace

Pluginem (skill se pak jmenuje `rodokmen-knowhow:rodokmen-kniha`):

```
/plugin marketplace add sarsonj/rodokmen-skill
/plugin install rodokmen@rodokmen-skill
/plugin marketplace add adamkovicmarek/rodokmen-knowhow
/plugin install rodokmen-knowhow@rodokmen-knowhow
```

První dva řádky přidají plugin rodokmen; pro samotnou knihu nejsou nutné. Aktualizace: v Claude Code
`/plugin marketplace update rodokmen-knowhow`, pak v terminálu `claude plugin update rodokmen-knowhow@rodokmen-knowhow`
a restart Claude Code; automatickou aktualizaci zapneš v `/plugin` → Marketplaces. Podrobně úvodní README repozitáře,
odstavec Aktualizace.

Kopií jedné složky:

```
git clone https://github.com/adamkovicmarek/rodokmen-knowhow.git
mkdir -p ~/.claude/skills
cp -R rodokmen-knowhow/skills/rodokmen-kniha ~/.claude/skills/
bash ~/.claude/skills/rodokmen-kniha/scripts/selftest.sh
```

## Kontrola, že vše běží

```
bash <SKILL_DIR>/scripts/selftest.sh
```

`<SKILL_DIR>` je složka skillu (po instalaci pluginem leží jinde než v `~/.claude/skills/`). Kontrola přeloží skripty, převede
ukázkový rukopis, ve zkopírované složce v dočasném adresáři vysází ukázku a změří PDF, pustí testy sazby (`sazba/test_sazba.py`),
zkontroluje znaky ukázky proti vzoru evidence, ověří písmo a odkazy v návodech. Do složky skillu nic nezapisuje. Očekávaný
poslední řádek:

```
SELFTEST PROŠEL (8 kontrol)
```

Bez Typstu, `pdftotext` nebo `pdftocairo` kontrola sazbu přeskočí (řádek `PŘESKOČENO sazba – …`), testy sazby pustí jen převod
značek a kontrolu znaků a počet kontrol v posledním řádku je nižší (bez Typstu 6). Nainstaluj, co chybí (oddíl Požadavky), a pusť ji znovu.

## První zpráva agentovi

V projektu rodokmenu: „Načti skill rodokmen-kniha. Chci z rodokmenu udělat knihu rodu pro rodinu – začni dohodou o rozsahu,
formátu a soukromí.“ Na sazbu hotové kapitoly: „Vysázej kapitolu `kapitoly/1.md` podle skillu rodokmen-kniha a změř PDF.“

## Soubory

| Soubor | K čemu |
|---|---|
| [`SKILL.md`](SKILL.md) | postup v sedmi krocích, zajímavosti, vojáci, povolání, vztahy, kotvy, sazba, časté chyby |
| [`reference/cestina-vypraveni.md`](reference/cestina-vypraveni.md) | pravidla češtiny pro text knihy, hesla a karty doby |
| [`reference/zadani-pisatele-kapitoly.md`](reference/zadani-pisatele-kapitoly.md) | zadání pro pisatele kapitoly a kontrolní seznam kritika |
| [`sazba/sablona.typ`](sazba/sablona.typ) | rozvržení A4 a prvky řádu podoby: kapitola, citace, rámeček, rodinný list, glosy, viněta, část, cesta, osa, znak; barvy rodů |
| [`sazba/vineta.svg`](sazba/vineta.svg) | koncová viněta (dvě zúžené linky), barvu dává šablona |
| [`sazba/md_na_typst.py`](sazba/md_na_typst.py) | převod rukopisu (Markdown se značkami) na Typst |
| [`sazba/mereni.py`](sazba/mereni.py) | měření hotového PDF: písmo, přetékání, glosy a obrázky; rámečky, výplně, síla linek a barvy |
| [`sazba/kontrola_znaku.py`](sazba/kontrola_znaku.py) | kontrola znaků v rukopisu proti evidenci (šest pravidel; období z hlavičky `obdobi:` kapitoly nebo z názvu části) |
| [`sazba/znaky-vzor.json`](sazba/znaky-vzor.json) | vzor evidence znaků: smyšlený znak ukázky a dva historické znaky, jeden s důvodem „nepoužívat“ |
| [`sazba/test_sazba.py`](sazba/test_sazba.py), `sazba/test_data/` | testy značek, měření a kontroly znaků; rukopis dřívější ukázky z 1. 12. 2026 a jeho převod před řádem prvků |
| [`sazba/sestav.sh`](sazba/sestav.sh) | celý běh jedním příkazem; spouštět jen v kopii složky `sazba/` |
| [`sazba/ukazka.md`](sazba/ukazka.md), [`sazba/ukazka.typ`](sazba/ukazka.typ), [`sazba/ukazka.pdf`](sazba/ukazka.pdf) | ukázkový rukopis (smyšlený rod chalupníků 1780–1848, šest stran A4 s každým prvkem šablony), hlavní soubor a výsledek |
| [`sazba/ukazka-obr/`](sazba/ukazka-obr/) | obrázky ukázky: schéma monarchie a schematická mapa smyšleného panství, smyšlený znak městyse, znak rodu do viněty |
| [`sazba/PUVOD-OBRAZKU.md`](sazba/PUVOD-OBRAZKU.md) | původ a licence obrázků ukázky |
| [`sazba/zastupny-obrazek.png`](sazba/zastupny-obrazek.png) | šedý obdélník místo skenu matriky |
| `sazba/ukazka-kapitola.typ` | generovaný převodem, needitovat |
| [`scripts/selftest.sh`](scripts/selftest.sh) | kontrola skillu |

Zkušenosti, čísla a srovnání cest sazby:
[znalosti/kniha-rodu.md](znalosti/kniha-rodu.md).

## Licence

Texty (`SKILL.md`, `README.md`, `reference/`, ukázkový rukopis) CC BY 4.0; skripty a šablona sazby (`scripts/`, `sazba/*.py`,
`sazba/*.sh`, `sazba/*.typ`, `sazba/vineta.svg`, `sazba/ukazka-obr/`, `sazba/zastupny-obrazek.png`) MIT.

Garant: @adamkovicmarek.

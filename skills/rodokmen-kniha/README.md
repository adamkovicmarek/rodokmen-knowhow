# rodokmen-kniha

Claude Code skill na **psaní, kontrolu a sazbu tištěné knihy rodu** z dat rodokmenu. Vznikl při přípravě knihy z rodokmenu
postaveného pluginem [rodokmen](https://github.com/sarsonj/rodokmen-skill) od J. Šaršona; pravidla psaní a šablona sazby fungují
i bez něj, pokud máš osoby, zápisy s přepisem a karty doby v jiné podobě. Příklady jmen a obcí jsou historické (zápisy starší
100 let) nebo vymyšlené.

## Co umí

- **zajímavosti** – definice, čtyři místa v knize (hlavní text, postranní sloupec, příloha nebo rámeček Co hledáme, vynechat) a třídění
  v pěti otázkách;
- **vojáci** – devítibodová osnova (od útvaru v celé hierarchii po doklady pro tisk) a pravidlo, že co nemáme, text řekne jednou větou;
- **povolání a stavy** – původní tvar ze zápisu, překlad a výklad ve třech délkách, výklad doby jen z karty s pramenem;
- **vztah, jména, poznámky a obrázky** – vztah k osobě č. 1 z jejího čísla, jména podle zápisu, nejistota do písmenné poznámky,
  obrázek čitelný nebo žádný, nejmenší velikost podle druhu obrazu;
- **kontrola faktů** – skript porovná text kapitoly s listem faktů a vypíše každé číslo, datum, jméno, místo a citaci navíc
  (`scripts/kontrola_faktu.py`, vzor v `scripts/priklad-faktu/`);
- **kotvy v rukopisu** – čísla osob a klíče zápisů u každého odstavce, aby šlo po změně dat najít odstavce k přepsání;
- **zadání pro pisatele kapitoly, kontrolní seznam kritika a kontrolní seznam celé knihy** (`reference/zadani-pisatele-kapitoly.md`);
- **pravidla češtiny vyprávění** (`reference/cestina-vypraveni.md`);
- **sazba v Typstu** – šablona A4 nebo fotoknihy 21 × 28 cm se spadávkou (hlavní sloupec 120 mm, postranní 42 mm na glosy, obrázky přes 170 mm), která sází podobu
  [ukázky podoby](https://github.com/adamkovicmarek/rodokmen-knowhow/tree/main/znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby):
  všech 15 stran ukázky je vysázených šablonou (`sazba/ukazka.md` → `sazba/ukazka.pdf`) a srovnaných se vzorem strana po
  straně; rozdíly jsou v zalomení řádků a z nich svislé posuny obsahu o několik milimetrů, popisek jednoho znaku má navíc
  rok platnosti. Vzor navíc jmenuje autora a vztah předků k němu („Markova prababička“, řádek „Cesta k Markovi“); ukázka šablony
  má na těch místech obecné tvary, které si přepíšete na svoje (strany 58, 61, 88, 112 a 121). Převod rukopisu z Markdownu stranu po straně, měření hotového PDF (písmo,
  přetékání, linky, výplně, barvy). Na Macu sází písmy ukázky (Iowan Old Style, Hoefler Text, Apple Symbols), jinde volně
  šiřitelným Libertinus Serif (`sazba/`);
- **kontrola znaků** – skript projde znaky v rukopisu proti evidenci (platnost od–do, území, původ, „nepoužívat, protože“)
  a hlásí znak mimo evidenci, zakázaný znak, rok v popisku mimo platnost, znak mimo období kapitoly nebo části, znak platný
  jen část období bez let v popisku a dva znaky téhož místa (`sazba/kontrola_znaku.py`, vzor evidence `sazba/znaky-vzor.json`).

## Co neumí

- Nehledá v matrikách a nezapisuje nálezy – to dělá plugin rodokmen a skill `rodokmen-jistota`.
- Nepřepisuje rozhovory s rodinou – to dělá skill `rodokmen-rozhovory`.
- **Strany se rozvrhují v rukopisu.** Každá strana je blok pevné výšky; co na ní stojí, říká rukopis (`---` = další strana)
  a přetečení hlásí měření. Automatický tok textu přes strany, rejstřík a export pro tiskárnu šablona nemá. Bez písem
  z Macu se zalomení řádků od ukázky podoby mírně liší.
- **Tisk jsme jen zkoumali, nic neobjednali.** Export pro tiskárnu (PDF/X, CMYK, hřbet obálky) jsme nezkoušeli, formát fotoknihy jsme vysázeli, ale nevytiskli;
  šablona sází na bílý papír a meze pro čáry, drobné písmo a kontrast máme z návodů tiskáren, ne z vlastního výtisku.
  Ceny a lhůty z průzkumu a tyto meze jsou ve znalostech
  ([znalosti/kniha-rodu.md](znalosti/kniha-rodu.md), oddíl Tisk).
- Naše kniha podle těchto pravidel zatím napsaná ani vytištěná není. První celou zkušební knihu podle šablony sestavil Michal
  ([krutis](https://github.com/krutis)); co se na ní ukázalo, je v pravidlech označené.
- Nic necommituje, neposílá ani nepublikuje. Soukromí rodiny (žijící osoby, citlivé údaje) řeší povinný krok v `SKILL.md` – otázka
  uživateli před psaním a před tiskem, ne technická zábrana.

## Požadavky

- Claude Code.
- Pro sazbu: [Typst](https://typst.app) 0.15 nebo novější (příkazová řádka; na Macu `brew install typst`), Python 3.9+
  (jen standardní knihovna), `pdftotext`, `pdfinfo`, `pdffonts` a `pdftocairo` z balíku poppler (na Macu `brew install poppler`;
  `pdftocairo` převádí PDF na SVG pro měření linek, výplní a barev). Písma: na Macu Iowan Old Style, Hoefler Text a Apple
  Symbols ze systému; když chybí, `sestav.sh` to řekne a sází písmem Libertinus Serif
  (Typst ho má vestavěné; jinak [alerque/libertinus](https://github.com/alerque/libertinus)). Písma se nepřibalují.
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
zkontroluje znaky ukázky proti vzoru evidence, vysází nové prvky a formát fotoknihy, pustí kontrolu faktů na vzoru s úmyslnou chybou, ověří písmo a odkazy v návodech. Do složky skillu nic nezapisuje. Očekávaný
poslední řádek:

```
SELFTEST PROŠEL (12 kontrol)
```

Bez Typstu, `pdftotext` nebo `pdftocairo` kontrola sazbu přeskočí (řádek `PŘESKOČENO sazba – …`), testy sazby pustí jen převod
značek a kontrolu znaků a počet kontrol v posledním řádku je nižší (bez Typstu 9). Nainstaluj, co chybí (oddíl Požadavky), a pusť ji znovu.

## První zpráva agentovi

V projektu rodokmenu: „Načti skill rodokmen-kniha. Chci z rodokmenu udělat knihu rodu pro rodinu – začni dohodou o rozsahu,
formátu a soukromí.“ Na sazbu hotové kapitoly: „Vysázej kapitolu `kapitoly/1.md` podle skillu rodokmen-kniha a změř PDF.“

## Soubory

| Soubor | K čemu |
|---|---|
| [`SKILL.md`](SKILL.md) | postup v sedmi krocích, zajímavosti, vojáci, povolání, vztahy, kotvy, sazba, časté chyby |
| [`reference/cestina-vypraveni.md`](reference/cestina-vypraveni.md) | pravidla češtiny pro text knihy, hesla a karty doby |
| [`reference/zadani-pisatele-kapitoly.md`](reference/zadani-pisatele-kapitoly.md) | zadání pro pisatele kapitoly, kontrolní seznam kritika a kontrolní seznam celé knihy |
| [`sazba/sablona.typ`](sazba/sablona.typ) | rozvržení A4 nebo fotoknihy (`--input format=fotokniha`) a prvky ukázky podoby: strana, záhlaví, kapitola, iniciála, citace, rámeček, rodinný list, glosy, stromek, osa, mapa se špendlíky, část, znaky, viněta, barvy rodů; navíc letopis, řady fotek a obraz přes stranu |
| [`sazba/vineta.svg`](sazba/vineta.svg) | koncová viněta (dvě zúžené linky), barvu dává šablona |
| [`sazba/md_na_typst.py`](sazba/md_na_typst.py) | převod rukopisu (Markdown se značkami) na Typst, stranu po straně |
| [`sazba/mereni.py`](sazba/mereni.py) | měření hotového PDF: písmo, velikost textu, přetékání slov i obrázků, čísla stran; rámečky, výplně, síla linek a barvy |
| [`sazba/kontrola_znaku.py`](sazba/kontrola_znaku.py) | kontrola znaků v rukopisu proti evidenci (šest pravidel; období z hlavičky `obdobi:` kapitoly nebo z `leta:` části) |
| [`sazba/znaky-vzor.json`](sazba/znaky-vzor.json) | vzor evidence znaků ukázky: historické znaky s platností, jeden s důvodem „nepoužívat“ |
| [`sazba/test_sazba.py`](sazba/test_sazba.py) | testy značek, měření a kontroly znaků |
| `sazba/test_data/` | dřívější ukázkový rukopis se smyšleným rodem (vzor věty o vojákovi v `SKILL.md`); testy ho nepoužívají |
| [`sazba/sestav.sh`](sazba/sestav.sh) | celý běh jedním příkazem (volba písma, převod, sazba, měření); formát `FORMAT=a4` (výchozí) nebo `FORMAT=fotokniha`; spouštět jen v kopii složky `sazba/` |
| [`sazba/ukazka.md`](sazba/ukazka.md), [`sazba/ukazka.typ`](sazba/ukazka.typ), [`sazba/ukazka.pdf`](sazba/ukazka.pdf) | ukázkový rukopis (15 stran ukázky podoby, osoby z 18.–20. století), hlavní soubor a výsledek |
| [`sazba/ukazka-obr/`](sazba/ukazka-obr/) | obrázky ukázky převzaté z ukázky podoby: mapy, výřezy z pramenů, fotografie, znaky, ikony |
| [`sazba/PUVOD-OBRAZKU.md`](sazba/PUVOD-OBRAZKU.md) | původ a licence obrázků ukázky |
| [`sazba/zastupny-obrazek.png`](sazba/zastupny-obrazek.png) | šedý obdélník místo skenu matriky |
| `sazba/ukazka-kapitola.typ` | generovaný převodem, needitovat |
| [`sazba/stromky/`](sazba/stromky/README.md) | galerie čtrnácti podob stromku příbuzenství na vymyšlené rodině (`galerie.html`), skripty, které osm z nich kreslí jako SVG, a šest předloh od jiných modelů |
| [`scripts/kontrola_faktu.py`](scripts/kontrola_faktu.py), [`scripts/priklad-faktu/`](scripts/priklad-faktu/) | kontrola textu proti listu faktů a vzor listu a textu s jednou chybou (vymyšlená rodina) |
| [`scripts/selftest.sh`](scripts/selftest.sh) | kontrola skillu |

Zkušenosti, čísla a srovnání cest sazby:
[znalosti/kniha-rodu.md](znalosti/kniha-rodu.md).

## Licence

Texty (`SKILL.md`, `README.md`, `reference/`, ukázkový rukopis) CC BY 4.0; skripty a šablona sazby (`scripts/`, `sazba/*.py`,
`sazba/*.sh`, `sazba/*.typ`, `sazba/vineta.svg`, `sazba/zastupny-obrazek.png`, `sazba/stromky/*.py`) MIT; galerie stromků
(`sazba/stromky/galerie.html`, `README.md` a předlohy v `sazba/stromky/predlohy/`, které na naše zadání nakreslily modely) CC BY 4.0. Obrázky v `sazba/ukazka-obr/` pod licencí
repozitáře nejsou – původ a podmínky každého jsou v [`sazba/PUVOD-OBRAZKU.md`](sazba/PUVOD-OBRAZKU.md).

Opravy a pravidla z první celé zkušební knihy: Michal (@krutis), návrh č. 1.

Garant: @adamkovicmarek.

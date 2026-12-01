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
- **sazba v Typstu** – šablona A4 (hlavní sloupec 120 mm, postranní 42 mm na glosy, obrázky přes 170 mm), převod rukopisu
  z Markdownu, měření hotového PDF a ukázková kapitola (`sazba/`).

## Co neumí

- Nehledá v matrikách a nezapisuje nálezy – to dělá plugin rodokmen a skill `rodokmen-jistota`.
- Nepřepisuje rozhovory s rodinou – to dělá skill `rodokmen-rozhovory`.
- **Šablona je starší než ukázka podoby knihy.** Nese rozvržení třetí zkušební sazby (33 stran A4 se dvěma kapitolami), ne celý
  řád prvků, který jsme vyladili na patnáctistránkové
  [ukázce podoby](https://github.com/adamkovicmarek/rodokmen-knowhow/tree/main/znalosti/genealogie/rodokmen/kniha-sazba/ukazka-podoby)
  (jeden druh rámečku, jedna podoba citace, koncová viněta, barva podle rodu). Převod toho řádu do Typstu je další krok.
- **Tisk jsme jen zkoumali, nic neobjednali.** Export pro tiskárnu (PDF/X, CMYK, spadávka, hřbet obálky) jsme nezkoušeli;
  ceny a lhůty z průzkumu jsou ve znalostech
  ([kniha-rodu.md](https://github.com/adamkovicmarek/rodokmen-knowhow/blob/main/znalosti/genealogie/rodokmen/kniha-rodu.md), oddíl Tisk).
- Celá kniha podle těchto pravidel zatím napsaná ani vytištěná není.
- Nic necommituje, neposílá ani nepublikuje. Soukromí rodiny (žijící osoby, citlivé údaje) řeší povinný krok v `SKILL.md` – otázka
  uživateli před psaním a před tiskem, ne technická zábrana.

## Požadavky

- Claude Code.
- Pro sazbu: [Typst](https://typst.app) 0.15 nebo novější (příkazová řádka; na Macu `brew install typst`), Python 3.9+
  (jen standardní knihovna), `pdftotext` z balíku poppler (na Macu `brew install poppler`) a písmo Libertinus Serif
  (Typst ho má vestavěné; jinak [alerque/libertinus](https://github.com/alerque/libertinus)).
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

První dva řádky přidají plugin rodokmen; pro samotnou knihu nejsou nutné. Aktualizace: `/plugin marketplace update rodokmen-knowhow`
a znovu instalace nebo aktualizace pluginu v nabídce `/plugin`.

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

`<SKILL_DIR>` je složka skillu (po instalaci pluginem leží jinde než v `~/.claude/skills/`). Kontrola přeloží oba skripty, převede
ukázkový rukopis, ve zkopírované složce v dočasném adresáři vysází ukázku a změří PDF, ověří písmo a odkazy v návodech. Do složky
skillu nic nezapisuje. Očekávaný poslední řádek:

```
SELFTEST PROŠEL (5 kontrol)
```

Bez Typstu nebo `pdftotext` kontrola sazbu přeskočí (řádek `PŘESKOČENO sazba – …`) a počet kontrol v posledním řádku
je nižší (bez Typstu 3). Nainstaluj, co chybí (oddíl Požadavky), a pusť ji znovu.

## První zpráva agentovi

V projektu rodokmenu: „Načti skill rodokmen-kniha. Chci z rodokmenu udělat knihu rodu pro rodinu – začni dohodou o rozsahu,
formátu a soukromí.“ Na sazbu hotové kapitoly: „Vysázej kapitolu `kapitoly/1.md` podle skillu rodokmen-kniha a změř PDF.“

## Soubory

| Soubor | K čemu |
|---|---|
| [`SKILL.md`](SKILL.md) | postup v sedmi krocích, zajímavosti, vojáci, povolání, vztahy, kotvy, sazba, časté chyby |
| [`reference/cestina-vypraveni.md`](reference/cestina-vypraveni.md) | pravidla češtiny pro text knihy, hesla a karty doby |
| [`reference/zadani-pisatele-kapitoly.md`](reference/zadani-pisatele-kapitoly.md) | zadání pro pisatele kapitoly a kontrolní seznam kritika |
| [`sazba/sablona.typ`](sazba/sablona.typ) | rozvržení A4: sloupce, glosy, plovoucí obrázky, poznámky písmeny, záhlaví, nadpisy |
| [`sazba/md_na_typst.py`](sazba/md_na_typst.py) | převod rukopisu (Markdown se značkami) na Typst |
| [`sazba/mereni.py`](sazba/mereni.py) | měření hotového PDF: písmo, přetékání, glosy a obrázky |
| [`sazba/sestav.sh`](sazba/sestav.sh) | celý běh jedním příkazem; spouštět jen v kopii složky `sazba/` |
| [`sazba/ukazka.md`](sazba/ukazka.md), [`sazba/ukazka.typ`](sazba/ukazka.typ), [`sazba/ukazka.pdf`](sazba/ukazka.pdf) | ukázkový rukopis (poddaní a vojáci před rokem 1850), hlavní soubor a výsledek |
| [`sazba/zastupny-obrazek.png`](sazba/zastupny-obrazek.png) | šedý obdélník místo skenu matriky |
| `sazba/ukazka-kapitola.typ` | generovaný převodem, needitovat |
| [`scripts/selftest.sh`](scripts/selftest.sh) | kontrola skillu |

Zkušenosti, čísla a srovnání cest sazby:
[znalosti/genealogie/rodokmen/kniha-rodu.md](https://github.com/adamkovicmarek/rodokmen-knowhow/blob/main/znalosti/genealogie/rodokmen/kniha-rodu.md).

## Licence

Texty (`SKILL.md`, `README.md`, `reference/`, ukázkový rukopis) CC BY 4.0; skripty a šablona sazby (`scripts/`, `sazba/*.py`,
`sazba/*.sh`, `sazba/*.typ`) MIT.

Garant: @adamkovicmarek.

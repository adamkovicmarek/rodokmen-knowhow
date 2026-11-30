# Sazba knihy rodu v Typstu – šablona a skripty

Šablona a skripty třetí zkušební sazby knihy rodu (18. 11. 2026, 33 stran A4 se dvěma kapitolami), přenesené beze změny
rozvržení; ukázková kapitola je kratší a místo skenů matrik má zástupný obrázek. Proč takhle a co jsme se naučili:
[`../kniha-rodu.md`](../kniha-rodu.md), oddíl Sazba.

## Ukázka podoby strany (30. 11. 2026)

Složka [`ukazka-podoby/`](ukazka-podoby/) nese patnáct stran A4 v HTML a v PDF (`ukazka-podoby.pdf`), na kterých jsme v patnácti kolech
ladili podobu knihy: jeden řád prvků podle [`../kniha-rodu.md`](../kniha-rodu.md), oddíl „Podoba strany – jeden řád prvků“.
Styly jsou v hlavičce souboru `index.html` (strana 210 × 297 mm, barva rodu v proměnné `--rod`); PDF vzniklo tiskem z prohlížeče
bez záhlaví a zápatí. **Šablona Typst v této složce ten řád zatím nenese** – je to rozvržení třetí zkušební sazby; převod řádu do
Typstu je další krok.

Co v ukázce je a není: strany jsou tak, jak je kniha nese, jen bez vztahu osob k autorovi knihy (řádek „cesta k autorovi“ je
šablona bez jmen) a bez stran s rodinou z druhé půle 20. století. Mapy, znaky států a měst, výřezy z matrik, kroniky a novin
a jedna strana s fotografiemi z rodinné krabice (kolem roku 1913) v ukázce jsou;
jejich původ a práva popisuje `ukazka-podoby/PUVOD-OBRAZKU.md` – nejsou pod licencí textů ani skriptů. Čísla stran odpovídají
rozvržení knihy, proto na sebe nenavazují. Znaky hlídá kontrola platnosti v čase i na území (stát podle karty obce, ne podle
dnešních hranic): v první verzi ukázky stál u vsi, která v letech 1938–1945 patřila Maďarsku, znak Slovenského státu.
Mapy `obr/mapa-*.svg` jsme nakreslili skriptem z hranic projektu
[aourednik/historical-basemaps](https://github.com/aourednik/historical-basemaps) (licence GPL-3.0, soubory `world_1914` a
`world_1920`); ty tři soubory se proto šíří pod stejnou licencí – původ nese komentář na začátku každého souboru a text licence
je v `ukazka-podoby/obr/COPYING`.

## Spuštění

Potřeba: [Typst](https://typst.app) 0.15 nebo novější (příkazová řádka, na Macu `brew install typst`), Python 3,
`pdftotext` z balíku poppler (`brew install poppler`) a písmo Libertinus Serif (Typst ho má vestavěné).

```bash
bash sestav.sh
```

Skript převede `ukazka.md` na `ukazka-kapitola.typ`, přeloží `ukazka.pdf`, vypíše polohy glos a obrázků a spustí měření.
Poslední řádek „Nic nepřetéká; písmo hlavního textu 11 b.“ = v pořádku; jinak skončí kódem 1 a vypíše, co přetéká.
Typst mimo `PATH`: `TYPST=/cesta/k/typst bash sestav.sh`. Běh přepíše generované soubory (PDF, JSON) – v klonu repozitáře
je pak vraťte (`git restore` té složky), ať nevznikají nechtěné změny. Vyzkoušeno s Typstem 0.15.1 a Pythonem 3.9+.

## Soubory

| Soubor | K čemu |
|---|---|
| `sablona.typ` | rozvržení A4: hlavní sloupec 120 mm na 11 b., postranní sloupec 42 mm pro glosy, plovoucí obrázky 170 mm, poznámky pod čarou písmeny, záhlaví, nadpisy |
| `md_na_typst.py` | převod rukopisu (Markdown se značkami) na Typst; chyba v rukopisu převod zastaví s hláškou |
| `mereni.py` | kontrola hotového PDF: velikost písma, přetékání, glosy a obrázky v sazebním obrazci |
| `sestav.sh` | celý běh jedním příkazem |
| `ukazka.md` | ukázkový rukopis (poddaní a vojáci před rokem 1850) |
| `ukazka.typ` | hlavní soubor: šablona + kapitola |
| `ukazka.pdf` | výsledek |
| `zastupny-obrazek.png` | šedý obdélník místo skenu matriky |
| `ukazka-podoby/` | ukázka podoby strany: `index.html`, `ukazka-podoby.pdf`, obrázky v `obr/` (původ v `PUVOD-OBRAZKU.md`; mapy `obr/mapa-*.svg` GPL-3.0, text v `obr/COPYING`) |
| `ukazka-kapitola.typ`, `glosy-sazba.json`, `obrazky-sazba.json` | generované, needitovat |

## Značky rukopisu

- `# Název` = kapitola (nová strana, poznámky znovu od a), `## …` = oddíl, řádek `*…*` hned pod názvem = podtitul.
- `[^a]` v textu + `[^a]: text` pod odstavcem = poznámka pod čarou; klíč se jen páruje, písmeno v tisku čísluje Typst (za z pokračuje aa, ab).
- `::: glosa` … `:::` = glosa do postranního sloupce k nejbližšímu předchozímu odstavci (smí stát i za definicemi poznámek).
- `![popisek](cesta){sirka=170mm}` = plovoucí obrázek nahoře nebo dole na straně; širší než 120 mm vybíhá do postranního sloupce
  na vnější straně; vysoký se zmenší, aby s popiskem měl nejvýš 205 mm. Cesta je od složky, kterou dostane Typst jako `--root`.
- `<!-- … -->` kotvy (čísla osob a klíče zápisů pro 2. vydání) a oddíl `## Pro řídící session` se nesázejí; `**tučně**`, `*kurzíva*`.
- Text jde do Typstu jako řetězce, takže `# $ * _ @ < [ ]` se sázejí doslova. Za jednopísmennými předložkami a spojkami
  a za „č.“ před číslem je nezlomitelná mezera.

## Měření písma

Velikost písma se počítá z výšky slova v `pdftotext -bbox`. U Libertinus Serif je výška slova 1,14 × velikost
(změřeno na kontrolním dokumentu: 11 b. → 12,54 b., 8,5 b. → 9,69 b.). Pro jiné písmo poměr změřte znovu a přepište
`POMER_VYSKA` v `mereni.py`; rozměry okrajů tam musí sedět se `sablona.typ`.

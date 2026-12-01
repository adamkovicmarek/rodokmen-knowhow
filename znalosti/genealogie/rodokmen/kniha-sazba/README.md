# Ukázka podoby knihy rodu

Šablona sazby v Typstu, převod rukopisu, měření hotového PDF a ukázková kapitola se od 1. 12. 2026 sdílejí ve skillu
`rodokmen-kniha`, složka [`skills/rodokmen-kniha/sazba/`](../../../../skills/rodokmen-kniha/sazba/) (návod v
[README skillu](../../../../skills/rodokmen-kniha/README.md)). Proč takhle a co jsme se naučili:
[`../kniha-rodu.md`](../kniha-rodu.md), oddíl Sazba.

## Ukázka podoby strany (30. 11. 2026, bílý papír od 1. 12. 2026)

Složka [`ukazka-podoby/`](ukazka-podoby/) nese patnáct stran A4 v HTML a v PDF (`ukazka-podoby.pdf`), na kterých jsme v patnácti kolech
ladili podobu knihy: jeden řád prvků podle [`../kniha-rodu.md`](../kniha-rodu.md), oddíl „Podoba strany – jeden řád prvků“.
Styly jsou v hlavičce souboru `index.html` (strana 210 × 297 mm, barva rodu v proměnné `--rod`); PDF vzniklo tiskem z prohlížeče
bez záhlaví a zápatí. Šablona Typst ve skillu tentýž řád od 1. 12. 2026 sází a její ukázka (`sazba/ukazka.pdf`) nese tytéž strany.
Papír je bílý a mapy států nemají podklad ani rámeček: kniha se tiskne na bílý papír a ukázka má ukazovat výsledek tisku
(pravidla pro kontrast, čáry a drobné písmo: [`../kniha-rodu.md`](../kniha-rodu.md), oddíl Tisk).

Co v ukázce je a není: strany jsou tak, jak je kniha nese, včetně vět o vztahu k autorovi („Markova prababička“). Řádek
„Cesta k Markovi“ je vzor se zástupnými jmény („Jméno Příjmení RRRR“) zakončený jménem autora – ukazuje, kde řádek stojí
a jak vypadá, skutečnou linii nenese. Strany s rodinou z druhé půle 20. století v ukázce nejsou. Mapy, znaky států a měst, výřezy z matrik, kroniky a novin
a jedna strana s fotografiemi z rodinné krabice (kolem roku 1913) v ukázce jsou;
jejich původ a práva popisuje `ukazka-podoby/PUVOD-OBRAZKU.md` – nejsou pod licencí textů ani skriptů. Čísla stran odpovídají
rozvržení knihy, proto na sebe nenavazují. Znaky hlídá kontrola platnosti v čase i na území (stát podle karty obce, ne podle
dnešních hranic): v první verzi ukázky stál u vsi, která v letech 1938–1945 patřila Maďarsku, znak Slovenského státu.
Mapy `obr/mapa-*.svg` jsme nakreslili skriptem z hranic projektu
[aourednik/historical-basemaps](https://github.com/aourednik/historical-basemaps) (licence GPL-3.0, soubory `world_1914` a
`world_1920`); ty tři soubory se proto šíří pod stejnou licencí – původ nese komentář na začátku každého souboru a text licence
je v `ukazka-podoby/obr/COPYING`.

## Soubory

| Soubor | K čemu |
|---|---|
| `ukazka-podoby/index.html` | patnáct stran ukázky se styly v hlavičce |
| `ukazka-podoby/ukazka-podoby.pdf` | tisk ukázky z prohlížeče |
| `ukazka-podoby/obr/` | obrázky ukázky (původ v `PUVOD-OBRAZKU.md`; mapy `obr/mapa-*.svg` GPL-3.0, text v `obr/COPYING`) |
| `ukazka-podoby/PUVOD-OBRAZKU.md` | původ a práva obrázků |

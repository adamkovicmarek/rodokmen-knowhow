# Změny

## 1.2.0 – 1. 12. 2026

- **Bílý papír.** Ukázka podoby knihy i šablona sazby mají bílou stranu místo nažloutlé: kniha se tiskne na bílý papír
  a náhled má ukazovat výsledek tisku. Přepínač šablony `--input tisk=1` zanikl, bílá je vždy.
- **Mapy států bez podkladu a rámečku.** Sousední státy i moře jsou bílé, podbarvené je jen území státu kapitoly, a mapa splývá se stranou; hranice a názvy sousedních států
  jsou tmavší a silnější (čára 0,5 b., písmo 6,5 b. při šířce mapy 153 mm; mapa služby u pluku 0,54 b. a 6,7 b.).
- **Pravidla pro tisk** ve znalostech skillu `rodokmen-kniha` (`znalosti/kniha-rodu.md`, oddíly Mapy a Tisk): nejmenší
  tloušťka čáry, nejmenší písmo, kontrast měřený číslem proti bílé a zkušební výtisk doma před objednávkou. U každé meze
  je napsáno, co říkají návody tiskáren a co je naše opatrnost; vlastní výtisk knihy zatím nemáme.
- **Ukázka podoby:** řádek cesty od předka k autorovi je vzor se zástupnými jmény zakončený jménem autora; tabulky na straně
  o mírách a penězích mají těsnější řádky.
- **Aktualizace z 1.1.0** stejně jako u 1.1.0 níže. Kdo si šablonu sazby zkopíroval a volal ji s `--input tisk=1`, přepínač vynechá.

## 1.1.0 – 1. 12. 2026

- **Zkušenosti uvnitř skillů.** Každý skill nese ve své podsložce `znalosti/` kopie textů zkušeností, které potřebuje
  (`rodokmen-jistota` jedenáct textů od postupu a archivů po vystěhovalce do USA, `rodokmen-kniha` psaní knihy, dobu a vojáky
  a vzory karet doby, `rodokmen-rozhovory` text o rozhovorech s rodinou). Složka skillu je tak úplná i po kopii samotné;
  zdrojem textů zůstává `znalosti/genealogie/rodokmen/`.
- **Tabulka „kdy co číst“.** `SKILL.md` skillů `rodokmen-jistota` a `rodokmen-kniha` má tabulku situace → soubor → kdy; u některých
  situací tabulka ukládá text otevřít povinně, jakmile na situaci dojde (matriky končí, příbuzný odjel do Ameriky, latinský nebo maďarský zápis,
  otázka, jak knihu udělat). Cesty v tabulce jsou relativní ke složce skillu.
- **Popisy skillů** jmenují situace a věty uživatele, podle kterých se skill spouští. Výsledek zkoušky spouštění a její meze
  jsou na úvodní stránce, oddíl „Jak se skilly pouštějí“.
- **Šablona sazby knihy:** šablona Typst sází podobu ukázky podoby – všech 15 stran ukázky je vysázených šablonou
  a srovnaných se vzorem strana po straně, rozdíly jsou v zalomení řádků a z nich svislé posuny obsahu o několik milimetrů; popisek jednoho znaku má
  navíc rok platnosti. Na Macu sází písmy ukázky (Iowan Old Style,
  Hoefler Text, Apple Symbols), jinde volně šiřitelným Libertinus Serif. Strany se rozvrhují v rukopisu
  ([README skillu](skills/rodokmen-kniha/README.md), oddíl Co neumí). Měření PDF měří i linky, výplně a barvy a přibyla kontrola
  znaků proti evidenci (`sazba/kontrola_znaku.py`). Na straně 121 ukázky je průkaz z roku 1913 po retuši škrtů (originál
  zůstává vedle). Kontrola skillu: `SELFTEST PROŠEL (8 kontrol)`
  (bez Typstu 6); u `rodokmen-jistota` `SELFTEST PROŠEL (15 kontrol)`.
- **Aktualizace z 1.0.0.** Pluginem: v Claude Code `/plugin marketplace update rodokmen-knowhow`, v terminálu
  `claude plugin update rodokmen-knowhow@rodokmen-knowhow` a restart Claude Code; automatickou aktualizaci zapnete v `/plugin`
  → Marketplaces. Kopií složky: starou složku skillu v `~/.claude/skills/` smažte, zkopírujte novou a pusťte její
  `scripts/selftest.sh`.

## 1.0.0 – 1. 12. 2026

- **Tři skilly a plugin.** Repozitář nese tři skilly – `rodokmen-jistota`, `rodokmen-kniha` a `rodokmen-rozhovory` – a dá se
  nainstalovat jako plugin `rodokmen-knowhow` (`/plugin marketplace add adamkovicmarek/rodokmen-knowhow`,
  `/plugin install rodokmen-knowhow@rodokmen-knowhow`); skilly se pak jmenují `rodokmen-knowhow:<název skillu>`. Instalace
  kopií jedné složky do `~/.claude/skills/` funguje dál.
- **Přejmenování `rodokmen-sk` → `rodokmen-jistota`.** Obsah skillu zůstal, název teď říká, co skill dělá. Kdo má starou kopii,
  smaže složku `~/.claude/skills/rodokmen-sk`, zkopíruje `skills/rodokmen-jistota` a pustí jeho kontrolu
  `scripts/selftest.sh` (poslední řádek `SELFTEST PROŠEL (14 kontrol)`). Ve vlastních zadáních a poznámkách přepište název skillu.
- **Šablona sazby přesunuta.** Šablona Typst, převod rukopisu, měření PDF a ukázková kapitola jsou nově ve skillu `rodokmen-kniha`,
  složka `skills/rodokmen-kniha/sazba/`; ve `znalosti/genealogie/rodokmen/kniha-sazba/` zůstala ukázka podoby knihy.
- **Nový skill `rodokmen-rozhovory`:** přepis rozhovorů s rodinou se jmény mluvčích podle otisku hlasu, v počítači uživatele.

## První veřejná verze – 30. 11. 2026

Znalosti ze stavby rodokmenu z matrik, skill `rodokmen-sk`, šablona sazby knihy a ukázka podoby knihy.

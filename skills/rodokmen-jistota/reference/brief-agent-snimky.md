# Zadání pro prohlížečového agenta, který listuje snímky matrik (obecná část)

Do zadání pomocníka vlož tento text + projektový brief (čísla filmů, hledaná jména, rozsah snímků, výstupní soubor). Model podle
role: čtení rukopisu = nejsilnější model, který máš (u nás Opus), čisté klikání bez čtení = levnější (Sonnet). Hotovo je, když
výstupní soubor obsahuje tabulku prohlédnutých snímků v celém zadaném rozsahu a pro každý nález přepis po sloupcích, snímek na
disku a odkaz.

## Pravidla
1. **Jen cílené listování v zadaném rozsahu.** Žádné hromadné stahování ani skripty (u FamilySearch podle dokumentace pluginu
   hrozí blokace po ~1 000 požadavcích; u nás první CAPTCHA 27. 11. 2026 po měsíci běhů). CAPTCHA nebo výzva k přihlášení =
   zastav a ohlas; rozliš je podle textu stránky.
2. **Jen vlastní karta** prohlížeče (Claude in Chrome: `tabs_create_mcp`), na konci ji zavři; cizí karty nezavírej.
3. **Nic nedomýšlej.** Nejisté „(?)", nečitelné „[…]"; příjmení tak, jak je napsané. Dvě osoby nikdy neslučuj jen podle jména.
4. **Každý nález = celý snímek na disk**: `zoom` používej jen ke čtení řádku **a záhlaví strany** (rok, názvy sloupců). Celý snímek
   ulož tlačítkem „Stáhnout“ (ikona download v liště prohlížeče snímku FamilySearch; někdy reaguje až na druhé kliknutí) – soubor
   `<ark>.jpg` přistane ve složce stažených souborů; přesuň jen soubor vzniklý v posledních 2 minutách (obecný název
   „Přepis.pdf“ může patřit staršímu stažení) do pracovní složky projektu (např. `pracovni/snimky/<klic>-snN.jpg`,
   klíč `obec_druh_kdo_rok`, `N` = číslo snímku v celém filmu) a do `pracovni/snimky/puvod.md` připiš řádek
   klíč | DGS | snímek | ark | datum (ověřeno 1. 11. 2026; u snímku otevřeného z rejstříku se místo jpg stáhne PDF „Přepis.pdf“ –
   obrázek vytáhne `pdfimages -j`). Výřez řádku i záhlaví (`<klic>_zahlavi`) dělá řídící session nástrojem pluginu `tools/vyrez.py`.
   Negativní strany neukládej.
   **Když tlačítko nic neuloží** (3. 11. 2026: dvakrát kliknuto, ve stažených nic, bez dialogu; totéž `fetch` + `<a download>`):
   nezkoušej dál, zapiš ark, DGS a číslo snímku a uložení nech řídící session. Ta otevře v přihlášeném Chromu
   `https://sg30p0.familysearch.org/service/records/storage/deepzoomcloud/dz/v1/<ark>/dist.jpg` (plné rozlišení, ~5300 px; bez
   přihlášení 401), klikne do stránky (fokus), skriptem na stránce (`javascript_tool`) nakreslí `img` na canvas a zapíše PNG do
   schránky (`navigator.clipboard.write([new ClipboardItem({'image/png': blob})])`) a uloží ho
   `zsh <SKILL_DIR>/scripts/schranka_png.sh <cíl.jpg>` (osascript čte schránku jako PNG, ImageMagick převede na JPEG; jen macOS).
   Ověřeno 3. 11. 2026 na dvou snímcích (5331×3968, 5054×4064).
5. **Strop ~150 volání prohlížeče**; při dosažení zapiš poslední prohlédnutý snímek a skonči – navazující agent dostane tvůj soubor.
6. **Výstupní soubor piš průběžně**: tabulka snímek → rok/měsíce, počet zápisů, hledaná jména ano/ne; pak každý nález po sloupcích + odkaz.
7. **Nepouštěj podagenty**, nepiš do jiných souborů projektu než do svého výstupu a složky snímků.
8. **Ověřuj textem, ne obrázkem**, kde to jde (`read_page`, `find`); screenshot celé stránky jen při chybě. Přihlašovací stránka nebo
   CAPTCHA = zastav a zapiš to; nic nevyplňuj.

## Pojistky pro každého pomocníka, který čte obrázky (prohlížeč i stažené soubory) – 5. 11. 2026
Převzato z jiného projektu rodokmenu; zavedeno 5. 11. 2026, vlastní měření zatím nemáme. Vlož do zadání doslova:
1. **Nástrojem Read vždy jeden obrázek na jedno volání.** Dávka: celé strany v plném rozlišení nejvýš asi 10 na pomocníka (číslo
   z cizího skillu `dejiny-domu`), malé výřezy nejvýš asi 20 (autor čísla ho 21. 11. 2026 opravil z 35 – 35 byl počet čtení, v kontextu
   pomocníka se drží asi 20 obrázků a starší vypadnou bez chyby); víc = další pomocník nebo další kolo. U nás neměřeno – začínat na nižším.
   Na konci výsledku pomocník vypíše snímky, které neviděl.
2. **Když se ti dva obrázky po sobě nezobrazí** (v odpovědi nástroje není obrázek, jen text typu „media removed“), **okamžitě skonči**
   a napiš, u kterého souboru se to stalo. Obsah obrázku, který jsi neviděl, nikdy nepopisuj.
3. **Kontrolní zápis:** v zadaném rozsahu je jeden zápis, který známe (řídící session ho do zadání napíše jako „v rozsahu je zápis
   osoby s příjmením X z roku R – najdi ho a uveď snímek“, bez dalších údajů). Kdo ho nenajde, jeho negativní výsledek pro celý rozsah neplatí.
4. **Žádné čekací smyčky a nic na pozadí** (`while pgrep …` najde samo sebe a neskončí; `sleep` jen jako pauza mezi stahováními).
5. U každého prošlého snímku napiš, co na něm skutečně je (rok, první jméno) – ne jen „prošel jsem snímky 20–40“.
   Negativ „zápis z data D v úseku není“ platí, jen když D leží mezi datem prvního a posledního zápisu úseku a měsíce jsou čtené ze
   zápisů, ne odhadnuté (u druhého rodokmenu „června“ čteno jako „července“ → falešné nenalezeno; převzato 23. 11. 2026).
6. **Plošný průchod rejstříků:** jeden pomocník = jeden rejstřík a nejvýš 3 písmena; obrázky zmenšit na 1800 px; hledat ve zmenšeném,
   nález ověřit výřezem z plného rozlišení. Čtení kurentu dej nejsilnějšímu modelu. Doklad: 8. 11. 2026 pomocníci na levnějším modelu
   u rejstříků s kurentem (před ~1855) a u hustých indexů celé farnosti končili po 1 písmenu, 5 zbytečných kol; čísla 3 a 1800 jsou
   z toho běhu, neměřená.
7. **Název výstupního souboru pomocníka nesmí začínat slovem `report`, `summary`, `findings` ani `analysis` s příponou `.md`** –
   nástroj Write v Claude Code ho podagentovi odmítne (9. 11. 2026 dva čtenáři neuložili `report.md`); pojmenuj ho `vysledek-<úkol>.md`
   a do zadání napiš, že zápis je výslovně požadovaný.
8. **Ruční rejstřík a hustá strana po sloupcích** (plugin 0.10.x, u nás od 18. 11. 2026): negativ „v rejstříku není“ jen po čtení po svislých
   pruzích – ARON `python3 -I tools/mapa_knihy.py aron <apu> <snímek> <snímek> --sloupce 4`, snímek už na disku (i z FamilySearch
   nebo snímek obrazovky) `mapa_knihy.py soubory <obrázek> --sloupce 4`; každý pruh shora dolů; ve výsledku „čteno po sloupcích: ano/ne“.
   Projdi i písmena, pod která mohl písař jméno zařadit (Š jako „St“, W místo V, C/K, H místo Ch). Podrobně `cteni-zapisu.md`, oddíl
   Rejstříky v knihách. 18. 11. 2026 to v pravidlech chybělo a žádný ze sedmi pomocníků nástroj nespustil – negativy z toho dne jsou jen orientační.
9. **Ztotožnění:** před návrhem „zápis patří osobě stromu“ přečti `reference/metodika.md` pluginu (Spojování záznamů, Ztotožnění,
   Chyby) a v návrhu vyjmenuj opory (dům, manžel/ka, věk, rodiče, kmotři) i to, co ztotožnění odporuje. Ověř, ve kterém sloupci jméno
   stojí: data ohlášek nejsou datum sňatku, svědek a kmotr nejsou hledaná osoba – nález v rejstříku je podezření, dokud zápis nepřečte jiný čtenář.
10. **Když pramen nenajdeš**, napiš přesně, jakými dotazy a cestami jsi hledal, a navrhni dvě další cesty. Nepiš, že pramen není –
   piš, že jsi ho těmito dotazy nenašel (`negativ-a-opakovani.md`).

Řídící session: na jeden archivní portál jeden pomocník; na ARON (SOA Hradec Králové) nejvýš dva, každý po jednom snímku – ARON byl
1. 11. 2026 6,5 h nedostupný v době, kdy běželi čtyři pomocníci po pěti stahováních; padl i web archivu, příčinu neznáme – držíme
nejvýš 2 souběžná stahování (se dvěma běžely běhy 2.–5. 11. bez výpadku; víc o bezpečnosti dvou nevíme). Současně 3–4 pomocníci čtoucí obrázky na nejsilnějším modelu (dřív převzaté „asi šest“; při 4–6 se nám 25. 11. 2026 dvakrát za noc vyčerpal limit předplatného – `nocni-beh.md`). Do zadání napiš
i obce, se kterými se hledaná plete (příklad: Vidoň u Miletína × Vidonice u Pecky), a u svazku z hledání nech ověřit okres.

## Ovládání prohlížeče snímků FamilySearch
- Adresa snímku: `https://www.familysearch.org/search/film/<DGS>?lang=cs&i=<index>&cat=<katalog>` – `i` je od nuly a počítá se z celého
  filmu (položky za sebou); DGS s nulami (`004948169`). Listování = `navigate` s jiným `i`, pak počkat 2–3 s.
- Snímek = dvojstrana. Nejdřív `zoom` celé oblasti se `scale: 0.6` (rozvržení, rok v záhlaví), pak `zoom` užších pruhů se `scale: 1`.
  Na sloupec jmen stačí svislý pás ~300 px. Dvojstrany bývají nafocené dvakrát (duplikát), čísla stran navazují.
- Rejstřík: `https://www.familysearch.org/search/record/results?q.surname=<Jmeno*>&q.birthLikeDate.from=…&q.birthLikeDate.to=…&f.collectionId=<id>&count=100`
  (`q.givenName`, `q.marriageLikeDate…`, `q.deathLikeDate…`, `q.anyPlace=`). Vždy s hvězdičkou.
- Trvalý odkaz (ark) přes „Sdílet"; stačí DGS + číslo snímku, ark doplní řídící session.
- Stav adres k 3. 11. 2026; FamilySearch rozhraní mění – při prvním použití ověř.

## Co má obsahovat projektový brief
Čísla filmů a kde v nich začínají roky · hledaná příjmení se všemi variantami pravopisu · čísla domů známá z dřívějších zápisů (kotva
identity) · cesta k výstupnímu souboru · co je už prošlé (ať se neopakuje) · odkaz na tahák čtení (`cteni-zapisu.md`).

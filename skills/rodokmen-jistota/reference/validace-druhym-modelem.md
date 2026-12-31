# Nezávislé čtení výřezů druhým čtenářem (naslepo a GPT přes Codex CLI)

Účel: každé „doloženo" přímé linie má mít dvě nezávislá čtení. Kritik (Claude) opravuje závěry, ale čte v kontextu našeho přepisu;
druhý čtenář dostane jen obrázek a neutrální zadání, naše čtení nezná. Neshody rozhoduje třetí zvětšení snímku, ne hlasování.

## Role GPT po 3. 11. 2026: detektor, ne hlas
Měření 3. 11. 2026: GPT-6-Astra chybovala u těsného kurentu na 5 z 9 výřezů a u tištěných latinských formulářů na 4 z 5 výřezů
v údaji, který jde do dat (věk, příjmení matky, měsíc, dům). Postup proto:
1. druhé nezávislé čtení = **silný model Claude naslepo** (samostatný proces, níže);
2. GPT dávka smí běžet jako levný detektor míst k prověření;
3. každou neshodu rozhoduje **třetí zvětšení** s porovnáním tvarů písmen téže ruky na téže straně (kritik), ne hlasování;
4. shoda všech čtení téhož výřezu nepovyšuje stav – nezávislý doklad je až jiný zápis jinou rukou. Tři čtení jednoho výřezu
   (Opus, GPT, zvětšení) se 3. 11. 2026 shodla na téže chybě v rodném příjmení; opravil ji až křest dítěte psaný jinou rukou.

## Čtení naslepo musí být slepé i podle názvů souborů a kontextu (5. 11. 2026)
Výřezy podle pluginu se jmenují podle osoby (`obec_krest_jmeno_prijmeni_rok.jpg`) – čtenář „naslepo“ by hledané jméno viděl v názvu
souboru. Zákaz otevírat data proto nestačí.
**Pomocník spuštěný v téže konverzaci (podagent nástrojem Agent) naslepo číst neumí** – oponentura 5. 11. 2026 doložila z vlastního
kontextu podagenta, že automaticky dostává posledních pět zpráv uložení v gitu (se jmény), seznam změněných a nových souborů
(výřezy celým jménem), `CLAUDE.md` projektu a paměť projektu. Zákaz `git log` ani zákaz otevírat data to nezavře.
1. Dávku připraví `python3 <SKILL_DIR>/scripts/slepa_davka.py <složka čtenáře> <soubor klíče.json> <výřez> [<výřez> …]`.
   Výřezy zkopíruje jako `z_01.jpg`, `z_02.jpg`, …, záhlaví strany (`<klic>_zahlavi.jpg` vedle výřezu) jako `z_01_zahlavi.jpg`.
   **Složka čtenáře mimo repozitář** (např. `~/.cache/rodokmen_slepe/<datum>_<pořadí>/`; pořadí je číslo, ne příjmení větve) –
   skript varuje, když leží v repozitáři. Klíč zůstává v projektu (např. `pracovni/slepe_klic_<datum>_<pořadí>.json`).
2. **Čtenář je samostatný proces spuštěný v té složce**, ne podagent:
   `cd <složka čtenáře> && claude -p "<zadání>" --model opus --tools "Read" --allowedTools "Read" --strict-mcp-config > vysledek.md`
   **Samotné `--allowedTools "Read"` čtenáře neomezí** (zkouška 10. 12. 2026: čtenáři pouštěli příkazový řádek na ořez obrázků;
   s ním by mohl přečíst klíč dávky v repozitáři). Omezení dělá `--tools "Read"`; ověřeno zkušební dávkou – čtenář použil jen Read.
   Čtení naslepo puštěná u nás do 10. 12. 2026 jen s `--allowedTools` měla příkazový řádek k dispozici.
   Zadání: typ pramene, jazyk a přibližné období, názvy souborů `z_NN.jpg` (a `z_NN_zahlavi.jpg`), „přepiš doslova po sloupcích,
   nejisté čtení (?)“, bez jmen, obcí a očekávaného výsledku; jeden obrázek na jedno čtení, nejvýš 10 výřezů na jedno spuštění.
   Ověřeno 5. 11. 2026 na jednom výřezu: 37 s, přepis po sloupcích; na otázku, co zná z kontextu, čtenář z projektu nevyjmenoval
   nic. Pozor: tvé globální pokyny Claude Code (`CLAUDE.md` v domovské složce) proces dostane taky – nemají v nich být jména z rodokmenu.
   **Pozor na vlastní hooky (nález 28. 11. 2026):** náš globální hook, který kontroluje závěrečnou zprávu pro uživatele, běžel i v procesech
   `claude -p` a odpověď se třemi a více otazníky vracel k přepsání. Ze 285 běhů čtení naslepo vrátil 122; ve 27 z nich po přepsání
   ubylo značek nejistého čtení (?) a v 5 zmizely všechny (například 33 → 0). Pravidlo „shoda s otazníkem“ (bod 4) tak mohlo dostat
   čtení jako jisté, ač ho čtenář původně označil za nejisté. Oprava: hook strojové běhy přeskakuje (v Claude Code je pozná podle
   vstupního bodu `sdk-cli`). Máš-li vlastní hooky, po každé jejich změně ověř na jednom zkušebním výřezu s nejistým čtením, že
   odpověď čtenáře nebyla vrácena (v přepisu konverzace je jen jedna odpověď a otazníky v ní zůstaly).
3. Porovnání s prvním čtením dělá řídící session podle klíče; neshody jdou na třetí zvětšení.
4. Čte-li čtenář z celé strany, dej mu stranu pod pořadovým jménem stejným skriptem a polohu zápisu ve zlomcích.
   Když pole (měsíc, rok) ve výřezu není, dej čtenáři dvojici `z_NN.jpg` + `z_NN_strana.jpg` (celá strana) s úkolem najít výřez
   na straně a datum určit z nadpisů a sousedů (16. 11. 2026: 5 z 12 zápisů tak získalo přečtené datum).
   **Do jedné dávky nejvýš jeden zápis téže rodiny nebo domu** – čtenář výřezy v dávce spojuje a jméno přenáší z jednoho do druhého
   (16. 11. 2026: příjmení z křtu 1754 přeneseno do sňatku 1778, kde na snímku stojí jiný tvar; zásadní nález kritika).
   **Shoda s otazníkem** platí jen tehdy, když čtenář u rozhodujícího pole nenabídl jiné písmeno, které dělá jiné jméno nebo číslo
   (pravopisné podoby cz/tz, w/v, ſ/s se nepočítají).
5. Do `overeni` zápisu (`zaznamy.json`) se čtení naslepo počítá jen tehdy, když běželo takhle; čtení podagentem ne.

## Cizí čtení téhož zápisu (sdílený index, cizí strom; od 19. 12. 2026)
Cizí čtení téhož snímku, ať ho dělal člověk, nebo model, je **další čtení téhož zápisu, ne druhý zápis**, a stav jistoty nezvedá.
Veřejný Index matrik čte z 92,5 % týž model, kterým čteme my, takže umí zopakovat i tutéž chybu. Čtenáři naslepo se cizí čtení neukazuje;
porovnává se až po vlastním čtení a rozdíl je jen upozornění na spor. Cizí zápis, který v datech chybí, je kandidát k ověření na
snímku, ne údaj.

## GPT přes Codex CLI – předpoklady
- Codex CLI přihlášený předplatným ChatGPT (`codex login status` → „Logged in using ChatGPT"). Žádné placené API.
- Model s podporou obrázků: slug podle nabídky Codexu (29. 10. 2026: `gpt-6-astra`; výchozí model z konfigurace Codexu nemusí být
  s předplatným dostupný – chyba `model_not_found`). Úsilí `high`.
  **Dostupnost modelů s předplatným se mění:** silnější modely, které 1. a 3. 11. 2026 v Codexu s předplatným ChatGPT nešly
  („not supported when using Codex with a ChatGPT account“), 13. 12. 2026 zkušebním dotazem prošly. Před plánem s druhým modelem
  pusť zkušební dotaz; starší věta „model nejde“ v protokolech nemusí platit. Druhým nezávislým čtenářem je stejně Claude naslepo.
- **Soukromí:** k OpenAI posílej jen výřezy zápisů starších 100 let; údaje o žijících ne. Uživateli napiš jednou větou, co se posílá.

## GPT – postup
1. Dávka: složka s `davka.tsv` – `id<TAB>vyrez-radku.jpg[<TAB>vyrez-zahlavi.jpg[<TAB>dalsi.jpg]]`; soubory leží ve složce výřezů.
   **Vždy přidej výřez záhlaví strany**, jinak model neurčí rok a sloupce. Pro čtení naslepo dej skriptu očíslované kopie ze složky
   čtenáře (`slepa_davka.py`), ne původní výřezy se jmény.
2. Zadání `scripts/prompt-cteni-vyrezu.txt` (neutrální: typ zápisu, doslovný přepis po sloupcích, normalizované údaje, nejistoty,
   výklad měsíce); vlastní zadání dávky = `prompt.txt` ve složce dávky.
3. Spuštění na pozadí: `bash <SKILL_DIR>/scripts/cti-vyrez-gpt.sh <složka-dávky> <složka-výřezů> [model]` → `out-<id>.txt`,
   `prubeh.log`. Jeden výřez trvá 2–3 minuty; 27 zápisů ≈ 1 hodina. Hotové položky přeskakuje, lze pouštět opakovaně.
4. Porovnání: tabulka zápis · naše čtení (stav, zdroj) · čtení GPT · shoda / neshoda · co rozhodne. Neshoda v datu, věku, jméně
   rodiče nebo čísle domu = úkol pro třetí zvětšení a do té doby stav „doloženo, datum sporné". Shoda nepovyšuje stav.
5. Výsledek do deníku: „validace GPT: N zápisů, S shod, X neshod, Y rozhodnuto třetím čtením (model, úsilí)".
6. **Limit předplatného:** dávka přes Codex se může zastavit na limitu ChatGPT (29. 11. 2026 ve 3:16 po 13 z 51 výřezů, obnova v 8:09).
   Velkou dávku pouštěj přes den nebo ji rozděl; do protokolu napiš, kolik výřezů GPT skutečně četl – sloupec „GPT“ nesmí vypadat úplný.

## PERO OCR – strojové čtení (zkoušky 5. a 28. 11. 2026: jen detektor sporu)
První zkouška 5. 11. 2026 na 5 výřezech: kontrolní čitelný zápis 3 z 5 polí (špatně rok a obě příjmení), ze tří sporných míst trefeno jedno.
Práh (4 z 5 a aspoň jedno sporné místo) nesplněn; PERO smí upozornit na místo, čtení nepovyšuje. Export PAGE XML nic neuložil.
Čtení naslepo (Opus, samostatný proces) nad kurentem 1790–1850 je také jen detektor: z 61 sporných míst ve 48 zápisech
platilo 55× původní čtení a 1× čtení naslepo – neshodu nejdřív prověří třetí čtení tvaru písmen na zvětšeném snímku; kde ani to nedá jistotu, rozhoduje uživatel (`sporna-mista.md`).

Služba VUT Brno `pero-ocr.fit.vutbr.cz`, účet zdarma, ruční nahrávání v prohlížeči. Nahrávat jen výřezy zápisů starších
100 let, pod očíslovanými názvy. **Nastavení (zkouška 28. 11. 2026, 4 nastavení na 6 sporech): rozložení Handwritten + model
Universal Transformer, jazykový model NONE**; kontrola druhým během Czech Handwritten Adaptive. Kurrent (visual) rozpadá český
kurent, jazykový model Czech Lidove noviny „opravuje“ k moderním slovům – nepoužívat. Doporučení „Czech Handwritten“ z 5. 11.
tím neplatí. PERO zůstává jen detektor sporu, ne doklad; spor rozhoduje uživatel. Jako další nezávislý detektor má cenu: 28. 11.
se u 4 ze 6 sporů klonil k jednomu čtení a u jednoho sám, bez nápovědy, přečetl třetí variantu příjmení, která sedí na osobu
z jiného zápisu – šlo to uživateli jako sporné místo, data se podle PERO neměnila. **Služba má frontu:** 29. 11. 2026 čekala úloha
se 49 výřezy od 3:12 do konce nočního běhu bez výsledku – nahrávat přes den a na noční běh nespoléhat. Z exportu
PAGE XML jde podle souřadnic vyříznout přesný řádek a porovnat ho na snímku.

## Co GPT umí a neumí (zkušenost 29. 10. 2026)
- Umí: latinské a maďarské sloupcové formuláře, rozlišení Julii/Junii s označením nejistoty, poctivě hlásí, co nevidí.
- Neumí bez záhlaví určit rok; u cyrilice ověřit zvlášť. Výstup bere ~1 500–3 000 znaků na zápis.

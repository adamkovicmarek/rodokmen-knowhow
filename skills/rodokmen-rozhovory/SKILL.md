---
name: rodokmen-rozhovory
description: Use when má vzniknout přepis rozhovoru s rodinou se jmény mluvčích – „mám nahraný rozhovor s babičkou“, „kdo v nahrávce mluví“, nahrané povídání s babičkou, vyprávění pamětníků o předcích, nahrávka z telefonu, diktafonu nebo z Plaudu, i když je mluvčích víc. Umí lokální přepis Whisperem bez odesílání nahrávky ven, rozpoznání mluvčích podle otisku hlasu, kontrolu ukázek na stránce v prohlížeči, opravu osob a obcí, které přepis spletl, banku hlasů pro další nahrávky a pravidla, co z vyprávění smí do rodokmenu a s jakým stavem. Všechno běží v počítači uživatele. NEPOUŽÍVEJ na čtení matrik (plugin rodokmen, skill rodokmen-jistota) ani na psaní knihy (rodokmen-kniha).
---

# Rozhovory s rodinou: přepis s mluvčími a fakta do stromu

Z nahrávky rozhovoru vznikne přepis, u kterého jde dohledat, kdo co řekl. Mluvčí určuje otisk hlasu (pyannote), uživatel
kontroluje na **jedné stránce** v prohlížeči jen to, co kód sám nerozhodne, a potvrzené hlasy se ukládají do banky hlasů,
aby se příště poznaly samy. Text se po dokončení nikdy nepřepisuje celý – opravují se jen jednotlivá jména.
Zkušenosti a čísla: [znalosti/rozhovory-s-rodinou-nahravky.md](znalosti/rozhovory-s-rodinou-nahravky.md) (ve složce tohoto skillu, ne v kořeni pluginu).

`<SKILL_DIR>` níže = složka, ze které je tento skill načtený. Zkratky v příkazech: `PY` = Python prostředí přepisu,
`PYH` = Python prostředí hlasů (oddíl Co potřebuješ), `D` = složka jedné nahrávky, `B` = složka banky hlasů,
`S` = složka se slovníky jmen. Každý příkaz `plaud_mluvci.py` vrací kód 0 = hotovo, 1 = chyba vstupu (přečti hlášku,
oprav, spusť znovu; u `vynech`, `jmena-trideni` a `dokonci` se při kódu 1 nic nezapsalo), 3 = `prirad` chce další kolo ukázek.

## 🔒 Vyhrazené informace — povinný krok
- **Hlas je biometrický údaj.** Zvuk, otisky hlasu (`otisky.npz`), banka hlasů, přepisy a slovníky jmen rodiny zůstávají
  v počítači uživatele: nenahrávej je do cizích služeb (online přepis, jiný model, sdílený disk) a necommituj je. Telemetrii
  knihovny pyannote (název pipeline, délka nahrávky, počet mluvčích) vypínají `otisky.py` i `rozdel_mluvci.py` před jejím
  načtením (`PYANNOTE_METRICS_ENABLED=false`), takže zvuk ani text neodchází. Leží-li
  složka nahrávek v repozitáři, nejdřív do jeho `.gitignore` přidej například:
  ```
  nahravky/
  hlasy/
  slovniky/
  *.npz
  *.wav
  *.m4a
  *.ogg
  *.mp3
  slova.json
  *-slova.json
  zlato.json
  ```
  Složku slovníků jmen (`<S>`) a deník kvality drž mimo repozitář nebo v ignorované složce (tady `slovniky/`; deník třeba
  `nahravky/denik-kvality.md`). Pak ověř `git status`, že tam žádný z těch souborů není.
- **Nahrávaní o nahrávání vědí.** Než začneš, zeptej se uživatele, jestli to všichni na nahrávce věděli; když ne, nepokračuj.
- **Jména žijících z přepisu nejdou do sdílených textů** (web, kniha pro příbuzné, zpráva cizímu člověku) bez otázky uživateli.
- Pasáže, které do přepisu nepatří (napomínání dětí, hovor mimo rodinu, cokoli, co si uživatel nepřeje), se vynechají (krok 6).

## Co potřebuješ
- **ffmpeg** (s ním i `ffprobe`); na Macu `brew install ffmpeg`.
- **Přepis (prostředí `PY`):** mlx-whisper 0.4.2 – běží jen na počítači Apple Silicon. Model `mlx-community/whisper-large-v3-mlx`
  (výchozí, `--model kvalita`); rychlejší `mlx-community/whisper-large-v3-turbo` (`--model turbo`) jen jako volba – jeho kvalitu
  na rozhovorech jsme neměřili. Jinde vyrob soubor slov jiným přepisovačem (tvar v README).
- **Hlasy (prostředí `PYH`):** pyannote.audio 4.1.1 s torch 2.15.0 a model `pyannote/speaker-diarization-community-1`;
  potřebuje účet na Hugging Face, souhlas s podmínkami modelu na jeho stránce a přihlášení `hf auth login` (token zůstane
  v profilu knihovny, do souborů projektu nepatří).
- **Dvě oddělená prostředí Pythonu**, protože pyannote potřebuje jinou verzi knihovny torch než přepis:
  `PY` z `<SKILL_DIR>/requirements-prepis.txt` a `requirements-testy.txt`, `PYH` z `requirements-hlasy.txt`. Python 3.10
  nebo novější (vyzkoušeno s 3.12; na 3.9 testy nejdou ani spustit). Založení prostředí: README.
- **Kontrola skillu:** `PYTHON=<PY> bash <SKILL_DIR>/scripts/selftest.sh` – potřebuje navíc `node`; poslední řádek
  `SELFTEST PROŠEL (<N> testů)`. Modely ani skutečný zvuk nepotřebuje.

## Dvě cesty vstupu
Obě končí stejnou složkou nahrávky `D` (`audio-plaud.<přípona>`, `plaud-meta.json`, `plaud-transaction.json`), na kterou
navazuje zbytek postupu. Složku `D` zakládej pro každou nahrávku novou, mimo repozitář nebo pod `.gitignore`.

**A – telefon nebo diktafon (bez Plaudu):**
```
<PY>  <SKILL_DIR>/scripts/prepis_slova.py <zvuk> --vystup <slova.json>
<PYH> <SKILL_DIR>/scripts/rozdel_mluvci.py <zvuk> <slova.json> <D> --nazev "<název nahrávky>" [--pocet-mluvcich N]
```
První příkaz přepíše celou nahrávku Whisperem na slova s časy, druhý najde úseky mluvčích a složí z nich repliky
(nová replika při změně mluvčího, mezeře nad 1,5 s, nebo po konci věty u repliky dlouhé aspoň 30 s). Bez `--prepsat` nic
nemaže: je-li v `D` už přepis nebo zvuk `audio-plaud.*`, skončí chybou. `--prepsat` smí nahradit přepis a zvuk `audio-plaud.<přípona>` – nad složkou
z Plaudu tedy nahradí i stažený zvuk z Plaudu (nástroj nepozná, kdo soubor zapsal).

**B – Plaud:** přepis i zvuk stáhni přes konektor (MCP server) Plaudu: seznam nahrávek → `get_file`. **Odkaz na zvuk platí
5 minut** – stahuj v témže kroku. Odpověď `get_file` ulož do souboru a spusť
`<PY> <SKILL_DIR>/scripts/plaud_mcp.py soubor <soubor odpovědi> <D>`; krátkou odpověď vypsanou v chatu zpracuje
`plaud_mcp.py odkazy <D> <id> "<název>" <start_at> <duration_ms> '<url zvuku>' '<url přepisu>'`.

## Postup
1. **Kdo mluví.** Zeptej se uživatele na všechny přítomné, **děti jmenovitě zvlášť** (dětský hlas bez vlastního vzoru vyjde
   nejblíž ženě). Jména piš přesně jako soubory v bance (`ls <B>`, pole `osoba`) – jiný zápis založí novou osobu.
   **U první nahrávky (prázdná banka) je odpověď nutná** – `ukazky` bez `--osoby` s prázdnou bankou skončí kódem 1. Později
   bez odpovědi se nic nezužuje: ukázky se vyberou bez `--osoby` z osob v bance a počítej s neznámým hlasem.
2. **Vstup** podle cesty A nebo B výš.
3. **Otisky:** `<PYH> <SKILL_DIR>/scripts/otisky.py <D>` – otisk hlasu z každé repliky (nejvýš 20 s); replika pod 0,8 s
   otisk nemá.
4. **Ukázky hlasů:** banku založ jednou `mkdir -p <B>`.
   - první nahrávka (banka je prázdná): `<PY> <SKILL_DIR>/scripts/plaud_mluvci.py ukazky <D> --osoby "A,B,C"`;
   - další nahrávky: `… ukazky <D> --zuzene --osoby "A,B,C" --banka <B>` – 1 ukázka na každého mluvčího se 3 a více
     replikami a 2 u každé ohlášené osoby, kterou banka zná.
   Otevři stránku, jejíž cestu příkaz vypsal (`<D>/vzory/index.html`), v prohlížeči uživatele. Uživatel ukázky poslechne,
   přiřadí jména a tlačítkem „Zkopírovat výsledek“ vloží text do chatu; ulož ho do `<D>/vzory/vysledek.txt`. Řádky
   „jiný: …“ sjednoť s tvarem jména v bance, jinak vznikne druhá osoba.
5. **Přiřazení:** `… prirad <D> --vysledek <D>/vzory/vysledek.txt --banka <B>`. Kód 3 = další kolo ukázek (osoba bez vzoru
   nebo nepojmenovaný hlas): otevři vypsanou stránku `vzory-N`, výsledek ulož vedle a spusť `prirad` znovu se **všemi**
   výsledky v pořadí kol (`--vysledek` opakovaně). Stránku, kterou `prirad` vyrobí, uživateli zatím neukazuj (u první nahrávky
   ji ukážeš v kroku 8, u zúženého postupu ji nahradí `stranka`).
6. **Pasáže, které do přepisu nepatří:** zapiš je do `<D>/pasaze.json` jako `[{"replika": i, "text": "…"}]` (`i` = index
   repliky od 0, `text` je v replice právě jednou) a spusť `… vynech <D> --pasaze <D>/pasaze.json`. Pasáž se nahradí značkou
   `[vynecháno]` ve všech souborech přepisu a na stránkách. Nahrávku, která nic nepřináší, navrhni uživateli smazat.
7. **Jména – návrh → Whisper → kritik → třídění** (text se nepřepisuje celý, jen jednotlivé výskyty):
   1. Projdi `<D>/plaud-transaction.json` se slovníkem jmen (`<S>/slovnik-jmen.md`, tvar podle
      [priklad/slovnik-jmen.md](priklad/slovnik-jmen.md): položky `- …` pod nadpisy; v oddílech Přezdívky, Žijící a Předci
      je každé slovo s velkým písmenem jméno osoby, jinde platí celá položka, oddíl „Jen ke schválení“ se automaticky nepoužije;
      přezdívka `- Alenka, Ála – Alena Nováková`; jen nadpisy a položky, každé slovo s velkým písmenem v souboru se bere jako
      skutečné jméno) a vypiš návrhy do `<D>/navrhy-jmen.json` jako
      `[{"replika": i, "puvodni": "…", "nove": "…"}]` – jedna položka = jeden výskyt. „Babička“ a „děda“ platí z pohledu
      mluvčího, ne tazatele.
   2. Nálezy slovníku zkomolenin (`<S>/zkomoleniny.md`, řádky `- „X“ → **Y** (zdroj)`; na začátku stačí prázdný soubor):
      `… jmena-trideni <D> --navrhy <D>/navrhy-jmen.json --slovnik <S>/zkomoleniny.md --prepisy <plaud-transaction.json všech nahrávek> --jmena <S>/slovnik-jmen.md --jen-vypis-slovniku`
      vypíše JSON nálezů, které v návrzích ještě nejsou – připoj je do `navrhy-jmen.json`. `--jmena` patří až za `--prepisy`.
   3. Nezávislý druhý přepis: `<PY> <SKILL_DIR>/scripts/whisper_jmena.py <D> --navrhy <D>/navrhy-jmen.json` – úsek ± 10 s kolem
      každého návrhu bez promptu a bez slovníčku. Neshoda = nepotvrzeno, ne vyvráceno.
   4. **Kritik:** všechny návrhy jedním zadáním pomocníkovi s čerstvým kontextem (nikdy slabší model než autor návrhů)
      s cestami k `navrhy-jmen.json`, `plaud-transaction.json` a `whisper-jmena/*.txt`. Ke každému návrhu: je původní slovo
      běžné slovo? je nové jméno jiná osoba nebo obec? dává věta smysl s opravou i bez? slyšel totéž Whisper? Podle odpovědi
      zapiš ke každému návrhu `"kritik": "PONECHAT"` nebo `"kritik": "VYŘADIT"` (přesně takto).
   5. **Třídění (zúžený postup; vždy, i s prázdným polem `[]`):** tentýž příkaz jako v bodě 2 bez `--jen-vypis-slovniku`, volitelně
      `--nikdy-automaticky <S>/nikdy-automaticky.txt` (jména, která jsou zároveň běžná slova; vzor
      [priklad/nikdy-automaticky.txt](priklad/nikdy-automaticky.txt)). Automaticky projde jen návrh, u kterého platí vše:
      nové jméno je položka slovníku, není běžné slovo ani na seznamu; původní slovo není běžné slovo ani jiné skutečné
      jméno; kritik ho ponechal; Whisper nové jméno slyšel víckrát, než stojí v okolním textu, nebo je dvojice doložená ve
      slovníku zkomolenin. Ostatní s „PONECHAT“ jdou na stránku ke schválení.
   U první nahrávky (bez `--zuzene`) se body 7.1–7.4 dělají až po dokončení (krok 9b) a bod 5 odpadá.
8. **Jedna stránka ke kontrole** (zúžený postup): `… stranka <D>` → `<D>/kontrola/index.html` se skupinami Neznámé hlasy,
   Nejrizikovější repliky (nejvýš 10), Slepý vzorek – bez návrhu (6 replik) a Sporná jména. Otevři ji uživateli; vložený
   výsledek ulož do `<D>/kontrola/vysledek.txt`. Po každém novém `prirad` nebo třídění stránku vyrob znovu.
   U první nahrávky `stranka` nejde (kód 1): stránku kontroly mluvčích vyrobil už `prirad` (`<D>/kontrola/index.html`, bez jmen)
   – po kroku 6 ji ukaž uživateli a výsledek ulož stejně.
9. **Dokončení:** `… dokonci <D> --vysledek <D>/kontrola/vysledek.txt --banka <B> --denik <deník kvality.md>` → `<D>/prepis.md`,
   `<D>/prepis.json` (opravy jmen nesou `[G]`, `(?)` = mluvčí nejistý), otisky potvrzené uživatelem do banky a řádek deníku
   kvality (deník se založí sám). Zúžený postup tím zapíše i `<D>/jmena/pouzito.json`.
   **9b – jména u první nahrávky:** body 7.1–7.4 nad `<D>/prepis.json`, pak `… jmena-stranka <D> --navrhy <D>/navrhy-jmen.json`
   → stránku `<D>/jmena/index.html` ukaž uživateli, výsledek ulož do `<D>/jmena/vysledek.txt` →
   `… jmena <D> --navrhy <D>/navrhy-jmen.json --vysledek <D>/jmena/vysledek.txt` (opraví `prepis.json` a `prepis.md`,
   zapíše `<D>/jmena/pouzito.json`).
   **9c – slovník zkomolenin** (až když existuje `<D>/jmena/pouzito.json`): přidej **jen dvojice, které uživatel na stránce
   schválil** (pole `schvaleno`) řádkem `- „X“ → **Y** (<nahrávka>, potvrdil uživatel)` nad nadpis `## Jen ke schválení`; když je
   levá strana běžné slovo nebo skutečné jméno, pod něj. Slovník zkontroluj:
   `<PY> <SKILL_DIR>/scripts/oprava_jmen.py kontrola <S>/zkomoleniny.md <plaud-transaction.json všech nahrávek> --jmena <S>/slovnik-jmen.md`.
10. **Fakta do stromu** (datum, místo, kdo kde pracoval a bydlel) z přepisu nikdy přímo: nejdřív poslech výřezu zvuku
    uživatelem a porovnání s doklady. Jádro je níž; zkušenosti jsou ve `znalosti/rozhovory-s-rodinou-nahravky.md`, podrobný
    postup zápisu do stromu nese skill `rodokmen-jistota`:
    - kandidát na fakt nese nahrávku, čísla replik, mluvčího a druh zdroje (čteno z papíru, vyprávění, z doslechu, dohad, tazatel);
    - citovaná replika nese celé tvrzení a patří skutečnému mluvčímu – otázka tazatele s přitakáním není výpověď;
    - poslech potvrzuje, že věta zazněla, ne vývod z ní; vývod a dohad se zapisují odděleně od řečeného;
    - rozpor paměti s dokladem: platí doklad, rozpor do poznámky; zkomolená čísla a data jdou k ověření ze skenu;
    - kdo je kdo se nerozhoduje z jedné repliky: hledej jméno i přezdívky ve všech přepisech a čti okolí aspoň 15 replik.

## Nastavení Whisperu a proč
Oba skripty (`prepis_slova.py`, `whisper_jmena.py`) volají Whisper s **časy slov** (bez nich nejde přiřadit slovo mluvčímu ani
vyříznout úsek), s **vypnutým `condition_on_previous_text`** (text předchozího úseku se nedává jako kontext, aby se chyba jedné
věty nepřenášela do dalších; zvlášť jsme to neměřili) a **bez prahu halucinací** – na dialogu ořezával skutečnou řeč. Jazyk je
čeština (`--jazyk cs`). `whisper_jmena.py` přepisuje bez promptu a bez slovníčku: slovo v promptu, které v nahrávce nepadlo,
Whisper do přepisu dosadil.

## Co je změřeno a co ne
Všechna čísla jsou z replik Plaudu na jedné rodině (sedm nahrávek jedné návštěvy, jeden ručně označený vzorek) – ber je jako
řád, ne jako zákon:
- text: Plaud proti Whisperu large-v3 **129 : 42** lepších míst podle slepého hodnotitele bez poslechu (Whisper ve výchozím
  nastavení; skill má vypnuté `condition_on_previous_text` a zapnuté časy slov `word_timestamps`, vliv jsme neměřili);
- otisk hlasu souhlasil s ručně opraveným označením Plaudu u **211 z 244** replik;
- ruční postup (vzory z téže nahrávky) **223 z 236**, zúžený postup **221 z 236**, nejslabší osoba **85 %**;
- slepý vzorek v provozu: **2 chyby z 16** replik (o dalším zmenšení stránky až od 30 replik vzorku bez chyby).

**Cesta z telefonu je jen vyzkoušená, přesnost jsme neměřili.** Zkouška na 5minutovém výřezu jedné nahrávky: 791 slov,
51 replik, 3 mluvčí; přepis 26 s (model už stažený), rozdělení podle mluvčích 2 min 26 s, otisky a stránka ukázek prošly.
Počítej se třemi rozdíly proti Plaudu (nic z toho jsme neměřili):
1. Text přepisu dává jen Whisper, který v našem srovnání proti Plaudu prohrál 129 : 42 (Whisper ve výchozím nastavení; skill má vypnuté `condition_on_previous_text`
   a zapnuté časy slov `word_timestamps`, vliv jsme neměřili) – čekej víc chyb v textu.
2. Značky mluvčích i otisky hlasu jsou z téhož modelu, takže kontrola „značka × otisk“, na které stojí výběr rizikových replik
   u Plaudu, tu nemá stejnou sílu – ukázky a stránku kontroly poslouchej pečlivěji.
3. Pravidlo třídění „Whisper slyšel jméno víckrát než přepis“ se u přepisu z Whisperu uplatní zřídka, takže víc návrhů jmen
   skončí na stránce ke schválení.

## Měření vlastní přesnosti
Hlavní číslo je chybovost slepého vzorku v deníku kvality (souhrn nad tabulkou dává horní mez chybovosti); méně kliknutí
není zlepšení. Po změně prahů, výběru ukázek nebo kódu změř přiřazení proti ručně označenému vzorku jedné nahrávky
(`zlato.json` = `{"repliky": [{"i": 0, "zlato": "Jméno"}, …]}`, `null` = nerozhodnuto):
`<PY> <SKILL_DIR>/scripts/regrese_mluvci.py <D> <zlato.json> --zuzene --banka <B> --osoby "A,B,C"` (jen čte; vypíše správně /
chybně / neznámý hlas, přesnost po osobách a bránu s pevným prahem 91,5 % celkem (= náš ruční postup 94,5 % minus 3 body) a 80 % na osobu;
vlastní ruční postup změříš během bez `--zuzene` – ten vypíše jen celkové počty správně / chybně / neznámý hlas, které si
přepočti na procenta; přesnost po osobách a řádek brány vypíše jen běh s `--zuzene`).
Vždy čti přesnost po osobách – celková přesnost skryje osobu, kterou metoda úplně vyřadí. Přiřazovat podle banky místo vzorů
téže nahrávky smí až po třech nahrávkách, kde banka nevyjde hůř (sloupce deníku); rozhoduje uživatel.

## Pasti
| Past | Obrana |
|---|---|
| slovo v promptu Whisperu, které v nahrávce nepadlo, se objeví v přepisu | do promptu jen jména doložená k té nahrávce; druhý přepis jmen bez promptu |
| celková přesnost skryje vyřazenou osobu | přesnost vždy po osobách |
| mluvčí určený podle obsahu věty | vzory potvrzuje poslech, obsah klame |
| dítě bez vlastního vzoru vyjde nejblíž ženě | děti ohlásit jmenovitě a dát jim ukázku |
| neohlášený člověk se tiše rozdělí mezi rodinu | otázka „kdo mluví“, práh neznámého hlasu, kolo ukázek pro nepojmenovaný hlas |
| Whisper vymýšlí (počítání, „titulky“, adresy webů) | u Plaudu Whisper jen na krátké úseky; u cesty z telefonu poslech před každým faktem |
| odkaz na zvuk z Plaudu vyprší | stáhnout v témže kroku |
| dvě stránky kontroly vedle sebe | stránka nese název nahrávky; výsledek jiné nahrávky nástroj odmítne |

## Hotovo je, když
- `<D>/prepis.md` a `prepis.json` existují, `dokonci` skončil kódem 0 a deník kvality má řádek nahrávky;
- do banky šly jen otisky potvrzené uživatelem a do slovníku zkomolenin jen dvojice, které schválil;
- vynechané pasáže nesou `[vynecháno]` a nic z nahrávky, otisků ani banky není v repozitáři ani v cizí službě;
- žádný fakt nešel do stromu bez poslechu výřezu a porovnání s doklady.

## Časté chyby
| Chyba | Správně |
|---|---|
| nechat odkaz na zvuk z Plaudu „na později“ | platí 5 minut – stáhnout hned |
| potvrdit vzor podle obsahu věty | vzory potvrzuje poslech |
| nechat „jiný: Alenka“ vedle „Alena“ | sjednotit na tvar z banky před `prirad` |
| spustit `prirad` po druhém kole jen s novým výsledkem | předat výsledky **všech** kol |
| `--zuzene` bez `--osoby` nebo `--banka` | kód 1; bez odpovědi na „kdo mluví“ `ukazky` bez `--zuzene` |
| ukázat uživateli stránku z `prirad` u zúženého postupu | finální stránku dělá `stranka` po `jmena-trideni` |
| `stranka` nebo `dokonci` bez `jmena-trideni` (zúžený postup) | třídění vždy, i s prázdnými návrhy `[]` |
| `ukazky` bez `--osoby` u první nahrávky | kód 1 – s prázdnou bankou je odpověď „kdo mluví“ nutná |
| návrh bez pole `kritik` | ke každému návrhu `PONECHAT` nebo `VYŘADIT` |
| `--prepisy` jen z této nahrávky | `plaud-transaction.json` všech nahrávek (běžná slova se počítají přes všechny) |
| `--slovnik` u `dokonci` v zúženém postupu | kód 1; slovník jde přes `jmena-trideni` |
| starý výsledek stránky po novém `prirad` nebo třídění | stránku vyrobit znovu, jiný otisk = kód 1 |
| zapsat do slovníku zkomolenin i automatické opravy | jen dvojice schválené uživatelem |
| číslovat repliky podle `prepis.md` od 1 | index z `prepis.json` / `plaud-transaction.json` od 0 |
| zapsat do banky odhad stroje | do banky jen repliky potvrzené uživatelem (dělá `dokonci`) |
| `rozdel_mluvci.py --prepsat` nad složkou z Plaudu | přepíše i stažený zvuk; pro nahrávku z telefonu vždy nová složka |
| stavět banku hlasů bez měření | napřed změřit přesnost na nahrávce, která v bance není (banka se postaví bez ní a zkusí ji poznat) – prohozená jména dvou mluvčích se poznají jen tak |
| do nápovědy přepisovacího modelu (`initial_prompt`, `hotwords`) dát slovo z vlastní ukázky | jen jména doložená z podkladů k té nahrávce; nedoložené slovo model do přepisu vnutí (23. 11. 2026 povolání, které v nahrávce nezaznělo) |

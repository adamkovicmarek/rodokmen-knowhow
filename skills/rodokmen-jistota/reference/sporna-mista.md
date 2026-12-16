# Sporná místa: jak je předložit uživateli a co se s verdiktem děje

Založeno 29. 11. 2026 z našeho pravidla z 22. 11. 2026 (uživatel je rozhodčí sporných čtení) a z běhů 26.–29. 11. 2026.
Spor čtení nerozhoduje model, kritik ani pomocník – rozhoduje jiný doklad splňující podmínky bodu 2 (uživatel ho na stránce jen vidí), jinak uživatel.

**Výjimka jen na výslovné rozhodnutí uživatele: komise tří modelů** (u nás od 13. 12. 2026 před uzávěrkou prvního vydání).
Tři silné modely (u nás dva modely Claude a jeden model jiného výrobce) hlasují nad stejnou kartou podle pravidel hlasování sepsaných
předem a rozhodnou, **co se píše** (čtení, jméno, datum, dům, ztotožnění). Rozhodnutí komise **není doklad a nezvedá stav jistoty**,
vede se v samostatném seznamu rozhodnutí a uživatel ho může kdykoli zvrátit; jeho vlastní verdikty komise nepřehlasuje.
Přejmenování osoby, sloučení osob, odpojení větve a nový předek jen jednomyslně (3 : 0), odpojení blízkých generací navíc se
souhlasem uživatele. U nás 666 rozhodnutí, data změnilo 174, 223 míst komise nerozhodla. Meze, které jsme zapsali: shoda modelů
nad stejným podkladem není nezávislé ověření a chyba v podkladu karty projde všemi třemi (u jedné karty se to stalo).
Mimo komisi (samotný pomocník, kritik, jeden model) platí pravidla níž beze změny.

## Co je sporné místo
Místo v zápisu, kde se čtení rozcházejí a rozdíl mění údaj v datech nebo ztotožnění osoby: číslice (věk, dům, den), příjmení,
slovo nesoucí vztah. Pravopisné podoby téhož jména (cz/tz, w/v) sporné místo nejsou.

## Postup
1. **Sběr během běhu:** každý zapisovatel dávky vede soubor sporných míst dávky (klíč zápisu, pole, naše čtení, čtení naslepo,
   co by rozdíl změnil). Do dat jde naše čtení se značkou nejistoty; nic se nepřejmenovává.
2. **Nejdřív oddělit, co se nerozhoduje čtením.** Část sporů rozhodne jiný doklad (křest sourozence, úmrtí s věkem, dům v jiném
   zápisu) – u těch se modely nepouštějí a píše se, který doklad spor rozhodne a kde ho hledat. U nás 29. 11. 2026: 7 z 61 míst.
   **Jiný doklad smí spor rozhodnout (6. 12. 2026), když platí všechno:** je to jiná událost (jiný rok nebo jiná kniha, ne jiný
   zápis téhož písaře téhož dne), spornou věc uvádí jasně (sporné slovo v něm samo nemá „(?)“ a čtení naslepo ho nečte jinak)
   a ztotožnění osob v něm stojí na domu, rodičích nebo manželovi, ne jen na jménu. Pak se zapíše „rozhodnuto jiným zápisem:
   <klíč nebo snímek> – <co v něm stojí>, <datum>“, jistota se nastaví podle `cteni-zapisu.md` a na stránce sporných míst se
   uživateli jen ukáže (může verdikt zvrátit). Chybí-li kterákoli podmínka, je to jen „opora jiným zápisem … – rozhodne uživatel“
   a jistota se nezvedá. Doklad: v nočním běhu 5.–6. 12. 2026 dvě oponentury vrátily „rozhodnutí“ postavená na zápisu
   s otazníkem nebo na vlastním zvětšení se znalostí cíle.
3. **Názory dalších čtenářů ke zbytku:** čtení naslepo samostatným procesem (`validace-druhym-modelem.md`; 29. 11. 2026 silnější
   model, 51 výřezů v šesti dávkách; nejvýš jeden zápis téže rodiny v dávce), GPT a PERO jako detektory, třetí zvětšení s porovnáním
   tvarů téže ruky na téže straně.
4. **Síla doporučení** (29. 11. 2026, 54 sporů čtení: 8 silných, 31 slabých, 15 bez doporučení):
   - silné = dvě nezávislá čtení naslepo a zvětšení ukazují na totéž;
   - slabé = jedno čtení naslepo se zvětšením, nebo zápis jinou rukou, který nesplní podmínky bodu 2;
   - žádné = čtení se rozcházejí a zvětšení spor nerozhodne.
   Shoda modelů není doklad. U sporů rozhodovaných čtením se píše „doporučuji“, nikdy „rozhodnuto“; „rozhodnuto“ smí stát jen
   u jiného dokladu podle bodu 2.
5. **Stránka pro uživatele v prohlížeči** (u nás HTML stránka generovaná skriptem z dat projektu): u každého místa výřez s rámečkem,
   zvětšenina, poloha na celé straně, srovnávací tvary téže ruky, náš názor, co četl který čtenář, síla doporučení a **co se
   v datech změní, když doporučení potvrdí**. Nahoře místa, která mění data nebo ztotožnění, pak spory čtení podle síly doporučení.
   Uživatel odpovídá na stránce (u nás tlačítko stáhne odpovědi jako JSON).
   **Tabulkový doklad (sčítací arch, tabulková matrika, rejstřík, soupis) – 5. 12. 2026:** u místa nejdřív obrázek záhlaví
   s očíslovanými sloupci a pod ním tabulka „číslo sloupce – přepis záhlaví – co to znamená“ (aspoň čtený sloupec a oba sousední).
   Na každém obrázku je čtená buňka v barevném rámečku a sousední sloupce, které nesou podobný údaj (datum narození × od kdy bydlí,
   věk × rok), v rámečku jiné barvy s popiskem. Otázka jmenuje sloupec, řádek i barvu rámečku („čti jen buňku v červeném rámečku –
   sloupec 7, datum narození, řádek 15“). Na víc obrázků téhož archu stejné barvy pro stejné sloupce.
   Doklad: uživatel popsal čtení polohou („vlevo nahoře“, „vpravo nahoře“) a řídící konverzace mu o týden později přiřadila
   čtení sousedního sloupce (od kdy bydlí) místo data narození – zásadní nález oponentury.
6. **Čtení uživatele se cituje jen ze souboru jeho odpovědí** (soubor stažený ze stránky, kopie do projektu), doslova
   a s názvem obrázku, nikdy z textu pomocníka nebo z paměti. Popsal-li uživatel polohu („vlevo nahoře“), přelož ji na číslo
   sloupce podle obrázku, na který odpovídal, a obojí zapiš do deníku.
7. **Zápis verdiktu:** jen kde si je uživatel jistý. Zapisuje se vedle čtení modelů s poznámkou „rozhodl uživatel (člověk, ne znalec
   paleografie), datum“; nic se nemaže. Kde nehodnotí, spor zůstává. Verdikt smí být i „pracovní volba pro další hledání“ – pak se
   jméno osoby a stav jistoty nemění do dokladu (26. 11. 2026 u rodného příjmení jedné osoby s odhadem uživatele „asi 90 %“).

## Co se bez uživatele nedělá
(Neplatí pro rozhodnutí komise modelů podle výjimky nahoře; ta má vlastní pravidlo 3 : 0.)
- **Přejmenování osoby** podle nového čtení, i když nové doklady vypadají jednoznačně (29. 11. 2026: tři křty z 90. let 18. století
  s jiným příjmením matky – zapsány, osoba nepřejmenována, doporučení na stránce).
- **Sloučení při ztrátě předků.** Když se stejný manželský pár objeví ve dvou větvích stromu (sestry provdané do dvou linií),
  osoby se neslučují: zapíšou se obě osoby, oba výklady, otázka do seznamu otevřených otázek a sporné místo. 29. 11. 2026 stála
  ztráta předků jen na stavu „odvozeno“ a kontrola průběhu našla výklad, na který věk seděl lépe.
- **Převzetí „spor rozhodnut“ z výsledku pomocníka** (viz `nocni-beh.md`).

## Časté chyby
| Chyba | Jak se jí vyhnout |
|---|---|
| doporučení napsané jako rozhodnutí | slovo „doporučuji“ a síla; data až po verdiktu |
| sloupec čtenáře vypadá úplný, ač četl jen část (GPT 13 z 51) | u každého čtenáře napsat, kolik výřezů četl a proč ne všechny |
| spor, který rozhodne jiný doklad, poslaný čtenářům | krok 2 – nejdřív oddělit |
| stránka bez věty, co se v datech změní | uživatel pak neví, na čem jeho volba visí |
| tabulka „kdo co četl“ psaná autorem karty z hlavy (13. 12. 2026: prohozené „náš přepis × čtenář bez nápovědy“, čtení jiného křtu připsané sousednímu, úmrtí syna vydané za úmrtí otce) | řádky „kdo co četl“ a počty čtení skládat skriptem z přepisů a ze souborů čtení naslepo podle klíče zápisu, ne opisem; stránku před otevřením uživateli dostane kritik a po přidání karet znovu |
| u tabulkového dokladu uživatel čte jiný sloupec, než o který jde, nebo mu ho přiřadíme | záhlaví s čísly sloupců, barevné rámečky, otázka jmenuje sloupec (bod 5); čtení uživatele jen ze souboru odpovědí (bod 6) |

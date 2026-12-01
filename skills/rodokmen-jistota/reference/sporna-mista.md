# Sporná místa: jak je předložit uživateli a co se s verdiktem děje

Založeno 29. 11. 2026 z našeho pravidla z 22. 11. 2026 (uživatel je rozhodčí sporných čtení) a z běhů 26.–29. 11. 2026.
Spor čtení nerozhoduje model, kritik ani pomocník – rozhoduje druhý zápis jinou rukou, pramen jiného druhu, nebo uživatel.

## Co je sporné místo
Místo v zápisu, kde se čtení rozcházejí a rozdíl mění údaj v datech nebo ztotožnění osoby: číslice (věk, dům, den), příjmení,
slovo nesoucí vztah. Pravopisné podoby téhož jména (cz/tz, w/v) sporné místo nejsou.

## Postup
1. **Sběr během běhu:** každý zapisovatel dávky vede soubor sporných míst dávky (klíč zápisu, pole, naše čtení, čtení naslepo,
   co by rozdíl změnil). Do dat jde naše čtení se značkou nejistoty; nic se nepřejmenovává.
2. **Nejdřív oddělit, co se nerozhoduje čtením.** Část sporů rozhodne jiný doklad (křest sourozence, úmrtí s věkem, dům v jiném
   zápisu) – u těch se modely nepouštějí a píše se, který doklad spor rozhodne a kde ho hledat. U nás 29. 11. 2026: 7 z 61 míst.
3. **Názory dalších čtenářů ke zbytku:** čtení naslepo samostatným procesem (`validace-druhym-modelem.md`; 29. 11. 2026 silnější
   model, 51 výřezů v šesti dávkách; nejvýš jeden zápis téže rodiny v dávce), GPT a PERO jako detektory, třetí zvětšení s porovnáním
   tvarů téže ruky na téže straně.
4. **Síla doporučení** (29. 11. 2026, 54 sporů čtení: 8 silných, 31 slabých, 15 bez doporučení):
   - silné = dvě nezávislá čtení naslepo a zvětšení ukazují na totéž;
   - slabé = jedno čtení naslepo se zvětšením, nebo zápis jinou rukou při rozcházejících se čteních;
   - žádné = čtení se rozcházejí a zvětšení spor nerozhodne.
   Shoda modelů není doklad. Všude se píše „doporučuji“, nikdy „rozhodnuto“.
5. **Stránka pro uživatele v prohlížeči** (u nás HTML stránka generovaná skriptem z dat projektu): u každého místa výřez s rámečkem,
   zvětšenina, poloha na celé straně, srovnávací tvary téže ruky, náš názor, co četl který čtenář, síla doporučení a **co se
   v datech změní, když doporučení potvrdí**. Nahoře místa, která mění data nebo ztotožnění, pak spory čtení podle síly doporučení.
   Uživatel odpovídá na stránce (u nás tlačítko stáhne odpovědi jako JSON).
6. **Zápis verdiktu:** jen kde si je uživatel jistý. Zapisuje se vedle čtení modelů s poznámkou „rozhodl uživatel (člověk, ne znalec
   paleografie), datum“; nic se nemaže. Kde nehodnotí, spor zůstává. Verdikt smí být i „pracovní volba pro další hledání“ – pak se
   jméno osoby a úroveň jistoty nemění do dokladu (26. 11. 2026 u rodného příjmení jedné osoby s odhadem uživatele „asi 90 %“).

## Co se bez uživatele nedělá
- **Přejmenování osoby** podle nového čtení, i když nové doklady vypadají jednoznačně (29. 11. 2026: tři křty z 90. let 18. století
  s jiným příjmením matky – zapsány, osoba nepřejmenována, doporučení na stránce).
- **Sloučení při ztrátě předků.** Když se stejný manželský pár objeví ve dvou větvích stromu (sestry provdané do dvou linií),
  osoby se neslučují: zapíšou se obě osoby, oba výklady, otázka do seznamu otevřených otázek a sporné místo. 29. 11. 2026 stála
  ztráta předků jen na úrovni 4 a kontrola průběhu našla výklad, na který věk seděl lépe.
- **Převzetí „spor rozhodnut“ z výsledku pomocníka** (viz `nocni-beh.md`).

## Časté chyby
| Chyba | Jak se jí vyhnout |
|---|---|
| doporučení napsané jako rozhodnutí | slovo „doporučuji“ a síla; data až po verdiktu |
| sloupec čtenáře vypadá úplný, ač četl jen část (GPT 13 z 51) | u každého čtenáře napsat, kolik výřezů četl a proč ne všechny |
| spor, který rozhodne jiný doklad, poslaný čtenářům | krok 2 – nejdřív oddělit |
| stránka bez věty, co se v datech změní | uživatel pak neví, na čem jeho volba visí |

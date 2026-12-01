---
tema: Rodokmen s Claude Code – čtení rukopisu modely, čtení naslepo a OCR
autor: Marek
vytvoreno: 2026-11-05
aktualizovano: 2026-11-29
platnost_do: 2027-05        # modely se mění rychle; čísla platí pro verze uvedené u nich
jistota: vyzkouseno
tagy: [genealogie, rukopis, kurent, ocr, pero, gpt, claude, validace]
---

# Čtení rukopisu modely, čtení naslepo a OCR

## 1. Co jsme změřili (28. 10. – 5. 11. 2026)

| Čtenář | Na co ho používáme | Co jsme naměřili |
|---|---|---|
| **Claude Opus** | čtení rukopisu, latinské a maďarské formuláře, kurent | Hlavní čtenář. Jako druhý čtenář naslepo (jen snímek a poloha zápisu) odhalil u pomocníka slité řádky i spletený měsíc. Sám chybuje tam, kde chybují i ostatní čtenáři téhož výřezu (oddíl 3). **Čtení naslepo nad kurentem 1790–1850 je jen detektor:** v noci 5.–6. 11. 2026 četl naslepo 48 zápisů; z 61 sporných míst rozhodlo třetí čtení 56 – 55× platilo naše původní čtení, 1× čtení naslepo. |
| **Claude Sonnet** | hledání, listování, rejstříky | Jedním průchodem kurentu: 3 vážné chyby (takové, které by šly do dat jako špatný údaj) ve 3 zápisech – den sňatku přečtený z čísla domu, Matěj místo Václav, svědek přiřazený ke špatnému domu – a 2 ve 4 dalších (jiné příjmení, číslo domu přenesené z jiného zápisu). V jiné dávce slil dvě jména přes zlom řádku a spletl leden s únorem. Jeho čtení bereme jen jako nález a souřadnice. |
| **GPT-6-Astra** přes Codex CLI (předplatné ChatGPT) | sloupcové formuláře; poctivě hlásí, co nevidí | U těsného kurentu 1792–1818 chyba na 5 z 9 výřezů; u tištěných latinských formulářů 1852–1864 na 4 z 5 výřezů v údaji, který jde do dat (věk 24 místo 29, jiné příjmení matky, dům 57 místo 37). Dnes jen levný detektor míst k prověření. Jeden výřez trvá 2–3 minuty. Silnější model GPT Sol s předplatným v Codexu dostupný nebyl („model_not_found", 1. a 3. 11. 2026). |
| **Kritik** (čerstvý kontext, nikdy slabší model než autor dávky; do 10. 11. 2026 jsme chtěli jiný model) | závěry, ztotožnění, logika | V prvních pěti bězích pokaždé opravil závěr, nikdy samotné čtení: „nenalezen" není „nebyl", cizí strom není doklad. Až s vlastním zvětšením stran (třetí čtení) opravoval i čtení. |

### Měření čtenářů na 691 polích (6. 11. 2026)

Skriptem jsme porovnali 691 polí (jméno, rodiče, dům, datum, věk…) ze 104 zápisů se srovnávací hodnotou. Nejférovější je
srovnání na polích potvrzených **jiným zápisem**; na 65 polích, která přečetli všichni čtenáři:

| Čtenář | Přesnost (správně / s hodnotou) |
|---|---|
| Opus naslepo (samostatný proces mimo repozitář) | 94 % (61/65) |
| GPT-6-Astra přes Codex | 72 % (47/65) |
| PERO OCR, univerzální model | 58 % (38/65) |
| PERO OCR, dva modely pro rukopis | 51 % (33/65) |

PERO vrací neuspořádaný text; hodnoty k polím přiřazoval Claude se znalostí správné odpovědi, takže čísla PERO jsou spíš horní mez.

- Na všech 691 polích: Opus naslepo 90 %, GPT 81 % (jen 289 polí), PERO univerzální 75 %, PERO pro rukopis 52 %.
  Opus v hlavní práci vychází 99 %, ale má domácí výhodu – srovnávací hodnota vznikla z jeho čtení, takže je to horní mez.
- **Nejvíc chyb je u příjmení a rodičů.** U PERO jsou nejspolehlivější čísla (94 % proti 64 % u textu), u Opusu naslepo
  a GPT naopak křestní jméno (98 %) – číslo domu měl Opus naslepo na 90 %, GPT na 81 %.
- Čtení naslepo ve formě bloku JSON (pole po polích) dalo 95 %, volným textem 83 % – rozdíl ale míchá i druh písma.
- U každého čísla jsme psali 95% interval a pod 30 polí značku „orientační"; bez toho malé vzorky vypadají jako pravda.
- Závěr pro praxi: Opus naslepo jako detektor sporných míst, GPT a PERO jako levnější doplněk; neshodu nejdřív prověří třetí čtení tvaru písmen, a kde ani to nedá jistotu, rozhoduje uživatel.

## 2. Postup, který z toho vyšel

1. Pomocník najde zápis a dá souřadnice (snímek, strana, řádek).
2. **Druhé čtení naslepo** (Opus) bez přístupu k našim datům a přepisům.
3. Neshodu rozhodne **třetí zvětšení snímku s porovnáním tvaru písmen téže ruky na téže straně**. Nehlasuje se.
   Čtení naslepo je detektor míst k prověření, ne hlas: shoda s naším čtením potvrzuje jen rozhodující pole
   (jméno, datum, dům), neshoda posílá pole na třetí čtení.
4. **Shoda čtení jednoho výřezu není doklad** (oddíl 3). Nezávislý je jiný zápis jinou rukou nebo pramen jiného druhu.
   Do té doby jméno nese „(?)".
5. Rozdíl čtení se neřeší odhadem, co se „hodí do stromu". Pomocník nám dosadil jméno otce podle očekávání a přitom četl
   sousední řádek.
6. K výřezu řádku vždy i výřez záhlaví strany – bez něj druhý čtenář neurčí rok ani význam sloupců.

## 3. Případ, který změnil pravidla: tři shodná čtení, všechna špatně

Rodné příjmení matky nevěsty v zápisu sňatku 1839 (Lázně Bělohrad). Čtení:

- naše první čtení „Hnaičová (?)",
- Opus naslepo „Zraisková (?)",
- GPT-Astra „Znajdrová (?)",
- třetí čtení se zvětšením: rozhodnuto „Z[n/r]aisková (?)".

Téhož odpoledne našel jiný zápis – křest dcery z roku 1818, jiný písař – „dcera po † Wáclawowi Hrnčjři sedláku" a táž ruka
na téže straně píše „Karel Hrnčjř". Správně je **Hrnčířová**. Všichni čtenáři mapovali písmeno po písmenu stejně chybně
(H→Z, r→n, č→i, ř→k): sdílejí tutéž ruku, týž šum a týž výřez. Při zpětném zvětšení byly v zápisu 1839 vidět dva háčky nad slovem.

Poučení: **tři čtení téhož výřezu nejsou nezávislá.** U rodného příjmení z jediného zápisu hledej druhý zápis jinou rukou
(křest dítěte, druhý sňatek, úmrtí) dřív, než „rozhodneš". Věta „ověřeno třemi nezávislými čteními" byla přehnaná.

## 4. Čtení naslepo musí být opravdu naslepo

Do 5. 11. 2026 dostával náš druhý čtenář výřezy pojmenované `obec_krest_jmeno_prijmeni_rok.jpg` a jako pomocník spuštěný
v témže projektu měl v kontextu poslední zprávy, seznam souborů, pokyny projektu a paměť – tedy jména. První oprava
(očíslované výřezy a zákaz `git log`) kanál nezavřela; kritik spuštěný stejným způsobem vypsal, která jména z kontextu zná. Dopad na dřívější čtení
jsme neměřili.

Jak to děláme teď:
1. Skript `slepa_davka.py` (ve skillu [`rodokmen-jistota`](../../../skills/rodokmen-jistota/)) zkopíruje výřezy jako `z_01.jpg`, `z_02.jpg`…
   do složky **mimo repozitář**; klíč (který výřez je čí) zůstane mimo dávku.
2. Čtenář běží jako **samostatný proces** v té složce: `claude -p "<zadání>" --model opus --allowedTools "Read"`.
   Žádný pomocník spuštěný z hlavní konverzace.
3. Na konci se čtenáře zeptáme, co zná z kontextu. Vyzkoušeno 5. 11. 2026 na jednom výřezu: 37 s, přepis po sloupcích,
   z kontextu znal jen tři jména z obecných pokynů.
4. **Pozor na vlastní hooky Claude Code.** Samostatný proces `claude -p` spouští i hooky z tvého globálního nastavení. Náš hook,
   který kontroluje závěrečnou zprávu pro uživatele, vracel odpověď se třemi a více otazníky k přepsání – a čtenář naslepo píše
   otazník u každého nejistého čtení. Ze 285 běhů čtení naslepo vrátil 122; ve 27 z nich po přepsání ubylo značek nejistého čtení (?)
   a v 5 zmizely všechny (zjištěno 28. 11. 2026). Čtení, které čtenář původně označil za nejisté, tak mohlo vypadat jako jisté.
   Oprava: hook strojové běhy přeskakuje; po každé změně hooků jedno zkušební čtení výřezu s nejistým místem a kontrola, že
   v přepisu konverzace je jediná odpověď a otazníky v ní zůstaly.
5. **Na noční dávku druhého modelu nespoléhej.** GPT přes Codex vyčerpal 29. 11. 2026 ve 3:16 limit předplatného ChatGPT
   a přečetl jen 13 z 51 výřezů (obnova v 8:09); čtení naslepo samostatným procesem doběhlo 51 z 51. U každého čtenáře piš, kolik
   výřezů skutečně četl – neúplný sloupec jinak vypadá jako úplný.

## 5. Strojové čtení (OCR)

- **PERO OCR** (pero-ocr.fit.vutbr.cz, VUT Brno, účet zdarma) – **změřeno 5. 11. 2026 na 5 výřezech, nezařazeno.**
  Model „Czech Handwritten", detektor řádků Handwritten. Kontrolní čitelné úmrtí 1848: správně 3 z 5 polí (číslo domu,
  věk, povolání), špatně datum (rok „18 2 8" místo 1848) a obě příjmení. Ze tří míst, kde chybovali naši čtenáři, trefil
  jedno (den 11 × 4), rodné příjmení Hrnčířová četl „Hroijřowy" a jméno otce „Vencl" místo „Wácl.". Předem stanovený
  práh (4 z 5 u kontrolního výřezu a aspoň jedno sporné místo) nesplnil. Používáme ho nejvýš jako detektor jako GPT:
  upozorní na místo, čtení nepovyšuje. Jednou dal nezávislý strojový hlas ve sporném slově (sedláka × pekaře).
  Export PAGE XML se nám stáhnout nepodařilo, text jsme opsali z obrazovky.
- **PERO – zkouška nastavení 28. 11. 2026** (4 nastavení na 6 sporných výřezech kurentu 1802–1854). Služba nabízí rozložení
  stránky (Universal / Printed / Handwritten / Experimental), model čtení a jazykový model. Nejsouvislejší text dal **model
  Universal Transformer s rozložením Handwritten, bez jazykového modelu**; druhý byl Czech Handwritten Adaptive (hodí se jako
  kontrolní běh). Kurrent (visual transcription style) český kurent rozpadá na nesmyslná slova a jazykový model Czech Lidove
  noviny „opravuje“ k moderním slovům (Curatus → „Stratus“) – na matriky škodí. Ani nejlepší nastavení nerozhodlo sám žádný ze 6 sporů;
  u 4 se klonilo k jednomu čtení a u jednoho bez nápovědy přečetlo třetí variantu příjmení, která sedí na osobu z jiného zápisu.
  Závěr se nemění: **další nezávislý detektor, ne doklad**; data se podle PERO neměnila, místo šlo uživateli jako sporné.
  Starší měření (6. 11. 2026, 691 polí ze 104 zápisů): PERO univerzální 75 % polí správně, GPT 81 %, silný model Claude naslepo 90 %.
- **PERO má frontu úloh:** 29. 11. 2026 čekala úloha se 49 výřezy od 3:12 do konce nočního běhu bez výsledku. Nahrávej přes den.
- **Strojové přepisy v databázích** (MNL soupis 1828, rejstříky FamilySearch a Ellis Island) jsou OCR nebo indexace
  dobrovolníky a komolí jména: „Rosztás" → „Kostás", „Mihal Adamkovics" → „Vihab Adumkovicz". Hledej podle bydliště, věku
  a zkráceného kmene s hvězdičkou.
- **Tištěné PDF s textovou vrstvou** (soupis 1651) mívá pokažené kódování; převod cp1252 → cp1250.

## 6. Písařské pasti, které nás stály čas

| Past | Případ | Obrana |
|---|---|---|
| **číslice 4 × 11** | otevřená čtyřka dvou písařů: sňatek čtený 4. 5. místo 11. 5., narození 4. 6. místo 11. 6. | porovnat s jinou čtyřkou nebo jedenáctkou téže ruky na téže straně |
| **7bris, 8bris, 9bris, Xbris** | 7bris je září, Xbris prosinec; „6. X." v raných maďarských zápisech je 6. prosince | čtenář napíše, jak zkratku vyložil |
| **číslo zápisu × den** | „13. 3. Junii" = zápis číslo 13, 3. června | číst podle záhlaví sloupců |
| **číslo domu čtené jako věk** | úmrtí 1852–1853 | uložit záhlaví a číst podle něj |
| **kmotři místo rodičů** | rejstřík udělal z kmotrů (kněz s manželkou, navíc škrtnutí) rodiče; cizí strom chybu převzal | rejstřík je ukazatel, čte se snímek |
| **idem, ditto, eodem** | „ditto" čtené jako nový měsíc | dohledat, k čemu se vztahuje |
| **jazyk knihy** | jedna fara psala latinsky ještě 1884, sousední maďarsky od 1882 | určuje ho farář a formulář, ne rok |
| **plebejus** | všichni nešlechtici v knize dostali totéž slovo | nečíst jako „chudý" ani „sedlák" |
| **kněz jako kmotr** | řeckokatolický kněz měl manželku; titul u jména znamená kněz, ne rodič | shoda příjmení s knězem příbuzenství nedokazuje |
| **dvoustrana s rodiči vpravo** | pomocník četl 5. řádek místo 6. a dosadil očekávané jméno otce | zarovnat řádky čísly domů na obou stranách |
| **slité řádky přes zlom** | dvě příjmení („Pilaře / Sedlaka") čtena jako jedno neexistující | číst po sloupcích, zlom řádku označit v přepisu |
| **velké T se zavinutou příčkou × F** | matku dětí četli čtenář naslepo i GPT shodně „Farkas", správně „Takács" | iniciálu porovnat s T v jiném slově téže ruky |
| **J × L, K × R v jedné ruce** | iniciála obce čtená jako B, správně L podle „L" v jiném slově téhož zápisu | iniciálu porovnat s písmenem téže ruky ve známém slově |

Podrobná příručka k uherským formulářům, stavům, příčinám úmrtí a kalendáři: [`cteni-uherskych-matrik.md`](cteni-uherskych-matrik.md).

# „Není“ platí až po druhé cestě – jak zacházet s negativním výsledkem (od 23. 11. 2026)

Proč: 23. 11. 2026 pomocník po jednom dotazu do katalogu městského archivu napsal, že civilní matrika pro roky 1909–1919 „není online“
a že je potřeba žádost do archivu. Druhý pomocník ji týž den našel jiným dotazem (dotaz na zkratku řady ji nevrátil, dotaz na zkratku
s číslem svazku ano). Podobně 3. 11. 2026 „sčítání pro naše obce online není“ – 5. 11. se našlo ve fondu okresního úřadu. Při inventuře
celého deníku hledání se ukázalo pět takových „není“, která neplatila. Stejně jsme mohli odepsat jiné farnosti a matriky.

## Dva druhy negativu
- **A – o prameni:** svazek, kniha, rejstřík, sčítání nebo fond „neexistuje / není online / není digitalizován / v katalogu není /
  je bez snímků“.
- **B – o osobě v prameni:** „v knize není“, „v rejstříku není“, „bez nálezu“.

## Stupně ověření (píšou se ke každému negativu)
| Stupeň | Co znamená | Jak se smí formulovat |
|---|---|---|
| 0 | jeden dotaz nebo jeden pomocník, žádná druhá cesta | „dotazem X nenalezeno“ – nikdy „není“ |
| 1 | dva různé dotazy téhož nástroje (jiný tvar, zkratka, číslo svazku, bez diakritiky) | „v katalogu nenalezeno (dotazy X, Y)“ |
| 2 | dvě nezávislé cesty: jiný nástroj nebo portál, strom fondu v prohlížeči, soupis knih farnosti na webu archivu, katalog FamilySearch | „online není (ověřeno cestami X a Y, datum)“ |
| 3 | potvrzeno archivem (odpověď, inventář, úřední soupis) | „archiv potvrdil“ |

U druhu B odpovídá stupni 0 „orientačně“ (zmenšeně, jen rejstřík, bez prvního a posledního jména snímku), stupni 2 průchod s dokladem
rozsahu v plném rozlišení čtený po sloupcích a nezávisle zopakovaný nebo potvrzený jiným pramenem. Hledané datum musí ležet mezi
datem prvního a posledního zápisu prošlého úseku, měsíce čtené ze zápisů (`brief-agent-snimky.md`, pojistka 5).

## Pravidla
1. **Negativ stupně 0 a 1 není výsledek, je to položka k opakování.** Zapíše se do deníku s přesným dotazem a nástrojem a do seznamu
   nenalezeného (u nás `data/nenalezeno.md`: co se hledalo, čím, stupeň, co na tom visí, jak zkusit jinak).
2. **Druhou cestu dělá někdo jiný jiným postupem** – jiný pomocník s jiným zadáním nebo řídící session; ne tentýž dotaz znovu.
   Druhý dostane v zadání, co první zkoušel, a pokyn hledat jinak.
3. **Žádost na úřad, odložení větve ani věta „dál to online nejde“ nevzniká na stupni 0 a 1.**
4. **Cesty k ověření podle archivu:**
   - ARON (východní Čechy): `aron_search.py "<obec>"` i podle původce fondu (`"<obec>" "Okresní úřad"`, `"Farní úřad"`), `aron_img.py <apu> info`
     (svazek bez snímků × se snímky), strom fondu v prohlížeči, obec stejného jména v jiném okrese.
   - Archiv hl. m. Prahy: dotaz na zkratku řady **a** na konkrétní svazek (zkratka s číslem), tvar bez diakritiky, soupis knih farnosti
     v PDF na webu archivu, strom fondu Sbírka matrik v prohlížeči.
   - FamilySearch: katalog podle obce i podle farnosti, položky filmu (jeden film mívá víc knih), zamčené snímky × neexistující.
   - Slovensko a Uhry: FamilySearch, Slovakiana, Hungaricana, štátne archívy – každý zvlášť. Když FamilySearch stojí za CAPTCHA:
     28. 11. 2026 nám dotazy na Slovakianu, EAS (elektronický archív MV SR), Hungaricanu a MACSE (maďarský genealogický spolek)
     snímky matrik našich dvou farností nedaly (stupeň 1) a index slovenských matrik na MyHeritage byl jen převzatý index
     FamilySearch bez snímků. Katalog státního archivu (u nás Štátny archív Košice) ale dá čísla knih podle farnosti, druhu a let,
     takže další cesta je objednávka kopií konkrétních stran (posílá uživatel).
   - **Diakritika oběma směry:** některé portály diakritiku ignorují (Kramerius – příjmení shodné s obecným slovem vrátí každý výskyt),
     jiné hledají doslova – 23. 11. 2026 dotaz bez háčku v policejních přihláškách Národního archivu nepokryl tvar příjmení s háčkem.
     Dotaz vždy s diakritikou i bez ní a ve všech pravopisech.
   - Vždy: soupis nebo inventář na webu instituce; když nic, dotaz archivu e-mailem (posílá uživatel) – to je stupeň 3.
5. **Zadání pomocníka** obsahuje větu: „Když pramen nenajdeš, napiš přesně, jakými dotazy a cestami jsi hledal, a navrhni dvě další
   cesty. Nepiš, že pramen není – piš, že jsi ho těmito dotazy nenašel.“
6. **Kritik** dostává jako kritérium: každé „není“ v dávce má uvedený stupeň ověření; stupeň 0 a 1 vydaný za „není“ je zásadní nález.
7. Při každém běhu hledání se ze seznamu nenalezeného vezme aspoň pět položek větve, na které se pracuje, a zkusí se druhou cestou;
   výsledek (nalezeno / potvrzeno na stupni 2) se do seznamu zapíše s datem.
8. **Skrytý negativ: „jediný“, „žádný jiný“, „první“, „nejstarší“, „v knize jen jednou“.** Věta „jediný Václav Horák v rejstřících
   oddaných 1711–1806“ tvrdí, že jiný v prameni není – potřebuje stejný doklad rozsahu a stupeň jako „není“. Bez nich se píše
   „dotazem nenalezen jiný, stupeň 0“ a ztotožnění se o to neopírá; hlavní oporou musí být jiný doklad (křest, dům, svědek).
   Doklad: věta „není / nenalezen“ bez stupně dala u nás 12 zásadních nálezů kritika v oponenturách 26.–28. 11. 2026 a 29. 11. dva
   další ve tvaru „jediný“ (jediný ženich toho jména, jediný sňatek – rejstřík byl čtený zčásti, stupeň 0). Je to nejčastější zásadní
   nález, jaký kritik chytá.
9. **Rejstřík není kniha:** rejstřík může nést chybné datum nebo jiného člověka (28. 11. 2026: v rejstříku křest k 14. lednu 1789,
   v sedmi oddílech knihy k tomu dni zápis není; křest téhož jména byl 17. 6. jiným rodičům). Nález i negativ z rejstříku
   se potvrzuje v knize.
10. **Negativ z rejstříku podle písmene** platí jen s opsanými prvními a posledními třemi příjmeními strany; nezačínají-li hledaným
    písmenem, není to negativ. Doklad: 13. 12. 2026 dva pomocníci četli v rejstříku stranu jiného písmene (R místo P) a vyvodili
    „křest v rejstříku chybí“ a „rejstřík je neúplný“; odhalil to až zapisovatel.

## Jak velký to byl problém u nás (inventura 23. 11. 2026)
Pomocník prošel celý deník hledání (491 řádků), žádosti na úřady a frontu; čísla sečetl jeho skript, stupně jsou jeho úsudek se
zdůvodněním u každé položky:
- **Tvrzení o prameni (druh A): 40.** Na stupni 0 16, na stupni 1 14, jedna mezi 0 a 1, na stupni 2 4, potvrzeno archivem 0;
  **pět už se ukázalo nepravdivých** (sčítání 1921, rejstřík jedné farnosti, kniha civilní matriky, oddací kniha jedné slovenské
  farnosti, matrika jedné české farnosti).
- **Hledání osoby bez nálezu (druh B): 290.** S dokladem rozsahu 62, kniha po zápisech bez kontrolního zápisu 103, orientačně nebo
  zmenšeně 60, jen rejstřík 30, databáze, tisk a mapy 35.
- Skoro všechna „svazek v ARON není“ stála na jediném způsobu hledání (dotaz podle názvu obce); strom fondu v prohlížeči ani soupis
  matrik archivu se do té doby nepoužil ani jednou.

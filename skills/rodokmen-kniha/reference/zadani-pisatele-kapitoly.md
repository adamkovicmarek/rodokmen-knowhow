# Zadání pro pisatele jedné kapitoly a kontrolní seznam kritika

Obecná podoba zadání pro pomocníka (agenta), který píše jednu kapitolu knihy rodu. Pisatel běží na silném modelu; kritik,
který kapitolu kontroluje, má čerstvý kontext a nikdy slabší model než pisatel. Pisatel jiné pomocníky nespouští a data
rodokmenu nemění.

## Co pisatel dostane
- **Balíček podkladů kapitoly** vypsaný z dat projektu, ne ručně vybraný: osoby kapitoly s čísly, zápisy s celým přepisem
  (originál i překlad), zajímavosti s umístěním (`příběh`, `okraj`, `co-hledame`), vojáci, povolání s odkazem na kartu doby, domy,
  obce, obrázky s cestou a popisem, karty doby, vyprávění rodiny (s tím, kdo co řekl) a otevřené otázky.
- **Pravidla:** `SKILL.md` tohoto skillu (zajímavosti, vojáci, povolání, vztah, jména, poznámky, obrázky, kotvy) a pravidla
  češtiny v `cestina-vypraveni.md`. Obojí je závazné; hotový text pisatel projde podle kontrolního seznamu na konci pravidel češtiny.
- **Rozhodnutí uživatele o soukromí** (co o žijících osobách a citlivých údajích do knihy smí).
- **Cestu výstupního souboru**, kam rukopis zapíše.

## Co pisatel vrací
Rukopis kapitoly v Markdownu se značkami, které čte převod do Typstu:
- poznámka pod čarou `[^a]` v textu a definice `[^a]: text` pod odstavcem (písmena od `a` v každé kapitole; pramen a jistota
  v 1–2 větách);
- glosa do postranního sloupce jako blok `::: glosa` … `:::` hned za odstavcem, ke kterému patří (1–3 věty, pramen v závorce);
- otevřené otázky jako `::: ramecek Co hledáme` u odstavce, kterého se týkají (co chybí, co ověřit, kde nemáme data, co chceme
  potvrdit); hlavní text o mezeře mlčí;
- obrázek `![popisek](cesta){sirka=170mm}` na vlastním řádku; popisek říká, co na obrázku je a kde na něm najít hledané jméno;
- u každého odstavce neviditelná kotva `<!-- osoby: 12, 13; zapisy: klic_zapisu, … -->`.

Na konci rukopisu oddíl `## Pro řídící session` (nesází se): (1) seznam zajímavostí kapitoly → odstavec nebo glosa, kde je použita;
(2) co v podkladech chybělo a musel vynechat; (3) místa, kde si není jistý výkladem.

## Co pisatel nesmí
- **Domýšlet.** Žádné jméno, datum, číslo domu, útvar ani příbuzenský vztah, které nejsou v podkladech. Vztah k autorovi jen
  z čísla osoby; v textu knihy se ale osoba č. 1 jmenuje jménem nebo vztahem, slovo „autor“ se netiskne.
- **Psát výklad doby z hlavy.** Výklad povolání, útvaru nebo události jen z karty doby s pramenem. Obecný popis doby nikdy jako
  tvrzení o konkrétním předkovi.
- **Brát jako fakt řádek karty, který není ověřený:** řádek s jediným pramenem z otevřené encyklopedie, řádek označený „z druhé
  ruky“ a karta bez kontroly nejdou do textu jako fakt.
- **Psát city, které doklad nenese,** a „pravděpodobně“ nebo „(?)“ v textu – nejistota patří do poznámky.
- **Dávat do textu nebo poznámek cestu k souboru, název souboru nebo klíč zápisu** – ty patří jen do kotvy.
- **Psát odrážky v příběhových kapitolách.**

Kladná pravidla, na kterých se často chybuje:
- Pramen v poznámce se píše lidsky: „kniha oddaných farnosti Miletín, 1845“.
- Údaj od rodiny vždy s tím, kdo ho řekl.
- Věty mají 12–28 slov (nejvýš jedna kratší věta s pointou na odstavec), odstavce 4–8 vět.

## Hotovo je (pro pisatele), když
Každé tvrzení kapitoly jde dohledat v balíčku nebo v kartě, všechny zajímavosti kapitoly jsou použité nebo vypsané jako vynechané
s důvodem a soubor existuje na zadané cestě.

## Kontrolní seznam kritika kapitoly
Kritik dostane rukopis, balíček podkladů a karty doby a hledá chyby oběma směry: tvrzení bez opory i oporu, kterou text podcenil.
1. **Tvrzení:** každá věta s údajem má oporu v zápisu, listině nebo kartě doby; co oporu nemá, je chyba, ne styl.
2. **Zajímavosti:** projdi seznam zajímavosti → odstavec nebo glosa; co vypadlo, je nález. Položka `příběh` nesmí skončit jen jako glosa.
3. **Vojáci:** každý voják kapitoly má devítibodovou osnovu; chybějící bod je v rámečku Co hledáme u vojákova odstavce.
4. **Povolání:** při prvním výskytu tvar ze zápisu, překlad a jedna věta výkladu z karty; výklad doby není tvrzení o předkovi.
5. **Vztahy a jména:** každé „babička“, „pradědeček“, „prapra-“ sedí s číslem osoby; cizí příjmení bez přechýlení, česká na -ová
   skloňovaná; křestní jméno v podobě prvního zápisu.
6. **Poznámky:** každý údaj s nejistotou má poznámku; v textu nezůstalo „pravděpodobně“, „(?)“ ani název souboru.
7. **Popisky a glosy:** tvrdí jen to, co je na obrázku nebo v dokladu vidět; název úřadu na razítku není osoba; sloveso děje
   má oporu v dokladu; cizí slovo přeložené podle slovníku.
8. **Doba a území:** znak, mapa, měna, hlava státu a název státu nebo obce platily v té době pro tu obec (podle karty obce,
   ne podle větve nebo dnešních hranic).
9. **Čeština:** kontrolní seznam na konci `cestina-vypraveni.md`; po jazykové úpravě porovnat verze po větách a každé změněné
   jméno, číslo a pramen ověřit ve zdroji.

Kritik nic nepřepisuje; vrací nálezy s místem (odstavec, věta) a s tím, co by text opravilo. Po opravě pisatelem jde kapitola
ke kritikovi ještě jednou.

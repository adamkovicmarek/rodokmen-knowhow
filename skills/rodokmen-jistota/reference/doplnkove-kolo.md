# Doplňkové kolo – prameny mimo matriky po každé dávce zápisů

Zavedeno 5. 11. 2026 podle dokumentu z jiného projektu rodokmenu (základ tentýž plugin) a vlastních rešerší.
**Kdy:** po každé dávce zápisů z matrik, pro všechno, co v ní přibylo – nová osoba, nový dům (číslo popisné), nová obec.
**Hotovo je, když** má každá nová osoba, dům a obec v `data/research_log.md` řádek „doplňkové kolo“ s tím, které zdroje se prošly,
co vrátily a co zbývá (i negativní výsledek s přesným dotazem). Nálezy jsou stopy nebo zápisy podle obvyklých pravidel (stav, pramen,
druhé čtení); nic z doplňkového kola nepovyšuje ztotožnění osoby samo.

Sloupec „Stav“: **ověřeno** = sami jsme to spustili a viděli výsledek (s datem) · **převzato** = tvrzení z cizího dokumentu,
zatím nezkoušené – před prvním použitím ověřit a přepsat sem výsledek.

## Čechy

| Co | Kde a jak | Stav |
|---|---|---|
| **Sčítání lidu 1869–1921** (celé domácnosti, výměnkáři, data narození, někdy vlepené výpisy z matrik) | ARON (SOA Hradec Králové), fondy okresních úřadů: `python3 -I tools/aron_search.py "<obec>" "Okresní úřad"` (nástroj pluginu) a hledat řádek tvaru „<obec> čp. 1–N“ s rokem sčítání (1869, 1880, 1890, 1900, 1910, 1921). **Nehledat slovem „sčítání“** – v popisu svazku nebývá. Online = `aron_img.py <apu> info` → `scans` > 0. | **ověřeno 5. 11. 2026:** fond Okresní úřad Nová Paka, 1921 – svazky „Brtev čp. 1–73“ (146 snímků), „Dobeš čp. 1–24“ (86 snímků), „Vřesník čp. 1–23“ (182 snímků). Že jde o sčítací archy, plyne z popisu a roku; snímky jsme zatím neotevřeli. Rešerše 3. 11. 2026 hledala „sčítání“ a archivy obcí a tyhle svazky minula. |
| Data narození ve sčítání | bývají o 1–3 roky mimo – brát jako vodítko k matrice | převzato |
| **Dům na mapě 1839–1840** | indikační skici stabilního katastru (Archiv ČÚZK, `https://ags.cuzk.gov.cz/archiv/`; stará adresa `archivnimapy.cuzk.cz` sem 3. 11. 2026 přesměrovávala, podle cizího skillu už neexistuje). Jméno držitele bývá na poli ve tvaru „Jméno N° čp“, ne u budovy; pole jsou psaná šikmo – výřez otočit. | převzato; 3. 11. 2026 bez prohlížeče nešlo (služby za tokenem). Nástroj `cuzk_archiv.py` ze skillu vzoha/dejiny-domu-skill (MIT): kód jsme přečetli, **zatím nespustili**. Postup podle autora: `listy "<lat,lon>"` → `rastry skici "<vzor>"` → `prehled` → `export` výřezu. Cizí kód instaluj jen po přečtení a s vědomím, že volá služby ČÚZK. |
| **Kniha nebo kronika obce** (dějiny domů: kdo kdy hospodařil) | Kramerius NK (`tools/kramerius.py` pluginu): obecní monografie z 30. let bývají veřejné. Index ignoruje diakritiku – hledat příjmení spolu s křestním jménem a obcí. Neveřejné strany sepsat k ručnímu čtení (číslo strany vrátí fulltext i u neveřejného svazku – tak jsme našli Berní rulu). | převzato (monografie); fulltext s číslem strany ověřen 3. 11. 2026. Kroniky v ARON pro naše obce snímky neměly (3. 11. 2026). |
| **Noviny, adresáře, ročenky** | Kramerius, ANNO (`tools/kramerius.py`, `tools/anno.py` pluginu) – vyplatí se u úředníků, vojáků, učitelů, řemeslníků s živností | ověřeno (ztrátové seznamy 1914) |
| **Legionáři** | databáze ČsOL: `https://www.csol.cz/legionar/?firstname=<jméno>&lastname=<příjmení>` (přes brzdu pluginu `tools/slusne.py curl`); výsledky jsou v HTML stránky: jméno, datum a místo narození, okres (detail má podle převzatého popisu i povolání, zajetí a úmrtí). Hledat i jen příjmením. | **ověřeno 5. 11. 2026:** adresa vrací 200 a seznam záznamů |
| **Padlí a kmenové listy** | VÚA (formuláře jen v prohlížeči), Digitální studovna MO (úmrtní matriky pluků, veřejný fulltext), žádost o kmenový list | ověřeno 3. 11. 2026 |
| **17. století** | Soupis poddaných 1651 (PDF Národního archivu), Berní rula 1654, gruntovní knihy (ARON jen popisy) | ověřeno 3. 11. 2026 |
| Dějiny obce | web obce, Ottův slovník – vždy s citací a štítkem „dobový kontext“ | převzato |
| **Neveřejný tisk 20. století** | Kramerius NK: fulltext vrátí stranu a úryvek i u neveřejné strany; čtení celé strany jen pro registrované čtenáře (osobní potřeba, neukládat). Neveřejné strany sepsat do `data/archivni_dotazy.md` (titul, strana, úryvek). Tutéž stranu jde zkusit najít veřejnou v jiné knihovně (Česká digitální knihovna) – podle převzatého popisu to umí nástroj jednoho cizího skillu; nezkoušeli jsme. | převzato |
| Gruntovní knihy, josefský a tereziánský katastr | další krok tam, kde matriky končí (u nás kolem 1792–1809); ARON zná popisy, snímky zatím nejsou (3. 11. 2026) | ověřeno 3. 11. 2026 |

### Jak číst sčítání a mapy (převzato z cizího skillu `dejiny-domu` 0.5.0, soubor `reference/prameny.md`; neověřeno)
- **Sčítání:** údaje o domě a obyvatelé bývají na různých snímcích. 1921: sběrný arch domovní → prázdný list → sčítací arch;
  1910: titulní list s vlastníkem, osoby na dalším snímku. Vždy stáhnout i 1–3 následující snímky. Vlastníka domu uvádí až 1910
  a 1921; v letech 1890 a 1900 je „majitel bytu“ hlava domácnosti, ne vlastník. Sčítání 1857–1880 nebývá online pro každý okres.
- **Indikační skica** (doplněno 19. 12. 2026 z vlastních map): na skicách Bydžovského kraje 1841–1842 je v budově **červeně číslo popisné
  a černě číslo stavební parcely**, na skice Klatovského kraje z roku 1837 je číslo popisné černě v kroužku. Originální mapa a otisk
  čísla popisná nenesou, jen parcely. Na každé skice urči znovu, které číslo je které – to, které se shoduje se stavební parcelou na
  otisku, je parcela (`cisla-domu-a-mapy.md`, oddíl Čechy). Při záměně se čte celá ves obráceně. Skici patří Národnímu archivu (vodoznak
  „NA + ZA“): číst ano, výřez mimo soukromé použití jen se souhlasem archivu.
- **Originální mapa:** růžová budova = zděná, žlutá = dřevěná; červeně šrafované budovy a červená čísla jsou dokreslené při
  opravě mapy 1869–1882 – psát „dokresleno při opravě“, ne „stál už při mapování“. Malá ves bývá v katastru sousední obce.
- **Ztotožnění domu:** přes vrstvu pozemkového katastru s dnešními adresními body (`cuzk_archiv.py mapa pk`), ne podle čísla
  parcely ze skici – stejné číslo může mít pozemková parcela jinde ve vsi.
- **ARON podle téhož skillu** (`reference/podminky.md`, stav 3. 11. 2026, u zdroje jsme neověřovali): stahovat jednotlivé snímky
  se smí, archiv si stěžuje na zátěž – málo a pomalu.
- **FamilySearch:** čteme pomocníkem v přihlášeném prohlížeči uživatele – cíleně, postupně, s pauzami, bez hromadného stahování;
  jeden pomocník v celé session.

## Slovensko a bývalé Uhry

| Co | Kde | Stav |
|---|---|---|
| sčítání 1930 po domech | slovakiana.sk | ověřeno (celá ves, 80 archů) |
| hřbitov (hrob, zemřelí, fotky) | virtualnycintorin.sk | ověřeno; nájemce hrobu je žijící osoba – do sdílených výstupů nepatří |
| hospodáři 1828 a 1767–1774 | MNL soupis 1828, Hungaricana urbář | ověřeno (jen v prohlížeči) |
| vojáci 1914–1918 | ztrátové seznamy des.genealogy.net | ověřeno |
| dům na mapě | `cisla-domu-a-mapy.md` | ověřeno |
| tisk, parte | Arcanum (placené, ruční) | neověřeno – registrace placená |

## Vystěhovalci (USA)
Každý nový sourozenec předka narozený 1860–1900: rejstřík příjezdů (statueofliberty.org/arrival-search) příjmením ve všech
pravopisech × posledním bydlištěm ve všech zkomoleninách; snímek lodního seznamu ve FamilySearch (cíl cesty, „k bratrovi“).
Další kroky a ceny: `zdroje-a-archivy.md`, oddíl USA.

## Rodina jako pramen
- Rozhovor s příbuzným nahrát a pracovat jen z **doslovného přepisu s mluvčími**; shrnutí si domýšlí. Plný přepis uložit do projektu,
  údaje do `data/udaje_od_rodiny.md` a do osob se stavem `fam`, dokud je nepotvrdí pramen. Jak přepis s mluvčími děláme (Plaud
  × lokální Whisper, otisk hlasu, kontrola na stránce v prohlížeči), popisuje `znalosti/rozhovory-s-rodinou-nahravky.md` ve složce skillu;
  jak z přepisu dostat fakta do stromu, `fakta-z-nahravek.md`.
- Rodinné rodokmeny, šanony a listiny číst celé, v plném rozlišení, včetně okrajů a rubu.
- Jedna vzpomínka („děda byl učitel a legionář“) stačí jako klíč k doplňkovému kolu (legie, ročenky, tisk).

## Když se čtení rozchází
Rozhodčím může být i pramen jiného druhu: v převzatém případě odhalila špatně čtené příjmení celého rodu (smyčka kurentového „H“
čtená jako „l“) až mapa stabilního katastru z roku 1839 se jménem držitele na poli. U nás totéž udělal křest dítěte psaný jinou
rukou (rodné příjmení matky z počátku 19. století, 3. 11. 2026). Hledat tedy druhý výskyt jména i mimo matriky: mapa, sčítání, kniha obce.

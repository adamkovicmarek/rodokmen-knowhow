# rodokmen-jistota

Claude Code skill, který **doplňuje veřejný plugin [rodokmen](https://github.com/sarsonj/rodokmen-skill) od J. Šaršona**
(vyzkoušeno na verzích 0.7.0–0.10.2; 0.11.1 převzata 25. 11. 2026, 0.12.1 3. 12. 2026, 0.12.3 10. 12. 2026 a 0.13.1 28. 12. 2026 – používáme z nich stahování gruntovních knih z Porta fontium, společný přehled far a knih a výpis vadných odkazů ARON) o to, co jsme se naučili za devět týdnů stavby rodokmenu z matrik (stav 31. 12. 2026):

- **čtení uherských a slovenských matrik** – latinské, maďarské a řeckokatolické (cyrilice) formuláře, měsíce typu 7bris,
  stavy colonus/zsellér, pasti rejstříků FamilySearch;
- **zdroje mimo Čechy** – Slovensko, bývalé Uhry, katastrální mapy a čísla domů, s cenami a datem;
- **vystěhovalci do USA** – kde začít, čísla sbírek, sčítání, občanství, úmrtní listy, fary, nekrology a pasti rejstříků;
- **důkazní řetěz** – každý údaj osoby nese stav (doloženo matrikou / listinou / pravděpodobné / dedukce / od rodiny / cizí strom)
  a **jeden ze sedmi stavů jistoty** podle druhu pramene (doloženo jen list, rodinný doklad, evidence nebo dva nezávislé zápisy;
  jediná matrika = přečteno), zápis nese třídu pramene a kolikrát a jak nezávisle byl přečten;
- **čtení naslepo** – druhý čtenář, který opravdu nezná jména (anonymizovaná dávka + samostatný proces), a GPT přes Codex CLI
  jako levný detektor míst k prověření;
- **doplňkové kolo** – co projít mimo matriky po každé dávce (sčítání, mapy, kniha obce, tisk, legie, hřbitov);
- **kontrolní seznam autonomního běhu** a pojistky pro pomocníky, kteří čtou obrázky;
- **zadání kritika oběma směry** – nálezem je i podceněná opora; parte uložené v rodině dokládá příbuzného; nezávislost dokladů;
  spory čtení kritik nerozhoduje;
- **„není“ až po druhé cestě** – stupně ověření negativu 0–3 a seznam nenalezeného k opakování jiným postupem;
- **fakta z nahrávek rozhovorů s rodinou** – kandidáti z doslovného přepisu, poslech, „od rodiny“ jen pro řečené, kontrola úplnosti;
- **sporná místa** – co rozhodne jiný doklad, síla doporučení, stránka pro uživatele, co se bez něj nedělá;
- **žádosti a e-maily úřadům** – matriční úřad podle místa události, jeden e-mail na adresáta, kontrola duplicit;
- **skripty**: kontrola návaznosti stromu, kontrola souboru stromu (GEDCOM) před nahráním do cizí služby, příbuzenský vztah z čísla předka, kontrola stavů jistoty a třídy pramene, podklad pro jejich přidělení, anonymizovaná dávka výřezů,
  dávkové čtení GPT, uložení obrázku ze schránky.

Ke každému pravidlu je datum a doklad, proč vzniklo. Vznikl v jednom rodinném projektu (česká a slovenská větev); příklady obcí
a jmen jsou historické (zápisy starší 100 let) nebo vymyšlené.

## Co je nového 17.–31. 12. 2026

- **Nový návod `reference/usa.md`:** hledání vystěhovalců v USA – rozhodovací postup, tabulka pramenů s čísly sbírek, cenou a pastí, co který
  rok sčítání přidá, vojáci, řeckokatolické a římskokatolické fary, databáze, jména, nekrology. U každého řádku je značka, jestli jsme ho
  přečetli na stránce, nebo jen převzali.
- **Oprava návodu ke starým mapám** (`reference/cisla-domu-a-mapy.md`, `doplnkove-kolo.md`, `zdroje-a-archivy.md`): starší verze tvrdila,
  že čísla domů nesou i císařské otisky. Nesou jen čísla parcel; číslo popisné je na indikační skice a jeho zápis se liší podle kraje.
  **Kdo podle otisku určoval dům, ať to ověří na skice.**
- **Odporující si zápisy** (`SKILL.md`, oddíl Jistota; `reference/zadani-oponenta.md`): chybný může být kterýkoli z nich, dva zápisy pro a jeden
  proti vazbu drží.
- **Negativy** (`reference/negativ-a-opakovani.md`): kontrolní dotaz na záznam, který v portálu určitě je, čtyři pasti falešné nuly, čtyři hledací
  plochy FamilySearch, zkomoleniny a ročníky bez indexu v Krameriu.
- **Cizí čtení téhož zápisu** (sdílené indexy, cizí stromy) jistotu nezvedá a čtenáři naslepo se neukazuje; Mapa matrik a Index matrik
  jako nápověda před otevřením knihy, s tím, kolik nám daly (`reference/validace-druhym-modelem.md`, `reference/zdroje-a-archivy.md`).
- **Skript `kontrola_gedcom.py`** dělá i kontroly podle Rodokmenů Online a MyHeritage: pohřeb před úmrtím, překlep v letopočtu, neplatné
  datum, „ml.“ místo příjmení a zbytky po čištění textu jsou nálezy; sňatek pod 18 let, stejnojmenní sourozenci, neobvyklý věk nebo jméno v místě
  události jsou upozornění, která nahrání nebrání. Přepínače `--overena` (upozornění už prověřená) a `--zakazana-slova` (vlastní seznam slov,
  která nesmějí ven). Soubor bez osob je chyba a výpis začíná počtem osob a rodin – porovnej ho se svým stromem. Dosavadní volání funguje dál,
  kontrola je ale přísnější: soubor, který dřív prošel, teď může mít nálezy, hlavně v poznámkách.
- **Nový skript `vztah.py`:** z čísla předka řekne příbuzenský vztah (č. 31 = praprababička) a v textu najde příbuzenské slovo, které
  nesedí s číslem v závorce („babička (č. 31)“). Slova, která nejspíš patří ke vztahu mezi postavami příběhu, jen vypíše k projití.
- **`kontrola_stromu.py`:** „ml.“ a „st.“ už nejsou příjmení a sňatek s jiným partnerem se nebere jako sňatek rodičů.
- **Srozumitelné chyby:** prázdný, chybějící nebo překlepnutý `osoby.py` či `zaznamy.json` dá hlášku se souborem a řádkem místo výpisu Pythonu.
  Výjimka: `over_osoby.py` hledá překlepy a na prázdném souboru nic nenajde.
- **Noční běh:** tempo pro každý web i databázi v pravidlech pomocníků, přestávky v prohlížeči, úklid kopií a záloh na konci (`reference/nocni-beh.md`).
- **Dopisy cizím institucím:** nabízet jen doklady, které máš a smíš poslat; údaj o pisateli jen z toho, co o sobě řekl (`reference/zadosti-uradum.md`).
- **Měření:** zesílení vybledlého písma čtení nezlepšilo (30 zápisů, 223 polí); odhad snímku podle vlastních zápisů – `znalosti/cteni-a-ocr.md`.
- **Plugin 0.13.1** převzat 28. 12. 2026 (`SKILL.md`, oddíl Spolupráce s pluginem).

## Co je nového 7.–16. 12. 2026

- **Jistota podle zdroje místo stupnice 1–7 (`SKILL.md`, oddíl Jistota u každého údaje):** sedm pojmenovaných stavů (doloženo,
  přečteno, nejisté čtení, odvozeno, od rodiny, hypotéza, zápisy si odporují). „Doloženo“ jen úřední list (i opis a výpis; dokládá
  i rodiče a děti, které jmenuje), jiná listina v rodině, dotazník, parte, sčítání, hrob – nebo dva nezávislé zápisy v knihách.
  Jediná matrika nebo gruntovní kniha je „přečteno“. Pravidla rozporů, pravidlo opisu (opis a originál jsou jeden zápis) a doklad,
  proč pravidlo nevylepšovat vlastním výkladem (u nás „doloženo“ před nocí 13. 12. 491 údajů, po nočním zvýšení vlastním výkladem
  3 057, ráno před převodem 3 231, po převodu podle pravidla 1 375).
- **Skript `jistota_udaju.py`** přijímá jen názvy stavů (číslo staré stupnice odmítne s návodem k převodu), čte pole zápisu
  `trida_pramene` (list · listina · doklad · kniha · rejstrik) a `opis_z` a „doloženo“ z jediné knihy nepustí; selftest má sedm nových kontrol.
  **Máš-li data se starými čísly, nejdřív převeď data, pak aktualizuj skill** – nová verze skriptu stará čísla odmítne:
  1. doplň zápisům `trida_pramene` (jinak je i rodný list „kniha“ a jediný list „doloženo“ nedá);
  2. převeď čísla na stavy (1 → dolozeno · 2 → precteno · 3 → nejiste_cteni · 4 → odvozeno · 5 → od_rodiny · 6 → hypoteza · 7 → rozpor);
  3. projdi bývalé jedničky z knih (bez dvou nezávislých zápisů jsou „přečteno“) a bývalé jedničky a dvojky z listů a dokladů
     (podle nového pravidla jsou „doloženo“);
  4. pusť `jistota_udaju.py --data data` a oprav, co vypíše.
- **Komise tří modelů** (`reference/sporna-mista.md`): na výslovné rozhodnutí uživatele smí rozhodnout, co se píše; není doklad,
  stav jistoty nezvedá, přejmenování a sloučení jen 3 : 0.
- **Čtení:** nové čtení naslepo celého stromu a verdikty sporů u údajů (2 307 údajů, 45 sníženo, z toho 12 podle opisu rodinné listiny – pravidlo uživatel 13. 12. zrušil a snížení jsme vrátili; nic nezvednuto), měření modelu
  jiného výrobce jako čtenáře sporných polí (30 % jako náš přepis), čtenář naslepo s `--tools "Read"` (samotné `--allowedTools`
  ho neomezí) – `znalosti/cteni-a-ocr.md`, `reference/validace-druhym-modelem.md`. **Čtení naslepo puštěná podle starší verze
  návodu (jen `--allowedTools "Read"`) nemusela být slepá** – přečti je znovu, nebo jim sundej značku „naslepo“.
- **Gruntovní knihy, urbáře, soupisy poddaných a knihy listin:** co dávají, jakou mají jistotu, Porta fontium a tempo –
  `znalosti/archivy-cesko-slovensko.md`; kmotři a svědci jako stopy – `znalosti/postup.md`.
- **Noční běh a negativy:** vlastní stropy počtu snímků jen se souhlasem uživatele, plán měnící data podle nového čtení
  (`reference/nocni-beh.md`, body 3 a 7), negativ z rejstříku podle písmene (`reference/negativ-a-opakovani.md`, bod 10),
  tabulka „kdo co četl“ jen skriptem (`reference/sporna-mista.md`), odpověď úřadu do posledního vlákna (`reference/zadosti-uradum.md`).
- **Plugin 0.12.3** převzat 10. 12. 2026: Porta fontium i pro gruntovní knihy a urbáře (používáme), návod „Když se zápis nedaří
  přečíst“; rada číst z úzkých pruhů nám na 47 polích nepřidala nic.
- **Provoz:** limit jednoho modelu došlý uprostřed běhu, oponentura souhrnu před hotovými výstupy, stahování z FamilySearch
  v Chromu zastavené po asi 60 souborech, pojistka proti hledání v gitu přes skeny – `znalosti/chyby-a-pouceni.md`, oddíl 3.

## Co je nového 1.–6. 12. 2026

- **Čtení zápisů (`reference/cteni-zapisu.md`):** tabulkové doklady – mapa sloupců ze záhlaví před prvním čteným údajem
  a kontrola logiky archu (u sčítání 1921 se dvakrát zaměnil sloupec „od kdy bydlí“ za datum narození); stejnojmenný sourozenec –
  průchod křtů týchž rodičů, strop jistoty a pět dokladů, které předka rozliší; zmínka osoby v zápisu potomka – kdy dokládá,
  že žila a kde bydlela (kalibrace písaře, výjimky).
- **Sporná místa (`reference/sporna-mista.md`):** jiný doklad smí spor rozhodnout za tří podmínek (jiná událost, jasné čtení,
  ztotožnění na domu, rodičích nebo manželovi), jinak je jen oporou; u tabulkových dokladů záhlaví s čísly sloupců a barevné
  rámečky na stránce pro uživatele; čtení uživatele se cituje jen ze souboru jeho odpovědí.
- **Kontrola souboru stromu:** co jsme do kontroly exportu přidali podle chyb, které hlásí web porovnávající stromy (jméno
  v poli místa a pohlaví proti příjmení soubor nepustí; sňatek před 18. rokem a stejnojmenní sourozenci jsou upozornění) –
  popis v `znalosti/jistota-a-kontrola.md`; skript ve skillu je dělá od verze 1.5.0 (31. 12. 2026), kde jsou jméno v místě a pohlaví jen upozornění.
- **Hroby a přepsané záznamy:** náhrobek je evidence; k osobě jen při shodě celého data narození nebo ve společném hrobě s doloženými
  příbuznými – `znalosti/myheritage-shody.md`.
- **Provoz:** test kopírující celý projekt (79 GB za jeden běh), hledání v gitu přes skeny, „vymyšlená“ vzorová rodina s daty odvozenými
  od skutečných – `znalosti/chyby-a-pouceni.md`, oddíl 3.
- **Plugin 0.12.1** převzat 3. 12. 2026 (export a kontrola souboru GEDCOM); v práci zatím nevyzkoušeno.

## Co je nového 26.–29. 11. 2026

- **Dva nové návody:** `reference/sporna-mista.md` (nejdřív oddělit spory, které rozhodne jiný doklad – 7 z 61; síla doporučení
  silné / slabé / žádné – 8 / 31 / 15 z 54; přejmenování a sloučení při ztrátě předků jen po verdiktu uživatele) a
  `reference/zadosti-uradum.md` (matriční úřad podle místa události a přílohy vyhlášky 207/2001 Sb., jeden e-mail na adresáta,
  kontrola duplicit v poště, forma podle toho, co uživatel skutečně odeslal).
- **Noční běh:** kontrola průběhu jiným modelem po každé dávce (převzetí složek pomocníků, negativy, doplňkové kolo – našla
  nepřevzaté výsledky, které oponentura obsahu nevidí); souběh po archivech; tempo limitu asi 1 % za minutu při 3–4 pomocnících;
  strop limitu určuje uživatel v plánu běhu; přerušeného pomocníka probudit zprávou; odložit větev bez výtěžku; celá sada testů ne
  souběžně se zapisovatelem; pomocník spory nerozhoduje; na noční dávku GPT a PERO nespoléhat; výzva k přihlášení × CAPTCHA.
- **Negativy:** skrytý negativ „jediný / žádný jiný / první“ (nejčastější zásadní nález kritika), rejstřík není kniha, náhradní
  cesty pro Slovensko, když FamilySearch stojí za CAPTCHA.
- **Čtení naslepo:** pojistka proti vlastním hookům Claude Code v samostatném procesu (122 z 285 odpovědí vráceno k přepsání),
  limit předplatného u GPT, nové nastavení PERO OCR (Handwritten + Universal Transformer, bez jazykového modelu) a jeho fronta.
- **Zdroje:** první CAPTCHA na FamilySearch 27. 11. 2026, index MyHeritage není náhrada snímků, katalog ŠA Košice → objednávka
  kopií, eBadatelna SOA Praha (jen v prohlížeči, výpadky 503), Porta fontium nástrojem pluginu, konec starého katalogu AHMP.
- **Zkušenosti jiných uživatelů pluginu:** nový návod `reference/zkusenosti-jinych-uzivatelu.md` – výběr z hlášení, která uživatelé
  napsali autorovi pluginu 24.–28. 11. 2026 a která vydaná verze 0.11.1 nenese (ztotožnění, rejstříky, sčítání v ARON,
  FamilySearch, noční smyčka po kolech, podmínky SOA Třeboň, chyby nástrojů). Jsou to cizí tipy, sami jsme je neověřili.
- **MyHeritage:** návrhy z cizích stromů do fronty k ověření v matrikách, ne jako hypotézy u osoby – postup a změřený výtěžek ve
  znalostech `znalosti/myheritage-shody.md`.

## Co je nového 24.–25. 11. 2026

- **Plugin 0.11.1:** co z něj přebíráme, zatím nevyzkoušeno (`folio.py`, `mista.py --souradnice`, pojistka `vyrez.py`, `cache.py z-chromu`), starý
  katalog pražského archivu jen do 30. 11. 2026 a upozornění na pole `ged`/`uid` pro projekty s osobami mimo `osoby.py`.
- **SKILL.md:** krok 7c (strojová kontrola úplnosti dávky a převzetí výsledků pomocníků, i při zastavení běhu) a 7d (dávka nejvýš
  15 zápisů, sčítání 1921 před matrikou, zápis bez osoby je chyba, rejstřík není nezávislý doklad úrovně 1, dnes stavu „doloženo“).
- **Noční běh:** 3–4 souběžní pomocníci na nejsilnějším modelu (odhad – při 4–6 se limit předplatného vyčerpal dvakrát za noc), kvalita před úsporou, řídící konverzace čte jen závěry,
  čas milníku z `date`, druhé kolo po doslovné opravě od kritika, co udělat při zastavení běhu.
- **Nahrávky:** postup „kdo je kdo“ (`reference/fakta-z-nahravek.md`, oddíl 1b).

## Co je nového od verze 8. 11. 2026 (stav 23. 11. 2026)

- **Tři nové návody:** `reference/zadani-oponenta.md` (kritik dostával zadání jen proti přehánění – ze 154 zadání se jediné ptalo,
  zda něco není podceněné, a opory z rodinného archivu shazoval), `reference/negativ-a-opakovani.md` („pramen není online“
  po jednom dotazu se pětkrát ukázalo jako omyl; stupně ověření 0–3) a `reference/fakta-z-nahravek.md` (rozhovory s rodinou do stromu).
- **SKILL.md:** nedotažené výsledky pomocníků na začátku každé dávky; řetězec obec → fara → panství → archiv před hledáním v nové obci;
  rejstříky po sloupcích a ztotožnění podle `metodika.md` pluginu 0.10.x; výpis dopadu změny po dávce; skeny od rodiny (originál
  mimo git, čísla skenů zachovat); kolize klíče u `zapis.py`; parte v rodině = příbuzný; jednička jen z nezávislých dokladů;
  pravidlo pro sdílení know-how ven; kritik s čerstvým kontextem, nikdy slabší model (místo „jiný model“); nové řádky Častých chyb;
  oddíl „Co jsme od druhého rodokmenu vědomě nepřevzali“.
- **Reference:** dávka výřezů na pomocníka 35 → asi 20; negativ jen s datem uvnitř prošlého úseku; plošný průchod rejstříků
  a čtení po sloupcích jako pojistky 6–10; rejstříky v knihách, data podle svátků, písařské pasti s čísly a tolerance věku
  (`cteni-zapisu.md`); čtení naslepo s celou stranou, jedna rodina na dávku, pravidlo otazníku (`validace-druhym-modelem.md`);
  místo na disku a seznam nenalezeného v nočním běhu; lhůta matričního úřadu po zápisech a druhopis (`zdroje-a-archivy.md`).
- **Skript:** `kontrola_stromu.py` už nebere „† po 1850“ jako rok úmrtí (dávalo falešné „rodič zemřel před narozením dítěte“);
  selftest má o kontrolu víc.
- U nás se data od 7. 11. 2026 vedou jako wiki (soubor na osobu, obec, dům, pramen). Skill a skripty dál pracují s formátem pluginu
  (`osoby.py`), protože s ním začíná každý; popis wiki je ve znalostech `znalosti/data-a-web.md`.

## Podmínky archivů a služeb – rozhodnutí je na vás

Skill a znalosti popisují i postupy, které některé archivy a služby ve svých podmínkách omezují nebo zakazují: automatizované
prohlížení badatelen, čtení stránek v přihlášeném prohlížeči agentem a u MyHeritage skripty a nástroje s umělou inteligencí
vůbec (doslovné znění: `znalosti/myheritage-shody.md`). Píšeme je jako zkušenost – co jsme zkusili, jak to
proběhlo a na co jsme narazili. Není to svolení provozovatele, právní výklad ani doporučení. Jestli takovou cestu použijete,
rozhodujete vy a nesete riziko (blokace adresy, zrušení placeného účtu, u MyHeritage podle podmínek i právní kroky); agent má
podle skillu před prvním použitím říct znění podmínek a nabídnout cestu, při které na web nepřistupuje: čtete sami a jemu
předáváte snímky obrazovky nebo uložené stránky. U MyHeritage není bez rizika ani ta – podmínky zakazují i používat obsah služby
k provozu umělé inteligence; jestli se to týká uložených stránek, posuďte sami.
Technické brzdy (blokace, CAPTCHA, hláška o omezení) skill neobchází.

## Závislost: plugin rodokmen

Bez pluginu skill nedává smysl – plugin zakládá projekt, drží formát dat, nástroje (`tools/zapis.py`, `vyrez.py`, ARON, Kramerius…)
a web. Skill na začátku vždy nejdřív načte obecný skill `rodokmen:rodokmen`.

Formát dat, se kterým skripty počítají (složka `data/` projektu pluginu):

- `osoby.py` – slovník `P` podle Kekulého čísel (1 = výchozí osoba, otec 2n, matka 2n+1), u osoby `n`, `y`, `st`, `f`, `r`, `note`
  (šablona pluginu) a **naše pole `x`**: `x=dict(st='doc', link='doc', udaje=[dict(u='precteno', t='sňatek 12. 9. 1809', z=['klic_zapisu'])])`.
  Volitelně `sex="M"/"F"` pro kontrolu pohlaví podle Kekulého čísla.
- `zaznamy.json` – seznam zápisů šablony (`klic`, `svazek`, `snimek`, `druh`, `datum`, `nazev`…) a **naše pole** `osoby`
  (čísla osob v zápisu), `stav`, `stav_pozn`, `overeni` (`{"cteni": 2, "naslepo": true}`).
- `prepisy.json` – přepisy zápisů šablony (`orig`, `cs`).

Šablona naše pole podle našich zkoušek ignoruje (po změně verze pluginu ověř znovu: `web/src/data/site.json` vygenerovaný
z dat s polem `x` a bez něj má být shodný). Na webu se tedy **neukážou** – to dělá naše vlastní rozšíření webu, které tady není.

## Instalace

Pluginem (skill se pak jmenuje `rodokmen-knowhow:rodokmen-jistota`):

```
/plugin marketplace add sarsonj/rodokmen-skill
/plugin install rodokmen@rodokmen-skill
/plugin marketplace add adamkovicmarek/rodokmen-knowhow
/plugin install rodokmen-knowhow@rodokmen-knowhow
```

První dva řádky přidají plugin rodokmen, bez kterého skill nedává smysl. Aktualizace: v Claude Code
`/plugin marketplace update rodokmen-knowhow`, pak v terminálu `claude plugin update rodokmen-knowhow@rodokmen-knowhow`
a restart Claude Code (plugin rodokmen stejně s `rodokmen-skill` a `rodokmen@rodokmen-skill`); automatickou aktualizaci
zapneš v `/plugin` → Marketplaces. Podrobně úvodní README repozitáře, odstavec Aktualizace. Projekt založ a skripty ověř podle bodů 1 a 3 níže.

Kopií jedné složky:

1. Nainstaluj plugin rodokmen podle jeho README a založ si projekt (`novy_projekt.py`).
2. Zkopíruj (nebo symlinkni) složku `skills/rodokmen-jistota/` z tohoto repa do složky skillů Claude Code – osobní
   (`~/.claude/skills/rodokmen-jistota/`) nebo projektové (`.claude/skills/rodokmen-jistota/` v projektu rodokmenu).
   Do 30. 11. 2026 se skill jmenoval `rodokmen-sk`; kdo má starou kopii, smaže složku `rodokmen-sk` a zkopíruje `rodokmen-jistota`.
3. Ověř, že skripty běží: `bash <složka skillu>/scripts/selftest.sh` → poslední řádek `SELFTEST PROŠEL (45 kontrol)`.
4. Volitelně: Codex CLI přihlášený předplatným ChatGPT (pro `cti-vyrez-gpt.sh`), ImageMagick (pro `schranka_png.sh`).

Požadavky: Python 3.9+ (jen standardní knihovna), bash; `schranka_png.sh` jen macOS + zsh + ImageMagick; `pdfimages`
(balík poppler) na vytažení snímku z PDF, které FamilySearch stáhne u snímku otevřeného z rejstříku (`reference/brief-agent-snimky.md`, bod 4).

## Použití

V Claude Code v projektu rodokmenu: „pokračuj v rodokmenu", „přečti tenhle snímek", „ověř čtení zápisu", „zkontroluj strom",
„jak jisté jsou údaje u pradědy", „připrav noční běh". Skill si načte plugin a pak sebe.

Skripty jdou pustit i přímo (z kořene projektu pluginu; bez `-I`, importují sousední `spolecne.py`):

```sh
S=<složka skillu>/scripts
python3 $S/over_osoby.py      --data data          # osoby.py obsahuje jen data, žádné číslo dvakrát
python3 $S/kontrola_stromu.py --data data          # Kekulého čísla, roky rodičů a dětí, odkazy r ↔ zápisy (rc 1 = chyba)
python3 $S/jistota_udaju.py   --data data          # pravidla stavů jistoty a třídy pramene (rc 1 = porušení)
python3 $S/podklad_jistot.py  --data data 8 9      # podklad pro přidělení stavů jistoty osobám 8 a 9
python3 $S/podklad_jistot.py  --data data --zbyva  # kdo stavy jistoty ještě nemá
python3 $S/kontrola_gedcom.py strom.ged            # hotový soubor stromu před nahráním (rc 1 = nálezy, nenahrávat; upozornění rc nemění)
python3 $S/kontrola_gedcom.py strom.ged --vyjimky v.json --overena o.json --zakazana-slova slova.txt   # vše nepovinné
python3 $S/vztah.py 31                             # praprababička, 4. generace nad osobou č. 1 (funguje i bez dat)
python3 $S/vztah.py --text kapitola.md --data data --osoba-1 Jan   # příbuzenská slova, která nesedí s číslem (rc 1)
python3 $S/slepa_davka.py <složka čtenáře mimo repo> <klíč.json> vyrezy/<klic>.jpg …   # dávka pro čtení naslepo
bash    $S/cti-vyrez-gpt.sh <složka dávky s davka.tsv> <složka výřezů> [model]           # čtení GPT přes Codex CLI
```

Místo `--data` jde nastavit proměnnou `RODOKMEN_DATA`. Bez jednoho z nich skripty skončí s chybou (rc 2) – výchozí cestu nemají.

Seznamy pro `kontrola_gedcom.py`: výjimka z nálezu je `{"druh", "osoba", "duvod"}` (u zakázaného slova a zbytku po čištění i `"text"`), prověřené upozornění
`{"druh", "osoba", "podrobnost", "duvod"}` doslova podle vypsaného řádku; řádek, který už nic nekryje, je chyba. Kryje-li výjimka víc osob
téhož jména, výpis na to upozorní a pole `"text"` ji zúží na jednu. Zakázaná slova jsou regulární výrazy,
jeden na řádek, `#` je poznámka a `(?i)` nerozlišuje velikost písmen; bez přepínače výpis řekne, že kontrola slov neproběhla. Soubor jsme
zkoušeli na vlastních exportech a jednom exportu z MyHeritage, ne na souborech jiných programů.

## Co to neumí / limity

- **Bez pluginu rodokmen nefunguje.** Postup zápisu nálezu, ARON, Kramerius, výřezy i web jsou v pluginu; tady je jen doplněk.
  Psáno proti verzi 0.7.0, návody ověřené do 0.10.2 – změní-li autor formát `data/`, skripty a návody je potřeba ověřit znovu.
- **Pole `x`, stavy jistoty a ověření čtení se na webu šablony nezobrazí.** Naše stránky webu (doba, prameny, sourozenci,
  americká větev, blok jistoty u osoby), záplaty šablony a skript pro její aktualizaci jsou svázané s jedním projektem a nejsou tu.
- **Kontrola stromu je heuristika.** Roky bere regulárním výrazem z `y` a z faktů `f` (formát „* 14. 2. 1890“, „× 1835“,
  „† 1870“); jiný zápis dat nepozná a mlčí. Hlídá jen přímou linii (`P`), boční příbuzné (`SIDE`) ne. Kontrola, zda zápis
  v `r` osoby osobu opravdu jmenuje, běží jen u zápisů s naším polem `osoby`; bez něj (data čisté šablony) neběží a skript
  vypíše jen souhrnný počet takových zápisů.
- **Stav „doloženo“ hlídá stroj jen napůl:** pozná třídu pramene a že dva zápisy v knihách jsou z různých svazků nebo 5+ let od
  sebe, ale nepozná, jestli zápis nese právě ten údaj bez „(?)“ a jestli neoznačený zápis není opis. To musí ověřit člověk nebo kritik.
- **Čtení naslepo je slepé jen tehdy, když ho pustíš jako samostatný proces mimo repozitář.** Podagent v téže konverzaci jména
  vidí (zprávy commitů, seznam souborů, `CLAUDE.md`, paměť). Tvoje globální pokyny Claude Code čtenář dostane taky.
- **GPT není nezávislý hlas, jen detektor.** 3. 11. 2026 chyboval u kurentu na 5 z 9 výřezů a u latinských formulářů na 4 z 5;
  shoda tří čtení téhož výřezu se ukázala jako shodná chyba. Rozhoduje druhý zápis jinou rukou nebo třetí zvětšení snímku.
- **Model `gpt-6-astra` je slug k 29. 10. 2026;** dostupnost silnějších modelů s předplatným ChatGPT v Codexu se mění (1. a 3. 11.
  2026 nešly, 13. 12. 2026 zkušební dotaz prošel) – ověř zkušebním dotazem. Jiný model dej třetím
  argumentem nebo proměnnou `RODOKMEN_GPT_MODEL`. Výřezy posílá k OpenAI – jen zápisy starší 100 let.
- **Ceny, adresy portálů a dostupnost fondů platí k datu u nich** (většinou 29. 10. – 5. 11. 2026). Adresy archivů se mění
  (Archiv ČÚZK se 2026 stěhoval), před prvním použitím ověř.
- **Čísla o souběhu jsou naše zkušenost, ne pravidla portálů:** ARON byl 6,5 h nedostupný v době, kdy běželi čtyři pomocníci
  po pěti stahováních; padl i web archivu, příčinu neznáme – držíme nejvýš 2 souběžná stahování (se dvěma běžely další běhy bez
  výpadku). U FamilySearch podle dokumentace pluginu hrozí blokace po ~1 000 požadavcích; za měsíc běhů jsme na ni
  nenarazili, první CAPTCHA přišla 27. 11. 2026 po 20 minutách práce pomocníka. Pojistky pomocníků (dávka 10 celých stran / asi 20 výřezů) jsou převzaté a neměřené.
- **`schranka_png.sh` je jen pro macOS** (osascript) a selftest ho jen syntakticky kontroluje. `cti-vyrez-gpt.sh` selftest
  pouští s atrapou Codexu – skutečné volání modelu netestuje.
- **Nic necommituje, neposílá ani nepublikuje.** Soukromí rodiny řeší pravidlo v `SKILL.md` (žijící do sdílených výstupů jen
  jméno a rok), ne technická zábrana – před sdílením výstupu ho čti sám.

## Soubory

| Soubor | K čemu |
|---|---|
| `SKILL.md` | postup, pole `x`, stavy jistoty podle zdroje, štítky výkladu doby, časté chyby |
| `reference/cteni-zapisu.md` | tahák formulářů (latina, maďarština, cyrilice, kurent), pasti rejstříků, ověření identity |
| `reference/zdroje-a-archivy.md` | Slovensko/Uhry, USA, Čechy: co kde je, ceny, registrace |
| `reference/brief-agent-snimky.md` | zadání pro prohlížečového agenta a pojistky pomocníků čtoucích obrázky |
| `reference/validace-druhym-modelem.md` | čtení naslepo, GPT přes Codex, PERO OCR |
| `reference/doplnkove-kolo.md` | prameny mimo matriky po každé dávce |
| `reference/cisla-domu-a-mapy.md` | od čísla domu k parcele a dnešní mapě; která stará mapa nese čísla domů |
| `reference/usa.md` | vystěhovalci v USA: kde začít, čísla sbírek, pasti |
| `reference/nocni-beh.md` | kontrolní seznam autonomního běhu |
| `reference/zadani-oponenta.md` | zadání kritika: nález oběma směry, váha opor z rodinného archivu, váha pramene u stavu doloženo |
| `reference/negativ-a-opakovani.md` | „není“ až po druhé cestě: stupně ověření 0–3, cesty podle archivu, seznam nenalezeného |
| `reference/fakta-z-nahravek.md` | fakta z nahrávek rozhovorů s rodinou do stromu |
| `reference/sporna-mista.md` | sporná místa: co rozhodne jiný doklad, síla doporučení, stránka pro uživatele, zápis verdiktu, komise tří modelů |
| `reference/zadosti-uradum.md` | žádosti a e-maily matrikám, archivům, obcím a cizím institucím: komu psát, forma, kontrola duplicit |
| `reference/zkusenosti-jinych-uzivatelu.md` | cizí, námi neověřené zkušenosti z hlášení uživatelů pluginu 24.–28. 11. 2026 |
| `reference/sablony.md` | stavy údajů, zápis, protokol běhu, deník, žádost na matriku |
| `scripts/*.py`, `*.sh` | skripty výš; `scripts/selftest.sh` = selftest na smyšlených datech |

Garant: @adamkovicmarek. Vylepšení vítána – dej vědět, ať je převezmu i do svého projektu.

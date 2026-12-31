# Od čísla domu k mapě (Slovensko a bývalé Uhry; Čechy stručně)

Postup z rešerše 29. 10. 2026 (východní Slovensko, obec Zdoba u Košic). Hotovo je, když má dům předka v jednom roce doloženou
parcelu na historické mapě přenesenou na dnešní mapu, nebo je zapsáno, který krok selhal a proč.

## Co platí
- **Uherské katastrální mapy nesou zpravidla čísla parcel; číslo domu na mapě bývá výjimkou (města, např. Kolozsvár 1896: červeně
  čísla domů, černě parcely). Vojenská mapování mají jen obrysy domů.** Číslo domu v obrysu hledej, ale počítej s tím, že tam nebude;
  spojku číslo domu ↔ parcela dává pozemková kniha (telekkönyv) nebo písemný operát katastru (parcelní protokol, seznam majitelů
  domů). Čechy mají jiná pravidla, viz oddíl Čechy.
- **Čísla domů se přečíslovávala** (konskripce 18. století, katastr 1850–60, sčítání, po 1918, po 1950). Příklad Zdoba: 1860–1908
  stálé (jedna rodina 48 let v č. 2), mezi 1908 a 1930 asi změna (všech 8 porovnatelných čísel má 1930 jiný rod), po 1953 jistě
  (dnešní č. 1–13 leží mimo tehdejší zástavbu; kostel 1930 č. 75, dnes 216). Čísla z různých dob se neztotožňují bez dokladu.

## Postup
1. **Tabulka čísel domů rodiny**: rok · číslo · osoba · zdroj (ark/snímek). Pozor na knihy bez rubriky čísla domu.
2. **Konkordance sousedů**: pro každé číslo rody v různých letech; když všechny rody najednou změní číslo → „přečíslování mezi X a Y (pravděpodobné)".
3. **Dnešní číslování** z Registra adries přes službu ZBGIS (prostorový dotaz obdélníkem, strop 1 000 záznamů):
   `https://zbgis.skgeodesy.sk/zbgis/rest/services/RA_Adresne_body/MapServer/0/query?geometry=<lon_min>,<lat_min>,<lon_max>,<lat_max>&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=false&f=json`
   (pole `PROPERTYREGISTRATIONNUMBER` = súpisné číslo, `ADDRESSPOINTAXISB/L` = šířka/délka). Uložit CSV.
4. **Test návaznosti**: export ŠMO 5 (1. vydání, `SMO5_1vydanie`) a reambulovaného 3. vojenského mapování (`HM_III_VM`) přes
   `…/MapServer/export?bbox=<EPSG:3857>&bboxSR=3857&imageSR=3857&size=2400,<v>&format=png&f=image`, vykreslit body z kroku 3; leží-li nízká
   dnešní čísla mimo tehdejší domy, je dnešní číslování mladší. Pevné body (kostel, škola) porovnat ve sčítání a dnes.
5. **Jaké katastrální mapy a operáty existují**: Slovensko – seznamy ÚAGK Bratislava (geoportal.sk/files/uagk/*.pdf: původní mapy, kopie,
   otisky, písemné operáty; 29. 10. 2026 vadný certifikát, číst přes Wayback Machine); Maďarsko/Hungaricana – `maps.hungaricana.hu` hledání
   maďarským názvem obce. Zapsat „druh · rok · signatura · listy · kde".
6. **Prohlédnout mapu zdarma** (Hungaricana prohlížeč, plné rozlišení jen tam; publikace vyžaduje svolení MNL): zastavěná část bývá na
   příložné mapě 1:1440; zapsat parcelní čísla domovních parcel; hledat i čísla domů v obrysech (jiná barva, v kroužku).
7. **Spojka číslo domu ↔ parcela**: (a) pozemková kniha – žádost na okresní úřad, katastrální odbor, o „kópiu z pozemkovej knihy" (jméno
   vlastníka v historickém tvaru, období, parcely); (b) písemný operát ÚAGK – sken parcelního protokolu intravilánu (orientačně 5 € za list,
   stav 2021; e-mail uagk@skgeodesy.sk); (c) Maďarsko MNL S 78/S 79.
8. **Přenos na dnešní mapu**: sken listu s intravilánem z doby předka; přenos podle pevných bodů na ortofoto ZBGIS; úředně „identifikácia
   parcely" (katastrální odbor, § 69 zákona 162/1995 Z. z.).
9. **Dnešní dům**: MAPKA `https://zbgis.skgeodesy.sk/mapka/sk/kataster?pos=<šířka>,<délka>,<zoom>` → súpisné číslo, parcela, list vlastnictví;
   Street View / Mapy.com letecky. O žijících vlastnících jen jméno a rok; fotky domů jen soukromě.
10. **Vojenská mapování** (1. 1782–85, 2. 1819–69, 3. 1869–87, reambulace 1920–34) jen jako obraz doby; Arcanum (12,90 €/měsíc k 29. 10. 2026,
    obnovuje se samo) je pro hledání domu zbytné, hodí se na ilustrace.
11. **Zápis**: „dům č. X (rok) = parcela Y na mapě Z (rok) = dnes súpisné č. W" s důkazním stavem u každé rovnosti; přečíslování jako vlastní řádek.

## Čechy (stručně)
Mapy stabilního katastru 1826–1843 jsou zdarma v aplikaci Archiv ÚAZK (`ags.cuzk.gov.cz/archiv`). **Oprava 19. 12. 2026:** starší
verze tohoto návodu tvrdila, že čísla popisná nesou i císařské otisky. Nenesou – ověřeno na mapách tří vsí ve dvou krajích:
- **Originální mapa a císařský otisk nesou jen čísla parcel:** stavební černě v budově, pozemkové červeně. Kdo číslo z otisku čte
  jako číslo domu, najde cizí dům (v jedné vsi stálo na otisku 55 v domě, který je podle skici čp. 37). Na originální mapě po
  opravě (1869–1881) dostaly nové domy nová čísla stavebních parcel (šrafované budovy, červené zlomky) – psát „dokresleno při
  opravě“, ne „stál už při mapování“.
- **Číslo popisné nese indikační skica, ale zápis se liší podle kraje:** na skicách Bydžovského kraje 1841–1842 červeně v budově,
  často s tečkou („26.“), a stavební parcela černě vedle; na skice Klatovského kraje z roku 1837 černě v kroužku a stavební
  parcela malou černou číslicí vedle. Číslo domu držitele stojí na polích a zahradách („N° 26“, „C° 20“).
- **Na každé skice urči, které číslo je které:** číslo, které se shoduje se stavební parcelou na otisku téže obce, je parcela;
  druhé číslo v budově je číslo popisné. Neber barvu ani kroužek z jiné obce.
- **Čísla popisná mohla být do skici doplněna až při opravě 1869–1881** – nevyloučeno, na našich mapách nerozhodnuto. U sporného
  čísla domu piš „číslo podle skici (rok mapování; doplnění při opravě nevyloučeno)“.
- Dům na staré mapě ztotožni přes stavební parcelu, ne podle stejného čísla.

1.–3. vojenské mapování (`oldmaps.geolab.cz`) má jen obrysy; dnešní čísla jsou v Nahlížení do KN (`nahlizenidokn.cuzk.cz`).
Čísla popisná v Čechách jsou od 1770 (tereziánské číslování) zpravidla stálá, přečíslování jen místně (ověřit v obecní kronice) –
přesto čísla domů přes přečíslování nejsou oporou ztotožnění osoby bez dalšího dokladu.
Tabulku čísel domů veď v projektu na jednom místě (plugin ji nezná). U nás to byl do 11. 11. 2026 vlastní soubor `data/rozsireni/domy.json`;
od té doby ji skládáme z hlaviček souborů domů a obcí ve wiki (obec nese rok přečíslování a převodní tabulku, dům soustavu číslování).

# Původ obrázků ukázkové sazby

Obrázky ve složce `ukazka-obr/` jsou kopie obrázků veřejné ukázky podoby knihy (složka `kniha-sazba/ukazka-podoby/obr/`
ve znalostech genealogie repozitáře); ukázková sazba je potřebuje, aby šla porovnat s ukázkou podoby strana po straně. **Nejsou** pod licencí šablony
sazby ani skriptů. Kdo si podle šablony staví vlastní knihu, vezme si vlastní obrázky ze svých pramenů a u každého si ověří podmínky
archivu nebo portálu, ze kterého snímek má. Podmínky archivů a portálů pro další šíření snímků jsme u obrázků v této tabulce neověřovali.

## Mapy, výřezy z pramenů a kresba

| Soubor | Co to je | Poznámka k právům |
|---|---|---|
| `ukazka-obr/mapa-ru.svg`, `ukazka-obr/mapa-csr.svg`, `ukazka-obr/mapa-pluk74.svg` | vlastní mapy; hranice z projektu aourednik/historical-basemaps | GPL-3.0, text v `ukazka-obr/COPYING` |
| `ukazka-obr/snatek1792.jpg` | výřez z knihy oddaných farnosti Lázně Bělohrad (státní oblastní archiv) | předloha z roku 1792; snímek pořídil archiv |
| `ukazka-obr/bacso1893.jpg` | výřez z knihy zemřelých řeckokatolické farnosti (snímek na FamilySearch) | předloha z roku 1893; snímek pořídil provozovatel |
| `ukazka-obr/hatl1915.jpg` | výřez z matriky zemřelých pěšího pluku 74 (vojenský archiv) | předloha z roku 1915; snímek pořídil archiv |
| `ukazka-obr/kronika1888.jpg` | výřez z kroniky obce Vřesníku, psané od roku 1924 (okresní archiv) | snímek pořídil archiv |
| `ukazka-obr/skica.jpg`, `ukazka-obr/vidon-skica.jpg` | výřezy indikačních skic stabilního katastru z roku 1841 (špendlíky kreslí šablona) | předloha z roku 1841; snímek pořídil archiv |
| `ukazka-obr/vresnik-2vm-2048.jpg` | výřez mapy druhého vojenského mapování, 1842–1852 | předloha z 19. století; snímek pořídil provozovatel mapového portálu |
| `ukazka-obr/zdoba-mapa.jpg` | výřez vojenské mapy z let 1920–1934 | snímek pořídil provozovatel mapového portálu |
| `ukazka-obr/pozar1907.jpg` | výstřižek z deníku Wiener Zeitung, 1. října 1907 | předloha z roku 1907; snímek z digitální knihovny |
| `ukazka-obr/josefa35.jpg`, `ukazka-obr/vojak43.jpg` | dvě kabinetní fotografie z rodinné krabice, ateliéry v Hořicích a ve Vysokém Mýtě, před rokem 1920 | vlastní skeny rodinných fotografií |
| `ukazka-obr/prukaz1913-retus.jpg` | průkaz totožnosti c. k. státních drah z roku 1913 na rubu fotografie, po retuši: ze skenu (ve znalostech `ukazka-podoby/obr/prukaz1913.jpg`, beze změny) odstraněny šikmé škrtací čáry fialovou tužkou. Kde škrty křížily fialové razítko a podpis stejné barvy, retuš je poškodila: razítko „WIEN“ je v levé části vybledlé, úřední podpis za letopočtem má přerušené tahy, slepá pečeť vlevo je slabší a několik tištěných písmen a úseky rámečku pod škrty jsou neúplné. Čte se vždy z originálu | vlastní sken, vlastní retuš |
| `ukazka-obr/kresba47.jpg` | perokresba domu z knihy obce o domech, zveřejněné obcí na internetu; autor a rok kresby neznámé | práva ke kresbě neověřena |

## Ikony a viněta

| Soubor | Co to je | Původ |
|---|---|---|
| `ukazka-obr/ikony/lipa.svg`, `dvojkriz.svg`, `dum.svg`, `mec.svg` | značky rodu, místa a vojáka (lipový list, dvojkříž, dům, zkřížené meče); kreslí se barvou rodu (`currentColor`) | kresby z ukázky podoby (vložené SVG v `index.html`), převedené do souborů |
| `vineta.svg` | koncová viněta (dvě zúžené linky, uprostřed místo pro znak rodu); kreslí se barvou rodu | podle viněty ukázky podoby |
| `zastupny-obrazek.png` | šedý obdélník místo obrázku (používají ho testy) | vlastní kresba, licence šablony |

## Znaky států, zemí, měst a útvarů (`ukazka-obr/znaky/`)

Všechny pocházejí z Wikimedia Commons; licence a autor podle stránky souboru. Platnost, území a důvod „nepoužívat“ znaků, které
stojí na stranách kapitol a částí, vede evidence `znaky-vzor.json` (kontroluje ji `kontrola_znaku.py`).

| Soubor | Znak | Autor | Licence | Zdroj |
|---|---|---|---|---|
| `mesto-dvur-kralove-do-2019.jpg` | Znak města Dvůr Králové nad Labem (podoba před rokem 2019) | neznámý autor | Public domain | https://upload.wikimedia.org/wikipedia/commons/0/0e/Coat_of_arms_of_Dv%C5%AFr_Kr%C3%A1lov%C3%A9_nad_Labem.jpg |
| `mesto-horice.png` | Znak města Hořice (v Podkrkonoší) | X4xmiliso | Public domain | https://upload.wikimedia.org/wikipedia/commons/f/f2/Znak_m%C4%9Bsta_Ho%C5%99ice.svg |
| `mesto-hostinne.png` | Znak města Hostinné | Jlorenz1 | CC BY 2.5 | https://upload.wikimedia.org/wikipedia/commons/4/49/Hostinn%C3%A9.svg |
| `mesto-jaromer-1898.jpg` | Znak města Jaroměře – kresba Ottova slovníku naučného | neznámý autor | Public domain | https://upload.wikimedia.org/wikipedia/commons/8/84/%C4%8C._2024._Znak_m%C4%9Bsta_Jarom%C4%9B%C5%99e.jpg |
| `mesto-jicin.png` | Znak města Jičín | (of code) cs:User:-xfi- | Public domain | https://upload.wikimedia.org/wikipedia/commons/5/5a/Jicin_CoA_CZ.svg |
| `mesto-kosice.png` | Znak města Košice | – | Public domain | https://upload.wikimedia.org/wikipedia/commons/3/3f/Coat_of_Arms_of_Ko%C5%A1ice.svg |
| `mesto-lazne-belohrad-1890.jpg` | Znak městyse Bělohradu (dnes Lázně Bělohrad) – kresba Ottova slovníku naučného, sv. 3 | neznámý autor | Public domain | https://upload.wikimedia.org/wikipedia/commons/d/de/%C4%8C._512._Znak_m%C4%9Bstyse_B%C4%9Blohradu.jpg |
| `mesto-miletin-1901.jpg` | Znak města Miletína – kresba Ottova slovníku naučného | neznámý autor | Public domain | https://upload.wikimedia.org/wikipedia/commons/9/96/%C4%8C._2766._Znak_m%C4%9Bsta_Milet%C3%ADna.jpg |
| `mesto-nova-paka.png` | Znak města Nová Paka | SVG made by pan BMP; original author ? | Public domain | https://upload.wikimedia.org/wikipedia/commons/2/22/Nov%C3%A1_Paka_CoA_CZ.svg |
| `mesto-pecka.png` | Znak městyse Pecka (okres Jičín) | SVG made by pan BMP; original author ? | Public domain | https://upload.wikimedia.org/wikipedia/commons/f/f9/Pecka_CoA_CZ.svg |
| `mesto-praha-maly.png` | Malý znak hlavního města Prahy (štít) | Petr Dlouhý | Public domain | https://upload.wikimedia.org/wikipedia/commons/4/4c/Praha_CoA_CZ_small.svg |
| `stat-abauj-torna.png` | Historický znak Abovsko-turnianské župy (Abaúj-Torna vármegye) | Madboy74 | Public domain | https://upload.wikimedia.org/wikipedia/commons/5/57/Coa_Hungary_County_Aba%C3%BAj-Torna_%28Historical%29.svg |
| `stat-cr-maly.png` | Malý státní znak České republiky (návrh Jiří Louda) | Jiří Louda | Public domain | https://upload.wikimedia.org/wikipedia/commons/2/20/Small_coat_of_arms_of_the_Czech_Republic.svg |
| `stat-cr-velky.png` | Velký státní znak České republiky | – | Public domain | https://upload.wikimedia.org/wikipedia/commons/e/ed/Coat_of_arms_of_the_Czech_Republic.svg |
| `stat-csfr-1990.png` | Státní znak České a Slovenské Federativní Republiky | Original: Unknown Vector: Tlusťa | Public domain | https://upload.wikimedia.org/wikipedia/commons/4/4e/Coat_of_arms_of_the_Czech_and_Slovak_Federal_Republic.svg |
| `stat-csr-1920-maly.png` | Malý státní znak Československé republiky (zákon č. 252/1920 Sb.) | Shazz | CC BY-SA 3.0 | https://upload.wikimedia.org/wikipedia/commons/1/1f/Lesser_coat_of_arms_of_Czechoslovakia_%281918-1938_and_1945-1961%29.svg |
| `stat-csr-1920-stredni.png` | Střední státní znak Československé republiky (1920) | Shazz | Public domain | https://upload.wikimedia.org/wikipedia/commons/2/29/Medium_coat_of_arms_of_Czechoslovakia_%281918-1938_and_1945-1961%29.svg |
| `stat-cssr-1960.png` | Státní znak Československé socialistické republiky | TFerenczy | CC BY-SA 4.0 | https://upload.wikimedia.org/wikipedia/commons/3/39/Coat_of_arms_of_Czechoslovakia_%281960%E2%80%931990%29.svg |
| `stat-kralovstvi-ceske-stit.png` | Znak Království českého – štít se lvem (jednoduchá podoba) | SirFranzPaul | CC0 | https://upload.wikimedia.org/wikipedia/commons/2/2d/Arms_of_the_Kingdom_of_Bohemia.svg |
| `stat-pensylvanie.png` | Znak státu Pensylvánie (Coat of arms of Pennsylvania) | Flag of Pennsylvania.svg: Author of xrmap; derivative work: Niagara | Public domain | https://upload.wikimedia.org/wikipedia/commons/b/be/Coat_of_arms_of_Pennsylvania.svg |
| `stat-protektorat-maly.png` | Menší znak Protektorátu Čechy a Morava | Bohemia_Moravia_Greater_Arms_1939-1945.svg: Fornax; derivative work: ARvєδuι + | Public domain | https://upload.wikimedia.org/wikipedia/commons/a/a0/Lesser_arms_of_Bohemia_and_Moravia_%281939-1945%29.svg |
| `stat-rakouske-cisarstvi-1815.png` | Znak Rakouského císařství (dvouhlavý orel s rakouským štítkem a řády) | Sodacan | CC BY-SA 3.0 | https://upload.wikimedia.org/wikipedia/commons/9/96/Imperial_Coat_of_Arms_of_the_Empire_of_Austria_%281815%29.svg |
| `stat-rakousko-uhersko-cisarsky-1866.png` | Císařský znak (dvouhlavý orel) užívaný v Rakousku-Uhersku před rokem 1915 | Sodacan | CC BY-SA 3.0 | https://upload.wikimedia.org/wikipedia/commons/2/28/Imperial_Coat_of_Arms_of_the_Empire_of_Austria.svg |
| `stat-rakousko-uhersko-maly-1915.png` | Malý společný znak Rakousko-Uherska (dva štíty pod korunou, podoba 1915) | Felipe Fidelis Tobias | CC BY-SA 4.0 | https://upload.wikimedia.org/wikipedia/commons/1/1f/Lesser_Coat_of_arms_of_Austria-Hungary_%281915%29.svg |
| `stat-sr.png` | Státní znak Slovenské republiky | Tlusťa | Public domain | https://upload.wikimedia.org/wikipedia/commons/d/d2/Coat_of_arms_of_Slovakia.svg |
| `stat-uhersko-maly-1896.png` | Malý znak Uherského království s korunou (podoba 1896–1915) | Thommy | Public domain | https://upload.wikimedia.org/wikipedia/commons/1/14/Coat_of_arms_of_Hungary_%281896-1915%29.svg |
| `stat-uhersko-maly-1915.png` | Malý znak Uherského království se svatoštěpánskou korunou (podoba z roku 1915) | József Sebestyén | Public domain | https://upload.wikimedia.org/wikipedia/commons/1/1d/Coat_of_arms_of_Hungary_%281915-1918%2C_1919-1946%2C_1990%29.svg |
| `stat-usa-great-seal.png` | Velká pečeť Spojených států amerických – lícová strana | U.S. Government | Public domain | https://upload.wikimedia.org/wikipedia/commons/5/5c/Great_Seal_of_the_United_States_%28obverse%29.svg |
| `utvar-prapor-spolecna-armada-lic.png` | Bílý prapor společné armády c. a k. (lícová strana s velkým habsburským orlem) – nesly ho i pěší pluky 34 a 74 | Felipe Fidelis Tobias | CC BY-SA 4.0 | https://upload.wikimedia.org/wikipedia/commons/6/6d/Regimental_Flag_of_the_Imperial-Royal_Landwehr%2C_Cerimonial_Flag_of_the_Gardebataillon_and_Standard_of_the_Common_Army_%28Obverse%29.svg |
| `utvar-prapor-spolecna-armada-rub.png` | Bílý prapor společné armády c. a k. (rubová strana s Pannou Marií ve věnci hvězd) | Felipe Fidelis Tobias | CC BY-SA 4.0 | https://upload.wikimedia.org/wikipedia/commons/e/e2/Cerimonial_Flag_of_the_Gardebataillon_and_Standard_of_the_Common_Army_%28Reverse%29.svg |

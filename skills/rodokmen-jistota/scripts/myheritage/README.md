# Čtení stránek shod MyHeritage v prohlížeči

**Podmínky MyHeritage skripty i přístup nástrojů s umělou inteligencí k účtu zakazují** (doslovné znění a mez naší kontroly:
`znalosti/genealogie/rodokmen/myheritage-shody.md`, oddíl Čtení shod). Skripty tu jsou jako doklad cesty, kterou jsme zkusili;
jestli je použít, rozhoduje uživatel po přečtení podmínek a na vlastní riziko (zrušení účtu, podle podmínek i právní kroky). Agent je nespouští bez jeho
výslovného souhlasu v té konverzaci.

Dva skripty pro pomocníka, který čte stránky „Prohlédnout shodu“ (match-compare) na MyHeritage v **přihlášeném prohlížeči
uživatele** přes Claude in Chrome (nástroj `javascript_tool`). Postup, pravidla a výtěžek popisuje
`znalosti/genealogie/rodokmen/myheritage-shody.md`; tady jen k čemu jsou soubory.

- `cti_shodu.js` – přečte otevřenou stránku shody a vrátí jeden řádek JSON: naše osoba a roky, název cizího stromu a jeho správce,
  fakta (pole, náš údaj, cizí údaj, štítek „Nové info“ / „Obohacené info“) a příbuzné. Nic nekliká, jen čte text stránky.
- `kopiruj_shodu.js` – výstup nástroje se u dlouhé shody ořezává; skript (s obsahem `cti_shodu.js` vloženým jako `window.__cti`)
  vloží vlevo nahoře tlačítko, které JSON zkopíruje do schránky (na Macu pak `pbpaste`). Nic se neopisuje ručně.

Pravidla (MyHeritage je placená služba, hrozí zrušení účtu a podle podmínek i právní kroky):
- jen na výslovný pokyn uživatele v té konverzaci a v rozsahu, který určil;
- jen čtení, **pauza 10 s mezi stránkami**, **jeden pomocník v prohlížeči najednou**;
- nic neklikat, co mění data: Potvrdit, Odmítnout, Uložit do rodokmenu, Extrahovat, zprávy správcům, nákupy;
- CAPTCHA, „neobvyklá aktivita“, výzva k přihlášení, 403/429 → okamžitě konec a hlášení uživateli;
- jména správců cizích stromů jsou cizí osobní údaje – zůstávají v souborech projektu, nikam ven.

Selektory (`data-automations`) a česká věta „byla nalezena v … spravovan…“ odpovídají stránce k 28. 11. 2026 v českém rozhraní;
po změně webu je ověř na jedné shodě.

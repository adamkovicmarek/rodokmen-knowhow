# Změny

## 1.0.0 – 1. 12. 2026

- **Tři skilly a plugin.** Repozitář nese tři skilly – `rodokmen-jistota`, `rodokmen-kniha` a `rodokmen-rozhovory` – a dá se
  nainstalovat jako plugin `rodokmen-knowhow` (`/plugin marketplace add adamkovicmarek/rodokmen-knowhow`,
  `/plugin install rodokmen-knowhow@rodokmen-knowhow`); skilly se pak jmenují `rodokmen-knowhow:<název skillu>`. Instalace
  kopií jedné složky do `~/.claude/skills/` funguje dál.
- **Přejmenování `rodokmen-sk` → `rodokmen-jistota`.** Obsah skillu zůstal, název teď říká, co skill dělá. Kdo má starou kopii,
  smaže složku `~/.claude/skills/rodokmen-sk`, zkopíruje `skills/rodokmen-jistota` a pustí jeho kontrolu
  `scripts/selftest.sh` (poslední řádek `SELFTEST PROŠEL (14 kontrol)`). Ve vlastních zadáních a poznámkách přepište název skillu.
- **Šablona sazby přesunuta.** Šablona Typst, převod rukopisu, měření PDF a ukázková kapitola jsou nově ve skillu `rodokmen-kniha`,
  složka `skills/rodokmen-kniha/sazba/`; ve `znalosti/genealogie/rodokmen/kniha-sazba/` zůstala ukázka podoby knihy.
- **Nový skill `rodokmen-rozhovory`:** přepis rozhovorů s rodinou se jmény mluvčích podle otisku hlasu, v počítači uživatele.

## První veřejná verze – 30. 11. 2026

Znalosti ze stavby rodokmenu z matrik, skill `rodokmen-sk`, šablona sazby knihy a ukázka podoby knihy.

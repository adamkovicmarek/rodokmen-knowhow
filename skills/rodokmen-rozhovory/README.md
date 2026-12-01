# rodokmen-rozhovory

Claude Code skill na **přepis rozhovorů s rodinou se jmény mluvčích**: nahrávka z telefonu, diktafonu nebo z Plaudu → přepis
s časy → mluvčí podle otisku hlasu → kontrola na jedné stránce v prohlížeči → oprava jmen osob a obcí → přepis, ze kterého
jde dohledat, kdo co řekl. Potvrzené hlasy se ukládají do banky, aby se v dalších nahrávkách poznaly samy. Všechno běží
v počítači uživatele; zvuk, otisky hlasu ani přepisy nikam neodcházejí. Telemetrii knihovny pyannote (název pipeline, délka
nahrávky a počet mluvčích na server autorů) skripty před jejím načtením vypínají, takže ven nejde ani zvuk, ani text. Příklady jmen v návodu a testech jsou vymyšlené.

## Co umí

- **přepis nahrávky z telefonu** lokálním Whisperem na slova s časy a jejich rozdělení podle mluvčích (pyannote);
- **načtení nahrávky z Plaudu** (odpověď jeho konektoru MCP, zvuk se stáhne hned – odkaz platí 5 minut);
- **otisk hlasu** každé repliky a **stránku ukázek hlasů**, na které uživatel pojmenuje mluvčí;
- **přiřazení mluvčích** podle vzorů a banky hlasů, s neznámým hlasem a dalším kolem ukázek, když je potřeba;
- **vynechání pasáží**, které do přepisu nepatří (značka `[vynecháno]` ve všech souborech);
- **opravy jmen**: návrh modelu → nezávislý druhý přepis Whisperem → kritik → třídění na automatické a ke schválení;
- **jednu stránku ke kontrole** (neznámé hlasy, rizikové repliky, slepý vzorek bez návrhu, sporná jména);
- **deník kvality** s chybovostí slepého vzorku a **regresní měření** proti ručně označenému vzorku;
- pravidla, jak z přepisu brát fakta do rodokmenu (v `SKILL.md`, krok 10).

## Co neumí

- **Lokální přepis jen na počítači Apple Silicon** (mlx-whisper). Jinde vyrob soubor slov jiným přepisovačem (tvar níž)
  a pokračuj od rozdělení podle mluvčích.
- **Cesta z telefonu je vyzkoušená, ne změřená.** Proběhla na pětiminutovém výřezu jedné nahrávky (791 slov, 51 replik,
  3 mluvčí); přesnost textu ani mluvčích jsme na ní neměřili. Text tam dává jen Whisper, který v našem srovnání proti Plaudu
  prohrál 129 : 42 (Whisper ve výchozím nastavení; skill má vypnuté `condition_on_previous_text` a zapnuté časy slov
  `word_timestamps`, vliv jsme neměřili).
- Všechna změřená čísla jsou z jedné rodiny a jedné návštěvy. Přenos hlasu mezi dny, místnostmi a mikrofony jsme neměřili.
- **Dětské hlasy a hluk:** dětský hlas bez vlastního vzoru vyjde nejblíž ženě; krátké repliky 1–2 s („No“, „Co?“) a repliky,
  ve kterých se slili dva mluvčí, jsou nejčastější chyby. Vliv hluku na přesnost jsme neměřili.
- Skill nikdy nepřepisuje celý text přepisu (opravuje jen jednotlivá jména a vynechává pasáže, které určí uživatel) a fakta do stromu sám nezapisuje – to dělá člověk po poslechu (skill `rodokmen-jistota`).
- Nic necommituje, neposílá ani nepublikuje.

## Požadavky

- Claude Code; macOS na Apple Silicon pro lokální přepis.
- `ffmpeg` (s ním `ffprobe`) – na Macu `brew install ffmpeg`; pro kontrolu skillu navíc `node` (`brew install node`).
- Python 3.10 nebo novější (vyzkoušeno s 3.12) ve **dvou oddělených prostředích**, protože pyannote potřebuje jinou verzi
  knihovny torch než přepis:
  - přepis a zbytek postupu: mlx-whisper 0.4.2, numpy, pytest;
  - hlasy: pyannote.audio 4.1.1, torch 2.15.0 a model `pyannote/speaker-diarization-community-1` – účet na
    [Hugging Face](https://huggingface.co), souhlas s podmínkami modelu na jeho stránce a přihlášení `hf auth login`.

Založení prostředí (`<SKILL_DIR>` je složka skillu; prostředí si ulož, kam chceš, jen ne do repozitáře):

```
python3 -m venv ~/.venvs/rozhovory-prepis
~/.venvs/rozhovory-prepis/bin/pip install -r <SKILL_DIR>/requirements-prepis.txt -r <SKILL_DIR>/requirements-testy.txt
python3 -m venv ~/.venvs/rozhovory-hlasy
~/.venvs/rozhovory-hlasy/bin/pip install -r <SKILL_DIR>/requirements-hlasy.txt
~/.venvs/rozhovory-hlasy/bin/hf auth login
```

`python3` musí být verze 3.10 nebo novější (systémový Python macOS bývá 3.9 – pak použij např. `brew install python`).

## Instalace

Pluginem (skill se pak jmenuje `rodokmen-knowhow:rodokmen-rozhovory`):

```
/plugin marketplace add adamkovicmarek/rodokmen-knowhow
/plugin install rodokmen-knowhow@rodokmen-knowhow
```

Aktualizace: v Claude Code `/plugin marketplace update rodokmen-knowhow`, pak v terminálu
`claude plugin update rodokmen-knowhow@rodokmen-knowhow` a restart Claude Code; automatickou aktualizaci zapneš v `/plugin`
v seznamu katalogů (marketplaces). Podrobně úvodní README repozitáře, odstavec Aktualizace.

Kopií jedné složky:

```
git clone https://github.com/adamkovicmarek/rodokmen-knowhow.git
mkdir -p ~/.claude/skills
cp -R rodokmen-knowhow/skills/rodokmen-rozhovory ~/.claude/skills/
PYTHON=~/.venvs/rozhovory-prepis/bin/python bash ~/.claude/skills/rodokmen-rozhovory/scripts/selftest.sh
```

## Kontrola, že vše běží

```
PYTHON=<Python prostředí přepisu> bash <SKILL_DIR>/scripts/selftest.sh
```

`<SKILL_DIR>` je složka skillu (po instalaci pluginem leží jinde než v `~/.claude/skills/`). Kontrola ověří Python 3.10+,
programy `ffmpeg`, `ffprobe` a `node`, knihovny pytest a numpy a pustí testy skillu na vymyšlených datech (bez modelů a bez
skutečného zvuku). Do složky skillu nic nezapisuje. Když něco chybí, skončí kódem 2 a jednou větou řekne, co nainstalovat.
Očekávaný poslední řádek:

```
SELFTEST PROŠEL (<N> testů)
```

## První použití (nahrávka z telefonu)

```
<přepis>/bin/python <SKILL_DIR>/scripts/prepis_slova.py rozhovor.m4a --vystup nahravky/2026-01-01-babicka-slova.json
<hlasy>/bin/python  <SKILL_DIR>/scripts/rozdel_mluvci.py rozhovor.m4a nahravky/2026-01-01-babicka-slova.json nahravky/2026-01-01-babicka --nazev "Babička"
<hlasy>/bin/python  <SKILL_DIR>/scripts/otisky.py nahravky/2026-01-01-babicka
```

Pak agentovi: „Načti skill rodokmen-rozhovory a pokračuj s nahrávkou `nahravky/2026-01-01-babicka` – mluví babička, děda a já.“
Další kroky (ukázky hlasů, přiřazení, jména, stránka ke kontrole, dokončení) vede `SKILL.md`. Bez `--prepsat` `rozdel_mluvci.py`
nic nemaže a nad složkou, kde už přepis nebo zvuk je, skončí chybou; `--prepsat` nahradí přepis i zvuk `audio-plaud.<přípona>` –
nad složkou z Plaudu tedy i stažený zvuk z Plaudu (nástroj nepozná, kdo soubor zapsal).

## Soubor slov z jiného přepisovače

`rozdel_mluvci.py` bere JSON pole slov s časy v sekundách od začátku nahrávky:

```
[
  {"slovo": "Dobrý", "start": 0.52, "konec": 0.81},
  {"slovo": "den.", "start": 0.81, "konec": 1.10}
]
```

`slovo` je text (interpunkce zůstává u slova – konec věty `.`, `?`, `!` pomáhá dělit dlouhé repliky), `start` a `konec` čísla.
Jiný tvar nástroj odmítne s hláškou, která řekne, co čeká.

## Soubory

| Soubor | K čemu |
|---|---|
| [`SKILL.md`](SKILL.md) | postup v deseti krocích, nastavení Whisperu, co je změřeno, pasti, časté chyby |
| [`priklad/slovnik-jmen.md`](priklad/slovnik-jmen.md) | vzor slovníku jmen (přezdívky, žijící, předci, jen ke schválení) |
| [`priklad/nikdy-automaticky.txt`](priklad/nikdy-automaticky.txt) | vzor seznamu jmen, která se nikdy neopravují automaticky |
| [`scripts/prepis_slova.py`](scripts/prepis_slova.py) | přepis celé nahrávky Whisperem na slova s časy |
| [`scripts/rozdel_mluvci.py`](scripts/rozdel_mluvci.py), [`scripts/telefon.py`](scripts/telefon.py) | úseky mluvčích (pyannote) a složení replik do složky nahrávky |
| [`scripts/plaud_mcp.py`](scripts/plaud_mcp.py) | načtení odpovědi konektoru Plaudu a stažení zvuku |
| [`scripts/otisky.py`](scripts/otisky.py) | otisk hlasu každé repliky |
| [`scripts/plaud_mluvci.py`](scripts/plaud_mluvci.py) | ukázky, přiřazení, vynechání, třídění jmen, stránka kontroly, dokončení |
| [`scripts/whisper_jmena.py`](scripts/whisper_jmena.py) | nezávislý druhý přepis okolí návrhů jmen |
| [`scripts/oprava_jmen.py`](scripts/oprava_jmen.py), [`scripts/jmena_auto.py`](scripts/jmena_auto.py) | slovník zkomolenin a pravidla automatických oprav |
| [`scripts/regrese_mluvci.py`](scripts/regrese_mluvci.py) | měření přiřazení proti ručně označenému vzorku |
| `scripts/mluvci.py`, `banka.py`, `denik_kvality.py`, `stranka_hlasu.py`, `vynechani.py`, `lib.py` | knihovny postupu |
| [`scripts/selftest.sh`](scripts/selftest.sh), `tests/` | kontrola skillu a testy |
| `requirements-*.txt` | knihovny dvou prostředí a testů |

Zkušenosti, čísla a pasti:
[znalosti/rozhovory-s-rodinou-nahravky.md](znalosti/rozhovory-s-rodinou-nahravky.md).

## Licence

Texty (`SKILL.md`, `README.md`, `priklad/`) CC BY 4.0; skripty a testy (`scripts/`, `tests/`) MIT.

Garant: @adamkovicmarek.

#!/usr/bin/env bash
# Selftest skriptů skillu rodokmen-jistota na smyšlených datech (osoby Novákovi z Holic jsou vymyšlené).
# Nic mimo dočasnou složku nemění, síť ani Codex nevolá (místo codex podstrčí atrapu).
# Použití: bash <SKILL_DIR>/scripts/selftest.sh       rc 0 = vše prošlo
set -u
TADY="$(cd "$(dirname "$0")" && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
PY="${PYTHON:-python3}"
PROSLO=0

ok()   { PROSLO=$((PROSLO + 1)); echo "OK   $1"; }
fail() { echo "CHYBA $1" >&2; echo "--- výstup:" >&2; cat "$TMP/vystup" >&2 2>/dev/null; exit 1; }
# spust <čekaný rc> <popis> <příkaz…> – výstup (stdout i stderr) jde do $TMP/vystup
spust() {
  local cekany="$1" popis="$2"; shift 2
  "$@" > "$TMP/vystup" 2>&1
  local rc=$?
  [ "$rc" -eq "$cekany" ] || fail "$popis: návratový kód $rc, čekán $cekany"
}
obsahuje() { grep -q -- "$1" "$TMP/vystup" || fail "$2: ve výstupu chybí „$1“"; }

"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' || { echo "CHYBA: potřeba Python 3.9+" >&2; exit 1; }

# --- smyšlený projekt podle formátu pluginu rodokmen (data/osoby.py, zaznamy.json, prepisy.json)
DATA="$TMP/projekt/data"
mkdir -p "$DATA" "$TMP/projekt/vyrezy"
cat > "$DATA/osoby.py" <<'EOF'
P = {
 1: dict(n="Jan Novák", sex="M", y="1810–1870", st="doc",
         f=["* 14. 2. 1810 Holice čp. 112", "× 1835 Holice", "† 1870 Holice"],
         r=["holice_krest_jan_novak_1810"],
         x=dict(st="doc", link="doc", udaje=[
             dict(u="dolozeno", t="narozen 14. 2. 1810", z=["holice_krest_jan_novak_1810", "holice_snatek_jan_novak_1835"]),
             dict(u="odvozeno", t="otec kovář (z povolání při křtu)", z=["holice_krest_jan_novak_1810"]),
         ])),
 2: dict(n="Václav Novák", sex="M", y="1780–1840", st="doc",
         f=["* 1780", "× 1805 Holice", "† 1840"], r=["holice_snatek_vaclav_novak_1805"],
         x=dict(st="doc", link="doc")),
 3: dict(n="Barbora Malá", sex="F", y="* asi 1785", st="prob",
         f=["* asi 1785 Ostřetín"], note="Rodné příjmení jen ze křtu syna.",
         x=dict(st="prob", link="prob")),
}
EOF
cat > "$DATA/zaznamy.json" <<'EOF'
[
 {"klic": "holice_krest_jan_novak_1810", "svazek": "narozeni-1800", "snimek": 57, "druh": "N", "datum": "14. 2. 1810",
  "nazev": "Křest Jana Nováka", "osoby": [1, 2, 3], "stav": "doc", "overeni": {"cteni": 2, "naslepo": true}},
 {"klic": "holice_snatek_jan_novak_1835", "svazek": "oddani-1830", "snimek": 12, "druh": "O", "datum": "3. 5. 1835",
  "nazev": "Sňatek Jana Nováka", "osoby": [1], "stav": "doc"},
 {"klic": "holice_snatek_vaclav_novak_1805", "svazek": "oddani-1800", "snimek": 40, "druh": "O", "datum": "20. 6. 1805",
  "nazev": "Sňatek Václava Nováka", "osoby": [2, 3], "stav": "doc"}
]
EOF
cat > "$DATA/prepisy.json" <<'EOF'
{"holice_krest_jan_novak_1810": {"orig": "[Datum] 14. Februar 1810\n[Haus] 112\n[Name] Johann", "cs": "Jan, syn Václava"}}
EOF

# --- 1. kde leží data: argument, proměnná, chybějící a prázdná hodnota
spust 0 "over_osoby s --data" "$PY" "$TADY/over_osoby.py" --data "$DATA"
ok "over_osoby: osoby.py jsou čistá data"
spust 2 "kontrola_stromu bez --data" env -u RODOKMEN_DATA "$PY" "$TADY/kontrola_stromu.py"
obsahuje "RODOKMEN_DATA" "kontrola_stromu bez --data"
spust 2 "kontrola_stromu s prázdnou RODOKMEN_DATA" env RODOKMEN_DATA= "$PY" "$TADY/kontrola_stromu.py"
ok "bez --data i s prázdnou proměnnou skončí chybou s návodem (rc 2)"
spust 2 "kontrola_stromu se složkou bez osoby.py" "$PY" "$TADY/kontrola_stromu.py" --data "$TMP"
obsahuje "není osoby.py" "složka bez osoby.py"
ok "složka bez osoby.py se odmítne"

# --- 2. kontrola stromu: platná data, pak rozbitá kopie
spust 0 "kontrola_stromu na platných datech" env RODOKMEN_DATA="$DATA" "$PY" "$TADY/kontrola_stromu.py"
obsahuje "Osob 3, zápisů 3." "kontrola_stromu"
obsahuje "CHYBY (0)" "kontrola_stromu"
ok "kontrola_stromu: platný strom projde (data z proměnné RODOKMEN_DATA)"
ROZBITA="$TMP/rozbita/data"; mkdir -p "$ROZBITA"; cp "$DATA"/*.json "$ROZBITA/"
sed -e 's/sex="F"/sex="M"/' -e 's/r=\["holice_snatek_vaclav_novak_1805"\]/r=["neexistuje_1800"]/' "$DATA/osoby.py" > "$ROZBITA/osoby.py"
spust 1 "kontrola_stromu na rozbitých datech" "$PY" "$TADY/kontrola_stromu.py" --data "$ROZBITA"
obsahuje "Kekulého číslo čeká F" "kontrola_stromu – pohlaví"
obsahuje "neexistující zápis neexistuje_1800" "kontrola_stromu – odkaz r"
ok "kontrola_stromu: chytí špatné pohlaví podle Kekulého čísla a odkaz na neexistující zápis (rc 1)"

MEZ="$TMP/mez/data"; mkdir -p "$MEZ"; cp "$DATA"/*.json "$MEZ/"
sed -e 's/f=\["\* asi 1785 Ostřetín"\]/f=["* asi 1785 Ostřetín", "† po 1800"]/' "$DATA/osoby.py" > "$MEZ/osoby.py"
grep -q "† po 1800" "$MEZ/osoby.py" || fail "selftest: příprava dat s „† po“ selhala"
spust 0 "kontrola_stromu s „† po 1800“ u matky" "$PY" "$TADY/kontrola_stromu.py" --data "$MEZ"
grep -q "před narozením" "$TMP/vystup" && fail "kontrola_stromu: „† po 1800“ vzato jako rok úmrtí"
ok "kontrola_stromu: „† po 1800“ je dolní mez, ne úmrtí před narozením dítěte"

BEZ="$TMP/bez_osob/data"; mkdir -p "$BEZ"; cp "$DATA/osoby.py" "$DATA/prepisy.json" "$BEZ/"
"$PY" -c 'import json,sys; z=json.load(open(sys.argv[1])); [x.pop("osoby", None) for x in z[1:]]; json.dump(z, open(sys.argv[2], "w"), ensure_ascii=False)' \
  "$DATA/zaznamy.json" "$BEZ/zaznamy.json"
spust 0 "kontrola_stromu se zápisy bez pole osoby" "$PY" "$TADY/kontrola_stromu.py" --data "$BEZ"
obsahuje "2 zápisů bez pole osoby" "kontrola_stromu – souhrn zápisů bez osob"
grep -q "není v jeho \`osoby\`" "$TMP/vystup" && fail "kontrola_stromu: upozornění po zápisech bez pole osoby"
ok "kontrola_stromu: zápisy bez pole osoby jen jedním souhrnným řádkem, bez upozornění po zápisech"

# --- 3. osoby.py s kódem se nespustí
KOD="$TMP/kod/data"; mkdir -p "$KOD"; cp "$DATA"/*.json "$KOD/"
{ echo 'import os'; cat "$DATA/osoby.py"; } > "$KOD/osoby.py"
spust 1 "over_osoby na souboru s kódem" "$PY" "$TADY/over_osoby.py" --data "$KOD"
spust 2 "kontrola_stromu na souboru s kódem" "$PY" "$TADY/kontrola_stromu.py" --data "$KOD"
obsahuje "není čistý soubor dat" "kontrola_stromu na souboru s kódem"
ok "osoby.py s příkazem import se odmítne dřív, než se spustí"

# --- 4. stavy jistoty
spust 0 "jistota_udaju na platných datech" "$PY" "$TADY/jistota_udaju.py" --data "$DATA"
obsahuje "1 z 3 osob, 2 údajů, pravidla drží" "jistota_udaju"
ok "jistota_udaju: platné stavy projdou (doloženo ze dvou zápisů v různých knihách)"
JIST="$TMP/jistota/data"; mkdir -p "$JIST"; cp "$DATA"/*.json "$JIST/"
sed -e 's/u="dolozeno", t="narozen 14. 2. 1810"/u="precteno", t="narozen 14. 2. 1810 (?)"/' "$DATA/osoby.py" > "$JIST/osoby.py"
spust 1 "jistota_udaju s (?) u stavu přečteno" "$PY" "$TADY/jistota_udaju.py" --data "$JIST"
obsahuje "nesmí být přečteno" "jistota_udaju – nejisté čtení"
ok "jistota_udaju: nejisté čtení „(?)“ u stavu přečteno se odmítne (rc 1)"
sed -e 's/u="dolozeno", t="narozen 14. 2. 1810"/u=1, t="narozen 14. 2. 1810"/' "$DATA/osoby.py" > "$JIST/osoby.py"
spust 1 "jistota_udaju s číslem staré stupnice" "$PY" "$TADY/jistota_udaju.py" --data "$JIST"
obsahuje "1 → dolozeno" "jistota_udaju – číslo staré stupnice"
ok "jistota_udaju: číslo staré stupnice 1–7 se odmítne s návodem k přepisu (rc 1)"
sed -e 's/z=\["holice_krest_jan_novak_1810", "holice_snatek_jan_novak_1835"\]/z=["holice_krest_jan_novak_1810"]/' "$DATA/osoby.py" > "$JIST/osoby.py"
spust 1 "jistota_udaju: doloženo z jediné matriky" "$PY" "$TADY/jistota_udaju.py" --data "$JIST"
obsahuje "jeden zápis v matrice nebo gruntovní knize je přečteno" "jistota_udaju – jediná kniha"
ok "jistota_udaju: doloženo z jediného zápisu v knize se odmítne (rc 1)"
"$PY" -c 'import json,sys; z=json.load(open(sys.argv[1])); z[0]["trida_pramene"]="list"; json.dump(z, open(sys.argv[2], "w"), ensure_ascii=False)' \
  "$DATA/zaznamy.json" "$JIST/zaznamy.json"
spust 0 "jistota_udaju: doloženo z jediného listu" "$PY" "$TADY/jistota_udaju.py" --data "$JIST"
obsahuje "1 z 3 osob, 2 údajů, pravidla drží" "jistota_udaju – jediný list"
ok "jistota_udaju: jediný zápis třídy list (rodný list, výpis) na doloženo stačí"
cp "$DATA/osoby.py" "$JIST/osoby.py"
"$PY" -c 'import json,sys; z=json.load(open(sys.argv[1])); z[1]["opis_z"]=z[0]["klic"]; json.dump(z, open(sys.argv[2], "w"), ensure_ascii=False)' \
  "$DATA/zaznamy.json" "$JIST/zaznamy.json"
spust 1 "jistota_udaju: opis a jeho originál" "$PY" "$TADY/jistota_udaju.py" --data "$JIST"
ok "jistota_udaju: opis (opis_z) a jeho originál jsou jeden zápis, na doloženo nestačí (rc 1)"
"$PY" -c 'import json,sys; z=json.load(open(sys.argv[1])); z[0]["trida_pramene"]="matrika"; json.dump(z, open(sys.argv[2], "w"), ensure_ascii=False)' \
  "$DATA/zaznamy.json" "$JIST/zaznamy.json"
spust 1 "jistota_udaju: neplatná třída pramene" "$PY" "$TADY/jistota_udaju.py" --data "$JIST"
obsahuje "trida_pramene má být" "jistota_udaju – třída pramene"
ok "jistota_udaju: neplatná hodnota trida_pramene se odmítne (rc 1)"
"$PY" -c 'import json,sys; z=json.load(open(sys.argv[1])); z[1]["druh"]="I"; json.dump(z, open(sys.argv[2], "w"), ensure_ascii=False)' \
  "$DATA/zaznamy.json" "$JIST/zaznamy.json"
spust 1 "jistota_udaju: křest a rejstřík bez třídy" "$PY" "$TADY/jistota_udaju.py" --data "$JIST"
obsahuje "jeden zápis v matrice nebo gruntovní knize je přečteno" "jistota_udaju – rejstřík bez třídy"
ok "jistota_udaju: rejstřík (druh I) bez pole trida_pramene se nepočítá, křest a rejstřík na doloženo nestačí (rc 1)"
"$PY" -c 'import json,sys; z=json.load(open(sys.argv[1])); z[1]["opis_z"]="neexistuje_1800"; json.dump(z, open(sys.argv[2], "w"), ensure_ascii=False)' \
  "$DATA/zaznamy.json" "$JIST/zaznamy.json"
spust 1 "jistota_udaju: opis_z s neznámým klíčem" "$PY" "$TADY/jistota_udaju.py" --data "$JIST"
obsahuje "opis_z má nést klíč originálu" "jistota_udaju – opis_z s neznámým klíčem"
ok "jistota_udaju: opis_z s klíčem, který v datech není, se odmítne (rc 1)"

# --- 5. podklad pro stavy jistoty
spust 0 "podklad_jistot pro osobu 1" "$PY" "$TADY/podklad_jistot.py" --data "$DATA" 1
obsahuje "# č. 1 Jan Novák" "podklad_jistot"
obsahuje "\[Haus\] 112" "podklad_jistot – přepis"
obsahuje "čten 2× (i naslepo)" "podklad_jistot – ověření"
spust 0 "podklad_jistot --zbyva" "$PY" "$TADY/podklad_jistot.py" --data "$DATA" --zbyva
obsahuje "zbývá 2 ze 3 osob: 2 3" "podklad_jistot --zbyva"
ok "podklad_jistot: podklad s přepisem a seznam osob bez stavů jistoty"

# --- 6. anonymizovaná dávka pro čtení naslepo
printf 'A' > "$TMP/projekt/vyrezy/holice_krest_jan_novak_1810.jpg"
printf 'H' > "$TMP/projekt/vyrezy/holice_krest_jan_novak_1810_zahlavi.jpg"
printf 'B' > "$TMP/projekt/vyrezy/holice_snatek_jan_novak_1835.jpg"
CTENAR="$TMP/mimo_repo/ctenar"
spust 0 "slepa_davka" "$PY" "$TADY/slepa_davka.py" "$CTENAR" "$TMP/klic.json" \
  "$TMP/projekt/vyrezy/holice_krest_jan_novak_1810.jpg" "$TMP/projekt/vyrezy/holice_snatek_jan_novak_1835.jpg"
SOUBORY="$(ls "$CTENAR" | LC_ALL=C sort | tr '\n' ' ')"
[ "$SOUBORY" = "z_01.jpg z_01_zahlavi.jpg z_02.jpg " ] || fail "slepa_davka: čekány z_01.jpg z_01_zahlavi.jpg z_02.jpg, je $SOUBORY"
ls "$CTENAR" | grep -qi novak && fail "slepa_davka: jméno osoby v názvu souboru čtenáře"
grep -q "holice_krest_jan_novak_1810.jpg" "$TMP/klic.json" || fail "slepa_davka: klíč neobsahuje původní soubor"
spust 1 "slepa_davka do neprázdné složky" "$PY" "$TADY/slepa_davka.py" "$CTENAR" "$TMP/klic2.json" \
  "$TMP/projekt/vyrezy/holice_krest_jan_novak_1810.jpg"
obsahuje "nová nebo prázdná" "slepa_davka – nepřepisuje"
ok "slepa_davka: výřezy pod čísly, záhlaví přibrané, klíč mimo, neprázdnou složku nepřepíše"

# --- 7. čtení GPT přes Codex: atrapa codex na PATH, relativní cesty
mkdir -p "$TMP/bin" "$TMP/gpt"
cat > "$TMP/bin/codex" <<'EOF'
#!/usr/bin/env bash
out=""; obrazky=""
while [ $# -gt 0 ]; do
  case "$1" in
    -o) out="$2"; shift 2 ;;
    -i) obrazky="$obrazky $(basename "$2")"; shift 2 ;;
    *) shift ;;
  esac
done
cat > /dev/null
echo "ATRAPA čtení:$obrazky" > "$out"
EOF
chmod +x "$TMP/bin/codex"
printf 'z_01\tz_01.jpg\tz_01_zahlavi.jpg\nz_02\tz_02.jpg\nz_03\tneni.jpg\n' > "$TMP/gpt/davka.tsv"
( cd "$TMP" && PATH="$TMP/bin:$PATH" bash "$TADY/cti-vyrez-gpt.sh" gpt mimo_repo/ctenar ) > "$TMP/vystup" 2>&1 || fail "cti-vyrez-gpt.sh skončil chybou"
grep -q "ATRAPA čtení: z_01.jpg z_01_zahlavi.jpg" "$TMP/gpt/out-z_01.txt" 2>/dev/null || fail "cti-vyrez-gpt.sh: out-z_01.txt nemá oba obrázky"
[ -s "$TMP/gpt/out-z_02.txt" ] || fail "cti-vyrez-gpt.sh: chybí out-z_02.txt"
grep -q "PRESKOCENO z_03" "$TMP/gpt/prubeh.log" || fail "cti-vyrez-gpt.sh: chybějící výřez nezapsán do prubeh.log"
( cd "$TMP" && PATH="$TMP/bin:$PATH" bash "$TADY/cti-vyrez-gpt.sh" gpt mimo_repo/ctenar ) > "$TMP/vystup" 2>&1 || fail "cti-vyrez-gpt.sh – druhý běh"
grep -q "SKIP z_01 (hotovo)" "$TMP/gpt/prubeh.log" || fail "cti-vyrez-gpt.sh: hotovou položku nepřeskočil"
ok "cti-vyrez-gpt.sh: dávka s relativními cestami, chybějící soubor zapsán, hotové přeskočí (atrapa Codexu)"

# --- 8. syntaxe skriptu pro macOS schránku (spustit ho bez schránky nejde)
bash -n "$TADY/cti-vyrez-gpt.sh" || fail "cti-vyrez-gpt.sh: chyba syntaxe"
if command -v zsh >/dev/null 2>&1; then
  zsh -n "$TADY/schranka_png.sh" || fail "schranka_png.sh: chyba syntaxe"
  ok "schranka_png.sh: syntaxe v pořádku (spuštění potřebuje schránku macOS, netestuje se)"
else
  echo "PŘESKOČENO schranka_png.sh – zsh není nainstalovaný (skript je jen pro macOS)"
fi

# --- 9. cesty ve zpětných uvozovkách v .md skillu vedou na soubory ve složce skillu (kromě kopií ve znalosti/)
cat > "$TMP/cesty.py" <<'EOF'
import re
import sys
from pathlib import Path

skill = Path(sys.argv[1])
PREDPONY = ("reference/", "scripts/", "sazba/", "priklad/", "tests/", "znalosti/")
# návody pluginu rodokmen (sarsonj) a citace cizího skillu – ve složce tohoto skillu nejsou
PLUGIN = {f"reference/{n}.md" for n in ("metodika", "portaly", "matriky", "data", "web", "instalace", "pribehy", "soukromi")}
VYJIMKY = {("reference/doplnkove-kolo.md", "reference/prameny.md"), ("reference/doplnkove-kolo.md", "reference/podminky.md")}
chybi = []
for soubor in sorted(skill.rglob("*.md")):
    rel = soubor.relative_to(skill)
    if rel.parts[0] == "znalosti":
        continue
    for cislo, radek in enumerate(soubor.read_text(encoding="utf-8").splitlines(), 1):
        for obsah in re.findall(r"`([^`]+)`", radek):
            cesta = obsah.split()[0].split("#", 1)[0].rstrip(".,;:)") if obsah.split() else ""
            if not cesta.startswith(PREDPONY) or any(z in cesta for z in "*<>"):
                continue
            if cesta in PLUGIN or (rel.as_posix(), cesta) in VYJIMKY:
                continue
            if not (skill / cesta).exists():
                chybi.append(f"{rel}:{cislo}: {cesta} – ve složce skillu není")
for radek in chybi:
    print(radek)
sys.exit(1 if chybi else 0)
EOF
spust 0 "cesty v .md skillu" "$PY" -I "$TMP/cesty.py" "$TADY/.."
ok "cesty reference/, scripts/, znalosti/ … v .md skillu vedou na soubory ve složce skillu"

echo "SELFTEST PROŠEL ($PROSLO kontrol)"

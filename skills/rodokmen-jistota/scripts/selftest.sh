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
neobsahuje() { ! grep -q -- "$1" "$TMP/vystup" || fail "$2: ve výstupu nemá být „$1“"; }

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

# vadné datové soubory: hláška, co je špatně, a rc 2 místo výpisu chyby Pythonu
VADNE="$TMP/vadne/data"; mkdir -p "$VADNE"
vadna_data() {  # <popis> <text hlášky> – osoby.py a zaznamy.json jsou už ve složce
  spust 2 "kontrola_stromu: $1" "$PY" "$TADY/kontrola_stromu.py" --data "$VADNE"
  obsahuje "$2" "kontrola_stromu: $1"
  neobsahuje "Traceback" "kontrola_stromu: $1"
}
cp "$DATA/zaznamy.json" "$VADNE/"
: > "$VADNE/osoby.py"
vadna_data "prázdný osoby.py" "je prázdný nebo v něm chybí slovník osob"
spust 2 "vztah: prázdný osoby.py" "$PY" "$TADY/vztah.py" --data "$VADNE" 3
obsahuje "je prázdný nebo v něm chybí slovník osob" "vztah: prázdný osoby.py"
printf 'P = {\n 1: dict(n="Jan Novák"),\n 2: dict(n="Josef Novák"\n}\n' > "$VADNE/osoby.py"
vadna_data "překlep v osoby.py" "osoby.py, řádek [0-9]*: soubor nejde přečíst jako data"
spust 2 "vztah: překlep v osoby.py" "$PY" "$TADY/vztah.py" --data "$VADNE" 3
neobsahuje "Traceback" "vztah: překlep v osoby.py"
spust 1 "over_osoby: překlep v osoby.py" "$PY" "$TADY/over_osoby.py" --data "$VADNE"
neobsahuje "Traceback" "over_osoby: překlep v osoby.py"
printf 'P = {1: "Jan Novák"}\n' > "$VADNE/osoby.py"
vadna_data "osoba bez dict" "položka 1 slovníku P nemá tvar"
cp "$DATA/osoby.py" "$VADNE/"
: > "$VADNE/zaznamy.json"
vadna_data "prázdný zaznamy.json" "zaznamy.json, řádek 1: není platný JSON"
echo '[{"druh": "N"}]' > "$VADNE/zaznamy.json"
vadna_data "zápis bez klíče" "1. zápis v pořadí nemá pole klic"
rm "$VADNE/zaznamy.json"
vadna_data "chybějící zaznamy.json" "zaznamy.json neexistuje"
for soubor in osoby.py zaznamy.json; do { printf '\357\273\277'; cat "$DATA/$soubor"; } > "$VADNE/$soubor"; done
spust 0 "kontrola_stromu: soubory se značkou BOM" "$PY" "$TADY/kontrola_stromu.py" --data "$VADNE"
obsahuje "Osob 3, zápisů 3." "kontrola_stromu: soubory se značkou BOM"
spust 0 "vztah: osoby.py se značkou BOM" "$PY" "$TADY/vztah.py" --data "$VADNE" 3
ok "prázdný, chybějící nebo překlepnutý osoby.py a zaznamy.json: hláška s řádkem (rc 2); soubor s BOM se přečte"

# strom <složka> – data projektu jen s osobami ze standardního vstupu
strom() { mkdir -p "$1"; cat > "$1/osoby.py"; echo '[]' > "$1/zaznamy.json"; }
strom "$TMP/pridomek" <<'EOF'
P = {
 1: dict(n="Jan Novák", sex="M", y="* 1890"), 2: dict(n="Josef Novák", sex="M", y="* 1860"),
 4: dict(n="Jan Novák ml.", sex="M", y="* 1830"), 8: dict(n="Jan Novák starší", sex="M", y="* 1800"),
 16: dict(n="Karel Dvořák st.", sex="M", y="* 1770"),
}
EOF
spust 0 "kontrola_stromu s přídomky" "$PY" "$TADY/kontrola_stromu.py" --data "$TMP/pridomek"
neobsahuje "č. 4 Jan Novák ml.: příjmení se liší" "kontrola_stromu – přídomek vzat jako příjmení"
obsahuje "č. 8 Jan Novák starší: příjmení se liší od otce č. 16 Karel Dvořák st." "kontrola_stromu – jiné příjmení otce"
ok "kontrola_stromu: „ml.“ a „starší“ za jménem není příjmení, skutečně jiné příjmení otce hlásí dál"

strom "$TMP/snatky" <<'EOF'
P = {
 1: dict(n="Jan Novák", sex="M", y="* 1840"),
 2: dict(n="Josef Novák", sex="M", y="* 1805", f=["× 1859 Lhota, Dorota Tichá", "× 1838 Lhota s Barborou Malou"]),
 3: dict(n="Barbora Malá", sex="F", y="* 1812"),
 4: dict(n="Václav Novák", sex="M", y="* 1770", f=["× 1795 Lhota, Dorota Tichá", "× 1808 Lhota"]),
 5: dict(n="Anna Veselá", sex="F", y="* 1780", f=["× 1808 Lhota, Václav Novák"]),
}
EOF
spust 0 "kontrola_stromu s víc sňatky" "$PY" "$TADY/kontrola_stromu.py" --data "$TMP/snatky"
neobsahuje "před sňatkem rodičů 1859" "kontrola_stromu – sňatek otce s jinou partnerkou vzat jako sňatek rodičů"
obsahuje "č. 2 Josef Novák \\* 1805 před sňatkem rodičů 1808" "kontrola_stromu – dítě před společným sňatkem"
ok "kontrola_stromu: sňatek otce s jinou partnerkou není sňatek rodičů, dítě před společným sňatkem hlásí"

strom "$TMP/leta" <<'EOF'
P = {
 1: dict(n="Jan Novák", sex="M", y="* 1850"), 2: dict(n="Karel Novák", sex="M", y="1820-1840", f=["× 1839 Lhota, Dorota Tichá"]),
 3: dict(n="Barbora Malá", sex="F", y="1825 - asi 1899", f=["× 1855 Lhota s Karlem Novákem"]),
}
EOF
spust 1 "kontrola_stromu: léta se spojovníkem" "$PY" "$TADY/kontrola_stromu.py" --data "$TMP/leta"
obsahuje "otec č. 2 Karel Novák † 1840 před narozením" "kontrola_stromu: léta se spojovníkem"
obsahuje "před sňatkem rodičů 1855" "kontrola_stromu: partner v pádě bez „e“ (Karel – Karlem)"
strom "$TMP/rozpeti" <<'EOF'
P = {1: dict(n="Jan Novák", sex="M", y="* 1840"), 2: dict(n="Petr Novák", sex="M", y="* 1810-1812")}
EOF
spust 0 "kontrola_stromu: „* 1810-1812“ je rozpětí narození" "$PY" "$TADY/kontrola_stromu.py" --data "$TMP/rozpeti"
ok "kontrola_stromu: léta „1820-1840“ se čtou jako „1820–1840“ a „s Karlem“ jmenuje Karla"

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

# --- 9. kontrola hotového souboru GEDCOM: čistý soubor, vadné soubory, upozornění, seznamy uživatele
G="$TMP/gedcom"; mkdir -p "$G"
# ged <soubor> – obalí záznamy ze standardního vstupu hlavičkou a koncem souboru
ged() { { printf '0 HEAD\n1 CHAR UTF-8\n'; cat; printf '0 TRLR\n'; } > "$1"; }
KG="$TADY/kontrola_gedcom.py"
ged "$G/cisty.ged" <<'EOF'
0 @I1@ INDI
1 NAME Jan /Novák/
1 SEX M
1 BIRT
2 DATE 14 FEB 1810
2 PLAC Lhota, okres Pardubice, Česko
1 DEAT
2 DATE ABT 1870 (zapsáno 12 dní po smrti)
1 BURI
2 DATE 1870
1 FAMS @F1@
1 NOTE Kovář (1835–), křest v knize fol. 12 a
2 CONT Pohřben 14. Května 1870.
2 CONT Děti:
2 CONT - Josef,
2 CONT - Anna (* 1838; † 1840).
2 CONT Dlouhý řádek, který zalomil program, protože se nevešel na šířku, přešel k
2 CONT Barboře Malé; viz https://example.org/kniha_(1835)?strana=5
0 @I2@ INDI
1 NAME Barbora /Malá/
1 SEX F
1 BIRT
2 DATE 29 FEB 1812
1 FAMS @F1@
0 @I3@ INDI
1 NAME Josef /Novák/
1 SEX M
1 BIRT
2 DATE 3 MAR 1836
1 FAMC @F1@
0 @F1@ FAM
1 HUSB @I1@
1 WIFE @I2@
1 CHIL @I3@
1 MARR
2 DATE 3 MAY 1835
EOF
spust 0 "kontrola_gedcom na čistém souboru" "$PY" "$KG" "$G/cisty.ged"
obsahuje "0 nálezů, 0 krytých výjimkou, 0 upozornění" "kontrola_gedcom – čistý soubor"
obsahuje "zakázaná slova: kontrola neproběhla" "kontrola_gedcom – bez seznamu slov"
obsahuje "Osob 3, rodin 1." "kontrola_gedcom – počet osob a rodin"
ok "kontrola_gedcom: čistý soubor projde bez nálezu i upozornění a výpis řekne, že kontrola slov neběžela"

ged "$G/vazby.ged" <<'EOF'
0 @I1@ INDI
1 NAME Barbora /Malá/
1 SEX F
1 BIRT
2 DATE 1812
1 DEAT
2 DATE 5 JAN 1840
0 @I2@ INDI
1 NAME Josef /Novák/
1 BIRT
2 DATE 3 MAR 1842
1 FAMC @F1@
0 @F1@ FAM
1 WIFE @I1@
1 CHIL @I2@
EOF
spust 1 "kontrola_gedcom: dítě po úmrtí matky" "$PY" "$KG" "$G/vazby.ged"
obsahuje "NÁLEZ dítě narozené po úmrtí rodiče (matka): Josef Novák" "kontrola_gedcom – dítě po úmrtí matky"
ok "kontrola_gedcom: dítě narozené po úmrtí matky soubor zastaví (rc 1)"

: > "$G/prazdny.ged"; printf '0 HEAD\n0 TRLR\n' > "$G/bezosob.ged"; echo 'Tohle není strom.' > "$G/text.ged"
for soubor in prazdny bezosob text; do
  spust 1 "kontrola_gedcom: $soubor.ged bez osob" "$PY" "$KG" "$G/$soubor.ged"
  obsahuje "není žádná osoba" "kontrola_gedcom: $soubor.ged"
  obsahuje "Osob 0, rodin 0." "kontrola_gedcom: $soubor.ged"
done
ok "kontrola_gedcom: prázdný soubor, soubor bez osob a soubor, který není GEDCOM, neprojdou (rc 1)"
sed -e 's/^\([12]\) /   \1 /' -e 's/$/  /' "$G/vazby.ged" > "$G/odsazeny.ged"
grep -v "1 CHIL" "$G/vazby.ged" > "$G/jen_famc.ged"
sed 's/1 BIRT/1 BAPM/' "$G/vazby.ged" > "$G/bapm.ged"
sed 's/3 MAR 1842/3 Mar 1840/; s/JAN/Jan/' "$G/vazby.ged" > "$G/mesice.ged"  # rozhoduje den a měsíc, ne rok
for soubor in odsazeny jen_famc bapm mesice; do
  spust 1 "kontrola_gedcom: $soubor.ged" "$PY" "$KG" "$G/$soubor.ged"
  obsahuje "Osob 2, rodin 1." "kontrola_gedcom: $soubor.ged"
  obsahuje "NÁLEZ dítě narozené po úmrtí rodiče (matka): Josef Novák (\* 3 M" "kontrola_gedcom: $soubor.ged"
done
ok "kontrola_gedcom: odsazené řádky, měsíc malými písmeny, dítě jen ve vazbě FAMC a křest BAPM kontrolu neobejdou"

ged "$G/data.ged" <<'EOF'
0 @I1@ INDI
1 NAME Jan /Novák/
1 BIRT
2 DATE 29 FEB 1823
1 DEAT
2 DATE 10 APR 1870
1 BURI
2 DATE 7 APR 1870
1 OCCU kovář
2 DATE 1875
0 @I2@ INDI
1 NAME Anna /Malá/
1 BIRT
2 DATE 185
0 @I3@ INDI
1 NAME Josef /Malý/
1 BIRT
2 DATE 12.3.1850
0 @I4@ INDI
1 NAME Karel /Malý/
1 BIRT
2 DATE 5. května 1860
EOF
spust 1 "kontrola_gedcom: vadná data" "$PY" "$KG" "$G/data.ged"
obsahuje "NÁLEZ neplatné datum: Jan Novák (\* 29 FEB 1823)" "kontrola_gedcom – 29. únor nepřestupného roku"
obsahuje "NÁLEZ pohřeb před úmrtím: Jan Novák" "kontrola_gedcom – pohřeb před úmrtím"
obsahuje "NÁLEZ povolání nebo bydliště po úmrtí: Jan Novák" "kontrola_gedcom – povolání po úmrtí"
obsahuje "NÁLEZ chybný letopočet: Anna Malá" "kontrola_gedcom – letopočet"
obsahuje "NÁLEZ neplatné datum: Josef Malý.*BIRT 12.3.1850" "kontrola_gedcom – tvar data"
obsahuje "NÁLEZ neplatné datum: Karel Malý.*BIRT 5. května 1860" "kontrola_gedcom – měsíc česky není chybný letopočet"
ok "kontrola_gedcom: pohřeb před úmrtím, povolání po úmrtí, překlep v letopočtu a neplatné datum (rc 1)"

ged "$G/upozorneni.ged" <<'EOF'
0 @I1@ INDI
1 NAME Jan st. /Novák/
1 SEX M
1 BIRT
2 DATE 1 JAN 1780
2 PLAC Lhota Dorota, okres Pardubice
1 FAMS @F1@
1 FAMS @F2@
0 @I2@ INDI
1 NAME Dorota /Malá/
1 SEX F
1 BIRT
2 DATE 1 JAN 1795
1 DEAT
2 DATE 1850
1 FAMS @F1@
0 @I3@ INDI
1 NAME Josef /Novák/
1 SEX M
1 BIRT
2 DATE 1 FEB 1811
1 DEAT
2 DATE BEF 1 MAR 1815
1 FAMC @F1@
0 @I4@ INDI
1 NAME Pavel /Novák/
1 SEX M
1 BIRT
2 DATE 1 MAR 1815
1 FAMC @F1@
0 @I5@ INDI
1 NAME Pavel /Nováková/
1 SEX M
1 BIRT
2 DATE 1 MAY 1840
1 NOTE <p>Kovář ve Lhotě.</p>
1 FAMC @F1@
0 @I6@ INDI
1 NAME Pavel /Nováke/
1 BIRT
2 DATE 2 MAY 1870
0 @I7@ INDI
1 NAME Pavel /Nováke/
1 BIRT
2 DATE 2 MAY 1870
0 @I8@ INDI
1 NAME Rozálie /Tichá/
1 BIRT
2 DATE 1 JAN 1814
0 @F1@ FAM
1 HUSB @I1@
1 WIFE @I2@
1 CHIL @I3@
1 CHIL @I4@
1 CHIL @I5@
1 MARR
2 DATE 3 MAY 1811
0 @F2@ FAM
1 HUSB @I1@
1 WIFE @I8@
1 MARR
2 DATE 3 MAY 1831
EOF
spust 0 "kontrola_gedcom: samá upozornění" "$PY" "$KG" "$G/upozorneni.ged"
for druh in "sňatek pod 18 let: Dorota Malá" "stejnojmenní sourozenci, starší bez úmrtí: Pavel Novák" \
  "sňatek za života předchozího partnera: Jan st. Novák" "dítě narozené před sňatkem rodičů: Josef Novák" \
  "stejná osoba dvakrát: Pavel Nováke" "křestní jméno v místě: Jan st. Novák" "pohlaví nesedí s příjmením: Pavel Nováková" \
  "přídomek v křestním jménu: Jan st. Novák" "nejednotný pravopis příjmení: Pavel Nováke" "otec 55 a víc let" "matka 45 a víc let" \
  "sňatek v 50 letech nebo později: Jan st. Novák" "manželé od sebe 25 a víc let: Jan st. Novák" "děti jedné matky v rozpětí nad 25 let" \
  "úmrtí jen z opakovaného jména: Josef Novák" "značka HTML v textu: Pavel Nováková"; do
  obsahuje "UPOZORNĚNÍ $druh" "kontrola_gedcom – upozornění „${druh}“"
done
obsahuje " 0 nálezů" "kontrola_gedcom – upozornění nejsou nálezy"
ok "kontrola_gedcom: šestnáct druhů upozornění se vypíše a nahrání nebrání (rc 0)"

ged "$G/zbytky.ged" <<'EOF'
0 @I1@ INDI
1 NAME Marie Beranová /ml./
1 NOTE Kmotr Josef ( ) ze Lhoty.
2 CONT Oba křty jsou z téže knihy (3950 a 3954).
2 CONT Povolání None, dům [[Lhota 5.
2 CONT Zemřel 14. Pohřben byl ve Lhotě.
2 CONT Křest nalezen (kniha narozených.
2 CONT Otec sloužil u
2 CONT Panství prodáno.
EOF
spust 1 "kontrola_gedcom: přídomek a zbytky po čištění" "$PY" "$KG" "$G/zbytky.ged"
for druh in "přídomek místo příjmení: Marie Beranová ml." "zbytek po čištění textu:.*prázdná závorka" "zbytek po čištění textu:.*(3950 a 3954)" \
  "zbytek po čištění textu:.*zbylá značka: .*None" "zbytek po čištění textu:.*zbylá značka: .*\[\[Lhota" "zbytek po čištění textu:.*den bez měsíce" \
  "zbytek po čištění textu:.*neuzavřená závorka" "zbytek po čištění textu:.*věta končí uprostřed: Otec sloužil u"; do
  obsahuje "NÁLEZ $druh" "kontrola_gedcom – „${druh}“"
done
ok "kontrola_gedcom: přídomek místo příjmení, prázdná a neuzavřená závorka, osiřelá čísla, useknutá věta a zbylé značky (rc 1)"

ged "$G/slova.ged" <<'EOF'
0 @I1@ INDI
1 NAME Jan /Novák/
1 NOTE Podle zápisu v pracov
2 CONC ním deníku kovář.
1 NOTE @N1@
0 @N1@ NOTE Kopie karty K17.
EOF
printf '# co nesmí ven\n(?i)pracovním deník\n\nkarty K\\d+\n' > "$G/slova.txt"
printf 'řádek deníku\n# Novák\n' > "$G/jina.txt"
spust 0 "kontrola_gedcom: soubor bez seznamu slov" "$PY" "$KG" "$G/slova.ged"
spust 0 "kontrola_gedcom: seznam slov bez shody" "$PY" "$KG" "$G/slova.ged" --zakazana-slova "$G/jina.txt"
obsahuje "zakázaná slova: 1 výrazů" "kontrola_gedcom – seznam slov bez shody"
spust 1 "kontrola_gedcom: zakázaná slova" "$PY" "$KG" "$G/slova.ged" --zakazana-slova "$G/slova.txt"
obsahuje "NÁLEZ zakázané slovo v souboru: Jan Novák .*pracovním deníku" "kontrola_gedcom – slovo rozdělené na dva řádky"
obsahuje "NÁLEZ zakázané slovo v souboru: Jan Novák .*karty K17" "kontrola_gedcom – slovo ve sdílené poznámce"
printf '\357\273\277karty K17\n' > "$G/bom.txt"
spust 1 "kontrola_gedcom: seznam slov se značkou BOM na začátku" "$PY" "$KG" "$G/slova.ged" --zakazana-slova "$G/bom.txt"
ok "kontrola_gedcom: --zakazana-slova najde slovo na zlomu řádku i ve sdílené poznámce, řádek s # nehledá"
printf 'karta\nkarty (K\n' > "$G/vadna.txt"
spust 1 "kontrola_gedcom: vadný výraz v seznamu slov" "$PY" "$KG" "$G/slova.ged" --zakazana-slova "$G/vadna.txt"
obsahuje "řádek 2: „karty (K“ není platný regulární výraz" "kontrola_gedcom – vadný výraz"
spust 1 "kontrola_gedcom: seznam slov neexistuje" "$PY" "$KG" "$G/slova.ged" --zakazana-slova "$G/neni.txt"
obsahuje "neni.txt neexistuje" "kontrola_gedcom – chybějící seznam slov"
ok "kontrola_gedcom: vadný výraz i chybějící seznam slov skončí hláškou s řádkem nebo cestou (rc 1)"

VYJIMKA='"druh": "dítě narozené po úmrtí rodiče (matka)", "osoba": "Josef Novák (* 3 MAR 1842)", "duvod": "zápis úmrtí patří jmenovkyni"'
printf '[{%s}]' "$VYJIMKA" > "$G/vyjimky.json"
spust 0 "kontrola_gedcom: jmenovitá výjimka" "$PY" "$KG" "$G/vazby.ged" --vyjimky "$G/vyjimky.json"
obsahuje "0 nálezů, 1 krytých výjimkou" "kontrola_gedcom – výjimka"
spust 1 "kontrola_gedcom: výjimka bez nálezu" "$PY" "$KG" "$G/cisty.ged" --vyjimky "$G/vyjimky.json"
obsahuje "už nemá nález" "kontrola_gedcom – výjimka bez nálezu"
printf '[{"druh": "zakázané slovo v souboru", "osoba": "Jan Novák (* ?)", "duvod": "název knihy"}]' > "$G/bez_textu.json"
spust 1 "kontrola_gedcom: výjimka na slovo bez pole text" "$PY" "$KG" "$G/slova.ged" --zakazana-slova "$G/slova.txt" --vyjimky "$G/bez_textu.json"
obsahuje "musí mít i pole text" "kontrola_gedcom – výjimka na slovo bez pole text"
ok "kontrola_gedcom: jmenovitá výjimka platí, výjimka bez nálezu nebo bez textu slova je chyba (rc 1)"

ged "$G/jmenovci.ged" <<'EOF'
0 @I1@ INDI
1 NAME Jan /Novák/
1 BIRT
2 DATE 1801
1 DEAT
2 DATE ABT 1890
0 @I2@ INDI
1 NAME Jan /Novák/
1 BIRT
2 DATE 1801
1 DEAT
2 DATE 1910
0 @I3@ INDI
1 NAME Jan /Novák/
1 BIRT
2 DATE 1801
1 DEAT
2 DATE 1912
EOF
JMENOVCI='"druh": "věk přes 105 let", "osoba": "Jan Novák (* 1801)", "duvod": "věk je v zápisu úmrtí"'
printf '[{%s}]' "$JMENOVCI" > "$G/siroka.json"
spust 0 "kontrola_gedcom: výjimka kryje víc osob" "$PY" "$KG" "$G/jmenovci.ged" --vyjimky "$G/siroka.json"
obsahuje "VÝJIMKA věk přes 105 let: Jan Novák (\* 1801) – † 1910" "kontrola_gedcom: výjimka kryje víc osob"
obsahuje "VÝJIMKA věk přes 105 let: Jan Novák (\* 1801) – † 1912" "kontrola_gedcom: výjimka kryje víc osob"
obsahuje "POZOR: „Jan Novák (\* 1801)“ je v souboru 3× (@I1@, @I2@, @I3@)" "kontrola_gedcom: výjimka kryje víc osob"
printf '[{%s, "text": "† 1912"}]' "$JMENOVCI" > "$G/uzka.json"
spust 1 "kontrola_gedcom: výjimka zúžená polem text" "$PY" "$KG" "$G/jmenovci.ged" --vyjimky "$G/uzka.json"
obsahuje "NÁLEZ věk přes 105 let: Jan Novák (\* 1801) – † 1910" "kontrola_gedcom: výjimka zúžená polem text"
neobsahuje "výjimka kryje všechny" "kontrola_gedcom: výjimka zúžená polem text"
ok "kontrola_gedcom: výjimka vypíše všechno, co kryje, upozorní na jmenovce a pole text ji zúží na jednoho"

OVERENE='"druh": "sňatek pod 18 let", "osoba": "Dorota Malá (* 1 JAN 1795)", "duvod": "svolení otce je v zápisu"'
printf '[{%s, "podrobnost": "sňatek 3 MAY 1811"}]' "$OVERENE" > "$G/overena.json"
spust 0 "kontrola_gedcom: ověřené upozornění" "$PY" "$KG" "$G/upozorneni.ged" --overena "$G/overena.json"
neobsahuje "UPOZORNĚNÍ sňatek pod 18 let: Dorota Malá" "kontrola_gedcom – ověřené upozornění se vypsalo"
obsahuje ", 1 ověřených" "kontrola_gedcom – počet ověřených"
printf '[{%s, "podrobnost": "sňatek 3 MAY 1812"}]' "$OVERENE" > "$G/overena.json"
spust 1 "kontrola_gedcom: ověřený řádek po změně údaje" "$PY" "$KG" "$G/upozorneni.ged" --overena "$G/overena.json"
obsahuje "ověřené upozornění už kontrola nehlásí" "kontrola_gedcom – zastaralé ověření"
ok "kontrola_gedcom: --overena upozornění schová, po změně údaje se ozve (rc 1)"

# --- 10. příbuzenský vztah z čísla předka a kontrola příbuzenských slov v textu
VZ="$TADY/vztah.py"
spust 0 "vztah č. 31 bez dat" env -u RODOKMEN_DATA "$PY" "$VZ" 31
obsahuje "^č. 31 – praprababička (4. generace nad osobou č. 1)$" "vztah č. 31"
spust 0 "vztah č. 63 bez dat" env -u RODOKMEN_DATA "$PY" "$VZ" 63
obsahuje "– prapraprababička (5. generace" "vztah č. 63"
spust 0 "vztah č. 64 bez dat" env -u RODOKMEN_DATA "$PY" "$VZ" 64
obsahuje "– předek v 7. generaci" "vztah č. 64"
spust 2 "vztah: číslo 0" env -u RODOKMEN_DATA "$PY" "$VZ" 0
spust 2 "vztah: jméno bez dat" env -u RODOKMEN_DATA "$PY" "$VZ" Malá
obsahuje "potřebuje data projektu" "vztah – jméno bez dat"
ok "vztah: z čísla i bez dat projektu (č. 31, 63, 64), jméno bez dat a číslo 0 skončí hláškou (rc 2)"
spust 0 "vztah: číslo s daty" "$PY" "$VZ" --data "$DATA" 3
obsahuje "^č. 3 Barbora Malá – matka (1. generace nad osobou č. 1)$" "vztah – číslo s daty"
spust 0 "vztah: část jména" "$PY" "$VZ" --data "$DATA" novák
obsahuje "^č. 2 Václav Novák – otec" "vztah – část jména"
spust 1 "vztah: neznámé jméno" "$PY" "$VZ" --data "$DATA" Dvořák
ok "vztah: číslo a část jména s daty projektu, neznámé jméno rc 1"
printf 'Úvod.\nMarie Dvořáková (č. 31, prababička) šila.\nMoje babička Barbora Malá.\nJanova babička Barbora Malá.\n' > "$TMP/spatne.md"
printf 'Marie Dvořáková (č. 31, praprababička) a prababičky (č. 8–15).\nMoje matka Barbora Malá. Její prababička (č. 40), otec č. 82. Josef má babičku Barboru.\n' > "$TMP/spravne.md"
spust 1 "vztah --text: nesoulad" "$PY" "$VZ" --data "$DATA" --text "$TMP/spravne.md" "$TMP/spatne.md"
obsahuje "spatne.md:2: „prababička“ u č. 31: správně č. 31 – praprababička" "vztah --text – číslo"
obsahuje "spatne.md:3: „babička Barbora Malá“: správně č. 3 Barbora Malá – matka" "vztah --text – jméno"
obsahuje "2 nesouladů z 4 ověřených slov" "vztah --text – jen dva nesoulady"
spust 0 "vztah --text: správný text" "$PY" "$VZ" --data "$DATA" --text "$TMP/spravne.md"
ok "vztah --text: najde prababičku místo praprababičky i podle jména, vztahy k jiným lidem nehlásí"
# prosty <text> <čekaný rc> <popis> – zkontroluje jednu větu
prosty() { printf '%s\n' "$1" > "$TMP/veta.md"; spust "$2" "vztah --text: $3" "$PY" "$VZ" --data "$DATA" --text "$TMP/veta.md"; }
for veta in "Babička (č. 31) šila." "Marie Dvořáková (č. 31, babička) šila." "Babička Marie Dvořáková (č. 31) šila." "S babičkou Marií Dvořákovou (č. 31)." \
  "**Babička** Marie Dvořáková (č. 31)." "Prababička *Marie Dvořáková*, roz. Tichá (č. 31)." "Dědeček (č. 31) byl kovář."; do
  prosty "$veta" 1 "„${veta}“"
  obsahuje "správně č. 31 – praprababička" "vztah --text: „${veta}“"
done
ok "vztah --text: kontroluje i babičku a dědečka bez „pra-“, tučné písmo a „roz.“ mezi jménem a číslem"
for veta in "Babička Anny (č. 9) šila." "Prababička Anny Dvořákové (č. 9)." "Dědeček Karla Dvořáka (č. 30)." "Otec č. 62 byl kovář." "Její babička (č. 31)." \
  "Karel Dvořák (č. 62, otec Marie)."; do
  prosty "$veta" 0 "„${veta}“ je vztah k někomu jinému"
  obsahuje "0 nesouladů z 0 ověřených slov, souborů 1 – nebylo co ověřit" "vztah --text: „${veta}“"
done
prosty "Marie Dvořáková (č. 31) se narodila ve Lhotě. Otec (č. 62) byl kovář, babička Marie Tichá (č. 125) porodní bába." 0 "otec postavy příběhu"
obsahuje "projdi očima – .*veta.md: řádek 1$" "vztah --text: otec postavy příběhu"
ok "vztah --text: „babička Anny (č. 9)“ ani otec postavy příběhu není nesoulad, bez ověřitelného slova řekne „nebylo co ověřit“"
strom "$TMP/uhry" <<'EOF'
P = {1: dict(n="Jan Novák", sex="M"), 31: dict(n="Mária Rosztási", sex="F"), 28: dict(n="István Nagy", sex="M"), 9: dict(n="Anna Nagy", sex="F")}
EOF
printf 'Matka (č. 3) byla ze Lhoty.\nprababička Mária Rosztási (č. 31)\npraděd István Nagy (č. 28)\nprababička Anny Nagy (č. 9)\n' > "$TMP/uhry.md"
spust 1 "vztah --text: příjmení na -y a -i" "$PY" "$VZ" --data "$TMP/uhry" --text "$TMP/uhry.md"
obsahuje "2 nesouladů z 3 ověřených slov" "vztah --text: příjmení na -y a -i"
ok "vztah --text: předka s příjmením na -y nebo -i (Nagy, Rosztási) nepřeskočí"
spust 1 "vztah --text --osoba-1" "$PY" "$VZ" --data "$DATA" --osoba-1 Jan --text "$TMP/spatne.md"
obsahuje "spatne.md:4: „babička Barbora Malá“" "vztah --osoba-1 – Janova babička"
spust 1 "vztah --text --osoba-1 jiné osoby" "$PY" "$VZ" --data "$DATA" --osoba-1 Karel --text "$TMP/spatne.md"
neobsahuje "spatne.md:4:" "vztah --osoba-1 Karel – Janova babička není jeho"
ok "vztah --osoba-1: „Janova babička“ se kontroluje, jen když je osobou č. 1 Jan"

# --- 11. cesty ve zpětných uvozovkách v .md skillu vedou na soubory ve složce skillu (kromě kopií ve znalosti/)
cat > "$TMP/cesty.py" <<'EOF'
import re
import sys
from pathlib import Path

skill = Path(sys.argv[1])
PREDPONY = ("reference/", "scripts/", "sazba/", "priklad/", "tests/", "znalosti/")
# návody pluginu rodokmen (sarsonj) a citace cizího skillu – ve složce tohoto skillu nejsou
PLUGIN = {f"reference/{n}.md" for n in ("metodika", "portaly", "matriky", "data", "web", "instalace", "pribehy", "soukromi", "scitani")}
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

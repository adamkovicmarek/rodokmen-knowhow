#!/usr/bin/env bash
# Selftest skillu rodokmen-kniha: skripty sazby, převod ukázkového rukopisu, sazba ukázky s měřením PDF, testy sazby, znaky ukázky, písmo
# a odkazy v SKILL.md a README.md. Do složky skillu nic nezapisuje – sazba běží v kopii v dočasné složce.
# Použití: bash <SKILL_DIR>/scripts/selftest.sh       rc 0 = vše prošlo
set -euo pipefail
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
SAZBA="$SKILL/sazba"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
PY="${PYTHON:-python3}"
TYPST="${TYPST:-typst}"
export PYTHONPYCACHEPREFIX="$TMP/pycache"
export PYTHONDONTWRITEBYTECODE=1
PROSLO=0

ok()   { PROSLO=$((PROSLO + 1)); echo "OK   $1"; }
fail() { echo "CHYBA $1" >&2; if [ -s "$TMP/vystup" ]; then echo "--- výstup:" >&2; cat "$TMP/vystup" >&2; fi; exit 1; }
# spust <popis> <příkaz…> – výstup (stdout i stderr) jde do $TMP/vystup, nenulový kód = chyba
spust() {
  local popis="$1"; shift
  local rc=0
  "$@" > "$TMP/vystup" 2>&1 || rc=$?
  [ "$rc" -eq 0 ] || fail "$popis: návratový kód $rc"
}

command -v "$PY" > /dev/null 2>&1 || fail "chybí $PY – potřeba Python 3.9+"
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' || fail "potřeba Python 3.9+"
[ -d "$SAZBA" ] || fail "chybí složka sazba/ ve skillu ($SAZBA)"
[ -f "$SKILL/SKILL.md" ] || fail "chybí SKILL.md ve skillu ($SKILL)"

# --- 1. skripty sazby jdou přeložit (bajtkód jde do dočasné složky, ne do skillu)
spust "py_compile skriptů sazby" "$PY" -m py_compile "$SAZBA/md_na_typst.py" "$SAZBA/mereni.py" "$SAZBA/kontrola_znaku.py" \
  "$SAZBA/test_sazba.py"
ok "md_na_typst.py, mereni.py, kontrola_znaku.py a test_sazba.py: syntaxe v pořádku"

# --- 2. převod ukázkového rukopisu do dočasné složky
spust "převod ukazka.md" "$PY" "$SAZBA/md_na_typst.py" "$SAZBA/ukazka.md" "$TMP/kapitola.typ"
[ -s "$TMP/kapitola.typ" ] || fail "převod ukazka.md: výstup chybí nebo je prázdný"
ok "md_na_typst.py: ukázkový rukopis převeden na Typst"

# --- 3. sazba ukázky a měření hotového PDF v kopii složky sazba/
if command -v "$TYPST" > /dev/null 2>&1 && command -v pdftotext > /dev/null 2>&1 && command -v pdftocairo > /dev/null 2>&1; then
  cp -R "$SAZBA" "$TMP/sazba"
  spust "sazba ukázky (sestav.sh v kopii)" env TYPST="$TYPST" bash "$TMP/sazba/sestav.sh"
  grep -q "Nic nepřetéká" "$TMP/vystup" || fail "sazba ukázky: ve výstupu měření chybí „Nic nepřetéká“"
  ok "sazba ukázky: $(grep "Nic nepřetéká" "$TMP/vystup" | tail -n 1)"
else
  echo "PŘESKOČENO sazba – chybí typst, pdftotext nebo pdftocairo (návod: README, oddíl Požadavky)"
fi

# --- 3b. testy sazby: značky rukopisu → funkce šablony; s Typstem i řád prvků v PDF (sazba v dočasné složce testu)
spust "testy sazby (test_sazba.py)" "$PY" "$SAZBA/test_sazba.py"
ok "testy sazby: $(grep -E '^Ran [0-9]+ test' "$TMP/vystup"), $(tail -n 1 "$TMP/vystup")"

# --- 3c. znaky v ukázkovém rukopisu proti vzoru evidence znaků
spust "kontrola znaků ukázky (kontrola_znaku.py)" "$PY" "$SAZBA/kontrola_znaku.py" "$SAZBA/znaky-vzor.json" "$SAZBA/ukazka.md"
ok "kontrola znaků ukázky: $(tail -n 1 "$TMP/vystup")"

# --- 4. písmo hlavního textu
if command -v "$TYPST" > /dev/null 2>&1; then
  spust "typst fonts" "$TYPST" fonts
  grep -q "Libertinus Serif" "$TMP/vystup" \
    || fail "Typst nevidí náhradní písmo Libertinus Serif – Typst 0.15+ ho má vestavěné (nespouštějte ho s --ignore-embedded-fonts); jinak ho stáhněte z https://github.com/alerque/libertinus a nainstalujte do systému"
  if grep -qx "Iowan Old Style" "$TMP/vystup" && grep -qx "Hoefler Text" "$TMP/vystup" && grep -qx "Apple Symbols" "$TMP/vystup"; then
    ok "typst fonts: písma ukázky podoby (Iowan Old Style, Hoefler Text, Apple Symbols) i náhradní Libertinus Serif jsou k dispozici"
  else
    ok "typst fonts: Mac písma chybí, sazba poběží náhradním Libertinus Serif (k dispozici)"
  fi
fi

# --- 5. hlavička SKILL.md a relativní odkazy v SKILL.md a README.md
: > "$TMP/vystup"
grep -q "^name: rodokmen-kniha$" "$SKILL/SKILL.md" || fail "SKILL.md: v hlavičce chybí řádek „name: rodokmen-kniha“"
cat > "$TMP/odkazy.py" <<'EOF'
import re
import sys
from pathlib import Path

skill = Path(sys.argv[1])
chybi = []
for nazev in ("SKILL.md", "README.md"):
    soubor = skill / nazev
    if not soubor.is_file():
        chybi.append(f"{nazev}: soubor chybí")
        continue
    v_kodu = False
    for cislo, radek in enumerate(soubor.read_text(encoding="utf-8").splitlines(), 1):
        if radek.lstrip().startswith("```"):
            v_kodu = not v_kodu
            continue
        if v_kodu:
            continue
        radek = re.sub(r"`[^`]*`", "", radek)
        for cil in re.findall(r"\]\(([^)\s]+)\)", radek):
            if re.match(r"^[a-z][a-z0-9+.-]*:", cil) or cil.startswith("#"):
                continue
            cesta = cil.split("#", 1)[0]
            if not (soubor.parent / cesta).exists():
                chybi.append(f"{nazev}:{cislo}: odkaz na {cil} – soubor ve skillu není")
for radek in chybi:
    print(radek)
sys.exit(1 if chybi else 0)
EOF
spust "relativní odkazy v SKILL.md a README.md" "$PY" -I "$TMP/odkazy.py" "$SKILL"
ok "SKILL.md: name: rodokmen-kniha; relativní odkazy v SKILL.md a README.md vedou na soubory ve skillu"

# --- 6. cesty ve zpětných uvozovkách v .md skillu vedou na soubory ve složce skillu (kromě kopií ve znalosti/)
cat > "$TMP/cesty.py" <<'EOF'
import re
import sys
from pathlib import Path

skill = Path(sys.argv[1])
PREDPONY = ("reference/", "scripts/", "sazba/", "priklad/", "tests/", "znalosti/")
# návody pluginu rodokmen (sarsonj) – ve složce tohoto skillu nejsou
PLUGIN = {f"reference/{n}.md" for n in ("metodika", "portaly", "matriky", "data", "web", "instalace", "pribehy", "soukromi")}
chybi = []
for soubor in sorted(skill.rglob("*.md")):
    rel = soubor.relative_to(skill)
    if rel.parts[0] == "znalosti":
        continue
    for cislo, radek in enumerate(soubor.read_text(encoding="utf-8").splitlines(), 1):
        for obsah in re.findall(r"`([^`]+)`", radek):
            cesta = obsah.split()[0].split("#", 1)[0].rstrip(".,;:)") if obsah.split() else ""
            if not cesta.startswith(PREDPONY) or any(z in cesta for z in "*<>") or cesta in PLUGIN:
                continue
            if not (skill / cesta).exists():
                chybi.append(f"{rel}:{cislo}: {cesta} – ve složce skillu není")
for radek in chybi:
    print(radek)
sys.exit(1 if chybi else 0)
EOF
spust "cesty v .md skillu" "$PY" -I "$TMP/cesty.py" "$SKILL"
ok "cesty reference/, sazba/, znalosti/ … v .md skillu vedou na soubory ve složce skillu"

echo "SELFTEST PROŠEL ($PROSLO kontrol)"

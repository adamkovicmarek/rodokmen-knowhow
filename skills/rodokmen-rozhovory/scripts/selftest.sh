#!/usr/bin/env bash
# Selftest skillu rodokmen-rozhovory: pustí testy skillu (vymyšlená data, žádný skutečný zvuk ani modely).
# Do složky skillu nic nezapisuje: testy běží v kopii skillu v dočasné složce, bez mezipaměti pytestu.
# Použití: bash <SKILL_DIR>/scripts/selftest.sh       rc 0 = vše prošlo, rc 1 = test selhal, rc 2 = chybí předpoklad
# Jiný Python: PYTHON=<cesta k Pythonu 3.10+> bash <SKILL_DIR>/scripts/selftest.sh
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-python3}"
TENTO="$SKILL/scripts/selftest.sh"
export PYTHONDONTWRITEBYTECODE=1

chybi() { echo "CHYBA: $1" >&2; exit 2; }

# --- 1. Python 3.10 nebo novější
VERZE="$("$PY" -c 'import sys; print(sys.version.split()[0])' 2>/dev/null)"
[ -n "$VERZE" ] || chybi "„${PY}“ se nedá spustit jako Python. Kontrola potřebuje Python 3.10 nebo novější: PYTHON=<cesta k Pythonu 3.10+> bash $TENTO"
"$PY" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null \
  || chybi "Kontrola potřebuje Python 3.10 nebo novější, máš $VERZE: PYTHON=<cesta k novějšímu> bash $TENTO"

# --- 2. vnější programy, které testy volají
for PROG in ffmpeg ffprobe node; do
  if [ "$PROG" = node ]; then BALIK="node"; DOVETEK=""; else BALIK="ffmpeg"; DOVETEK="; balík ffmpeg obsahuje i ffprobe"; fi
  command -v "$PROG" > /dev/null 2>&1 || chybi "Testy potřebují program $PROG, v cestě (PATH) není. Nainstaluj balík $BALIK (na Macu: brew install $BALIK$DOVETEK) a pusť kontrolu znovu."
done

# --- 3. pytest a numpy
"$PY" -c 'import pytest, numpy' > /dev/null 2>&1 \
  || chybi "Kontrola potřebuje pytest a numpy: $PY -m pip install -r $SKILL/requirements-testy.txt (nebo PYTHON=<cesta k Pythonu s nimi>)"

# --- 4. testy skillu v kopii v dočasné složce (některé testy pouštějí skripty s vlastním prostředím a ty by jinak
#        zapsaly bajtkód do scripts/)
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cp -R "$SKILL" "$TMP/skill"
VYSTUP="$("$PY" -m pytest "$TMP/skill/tests" -q -p no:cacheprovider 2>&1)"
RC=$?
if [ "$RC" -ne 0 ]; then
  echo "$VYSTUP"
  echo "CHYBA: testy skillu neprošly (pytest skončil kódem $RC)." >&2
  exit 1
fi
POCET="$(echo "$VYSTUP" | sed -n 's/.* \([0-9][0-9]*\) passed.*/\1/p; s/^\([0-9][0-9]*\) passed.*/\1/p' | tail -n 1)"
[ -n "$POCET" ] || { echo "$VYSTUP"; echo "CHYBA: z výstupu pytestu nejde přečíst počet testů." >&2; exit 1; }
echo "SELFTEST PROŠEL ($POCET testů)"

#!/usr/bin/env bash
# Nezávislé čtení výřezů matrik modelem GPT přes Codex CLI (předplatné ChatGPT, žádné placené API).
# Použití: bash cti-vyrez-gpt.sh <složka-dávky> <složka-výřezů> [model]
#   <složka-dávky> musí obsahovat davka.tsv (id<TAB>soubor1[<TAB>soubor2[<TAB>soubor3]]); zadání se bere
#   z <složka-dávky>/prompt.txt, existuje-li, jinak z prompt-cteni-vyrezu.txt vedle tohoto skriptu.
#   Model: třetí argument, jinak proměnná RODOKMEN_GPT_MODEL, jinak gpt-6-astra (slug, který k 29. 10. 2026 šel
#   s předplatným ChatGPT a uměl obrázky; aktuální seznam ukazuje Codex CLI).
# Výstup: <složka-dávky>/out-<id>.txt, err-<id>.txt, prubeh.log. Hotové položky (neprázdný out) přeskakuje,
# takže jde pouštět opakovaně (i na pozadí).
set -u
DAVKA_ARG="${1:?Zadej složku dávky (s davka.tsv)}"
SRC_ARG="${2:?Zadej složku s výřezy}"
MODEL="${3:-${RODOKMEN_GPT_MODEL:-gpt-6-astra}}"
DAVKA="$(cd "$DAVKA_ARG" && pwd)" || { echo "CHYBA: složka dávky neexistuje: $DAVKA_ARG" >&2; exit 1; }
SRC="$(cd "$SRC_ARG" && pwd)" || { echo "CHYBA: složka výřezů neexistuje: $SRC_ARG" >&2; exit 1; }
[ -f "$DAVKA/davka.tsv" ] || { echo "CHYBA: v $DAVKA chybí davka.tsv" >&2; exit 1; }
command -v codex >/dev/null 2>&1 || { echo "CHYBA: příkaz codex (Codex CLI) není nainstalovaný nebo není na PATH" >&2; exit 1; }
TADY="$(cd "$(dirname "$0")" && pwd)"
PROMPT="$DAVKA/prompt.txt"; [ -f "$PROMPT" ] || PROMPT="$TADY/prompt-cteni-vyrezu.txt"
cd "$DAVKA" || exit 1
echo "START $(date) model=$MODEL" >> "$DAVKA/prubeh.log"
while IFS=$'\t' read -r id f1 f2 f3; do
  [ -z "$id" ] && continue
  if [ -s "$DAVKA/out-$id.txt" ]; then echo "SKIP $id (hotovo)" >> "$DAVKA/prubeh.log"; continue; fi
  args=()
  for f in "$f1" "$f2" "$f3"; do
    [ -z "$f" ] && continue
    if [ -f "$SRC/$f" ]; then args+=(-i "$SRC/$f"); else echo "CHYBI $id $f" >> "$DAVKA/prubeh.log"; fi
  done
  [ ${#args[@]} -eq 0 ] && { echo "PRESKOCENO $id (žádný soubor)" >> "$DAVKA/prubeh.log"; continue; }
  t0=$(date +%s)
  codex exec - -m "$MODEL" "${args[@]}" -C "$DAVKA" --skip-git-repo-check -s read-only -c model_reasoning_effort="high" -o "$DAVKA/out-$id.txt" < "$PROMPT" 2> "$DAVKA/err-$id.txt"
  rc=$?
  t1=$(date +%s)
  echo "$(date +%H:%M:%S) $id exit=$rc $((t1-t0))s $(wc -c < "$DAVKA/out-$id.txt" 2>/dev/null || echo 0)B" >> "$DAVKA/prubeh.log"
  [ $rc -ne 0 ] && grep -i '"error"' "$DAVKA/err-$id.txt" | head -1 | cut -c1-300 >> "$DAVKA/prubeh.log"
done < "$DAVKA/davka.tsv"
echo "KONEC $(date)" >> "$DAVKA/prubeh.log"

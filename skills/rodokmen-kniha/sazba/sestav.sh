#!/bin/bash
# Sestaví ukázku znovu: rukopis (Markdown) → Typst → PDF → měření hotového PDF.
# Druhá sazba téhož rukopisu bez obrázků (--input bez-obrazku=1) jde do dočasné složky; z ní mereni.py čte linky, výplně a barvy.
# Písma: Iowan Old Style, Hoefler Text a Apple Symbols (macOS). Když některé v systému chybí, sází se volně šiřitelným
# Libertinus Serif (Typst ho má vestavěné) a skript to jednou větou oznámí. Písma se do repozitáře nepřibalují.
# Potřebuje: typst (0.15+), python3, pdftotext, pdftocairo, pdffonts a pdfinfo (poppler).
# Formát strany: FORMAT=a4 (výchozí, A4 bez spadávky) nebo FORMAT=fotokniha (ořez 210 × 280 mm, spadávka 3 mm), např.
#   FORMAT=fotokniha bash sestav.sh
set -euo pipefail
export FORMAT="${FORMAT:-a4}"
D="$(cd "$(dirname "$0")" && pwd)"
TYPST="${TYPST:-typst}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
PISMO=()
"$TYPST" fonts > "$TMP/pisma.txt"
for p in "Iowan Old Style" "Hoefler Text" "Apple Symbols"; do
  if ! grep -qx "$p" "$TMP/pisma.txt"; then
    PISMO=(--input pismo=volne)
    echo "Písmo $p v systému chybí, sázím volně šiřitelným písmem Libertinus Serif (vzhled se od ukázky podoby mírně liší)."
    break
  fi
done
python3 "$D/md_na_typst.py" "$D/ukazka.md" "$D/ukazka-kapitola.typ"
"$TYPST" compile --root "$D" ${PISMO[@]+"${PISMO[@]}"} --input "format=$FORMAT" "$D/ukazka.typ" "$D/ukazka.pdf"
"$TYPST" compile --root "$D" ${PISMO[@]+"${PISMO[@]}"} --input "format=$FORMAT" --input bez-obrazku=1 "$D/ukazka.typ" "$TMP/ukazka-bez-obrazku.pdf"
python3 "$D/mereni.py" "$D/ukazka.pdf" --bez-obrazku "$TMP/ukazka-bez-obrazku.pdf" --kapitola "$D/ukazka-kapitola.typ"

#!/bin/bash
# Sestaví ukázku znovu: rukopis (Markdown) → Typst → PDF → měření hotového PDF.
# Potřebuje: typst (0.15+), python3, pdftotext (poppler), písmo Libertinus Serif.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
TYPST="${TYPST:-typst}"
python3 "$D/md_na_typst.py" "$D/ukazka.md" "$D/ukazka-kapitola.typ"
"$TYPST" compile --root "$D" "$D/ukazka.typ" "$D/ukazka.pdf"
"$TYPST" eval --root "$D" --in "$D/ukazka.typ" 'query(<glosa-sazba>).map(it => it.value)' > "$D/glosy-sazba.json"
"$TYPST" eval --root "$D" --in "$D/ukazka.typ" 'query(<obr-sazba>).map(it => it.value)' > "$D/obrazky-sazba.json"
python3 "$D/mereni.py" "$D/ukazka.pdf" "$D/glosy-sazba.json" "$D/obrazky-sazba.json"

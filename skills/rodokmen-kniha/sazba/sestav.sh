#!/bin/bash
# Sestaví ukázku znovu: rukopis (Markdown) → Typst → PDF → měření hotového PDF.
# Druhá sazba téhož rukopisu bez obrázků (--input bez-obrazku=1) jde do dočasné složky; z ní mereni.py čte linky, výplně a barvy.
# Potřebuje: typst (0.15+), python3, pdftotext a pdftocairo (poppler), písmo Libertinus Serif.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
TYPST="${TYPST:-typst}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
python3 "$D/md_na_typst.py" "$D/ukazka.md" "$D/ukazka-kapitola.typ"
"$TYPST" compile --root "$D" "$D/ukazka.typ" "$D/ukazka.pdf"
"$TYPST" compile --root "$D" --input bez-obrazku=1 "$D/ukazka.typ" "$TMP/ukazka-bez-obrazku.pdf"
"$TYPST" eval --root "$D" --in "$D/ukazka.typ" 'query(<glosa-sazba>).map(it => it.value)' > "$D/glosy-sazba.json"
"$TYPST" eval --root "$D" --in "$D/ukazka.typ" 'query(<obr-sazba>).map(it => it.value)' > "$D/obrazky-sazba.json"
python3 "$D/mereni.py" "$D/ukazka.pdf" "$D/glosy-sazba.json" "$D/obrazky-sazba.json" --bez-obrazku "$TMP/ukazka-bez-obrazku.pdf"

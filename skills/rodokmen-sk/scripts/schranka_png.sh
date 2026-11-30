#!/bin/zsh
# Uloží obrázek ze schránky macOS (PNG) do souboru a převede na JPEG. Jen macOS (osascript) a ImageMagick (magick, identify).
# Použití: zsh <SKILL_DIR>/scripts/schranka_png.sh <výstup.jpg>
# Cesta k obrázkům FamilySearch, když tlačítko „Stáhnout“ nic neuloží (ověřeno 3. 11. 2026): v přihlášeném Chromu otevřít
# https://sg30p0.familysearch.org/service/records/storage/deepzoomcloud/dz/v1/<ark>/dist.jpg, skriptem na stránce
# nakreslit obrázek na canvas a zapsat do schránky (navigator.clipboard.write), pak tento skript.
set -eu
OUT="${1:?výstup.jpg}"
TMP="${OUT%.jpg}.png"
osascript -e "set f to open for access POSIX file \"$TMP\" with write permission" \
          -e "set eof f to 0" \
          -e "write (the clipboard as «class PNGf») to f" \
          -e "close access f"
magick "$TMP" -quality 92 "$OUT"
rm -f "$TMP"
identify -format "%f %wx%h %b\n" "$OUT"

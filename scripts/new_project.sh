#!/bin/bash
# Start a film: a HyperFrames folder with the brand assets and the nearest example as index.html.
#   new_project.sh ~/films/my-film number-bars          (name of a file or folder in examples/, without .html)
set -e
S=$(cd "$(dirname "$0")/.." && pwd); D=$1; E=$2
[ -n "$D" ] && [ -n "$E" ] || { sed -n 2,3p "$0"; echo "examples:"; ls "$S/examples"; exit 1; }
[ -e "$D/index.html" ] && { echo "$D already has an index.html; choose a new folder"; exit 1; }
mkdir -p "$D/assets/audio"
cp -R "$S/assets/fonts" "$S"/assets/logo*.png "$S/assets/grain.png" "$S/assets/gradient-bg.js" "$S/assets/halftone.js" "$D/assets/"
if [ -d "$S/examples/$E" ]; then cp -R "$S/examples/$E/." "$D/"; else cp "$S/examples/$E.html" "$D/index.html"; [ -f "$S/examples/$E.data.js" ] && cp "$S/examples/$E.data.js" "$D/assets/data.js"; fi
grep -q 'assets/objects/' "$D/index.html" 2>/dev/null && cp -R "$S/assets/objects" "$D/assets/"
echo "ready: $D"
[ -f "$D/index.html" ] || { echo "this example is built by its own script; read the notes in $D"; exit 0; }
# files the example expects that you have to make (audio, transcripts, photos)
perl -0pe "s/<!--.*?-->//gs" "$D/index.html" | grep -oE 'src="assets/[^"@]+"' | sed 's/src="//;s/"//' | sort -u | while read -r f; do [ -e "$D/$f" ] || echo "  you supply: $f"; done
echo "next: cd \"$D\" && npx hyperframes check && npx hyperframes snapshot --at 1,3,6"

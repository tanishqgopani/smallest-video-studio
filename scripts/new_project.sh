#!/bin/bash
# Start a film: a HyperFrames folder with the brand assets and the nearest example as index.html.
#   new_project.sh ~/films/my-film number-bars          name = a file or folder in examples/ or examples/patterns/, without .html
set -e
S=$(cd "$(dirname "$0")/.." && pwd); D=$1; E=$2
if [ -z "$D" ] || [ -z "$E" ]; then sed -n 2,3p "$0"; echo "runs as it is or builds itself:"; ls "$S/examples" | grep -vE '^(patterns|README.md)$|\.data\.js$' | sed 's/\.html$//;s/^/  /'
  echo "patterns to copy from (will not render as they are):"; ls "$S/examples/patterns" | grep -vE '^(scripts|README.md)$' | sed 's/\.html$//;s/^/  /'; exit 1; fi
[ -e "$D/index.html" ] && { echo "$D already has an index.html; choose a new folder"; exit 1; }
X=$S/examples; [ -e "$X/$E" ] || [ -e "$X/$E.html" ] || X=$S/examples/patterns
[ -e "$X/$E" ] || [ -e "$X/$E.html" ] || { echo "no example called $E; run this script with no arguments to list them"; exit 1; }
mkdir -p "$D/assets/audio"
cp -R "$S/assets/fonts" "$S"/assets/logo*.png "$S/assets/grain.png" "$S/assets/gradient-bg.js" "$S/assets/halftone.js" "$D/assets/"
if [ -d "$X/$E" ]; then cp -R "$X/$E/." "$D/"; else cp "$X/$E.html" "$D/index.html"; [ -f "$X/$E.data.js" ] && cp "$X/$E.data.js" "$D/assets/data.js"; fi
grep -q 'assets/objects/' "$D/index.html" 2>/dev/null && cp -R "$S/assets/objects" "$D/assets/"
echo "created: $D"
case "$X" in *patterns) echo "PATTERN: this will not render as it is. Take the scenes you need and replace the words, timings and media.";; esac
[ -f "$D/index.html" ] || { echo "built by its own script: read the README or the top of build.py in $D"; exit 0; }
# files the example expects that you have to make (audio, transcripts, photos)
perl -0pe "s/<!--.*?-->//gs" "$D/index.html" | grep -oE 'src="assets/[^"@]+"' | sed 's/src="//;s/"//' | sort -u | while read -r f; do [ -e "$D/$f" ] || echo "  you supply: $f"; done
grep -oE '@[A-Z]+@' "$D/index.html" | sort -u | while read -r f; do echo "  fill in: $f"; done
echo "next: cd \"$D\" && npx hyperframes check && npx hyperframes snapshot --at 0,1,3,6      (add your last second)"

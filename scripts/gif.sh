#!/bin/bash
# GIF for a quote post or a README: 8-10 s at most, or nobody waits for the point.
#   gif.sh film.mp4 out.gif [width 1200] [fps 25] [colours 64]
# Flat colours + no dither keep it small and sharp. Avoid grain and gradients in anything that will be a GIF.
set -e
W=${3:-1200}; F=${4:-25}; C=${5:-64}
ffmpeg -v error -y -i "$1" -filter_complex "fps=$F,scale=$W:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=$C:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" -loop 0 "$2"
echo "$2 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$2") s $(du -h "$2" | cut -f1)"

#!/bin/bash
# Contact sheets, for studying a reference or checking a render.
#   sheet.sh film.mp4 out_dir [fps] [start] [seconds]     one sheet per 24 frames (6x4)
#   sheet.sh --vs ours.mp4 reference.mp4 out_dir [fps]    side by side: ours left (red border), reference right (blue)
# Study a reference at 24 fps: transitions and typing are invisible at 1-2 fps.
set -e
if [ "$1" = "--vs" ]; then
  mkdir -p "$4"; F=${5:-6}
  ffmpeg -v error -y -i "$2" -i "$3" -filter_complex "[0:v]fps=$F,scale=640:360:force_original_aspect_ratio=decrease,pad=648:368:(ow-iw)/2:(oh-ih)/2:red[a];[1:v]fps=$F,scale=640:360:force_original_aspect_ratio=decrease,pad=648:368:(ow-iw)/2:(oh-ih)/2:blue[b];[a][b]hstack,tile=1x5" "$4/vs_%02d.jpg"
  ls "$4"/vs_*.jpg
else
  mkdir -p "$2"; F=${3:-24}; A=(); [ -n "$4" ] && A+=(-ss "$4"); [ -n "$5" ] && A+=(-t "$5")
  ffmpeg -v error -y "${A[@]}" -i "$1" -vf "fps=$F,scale=320:-2,tile=6x4:padding=4" "$2/sheet_%02d.jpg"
  ls "$2"/sheet_*.jpg
fi

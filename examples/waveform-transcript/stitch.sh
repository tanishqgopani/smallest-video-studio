#!/bin/bash
# Join separately built parts and lay the voiceover over them. Every part is trimmed to an exact frame count, or the voice drifts.
#   stitch.sh voice.wav out.mp4 part1.mp4:228 part2.mp4:64 ...      (frames at 30 fps; FPS=60 doubles them)
set -e
V=$1; O=$2; shift 2; F=${FPS:-30}; ins=(); fc=""; i=0
for p in "$@"; do ins+=(-i "${p%:*}"); n=$(( ${p##*:} * F / 30 )); fc+="[$i:v]settb=AVTB,setpts=PTS-STARTPTS,fps=$F,trim=end_frame=$n,setpts=PTS-STARTPTS,format=yuv420p[v$i];"; i=$((i+1)); done
for ((k=0;k<i;k++)); do fc+="[v$k]"; done
ffmpeg -v error -y "${ins[@]}" -i "$V" -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -map $i:a -c:v libx264 -crf ${CRF:-16} -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest "$O"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$O"

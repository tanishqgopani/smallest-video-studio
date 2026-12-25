#!/bin/bash
# Delivery files from a HyperFrames project. One heavy render at a time: several at once can run the machine out of memory.
#   export.sh project_dir out_base [fps] [master]
# Writes out_base-4k.mp4 (best quality, for upload) and out_base-share.mp4 (under ~28 MB, for chat).
# RES=portrait-4k for 9:16, RES=square-4k for 1:1, RES=native for any other shape (4:5): author those at the size you deliver.
# "master" adds out_base-master.mov (ProRes 422 HQ). For green screen or transparency see "Alpha" in references/hyperframes-build.md.
set -e
P=$1; O=$2; F=${3:-30}
SIZE=(); [ "${RES:-landscape-4k}" != native ] && SIZE=(--resolution "${RES:-landscape-4k}")
npx hyperframes render "$P" -o "$O-4k.mp4" --fps "$F" ${SIZE[@]+"${SIZE[@]}"} --quality high --crf 12 --video-frame-format png --quiet
[ "$4" = master ] && npx hyperframes render "$P" -o "$O-master.mov" --fps "$F" --format mov --prores-profile hq --video-frame-format png --quiet
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O-4k.mp4")
K=$(awk -v d="$D" 'BEGIN{k=int(28*8192/d-200); print (k>9000)?9000:k}')          # kbit/s that lands under 28 MB
L=$(mktemp -d); S="scale='if(gte(iw,ih),min(1920,iw),min(1080,iw))':-2:flags=lanczos"
C=(-c:v libx264 -preset slow -b:v "${K}k" -pix_fmt yuv420p -passlogfile "$L/p")
ffmpeg -v error -y -i "$O-4k.mp4" -vf "$S" "${C[@]}" -pass 1 -an -f null -
ffmpeg -v error -y -i "$O-4k.mp4" -vf "$S" "${C[@]}" -pass 2 -c:a aac -b:a 160k -movflags +faststart "$O-share.mp4"
rm -r "$L"; for f in "$O"-*.m*; do echo "$f  $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 "$f")  $(du -h "$f" | cut -f1)"; done

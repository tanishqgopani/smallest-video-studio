#!/bin/bash
# Copy to <project>/tools/compare.sh. Lints and renders anim/ as a draft, then writes sheets the agents look at.
#   tools/compare.sh                       REF=ref/ref.mp4 (skipped if missing)   VOICE=anim/assets/voice.wav  VO_AT=0.5 (optional)
set -e
cd "$(dirname "$0")/.."; REF=${REF:-ref/ref.mp4}
npx --yes hyperframes lint anim | tail -2
npx --yes hyperframes render anim -o anim/draft.mp4 --fps 30 --quality draft --quiet
mkdir -p anim/compare; find anim/compare -name '*.jpg' -delete
if [ -f "$REF" ]; then   # left = ours (red border), right = reference (blue)
  ffmpeg -v error -y -i anim/draft.mp4 -i "$REF" -filter_complex "[0:v]fps=6,scale=640:360:force_original_aspect_ratio=decrease,pad=648:368:(ow-iw)/2:(oh-ih)/2:red[a];[1:v]fps=6,scale=640:360:force_original_aspect_ratio=decrease,pad=648:368:(ow-iw)/2:(oh-ih)/2:blue[b];[a][b]hstack,tile=1x5" anim/compare/vs_%02d.jpg
fi
ffmpeg -v error -y -i anim/draft.mp4 -vf "fps=10,scale=480:-2,tile=5x4" anim/compare/sheet_%02d.jpg
[ -f "${VOICE:-none}" ] && ffmpeg -v error -y -i anim/draft.mp4 -i "$VOICE" -filter_complex "[1:a]adelay=$(awk -v t="${VO_AT:-0}" 'BEGIN{print int(t*1000)}'):all=1,apad[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -shortest anim/preview.mp4
echo "frames: $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 anim/draft.mp4)"; ls anim/compare

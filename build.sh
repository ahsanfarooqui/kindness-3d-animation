#!/usr/bin/env bash
# Renders all 1590 frames in 10 sections, then joins them with the soundtrack.
set -e
cd "$(dirname "$0")"
[ -d node_modules ] || npm install
[ -f a.wav ] || python3 audio.py
python3 -m http.server 8123 >/dev/null 2>&1 & SRV=$!
trap 'kill $SRV' EXIT
sleep 1
: > list.txt
for i in $(seq 0 9); do
  [ -f v$i.mp4 ] || node run.mjs r $((i*159)) $((i*159+159)) v$i.mp4
  echo "file v$i.mp4" >> list.txt
done
ffmpeg -y -loglevel error -f concat -i list.txt -i a.wav -map 0:v -map 1:a \
  -af volume=-2.5dB -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -movflags +faststart kindness_3d.mp4
echo "Done: kindness_3d.mp4"

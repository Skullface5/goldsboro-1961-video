#!/usr/bin/env bash
# Render one vertical short (PART N) from the Goldsboro 1961 landscape master.
#   usage: render.sh <part> <ss> <t> <captions.ass>
set -euo pipefail
PART="${1:?part}"; SS="${2:?ss}"; T="${3:?t}"; CAPS="${4:?captions}"
SRC="${SRC:-src.mp4}"
BRAND="${BRAND:-GOLDSBORO 1961}"
NPARTS="${NPARTS:-11}"
ACCENT="${ACCENT:-0xb8262b}"
OUT="out/short-part${PART}.mp4"
mkdir -p out

FONT="$(fc-match -f '%{file}' 'DejaVu Sans Mono:style=Oblique' 2>/dev/null || true)"
[ -f "${FONT:-/nonexistent}" ] || FONT="$(find /usr/share/fonts -iname 'DejaVuSansMono-Oblique.ttf' | head -1)"
[ -f "$FONT" ] || { echo "FATAL: no DejaVu Sans Mono Oblique font found"; exit 1; }
FADE="$(awk -v t="$T" 'BEGIN{ d=t-0.30; if (d<0) d=0; printf "%.2f", d }')"
echo "font=$FONT  fade=$FADE  caps=$CAPS  src=$SRC"

FG="[0:v]split=2[bg][fg];[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=28,eq=brightness=-0.30:saturation=0.7[bg2];[fg]scale=1080:-2,setsar=1[fg2];[bg2][fg2]overlay=(W-w)/2:470[v1];[v1]drawtext=fontfile='$FONT':text='$BRAND':fontcolor=$ACCENT:fontsize=40:x=(w-text_w)/2:y=120,drawtext=fontfile='$FONT':text='PART  $PART/$NPARTS':fontcolor=0xefe6d2:fontsize=44:x=(w-text_w)/2:y=188[v2];[v2]subtitles=filename='$CAPS'[v3]"

ffmpeg -y -nostdin -hide_banner -loglevel error -ss "$SS" -t "$T" -i "$SRC" \
  -filter_complex "$FG" \
  -map "[v3]" -map 0:a -af "afade=t=out:st=${FADE}:d=0.28" \
  -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart \
  "$OUT"

for f in "shorts/part${PART}_thumb.jpg" "shorts/part${PART}-title.txt" "shorts/part${PART}-desc.txt"; do
  [ -f "$f" ] && cp -v "$f" out/
done
ls -lh out/

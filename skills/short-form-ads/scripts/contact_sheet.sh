#!/usr/bin/env bash
# Contact sheet: one frame every 0.5 s in a single image, to review the whole video at once.
# Usage: contact_sheet.sh video.mp4 [output.jpg] [columns=13]
set -euo pipefail
V="$1"; O="${2:-${1%.*}_sheet.jpg}"; C="${3:-13}"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V"); L=$(python3 -c "import math;print(math.ceil(float('$d')*2/$C))")
ffmpeg -v error -y -i "$V" -vf "fps=2,scale=200:-1,tile=${C}x${L}" -frames:v 1 "$O" && echo "$O"

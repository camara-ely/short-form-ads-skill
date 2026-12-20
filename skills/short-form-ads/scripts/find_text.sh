#!/usr/bin/env bash
# Looks for on-screen text (names, brands) with OCR at 2 frames per second, across the whole video.
# Usage: find_text.sh video.mp4 "name|brand"
# Uses tesseract. Check the hook by eye: OCR may not read text on a colored box.
set -euo pipefail
V="$1"; P="$2"; T=$(mktemp -d)
command -v tesseract >/dev/null || { echo "install tesseract (brew install tesseract)"; exit 2; }
ffmpeg -v error -i "$V" -vf fps=2 "$T/%04d.png"
n=0; for f in "$T"/*.png; do
  k=$(basename "$f" .png); t=$(python3 -c "print((int(\"$k\")-1)/2)")
  ffmpeg -v error -y -i "$f" -vf "scale=iw*2:-1,format=gray" "$T/g.png"
  txt=$( (tesseract "$f" - --psm 11 2>/dev/null; tesseract "$T/g.png" - --psm 11 2>/dev/null) | tr '\n' ' ')
  m=$(printf '%s' "$txt" | grep -oiE "[^ ]* ?[^ ]* ?($P)[^ ]* ?[^ ]*" | head -1 || true)
  if [ -n "$m" ]; then echo "$t s: $m"; n=$((n+1)); fi
done
echo "frames read: $(ls "$T"/*.png | grep -vc g.png) · with the text: $n"; rm -rf "$T"

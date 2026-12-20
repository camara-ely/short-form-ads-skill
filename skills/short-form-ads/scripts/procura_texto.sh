#!/usr/bin/env bash
# Procura texto na tela (nomes, marcas) com OCR a 2 quadros por segundo, no vídeo inteiro.
# Uso: procura_texto.sh video.mp4 "nome|marca"
# Usa o tesseract. Confira o gancho no olho: OCR pode não ler texto em caixa colorida.
set -euo pipefail
V="$1"; P="$2"; T=$(mktemp -d)
command -v tesseract >/dev/null || { echo "instale o tesseract (brew install tesseract)"; exit 2; }
ffmpeg -v error -i "$V" -vf fps=2 "$T/%04d.png"
n=0; for f in "$T"/*.png; do
  k=$(basename "$f" .png); t=$(python3 -c "print((int(\"$k\")-1)/2)")
  ffmpeg -v error -y -i "$f" -vf "scale=iw*2:-1,format=gray" "$T/g.png"
  txt=$( (tesseract "$f" - --psm 11 2>/dev/null; tesseract "$T/g.png" - --psm 11 2>/dev/null) | tr '\n' ' ')
  m=$(printf '%s' "$txt" | grep -oiE "[^ ]* ?[^ ]* ?($P)[^ ]* ?[^ ]*" | head -1 || true)
  if [ -n "$m" ]; then echo "$t s: $m"; n=$((n+1)); fi
done
echo "quadros lidos: $(ls "$T"/*.png | grep -vc g.png) · com o texto: $n"; rm -rf "$T"

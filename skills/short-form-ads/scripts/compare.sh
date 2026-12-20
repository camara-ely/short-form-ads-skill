#!/usr/bin/env bash
# Compares a new version with the approved one: is the audio identical? In which segments did the image change?
# Usage: compare.sh approved.mp4 new.mp4 [psnr_threshold=38]
set -euo pipefail
A="$1"; B="$2"; LIM="${3:-38}"; T=$(mktemp -d)
a=$(ffmpeg -v error -i "$A" -map 0:a -c copy -f md5 -); b=$(ffmpeg -v error -i "$B" -map 0:a -c copy -f md5 -)
[ "$a" = "$b" ] && echo "audio: identical" || echo "audio: DIFFERENT"
fps=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$A")
echo "frames: $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$A") / $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$B")"
ffmpeg -v error -i "$A" -i "$B" -lavfi "[0:v][1:v]psnr=stats_file=$T/p.log" -f null -
python3 - "$T/p.log" "$fps" "$LIM" <<'P'
import re,sys
f=eval(sys.argv[2].replace('/','/1.0/')) if '/' in sys.argv[2] else float(sys.argv[2]); lim=float(sys.argv[3])
bad=[int(re.search(r'n:(\d+)',l).group(1)) for l in open(sys.argv[1]) if float(re.search(r'psnr_avg:(\S+)',l).group(1).replace('inf','99'))<lim]
r=[]
for n in bad:
    if r and n-r[-1][1]<=2: r[-1][1]=n
    else: r.append([n,n])
print('image: identical' if not r else 'image changed at: '+', '.join(f'{a/f:.2f}–{(b+1)/f:.2f} s' for a,b in r))
P
rm -rf "$T"

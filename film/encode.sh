#!/usr/bin/env bash
# Rendered PNG frames -> optimised WebP sequence + camera tracks for the website (uses FFmpeg)
#   ./encode.sh [desktop quality] [phone quality]
set -e; cd "$(dirname "$0")"; F=${FRAMES:-$PWD/frames}; Q=${1:-74}; QP=${2:-72}; OUT=../web/public/film; rm -rf $OUT/d $OUT/m; mkdir -p $OUT/d $OUT/m
enc(){ # folder, output, quality: a light unsharp mask restores the crispness denoising takes away
  local L=$(ls $F/$1/f????.png | wc -l)
  # small server renders are enlarged with a sharp filter here, because browsers enlarge softly; HD renders only get a touch
  local src out us; src=$(python3 -c "import struct,sys;print(struct.unpack('>I',open(sys.argv[1],'rb').read(24)[16:20])[0])" $F/$1/f0000.png)
  if [ $1 = portrait ]; then out=$(( src < 864 ? 864 : 1080 )); else out=1920; fi
  if [ $src -lt $out ]; then us=7:7:0.8:7:7:0; else us=5:5:0.45:5:5:0; fi
  ffmpeg -v error -y -framerate 24 -start_number 0 -i $F/$1/f%04d.png -vf "scale=$out:-2:flags=lanczos,unsharp=$us,eq=contrast=1.035:saturation=1.05" -fps_mode cfr -r 24 -c:v libwebp -quality $3 -compression_level 6 -preset photo -start_number 0 $OUT/$2/%03d.webp; echo "$1: $L frames"; }
M=${TMPDIR:-/tmp}/dira_frames; for d in landscape portrait; do python3 inbetween.py $F/$d $M/$d; done; F=$M
enc landscape d $Q; enc portrait m $QP
size(){ python3 -c "import struct,sys;b=open(sys.argv[1],'rb').read(24);print(*struct.unpack('>II',b[16:24]))" $F/$1/f0000.png; }
read W H < <(size landscape); read PW PH < <(size portrait); N=$(ls $OUT/d | wc -l); M=$(ls $OUT/m | wc -l)
python3 -W ignore film.py --frames $N --w $W --h $H --tracks /tmp/d.json > /dev/null 2>&1; python3 -W ignore film.py --frames $M --w $PW --h $PH --portrait --tracks /tmp/m.json > /dev/null 2>&1
python3 - "$W" "$H" "$PW" "$PH" "$N" "$M" <<'P'
import json,sys;W,H,PW,PH,N,M=map(int,sys.argv[1:]);d,m=json.load(open('/tmp/d.json')),json.load(open('/tmp/m.json'))
json.dump(dict(play=dict(landscape='film/play-d.mp4',portrait='film/play-m.mp4'),anchors=d['ids'],landscape=dict(dir='film/d',count=N,w=W,h=H,points=d['points']),portrait=dict(dir='film/m',count=M,w=PW,h=PH,points=m['points'])),open('../web/public/film/film.json','w'),separators=(',',':'))
P
du -sh $OUT/d $OUT/m

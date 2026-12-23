#!/bin/bash
# usage: tour.sh name room[:entrance]...   needs a running game; walks through the rooms and makes dist/shots/tour-<name>.png
cd "$(dirname "$0")/.."
n=$1; shift; C=(); for r in "$@"; do C+=("room ${r%:*} $([[ $r == *:* ]] && echo ${r#*:} || echo 0)" "wait ${WAIT:-1100}" ${FLEE:+"key 27" "wait 900"} "shot r${r%:*}"); done
python tools/drive.py "${C[@]}" | grep -iE "picture|crash|TIMED"
python - "$n" "$@" <<'P'
import sys; from PIL import Image, ImageDraw
k=[x.split(":")[0] for x in sys.argv[2:]]; a=[Image.open("dist/shots/r%s.png"%r) for r in k]; w,h=a[0].width//2,240
s=Image.new("RGB",(w*4,h*-(-len(a)//4)))
for i,(r,m) in enumerate(zip(k,a)):
    m=m.resize((w,h)); ImageDraw.Draw(m).text((4,222),r,fill="yellow"); s.paste(m,(i%4*w,i//4*h))
s.save("dist/shots/tour-%s.png"%sys.argv[1])
P

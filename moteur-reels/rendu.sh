#!/bin/bash
# Usage : ./rendu.sh <mode> [ar]   -> sortie/<mode>.mp4
set -e
m=$1
export THEME=p1
[ "$2" = "ar" ] && export LANGUE=ar
python3 anim.py $m
python3 son.py $m >/dev/null
mkdir -p sortie
ffmpeg -y -loglevel error -i ${m}_p1_video.mp4 -i son_$m.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart sortie/$m.mp4
echo "$m OK $(ffprobe -v error -show_entries format=duration -of csv=p=0 sortie/$m.mp4)s"

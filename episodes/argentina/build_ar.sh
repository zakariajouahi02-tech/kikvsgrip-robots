#!/bin/bash
set -e
cd /home/claude/proto/tx
python3 argentina.py ar_raw.mp4
P2=$(python3 -c "import argentina as G; print(round(round(G.P2*30)/30,4))")
HOOK=$(python3 -c "import argentina as G; print(round(G.T(1),2))")
ffmpeg -v error -y -i ar_raw.mp4 -t $P2 -c:v libx264 -preset veryfast -crf 18 -c:a aac -b:a 192k arA.mp4
ffmpeg -v error -y -ss $P2 -i ar_raw.mp4 -c:v libx264 -preset veryfast -crf 18 -c:a aac -b:a 192k arB.mp4
python3 flashy_ohio.py arA.mp4 arA_f.mp4 part1 $HOOK 880 470
python3 flashy_ohio.py arB.mp4 arB_f.mp4 part2 1.6 870 830
printf "file 'arA_f.mp4'\nfile 'arB_f.mp4'\n" > list_ar.txt
ffmpeg -v error -y -f concat -safe 0 -i list_ar.txt -i ar_raw.mp4 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "Kik vs Grip - Argentina.tmp.mp4"
mv "Kik vs Grip - Argentina.tmp.mp4" "Kik vs Grip - Argentina.mp4"
echo DONE

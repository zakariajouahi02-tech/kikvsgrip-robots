#!/bin/bash
set -e
cd /home/claude/proto/tx
python3 missouri.py mo_raw.mp4
P2=$(python3 -c "import missouri as G; print(round(round(G.P2*30)/30,4))")
HOOK=$(python3 -c "import missouri as G; print(round(G.T(1),2))")
ffmpeg -v error -y -i mo_raw.mp4 -t $P2 -c:v libx264 -preset veryfast -crf 18 -c:a aac -b:a 192k moA.mp4
ffmpeg -v error -y -ss $P2 -i mo_raw.mp4 -c:v libx264 -preset veryfast -crf 18 -c:a aac -b:a 192k moB.mp4
python3 flashy_ohio.py moA.mp4 moA_f.mp4 part1 $HOOK 880 470
END_Y=1045 END_LABEL="+ FOLLOW FOR MORE FLAGS" python3 flashy_ohio.py moB.mp4 moB_f.mp4 part2 1.6 870 830
printf "file 'moA_f.mp4'\nfile 'moB_f.mp4'\n" > list_mo.txt
ffmpeg -v error -y -f concat -safe 0 -i list_mo.txt -i mo_raw.mp4 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "Kik vs Grip - Missouri.tmp.mp4"
mv "Kik vs Grip - Missouri.tmp.mp4" "Kik vs Grip - Missouri.mp4"
echo DONE

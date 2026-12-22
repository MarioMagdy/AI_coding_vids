#!/usr/bin/env bash
# Join the rendered shots in edit order, add the sound, level the volume. Usage: render/build.sh out/cairo.json out/seg out/sound.wav out/final.mp4
set -euo pipefail
list=$(mktemp); python3 -c "
import json,sys,os
for s in json.load(open(sys.argv[1])): print(f\"file '{os.path.abspath(sys.argv[2])}/{s['name']}.mp4'\")" "$1" "$2" > "$list"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$list" -i "$3" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-15:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.6:attack=1:release=40:level=0,aresample=48000,lowpass=f=17000" -c:a aac -b:a 256k -shortest -movflags +faststart "$4"
rm "$list"; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$4"

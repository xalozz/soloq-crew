#!/usr/bin/env bash
# Vídeo largo: imagen, golpes y «Demacia Rising» seguida desde 7,76 s (el BINGO cae en su golpe de 94,16). Uso: bash mezcla_largo.sh <versión>
set -euo pipefail
cd "$(dirname "$0")/../out"
ffmpeg -y -loglevel error -i musica/demacia-rising.wav -i largo.wav -filter_complex "
[0]atrim=7.76:130.16,asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st=118.8:d=3.4,volume='if(lt(t,86.3),1.3,1)':eval=frame[a];[1]volume=0.38[g];
[a][g]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0,apad,atrim=0:122.4[o]" -map "[o]" -ar 48000 largo-mezcla.wav
ffmpeg -y -loglevel error -i largo-mudo.mp4 -i largo-mezcla.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "bingo-largo-$1.mp4" \
 -vf scale=1280:-2 -c:v libx264 -preset fast -crf 25 -maxrate 2300k -bufsize 4600k -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "bingo-largo-$1-whatsapp.mp4"

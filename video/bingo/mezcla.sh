#!/usr/bin/env bash
# Une imagen, golpes y «Demacia Rising» (out/musica/demacia-rising.wav, fuera de git). Uso: bash mezcla.sh <versión>
# Tramos: 86,80-94,18 (intro) · 101,38-139,90 (reparto, duelo y ráfaga) · silencio · 139,90-148,40 (título)
set -euo pipefail
cd "$(dirname "$0")/../out"
ffmpeg -y -loglevel error -i musica/demacia-rising.wav -i trailer.wav -filter_complex "
[0]asplit=3[a][b][c];
[a]atrim=86.8:94.2,asetpts=PTS-STARTPTS,afade=t=in:d=0.5,volume=1.7,afade=t=out:st=7.36:d=0.04[a1];
[b]atrim=101.36:139.92,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=38.5:d=0.06,adelay=7360:all=1[b1];
[c]atrim=139.9:148.4,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=6.2:d=2.2,adelay=49070:all=1[c1];
[1]volume=0.42[g];
[a1][b1][c1][g]amix=inputs=4:normalize=0,alimiter=limit=0.84:level=0,apad,atrim=0:57.6[o]" -map "[o]" -ar 48000 trailer-mezcla.wav
if [ -f trailer-mudo.mp4 ]; then
ffmpeg -y -loglevel error -i trailer-mudo.mp4 -i trailer-mezcla.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "bingo-trailer-$1.mp4" \
 -vf scale=1280:-2 -c:v libx264 -preset fast -crf 25 -maxrate 2300k -bufsize 4600k -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "bingo-trailer-$1-whatsapp.mp4"
fi

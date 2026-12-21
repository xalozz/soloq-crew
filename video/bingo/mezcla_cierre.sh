#!/usr/bin/env bash
# Vídeo de cierre: imagen (cierre-mudo.mp4), golpes (cierre.wav) y «Demacia Rising». Uso: bash mezcla_cierre.sh <versión>
# Tramos: 86,80-94,18 (intro) · 101,38-139,90 (reparto y duelo) · silencio · 139,90-151,6 (título) · 201,5-219,5 (poscréditos)
set -euo pipefail
cd "$(dirname "$0")/../out"
ffmpeg -y -loglevel error -i musica/demacia-rising.wav -i cierre.wav -filter_complex "
[0]asplit=4[a][b][c][d];
[a]atrim=86.8:94.2,asetpts=PTS-STARTPTS,afade=t=in:d=0.5,volume=1.7,afade=t=out:st=7.36:d=0.04[a1];
[b]atrim=101.36:139.92,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=38.5:d=0.06,adelay=7360:all=1[b1];
[c]atrim=139.9:151.7,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=8.8:d=2.9,adelay=55370:all=1[c1];
[d]atrim=201.5:219.6,asetpts=PTS-STARTPTS,afade=t=in:d=1.2,volume=2.6,afade=t=out:st=15.6:d=2.4,adelay=67600:all=1[d1];
[1]volume=0.42[g];
[a1][b1][c1][d1][g]amix=inputs=5:normalize=0,alimiter=limit=0.84:level=0,apad,atrim=0:87[o]" -map "[o]" -ar 48000 cierre-mezcla.wav
ffmpeg -y -loglevel error -i cierre-mudo.mp4 -i cierre-mezcla.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "bingo-cierre-$1.mp4" \
 -vf scale=1280:-2 -c:v libx264 -preset fast -crf 25 -maxrate 2300k -bufsize 4600k -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "bingo-cierre-$1-whatsapp.mp4"

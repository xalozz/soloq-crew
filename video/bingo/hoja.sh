# hoja.sh <salida> t1 t2 ...
o=$1; shift; rm -f out/f-*.jpg out/tmp/info/f-*.jpg; (cd bingo && node render.cjs info fotos "$@"); mv out/f-*.jpg out/tmp/info/
for f in out/tmp/info/f-*.jpg; do echo "file '$(basename $f)'"; done > out/tmp/info/l.txt
ffmpeg -y -loglevel error -f concat -i out/tmp/info/l.txt -vf "scale=640:-1,tile=3x5" -frames:v 1 out/tmp/info/$o.jpg

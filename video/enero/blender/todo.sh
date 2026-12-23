#!/bin/bash
# Saca varios planos seguidos; lo ya hecho se lo salta. bash todo.sh <carpeta> "<planos>" <opciones de saca.py>
# Final: bash todo.sh final "vuelo pueblo lago losas ocho grieta hilo curva1 curva2 curva3 diamante caida golpe titulo cuesta" --esc 100 --mu 56
cd "$(dirname "$0")"; BL=/d/ia/blender/blender-5.3.1/blender.exe; D=$1; P=$2; shift 2
for p in $P; do nice -n 15 $BL -b ${HILOS:+-t $HILOS} --factory-startup -P saca.py -- $p video --dir $D "$@" 2>&1 | grep -E "^escena|Error|File \"D|line " | sed "s/^/$p: /"; echo "$p hecho $(date +%T)"; done

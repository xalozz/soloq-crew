P=$1; D=$2; E=$3; M=$4; shift 4
PLANO=$P BRU=.0020 LUNA=-31,26 AUR=3.6 EXPO=1.18 SAT=1.18 VIO=170 py -3.14 ../libre.py -P batalla.py -- $D $E $M "$@" 2>&1 | grep -E "Error|line [0-9]+|^render|cortado|hueco|contacto" | grep -v HIP

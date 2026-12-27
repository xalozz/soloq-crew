D=$1; E=$2; M=$3; shift 3
BRU=.0020 LUNA=-31,26 AUR=3.6 EXPO=1.18 SAT=1.18 VIO=170 py -3.14 ../libre.py -P embestida.py -- $D $E $M "$@" 2>&1 | grep -E "Error|line [0-9]+|^render|cortado|hueco|empiezo" | grep -v HIP

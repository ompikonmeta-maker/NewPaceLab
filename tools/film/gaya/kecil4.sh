#!/bin/bash
# kecil4.sh OUT W H FROM TO STEP -> 4 processes, each every 4th block of frames
cd "$(dirname "$0")"; O=$1; W=$2; H=$3; A=$4; B=$5; S=$6; mkdir -p $O
for k in 0 1 2 3; do ( L=(); n=$(( S*30 )); i=0; for ((a=A;a<B;a+=n)); do b=$((a+n)); ((b>B)) && b=$B; ((i%4==k)) && L+=("r:$a:$b:$S"); i=$((i+1)); done; node film48d.js ../c.html $W $H $O "${L[@]}" > $O/log$k.txt 2>&1 ) & done; wait; echo selesai > $O/selesai.txt

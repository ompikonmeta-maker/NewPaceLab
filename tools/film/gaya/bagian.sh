#!/bin/bash
# bagian.sh TUJUAN N...        -> render parts N (1-9, 6a 6b 6c) and write TUJUAN/bagian-N.mp4 + poster; frames that exist are kept
# ULANG=1 bagian.sh TUJUAN 7   -> throw away the frames of part 7 first (after a change in that scene)
# W, H = size (960 540), GERBANG = gate used in part 6 (B). Lengths and order: bagian.js. Frames: bg/N/00000.jpg, counted inside the part
cd "$(dirname "$0")"; T=$1; shift; W=${W:-960}; H=${H:-540}; BG=${BG:-bg}; PY=${PY:-python}; GAB=${GAB:-gabung.py}
POS=(0 170 45 111 65 282 60 27 13 83)
for N in "$@"; do n=${N:0:1}; g=${N:1}; g=${g:-${GERBANG:-b}}; O=$BG/$N; F=$(node -p "Math.round(require('./bagian.js').BAG4[$n]*30)")
 [ -n "$ULANG" ] && rm -f $O/[0-9]*.jpg; mkdir -p $O
 for k in 0 1 2 3; do ( L=(); i=0; for ((a=0;a<F;a+=8)); do b=$((a+8)); ((b>F)) && b=$F; ((i%4==k)) && L+=("b:$n:$a:$b:1"); i=$((i+1)); done; GERBANG=${g^^} node film48d.js ../c.html $W $H $O "${L[@]}" > $O/log$k.txt 2>&1 ) & done; wait
 A=$(ls $O | grep -c '^[0-9]*\.jpg$'); [ $A = $F ] || { echo "bagian $N: $A dari $F gambar, lihat $O/log*.txt"; continue; }
 [ -n "$T" ] && "$PY" "$GAB" $O "$T/bagian-$N.mp4" 24 && cp $O/$(printf %05d ${POS[$n]}).jpg "$T/bagian-$N.jpg"; echo "bagian $N selesai"; done

#!/bin/bash
# bagian.sh TUJUAN N...        -> render parts N (1-9, 6a 6b 6c) and write TUJUAN/bagian-N.mp4 + poster; frames that exist are kept
# ULANG=1 bagian.sh TUJUAN 7   -> throw away the frames of part 7 first (after a change in that scene)
# W, H = size (960 540), GERBANG = gate used in part 6 (B)
cd "$(dirname "$0")"; T=$1; shift; W=${W:-960}; H=${H:-540}; PY=${PY:-python}; GAB=${GAB:-gabung.py}
declare -A R=([1]="0 195 163" [2]="195 360 240" [3]="360 495 471" [4]="495 630 560" [5]="630 930 912" [6]="930 1002 997" [7]="1002 1077 1029" [8]="1077 1167 1090" [9]="1167 1383 1250")
for N in "$@"; do n=${N:0:1}; g=${N:1}; read A B P <<< "${R[$n]}"; O=bg; [ -n "$g" ] && O=bg-$g
 [ -n "$ULANG" ] && for ((i=A;i<B;i++)); do rm -f $O/$(printf %05d $i).jpg; done
 k=${g:-${GERBANG:-b}}; GERBANG=${k^^} ./kecil4.sh $O $W $H $A $B 1
 S=tmp-$N; rm -rf $S; mkdir $S; j=0; for ((i=A;i<B;i++)); do ln -s "$PWD/$O/$(printf %05d $i).jpg" $S/$(printf %05d $j).jpg; j=$((j+1)); done
 "$PY" "$GAB" $S "$T/bagian-$N.mp4" 24 && cp $O/$(printf %05d $P).jpg "$T/bagian-$N.jpg"; rm -rf $S; echo "bagian $N selesai"; done

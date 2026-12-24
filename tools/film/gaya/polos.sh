#!/bin/bash
# polos.sh OUT l|p [PROCESSES]  -> all frames of the film without the numbers that come from the data (1280x720 or 720x1280),
# in OUT/00000.jpg ... with OUT/NNNNN.json (camera, places of the numbers) and OUT/NNNNN.pbm (shape of the runners). Frames that exist are kept.
# The film for the dashboard stops at the white screen: the real page takes over there. Next step: data_angka.py
cd "$(dirname "$0")"; O=$1; N=${3:-4}; W=1280; H=720; [ "$2" = p ] && W=720 && H=1280; F=1409; mkdir -p "$O"
for ((k=0;k<N;k++)); do ( L=(); i=0; for ((a=0;a<F;a+=6)); do b=$((a+6)); ((b>F)) && b=$F; ((i%N==k)) && L+=("r:$a:$b:1"); i=$((i+1)); done
 POLOS=1 nice -n 10 node film48d.js "${HTML:-../c.html}" $W $H "$O" "${L[@]}" > "$O/log$k.txt" 2>&1 ) & done; wait
echo "$(ls "$O" | grep -c '^[0-9]*\.jpg$') dari $F gambar"; grep -h "GAGAL\|ERR" "$O"/log*.txt | head

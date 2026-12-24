#!/bin/bash
# lih4.sh COLS t1 t2 ... -> renders the times in two processes, contact sheet t4.png
cd "$(dirname "$0")"; C=$1; shift; rm -rf n4; A=(); B=(); i=0; for t in "$@"; do if ((i%2)); then B+=($t); else A+=($t); fi; i=$((i+1)); done
node --check film4.js || exit 1
timeout 115 node film48d.js ../c.html 960 540 n4 ${A[@]} 2>&1 | grep -E "ERR|LOG|GAGAL" | grep -v stall & [ -n "$B" ] && timeout 115 node film48d.js ../c.html 960 540 n4 ${B[@]} 2>&1 | grep -E "ERR|LOG|GAGAL" | grep -v stall & wait
python lembar.py $C n4/*.jpg && mv t.png t4.png

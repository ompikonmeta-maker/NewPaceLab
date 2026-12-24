#!/bin/bash
# sk.sh OUT W H "names for the road" ["KM:names" ...]
cd "$(dirname "$0")"; O=$1; W=$2; H=$3; shift 3; mkdir -p $O
[ -n "$1" ] && (timeout 112 node sketsa48.js ../c.html $W $H $O $1 2>&1 | grep -v stall) &
shift; for q in "$@"; do (KM=${q%%:*} timeout 112 node sketsa48.js ../c.html $W $H $O ${q#*:} 2>&1 | grep -v stall) & done; wait

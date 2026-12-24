#!/bin/bash
cd "$(dirname "$0")"; mkdir -p kl; R="node sketsa48.js ../c.html 960 540 kl"; A=$(date +%s)
(KM=17.5 $R "ras@-1.2:1.85:24#1/2") & (KM=17.5 $R "ras@-1.2:1.85:24#2/2") & (KM=33 $R "pra@-1.1:1.9:24#1/2") & (KM=33 $R "pra@-1.1:1.9:24#2/2") & wait
$R "rsi@0:3.1:24#1/2" & $R "rsi@0:3.1:24#2/2" & $R "bdr@0:4:24#1/2" & $R "bdr@0:4:24#2/2" & wait
echo "SELESAI $(( $(date +%s)-A )) dtk"

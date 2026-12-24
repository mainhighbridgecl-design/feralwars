#!/bin/bash
cd /tmp/mc; H=/home/claude/gatos-vs-perros/herramientas; T="python3 $H/maine_coon_boceto/tomas.py varias"
for q in heroe quieto rugido tierno; do python3 $H/maine_coon.py M/$q.glb --pose=$q --luz=90 | tail -1; done
$T 1600x2240 plus L_ poster
$T 1016x1296 plus L_ quieto espalda furia
$T 840x840 plus L_ cara leon mantita mandoble cascabel ovillo patas trenza
$T 2304x860 plus L_ tierno
$T 2304x800 plus L_ hoy

echo FIN

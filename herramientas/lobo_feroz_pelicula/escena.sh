#!/bin/bash
# escena.sh <json> WxH [compat|plus]
cd /tmp/lobo; R="--rendering-method gl_compatibility --rendering-driver opengl3"; [ "$3" = plus ] && R="--rendering-method forward_plus --rendering-driver vulkan"
P=/tmp/lobo; [ "$3" = plus ] && P=/tmp/lobo_plus
timeout ${T:-560} xvfb-run -a -s "-screen 0 3000x3000x24" /tmp/godot472/Godot_v4.7.2-stable_linux.x86_64 --path $P $R --resolution $2 -s /tmp/lobo/escena.gd -- $1 > /tmp/lobo/escena_$$.txt 2>&1; grep -E "SCRIPT|Parse|listo|Vulkan|ERROR" /tmp/lobo/escena_$$.txt | head -6

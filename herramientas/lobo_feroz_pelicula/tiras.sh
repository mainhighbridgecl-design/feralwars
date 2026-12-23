#!/bin/bash
# tiras.sh "sal.jpg Clip a:b:n cam" "..." : varias tiras, dos a la vez
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'python3 /tmp/lobo/tira.py {}'

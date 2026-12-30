#!/bin/bash
# ver.sh pose salida "cámara"...: arma la pose y le saca fotos rápidas
cd "$(dirname "$0")"; python3 arma.py ${LUZ:-30} $1 && python3 ver.py "$@" 2>/dev/null

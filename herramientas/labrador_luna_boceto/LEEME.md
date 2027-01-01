# Boceto del Labrador nuevo (macho), «corazón de luna»

Todo se dibuja aquí, sin Godot y solo con numpy y PIL (más `gcc`, que usa `foto.py`). El Labrador que está en el juego (`labrador.py`) no se toca: este es otro, desde cero.

| Archivo | Qué hace |
|---|---|
| `../labrador_luna.py` | su cuerpo, su cara, el pelo corto, la cola y los tres pelajes (`PELAJES`) |
| `../labrador_luna_ropa.py` | la ropa y las armas de Brujo, Chamán y Rastreador, en los colores de siempre (`pal`); las otras rarezas se hacen si el diseño gusta |
| `../labrador_luna_poses.py` | las posturas, las caras, los efectos y el cachorro fantasma |
| `cerro.py` | el escenario: la luna mordida, el pueblo, los hoyos y lo que ha desenterrado |
| `arma.py`, `tomas.py`, `poster.py`, `lamina.py`, `ver.py`, `v.sh`, `mira.sh` | arman cada postura, sacan las fotos y juntan el póster y las láminas |

    python3 arma.py 70 $(python3 tomas.py lista)      # unos 25 segundos por postura, de a cuatro
    python3 poster.py 1 ; python3 tomas.py 1 ; python3 lamina.py carpeta_de_salida

Para mirar rápido: `./v.sh brujo v "12:3:7:0,1.33,0"`, `./mira.sh caras "f_calma 6:0:5.4:0,2.1,0:22"` y `python3 tomas.py .42 cara hechiza` (deja una tira en `/tmp/labrador/tira.jpg`). El fondo queda guardado: al tocar `cerro.py`, borrar `/tmp/labrador/M/cima*` y `lejos*`. `ant_hoy` es el Labrador del juego, sacado de su `modelo.glb`.

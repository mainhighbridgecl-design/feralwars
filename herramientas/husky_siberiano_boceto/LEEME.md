# Boceto del Husky siberiano macho, «corazón de aurora»

Todo se dibuja aquí, sin Godot y solo con numpy y PIL (más `gcc`, que usa `foto.py`).

| Archivo | Qué hace |
|---|---|
| `../husky_siberiano.py` | su cuerpo, su cara, sus seis ojos, el pelaje y la cola |
| `../husky_siberiano_ropa.py` | la ropa y las armas de sus tres clases, Don Tronco y los colores de las cuatro rarezas (`pal`) |
| `../husky_siberiano_poses.py` | las posturas, las caras y los efectos |
| `norte.py` | el escenario: la aurora, la cordillera, el lago congelado, los pinos y el trineo viejo |
| `vecino.py` | el Maine Coon del juego con sus ojos, para comparar tamaños |
| `ant_quieto` | el Husky de la primera versión, para comparar: se arma con `python3 arma.py 70 quieto` en una copia del commit `4afb309b` y se guarda como `/tmp/husky/M/ant_quieto.npz` |
| `arma.py`, `tomas.py`, `poster.py`, `lamina.py`, `ver.py`, `v.sh` | arman cada postura, sacan las fotos y juntan el póster y las dos láminas |

    python3 arma.py 70 $(python3 tomas.py lista)      # unos 25 segundos por postura, de a cuatro; mejor en tandas de ocho
    python3 poster.py 1 ; python3 tomas.py 1 ; python3 lamina.py carpeta_de_salida

Para mirar rápido: `./v.sh quieto v "12:3:7:0,1.33,0"` y `python3 tomas.py .42 cara tajo` (deja una tira en `/tmp/husky/tira.jpg`). El fondo queda guardado: al tocar `norte.py`, borrar `/tmp/husky/M/claro*` y `lejos*`.

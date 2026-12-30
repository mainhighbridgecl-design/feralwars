# Boceto de la Golden Retriever hembra, «corazón de primavera»

Todo se dibuja aquí, sin Godot y solo con numpy y PIL (más `gcc`, que usa `foto.py`).

| Archivo | Qué hace |
|---|---|
| `../golden_retriever_hembra.py` | su cuerpo, su cara, sus seis ojos, el pelaje y la cola |
| `../golden_retriever_hembra_ropa.py` | la ropa y las armas de sus tres clases, las flores, el abejorro y los colores de las cuatro rarezas (`pal`) |
| `../golden_retriever_hembra_poses.py` | las posturas, las caras y los efectos (el corazón de enredadera, la ronda de flores, el hoyo) |
| `jardin.py` | el escenario: campos a rayas, cordillera, arcoíris, aromos, cerca y los montones de tierra |
| `arma.py`, `tomas.py`, `poster.py`, `lamina.py`, `ver.py` | arman cada postura, sacan las fotos y juntan el póster y las dos láminas |

    python3 arma.py 60 $(python3 tomas.py lista)      # unos 18 segundos por postura, de a cuatro; mejor en tandas de seis
    python3 poster.py 1 ; python3 tomas.py 1 ; python3 lamina.py carpeta_de_salida

Para mirar rápido: `python3 ver.py guardiana 12:4:6.6:0,1.1,0 --o=v.jpg` y `python3 tomas.py .42 cara cola` (deja una tira en `/tmp/golden_hembra/tira.jpg`). El fondo queda guardado: al tocar `jardin.py`, borrar `/tmp/golden_hembra/M/jardin*` y `lejos*`.

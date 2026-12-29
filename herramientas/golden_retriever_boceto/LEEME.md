# Boceto del Golden Retriever, «corazón de sol»

Todo se dibuja aquí, sin Godot y solo con numpy y PIL (más `gcc`, que usa `foto.py`).

| Archivo | Qué hace |
|---|---|
| `../golden_retriever.py` | el cuerpo, la cara, el pelaje, la cola y las posturas de cada clase |
| `../golden_retriever_ropa.py` | la ropa y las armas de sus tres clases, y los colores de las cuatro rarezas (`pal`) |
| `../golden_retriever_poses.py` | las posturas del póster y la lámina, las caras y los efectos (pez de agua, patitas verdes, el primer palo) |
| `../chapas.py` | chapas, ribetes, relieves y paños pegados a una superficie. Hace lo de `placas.py` sin shapely |
| `../golden_retriever_ojos.py` | los cinco ojos de botón (`ORDEN`, `OJOS`). Cuál trae puesto lo dice `ESTILO` en `golden_retriever.py`; una postura lo cambia con `gesto=dict(estilo='sol')` |
| `ojos.py` | la lámina de los cinco ojos, de cerca, de lejos y con cada emoción |
| `orilla.py` | el lago: cerros, agua, juncos, nenúfares, muelle y sauces |
| `gato.py` | lee el Maine Coon del juego de su `.glb` (con piel) para ponerlos de a dos |

    python3 arma.py 60 quieto guardian rastreador solo hoy gato     # unos 10 segundos por postura, de a cuatro
    python3 arma.py 60 heroe sana desarmado aguanta apunta secreto juega contento curioso preocupado decidido
    python3 arma.py 60 ch_normal ch_epico ch_legendario gu_normal gu_epico gu_legendario ra_normal ra_epico ra_legendario
    python3 arma.py 60 $(for e in grande chiquito ovalado sol clasico; do for c in quieto contento curioso preocupado decidido; do echo o_${e}_$c; done; done)
    python3 poster.py 1 ; python3 tomas.py 1 ; python3 lamina.py carpeta_de_salida ; python3 ojos.py ojos.jpg

Para mirar rápido: `python3 ver.py guardian 12:4:7.6:0,1.1,0 190:8:7.6:0,1.1,0 --o=v.jpg` y `python3 tomas.py .42 cara cola` (deja una tira en `/tmp/golden_boceto/tira.jpg`). El fondo queda guardado: al tocar `orilla.py`, borrar `/tmp/golden_boceto/M/orilla*`.

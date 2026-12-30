# Boceto de la Angora (ella), corazón de bailarina

Aprendió a bailar mirando a la muñequita de una caja de música. La caja enmudeció y ella baila en su lugar. Por eso lleva la llave de cuerda en la espalda, que es a ella lo que la primera pluma es a él: va en las tres clases.

| Clase | Quién es | Lo que lleva |
|---|---|---|
| Clériga | la bailarina de la caja | tutú largo de ocho pétalos, tiara, cayado de carrusel |
| Maga | mitad cisne de hielo, mitad pájaro de fuego | tutú de plato, un ala en cada brazo, sombrerito en el moño, bastón de clave de sol |
| Arquera | ninfa del bosque | corsé de hojas, falda de pétalos, un ruiseñor en el moño, arco que es arpa y carcaj que es zampoña |

El modelo está en `../angora_hembra.py` (cuerpo, cara y pelaje) y `../angora_hembra_ropa.py` (ropa). Usa el esqueleto y las animaciones de él: `angora_hembra` cambia colores, medidas y peinado, y por eso **se importa antes que `angora`**, en su propio proceso.

## Cómo se rehace

```bash
cd herramientas/angora_hembra_boceto
python3 poses.py /tmp/x.jpg cleriga:0:150 maga:0:150        # mirar posturas, unos segundos cada una (la primera vez arma la gata: 2 minutos)
python3 poster.py 1.0                                        # la foto del póster
python3 tomas.py 1.0                                         # todas las de la lámina (tomas.py .5 d_tiara solo = de prueba y a la mitad)
python3 lamina.py /tmp/salida                                # pone los títulos y arma las dos imágenes
```

- `comun.py`: arma la gata una sola vez, la viste de una clase y la pone en una postura.
- `poses.py`: las posturas (las mismas medidas que `angora_clips.py`) y lo que sale de ella: notas, llave de luz, alas de fuego y de hielo.
- `caja.py`: la caja de música por dentro, con tres espejos. `por_el_espejo()` pone cada mundo para que la cámara lo vea centrado en su marco.
- `cuarto.py`: su historia, de noche, con la caja chica.
- Faltan en la carpeta y se hacen aparte: `el_clerigo`, `el_mago`, `el_arquero` y `el_solo` (él, hoy) y `gato_solo`, `gato_vestido` (el Maine Coon, de `mastin_tibetano_boceto/arma.py`).

## Lo que se aprendió

- Una cosa que se cierra sobre sí misma (una tiara) va sobre una curva suavizada de la frente, no sobre cada carita: si no, los arcos salen torcidos.
- `loft` con el corte casi paralelo al camino queda dado vuelta, y la luz horneada lo deja gris oscuro. Le pasó al ruiseñor.
- Al sacarle la barbita a él se ve el paladar por fuera: hay que correr hacia adentro lo oscuro de la boca (`BOCA_X`, `PALADAR`, `GARGANTA`, `COMISURA` en `angora_vivo.py`).
- Los brazos estirados muestran el ala solo si el codo apunta hacia abajo; con el codo atrás, el ala queda de canto.
- Con la gata armada en la memoria no alcanza para una foto de 1600 x 2240: `poster.py` guarda primero las capas y saca la foto en otro proceso.

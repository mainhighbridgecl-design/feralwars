# Angora (clérigo con bastón), él y ella: cómo se hizo

El primero que nace clérigo. Estado al 30-dic-2026: modelo, 61 animaciones, 15 habilidades, 83 sonidos entre los dos, retratos y colores para elegir. En `main` y prendido desde el 30-dic-2026, con el sí de Rober. De Mago y de Arquero sigue de vóxeles.

## Qué es

- Personaje jugable, sin adjetivo. Id `angora` (modelos `gato_angora` y `gato_angora_hembra`). Porte: él 1,90 bloques y ella 1,80.
- Es el segundo diseño. El primero, el de la rama cuenta-b, no le gustó a Rober, y el 30-dic-2026 eligió quedarse con este y descartar el otro. De aquel quedaron el gato blanco de ojos dispares, las plumas y el bastón.
- Los dos salen de los jardines de tulipanes de Ankara, la tierra de la raza. Él: caftán azul, diadema con un tulipán de plumas, alas de plumas como capa y un cayado con una lámpara de vidrios de colores. Ella: vestido rosado en forma de tulipán, corona de tulipán y un bastón con un tulipán de vidrio.
- El ojo del lado del bastón es azul y el otro ámbar, como en los Angora blancos de verdad. Los dos con la forma y el tamaño de los del Bobtail.
- Lo que hace si lo dejan solo: se peina la cola, él mira la polilla que da vueltas en su lámpara y ella gira para ver volar la falda.
- Sin equipo no lleva nada.

## Archivos (herramientas/)

| Archivo | Qué hace |
|---|---|
| `angora2_cuerpo.py` | medidas, pelo blanco, gola, cola de pluma y ojos dispares |
| `angora2_ropa.py` | la ropa de los dos, las alas, los bastones y las telas que se doblan |
| `angora2_vivo.py`, `angora2_huesos.py` | ranuras y rarezas; el movimiento propio: alas, falda, cola que no toca el piso y bastón que no toca la cara |
| `angora2_clips.py`, `angora2_pelea.py`, `angora2_gestos.py` | los 61 movimientos |
| `angora2_milagros.py` | las piezas y los tiempos de las 15 habilidades |
| `angora2_sonidos.py` | 83 sonidos (`ang_` él y milagros, `anga_` ella) y `SUENA` |
| `angora2_choques.py` | busca bastón, lámpara y alas metidos en el cuerpo |
| `angora2_tonos.py`, `angora2_juego.py` | colores para elegir; modelo.glb, efectos.glb y datos.json |
| `angora2_pelicula/` | el jardín de tulipanes, escenas, música, montaje, láminas y retrato |

El `2` es porque los `angora_*.py` de cuenta-b son del primer diseño.

## Lo que costó

- **Piernas que no estaban:** la falda larga guardaba la piel de las piernas y, al saltar, las babuchas quedaban flotando. Van unos bombachos finos (`bombachos`) del color de la tela principal: si al correr la rodilla roza la falda, no se nota.
- **La suela tiesa** se hundía en el piso al levantar el talón. La babucha se dobla entre el pie y los dedos (`blandas` de `BabuchaP`).
- **La cabeza del bastón** (cayado, lámpara o tulipán) se metía en la cara. `Cuerpo.empuje` la aparta entera de la cabeza, no solo el palo. Donde queda parado solo, la mano lo toma con `agarra` y sale por afuera.
- **La cola larguísima:** `suelo` alto en toda la cadena, y al levantarse da la vuelta por el costado (`_levanta`): si no, pasaba por debajo del piso.
- **La polilla de la lámpara** le tapaba los dos ojos al posarse en la nariz: posada va a la mitad de tamaño.
- **Luces lavadas:** los domos y columnas de luz tapaban al gato de blanco. Se ven solo por el borde (`magia_borde.gdshader`, y `_velo` en la película).
- **Tela principal y plumas** cambian juntas con la rareza (`papeles` en `angora2_juego.py`). El legendario no cambia de color: lo distinguen el vitral de la cabeza y las alas de luz.

## En el juego

- `juego3d/habilidades/recetas_angora_clerigo.gd` es `angora2_milagros.py` pasado al juego. Cada uno tiene su `efectos.glb`: él en azules y ella en rosados.
- `ataque_basico.gd` pide el tiro (`tiro`), `lanzador.gd` la carga (`cargar`) y `recetas.gd` las 15 habilidades. Todos preguntan `es_el`: solo de Clérigo y con esqueleto.
- `datos.json` trae `clavado`: los movimientos en que el bastón queda fuera de la mano. El exportador lo mide solo.
- Prueba: `pruebas/gato_angora.tscn` y `gato_angora_hembra.tscn`. `DISPAROS=/carpeta CUALES="juicio"` saca fotos.

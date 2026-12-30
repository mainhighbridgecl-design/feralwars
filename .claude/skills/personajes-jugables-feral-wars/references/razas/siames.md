# Siamés (monje con puños), él y ella: cómo se hizo

El primero que nace monje. Estado al 30-dic-2026: modelo, 58 animaciones, 15 habilidades, 44 sonidos cada uno, retratos y colores para elegir. En `main` y prendido desde el 30-dic-2026, con el sí de Rober. De Samurái y de Clérigo sigue de vóxeles.

## Qué es

- Personaje jugable, sin adjetivo. Id `siames` (modelos `gato_siames` y `gato_siames_hembra`). Porte: él 1,90 bloques y ella 1,80.
- Los dos salen del Templo de Oro de Siam, la tierra de la raza. Él: tiara en forma de torre, collar ancho, hombreras de llamas, tapiz con el templo en la espalda y puños de elefante. Ella: jazmines, chal, una cola de pavo real en la espalda y abanicos de pluma de acero en las manos.
- La cola va quebrada en la punta, con anillos que por eso no se le caen: es el cuento de la raza.
- Lo que hace si lo dejan solo también sale de ahí: conversa sin parar (el siamés es el gato que más habla), parte un coco de un codazo y saluda a su maestro.
- Sin equipo no lleva nada.

## Archivos (herramientas/)

| Archivo | Qué hace |
|---|---|
| `siames_cuerpo.py` | medidas, pelo crema y puntos (cara, orejas, patas y cola), ojos zafiro, cola quebrada |
| `siames_ropa.py` | la ropa de los dos, bordados y puños |
| `siames_vivo.py` | ranuras, rarezas, formas para elegir |
| `siames_clips.py` | los golpes de boxeo tailandés, las 15 habilidades y sus gestos propios |
| `siames_trucos.py`, `siames_siluetas.py` | efectos: elefantes, naga de tres cabezas, loto, abanico de manos |
| `siames_sonidos.py` | 44 sonidos por personaje y `SUENA` |
| `siames_choques.py` | busca puños y manos cruzados |
| `siames_tonos.py`, `siames_juego.py` | colores para elegir; modelo.glb, efectos.glb y datos.json |
| `siames_pelicula/` | el templo al atardecer, escenas, música, montaje, láminas y retrato |

Van encima de los `monje_*.py`, los `negro_*.py`, los `mau_*.py` y los `esfinge*.py`.

## Que no sea el mismo monje dos veces

- El gato negro monje pega con puño y palma. El Siamés pega con ocho armas: puño, codo, rodilla y patada de cada lado. La silueta de cada golpe es distinta y la guardia va alta.
- Las mismas quince habilidades, otra imagen: Puño del dragón es la naga del templo; Mil palmas, los mil brazos de la estatua; Tornado, la trompa de un elefante de aire.
- Oro para los puños, blanco para el viento y azul zafiro para el chi.

## Lo que costó

- **Pantalón de tela lisa:** se veía como dos bolsas azules. Con rombos de oro al tresbolillo, un galón al costado y pétalos en el puño se lee como seda bordada. Los bordados siguen los pliegues (`bordados`).
- **El pelo crema** se veía gris: subir los tonos claros y dejar solo los más oscuros como estaban.
- **Puños grandes:** los gestos que vienen del ladrón van con los brazos más abiertos (`abre`, `ABRE`). El puño siempre toca su propia muñeca: `siames_choques.py` no cuenta el brazo del mismo lado.
- **Bombachos gordos:** arrodillado, la tela se hundía en el piso. `alza` sube la cadera.
- **Puntos y pelo** se separan por lo claros que son (`CORTE`, .40 en él y .46 en ella). El pelo claro casi no tiene cantos más claros que él: `medidos` toma el 4 % más claro si no encuentra. Si no, `datos.json` sale con NaN y el juego no lo lee.

## En el juego

- `Vivo.CLASES["monje"]` es la clase prestada del Maine Coon. El Siamés es monje de siempre, así que no la usa: `montar` y `con_retrato` lo saben por `Clases.de_siempre`.
- `PROPIO`: `punos` dice que pelea con las manos (cuenta como armado, con puños puestos o sin ellos). Los gestos «_libre» y los zarpazos son los mismos de siempre.
- `juego3d/habilidades/recetas_siames.gd` es `siames_trucos.py` pasado al juego.
- Prueba: `pruebas/gato_siames.tscn` y `gato_siames_hembra.tscn`. `DISPAROS=/carpeta CUALES="codazo"` saca fotos.
- Ojos cerrados: con ojos tan grandes, la pupila y su brillo se asomaban por encima del párpado al reír y al dormir. `parpadea()` (siames_clips.py) levanta el párpado un 3,5 % al bajar. No achicar la pupila: al abrir los ojos dejaba un cuadro con los ojos en blanco. Mirar cuadro a cuadro Risa, Orgullo y Dormido.

# Los tres cantos (V10)

`lumisan_song_vfx.gd` tiene las funciones del V9; el trabajo lo hace `lumisan/cantos/cantos.gd`. Solo dibuja: quién lo recibe y cuánto lo decide el juego.

| Función | Qué hace |
|---|---|
| `start_song(canto, ancla, radio, segundos)` | Abre la zona. El ancla es la mascota en el suelo; la zona la sigue sin girar ni estirarse con ella. |
| `pulse_at(posición, nodo)` | Lo que recibe un aliado. La posición es la de sus pies. Con el nodo, el efecto lo acompaña si se mueve. |
| `stop_song()` | Cierra el canto. La zona se va en 0,65 s; `stop_song(true)` la saca ya. |
| `set_recipients(nodos)` | Nuevo. A quiénes marcarles los pies ahora. |
| `active_song()`, `active_pulse_count()`, `requested_radius()`, `elapsed()` | Consultas. |

Opcional:

- `singer`: el nodo de donde salen las notas (`lumisan.boca`).
- `ground_height`: `func(x, z) -> float` con la altura del suelo. Con eso la zona se acuesta sobre el relieve.
- `calidad`: 0 completa, 3 celulares viejos.
- Señales `nota(indice, midi, largo)` y `compas(numero)`: para mover otra cosa con la música.

Si cambia una melodía, hay que cambiar también la lista `MELODIA` de `cantos.gd`: es la que dibuja las notas, mueve la boca y corre la aguja.

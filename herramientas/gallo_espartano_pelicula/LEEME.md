# Cómo se filmó el Gallo espartano

Se corren desde /tmp/gallo (ahí van también los .glb, en M/, y las letras Cinzel, en fuentes/). Sirven de base para el video de otro mob.

- `taller.py` deja el modelo en memoria y `haz.sh Clip,Clip` hornea solo esos clips.
- `camaras.py`, `trozo.py` y `muestra.py`: pruebas rápidas antes de filmar (la misma pose con varias cámaras, una acción, la película cada tantos cuadros).
- `guion.py` es la lista de tomas; `pelicula.gd` las filma (gallo, tropa, zorro de paja, cámara y luces); `filma.sh g0` y `filma.sh g1` corren a la vez.
- `tema_gallo.py` compone la música y `armar.py` junta cuadros, títulos, sonidos y música.
- `cuadro.py` y `laminaposes.py`: la lámina de animaciones. `escena.gd`, `heroe.py`, `detalles.py` y `lamina.py`: el póster y la lámina del diseño. `familia.py` y `rotula.py`: la foto junto a los demás.

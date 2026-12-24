# Cómo se filmó el Lobo feroz

Se corren desde /tmp/lobo (ahí van también los .glb, en M/, y las letras Cinzel, en fuentes/). Sirven de base para el video de otro mob.

- `taller.py` deja el modelo en memoria y `haz.sh Clip,Clip` (o `todos`) hornea solo esos clips; `haz.sh medir:Clip` dice qué no alcanza la mano. `codos.py` busca codos y rodillas que dan la vuelta, `mira.py` y `nodo.py` siguen una pieza.
- `pasos.py` (la misma cámara, varios segundos de una acción), `toma.py` (cuadros tal como salen en la película), `camaras.py`, `trozo.py`, `muestra.py`, `una.py`: pruebas rápidas antes de filmar; con LOBO=M/lobo.glb sirven con un modelo de pocos clips. `extra.py` da el muñeco, la luz y el viento de una toma. `rollo.py` mira lo ya filmado.
- `guion.py` es la lista de tomas; `pelicula.gd` las filma (lobo, leñador con todo lo que le pasa, el globo de historieta del juego, casas de fondo, luna, nevada, cámara y luces); `filma.sh g0` y `filma.sh g1` corren a la vez, con LP_NUM_THREADS=1. Si se corta, se retoma poniendo «desde» en g0.json y g1.json.
- `tema_lobo.py` compone la música y `armar.py` junta cuadros, títulos, sonidos y música (`--solo-audio --niveles` muestra el volumen de cada toma sin tocar el video). Para no codificar dos veces: `PRE=veryfast CRF=14 armar.py maestro.mp4` y de ahí la copia liviana (`-preset slow -tune animation -crf 30`). `corto.py` arma un video corto solo con las acciones que cambiaron.
- `cuadro.py` y `laminaposes.py`: la lámina de animaciones. `escena.gd`, `heroe.py`, `detalles.py` y `lamina.py`: el póster y la lámina del diseño. `familia.py`: la foto junto a los demás.
- `prueba_visor.gd` y `visor.sh`: abren el visor del paquete, corren el combate completo y sacan fotos de cada acción.

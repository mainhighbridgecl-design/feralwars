# Filmar un personaje jugable dentro del juego (Maine Coon)

La película se hace con el juego entero, sin servidor: nada de escenarios aparte. Todo corre desde /tmp/peli (copiar ahí estos archivos; `corre.sh` va en /tmp/mc3).

- `peli.gd` maneja el juego con un guion en JSON: dónde, a qué hora, con qué ropa, y una lista de cosas [segundo, orden, ...]: `ve`, `a`, `salta`, `pega`, `caza`, `hab`, `emo`, `siente`, `duele`, `vida`, `ko`, `levanta`, `estado`, `ropa`, `monta`, `bicho` (un monstruo de verdad), `trae`, `saca`, `amigo` (otro jugador), `cine` (cámara libre: giro, alto, distancia, altura, lente, cuánto demora), `cineR` (lo mismo, contado desde hacia dónde mira él), `juego` (la cámara del juego).
- `escenas.py` escribe los guiones. `lugares` en un guion saca fotos de varios puntos del mapa, para elegir dónde filmar.
- `reloj.c` (gcc -O2 -shared -fPIC -o reloj.so reloj.c -ldl) cambia el reloj de la máquina por el de la película: filmando a 1 cuadro por segundo, un aturdimiento de 1 s duraría 1 cuadro.
- `muestra.sh guion.json "0.5,1.2" columnas salida.jpg 640x360`: fotos sueltas antes de filmar. `filma.sh escena escena...`: graba 1280x720 con el sonido del juego. Dos colas a la vez con HILOS=1 rinden unos 2 cuadros por segundo.
- `monta.py salida.mp4` une todo: rótulos, fundidos, música del juego que se agacha cuando suena algo, y -14 LUFS. Un cuadro magenta marca dónde empieza cada escena.

- `laminas.py`: las dos láminas (lo que siente y las 15 habilidades) salen de los mismos cuadros.
- Antes de filmar, un `override.cfg` en la raíz del proyecto con `[editor]` y `movie_writer/video_quality=0.94` (está fuera de git); borrarlo después.

Cosas que hacen perder tiempo: el clima cambia cada 4 minutos de reloj (peli.gd lo deja fijo); en el Pantano Pulga una bruma verde tapa al jugador; dos Godot a la vez echan a perder el caché de shaders (cada uno lleva su XDG_DATA_HOME); la malla de lejos aparece un instante si la cámara salta.

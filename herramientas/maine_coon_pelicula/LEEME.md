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

## Antes y ahora, lado a lado

Sirve para mostrar un arreglo del modelo o de la animación.

1. El .glb viejo se deja en `_prueba/antes/modelo.glb` (está fuera de git) y se importa. En el guion, `"modelo": "res://_prueba/antes/modelo.glb"` lo hace pasar por el del juego.
2. `compara.py` escribe cada escena dos veces, `c_<escena>_a` y `c_<escena>_n`. La orden `gesto` hace el movimiento de una habilidad sin sus luces, que tapan justo lo que se quiere ver, y `proxima` aleja la próxima gracia para que se quede quieto. A 60 cuadros por segundo se ve a la mitad de la velocidad.
3. `--write-movie` no hace caso de `--resolution`: el tamaño va en `override.cfg` (`[display]` y `window/size/window_width_override=640`, `window_height_override=720`).
4. `filma2.sh c_hombro_a c_golpes_a ...`: dos colas, una con los viejos y otra con los nuevos. 1.200 cuadros por versión tardan 13 minutos.
5. `lado.py escena 0.2,0.4,... salida.jpg` pone los dos arriba y abajo en esos segundos, para elegir dónde parar.
6. `ab.py` tiene los rótulos y las pausas con su círculo (rojo donde se atravesaba, verde donde quedó) y `monta_ab.py salida.mp4` lo une.

## El video sin nada puesto

`escenas_sin.py` escribe los guiones (`"ropa": "0000S"`: una letra por parte, 0 = nada), se filman con `filma.sh` y `monta_sin.py salida.mp4` los une. La orden `ropa` cambia lo que lleva puesto en medio de la escena.

## El porte (25-dic-2026)

`escenas_porte.py` y `monta_porte.py salida.mp4`: el Maine Coon al lado de los otros gatos, antes y ahora con la cámara del juego, por la puerta de la ciudad y con un jefe. En un guion, `"porte": 1.0` lo filma del tamaño de antes (Vivo.portes). `lamina_porte.py salida.jpg` arma la lámina.

## Los colores (25-dic-2026)

- `pantalla.gd` filma la pantalla de personalizar usándola de verdad: un dedo que va a cada botón y toca, con los mismos toques que manda el celular (`filma_pantalla.sh escena`). Así de paso se prueba que todo se pueda tocar. `["azar", 141]` deja fija la semilla para que «Al azar» saque siempre el mismo gato.
- `escenas_tonos.py` escribe los guiones y `monta_tonos.py salida.mp4` los une. En `peli.gd`, `"tonos": [pelaje, rayas, modelo, ojos]` en el guion pinta al jugador, la orden `tonos` se los cambia en medio de la escena, y el último dato de `amigo` pinta a los demás.
- `tonos.gd` saca muchas fotos de estudio en una sola hoja, con la luz del juego y sin fondo (PLAN = json, SALIDA = png). `lamina_tonos.py --planes` escribe los planes y `lamina_tonos.py salida.jpg` arma la lámina.
- De espaldas y al sol: que corra hacia donde caen las sombras (en `lugar` 543, 275, `mira` 330 y `hora` .27). Contra el sol los colores del pelo se apagan.

## Más rasgos y la peluquería (25-dic-2026)

- `escenas_rasgos.py` escribe los guiones y `monta_rasgos.py salida.mp4` los une. `rg_pantalla` se filma con `filma_pantalla.sh`; las demás, con `filma.sh`.
- `dedo.gd` es el dedo que toca de verdad, ahora también dentro del juego: en un guion de `peli.gd`, `["toca", "hablar"]`, `["toca", "pestana", i]`, `["toca", "op", k]` y `["toca", "pagar"]`. Con `"muestra": ["Aventura"]` se ve el botón de hablar, y la orden `sin_hud` lo saca junto con el dedo.
- Órdenes de la peluquería: `fija` (cámara clavada, en las medidas del puesto: la calle queda hacia +z), `puesto` (en qué segundo de su vida va el gato gigante; a los 12 abre el ojo), `rulo` (una emoción de Rulo) y `saluda`. La orden `tonos` y el último dato de `amigo` llevan los ocho rasgos.
- El sol le da de frente al puesto con `"hora": .305` y pocas nubes (`"nubes": .08`). A las .20 y de noche los colores del pelo se apagan.
- `lamina_rasgos.py --planes` y `lamina_rasgos.py salida.jpg` arman la lámina.
- Para comparar el modelo nuevo con el de antes en fotos fijas: `tonos.gd` con `"modelo": "res://_prueba/antes"` (ahí van el modelo.glb y el datos.json viejos).

Las carpetas `casa_*` que usa cada Godot pesan 110 MB: dos alcanzan (`CASA=0` y `CASA=1`). Una por escena llenó el disco.

## La hembra (25-dic-2026)

`escenas_hembra.py` escribe sus guiones (h_* para filmar, f_* para fotos), `monta_hembra.py ataques|vida salida.mp4` une los dos videos y `lamina_hembra.py quien|ataques|siente salida.jpg` arma las tres láminas. En el juego está apagada: `peli.gd` la prende solo si el guion dice `"sexo": "hembra"` o `"hembras": true`. Cuatro colas a la vez con `HILOS=1` rinden unos 4 cuadros por segundo en 4 núcleos.

Para que las fotos de espaldas no salgan oscuras: en la plaza, a la hora 0,15, el sol viene de atrás de la cámara cuando ella mira hacia +z (`"mira": 0`).

# Espectro por elemento

> **Versión 2 (la buena): `espectro2.py`.** La primera versión (`elementos.py`) solo recoloreaba y el usuario la rechazó:
> "todo parece rayo", "los pintaste nomás". En la v2 cada espectro está HECHO de su elemento:
> lava en las grietas y llamas (Fuego), cuerpo mojado que gotea y charco (Agua), cristales, carámbanos y escarcha (Hielo),
> corteza, musgo, ramas, hojas, flores y enredaderas (Naturaleza), halo, rayos de sol y oro (Luz),
> cuernos, grietas rojas, sangre, cadenas y sello (Oscuridad), jirones fantasmales y ectoplasma (Sin elemento).
> Los efectos (orbe, golpe, drenaje, foco, prisión, esquirlas) ya no siguen los trazos del rayo.
>
> ```
> python3 espectro2.py <carpeta con Espectro.glb y Demo.glb> <salida> [Elemento ...]
> VARIANTES=<salida> python3 cerca.py Fuego cerca_fuego.png        # 6 vistas de un elemento
> VARIANTES=<salida> ORIGINAL=<carpeta original> python3 laminas2.py  # frente, de cerca y ataques
> VARIANTES=<salida> SALIDA=<carpeta> python3 video2.py Fuego Agua    # video corto de habilidades
> ```
> Nodos nuevos que agrega: `Suelo` (adorno bajo el espectro), `Goteo_<pieza>` (puntas de donde caen gotas/hojas/nieve)
> y `Gota0..N` (lo que cae; lo mueve el script en Godot). Los nodos y clips originales quedan iguales (validar.py).

Genera las versiones por elemento del **Espectro de Tormenta** (modelo GLB por piezas con 15 clips, hecho fuera de este repo) sin tocar la geometría del cuerpo ni las animaciones.

| Elemento | Nombre | Orbe | Estado del toque |
|---|---|---|---|
| Eléctrico (original) | Espectro de Tormenta | Orbe de tormenta | Congelado |
| Fuego | Espectro de Brasas | Orbe de brasas | Calcinado |
| Agua | Espectro de la Marea | Orbe de la marea | Ahogado |
| Hielo | Espectro de Escarcha | Orbe de escarcha | Congelado |
| Naturaleza | Espectro del Bosque | Orbe de esporas | Enraizado |
| Luz | Espectro del Alba | Orbe solar | Cegado |
| Oscuridad | Espectro Carmesí | Orbe de sangre | Encadenado |
| Sin elemento | Espectro Pálido | Orbe de almas | Paralizado |

## Uso

```
python3 elementos.py <carpeta con Espectro.glb y Demo.glb> <salida> [Elemento ...]   # modelos
python3 sonidos.py <carpeta audio original> <salida> [Elemento ...]                  # 15 sonidos por elemento
python3 validar.py <carpeta con los GLB originales> <salida>/*.glb                   # nodos y animaciones intactos
python3 laminas.py <carpeta GLB originales> <carpeta variantes>                       # láminas de vista previa
python3 video.py <carpeta variantes> <salida> Elemento ...                            # escenas del video (sin sonido)
```

## Cómo funciona

- **Cuerpo**: el original usa solo 8 tonos de morado en los colores de vértice; se cambian por la paleta de 8 tonos del elemento (`ELEMENTOS[...]['cuerpo']`), de oscuro a claro.
- **Materiales**: `Relampago`, `Azul`, `Ojo` y `Vital` toman los colores del elemento; `Umbria` cambia metal y aspereza.
- **Efectos**: los rayos del original son cadenas de cajas de 24 vértices. `separar()` recupera cada segmento y `componentes()` agrupa las ramas; `estilizar()` rehace cada rama con el estilo del elemento (llamas, chorro con gotas, agujas, tallo con hojas, haz con destellos, rayo rojo con espinas, niebla). Se aplica a Rayo, Choque, Foco, Canal, Orbe y a las venas del Núcleo, así los efectos salen en el mismo lugar y momento.
- **Prisión del toque**: Hielo deja la escarcha original; los demás recolorean las púas con un degradado y un material nuevo `Prision`, o las cambian por hebras en espiral (`helices()`).
- **Gato de prueba** (`Blanco` en Demo.glb): no se recolorea y recibe una copia del material original (`Gato`).
- **Sonidos**: la banda grave del original (el cuerpo fantasmal) se conserva; la aguda (chisporroteo) se cambia por la capa del elemento modulada con la misma envolvente, para que cada golpe siga sincronizado con la animación.
- `vista.py` + `rast.c` dibujan el GLB en cualquier pose sin Godot (rasterizador en C compilado al vuelo).

## v3: efectos con partículas (21 dic 2026)

El usuario dijo que los efectos se veían "planos, muy 3D" al lado del original: eran cajas y esferas sólidas. Ahora todo lo que es energía (fuego, humo, chispas, salpicaduras, niebla, nieve, hojas, polen, destellos, almas) son **partículas**: sprites con textura suave, aditivas (brillan) o con transparencia (humo, agua, hojas), con brillo (bloom) y luces de punto que iluminan el cuerpo. Las mallas quedan solo para lo sólido (lava, cristales, raíces, cadenas, aureola, prisión de hielo).

- `texturas.py`: las 10 texturas de partícula (suave, llama, humo, chispa, gota, copo, hoja, estrella, anillo, burbuja), 128 px. `python3 texturas.py <carpeta>` las guarda como PNG (las mismas irán al juego).
- `vfx.py`: `efectos_de(elemento, anclas)` da los emisores, luces y halos de cada elemento. Cada emisor imita un CPUParticles3D de Godot (nodo al que sigue, punto local, si está siempre o solo mientras el nodo es visible, textura, aditivo, cantidad, vida, una_vez/explosión, forma esfera/caja/anillo/punto, dirección y apertura, velocidad, gravedad, amortiguación, tamaño con curva, rampa de color, giro, turbulencia). `canal=True` hace que las partículas corran del extremo del haz del drenaje hacia la mano. `Simulador` los simula igual para el video (azar repetible por partícula). `exportar()` da el JSON que leerá el script del juego.
- Nodos nuevos: `Goteo_<pieza>` (puntas de donde caen gotas de lava, agua, sangre, ectoplasma, nieve, hojas o motas de luz: ya no hay nodos `Gota`, son partículas) y `Suelo`. Los `Flujo*` del drenaje son una esferita del material Vital + halo y estela.
- `vista.render(..., particulas=, planos=, luces=)`: composición lineal (HDR), opacos → translúcidos → planos (ondas en el agua, sello del suelo) → partículas con alfa (de lejos a cerca) → partículas aditivas → bloom en 3 escalas → tono. `rast.c` tiene `sprites()` y `quads()`.
- `prueba_vfx.py <Elemento>`: lámina de 6 momentos para revisar. `video3.py Elemento ...` escenas del video (1280×720, 30 fps; ~3 min por elemento con 2 procesos), `video3.py audio` el sonido recortado igual. Variable `ESPECTRO` = carpeta base (src/Godot original, v3/ modelos, salida/audio_*).

## v4: toque de la muerte, orbe y drenaje nuevos para los seis que no son fuego (21 dic 2026)

El usuario aprobó el fuego ("el espectro de magma lo dejaste muy bien") y dijo que en los demás el toque de la muerte era "muy básico". El fuego quedó igual (`_efectos_v3`). Para Agua, Hielo, Naturaleza, Luz, Oscuridad y Sin elemento, `efectos_de` quita los efectos de ataque de la v3 y pone `_comun()` + `ataques_<elemento>()` con fases:

1. **Carga** (solo en el clip del toque, 0,5–1,22 s): la energía se junta en la mano que toca (`DPalma`): estelas que vuelan hacia la palma (`vel_radial` negativo), brillo y luz que crecen (`curva_t`), y algo propio (bola de agua que gira, escarcha, hojas, estrellas, humo negro, niebla).
2. **Impacto** (`Choque`, `una_vez`): destello con rayos, núcleo, onda en el aire, chispas alargadas y onda en el suelo (`sin_escala` para bajar al piso sin que la escala del nodo la achique), más el estallido del elemento (salpicón y espuma, esquirlas de hielo, hojas y pétalos, rayos de luz, humo negro con sangre, almas).
3. **Prisión** (`Escarcha`, mientras se ve): columna que gira (`local` + `gira`: el emisor rota y las partículas giran con él, como un CPUParticles3D con coordenadas locales que rota): torbellino de agua azul con capa que brilla, ventisca blanca con cristales, enredaderas de luz verde con hojas, pilar de luz que cae del cielo, llamas negras y carmesí con humo, fuego fatuo azul con almas. Sello en el suelo que gira (`runas`, `remolino`, `escarcha`) y luz.
4. **Liberación** (`al_apagar`, umbral 0,9: cuando la prisión empieza a encogerse): estalla en gotas, esquirlas, hojas, motas de luz, humo o almas.
5. **Orbe**: esfera que gira (agua, cristales, hojas, rayos, brasas con llamas oscuras, fuego fatuo) + estela. **Drenaje**: núcleo brillante que corre por el haz, partículas del elemento y algo que sale del objetivo.

Campos nuevos del emisor: `clip`, `ventana`, `al_apagar`, `sin_escala`, `vel_radial`, `vel_tangente`, `acel_radial`, `local`, `gira`, `alinear` + `estira`/`est_max` (estelas alargadas en la dirección del movimiento; en Godot: `particle_flag_align_y` con billboard Y fijo), forma `disco`. Halos y luces: `clip`, `ventana`, `curva_t`, `con_nodo` (crecen con la escala del nodo). Texturas nuevas: trazo, onda, remolino, runas, escarcha, cristal, destello, chorro (18 en total, 128 px).

`prueba_toque.py <Elemento>`: lámina de 9 momentos (carga, golpe, prisión, liberación, orbe, impacto del orbe, drenaje). `video4.py` igual que video3 pero con los modelos v4 y el toque hasta 2,95 s para que se vea la liberación.

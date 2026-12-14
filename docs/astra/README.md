# Feral Wars · Prueba visual de la isla

| Base 59b1346 | Astra |
| --- | --- |
| ![Río original](main.png) | ![Río con espuma y sombra de contacto](astra.png) |

Vista técnica del terreno, puente y río de la portada. Godot 4.7.2 generó las mallas de cada versión. Las dos imágenes usan los mismos encuadre, tiempo e iluminación simplificada en OpenGL ES, con adaptaciones de los shaders. No son capturas de Android. Se omitieron los personajes, la interfaz y la decoración para aislar los materiales.

## Comprobación local

Con el proyecto importado, ejecutar desde la raíz con una versión de Godot que tenga habilitados los assert.

```sh
godot --headless --quit-after 5 res://pruebas/astra.tscn
```

Verificar que aparezca ASTRA OK sin errores. La prueba recorre las posiciones de aparición del catálogo y compara los candidatos con el radio original. Los vivos se incluyen aunque el jugador cambie de isla. Las cifras se calculan sin enemigos activos y no son una medición de FPS.

## Prueba en dispositivo pendiente

- Observar las orillas y la cascada de la portada y cruzar un límite de sector en el mundo.
- Probar reposo, movimiento, salto, ataque, montura, primera persona y KO. La postura modifica el nodo visual activo y conserva los tiempos de daño.
- Comparar tiempos de cuadro en el mismo dispositivo y ruta. El contador se habilita por defecto solo en compilaciones de depuración.

## Galería interactiva

En Godot 4, abre `pruebas/galeria_astra.tscn` y pulsa F6. La galería usa la isla de la portada, el HUD y los personajes del proyecto. Cambia de plano cada siete segundos. Los botones inferiores permiten detener el ciclo en un ambiente, reanudarlo o disparar un efecto. Los valores de vida y maná son de demostración. La escena no inicia sesión.

En el mundo, el clima cambia por zona, estación y tramo de cuatro minutos según el reloj del dispositivo. Para comparar una misma ruta, se puede forzar con `--clima=despejado`, `--clima=tormenta`, `--clima=lluvia`, `--clima=nieve` o `--clima=niebla` después del separador `--`. El follaje reactivo corresponde a la vegetación generada en el Pantano y la Ciénaga. Los giros de cabeza, cintura y piernas usan pivotes del shader y las poses existentes. En calidad 3 se desactivan los pivotes y las partículas adicionales de habilidades.

## Fauna compartida experimental

Probar primero en un entorno de Nakama aislado con ambos módulos Lua de esta rama y la misma carpeta de datos en cliente y servidor. La galería no prueba la red. El cliente envía los índices cercanos en el orden de mundo/indice.json y campamentos.json. El servidor valida cantidad y tipo, mantiene vida, generación, KO y reaparición, y remite el estado a los suscriptores a 5 Hz. El último golpe confirmado recibe la recompensa. El botín de materiales conserva el sistema local existente.

El desplazamiento y los ataques del monstruo se simulan en el cliente designado. El servidor limita los informes de posición y daño, pero no reconstruye la navegación ni cada habilidad. No usar como autoridad competitiva ni mezclar versiones de cliente en una prueba cooperativa. Un servidor sin el módulo conserva el comportamiento local. El campo de batalla se excluye.

### Comprobaciones

Desde la raíz del proyecto importado, en una versión de depuración, esperar los mensajes ASTRA OK, INTEGRACION ASTRA OK y FAUNA OK sin errores de script.

```sh
godot --headless --quit-after 5 res://pruebas/astra.tscn
godot --headless --quit-after 5 res://pruebas/integracion_astra.tscn
godot --headless --fixed-fps 30 --quit-after 1060 res://pruebas/galeria_astra.tscn
lua pruebas/fauna_astra.lua
```

Faltan pruebas con dos sesiones reales de Nakama, reconexión, carga y latencia, además de mediciones de batería, FPS, memoria y recortes de pantalla en Android. La prueba Lua simula dos jugadores y cubre pérdida del responsable, límites de daño, doble KO, reaparición, golpes atrasados y exclusión de la arena.

## Expediciones y exploración

Las siete mazmorras tienen tres salas con combate en tiempo real. El jugador conserva su movimiento, vida, equipo, cámara, ataque básico y habilidades. Los enemigos usan los modelos y estadísticas del catálogo del mundo. Se entra por la primera sala y se avanza al derrotar a cada enemigo. La salida devuelve al personaje a la entrada. Un KO sigue las reglas de reaparición del mundo. El servidor separa a los grupos y valida los impactos por enemigo, distancia y secuencia. Para cobrar hay que participar y seguir dentro de la expedición al vencer al jefe. Cada victoria da una pieza de la raza del personaje (80 % épica, 20 % legendaria), o 100 de oro si falta espacio o no hay pieza compatible. El descanso dura dos minutos dentro de la partida. La posición temporal de la sala no sustituye a la del personaje guardado. El descanso y los tiempos de regeneración se mantienen al reconectar a la misma partida.

El mapa y el minimapa comparten filtro. Hay siete torres en disputa, seis vendedores de pociones con horario y recorrido local, 38 recursos y siete encuentros asociados al clima o la noche. El dominio territorial y la regeneración en línea pertenecen a la partida. La guía local se puede omitir. La selección muestra modelos giratorios y el inventario permite ordenar, filtrar y probar el aspecto del equipo.

Actualizar cliente y servidor juntos en un entorno de prueba. Nakama necesita los módulos aventura.lua, fauna_astra.lua y gatos_vs_perros.lua y acceso a juego/datos/aventura.json como datos/aventura.json junto a los demás catálogos. La versión 2 del protocolo utiliza 74 (acción) y 75 (respuesta). No activar en producción sin verificar con dos sesiones, incluyendo salida de grupo, interrupción de red y persistencia de los premios al volver a iniciar sesión.

```sh
godot --headless --fixed-fps 60 --quit-after 120 res://pruebas/aventura.tscn
godot --headless --quit-after 30 res://pruebas/movil.tscn
lua pruebas/aventura.lua
python3 pruebas/red_local.py
```

La prueba de red necesita Godot, Python 3 con websockets 16 y Lua o texlua. Ejecuta dos clientes Godot en un proceso y el módulo de partida Lua mediante un adaptador WebSocket en 127.0.0.1:37561 con almacenamiento en memoria. Envía impactos de prueba duplicados, verifica el botín y reconecta al primer jugador. El movimiento, la IA, el ataque básico y el lanzamiento desde el HUD se prueban aparte en aventura.tscn. La prueba móvil simula tamaños de pantalla, pulsaciones y tiempos de cuadro. Queda recorrer los puntos en el terreno completo y medir el rendimiento en dispositivos. Las poses usan el shader de vóxeles. Los perfiles de 30 y 60 FPS son límites, no garantías.

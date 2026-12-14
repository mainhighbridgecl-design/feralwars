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

La escena principal añade siete mazmorras de tres salas. El desafío es táctico, con vida compartida y valores fijos de ataque, guardia y curación. Solo se puede entrar en la primera sala. Para cobrar hay que participar, seguir en el grupo y permanecer en la entrada. Cada victoria da una pieza de la raza del personaje (80 % épica, 20 % legendaria), o 100 de oro si falta espacio o no hay pieza compatible. El descanso dura dos minutos dentro de la partida. Los rivales del mundo dejan de perseguir al jugador durante la expedición. El personaje permanece en el mundo y sigue expuesto a PvP.

El mapa y el minimapa comparten filtro. Hay siete torres en disputa, seis vendedores de pociones con horario y recorrido local, 38 recursos y siete encuentros asociados al clima o la noche. El dominio territorial y la regeneración en línea pertenecen a la partida. La guía local se puede omitir. La selección muestra modelos giratorios y el inventario permite ordenar, filtrar y probar el aspecto del equipo.

Actualizar cliente y servidor juntos en un entorno de prueba. Nakama necesita los módulos aventura.lua, fauna_astra.lua y gatos_vs_perros.lua y acceso a juego/datos/aventura.json como datos/aventura.json junto a los demás catálogos. El protocolo añade 74 (acción) y 75 (respuesta). No activar en producción sin verificar con dos sesiones, incluyendo salida de grupo, interrupción de red y persistencia de los premios al volver a iniciar sesión.

```sh
godot --headless --quit-after 5 res://pruebas/aventura.tscn
lua pruebas/aventura.lua
```

Las pruebas locales cubren el visor, la carga de salas, los filtros, la activación de eventos y el aislamiento de grupos simulados. Queda recorrer los puntos en el terreno completo y medir el rendimiento en dispositivos. Las poses usan el shader de vóxeles. Los perfiles de 30 y 60 FPS son límites, no garantías.

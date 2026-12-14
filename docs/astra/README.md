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

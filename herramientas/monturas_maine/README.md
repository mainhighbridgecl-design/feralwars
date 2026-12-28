# Monturas del Maine Coon

Abre [el recorrido del Lobo](../../pruebas/recorrido_lobo.tscn) en Godot y pulsa F6. La escena usa el botón de montura del juego con una partida temporal de nivel 15. Muestra el aullido, la carrera y el desmontaje. Se probó con Godot 4.8 en modo de compatibilidad.

| Montura | Nivel | Velocidad sobre la marcha a pie | Modelo editable | Animaciones para revisar |
| --- | ---: | ---: | --- | --- |
| [Lobo](../../prototipos/lobo/muestra.tscn) | 15 | 2,6× | [Lobo_Animado_V1.blend](Modelos/Lobo_Animado_V1.blend) | [Lobo_Animado_V1.glb](Modelos/Lobo_Animado_V1.glb) |
| [Lince](../../prototipos/lince/muestra.tscn) | 10 | 2,4× | [Lince_Animado_V5.blend](Modelos/Lince_Animado_V5.blend) | [Lince_Animado_V5.glb](Modelos/Lince_Animado_V5.glb) |

En los visores, pulsa Espacio para correr o frenar, T para cambiar de ritmo, J para ocultar al jinete y 8 para ver el aullido del Lobo. En una partida, selecciona la montura creada en Monturas y usa G o el botón de montura.

## Cómo se conectan los modelos

El [selector compartido](../../prototipos/monturas_maine.gd) equipa al Maine Coon local y al remoto. El juego usa las mallas de `prototipos/lince` y `prototipos/lobo`. Godot calcula los apoyos, la postura del jinete y las riendas durante la partida. Las versiones animadas de esta carpeta se revisan por separado y avanzan en el sitio. El archivo `.gdignore` evita que Godot vuelva a importarlas.

## Verificación

Ejecuta las pruebas desde la raíz del proyecto, después de importar los recursos. La prueba de red simula mensajes de otro jugador a 10 Hz.

```sh
godot --headless --fixed-fps 60 res://pruebas/monta_maine.tscn
godot --headless --fixed-fps 60 res://pruebas/probar_lobo.tscn
godot --headless --fixed-fps 60 res://pruebas/probar_lince.tscn
godot --headless --fixed-fps 60 res://pruebas/velocidad_monturas.tscn
godot --headless --fixed-fps 60 res://pruebas/ritmo_lince.tscn
```

## Exportación para Blender

Cada carpeta de `Fuente` incluye los generadores de la malla y sus pistas, la preparación de la escena de Blender y los controles de contacto. Para exportar una copia del Lobo con Python 3, NumPy y Blender, usa una carpeta temporal desde la raíz del proyecto.

```sh
salida=$(mktemp -d)
fuente=herramientas/monturas_maine/Fuente/Lobo
ARCHIVO="$salida/pistas.json" godot --headless res://pruebas/grabar_lobo.tscn
python3 "$fuente/animaciones.py" prototipos/lobo/lobo.glb "$salida/pistas.json" "$salida/Lobo.glb"
ARCHIVO="$salida/Lobo.glb" godot --headless res://pruebas/validar_lobo.tscn
blender -b --disable-autoexec --python-exit-code 1 -P "$fuente/blender.py" -- "$salida/Lobo.glb" "$salida/Lobo.blend"
```

Para el Lince usa `Fuente/Lince`, `prototipos/lince/lince_real.glb`, `grabar_lince.tscn` y `validar_glb.tscn`. El control de apoyo por vértice en `contactos.py` también requiere SciPy.

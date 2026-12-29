# Monturas del Maine Coon

Abre [el recorrido del Jabalí y el Dragón Esmeralda](../../pruebas/recorrido_bestias.tscn) y pulsa F6 para ver el trote, la carrera, la frenada y el vuelo con el Maine Coon. La [comparación sin jinete](../../pruebas/comparar_bestias.tscn) usa una cámara fija de frente y de perfil. Ambas escenas usan datos temporales.

Abre [el recorrido del Lobo](../../pruebas/recorrido_lobo.tscn) en Godot y pulsa F6. La escena usa el botón de montura del juego con una partida temporal de nivel 15. Muestra el aullido, la carrera y el desmontaje. Se probó con Godot 4.8 en modo de compatibilidad.

| Montura | Nivel | Velocidad sobre la marcha a pie | Modelo editable | Animaciones para revisar |
| --- | ---: | ---: | --- | --- |
| [Lobo](../../prototipos/lobo/muestra.tscn) | 15 | 2,6× | [Lobo_Animado_V1.blend](Modelos/Lobo_Animado_V1.blend) | [Lobo_Animado_V1.glb](Modelos/Lobo_Animado_V1.glb) |
| [Lince](../../prototipos/lince/muestra.tscn) | 10 | 2,4× | [Lince_Animado_V5.blend](Modelos/Lince_Animado_V5.blend) | [Lince_Animado_V5.glb](Modelos/Lince_Animado_V5.glb) |
| [Jabalí](../../prototipos/jabali/muestra.tscn) | 30 | 2,8× | [Jabali_V1.blend](Modelos/Jabali_V1.blend) | [Jabali_V1.glb](Modelos/Jabali_V1.glb) |
| [Dragón Esmeralda](../../prototipos/dragon_esmeralda/muestra.tscn) | 50 | 3× | [Dragon_Esmeralda_V1.blend](Modelos/Dragon_Esmeralda_V1.blend) | [Dragon_Esmeralda_V1.glb](Modelos/Dragon_Esmeralda_V1.glb) |

La variante especial de regalo, de nivel 1, comparte el modelo y el vuelo del Dragón Esmeralda.

En los visores, pulsa Espacio para correr o frenar, T para cambiar de ritmo, J para ocultar al jinete y 8 para ver el aullido del Lobo, el bufido del Jabalí o el rugido del Dragón. En el visor del Dragón, mantén V para subir y suelta para planear. En una partida, selecciona la montura creada en Monturas y usa G o el botón de montura.

## Vistas en Godot

![Maine Coon al galope en el Lobo, con los pies en los estribos](lobo.jpg)

![Variante de menor altura del Maine Coon montando el Lince](lince.jpg)

## Cómo se conectan los modelos

El [selector compartido](../../prototipos/monturas_maine.gd) equipa al Maine Coon local y al remoto. El juego usa las mallas de `prototipos/lince`, `prototipos/lobo`, `prototipos/jabali` y `prototipos/dragon_esmeralda`. Godot calcula los apoyos, la postura del jinete y las riendas durante la partida. Las versiones animadas de esta carpeta se revisan por separado y avanzan en el sitio. El archivo `.gdignore` evita que Godot vuelva a importarlas. El apoyo lateral dentro de cada estribo se adapta al largo de la pierna, de modo que ambas variantes del Maine Coon comparten la silla.

## Verificación

Ejecuta las pruebas desde la raíz del proyecto, después de importar los recursos. La escena `monta_maine` simula mensajes de otro jugador a 10 Hz y valida la selección, los niveles y las transiciones.

```sh
godot --headless --fixed-fps 60 res://pruebas/probar_bestias.tscn
godot --headless --fixed-fps 30 res://pruebas/recorrido_bestias.tscn
godot --headless --fixed-fps 60 res://pruebas/monta_maine.tscn
godot --headless --fixed-fps 60 res://pruebas/probar_lobo.tscn
godot --headless --fixed-fps 60 res://pruebas/probar_lince.tscn
godot --headless --fixed-fps 60 res://pruebas/velocidad_monturas.tscn
godot --headless --fixed-fps 60 res://pruebas/ritmo_lince.tscn
```

### Dos clientes por WebSocket

La prueba local conecta dos clientes de Godot con el bucle de partida Lua en el puerto 37561. Usa personajes en memoria y sustituye los servicios de Nakama. Requiere Python 3, el paquete `websockets`, Godot y Lua o TeXLua. Se comprobó con Python 3.12 y websockets 16.

El segundo cliente verifica las cuatro monturas y el Dragón Especial. Entre cada prueba, el personaje vuelve a pie. También comprueba el aleteo, el planeo y el aterrizaje del Dragón Esmeralda. Se comprueba el apoyo de los dos pies durante el galope y que la partida rechace monturas que el personaje no posee. La segunda ejecución añade 100 ms de retardo por sentido.

```sh
python3 pruebas/red_local.py --monturas
RED_MS=100 python3 pruebas/red_local.py --monturas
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

### Jabalí y Dragón Esmeralda

Usa Python 3 con NumPy y SciPy y Blender 4.3. El generador de mallas se encuentra en `Fuente/Bestias/bestias.py`. Recibe el identificador y una ruta GLB. Las mallas ya están en el juego. El siguiente ejemplo exporta las animaciones desde esas mallas en un directorio temporal.

```sh
salida=$(mktemp -d)
fuente=herramientas/monturas_maine/Fuente/Bestias
for id in jabali dragon_esmeralda
do
    nombre=Jabali_V1
    if [ "$id" = dragon_esmeralda ]
    then
        nombre=Dragon_Esmeralda_V1
    fi
    base="$salida/$nombre"
    MONTURA="$id" ARCHIVO="$base.json" godot --headless res://pruebas/grabar_bestias.tscn
    python3 "$fuente/animaciones.py" "prototipos/$id/$id.glb" "$base.json" "$base.glb"
    ARCHIVO="$base.glb" godot --headless res://pruebas/validar_bestias.tscn
    blender -b --disable-autoexec --python-exit-code 1 -P "$fuente/blender.py" -- "$base.glb" "$base.blend"
    python3 "$fuente/contactos.py" "$base.glb"
    blender -b --disable-autoexec "$base.blend" --python-exit-code 1 -P "$fuente/solapes.py" -- "$base-cruces.json"
done
```

Para revisar el movimiento a 60 fps en Blender, usa los marcadores de la línea de tiempo. El trote se sincroniza a 2,8 y 3 bloques/s respectivamente. La carrera usa 8,4 y 9 bloques/s. En la partida, la longitud del paso se ajusta a la velocidad efectiva del personaje.

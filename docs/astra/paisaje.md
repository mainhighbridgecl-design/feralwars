# Paisaje de los dos reinos

La fase 7 queda en pausa tras 7.3.2. Al retomarla, revisar con el dueño los ajustes previstos para la fortaleza de gremio.

| Próxima etapa | Trabajo pendiente |
| --- | --- |
| 7.3.3 | Edificios y NPC |
| 7.3.4 | Construcción y evolución |
| 7.3.5 | Economía |
| 7.3.6 | Investigación |
| 7.3.7 | Personalización |
| 7.3.8 | Eventos |
| 7.3.9 | Rendimiento |

## Comprobación visual en Godot

Ejecutar desde la raíz del proyecto con Godot 4.7 y los recursos importados.

```sh
godot --headless res://pruebas/paisaje.tscn
mkdir -p /tmp/feral
CAPTURA=/tmp/feral TOMA=Reinos godot --windowed --resolution 1536x864 --fixed-fps 60 res://pruebas/paisaje.tscn
```

La primera ejecución recorre el índice, comprueba las bases de los árboles y monta y descarga un trozo por parte con terreno. Cinco partes del paso este están vacías en el mapa original. La segunda guarda vistas de ambos reinos, dos portales y la entrada al juego. Usa los recursos de iluminación de la escena principal y la cámara de hombro, sin conectarse al servidor.

El suelo conserva sus desniveles. La clase visual 4 en UV2 identifica la hierba y nunca se escribe en los datos de colisión. La malla visible de la vegetación se agrupa por trozo. El atlas original sigue determinando las colisiones y alturas, por lo que el borde de una copa puede diferir de su volumen físico.

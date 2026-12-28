# Dragón Esmeralda, jefe de los Picos del Aullido

## Para el juego

- `python3 gen.py` y después `python3 esmeralda_juego.py mallas`, `clips` y `glb`: escriben arte3d/monstruos/dragon_esmeralda/modelo.glb (tres tamaños de malla, 35 animaciones) y vitral.png.
- `python3 esmeralda_sonidos_juego.py`: los 32 sonidos (juego/audio/efectos/esmeralda_*.ogg) y su volumen en indice.json.
- Lo mueve juego3d/combate/dragon_esmeralda.gd; sus cristales son esmeraldas.gd y su material, esmeralda.gdshader. Pruebas: pruebas/dragon_esmeralda.tscn con PRUEBA=1.
- El modelo de antes quedó en dragon_esmeralda_antiguo: lo usa el Anciano de la selva. La montura no cambia.

## Para la película y las láminas

Todo se hace con Python y Blender como módulo: `pip install bpy numpy scipy opencv-python-headless pillow OpenEXR`.

1. `python3 gen.py` arma el modelo (26 s) y lo deja en /tmp/esm_g.pkl y /tmp/esm_h.pkl.
2. `python3 esmeralda_glb.py vitral` y `python3 esmeralda_glb.py Dragon_Esmeralda.glb`: el .glb con sus 36 animaciones.
3. `python3 filma.py carpeta 640 360 3 01_zarpazo:1.2,1.5`: cuadros sueltos de una toma. `./filma_todo.sh 3`: la película entera en cuadros/, con tres procesos; salta lo ya hecho.
4. `python3 esmeralda_lamina.py foto carpeta 1 12 'atq_*'` y `python3 esmeralda_lamina.py hojas carpeta salida diseno ataques animaciones`.
5. `python3 esmeralda_sonido.py pista pista.wav` (lee los tiempos de /tmp/tiempos.json; los escribe `python3 esmeralda_junta.py tiempos`). `python3 esmeralda_junta.py video salida.mp4` junta todo.

El gato de la película es el Maine Coon de cuenta-b (arte3d/vivos/gato_maine_coon/modelo.glb); con MAINE_COON se le dice dónde está.

- forma.py, esmeralda.py, _cabeza, _alas, _gemas: el modelo. _huesos: el esqueleto (pies clavados, cuello, cola y alas). _clips: las 36 animaciones.
- _arena: la cumbre, el nido y los cielos. _efectos: luz, cristales, marcas y polvo. _cine: cámara, luces y rótulos. _guion: las 32 tomas.
- Letras: copiar a esta carpeta Montserrat, Cardo-Bold, CrimsonText-SemiBold y CrimsonText-Italic, que están en juego/fuentes.

> **Este es el Tigre anterior y ya no está en el juego.** El de ahora sale de `herramientas/tigre.py` y `herramientas/muay_thai_juego.py`. No correr `ocho_juego.py`, `ocho_tecnicas.py` ni `ocho_sonido.py`: escriben encima del nuevo.

# Ocho, el Tigre Muay Thai

El código que arma su modelo, sus animaciones, su tabla de golpes y sus sonidos. No hace falta para jugar: el juego usa lo que esto escribe.

    pip install numpy scipy scikit-image pillow opencv-python-headless cairocffi shapely fast_simplification meshoptimizer mapbox_earcut
    python3 herramientas/tigre_muay_thai/ocho_juego.py       # arte3d/monstruos/tigre_muay_thai/modelo.glb (un minuto)
    python3 herramientas/tigre_muay_thai/ocho_tecnicas.py    # juego/datos/ataques_tigre_muay_thai.json, con sus pruebas
    python3 herramientas/tigre_muay_thai/ocho_sonido.py      # juego/audio/efectos/tigre_muay_thai_*.ogg
    python3 herramientas/exportar_monstruos.py --solo-datos  # su ficha en monstruos.json

- Tamaño: `GATOS` en `ocho_tecnicas.py` (2 gatos). Después, `exportar_monstruos.py --solo-datos`.
- Daño, distancias y avisos de cada golpe: la tabla `TIGRE` del mismo archivo.
- Colores para el sol del juego: `HONDO` en `ocho_modelo.py`.
- Para mirar una animación en segundos: `python3 herramientas/tigre_muay_thai/ver_vida.py salida.jpg "Zarpazo_gigante@.5/1.2/1.4" 3`.
- Pelea: `juego3d/combate/tigre_muay_thai.gd`. Prueba: `pruebas/tigre_muay_thai.tscn` (PRUEBA=1; PELICULA=1 MUNDO=1 la filma).

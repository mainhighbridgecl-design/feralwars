# Paquetes de criaturas

Paquetes de Godot que manda el usuario, guardados tal como llegaron (sin los videos de muestra, que son muy pesados). Cada uno se abre solo: `paquetes/<nombre>/Godot/project.godot`.

El proyecto del juego no los importa (`paquetes/.gdignore`). Para meter una criatura al juego hay que copiar su GLB a `arte3d/` y conectarla allá.

- `heraldo_v6/`: Heraldo Cabrío V6 (21 dic 2026), la versión nueva del mob de oscuridad del Valle de las Sombras. Heraldo.glb (151 nodos, 15 clips: Idle, Procesión, Retirada, Vigilia, Rezo, Sentencia, Sello del abismo, Fuego negro, Liturgia, Impacto, Aturdido, Victoria, Muerte, Cenizas e Invocación), Demo.glb con el objetivo de prueba a 2,04 m, sonidos y visor. Desde el 30 dic 2026 es el Heraldo Cabrío del juego (`arte3d/monstruos/heraldo_abismo`, hecho con `herramientas/heraldo_juego.py`).

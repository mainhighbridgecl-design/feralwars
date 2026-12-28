"""El dibujo del Mastín tibetano para la pantalla de elegir personaje. Es más ancho que los demás, por la puerta: en el botón igual queda del mismo alto.
  RETRATO=/tmp/grande.png <godot> ... res://pruebas/mastin_tibetano.tscn ; python3 herramientas/mastin_tibetano_retrato.py /tmp/grande.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maine_coon_retrato as R
R.W = 318
if __name__ == '__main__': R.hacer(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(R.R, 'arte3d/vivos/perro_mastin_tibetano/retrato.png'))

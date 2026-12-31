"""El dibujo del Rottweiler para la pantalla de elegir personaje. Tan ancho como los del Golden Retriever y el Mastín, por las dos hachas: en el botón igual quedan del mismo alto.
  RETRATO=/tmp/grande.png <godot> ... res://pruebas/rottweiler.tscn ; python3 herramientas/rottweiler_retrato.py /tmp/grande.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maine_coon_retrato as R
R.W = 318
if __name__ == '__main__': R.hacer(sys.argv[1], os.path.join(R.R, 'arte3d/vivos/perro_rottweiler/retrato.png'))

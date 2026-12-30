"""Los dibujos del Angora para la pantalla de elegir personaje, uno por clase. Son un poco más anchos que los de los demás gatos, por la cola y la manga: en el botón quedan del mismo alto.
  [CLASE=mago] RETRATO=/tmp/grande.png <godot> ... res://pruebas/angora.tscn ; python3 herramientas/angora_retrato.py /tmp/grande.png [mago|arquero]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maine_coon_retrato as R
R.W = 282
if __name__ == '__main__': R.hacer(sys.argv[1], os.path.join(R.R, 'arte3d/vivos/gato_angora/retrato%s.png' % ('_' + sys.argv[2] if len(sys.argv) > 2 else '')))

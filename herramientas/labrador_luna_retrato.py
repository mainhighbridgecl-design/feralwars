"""Los dibujos del Labrador para la pantalla de elegir personaje, uno por clase.
  [CLASE=chaman] RETRATO=/tmp/grande.png <godot> ... res://pruebas/perro_labrador.tscn ; python3 herramientas/labrador_luna_retrato.py /tmp/grande.png [chaman|rastreador]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maine_coon_retrato as R
R.W = 318
if __name__ == '__main__': R.hacer(sys.argv[1], os.path.join(R.R, 'arte3d/vivos/perro_labrador/retrato%s.png' % ('_' + sys.argv[2] if len(sys.argv) > 2 else '')))

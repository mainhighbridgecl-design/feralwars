"""Los dibujos del Husky siberiano para la pantalla de elegir personaje, uno por clase.
  [CLASE=brujo] RETRATO=/tmp/grande.png <godot> ... res://pruebas/husky_siberiano.tscn ; python3 herramientas/husky_siberiano_retrato.py /tmp/grande.png [brujo|berserker]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maine_coon_retrato as R
R.W = 356 if 'berserker' in sys.argv[2:] else 300                # con las dos hachas abiertas es más ancho: con el mismo ancho que los otros se veía más chico
if __name__ == '__main__': R.hacer(sys.argv[1], os.path.join(R.R, 'arte3d/vivos/perro_husky_siberiano/retrato%s.png' % ('_' + sys.argv[2] if len(sys.argv) > 2 else '')))

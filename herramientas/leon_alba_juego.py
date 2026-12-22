"""León del Alba para el juego: escribe arte3d/monstruos/leon_alba/modelo.glb (una malla con esqueleto, 21 animaciones y una malla liviana).

    python3 herramientas/leon_alba_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

El modelo se diseña en leon_alba.py y se anima en leon_alba_clips.py y leon_alba_ataques.py. Lo mueve y le pone los ataques
juego3d/combate/leon_alba.gd; lo pinta juego3d/materiales/facetado.gdshader. Las partículas, los rayos de los ojos y las lanzas que
vuelan los hace el juego, así que esas piezas no van en el modelo.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import leon_alba as L, leon_alba_clips as C, leon_alba_ataques as A

FUERA = [f'Mota{i}' for i in range(16)] + ['FxTajoD', 'FxTajoI', 'FxMiradaD', 'FxMiradaI', *(f'FxOnda{i}' for i in range(4)), 'FxSuelo']

if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(L.RAIZ, 'arte3d/monstruos/leon_alba/modelo.glb')
    A.PARA_JUEGO = True; m = L.construir(False); C.animar(m, set(a[1].split(',')) if len(a) > 1 else None); print(m.escribir_juego(ruta, fuera=FUERA, sin_malla=('FxFulgor',)))

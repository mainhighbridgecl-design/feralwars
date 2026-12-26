"""Que nada se atraviese en la Maine Coon: corre el buscador del macho (maine_coon_despeja.py) sobre el cuerpo y las animaciones de ella.

    python3 herramientas/maine_coon_hembra_despeja.py [Clip,Clip]        escribe herramientas/maine_coon_hembra_despeja.json; el del macho no se toca
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maine_coon_hembra_copias import copia
import maine_coon_hembra_vivo as G, maine_coon_hembra_clips as CL, maine_coon_hembra_pelea as PE, choques as K
from prismas import Modelo
MODS = [CL, PE]
try: import maine_coon_hembra_gestos as GE; MODS.append(GE)
except ModuleNotFoundError: pass

def principal(solo=None, procesos=4, vueltas=14, m=None):
    D = CL.DES; K.H = .009; K.Bulto.__init__.__defaults__ = (.009,); t0 = time.time()                                    # acá todo va en medidas del modelo, sin achicar
    if m is None: m = G.construir(con_clips=False, escala=1.0, luz_=0)
    e = CL.esqueleto(m, G); CL.E_.update(e=e, R=G, m=m); ch = K.Choques(m, 'superior')
    viejo = {n: dict(dt=q['dt'], c=q['c']) for n, q in json.load(open(D.RUTA)).items()} if solo and os.path.exists(D.RUTA) else None
    sal, mal = D.todo(m, ch, CL.C, G, MODS, solo=solo, viejo=viejo, procesos=procesos, vueltas=vueltas); D.guarda(sal, D.RUTA); print('%.0f s' % (time.time() - t0)); return mal
if __name__ == '__main__': principal(sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != '-' else None)

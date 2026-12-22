"""Láminas de la Ardilla bellotera: el diseño (con detalles y expresiones) y sus acciones.

Uso: python3 herramientas/ardilla_lamina.py diseno|acciones [salida.jpg] [ardilla.glb]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.path.join(RAIZ, 'arte3d/pruebas/ardilla/Ardilla_bellotera.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/ardilla_bellotera/modelo.glb')

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import ardilla, ardilla_clips as A
    from actor import con, lugar, pie
    q = A.QUIETA; H = [('Idle_loop', A.T_IDLE, A.p_idle)]
    P = dict(retrato=dict(cab=(-2, -9, 7), mira=(8, 1), ceno=(2, 13), parp=(.02, .20), cejas=((.012, -8), (-.004, 14)), boca=7, bajo=(.1, .3), gusano=1.0),
             contenta=dict(cab=(-6, 4, 6), feliz=(1, 1), boca=24, cejas=((.012, -6), (.012, -6)), cach=(1.06, 1.06)), sospecha=dict(cab=(6, -10, -5), mira=(16, 2), parp=(.44, .50), ceno=(8, 8), bajo=(.6, .6), cejas=((-.006, 8), (.012, -4))),
             enojada=dict(cab=(10, 0, 0), ceno=(26, 26), parp=(.16, .16), cejas=((-.012, 26), (-.012, 26)), boca=12, bajo=(.3, .3), orejas=((34, 14), (34, 14))), susto=dict(cab=(-6, 0, 0), abre=1.10, parp=(-.25, -.25), pup=.52, cejas=((.026, -14), (.026, -14)), boca=20, orejas=((-12, 0), (-12, 0)), esponja=1.25),
             mareada=dict(cab=(4, 6, 14), mareo=1.0, parp=(-.05, -.05), boca=14, lengua=1.0, cejas=((.014, -14), (.002, 10)), orejas=((26, 26), (-6, 6))), nocaut=dict(cab=(-4, -4, -10), parp=(1, 1), equis=1.0, boca=16, lengua=1.0, orejas=((40, 34), (40, 34)), cejas=((.01, -16), (.01, -16))))
    for n, k in P.items(): H.append((n, .1, lambda t, k=k: con(q, **k)))
    m = ardilla.construir(False); A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'ardilla_lamina.glb'); m.escribir(f); return f

def diseno(salida):
    F = Foto(posar()); V = Foto(ANTES, dict(ganancia=1.0, emision=.22)); L = Lamina(2400, 2052, 'Nv 3', 'ARDILLA BELLOTERA', 'nuevo diseño, hecho desde cero'); c = 'retrato'
    L.panel(20, 140, 1000, 1000, F(1000, 1000, c, 0, -27, 5, 3.02, (.02, .575, 0)))
    L.panel(716, 838, 276, 276, V(276, 276, None, 0, -30, 10, 3.0, (0, .47, 0), clave=30), borde=7); L.pastilla(730, 850, 'antes', 28)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((24, 6, 3.35, (.0, .56, -.05), 'de frente'), (-90, 4, 3.5, (0, .56, -.12), 'de perfil'), (160, 10, 3.5, (0, .60, -.14), 'por atrás'))): L.panel(x[i], 140, w, 490, F(w, 490, c, 0, g, a, d, fo), tx)
    for i, (g, a, d, fo, tx) in enumerate(((-16, 2, 1.02, (.055, .405, .15), 'su bellota favorita'), (-8, 6, .52, (-.008, .425, .16), 'un gusanito de inquilino'), (38, 14, .60, (.045, .885, .10), 'mariquita de copiloto'))): L.panel(x[i], 650, w, 490, F(w, 490, c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (g, a, d, fo, tx, kl) in enumerate(((180, 2, .92, (0, .665, -.55), 'el ladrón que anda buscando', 25), (212, 10, 1.05, (-.09, .78, -.40), 'la cola es su despensa', 30), (58, 4, .86, (.19, .25, .03), 'bolso de cáscara de nuez', -30), (-34, 4, .86, (-.25, .43, .16), 'resortera de rama', 34))): L.panel(x[i], 1160, w, 460, F(w, 460, c, 0, g, a, d, fo, clave=kl), tx)
    w = 376; ca = ('contenta', 'sospecha', 'enojada', 'susto', 'mareada', 'nocaut')
    for i, n in enumerate(ca): L.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, F(w, 392, n, .05, -14, 2, 1.62, (.01, .70, .05)), ('contenta', 'sospecha de ti', 'enojada', '¡susto!', 'mareada', 'fuera de combate')[i], tam=28)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; diseno(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/ardilla_bellotera.jpg'))

"""Lámina de diseño del Cangrejo boxeador: retrato, vistas, su equipo, sus técnicas de boxeo y sus expresiones.

Uso: python3 herramientas/cangrejo_lamina.py [salida.jpg]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
NV = nivel_de('cangrejo')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/cangrejo_gigante/modelo.glb'); GATO = os.path.join(RAIZ, 'arte3d/personajes/gato_maine_coon/quieto.glb')

def posar():
    import cangrejo, cangrejo_poses
    m = cangrejo.construir(); m.hornear_luz(); cangrejo_poses.poner(m); f = os.path.join(tempfile.gettempdir(), 'cangrejo_lamina.glb'); m.escribir(f); return f

def con_gato(F, w, h, clip, giro, altura, dist, foco, gato=(-1.5, 0, 0), vuelta=0.0, clave=38, fov=26):
    """El cangrejo al lado del Maine Coon, a la misma escala."""
    st = Estudio(w, h, ss=F.ss, R=3072); g = Escena(GATO); c, s = math.cos(math.radians(vuelta)), math.sin(math.radians(vuelta)); M = np.array([[c, 0, s, gato[0]], [0, 1, 0, gato[1]], [-s, 0, c, gato[2]], [0, 0, 0, 1.0]])
    A = st.sobre_piso(st.triangulos(F.e, F.e.pose(clip, 0), **F.luz)); B = st.triangulos(g, {k: M @ q for k, q in g.pose(None, 0).items()}); T = tuple(np.concatenate(q) for q in zip(A, B))
    return st.dibujar(T, camara(giro=math.radians(giro), altura=math.radians(altura), distancia=dist, foco=foco), fov=fov, amb=taller(giro, clave), centro=(gato[0]/2, .8, 0), radio=2.4, vineta=.12)

def diseno(salida, ss=3):
    F = Foto(posar(), radio=1.45, ss=ss); V = Foto(ANTES, dict(ganancia=1.0, emision=.22), ss=ss); L = Lamina(2400, 2532, NV, 'CANGREJO BOXEADOR', 'boxeador de verdad'); fin = lambda x: 2380 - x
    L.panel(20, 140, 1000, 1000, F(1000, 1000, 'retrato', 0, -20, 11, 3.75, (.05, .655, .10)))
    L.panel(764, 884, 240, 240, V(240, 240, None, 0, -30, 10, 4.0, (0, .36, 0), clave=30), borde=7); L.pastilla(776, 894, 'antes', 26)
    x = [1040, 1493, 1946]; w = 434
    for i, (c, g, a, d, fo, tx) in enumerate((('guardia', 0, 6, 3.95, (.02, .655, .05), 'en guardia'), ('guardia', -88, 6, 3.95, (0, .655, .10), 'de perfil'))): L.panel(x[i], 140, w, 490, F(w, 490, c, 0, g, a, d, fo), tx)
    L.panel(x[2], 140, w, 490, con_gato(F, w, 490, 'guardia', -8, 7, 7.0, (-.62, .98, 0), gato=(-1.42, 0, 0)), 'al lado de tu gato')
    for i, (c, g, a, d, fo, tx) in enumerate((('abierto', 4, 4, 1.45, (.74, .90, .24), 'guantes de cuero'), ('abierto', -30, 9, 1.98, (0, .345, .08), 'short de raso y botas'), ('guardia', 178, 16, 2.75, (.02, .84, -.10), 'la cuenta de sus nocauts'))): L.panel(x[i], 650, w, 490, F(w, 490, c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    A = (('jab', 'jab', -66, 9, 3.75, (0, .72, .46)), ('directo', 'directo', 62, 9, 3.75, (0, .72, .48)), ('gancho', 'gancho', 24, 14, 3.45, (-.02, .72, .24)), ('uppercut', 'uppercut', 50, 7, 3.75, (0, .83, .20)),
         ('higado', 'gancho al hígado', 50, 12, 3.45, (.02, .60, .30)), ('esquiva', 'esquiva', -6, 7, 3.40, (-.05, .66, .06)), ('pendulo', 'péndulo: pasa por abajo', -26, 11, 3.40, (.05, .58, .14)), ('cerrada', 'guardia cerrada', -6, 7, 3.40, (0, .68, .08)))
    for i, (c, tx, g, a, d, fo) in enumerate(A): L.panel(x[i % 4], 1160 + 480*(i//4), w, 460, F(w, 460, c, 0, g, a, d, fo, clave=30 if g > 0 else 38), tx)
    w = 376; ca = (('contento', 'contento'), ('estudia', 'te estudia'), ('furioso', 'furioso'), ('sorpresa', '¡sorpresa!'), ('mareado', 'mareado'), ('nocaut', 'nocaut'))
    for i, (n, tx) in enumerate(ca): q = 20 + i*(w + 21); k = w if i < 5 else fin(q); L.panel(q, 2120, k, 392, F(k, 392, n, 0, -14, 5, 2.15, (.0, 1.00, .12)), tx, tam=28)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; diseno(a[0] if a else os.path.join(RAIZ, 'referencias/monstruos/cangrejo_boxeador.jpg'), int(os.environ.get('SS', 3)))

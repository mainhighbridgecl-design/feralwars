"""Lámina de diseño del Cangrejo boxeador: retrato, vistas, detalles, cómo pelea y cómo descansa, y expresiones.

Uso: python3 herramientas/cangrejo_lamina.py [salida.jpg]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/cangrejo/modelo.glb'); GATO = os.path.join(RAIZ, 'arte3d/personajes/gato_maine_coon/quieto.glb')

def posar():
    import cangrejo, cangrejo_poses
    m = cangrejo.construir(); m.hornear_luz(); cangrejo_poses.poner(m); f = os.path.join(tempfile.gettempdir(), 'cangrejo_lamina.glb'); m.escribir(f); return f

def con_gato(F, w, h, clip, giro, altura, dist, foco, gato=(-1.5, 0, 0), vuelta=0.0, clave=38, fov=26):
    """El cangrejo al lado del Maine Coon, a la misma escala."""
    st = Estudio(w, h, ss=F.ss, R=3072); g = Escena(GATO); c, s = math.cos(math.radians(vuelta)), math.sin(math.radians(vuelta)); M = np.array([[c, 0, s, gato[0]], [0, 1, 0, gato[1]], [-s, 0, c, gato[2]], [0, 0, 0, 1.0]])
    A = st.sobre_piso(st.triangulos(F.e, F.e.pose(clip, 0), **F.luz)); B = st.triangulos(g, {k: M @ q for k, q in g.pose(None, 0).items()}); T = tuple(np.concatenate(q) for q in zip(A, B))
    return st.dibujar(T, camara(giro=math.radians(giro), altura=math.radians(altura), distancia=dist, foco=foco), fov=fov, amb=taller(giro, clave), centro=(gato[0]/2, .8, 0), radio=2.4, vineta=.12)

def diseno(salida, ss=3):
    F = Foto(posar(), radio=1.30, ss=ss); V = Foto(ANTES, dict(ganancia=1.0, emision=.22), ss=ss); L = Lamina(2400, 2532, 'Nv 15', 'CANGREJO BOXEADOR', 'nuevo diseño, hecho desde cero'); fin = lambda x: 2380 - x
    L.panel(20, 140, 1000, 1000, F(1000, 1000, 'retrato', 0, -24, 13, 3.92, (.085, .405, .08)))
    L.panel(752, 874, 240, 240, V(240, 240, None, 0, -30, 10, 4.0, (0, .36, 0), clave=30), borde=7); L.pastilla(764, 884, 'antes', 26)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((0, 4, 3.75, (0, .52, 0), 'de frente'), (-88, 5, 3.75, (0, .50, .06), 'de perfil'))): L.panel(x[i], 140, w, 490, F(w, 490, 'frente', 0, g, a, d, fo), tx)
    L.panel(x[2], 140, w, 490, con_gato(F, w, 490, 'frente', -14, 7, 7.0, (-.60, .98, 0), gato=(-1.40, 0, 0)), 'al lado de tu gato')
    for i, (c, g, a, d, fo, tx) in enumerate((('retrato', -24, 3, 1.12, (-.42, .60, .42), 'Diestra, la buenaza'), ('retrato', -30, 3, 1.12, (.50, .66, .55), 'Zurda, la brava'), ('frente', 4, 8, 1.02, (.030, .885, .06), 'su entrenador'))): L.panel(x[i], 650, w, 490, F(w, 490, c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (c, g, a, d, fo, tx, kl) in enumerate((('frente', 180, 36, 1.90, (0, .47, -.12), 'lleva la cuenta de sus nocauts', 25), ('retrato', -44, 9, 1.42, (-.42, .155, .20), 'siete botines y una bota ajena', 30), ('frente', -6, 2, 1.18, (.0, .345, .35), 'protector bucal y cinturón de vieira', 30), ('salta', -10, 6, 3.95, (0, .70, .05), 'salta la cuerda con un alga', 38))): L.panel(x[i], 1160, w, 460, F(w, 460, c, 0, g, a, d, fo, clave=kl), tx)
    w = 459; A = (('jab', -32, 20, 4.30, (.13, .40, .46), '¡jab!'), ('gancho', 22, 4, 3.60, (.03, .60, .10), 'gancho'), ('cubre', -14, 8, 3.35, (0, .45, .10), 'se cubre'), ('esquina', -26, 13, 3.85, (0, .44, .12), 'descansa en su esquina'), ('toalla', -18, 18, 4.10, (0, .40, .14), 'nocaut: vuela la toalla'))
    for i, (c, g, a, d, fo, tx) in enumerate(A): q = 20 + i*(w + 21); k = w if i < 4 else fin(q); L.panel(q, 1640, k, 460, F(k, 460, c, 0, g, a, d, fo), tx, tam=28)
    w = 376; ca = (('contento', 'contento'), ('estudia', 'te estudia'), ('furioso', 'furioso'), ('sorpresa', '¡sorpresa!'), ('mareado', 'mareado'), ('nocaut', 'fuera de combate'))
    for i, (n, tx) in enumerate(ca): q = 20 + i*(w + 21); k = w if i < 5 else fin(q); L.panel(q, 2120, k, 392, F(k, 392, n, 0, -9, 4, 2.40, (0, .64, .10)), tx, tam=28)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; diseno(a[0] if a else os.path.join(RAIZ, 'referencias/monstruos/cangrejo_boxeador.jpg'), int(os.environ.get('SS', 3)))

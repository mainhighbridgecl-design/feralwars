"""Lámina de diseño del Cangrejo gigante, el maestro: retrato, el saludo de su alumno, vistas, cómo pelea y sus caras.

Uso: python3 herramientas/cangrejo_maestro_lamina.py [salida.jpg]          (SS=1 para una prueba rápida)
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
NV = nivel_de('cangrejo_gigante')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/cangrejo_antiguo/modelo.glb'); GATO = os.path.join(RAIZ, 'arte3d/personajes/gato_maine_coon/quieto.glb')
ESCALA = 2.0          # cuánto más grande que el alumno

def posar():
    """Los dos modelos, con las posturas y los clips que salen en la lámina."""
    t = tempfile.gettempdir(); a, b = os.path.join(t, 'maestro_lamina.glb'), os.path.join(t, 'alumno_lamina.glb')
    if not (os.environ.get('LISTO') and os.path.exists(a) and os.path.exists(b)):
        import cangrejo as L, cangrejo_clips as K
        m = L.construir(); m.hornear_luz(); K.animar(m, {'Saluda', 'Idle_loop'}); m.escribir(b)          # primero el alumno: el maestro cambia los colores
        import cangrejo_maestro as CM, cangrejo_maestro_clips as KM
        m = CM.construir(); m.hornear_luz(sin_piezas=[n for n in m.orden if n.startswith('Fx')]); KM.poner(m); KM.animar(m, {'Mira', 'Se_pone_serio', 'Perla_una', 'Dormita', 'Lustra', 'Muerte', 'Pulgada', 'Gancho_una', 'Uppercut_una'}); m.escribir(a)
    return a, b

_E = {}
def grupo(w, h, quienes, cam, ss=3, radio=3.0, clave=None, centro=None):
    """Varios modelos en la misma foto: quienes = [(ruta, clip, segundo, x, z, vuelta, escala)]; cam = giro, altura, distancia, foco y lente."""
    st = Estudio(w, h, ss=ss, R=3072); T = []
    for r, clip, t, x, z, vu, es in quienes:
        e = _E.setdefault(r, None) or Escena(r); _E[r] = e; c, s = math.cos(math.radians(vu))*es, math.sin(math.radians(vu))*es; M = np.array([[c, 0, s, x], [0, es, 0, 0], [-s, 0, c, z], [0, 0, 0, 1.0]]); T.append(st.triangulos(e, {k: M @ q for k, q in e.pose(clip, t).items()}, **({} if r == GATO else LUZ_JUEGO)))
    T = tuple(np.concatenate(q) for q in zip(*T)); g, a, d, fx, fy, fz, fo = cam
    im = st.dibujar(st.sobre_piso(T), camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=(fx, fy, fz)), fov=fo, amb=taller(g, clave if clave is not None else (30 if g > 0 else 38)), centro=centro or (fx, 1.0, fz), radio=radio, vineta=.12)
    return im if isinstance(im, Image.Image) else Image.fromarray(im)

def globo(L, x, y, texto, punta, tam=46, grito=False):
    """Globo de historieta: (x, y) es el centro y punta hacia quién habla."""
    k = 3; f = letra(tam*k, 900); d0 = ImageDraw.Draw(L.o); tw = d0.textlength(texto, font=f)/k; w, h = tw/2 + tam*.62, tam*.92; W, H = L.o.size; caja = (int(min(x - w, punta[0]) - 40), int(min(y - h, punta[1]) - 40), int(max(x + w, punta[0]) + 40), int(max(y + h, punta[1]) + 40)); c = Image.new('RGBA', ((caja[2] - caja[0])*k, (caja[3] - caja[1])*k), (0, 0, 0, 0)); d = ImageDraw.Draw(c); X = lambda a, b: ((a - caja[0])*k, (b - caja[1])*k)
    import random; az = random.Random(4); n = 22; ang = math.atan2(punta[1] - y, punta[0] - x); nx, ny = -math.sin(ang), math.cos(ang)
    for e, col in ((7, (30, 26, 44, 255)), (0, (255, 255, 255, 255))):
        if grito: P = [(x + math.cos(2*math.pi*i/(2*n))*(w + e)*(1.13 + .05*az.random() if i % 2 else .98), y + math.sin(2*math.pi*i/(2*n))*(h + e)*(1.22 + .10*az.random() if i % 2 else .98)) for i in range(2*n)]; az = random.Random(4); d.polygon([X(*q) for q in P], fill=col)
        else: d.ellipse((*X(x - w - e, y - h - e), *X(x + w + e, y + h + e)), fill=col)
        b = 15 + e*.75; px, py = punta[0] + math.cos(ang)*e*1.5, punta[1] + math.sin(ang)*e*1.5; d.polygon([X(x + nx*b, y + ny*b), X(px, py), X(x - nx*b, y - ny*b)], fill=col)
    d.text(X(x - tw/2, y - tam*.62), texto, font=f, fill=(200, 38, 44, 255) if grito else (40, 34, 60, 255)); c = c.resize((c.size[0]//k, c.size[1]//k), Image.LANCZOS); L.o.paste(c, caja[:2], c)

def diseno(salida, ss=3):
    M, A = posar(); F = Foto(M, radio=1.45, ss=ss); L = Lamina(2400, 2532, NV, 'CANGREJO GIGANTE', 'el maestro'); fin = lambda x: 2380 - x; S = ESCALA
    L.panel(20, 140, 1000, 1000, F(1000, 1000, 'maestro', 0, -20, 8, 3.55, (.02, .690, .10)))
    L.panel(764, 884, 240, 240, grupo(240, 240, [(ANTES, None, 0, 0, 0, 0, 1.4)], (-30, 10, 5.4, 0, .50, 0, 26), ss, radio=1.4), borde=7); L.pastilla(776, 894, 'antes', 26)
    # el saludo, en tres cuadros
    x = [1040, 1493, 1946]; w = 434; par = lambda tm, ta, cam, cm='Mira', ca='Saluda': grupo(w, 490, [(M, cm, tm, 0, 0, 34, S), (A, ca, ta, 1.75, 1.35, -128, 1.0)], cam, ss)
    L.panel(x[0], 140, w, 490, par(.05, .70, (-10, 5, 7.6, .74, 1.30, .5, 30)), 'su alumno lo ve'); globo(L, x[0] + 292, 250, '¡Master!', (x[0] + 322, 392), 44, True)
    L.panel(x[1], 140, w, 490, par(1.45, 1.75, (-10, 5, 7.6, .74, 1.30, .5, 30)), 'y él lo mira'); globo(L, x[1] + 330, 236, '...', (x[1] + 262, 262), 44)
    L.panel(x[2], 140, w, 490, F(w, 490, 'Mira', 1.45, 16, -9, 1.85, (-.03, 1.02, .12)), 'con cara de maestro')
    L.panel(x[0], 650, w, 490, grupo(w, 490, [(M, 'calma', 0, .55, 0, 0, S), (GATO, None, 0, -1.45, .25, 0, 1.0), (A, 'Idle_loop', .3, 2.10, .55, 0, 1.0)], (2, 6, 11.4, .32, 1.36, 0, 26), ss, radio=3.4), 'tu gato, él y su alumno')
    L.panel(x[1], 650, w, 490, F(w, 490, 'calma', 0, 176, 17, 2.9, (.0, .83, -.10), clave=30), 'nocauts y una grieta de oro')
    L.panel(x[2], 650, w, 490, F(w, 490, 'maestro', 0, -14, -10, 1.45, (.0, .600, .20), clave=30), 'su cinturón de campeón')
    w = 575; x = [20, 615, 1210, 1805]
    P = (('guardia', 0, 'pelea con UNA mano', 26, 7, 3.45, (-.02, .68, .10)), ('Gancho_una', .52, 'gancho', 34, 11, 3.55, (.0, .74, .20)), ('Uppercut_una', .74, 'uppercut', -52, 6, 3.75, (0, .80, .22)), ('esquiva', 0, 'esquiva con las manos atrás', 8, 7, 3.45, (.04, .66, .02)),
         ('Pulgada', 1.27, 'el golpe de una pulgada', -62, 8, 3.75, (0, .70, .42)), ('Perla_una', 1.04, 'perla de marea, con una mano', -18, 8, 3.55, (-.10, .66, .16)), ('Se_pone_serio', 1.52, 'con media vida se pone serio: usa las dos', -8, 5, 3.45, (0, .64, .06)), ('Muerte', 2.45, 'pierde con dignidad', -40, 9, 3.45, (0, .56, .08)))
    for i, (c, t, tx, g, a, d, fo) in enumerate(P): L.panel(x[i % 4], 1160 + 480*(i//4), w, 460, F(w, 460, c, t, g, a, d, fo, clave=30 if g > 0 else 38), tx)
    w = 376; ca = (('calma', 0, 'calma'), ('maestro', 0, 'te mide'), ('Se_pone_serio', 1.62, '¡en serio!'), ('rie', 0, 'se ríe'), ('Dormita', 3.75, 'se queda dormido'), ('Lustra', 2.2, 'lustra su cinturón'))
    for i, (n, t, tx) in enumerate(ca):
        q = 20 + i*(w + 21); k = w if i < 5 else fin(q); d, fo = (2.10, (.0, 1.02, .12)) if i < 4 else (2.35, (.02, .92, .14)) if i == 4 else (2.75, (-.02, .78, .12)); L.panel(q, 2120, k, 392, F(k, 392, n, t, -14, 4, d, fo), tx, tam=28)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; diseno(a[0] if a else os.path.join(RAIZ, 'referencias/monstruos/cangrejo_gigante.jpg'), int(os.environ.get('SS', 3)))

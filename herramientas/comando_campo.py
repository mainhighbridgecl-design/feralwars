"""El campo de entrenamiento del Lince Comando: carpa, sacos de arena, neumáticos, bambúes, helechos y su bandera. Es el fondo de los videos.

`Campo()` arma los adornos y los reparte en un ruedo; `tris(st, giro)` devuelve solo los que quedan detrás de la pelea para una cámara que mira desde ese giro.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import dire, hx
TAU = 2*math.pi; X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); LEJOS_ = np.array(rgb('#3d5f58'))
def lej(c, k=.30): return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + LEJOS_*k          # lo del fondo se apaga hacia el color del aire

def _suelo(m, n): m.pieza(n, (0, 0, 0))
def bambu(m, n, r, cuantos=7, alto=3.1):
    _suelo(m, n); v0, v1, v2, h0, h1 = lej('#7fa043'), lej('#5c7f34'), lej('#a9bd62'), lej('#4f8a3c'), lej('#86b14e')
    for i in range(cuantos):
        x, z = r.uniform(-.55, .55), r.uniform(-.30, .30); L = alto*r.uniform(.70, 1.08); dx, dz = r.uniform(-.16, .16), r.uniform(-.10, .10); w = r.uniform(.030, .048); q = lambda u: V(x + dx*u*u, L*u, z + dz*u*u); k = int(L/.36)
        for j in range(k):
            a, b = q(j/k), q((j + 1)/k - .012/L); m.tubo([a, b], [w*(1 - .35*j/k), w*(1 - .35*(j + 1)/k)], v2 if j % 3 == 1 else (v0 if (i + j) % 2 else v1), n=6, jit=.05); m.tubo([b, b + Y*.022], [w*(1.22 - .35*j/k)]*2, v1, n=6)
        for j in range(9):
            u = r.uniform(.45, 1.0); a = r.uniform(0, TAU); m.mechon(q(u), uni(V(math.cos(a), r.uniform(-.15, .45), math.sin(a))), r.uniform(.30, .52), .040, .008, h0, h1, arriba=Y, dobla=(0, -.22, 0))
def helecho(m, n, r, g=1.0, cuantas=9):
    _suelo(m, n); a0, a1 = lej('#2f6b3a'), lej('#6da04a')
    for i in range(cuantas):
        a = TAU*i/cuantas + r.uniform(-.2, .2); L = r.uniform(.55, .85)*g; d = uni(V(math.cos(a), 1.15, math.sin(a))); fin = lambda u: d*L*u + V(math.cos(a)*.25*L*u*u, -.75*L*u*u, math.sin(a)*.25*L*u*u); m.tubo([fin(u) for u in (0, .35, .7, 1)], [.012, .010, .007, .003], a0, n=4)
        for j in range(1, 8):
            u = j/8; lado = uni(np.cross(d, Y)); [m.mechon(fin(u), uni(lado*s + d*.45 - Y*.12), .22*g*math.sin(math.pi*(u*.8 + .15)), .045*g, .006, a0, a1, arriba=Y) for s in (1, -1)]
def sacos(m, n, r, largo=6, filas=3):
    _suelo(m, n); C = [lej(c) for c in ('#b7a070', '#a58d5e', '#c4b083')]
    for f in range(filas):
        for i in range(largo - (f % 2)):
            x = (i - (largo - (f % 2) - 1)/2)*.46 + r.uniform(-.02, .02); c = V(x, .105 + f*.175, r.uniform(-.02, .02)); col = C[(i + f*2) % 3]
            m.loft([ovalo(c + X*u, Z, Y, .145*e, .105*e, n=9, p=2.5) for u, e in ((-.235, .35), (-.19, .82), (-.06, 1.0), (.08, 1.0), (.19, .84), (.235, .35))], col, jit=.05); m.tubo([c + X*.20 + Y*.082 + Z*.02, c + X*.265 + Y*.03], [.012, .020], lej('#7d6a45'), n=4)
def neumaticos(m, n, r, cuantos=3):
    _suelo(m, n); g0, g1 = lej('#2c2f36', .22), lej('#454a54', .22)
    for k in range(cuantos):
        c = V(r.uniform(-.03, .03), .12 + .235*k, r.uniform(-.03, .03)); N = 18; m.tubo([c + V(math.cos(a), 0, math.sin(a))*.30 for a in np.linspace(0, TAU, N + 1)], [.125]*(N + 1), lambda u, q, p, no: g1 if q % 2 else g0, n=8, tapas=(False, False), jit=.05)
        for a in np.linspace(0, TAU, 15)[:-1]: d = V(math.cos(a), 0, math.sin(a)); m.caja(c + d*.425, np.cross(Y, d), Y, d, (.030, .070, .012), g1, b=.2)
    m.tubo([c + V(math.cos(a), .115/ .30*.30, math.sin(a))*V(.30, 1, .30) for a in np.linspace(0, TAU, 19)], [.018]*19, lej('#d8392f', .15), n=4, tapas=(False, False))          # la franja roja del de arriba
def carpa(m, n):
    _suelo(m, n); v0, v1, v2 = lej('#5f7440'), lej('#4d6034'), lej('#75893f'); A, H, L = 1.05, 1.45, 1.25
    for s in (1, -1):
        for j in range(6):
            z0, z1 = -L + 2*L*j/6, -L + 2*L*(j + 1)/6
            for q in range(4): u0, u1 = q/4, (q + 1)/4; P = lambda u, z: V(s*A*u**.92, H*(1 - u) + .05*math.sin(j*2.1 + q), z); c = (P(u0, z0) + P(u1, z1))/2; e = uni(P(u1, z0) - P(u0, z0)); no = uni(np.cross(e, Z)); m.caja(c, e, Z, no, (np.linalg.norm(P(u1, z0) - P(u0, z0))/2 + .012, (z1 - z0)/2 + .004, .012), (v0, v1, v2, v0, v1)[(j*2 + q*3) % 5], b=.1)
    for s in (1, -1): m.tubo([V(0, 0, s*L), V(0, H + .12, s*L)], [.030, .026], lej('#8a5a33'), n=6)
    for s in (1, -1): [m.caja(V(s*(.20 + .24*q), .92 - .32*q, L + .012 + .02*(q % 2)), uni(V(s*.60, -.80, 0)), uni(V(s*.80, .60, 0)), V(0, 0, -s), (.26, .14 + .02*q, .014), (v1, v0, v1)[q], b=.15) for q in range(3)]          # las cortinas recogidas
    [m.caja(V(0, y, L - .05), X, Y, Z, (w, h, .02), lej('#1d2a26', .1), b=.1) for y, h, w in ((.25, .25, .66), (.70, .20, .36))]; [m.tubo([V(s*A, .02, z), V(s*(A + .40), .0, z)], [.008]*2, lej('#d9c89a'), n=4) for s in (1, -1) for z in (-L, 0, L)]
    c = V(0, .98, L + .035); m.gema(c, Z, .15, .012, lej('#d8392f', .05), 'Pelo', n=12, h2=.01)          # la zarpa de la compañía
    m.gema(c + V(0, -.03, .014), Z, .055, .010, lej('#f5efdc', .05), 'Pelo', n=7); [m.gema(c + V(x, y, .014), Z, .024, .008, lej('#f5efdc', .05), 'Pelo', n=6) for x, y in ((-.075, .025), (-.028, .068), (.028, .068), (.075, .025))]
def bandera(m, n):
    _suelo(m, n); ro, ro2, bl = lej('#e23328', .08), lej('#b8251f', .08), lej('#f5efdc', .05); m.tubo([V(0, 0, 0), V(.01, 1.4, 0), V(0, 2.9, 0)], [.036, .030, .024], lej('#9a6b3f'), n=7); m.gema(V(0, 2.95, 0), Y, .055, .07, lej('#e9b63f', .1), 'Pelo', n=7)
    for j in range(10): x0, x1 = .03 + .125*j, .03 + .125*(j + 1); w = lambda x: .10*math.sin(x*5.2)*min(1, x*1.4); a, b = V(x0, 2.42, w(x0)), V(x1, 2.42, w(x1)); e = uni(b - a); m.caja((a + b)/2 - Y*.05*x0, e, Y, np.cross(e, Y), (np.linalg.norm(b - a)/2 + .006, .37, .008), ro if j % 4 < 2 else ro2, b=.05)
    for s in (1, -1):
        c = V(.62, 2.38, .10*math.sin(.62*5.2)*.87 + s*.020); m.gema(c + V(0, -.05, 0), Z*s, .12, .010, bl, 'Pelo', n=8); [m.gema(c + V(x, y, 0), Z*s, .050, .008, bl, 'Pelo', n=6) for x, y in ((-.165, .06), (-.06, .155), (.06, .155), (.165, .06))]
def cajas(m, n, r):
    _suelo(m, n); a, b, c = lej('#7c8a4a'), lej('#66743c'), lej('#4e5930')
    for q, (x, y, z, g, h) in enumerate(((0, .20, 0, .1, .20), (.62, .17, .06, -.25, .17), (.12, .56, .0, -.15, .155))):
        e, f = V(math.cos(g), 0, math.sin(g)), V(-math.sin(g), 0, math.cos(g)); p = V(x, y, z); m.caja(p, e, Y, f, (.31, h, .22), (a, b, a)[q], b=.12); [m.caja(p + e*s*.20, e, Y, f, (.028, h + .008, .228), c, b=.1) for s in (1, -1)]; m.caja(p + f*.222, e, Y, f, (.055, .035, .012), lej('#c9a24a'), b=.2)
    p = V(.12, .715, 0); m.loft([ovalo(p + Y*y, X, Z, w, w, n=12, p=2) for y, w in ((0, .105), (.03, .125), (.17, .125), (.20, .10))], lej('#e8d8b8', .05), jit=.02); m.loft([ovalo(p + Y*y, X, Z, w, w, n=12, p=2) for y, w in ((.195, .112), (.235, .112), (.25, .06))], lej('#d8392f', .05), jit=.02); [m.gema(p + V(.128*math.sin(g), .10, .128*math.cos(g)), V(math.sin(g), 0, math.cos(g)), .034, .010, lej('#a8652f', .05), 'Pelo', n=7) for g in (-1.4, -.2, 1.0, 2.2, 3.4)]          # el tarro de galletas de la mamá
def tronco(m, n):
    _suelo(m, n); a, b = lej('#8a6238'), lej('#6f4d2b'); [m.tubo([V(s*.95, 0, 0), V(s*.95, .92, 0)], [.060, .052], b, n=7, jit=.06) for s in (1, -1)]; [m.tubo([V(-1.12, y, 0), V(1.12, y + .02, 0)], [.072, .066], a, n=8, jit=.06) for y in (.42, .82)]; [m.tubo([V(s*.95 + .075*math.cos(q), y + .05*math.sin(q*2), .085*math.sin(q)) for q in np.linspace(0, TAU, 9)], [.014]*9, lej('#d9c89a'), n=4) for s in (1, -1) for y in (.42, .82)]
def mata(m, n, r):
    _suelo(m, n); a0, a1 = lej('#3d7a40'), lej('#86b14e'); [m.mechon(V(r.uniform(-.12, .12), 0, r.uniform(-.10, .10)), uni(V(r.uniform(-.6, .6), 1, r.uniform(-.6, .6))), r.uniform(.16, .34), .026, .006, a0, a1, arriba=Z, dobla=(0, -.05, 0)) for _ in range(9)]

# (qué es, a qué giro alrededor del ruedo, a qué distancia, cuánto se da vuelta, tamaño)
RUEDO = [('carpa', 152, 5.6, 0, 1.25), ('bambu', 118, 5.2, 0, 1.0), ('sacos', 128, 3.9, 8, 1.0), ('helecho', 108, 4.1, 0, 1.1), ('bandera', 100, 4.7, 0, .74), ('bambu', 84, 5.6, 0, 1.05), ('neumaticos', 92, 3.8, 0, 1.0), ('tronco', 70, 4.8, 20, 1.0), ('helecho', 66, 4.2, 0, .9), ('bambu', 52, 5.3, 0, 1.1), ('cajas', 45, 4.0, 0, 1.0), ('helecho', 28, 4.5, 0, 1.2), ('bambu', 18, 5.6, 0, 1.0), ('sacos', 6, 4.6, 0, 1.0),
         ('helecho', 172, 4.4, 0, 1.0), ('bambu', 186, 5.8, 0, 1.1), ('cajas', 196, 4.3, 0, 1.0), ('helecho', 210, 4.6, 0, 1.2), ('bandera', 222, 5.2, 0, .74), ('bambu', 234, 5.6, 0, 1.0), ('neumaticos', 246, 4.4, 0, 1.0), ('helecho', 262, 4.4, 0, 1.0), ('bambu', 276, 5.8, 0, 1.1), ('tronco', 296, 5.2, 0, 1.0), ('bambu', 318, 5.6, 0, 1.0), ('helecho', 334, 4.4, 0, 1.0), ('bambu', 350, 6.1, 0, 1.0),
         ('mata', 140, 2.9, 0, 1), ('mata', 112, 3.1, 0, 1), ('mata', 80, 3.0, 0, 1.1), ('mata', 58, 3.2, 0, 1), ('mata', 33, 3.1, 0, 1), ('mata', 12, 3.3, 0, 1), ('mata', 200, 3.3, 0, 1), ('mata', 230, 3.2, 0, 1), ('mata', 255, 3.4, 0, 1), ('mata', 285, 3.2, 0, 1), ('mata', 310, 3.4, 0, 1), ('mata', 165, 3.4, 0, 1)]
CENTRO = V(0, 0, .45)
class Campo:
    def __init__(s, carpeta=None):
        """carpeta: dónde quedan guardados los adornos, para no armarlos en cada toma."""
        import tempfile
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'comando_campo'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__)))
        for i, (q, a, d, g, e) in enumerate(RUEDO):
            v = i % 3 if q in ('bambu', 'helecho', 'mata') else 0
            if (q, v) not in hechos:
                f_ = os.path.join(carpeta, f'{q}_{v}_{sello}.glb'); hechos[(q, v)] = f_
                if not os.path.exists(f_):
                    m = Modelo('Campo', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.9); r = np.random.default_rng(40 + v*7 + len(q)); f = globals()[q]; f(*((m, 'A', r) if q in ('bambu', 'helecho', 'sacos', 'neumaticos', 'cajas', 'mata') else (m, 'A'))); m.hornear_luz(dist=.35, dirs=60, minimo=.45, gama=.85, tinte=(1, .96, .88)); m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
            t = math.radians(a); d_ = V(math.sin(t), 0, math.cos(t)); R = np.eye(4); h = t + math.pi + math.radians(g); R[:3, :3] = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]])*e; R[:3, 3] = CENTRO + d_*d; s.P.append((hechos[(q, v)], R, d_, d))
        s.esc = {}
    def tris(s, st, giros, abre=62, luz={}):
        """giros: hacia dónde está la cámara, en grados (uno o varios). Quedan afuera los adornos que estarían entre la cámara y la pelea; esos no se verían igual, así que se puede llamar en cada cuadro."""
        from estudio import Escena
        L = []
        for i, (f, R, d, r) in enumerate(s.P):
            if any(float(d @ V(math.sin(math.radians(g)), 0, math.cos(math.radians(g)))) > math.cos(math.radians(abre)) for g in giros): continue
            if i not in s.esc: e = Escena(f); s.esc[i] = st.triangulos(e, {k: R @ v for k, v in e.componer(e.locales(None, 0)).items()}, **luz)
            L.append(s.esc[i])
        return L

def selva(cam=0.0, clave=40.0, alto=44.0):
    """Tarde de selva: sol tibio, aire verde azulado y tierra apisonada."""
    return dict(clave=(dire(cam + clave, alto), hx('ffefd2')*1.95), relleno=(dire(cam - 50, 18), hx('9fc4e8')*.36), contraluz=(dire(cam + 190, 28), hx('ffd9a0')*.72), amb=(hx('b9d0dc')*.62, hx('a08f70')*.40), borde=hx('ffe9c0')*.24,
                cielo=(hx('7fa394')*.62, hx('4f7d78')*.62, hx('2f5a60')*.62, hx('1f3f4c')*.70), lejos=hx('4c7068')*.70, sol=(dire(cam + 180, -60), np.zeros(3)), nubes=0.0, estrellas=0.0,
                piso=dict(piedra=hx('a08258')*.60, junta=hx('997b51')*.60, oro=hx('a08258'), emblema=0.0, reflejo=.0, niebla=11.0, baldosa=1.35))
if __name__ == '__main__':
    from lamina_personaje import *
    st = Estudio(960, 540, ss=2, R=2048); c = Campo(); I = [Image.fromarray(st.dibujar(c.tris(st, [g], luz=LUZ_JUEGO), camara(giro=math.radians(g), altura=math.radians(6), distancia=5.0, foco=(0, .75, .5)), fov=26, amb=selva(g), centro=(0, .5, .5), radio=6.0, vineta=.22)) for g in (-60, -20, -130, 30)]
    o = Image.new('RGB', (1920, 1080)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)

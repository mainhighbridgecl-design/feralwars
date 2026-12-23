"""El aeródromo del Halcón Piloto, en la orilla del campamento del lince: pista pintada, torre de control, manga de viento, tambores, luces y las carpas al fondo.

`Aerodromo()` arma los adornos una sola vez; `tris(st, cam)` devuelve los que no tapan la pelea para esa cámara. `cielo_claro(giro)` es la mañana de vuelo.
"""
import math, os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from estudio import dire, hx, Escena
import comando_campo as CC
from comando_campo import TAU, X, Y, Z, bambu, helecho, sacos, carpa, mata, cajas, neumaticos
AIRE_ = np.array(rgb('#8fb4c9'))
def lej(c, k=.26): return np.array(rgb(c) if isinstance(c, str) else c)*(1 - k) + AIRE_*k
def _suelo(m, n): m.pieza(n, (0, 0, 0))

ANCHO, LARGO0, LARGO1 = 1.95, -11.0, 13.0
def pista(m, n):
    """Asfalto en paños, con las rayas de aterrizaje gastadas por las garras."""
    _suelo(m, n); r = np.random.default_rng(3); a = [lej(c, .06) for c in ('#525b6b', '#596272', '#4d5565')]; bl, os_ = lej('#eef1ec', .05), lej('#3f4654', .05)
    q = lambda x, z, hx_, hz, c, y=.004, b=.0: m.caja(V(x, y - .006, z), X, Y, Z, (hx_, .006, hz), c, b=b)
    nz = int((LARGO1 - LARGO0)/1.2)
    for j in range(nz):
        q(0, LARGO0 + 1.2*(j + .5), ANCHO, .60, os_, .0025)          # lo que se ve en las juntas
        for i in range(3): q((i - 1)*ANCHO*2/3, LARGO0 + 1.2*(j + .5), ANCHO/3 - .008, .592, a[(i*2 + j*3 + int(r.integers(0, 2))) % 3], .004)
    for s in (1, -1): [(q(s*(ANCHO - .10), LARGO0 + .6*(j + .5), .035, .30, bl, .0065), q(s*(ANCHO + .05), LARGO0 + .6*(j + .5), .05, .30, os_, .010)) for j in range(int((LARGO1 - LARGO0)/.6))]          # en tramos cortos: un triángulo de veinte metros demora todo el dibujo
    for k in range(int(LARGO0), int(LARGO1) - 1, 2): q(0, k + .5, .045, .46, bl, .0068) if not -5.2 < k < -2.6 else None
    for s in range(-3, 4):
        if s: q(s*.44 + (.0 if s else 0), -6.6, .10, .62, bl, .0068)
    # el «01» pintado en la pista
    for p in ((-.52, -4.6, .05, .52), (-.20, -4.6, .05, .52), (-.36, -5.07, .14, .05), (-.36, -4.13, .14, .05), (.36, -4.6, .05, .52), (.27, -5.02, .07, .05), (.36, -4.13, .17, .05)): q(p[0], p[1], p[2], p[3], bl, .0070)
    for _ in range(26):          # rasguños de garras y pegotes
        x, z, g = r.uniform(-1.5, 1.5), r.uniform(-7, 9), r.uniform(-.5, .5); e = V(math.sin(g), 0, math.cos(g)); f = np.cross(Y, e)
        for u in (-.035, 0, .035): m.caja(V(x, 0, z) + f*u, f, Y, e, (.006, .0078, r.uniform(.05, .16)), os_, b=.0)
def luces_pista(m, n):
    _suelo(m, n); c0, c1 = lej('#39424f', .05), lej('#ffb648', 0)
    for k in range(-10, 13, 2):
        for s in (1, -1): p = V(s*(ANCHO + .17), 0, k); m.tubo([p, p + Y*.07], [.042, .034], c0, n=7); m.gema(p + Y*.10, Y, .036, .034, c1, 'Foco', n=7)
def torre(m, n):
    """La torre de control: palos de bambú, un tambor, techo de lata y una antena hecha con un colador."""
    _suelo(m, n); p0, p1, la, la2, vi, ro, bl = lej('#9a7443'), lej('#7a5a33'), lej('#8fa0ad'), lej('#768794'), lej('#5fa7c9', .05), lej('#e2572e', .06), lej('#f1ecdc', .05); H = 2.7
    es = [V(sx*.62, 0, sz*.62) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; ar = [V(q[0]*.72, H, q[2]*.72) for q in es]
    for a, b in zip(es, ar): m.tubo([a, (a + b)/2 + V(.01, 0, 0), b], [.070, .060, .054], p0, n=7, jit=.05); [m.tubo([a + (b - a)*u - Y*.02, a + (b - a)*u + Y*.02], [.078]*2, p1, n=7) for u in (.25, .5, .75)]
    for i in range(4):
        a, b, c, d = es[i], es[(i + 1) % 4], ar[i], ar[(i + 1) % 4]; [m.tubo([a + (c - a)*u, b + (d - b)*v], [.030, .028], p1, n=5, jit=.05) for u, v in ((.06, .46), (.46, .06), (.54, .94), (.94, .54))]
    for u in np.arange(.18, H, .24): k = 1 - .28*u/H; m.tubo([V(-.16, u, .62*k + .06), V(.16, u, .62*k + .06)], [.022]*2, p0, n=5)
    for s in (1, -1): m.tubo([V(s*.16, 0, .70), V(s*.16, H, .52)], [.024]*2, p1, n=5)
    for i in range(7): m.caja(V(-.78 + .26*i, H + .04, 0), X, Y, Z, (.122, .035, .86), (p0, p1)[i % 2], b=.1, jit=.05)
    for i in range(4):          # la baranda, con el escudo del ala
        g = TAU*i/4; u, w = V(math.cos(g), 0, -math.sin(g)), V(math.sin(g), 0, math.cos(g)); [m.caja(w*.84 + Y*(H + .26) + u*x, u, Y, w, (.128, .20, .018), (ro, bl)[k % 2], b=.12) for k, x in enumerate(np.linspace(-.70, .70, 6))]; m.tubo([w*.84 + Y*(H + .50) - u*.84, w*.84 + Y*(H + .50) + u*.84], [.028]*2, p1, n=6)
        for x in (-.80,): m.tubo([w*.80 + u*x + Y*H, w*.80 + u*x + Y*(H + 1.42)], [.036, .032], p0, n=6)
        for x in (-.40, .0, .40): m.caja(w*.72 + u*x + Y*(H + .88), u, Y, w, (.19, .32, .012), vi, b=.08)
    for k, (y, w) in enumerate(((1.42, 1.06), (1.54, .86), (1.66, .60), (1.76, .30))):
        for i in range(8): g = TAU*(i + .5)/8; u, d = V(math.cos(g), 0, -math.sin(g)), V(math.sin(g), 0, math.cos(g)); m.caja(d*w*.80 + Y*(H + y), u, uni(Y*.9 - d*-.35), uni(d - Y*.38), (w*.40, .016, .17), (la, la2)[(i + k) % 2], b=.1)
    c = V(0, H + 1.80, 0); m.tubo([c, c + Y*.62], [.026, .018], p1, n=6); e = uni(V(.5, .45, .8)); k = c + Y*.46; m.loft([ovalo(k + e*(.16*q*q), uni(np.cross(Y, e)), uni(np.cross(e, np.cross(Y, e))), .30*q, .30*q, n=12, p=2) for q in (.08, .4, .7, 1.0)], la, jit=.03, hueco=True); m.tubo([k, k + e*.26], [.014, .010], p1, n=5); m.gema(k + e*.28, e, .034, .03, ro, 'Foco', n=6)
def manga(m, n):
    """La manga de viento, bien inflada."""
    _suelo(m, n); ro, bl = lej('#f0702c', .04), lej('#f6f1e4', .04); m.tubo([V(0, 0, 0), V(.01, 1.3, 0), V(0, 2.75, 0)], [.046, .036, .030], lej('#9a7443'), n=7); m.gema(V(0, 2.80, 0), Y, .05, .05, lej('#e9b63f', .1), 'Pelo', n=7)
    e = uni(V(1, -.10, .12)); u = uni(np.cross(Y, e)); w = np.cross(e, u); P = lambda q: V(.10, 2.60, 0) + e*(1.45*q) - Y*.16*q*q + Y*.04*math.sin(q*9)
    for k in range(6): a, b = k/6, (k + 1)/6; m.loft([ovalo(P(a + (b - a)*t), u, w, .185*(1 - .52*(a + (b - a)*t)), .185*(1 - .52*(a + (b - a)*t)), n=11, p=2) for t in (0, .5, 1)], (ro, bl)[k % 2], jit=.02, hueco=True)
    m.tubo([P(0) + u*.19*math.cos(g) + w*.19*math.sin(g) for g in np.linspace(0, TAU, 13)], [.014]*13, lej('#5c6a78'), n=4); [m.tubo([V(0, 2.62, 0), P(0) + w*.18*s], [.008]*2, lej('#5c6a78'), n=4) for s in (1, -1)]
def tambores(m, n, r):
    """Combustible para plumas: jugo de bayas."""
    _suelo(m, n); C = (lej('#c8452e'), lej('#3f6f9e'), lej('#d99a35')); bl = lej('#f1ecdc', .05)
    for q, (x, y, z) in enumerate(((0, 0, 0), (.50, 0, .06), (.24, .58, .02))):
        c = V(x, y, z); m.loft([ovalo(c + Y*h, X, Z, w, w, n=13, p=2) for h, w in ((0, .20), (.02, .225), (.18, .222), (.20, .235), (.22, .222), (.36, .222), (.38, .235), (.40, .222), (.55, .225), (.57, .20))], C[q], jit=.03); m.gema(c + V(.02, .30, .228), Z, .085, .010, bl, 'Pelo', n=8); m.mechon(c + V(-.01, .25, .242), uni(V(.3, 1, 0)), .12, .022, .008, lej('#33507a', .05), lej('#6d8fbd', .05), arriba=Z); m.gema(c + V(.10, .575, .05), Y, .032, .02, lej('#4a5261'), 'Pelo', n=6)
def bandera(m, n):
    """La bandera del aire: un ala blanca sobre azul."""
    _suelo(m, n); az, az2, bl, na = lej('#2f5fb0', .06), lej('#274f95', .06), lej('#f5efdc', .04), lej('#f0702c', .04); m.tubo([V(0, 0, 0), V(.01, 1.4, 0), V(0, 2.9, 0)], [.036, .030, .024], lej('#9a6b3f'), n=7); m.gema(V(0, 2.95, 0), Y, .055, .07, lej('#e9b63f', .1), 'Pelo', n=7); on = lambda x: .10*math.sin(x*5.2)*min(1, x*1.4)
    for j in range(10): x0, x1 = .03 + .125*j, .03 + .125*(j + 1); a, b = V(x0, 2.42, on(x0)), V(x1, 2.42, on(x1)); e = uni(b - a); m.caja((a + b)/2 - Y*.05*x0, e, Y, np.cross(e, Y), (np.linalg.norm(b - a)/2 + .006, .37, .008), az if j % 4 < 2 else az2, b=.05); [m.caja((a + b)/2 - Y*(.05*x0 - s*.33), e, Y, np.cross(e, Y), (np.linalg.norm(b - a)/2 + .006, .035, .011), na, b=.05) for s in (1, -1)]
    for s in (1, -1):
        for lado in (1, -1):
            for k in range(5): x = .62 + lado*(.07 + .075*k); m.mechon(V(x, 2.44 - .015*k, on(x) + s*.020), uni(V(lado*.55, -.85 + .10*k, 0)), .27 - .025*k, .034, .008, bl, bl, arriba=Z*s)
        m.gema(V(.62, 2.44, on(.62) + s*.022), Z*s, .062, .012, na, 'Pelo', n=8)
def hangar(m, n):
    """Medio tonel de lata con la boca abierta y franjas de aviso."""
    _suelo(m, n); la = [lej(c) for c in ('#8496a4', '#93a5b2', '#778996')]; osc, am, ne = lej('#26313d', .08), lej('#f0b03a', .06), lej('#2c333d', .08); R_, L = 1.75, 2.0
    for j in range(8):
        for i in range(9): g0, g1 = math.pi*i/9, math.pi*(i + 1)/9; a, b = V(math.cos(g0)*R_, math.sin(g0)*R_*.92, 0), V(math.cos(g1)*R_, math.sin(g1)*R_*.92, 0); e = uni(b - a); d = V(0, 0, 1); m.caja((a + b)/2 + Z*(-L + L*2*(j + .5)/8), e, d, np.cross(e, d), (np.linalg.norm(b - a)/2 + .01, L/8 + .004, .022), la[(i*2 + j) % 3], b=.08)
    for i in range(14): g0, g1 = math.pi*i/14, math.pi*(i + 1)/14; a, b = V(math.cos(g0)*(R_ + .03), math.sin(g0)*(R_*.92 + .03), 0), V(math.cos(g1)*(R_ + .03), math.sin(g1)*(R_*.92 + .03), 0); e = uni(b - a); m.caja((a + b)/2 + Z*(L + .03), e, Z, np.cross(e, Z), (np.linalg.norm(b - a)/2 + .01, .06, .07), (am, ne)[i % 2], b=.1)
    for i in range(8): x = -R_ + 2*R_*(i + .5)/8; h = math.sqrt(max(0, R_**2 - x*x))*.92; m.caja(V(x, h/2, L*.30), X, Y, Z, (R_/8, h/2, .02), osc, b=0)
    c = V(0, 1.98, L + .06); m.caja(c, X, Y, Z, (.62, .19, .035), lej('#2f5fb0', .06), b=.15); [m.mechon(c + V(s*(.06 + .085*k), .04, .045), uni(V(s*.6, -.8 + .1*k, 0)), .20 - .02*k, .030, .008, lej('#f5efdc', .04), lej('#f5efdc', .04), arriba=Z) for s in (1, -1) for k in range(5)]; m.gema(c + V(0, .03, .045), Z, .06, .012, lej('#f0702c', .04), 'Pelo', n=8)
def blancos(m, n):
    """El blanco de práctica, lleno de plumas clavadas."""
    _suelo(m, n); pa, ro, az = lej('#f1ecdc', .05), lej('#d8392f', .05), lej('#33507a', .05); e = uni(V(0, .28, 1)); u = X; w = np.cross(e, u); c = V(0, .82, 0)
    for k, (r_, col) in enumerate(((.56, ro), (.44, pa), (.31, ro), (.18, pa), (.075, ro))): m.gema(c + e*(.012*k), e, r_, .022, col, 'Pelo', n=16)
    for s in (1, -1): m.tubo([c + X*s*.30 - Y*.30, V(s*.46, 0, .18)], [.030, .028], lej('#8a5a33'), n=6)
    m.tubo([c - e*.03, V(0, 0, -.55)], [.030, .028], lej('#8a5a33'), n=6); r = np.random.default_rng(8)
    for _ in range(7): g, q = r.uniform(0, TAU), r.uniform(.05, .42); p = c + u*math.cos(g)*q + w*math.sin(g)*q + e*.03; m.mechon(p, uni(e + u*r.uniform(-.3, .3) + w*r.uniform(-.1, .4)), .30, .034, .008, lej('#e8edf2', .03), az, arriba=Y)
def arbol(m, n, r):
    """Copa redonda de selva para cerrar el fondo."""
    _suelo(m, n); m.tubo([V(0, 0, 0), V(.05, .9, 0), V(-.03, 1.8, 0)], [.17, .12, .10], lej('#7a5a38', .30), n=7, jit=.06); C = [lej(c, .36) for c in ('#4d8a46', '#5f9d4e', '#417a40')]
    for k in range(11): g, h = r.uniform(0, TAU), r.uniform(0, 1); q = V(math.cos(g)*.52*(1 - .5*h), 1.80 + .75*h, math.sin(g)*.52*(1 - .5*h)); s = r.uniform(.50, .74); m.loft([ovalo(q + Y*s*y, X, Z, s*w, s*w, n=8, p=2.3, fase=float(k)) for y, w in ((-.72, .30), (-.42, .82), (0, 1.0), (.42, .80), (.72, .30))], C[k % 3], jit=.09)

# (qué, x, z, giro en grados, tamaño)
LUGARES = [('torre', 3.9, .4, -82, 1.0), ('manga', 2.75, 3.5, 0, 1.0), ('hangar', 6.2, 5.6, -112, 1.15), ('tambores', 2.9, -1.35, -60, 1.0), ('blancos', 3.0, 2.0, -80, .95), ('bandera', 2.7, -2.7, -78, .92), ('carpa', 6.3, -2.6, -70, 1.25), ('sacos', 2.75, 5.3, -86, 1.0), ('cajas', 4.6, 3.2, -80, 1.0), ('helecho', 4.9, 1.9, 0, 1.2), ('helecho', 3.6, -3.9, 0, 1.1), ('bambu', 5.3, -.6, -80, 1.05), ('bambu', 5.0, -5.2, -80, 1.1), ('arbol', 11.1, 1.8, 0, 1.38), ('arbol', 11.7, -5.5, 40, 1.56), ('arbol', 12.7, 6.5, 80, 1.66), ('arbol', 10.0, 11.2, 10, 1.47), ('arbol', 9.5, -10.2, 20, 1.47), ('arbol', 15.2, -1.0, 60, 1.93),
           ('torre', -4.6, 7.6, 120, 1.0), ('manga', -2.8, -3.6, 0, 1.0), ('sacos', -2.9, 1.2, 88, 1.0), ('tambores', -3.1, 3.4, 80, 1.0), ('bandera', -2.8, 5.0, 80, .92), ('hangar', -6.6, -2.6, 74, 1.15), ('carpa', -6.2, 2.8, 86, 1.25), ('helecho', -4.4, .2, 0, 1.2), ('bambu', -4.7, 5.2, 80, 1.1), ('neumaticos', -3.1, -1.2, 0, 1.0), ('helecho', -3.9, -5.4, 0, 1.1), ('arbol', -11.9, 0.8, 30, 1.56), ('arbol', -11.1, 8.0, 0, 1.47), ('arbol', -12.7, -7.5, 50, 1.75), ('arbol', -7.4, 13.8, 70, 1.47), ('arbol', -6.9, -13.0, 25, 1.47), ('bambu', -4.8, -7.6, 80, 1.0),
           ('arbol', -3.7, 19.4, 0, 1.75), ('arbol', 1.6, 20.5, 60, 2.02), ('arbol', 5.8, 18.2, 30, 1.66), ('arbol', -2.1, -18.8, 0, 1.93), ('arbol', 3.4, -18.0, 40, 1.75), ('bambu', 3.2, 12.0, 0, 1.2), ('bambu', -3.0, -12.4, 0, 1.2),
           *[('mata', s*(2.35 + .5*((k*7) % 3)/2), -8.5 + 1.9*k, 0, 1.0 + .15*(k % 3)) for k in range(11) for s in (1, -1)]]
CON_AZAR = ('bambu', 'helecho', 'sacos', 'neumaticos', 'cajas', 'mata', 'tambores', 'arbol')
def _arma(a):
    q, v, f_ = a; m = Modelo('Campo', 5 + v); m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Foco', (.08, .06, .04), emis=(1.0, .62, .22)); r = np.random.default_rng(40 + v*7 + len(q)); f = globals()[q]; f(*((m, 'A', r) if q in CON_AZAR else (m, 'A')))
    if q == 'pista': c = m.piezas['A']['caras']; m.piezas['A']['caras'] = [f_c for f_c in c if len(f_c[0]) >= 3 and abs(np.cross(np.asarray(f_c[0][1]) - f_c[0][0], np.asarray(f_c[0][2]) - f_c[0][0])[1]) > .9*np.linalg.norm(np.cross(np.asarray(f_c[0][1]) - f_c[0][0], np.asarray(f_c[0][2]) - f_c[0][0])) and np.mean(np.asarray(f_c[0])[:, 1]) > .001]          # solo la tapa de arriba
    if q not in ('pista', 'luces_pista'): m.hornear_luz(dist=.35, dirs=60, minimo=.45, gama=.85, tinte=(.96, .98, 1.0))
    m.escribir(f'{f_}.{os.getpid()}'); os.replace(f'{f_}.{os.getpid()}', f_)
class Aerodromo:
    def __init__(s, carpeta=None):
        carpeta = carpeta or os.path.join(tempfile.gettempdir(), 'piloto_campo'); os.makedirs(carpeta, exist_ok=True); s.P = []; hechos = {}; sello = int(os.path.getmtime(os.path.abspath(__file__)))
        for i, (q, x, z, g, e) in enumerate([('pista', 0, 0, 0, 1), ('luces_pista', 0, 0, 0, 1)] + LUGARES):
            v = i % 3 if q in ('bambu', 'helecho', 'mata', 'arbol') else 0
            if (q, v) not in hechos: f_ = os.path.join(carpeta, f'{q}_{v}_{sello}.glb'); hechos[(q, v)] = f_; os.path.exists(f_) or _arma((q, v, f_))
            h = math.radians(g); R = np.eye(4); R[:3, :3] = np.array([[math.cos(h), 0, math.sin(h)], [0, 1, 0], [-math.sin(h), 0, math.cos(h)]])*e; R[:3, 3] = (x, 0, z); s.P.append((hechos[(q, v)], R, q))
        s.esc = {}; s.escenas = {}
    def _t(s, st, i, luz):
        if i not in s.esc:
            f, R, q = s.P[i]; e = s.escenas.get(f) or Escena(f); s.escenas[f] = e; s.esc[i] = st.triangulos(e, {k: R @ v for k, v in e.componer(e.locales(None, 0)).items()}, **luz)
        return s.esc[i]
    def tris(s, st, camaras, luz={}, holgura=1.25):
        """camaras: lista de (ojo, foco). Quedan afuera los adornos que estarían entre el ojo y la acción en cualquiera de ellas."""
        L = []
        for i, (f, R, q) in enumerate(s.P):
            if i > 1 and any(_tapa(R[:3, 3], o, c, dict(torre=1.4, hangar=2.4, carpa=1.8, arbol=2.0, bambu=1.0).get(q, .8), holgura) for o, c in camaras): continue
            L.append(s._t(st, i, luz))
        return L
def _tapa(p, ojo, foco, r, hol):
    a, b = np.array([ojo[0], ojo[2]]), np.array([foco[0], foco[2]]); d = b - a; L = float(np.linalg.norm(d)); u = d/max(L, 1e-6); q = np.array([p[0], p[2]]) - a; lo = float(q @ u); la = abs(float(q @ np.array([-u[1], u[0]])))
    return -r < lo < L + .3 and la < r + hol*max(.25, min(1.0, lo/L))

def cielo_claro(cam=0.0, clave=42.0, alto=50.0):
    """Mañana despejada: sol tibio de costado, cielo profundo con nubes y pasto claro."""
    return dict(clave=(dire(cam + clave, alto), hx('fff1d8')*1.95), relleno=(dire(cam - 50, 20), hx('a9cdf2')*.40), contraluz=(dire(cam + 190, 30), hx('ffe6bd')*.66), amb=(hx('bcd6ee')*.66, hx('9aa386')*.38), borde=hx('fff0d0')*.22,
                cielo=(hx('d9ecf4')*.92, hx('9fcdec')*.86, hx('5f9fdc')*.80, hx('2f6cb8')*.78), lejos=hx('c4e0ee')*.90, sol=(dire(cam + 140, 34), np.array([1.0, .92, .74])*.75), nubes=1.0, estrellas=0.0,
                piso=dict(piedra=hx('86a052')*.62, junta=hx('7d984c')*.62, oro=hx('86a052'), emblema=0.0, reflejo=.0, niebla=26.0, baldosa=1.1))
if __name__ == '__main__':
    from lamina_personaje import *
    import multiprocessing as mp
    c = Aerodromo(); st = Estudio(960, 540, ss=2, R=2048); CAM = [(-58, 6, 6.5, 0, .9, .8), (-24, 7, 7.5, 0, 1.2, .5), (-130, 8, 7, 0, 1.0, 0), (64, 6, 7, 0, 1.0, 0), (-80, 3, 9, 0, 2.6, 0), (-40, 12, 12, 0, 1.6, 1)]
    def una(k): g, al, d, *f = CAM[k]; cm = camara(giro=math.radians(g), altura=math.radians(al), distancia=d, foco=f); return Image.fromarray(st.dibujar(c.tris(st, [(cm[0], f)], luz=LUZ_JUEGO), cm, fov=30, amb=cielo_claro(g), centro=(f[0], .5, f[2]), radio=7.0, vineta=.16))
    with mp.get_context('fork').Pool(3) as p: I = p.map(una, range(len(CAM)))
    o = Image.new('RGB', (1920, 540*3)); [o.paste(q, ((k % 2)*960, (k//2)*540)) for k, q in enumerate(I)]; o.save(sys.argv[1], quality=88)

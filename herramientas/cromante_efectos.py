"""Dibujos y formas de los hechizos de Cromante: dibujitos (chispas, copos, llamas, gotas de pintura, escamas...), manchas de pintura, escarcha,
y un .glb con el copo gigante y sus esquirlas.

    python3 herramientas/cromante_efectos.py [dibujitos manchas escarcha formas]          (todo en juego3d/mascotas/cromante/efectos)
"""
import math, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bastionte_efectos as BE
from bastionte_efectos import lienzo, borra, b8, nube, casco
from prismas import V, uni, marco
from piel_suave import Suave
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SAL = os.path.join(RAIZ, 'juego3d/mascotas/cromante/efectos'); TAU = 2*math.pi
def guarda(nom, *ca): Image.fromarray(np.dstack([b8(a) for a in ca])).save(os.path.join(SAL, nom + '.png')); print(nom, ca[0].shape)
def plano(n): y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; return x, -y

def copito(c, puntas=3, w=.050):
    """Un copo de seis brazos, con ramitas."""
    for i in range(6):
        c.save(); c.rotate(i*TAU/6); c.set_line_width(w*1.25); c.move_to(0, 0); c.line_to(0, .86); c.stroke(); c.set_line_width(w)
        for r, l in ((.36, .24), (.56, .22), (.74, .13))[:puntas]:
            for q in (1, -1): c.move_to(0, r); c.line_to(q*l*math.sin(math.pi/3), r + l*math.cos(math.pi/3)); c.stroke()
        c.restore()

def dibujitos(n=256):
    """16 en 4 x 4: suave, destello, chispa larga, corazón / zeta, gota de pintura, copo, llama / humo, humo, escama, aro / estrella, trozo de hielo, rayito, burbuja.
    RGB = luz propia del dibujo (se multiplica por el color), A = cuánto tapa."""
    x, y = plano(n); r = np.hypot(x, y); fin = np.clip((1 - r)/.12, 0, 1); un = np.ones_like(r); an = np.arctan2(x, y)
    halo = lambda a, w=12, f=.45: np.clip(np.maximum(a, borra(a, w)*f), 0, 1)
    suave = np.clip(np.exp(-(r/.40)**2) - .002, 0, 1)*fin
    ra = np.exp(-(np.abs(x)/.028 + (np.abs(y)/.62)**2)) + np.exp(-(np.abs(y)/.028 + (np.abs(x)/.62)**2)); d1, d2 = (x + y)/2**.5, (x - y)/2**.5; ra += .35*(np.exp(-(np.abs(d1)/.026 + (np.abs(d2)/.32)**2)) + np.exp(-(np.abs(d2)/.026 + (np.abs(d1)/.32)**2))); destello = np.clip(ra + np.exp(-(r/.12)**2) + .24*np.exp(-(r/.34)**2), 0, 1)*fin
    chispa = np.exp(-(x/.13)**2)*np.clip(1 - np.abs(y)**1.6, 0, 1)**1.3
    def corazon(c): c.move_to(0, -.70); c.curve_to(-.95, -.02, -.70, .72, -.30, .66); c.curve_to(-.10, .64, 0, .46, 0, .34); c.curve_to(0, .46, .10, .64, .30, .66); c.curve_to(.70, .72, .95, -.02, 0, -.70); c.fill()
    def zeta(c): c.set_line_width(.20); c.move_to(-.42, .50); c.line_to(.42, .50); c.line_to(-.42, -.50); c.line_to(.42, -.50); c.stroke()
    def gota(c): c.move_to(0, .80); c.curve_to(.13, .34, .48, .06, .48, -.28); c.arc_negative(0, -.28, .48, 0, -math.pi); c.curve_to(-.48, .06, -.13, .34, 0, .80); c.fill()
    g = lienzo(n, gota); vol = borra(g, 26); lug = np.clip(.62 + .40*(vol - .5), 0, 1) + .55*np.exp(-(((x + .17)/.10)**2 + ((y + .10)/.19)**2)) + .16*np.exp(-(((x - .16)/.16)**2 + ((y + .52)/.09)**2))
    co = lienzo(n, copito); cof = halo(co, 9, .55)
    # la llama: una lengua que se afina y se dobla
    yy = np.clip((y + .86)/1.72, 0, 1); cx = .16*np.sin(yy*4.2 + .4)*yy; an_ = .46*np.sqrt(np.clip(yy*3.2, 0, 1))*(1 - yy)**.80; q = np.clip(1 - np.abs(x - cx)/np.maximum(an_, 1e-3), 0, 1); nb = nube(n, 9, 5, 71); lla = np.clip((q*1.5 - .55*nb*yy)*1.25, 0, 1)*(y > -.90)*np.clip((y + .92)/.16, 0, 1); lla = borra(lla, 3); llu = np.clip(.55 + .65*q*(1 - yy*.55), 0, 1)
    H = []
    for j in range(2):
        az = np.random.RandomState(12 + j); al = np.zeros((n, n)); lu = np.zeros((n, n)); h = np.zeros((n, n))
        for _ in range(15): R = az.uniform(.22, .42); a = az.uniform(0, TAU); d = az.uniform(0, .70)*(1 - R*.6); px, py = d*math.cos(a), d*math.sin(a)*.9; w = 1 - ((x - px)**2 + (y - py)**2)/(R*R); e = np.sqrt(np.maximum(0, w))*R; m = (w > 0) & (e + R*.4 > h); h = np.where(m, e + R*.4, h); lu = np.where(m, .62 + .42*(y - py)/R, lu); al = np.maximum(al, np.clip(w*3, 0, 1))
        al = borra(al, 13)**1.2*np.clip((1 - r)/.22, 0, 1); H.append((np.clip(.25 + .75*borra(np.where(lu > 0, lu, .6), 9), 0, 1), al*(.84 + .16*nube(n, 10, 10, 40 + j))))
    # escama: una hoja redondeada con el canto encendido
    k = np.cos(an*3)*.055; es = np.clip((.70 + k - np.hypot(x, y*.86 - .02))/.02, 0, 1); can = np.clip((np.hypot(x, y*.86 - .02) - (.54 + k))/.10, 0, 1)*es; esl = np.clip(.52 + .30*(y + .4) + .55*can + .25*np.exp(-((x + .18)**2 + (y - .20)**2)/.05), 0, 1)
    aro = np.exp(-((r - .78)/.045)**2) + .30*np.exp(-((r - .74)/.13)**2)*(r < .86)
    def estrella(c): P = [((.80 if i % 2 == 0 else .38)*math.sin(TAU*i/10), (.80 if i % 2 == 0 else .38)*math.cos(TAU*i/10)) for i in range(10)]; c.set_line_width(.16); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.fill_preserve(); c.stroke()
    st = lienzo(n, estrella); sec = np.abs(((an/TAU*5) % 1) - .5)*2; stl = np.clip(.62 + .40*((((an/TAU*10) % 2) < 1)*1.0)*(.4 + .6*r) + .18*np.exp(-(r/.25)**2), 0, 1)
    def trozo(c): P = [(-.10, .84), (.26, .40), (.34, -.30), (.02, -.84), (-.30, -.34), (-.26, .30)]; c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.fill()
    tr = lienzo(n, trozo); trl = np.clip(.55 + .45*(x < (.10*y - .02))*1.0 - .20*(y < -.1)*(x > 0) + .30*np.exp(-np.abs(x - (.10*y - .02))/.03), 0, 1)
    def rayito(c): c.set_line_width(.085); P = [(-.12, .84), (.16, .46), (-.10, .30), (.20, -.06), (-.14, -.24), (.10, -.84)]; c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.stroke()
    ray = halo(lienzo(n, rayito), 11, .80)
    bu = np.clip((.80 - r)/.02, 0, 1)*(.10 + .90*np.clip((r - .52)/.28, 0, 1)**2.2) + .9*np.exp(-(((x + .34)/.12)**2 + ((y - .38)/.16)**2)) + .4*np.exp(-(((x - .36)/.09)**2 + ((y + .40)/.09)**2))
    C = [(un, suave), (un, destello), (un, chispa), (np.clip(.62 + .38*borra(lienzo(n, corazon), 20) + .4*np.exp(-(((x + .30)/.13)**2 + ((y - .34)/.12)**2)), 0, 1), halo(lienzo(n, corazon), 7, .3)), (un, halo(lienzo(n, zeta), 7, .3)), (np.clip(lug, 0, 1), g), (un, cof), (llu, lla), H[0], H[1], (esl, es), (un, np.clip(aro, 0, 1)*fin), (stl, st), (trl, tr), (un, ray), (un, np.clip(bu, 0, 1))]
    LU = np.vstack([np.hstack([C[f*4 + c][0] for c in range(4)]) for f in range(4)]); AL = np.vstack([np.hstack([C[f*4 + c][1] for c in range(4)]) for f in range(4)]); guarda('dibujitos', LU, LU, LU, AL)

def manchas(n=512):
    """Un salpicón de pintura visto de arriba: R = cuánta pintura hay (el borde está en 0.5), G = de qué color es cada gota, B = alto (para el brillo), A = cuándo llega (0 el centro)."""
    x, y = plano(n); az = np.random.RandomState(5); P = [(0, 0, .34)]
    for i in range(11): a = TAU*(i + az.uniform(-.3, .3))/11; d = az.uniform(.22, .40); P.append((d*math.cos(a), d*math.sin(a), az.uniform(.12, .22)))
    for i in range(16):
        a = az.uniform(0, TAU); d0 = az.uniform(.46, .60); R = az.uniform(.045, .075); L = az.uniform(.10, .26)
        for t in np.linspace(0, 1, 7): P.append(((d0 + L*t)*math.cos(a), (d0 + L*t)*math.sin(a), R*(1 - .55*math.sin(math.pi*t*.9)) if t < 1 else R*.9))
    for _ in range(26): a = az.uniform(0, TAU); d = az.uniform(.62, .93); P.append((d*math.cos(a), d*math.sin(a), az.uniform(.012, .036)))
    P = np.array(P); s = np.zeros((n, n)); mejor = np.full((n, n), 9.); idx = np.zeros((n, n), int); wx, wy = x + .035*(nube(n, 8, 8, 1) - .5), y + .035*(nube(n, 8, 8, 2) - .5)
    for i, (a, b, R) in enumerate(P): d = np.hypot(wx - a, wy - b); s += np.exp(-3.2*(d/R)**2)*1.25; e = d/R; idx = np.where(e < mejor, i, idx); mejor = np.minimum(mejor, e)
    campo = np.clip(s/1.0, 0, 1); f = np.clip(.5 + (s - .30)*1.6, 0, 1)*np.clip((1 - np.hypot(x, y))/.03, 0, 1); ide = az.uniform(0, 1, len(P)); ide[0] = .1; alto = borra(np.clip((f - .5)*6, 0, 1), 9); guarda('manchas', f, ide[idx], alto, np.clip(np.hypot(x, y), 0, 1))

def escarcha(n=512):
    """Helechos de escarcha que crecen desde el medio: R = los cristales, G = la nevada suave, B = azar para derretirse, A = cuándo llega."""
    az = np.random.RandomState(9); x, y = plano(n); r = np.hypot(x, y)
    def f(c):
        def rama(px, py, a, L, w, prof):
            k = 9; q = [(px, py)]; aa = a
            for i in range(k): aa += az.uniform(-.07, .07); q.append((q[-1][0] + L/k*math.cos(aa), q[-1][1] + L/k*math.sin(aa)))
            for i in range(k): c.set_line_width(w*(1 - i/k*.75)); c.move_to(*q[i]); c.line_to(*q[i + 1]); c.stroke()
            if prof: [rama(*q[i], aa + s*1.05, L*.42*(1 - i/k*.65), w*.55, prof - 1) for i in range(2, k) for s in (1, -1)]
        for i in range(12): rama(0, 0, TAU*(i + az.uniform(-.16, .16))/12, az.uniform(.70, .92), .020, 2)
    cr = lienzo(n, f); sua = np.clip((1 - r)/.55, 0, 1)**.8*(.35 + .65*nube(n, 13, 13, 4)); fin = np.clip((1 - r)/.06, 0, 1); guarda('escarcha', np.clip(cr + borra(cr, 3)*.4, 0, 1)*fin, np.clip(sua + borra(cr, 11)*.8, 0, 1)*fin, nube(n, 22, 22, 6), np.clip(r, 0, 1))

def formas():
    m = Suave('formas', 5); m.jit, m.jit_p = 0, 0; m.material('Hielo', (.56,)*3); BE.plano(m, 'Mesa'); quedan = []; X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
    def nueva(n): m.pieza(n, (0, 0, 0)); quedan.append(n); m.en(n)
    nueva('Copo'); bl = V(1, 1, 1)          # el copo gigante: acostado (gira sobre Y), con todas sus barras cortadas en rombo
    def barra(a, b, w0, w1, h0, h1, punta=.7):
        d = uni(b - a); la = uni(np.cross(Y, d)); L = np.linalg.norm(b - a); S = [np.array([p + la*w, p + Y*h, p - la*w, p - Y*h]) for p, w, h in ((a, w0, h0), (a + d*L*punta, w1, h1), (b, w1*.04, h1*.04))]; m.loft(S, bl, 'Hielo', (True, False), jit=0)
    for i in range(6):
        an = i*TAU/6; dr = V(math.sin(an), 0, math.cos(an)); barra(dr*.08, dr*1.0, .062, .050, .050, .036, .84)
        for r, L, w in ((.34, .27, .042), (.54, .29, .040), (.74, .17, .032)):
            for s in (1, -1): a2 = an + s*TAU/6; barra(dr*r, dr*r + V(math.sin(a2), 0, math.cos(a2))*L, w, w*.86, .034, .028, .72)
        c = dr*.915; la = V(dr[2], 0, -dr[0]); m.loft([np.array([c + (dr*math.cos(q)*1.25 + la*math.sin(q)*.80)*.072*f + Y*h for q in np.arange(6)*TAU/6]) for f, h in ((.45, .052), (1.0, .018), (1.0, -.018), (.45, -.052))], bl, 'Hielo', (True, True), jit=0)          # la lenteja de cada punta
    m.loft([np.array([V(math.sin(q), 0, math.cos(q))*.235*f + Y*h for q in np.arange(6)*TAU/6 + TAU/12]) for f, h in ((.10, .090), (.62, .078), (1.0, .026), (1.0, -.026), (.62, -.078), (.10, -.090))], bl, 'Hielo', (True, True), jit=0)
    for j in range(3):
        nueva(f'Esquirla_{j + 1}'); az = np.random.RandomState(31 + j); P = az.normal(0, 1, (9, 3)); P = P/np.linalg.norm(P, axis=1)[:, None]*(.20, .52, .17)*az.uniform(.75, 1.0, (9, 1)); P[0] = (.02, .62, 0); P[1] = (-.03, -.58, .02)
        for t in casco(P): q = P[list(t)]; m.cara(q, uni(np.cross(q[1] - q[0], q[2] - q[0])), bl, 'Hielo')
    BE.escribe(m, quedan, os.path.join(SAL, 'formas.glb'))

if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True); que = sys.argv[1:] or ['dibujitos', 'manchas', 'escarcha', 'formas']
    for q in que: globals()[q]()
    if not os.path.exists(os.path.join(SAL, 'ruido.png')): shutil.copy(os.path.join(BE.SAL, 'ruido.png'), SAL)

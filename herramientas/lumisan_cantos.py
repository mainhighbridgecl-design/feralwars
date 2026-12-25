"""Dibujos y formas de los tres cantos de Lumisán: texturas chicas y un .glb con las flores, los lotos, los remolinos y las plumas.

    python3 herramientas/lumisan_cantos.py          (todo en juego3d/mascotas/lumisan/cantos)

Las formas llevan, para sus sombreadores (flora.gdshader, remolino.gdshader):
  UV  = (altura de 0 a 1: cuánto la mece el viento · 1 pétalo, 0.5 centro, 0 tallo y hojas)
  UV2 = (radio, altura) de ese punto con la flor cerrada: el sombreador abre el botón
"""
import json, math, os, struct, sys
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import rgb, uni, color8

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SAL = os.path.join(RAIZ, 'juego3d/mascotas/lumisan/cantos'); TAU = 2*math.pi

# ------------------------------------------------------------------ texturas
def lienzo(n, f):
    """Dibuja en blanco con cairo (coordenadas de -1 a 1, y hacia arriba) y devuelve la cobertura de 0 a 1."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s); c.translate(n/2, n/2); c.scale(n/2, -n/2); c.set_source_rgba(1, 1, 1, 1); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); f(c); s.flush()
    return np.frombuffer(bytes(s.get_data()), np.uint8).reshape(n, n, 4)[..., 3].astype(np.float32)/255
def borra(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)/255
def con_halo(a, r=9, fuerza=.62):
    """Forma nítida con un halo de luz alrededor: el blanco es la forma, el alfa junta las dos."""
    h = borra(a, r)*fuerza; al = np.clip(np.maximum(a, h), 0, 1); return al, np.clip(.55 + .45*a, 0, 1)
def guarda(nom, al, luz=None):
    luz = np.ones_like(al) if luz is None else luz; g = (np.clip(luz, 0, 1)*255 + .5).astype(np.uint8); Image.fromarray(np.dstack([g, g, g, (np.clip(al, 0, 1)*255 + .5).astype(np.uint8)])).save(os.path.join(SAL, nom + '.png')); print(nom, al.shape)

def cabeza_nota(c, x, y, r=.17, vacia=False):
    c.save(); c.translate(x, y); c.rotate(.38); c.scale(1.28, .92); c.arc(0, 0, r, 0, TAU); c.restore()
    if vacia: c.set_line_width(.065); c.stroke()
    else: c.fill()
def negra(c): cabeza_nota(c, -.12, -.48); c.set_line_width(.075); c.move_to(.075, -.44); c.line_to(.075, .56); c.stroke()
def corchea(c):
    negra(c); c.move_to(.045, .59); c.curve_to(.10, .30, .46, .26, .36, -.12); c.curve_to(.36, .08, .20, .16, .06, .20); c.close_path(); c.fill()
def doble(c):
    cabeza_nota(c, -.46, -.48, .155); cabeza_nota(c, .30, -.40, .155); c.set_line_width(.070); c.move_to(-.285, -.45); c.line_to(-.285, .44); c.move_to(.475, -.37); c.line_to(.475, .52); c.stroke()
    for y in (.0, -.20): c.move_to(-.32, .47 + y); c.line_to(.51, .56 + y); c.line_to(.51, .43 + y); c.line_to(-.32, .34 + y); c.close_path(); c.fill()
def blanca(c): cabeza_nota(c, -.12, -.48, .165, True); c.set_line_width(.070); c.move_to(.075, -.42); c.line_to(.075, .56); c.stroke()

def hoja(c):
    c.move_to(0, -.92); c.curve_to(.62, -.50, .62, .28, 0, .92); c.curve_to(-.62, .28, -.62, -.50, 0, -.92); c.fill()
def petalo(c):
    c.move_to(0, -.88); c.curve_to(.40, -.60, .78, .20, .34, .72); c.curve_to(.20, .88, .08, .78, 0, .62); c.curve_to(-.08, .78, -.20, .88, -.34, .72); c.curve_to(-.78, .20, -.40, -.60, 0, -.88); c.fill()
def gota(c): c.move_to(0, .92); c.curve_to(.16, .42, .56, .10, .56, -.32); c.arc_negative(0, -.32, .56, 0, -math.pi); c.curve_to(-.56, .10, -.16, .42, 0, .92); c.fill()
def pluma(c):
    c.move_to(-.02, -.95); c.curve_to(.50, -.55, .46, .40, .16, .95); c.curve_to(-.24, .62, -.46, -.20, -.02, -.95); c.fill()
def dibujos():
    n = 128; A = [con_halo(lienzo(n, f)*1.0) for f in (negra, corchea, doble, blanca)]; guarda('notas', np.hstack([a for a, _ in A]), np.hstack([l for _, l in A]))
    y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; y = -y; r = np.hypot(x, y); an = np.arctan2(y, x)
    a = lienzo(n, hoja); nerv = np.exp(-(x/.045)**2)*.55 + .30*np.exp(-(((np.abs(x)*1.0 - y*.8 + 4) % .30 - .15)/.035)**2)*(np.abs(x) > .05); guarda('hoja', np.maximum(a, borra(a, 7)*.42), np.where(a > .4, .62 + .38*(1 - np.abs(x)*1.2) + nerv*.35, .7))
    a = lienzo(n, petalo); guarda('petalo', np.maximum(a, borra(a, 6)*.35), .70 + .30*np.clip((y + .9)/1.7, 0, 1) - .12*np.exp(-(x/.05)**2)*(y < .4))
    a = lienzo(n, gota); borde = np.clip(a - borra(a, 6), 0, 1)*2.2; br = np.exp(-(((x + .20)/.13)**2 + ((y + .20)/.24)**2)); guarda('gota', np.maximum(a*(.52 + .48*np.clip(borde, 0, 1)) + br*.7, borra(a, 7)*.35), .55 + .45*np.clip(borde + br*1.5, 0, 1))
    an_ = np.exp(-((r - .74)/.055)**2) + .35*np.exp(-((r - .66)/.14)**2) + .10*(r < .74); br = np.exp(-(((x + .34)/.13)**2 + ((y - .36)/.10)**2)) + .5*np.exp(-(((x - .38)/.07)**2 + ((y + .40)/.05)**2)); guarda('burbuja', np.clip(an_*(.55 + .45*np.sin(an - .8)**2) + br, 0, 1)*(r < .97))
    a = lienzo(n, pluma); ca = x - .10*np.sin((y + 1)*1.4) + .02; bar = .5 + .5*np.cos((y*1.0 + np.abs(ca)*1.5)*34); guarda('pluma', np.maximum(a*(.80 + .20*bar), borra(a, 7)*.32), .74 + .26*bar - .35*np.exp(-(ca/.03)**2))
    ra = np.exp(-(np.abs(x)/.028 + (np.abs(y)/.62)**2.0)) + np.exp(-(np.abs(y)/.028 + (np.abs(x)/.62)**2.0)); guarda('destello', np.clip(ra + np.exp(-(r/.12)**2) + .30*np.exp(-(r/.34)**2), 0, 1)*np.clip((1 - r)/.15, 0, 1))
    guarda('suave', np.clip(np.exp(-(r/.40)**2) - .002, 0, 1)*np.clip((1 - r)/.2, 0, 1)); guarda('trazo', np.exp(-(x/.10)**2)*np.clip(1 - np.abs(y)**1.5, 0, 1)**1.4)
    guarda('anillo', (np.exp(-((r - .82)/.055)**2) + .45*np.exp(-((r - .52)/.05)**2))*(r < 1))
    # rosetas que se abren en el suelo, bajo cada aliado
    k = np.abs(((an/TAU*6) % 1) - .5)*2; ho = np.clip((np.sin(np.pi*np.clip((r - .20)/.62, 0, 1))**.8*.86 - k)/.10, 0, 1)*(r > .2); aro = np.exp(-((r - .90)/.030)**2) + .5*np.exp(-((r - .80)/.018)**2); guarda('roseta_vida', np.clip(ho*(.45 + .55*np.exp(-((k - .02)/.10)**2)) + aro + .5*np.exp(-(r/.16)**2), 0, 1)*(r < 1))
    on = sum(np.exp(-((r - q - .022*np.sin(an*6 + q*30))/.022)**2)*w for q, w in ((.88, 1), (.66, .7), (.44, .5), (.24, .4))); guarda('roseta_mana', np.clip(on + .18*np.exp(-(r/.6)**2), 0, 1)*(r < 1))
    es = ((an/TAU*4 + r*1.15) % 1); ci = np.exp(-((es - .5)/.13)**2)*np.clip((r - .14)/.2, 0, 1)*np.clip((.90 - r)/.12, 0, 1); guarda('roseta_viento', np.clip(ci + np.exp(-((r - .91)/.026)**2)*(.35 + .65*(es > .25)), 0, 1)*(r < 1))
    # agua: red de luz que se repite sin costura (distancia a la segunda celda menos la primera), y otra más ancha en el verde
    def celdas(n, k, semilla):
        az = np.random.RandomState(semilla); P = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + az.uniform(.12, .88, (k*k, 2)))/k; Y, X = np.mgrid[0:n, 0:n]/n; D = []
        for px, py in P: dx = np.abs(X - px); dy = np.abs(Y - py); D.append(np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)))
        D = np.sort(np.stack(D), 0); return (D[1] - D[0])*k
    m = 256; c1 = np.exp(-(celdas(m, 5, 3)/.085)**1.25); c2 = np.exp(-(celdas(m, 3, 8)/.20)**1.2); Image.fromarray((np.dstack([c1, c2, np.zeros_like(c1)])*255).astype(np.uint8)).save(os.path.join(SAL, 'agua.png'))
    # viento: hebras largas que se repiten
    az = np.random.RandomState(4); v = np.zeros((m, m)); X = np.arange(m)/m
    for _ in range(54):
        y0 = az.uniform(0, 1); x0 = az.uniform(0, 1); la = az.uniform(.22, .80); w = az.uniform(.004, .017); f = az.uniform(.35, 1); u = ((X - x0) % 1)/la; e = np.where(u < 1, np.sin(np.pi*np.clip(u, 0, 1))**1.3, 0); yy = y0 + .020*np.sin(TAU*(X + x0)*1); d = np.abs(((np.arange(m)[:, None]/m - yy[None]) + .5) % 1 - .5); v = np.maximum(v, f*e[None]*np.exp(-(d/w)**2))
    fr = np.fft.rfft2(az.normal(0, 1, (m, m))); fy, fx = np.fft.fftfreq(m)[:, None]*m, np.fft.rfftfreq(m)[None]*m; q = np.fft.irfft2(fr*np.exp(-((fx/3.0)**2 + (fy/6.0)**2)), (m, m)); q = (q - q.min())/(q.max() - q.min()); Image.fromarray((np.dstack([v, q, np.zeros_like(v)])*255).astype(np.uint8)).save(os.path.join(SAL, 'viento.png')); print('agua y viento')

# ------------------------------------------------------------------ formas
class Forma:
    def __init__(s): s.P, s.N, s.C, s.U, s.V, s.I = [], [], [], [], [], []
    def malla(s, G, col, uv, uv2=None, doble=True):
        """G[i][k] puntos; col(i, k) -> color y alfa; uv(i, k); uv2(i, k) = (radio, alto) cerrada."""
        G = np.asarray(G, float); a, b = G.shape[:2]; N = np.zeros_like(G)
        for i in range(a - 1):
            for k in range(b - 1): n = np.cross(G[i + 1, k + 1] - G[i, k], G[i + 1, k] - G[i, k + 1]); [N.__setitem__(q, N[q] + n) for q in ((i, k), (i + 1, k), (i, k + 1), (i + 1, k + 1))]
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True)); o = len(s.P)
        for i in range(a):
            for k in range(b): c, al = col(i, k); s.P.append(G[i, k]); s.N.append(N[i, k] if N[i, k][1] >= 0 or not doble else -N[i, k]); s.C.append((*c, al)); s.U.append(uv(i, k)); s.V.append(uv2(i, k) if uv2 else (0, 0))
        for i in range(a - 1):
            for k in range(b - 1): q = o + i*b + k; s.I += [(q, q + b, q + b + 1), (q, q + b + 1, q + 1)]
LUZ = .56          # el sol del juego dobla lo que ilumina

def tallo(f, alto, r=.012, c0='#2f8f4e', c1='#7fe07a', curva=(0, 0)):
    for q in (0, math.pi/2): d = np.array((math.cos(q), 0, math.sin(q)))*r; f.malla([[np.array((curva[0]*t*t, alto*t, curva[1]*t*t)) + d*s_*(1 - .4*t) for s_ in (-1, 1)] for t in (0, .5, 1)], lambda i, k: ((1 - i/2)*rgb(c0)*LUZ + i/2*rgb(c1)*LUZ, 1.0), lambda i, k: (alto*i/2, 0))
def hoja3(f, base, dir_, largo, ancho, sube, c0, c1, al=1.0, dobla=.35, nu=4, puntas=.75):
    dir_ = uni(np.asarray(dir_, float)*(1, 0, 1)); la = np.array((-dir_[2], 0, dir_[0])); G = []
    for i in range(nu + 1): u = i/nu; w = ancho*math.sin(math.pi*min(1, .10 + .90*u)**puntas)**.9*(1 if i < nu else 0); c = np.asarray(base, float) + dir_*largo*u + np.array((0, sube*u - dobla*largo*u*u, 0)); G.append([c - la*w + (0, w*.42, 0), c, c + la*w + (0, w*.42, 0)])
    f.malla(G, lambda i, k: ((rgb(c0)*(1 - i/nu) + rgb(c1)*i/nu)*LUZ*(1.0 if k != 1 else .86), al), lambda i, k: (max(0, base[1] + sube*i/nu), 0))
def petalos(f, n, y, abierta, cerrada, ancho, colores, giro=0.0, nu=5, punta=1.0, al=1.0):
    """abierta(u) y cerrada(u) -> (radio, alto) a lo largo del pétalo."""
    for j in range(n):
        a = TAU*j/n + giro; d = np.array((math.cos(a), 0, math.sin(a))); la = np.array((-d[2], 0, d[0])); G, V_ = [], []
        for i in range(nu + 1):
            u = i/nu; w = ancho*math.sin(math.pi*(.08 + .92*u)**punta)**.8*(1 if i < nu else .12); r, h = abierta(u); rc, hc = cerrada(u); fi, vi = [], []
            for s_ in (-1, 0, 1): fi.append(d*r + la*w*s_ + np.array((0, y + h + abs(s_)*w*.28, 0))); vi.append((rc*(1.0 if s_ == 0 else .86), y + hc))
            G.append(fi); V_.append(vi)
        f.malla(G, lambda i, k: ((rgb(colores[0])*(1 - i/nu) + rgb(colores[1])*i/nu)*LUZ*(1.0 if k != 1 else .90), al), lambda i, k: (y, 1.0), lambda i, k, V_=V_: V_[i][k])
def centro(f, y, r, col, al=.42, n=8, alto=.5):
    f.malla([[np.array((r*q*math.cos(a), y + r*alto*(1 - q*q), r*q*math.sin(a))) for a in np.linspace(0, TAU, n + 1)] for q in (1, .62, .02)], lambda i, k: (rgb(col)*(1.0 if i else .8), al), lambda i, k: (y, .5))

def formas():
    F = {}
    f = F['Flor'] = Forma(); y = .30; tallo(f, y, .016)
    for a in (.4, 2.6, 4.6): hoja3(f, (0, .05, 0), (math.cos(a), 0, math.sin(a)), .24, .055, .10, '#2c9a55', '#9af08a')
    petalos(f, 6, y, lambda u: (.035 + .235*u, .055*math.sin(u*2.6) - .050*u*u), lambda u: (.030 + .052*math.sin(math.pi*min(1, u*1.05)), .215*u), .092, ('#ff8fb0', '#fff2f6'), 0, punta=.80)
    petalos(f, 6, y + .012, lambda u: (.022 + .150*u, .085*math.sin(u*2.3)), lambda u: (.022 + .036*math.sin(math.pi*min(1, u*1.05)), .185*u), .070, ('#ff6f9c', '#ffd3e2'), TAU/12, punta=.80); centro(f, y + .022, .048, '#ffe08a')
    f = F['Corola'] = Forma(); y = .0          # la misma flor, sin tallo: la de los compases, que flota
    petalos(f, 7, y, lambda u: (.040 + .285*u, .070*math.sin(u*2.6) - .050*u*u), lambda u: (.036 + .062*math.sin(math.pi*min(1, u*1.05)), .265*u), .098, ('#ff7fa6', '#fff2f6'), 0, punta=.80)
    petalos(f, 7, y + .014, lambda u: (.026 + .185*u, .105*math.sin(u*2.3)), lambda u: (.026 + .042*math.sin(math.pi*min(1, u*1.05)), .225*u), .076, ('#ff5f92', '#ffd0e0'), TAU/14, punta=.80); centro(f, y + .026, .058, '#ffe08a', al=.46)
    for a in (.0, 2.1, 4.2): hoja3(f, (0, -.01, 0), (math.cos(a), 0, math.sin(a)), .30, .070, .02, '#2c9a55', '#9af08a', dobla=.28)
    f = F['Florcita'] = Forma(); y = .15; tallo(f, y, .009); hoja3(f, (0, .02, 0), (1, 0, .4), .11, .026, .05, '#2c9a55', '#8fe884'); hoja3(f, (0, .02, 0), (-.8, 0, -.6), .10, .024, .05, '#2c9a55', '#8fe884')
    petalos(f, 5, y, lambda u: (.012 + .085*u, .016*math.sin(u*2.8)), lambda u: (.012 + .018*math.sin(math.pi*u), .075*u), .038, ('#ffd0dd', '#ffffff'), 0, nu=3, punta=.8); centro(f, y + .006, .020, '#ffd860', n=6)
    f = F['Trebol'] = Forma()
    for q, (rx, rz, h, es) in enumerate(((0, 0, .11, 1.0), (.10, .05, .075, .78), (-.06, .10, .09, .85))):
        o = np.array((rx, 0, rz)); d = np.array((.007, 0, 0)); f.malla([[o + d*s_ + (0, h*t, 0) for s_ in (-1, 1)] for t in (0, 1)], lambda i, k: (rgb('#2f8f4e')*LUZ, 1.0), lambda i, k, h=h: (h*i, 0))
        for j in range(3):
            a = TAU*j/3 + q*.7; di = np.array((math.cos(a), 0, math.sin(a))); la = np.array((-di[2], 0, di[0])); L_ = .075*es; G = [[o + (0, h, 0) + di*L_*u + la*w*s_*L_ + (0, .012*abs(s_) - .010*u, 0) for s_ in (-1, 0, 1)] for u, w in ((.02, .02), (.45, .40), (.85, .52))]; G.append([o + (0, h, 0) + di*L_*1.06 + la*.34*s_*L_ + (0, .0, 0) if s_ else o + (0, h, 0) + di*L_*.90 for s_ in (-1, 0, 1)])
            f.malla(G, lambda i, k: ((rgb('#3fb65e')*(1 - i/3) + rgb('#b6f79a')*i/3)*LUZ*(1.0 if k != 1 else 1.18), 1.0), lambda i, k, h=h: (h, 0))
    f = F['Brote'] = Forma()
    for j, (a, l, h) in enumerate(((.2, .10, .30), (2.2, .12, .24), (4.1, .09, .27), (5.4, .13, .18))): hoja3(f, (0, 0, 0), (math.cos(a), 0, math.sin(a)), l, .020, h, '#1f8a4a', '#aef58c', dobla=.9, nu=4, puntas=.62)
    f = F['Hiedra'] = Forma(); hoja3(f, (0, .0, 0), (0, 0, 1), .19, .070, .075, '#2aa257', '#c4ffa4', dobla=.55, nu=5, puntas=.62)          # la corona del borde
    f = F['Loto'] = Forma()
    hj = [[np.array((r*math.cos(a), .012 + .010*(r/.30)**2, r*math.sin(a))) for a in np.linspace(.25, TAU - .25, 15)] for r in (.03, .18, .30)]; f.malla(hj, lambda i, k: ((rgb('#1f6fa8')*(1 - i/2) + rgb('#55c8e8')*i/2)*LUZ, 1.0), lambda i, k: (.0, 0))
    petalos(f, 8, .035, lambda u: (.040 + .225*u, .020 + .105*u*u), lambda u: (.032 + .060*math.sin(math.pi*min(1, u*1.02)), .245*u), .062, ('#5aa8ff', '#f2fbff'), 0, punta=.62)
    petalos(f, 7, .050, lambda u: (.028 + .140*u, .030 + .130*u), lambda u: (.024 + .040*math.sin(math.pi*min(1, u*1.02)), .215*u), .048, ('#7fc4ff', '#ffffff'), .3, punta=.62); centro(f, .075, .042, '#bff4ff', al=.45, alto=.8)
    f = F['Remolino'] = Forma()          # un embudo de aire (UV2.y = 1; UV = alto, vuelta) y dos cintas que lo envuelven (UV = a lo largo, a lo ancho)
    n, b = 12, 22; f.malla([[((.045 + .27*(i/n)**1.45)*math.cos(TAU*k/b), .01 + .92*i/n, (.045 + .27*(i/n)**1.45)*math.sin(TAU*k/b)) for k in range(b + 1)] for i in range(n + 1)], lambda i, k: ((1, 1, 1), 1.0), lambda i, k, n=n, b=b: (i/n, k/b), lambda i, k: (0, 1.0), doble=False)
    for j in range(2):
        n = 26; G = []
        for i in range(n + 1): t = i/n; a = TAU*(j/2 + 1.30*t); r = .075 + .33*t**1.35; h = .03 + .84*t; w = .040*(.35 + .65*t); G.append([(r*math.cos(a), h + w*s_, r*math.sin(a)) for s_ in (-1, 1)])
        f.malla(G, lambda i, k: ((1, 1, 1), 1.0), lambda i, k, n=n: (i/n, float(k)), lambda i, k, j=j: (j/2, 0), doble=False)
    f = F['Pluma'] = Forma(); n = 6; G = []
    for i in range(n + 1): u = i/n; w = .040*math.sin(math.pi*(.06 + .92*u)**.75)**.8*(1 if i < n else .1); c = np.array((0, .035*math.sin(u*2.6), -.13 + .26*u)); G.append([c + (-w, w*.30, -.018), c, c + (w, w*.30, -.018)])
    f.malla(G, lambda i, k: ((rgb('#b98aff')*(1 - i/n) + rgb('#fff0fb')*i/n)*LUZ*(1.0 if k != 1 else .82), 1.0), lambda i, k, n=n: (i/n, 0))
    return F

def escribir(F, ruta):
    buf = bytearray(); bv, ac, ms, nd = [], [], [], []
    def dato(a, tipo, comp, ob, mm=False, norm=False):
        while len(buf) % 4: buf.append(0)
        a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=ob)); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
        if norm: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        ac.append(d); return len(ac) - 1
    for n, f in F.items():
        I = np.array(f.I, np.uint16).reshape(-1); at = dict(POSITION=dato(np.array(f.P, np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(np.array(f.N, np.float32), 'VEC3', 5126, 34962), COLOR_0=dato(color8(np.array(f.C)), 'VEC4', 5121, 34962, norm=True), TEXCOORD_0=dato(np.array(f.U, np.float32), 'VEC2', 5126, 34962), TEXCOORD_1=dato(np.array(f.V, np.float32), 'VEC2', 5126, 34962))
        ms.append(dict(name=n, primitives=[dict(attributes=at, indices=dato(I, 'SCALAR', 5123, 34963), material=0)])); nd.append(dict(name=n, mesh=len(ms) - 1)); print(n, len(f.I), 'triángulos')
    while len(buf) % 4: buf.append(0)
    g = dict(asset=dict(version='2.0', generator='lumisan_cantos.py'), scene=0, scenes=[dict(nodes=list(range(len(nd))))], nodes=nd, meshes=ms, materials=[dict(name='Canto', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.7))], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))])
    js = json.dumps(g, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
    with open(ruta, 'wb') as o: o.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); o.write(struct.pack('<II', len(js), 0x4E4F534A)); o.write(js); o.write(struct.pack('<II', len(buf), 0x004E4942)); o.write(buf)

if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True); dibujos(); escribir(formas(), os.path.join(SAL, 'formas.glb'))

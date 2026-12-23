"""Dibujos y formas de los tiros de Astarco: dibujitos (los comunes más los suyos: plumón, pétalo, pluma y florcita) y un .glb con la flecha y las matas que brotan.

    python3 herramientas/astarco_efectos.py [dibujitos formas]          (todo en juego3d/mascotas/astarco/efectos)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bastionte_efectos as BE
from bastionte_efectos import lienzo, borra, b8, nube
from prismas import V, uni, rgb, ovalo, marco, curva
from piel_suave import Suave
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SAL = os.path.join(RAIZ, 'juego3d/mascotas/astarco/efectos'); TAU = 2*math.pi; X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
def plano(n): y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; return x, -y

def dibujitos(n=256):
    """Parte de los dibujitos de Zarpamiel y cambia los suyos: 6 = plumón, 7 = pétalo, 10 = nota de los piídos, 14 = pluma larga, 15 = florcita."""
    im = np.asarray(Image.open(os.path.join(RAIZ, 'juego3d/mascotas/zarpamiel/efectos/dibujitos.png')).convert('RGBA')).astype(float)/255; x, y = plano(n); un = np.ones_like(x); r = np.hypot(x, y); az = np.random.RandomState(3)
    def pone(k, lu, al): f, c = divmod(k, 4); im[f*n:(f + 1)*n, c*n:(c + 1)*n, :3] = np.clip(lu, 0, 1)[..., None]; im[f*n:(f + 1)*n, c*n:(c + 1)*n, 3] = np.clip(al, 0, 1)
    # plumón: un cañón curvo y muchas barbas finas, sueltas abajo
    def plumon(c):
        P = [(.10 + .34*math.sin(t*1.7 - .9), -.78 + 1.5*t) for t in np.linspace(0, 1, 26)]; c.set_line_cap(1); c.set_line_width(.035); c.move_to(*P[0]); [c.line_to(*p) for p in P]; c.stroke()
        for i, (px, py) in enumerate(P[4:]):
            u = i/21; L = .52*math.sin(math.pi*min(1, .14 + .86*u)**.8)**.8
            for s in (-1, 1):
                for j in range(4): a = s*(1.05 - .55*u + az.uniform(-.12, .12)) + .25; l = L*az.uniform(.78, 1.08); c.set_line_width(.030); c.move_to(px, py); c.curve_to(px + math.sin(a)*l*.4, py + math.cos(a)*l*.25, px + math.sin(a)*l*.8, py + math.cos(a)*l*.55, px + math.sin(a)*l, py + math.cos(a)*l*.95); c.stroke()
    a = lienzo(n, plumon); pone(6, .82 + .18*np.clip(y + .4, 0, 1) - .16*np.clip(-x*.6 - .1, 0, 1), np.maximum(a, borra(a, 3)*.75))
    # pétalo de copihue: angosto arriba, redondo y con punta abajo
    def pet(c): c.move_to(-.05, .90); c.curve_to(-.42, .55, -.62, -.30, -.20, -.70); c.curve_to(-.10, -.80, -.02, -.86, .03, -.93); c.curve_to(.08, -.84, .16, -.78, .26, -.68); c.curve_to(.64, -.24, .40, .55, .05, .90); c.close_path(); c.fill()
    a = lienzo(n, pet); pone(7, .70 + .30*np.clip(.55 - y*.55, 0, 1) - .16*np.exp(-(x/.05)**2)*(y > -.8) + .10*np.cos(x*26)*.5, a)
    # pluma larga de garza, con su cañón que asoma
    def plu(c): c.move_to(-.03, -.62); c.curve_to(-.30, -.40, -.30, .30, .02, .94); c.curve_to(.30, .40, .26, -.36, .03, -.62); c.close_path(); c.fill(); c.set_line_width(.045); c.move_to(0, -.97); c.line_to(0, -.5); c.stroke()
    a = lienzo(n, plu); ba = .5 + .5*np.sin((np.abs(x)*1.6 - y)*46); pone(14, .78 + .20*np.clip(y*.5 + .5, 0, 1) - .22*np.exp(-(x/.028)**2) - .10*ba*(np.abs(x) > .05), a*(1 - .55*((np.abs(y - .18 + np.abs(x)*.9) < .018) & (x > .04))))
    # la nota de los piídos de los polluelos: una corchea gordita
    def nota(c): c.save(); c.translate(-.26, -.52); c.rotate(.35); c.scale(1, .74); c.arc(0, 0, .30, 0, TAU); c.restore(); c.fill(); c.set_line_cap(1); c.set_line_width(.13); c.move_to(-.02, -.46); c.line_to(-.02, .62); c.stroke(); c.move_to(-.08, .74); c.curve_to(.10, .48, .52, .44, .50, .02); c.curve_to(.44, .24, .16, .24, -.02, .30); c.close_path(); c.fill()
    a = lienzo(n, nota); pone(10, .86 + .14*np.clip(y, -1, 1), a)
    # florcita de cinco pétalos
    an = np.arctan2(x, y); R = .50 + .36*np.abs(np.cos(an*2.5)); al = np.clip((R - r)/.03, 0, 1); lu = .74 + .26*np.clip(r/.8, 0, 1) - .12*(np.abs(np.sin(an*2.5)) > .985); pone(15, np.where(r < .17, .55 + .2*np.clip((x + y), -1, 1), lu), al)
    Image.fromarray(b8(im)).save(os.path.join(SAL, 'dibujitos.png')); print('dibujitos', im.shape)

C = {k: rgb(v) for k, v in dict(ORO='#ffcf5e', HI='#f2e0b4', BL='#ffffff', GR='#dfe6ee', NA='#ffb866', H0='#8fd15a', H1='#4c9a3f', H2='#2f6b35', F0='#ff6a5c', F1='#e0283f', F2='#8e1030', CR='#ffe2a8', W0='#fff6f0', W1='#ffc2cf', L0='#c9a2ff', L1='#8a5fe0', AM='#ffd23f').items()}
def _m(a, b, t): t = np.clip(t, 0, 1)[:, None]; return a*(1 - t) + b*t
def flecha(m, d=1.0):
    """La pluma de Saeta hecha flecha: la punta en el origen, apunta a +z, mide 1. UV.x: 0 en la cola, 1 en la punta."""
    la = lambda P: 1 + np.asarray(P)[:, 2]
    with m.con(suav=.9, grupo='ca', largo=la, col=lambda P, N: _m(C['HI'], C['ORO'], la(P))): m.tubo([Z*z for z in (-1, -.7, -.4, -.14, -.07)], [.0085, .0095, .0105, .0105, .009], C['HI'], 'Hueso', n=6, jit=0)
    with m.con(suav=.4, grupo='pu', pliegue=30, largo=1.0, col=lambda P, N: np.repeat(C['ORO'][None], len(P), 0)): m.loft([np.array([Z*z + (X*math.cos(a)*.55 + Y*math.sin(a))*r for a in np.arange(4)*TAU/4]) for z, r in ((-.14, .015), (-.10, .034), (0, .0012))], C['ORO'], 'Oro', (True, True), jit=0)
    for k in range(3):
        a = TAU*k/3 + math.pi/2; n = X*math.cos(a) + Y*math.sin(a); us = np.linspace(.03, .74, 9); wi = lambda u: .056*math.sin(math.pi*min(1, (u + .04)/.80))**.55*(1.15 - .55*u); G = [[Z*(u - 1 - .055*v*v) + n*wi(u)*v for v in (0, .5, 1)] for u in us]
        with m.con(suav=.9, grupo=f'b{k}', largo=la, canta=lambda P, n=n: np.clip((np.asarray(P) @ n)/.056, 0, 1), col=lambda P, N: _m(C['BL'], C['NA'], (.24 - la(P))/.20*.9)): m.manto(G, C['BL'], mat='Hueso', fuera=lambda p, n=n: p - np.cross(Z, n), jit=0)
def hoja(m, p, dr, L, w, c0, c1, id_):
    dr = uni(dr); s, n = marco(dr, Y); S = []
    for u, f in ((0, .15), (.25, .85), (.5, 1.0), (.78, .55), (1, .03)): c = p + dr*L*u + n*L*(.30*u - .62*u*u); S.append([c - s*w*f + n*w*.25*f, c, c + s*w*f + n*w*.25*f])
    with m.con(suav=.6, grupo='h' + id_, largo=lambda P: np.asarray(P)[:, 1], col=lambda P, N: _m(C[c0], C[c1], ((np.asarray(P) - p) @ dr)/L)): m.manto(S, C[c0], mat='Hoja', fuera=lambda q: q - n, jit=0)
def tallo(m, P, r): 
    with m.con(suav=.9, grupo='t', largo=lambda Q: np.asarray(Q)[:, 1], col=lambda Q, N: _m(C['H2'], C['H1'], np.asarray(Q)[:, 1]*1.4)): m.tubo([np.array(p, float) for p in P], [r]*(len(P) - 1) + [r*.5], C['H1'], 'Hoja', n=5, jit=0)
def campana(m, o, L, c0, c1, c2, id_, inclina=(0, 0)):
    na = 18; R = lambda t: float(np.interp(t, [0, .10, .30, .60, .82, 1], [.08, .23, .31, .32, .37, .47]))*L; ax = uni(V(inclina[0], -1, inclina[1])); s, t_ = marco(ax, Z); G = []
    for t in (0, .10, .30, .55, .80, 1.0): G.append([o + ax*L*t*(1 + .16*(abs(math.cos(3*a)) - .5)*max(0, (t - .5)*2)) + (s*math.cos(a) + t_*math.sin(a))*R(t)*(1 + .10*(abs(math.cos(3*a)) - .5)*(1 + 1.2*t)) for a in np.arange(na)*TAU/na])
    h = lambda P: np.clip(((np.asarray(P) - o) @ ax)/L, 0, 1)
    with m.con(suav=.95, grupo='c' + id_, largo=lambda P: .6 + 0*h(P), canta=h, col=lambda P, N: _m(_m(C[c2], C[c1], h(P)*2.4), C[c0], np.clip((h(P) - .35)/.65, 0, 1)*.8)): m.manto(G, C[c1], mat='Flor', fuera=lambda c: o + ax*np.dot(c - o, ax), cerrado=True, jit=0)
def margarita(m, o, R, c0, c1, id_, np_=6):
    n = uni(V(.25, 1, .35)); s, t_ = marco(n, Z)
    for k in range(np_):
        a = TAU*k/np_; d = s*math.cos(a) + t_*math.sin(a); q = np.cross(n, d); S = [[o + d*R*u + n*R*(.30*u - .35*u*u) - q*R*w, o + d*R*u + n*R*(.22*u - .35*u*u), o + d*R*u + n*R*(.30*u - .35*u*u) + q*R*w] for u, w in ((.12, .08), (.45, .27), (.80, .26), (1.0, .06))]
        with m.con(suav=.5, grupo=f'm{id_}{k}', largo=.6, canta=lambda P: np.clip(np.linalg.norm(np.asarray(P) - o, axis=1)/R, 0, 1), col=lambda P, N: _m(C[c1], C[c0], np.linalg.norm(np.asarray(P) - o, axis=1)/R)): m.manto(S, C[c0], mat='Flor', fuera=lambda p: p - n, jit=0)
    with m.con(suav=.9, grupo='mc' + id_, largo=.6, canta=0): m.gema(o + n*R*.06, n, R*.20, R*.13, C['AM'], 'Flor', n=7, jit=0)
def formas():
    m = Suave('formas', 5); m.jit, m.jit_p = 0, 0; m.material('Hueso', (.74,)*3, alfa=.9); m.material('Oro', (.80,)*3, alfa=.8); m.material('Hoja', (.60,)*3, alfa=.7); m.material('Flor', (.72,)*3, alfa=.6); BE.plano(m, 'Mesa'); quedan = []
    def nueva(n): m.pieza(n, (0, 0, 0)); quedan.append(n); m.en(n)
    nueva('Pluma_Flecha'); flecha(m)
    # tres matas que brotan, de alto 1: un copihue rojo, uno blanco y una margarita lila
    nueva('Brote_1'); tallo(m, [(0, 0, 0), (.04, .34, .02), (.02, .68, .05), (.10, .90, .12), (.20, .88, .19)], .030); hoja(m, V(.03, .22, .01), (1, .55, -.3), .46, .11, 'H1', 'H0', 'a'); hoja(m, V(.03, .40, .03), (-1, .60, .4), .42, .10, 'H1', 'H0', 'b'); hoja(m, V(0, .04, 0), (-.4, .5, -1), .40, .10, 'H2', 'H1', 'c'); campana(m, V(.20, .88, .19), .40, 'F0', 'F1', 'F2', 'a', (.12, .10))
    nueva('Brote_2'); tallo(m, [(0, 0, 0), (-.03, .30, 0), (-.05, .58, .02), (-.12, .74, .08)], .028); hoja(m, V(-.02, .16, 0), (-1, .5, .2), .40, .10, 'H1', 'H0', 'a'); hoja(m, V(-.02, .10, 0), (.8, .6, .5), .44, .11, 'H1', 'H0', 'b'); campana(m, V(-.12, .74, .08), .34, 'W0', 'W1', 'F0', 'a', (-.10, .12))
    nueva('Brote_3'); tallo(m, [(0, 0, 0), (.02, .26, .01), (0, .52, .03)], .026); hoja(m, V(.01, .10, 0), (1, .5, .4), .36, .09, 'H1', 'H0', 'a'); hoja(m, V(.01, .16, 0), (-.8, .5, -.5), .38, .09, 'H1', 'H0', 'b'); margarita(m, V(0, .54, .03), .24, 'L0', 'L1', 'a')
    BE.escribe(m, quedan, os.path.join(SAL, 'formas.glb'))

if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True)
    for q in sys.argv[1:] or ['dibujitos', 'formas']: globals()[q]()

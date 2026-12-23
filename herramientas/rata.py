"""Rata de granero (Pueblo, Nv 8), diseñada desde cero: una rata de verdad, encorvada, con su propio esqueleto.

Quién es: la dueña del granero. Se lo quitó al gato del campo y ahora cuida su montaña de grano con la horca del granjero.
Glotona y desconfiada: come todo el día, cuenta su grano, huele todo antes de tocarlo y odia a los gatos (lleva colgado el collar con
cascabel del gato del granero, como trofeo). Hace trampa sin vergüenza, pero tiene una ratonera trabada en la cola desde hace años
y no hay caso: no se la puede sacar.
Lo que lleva encima lo cuenta: sombrero de paja roto con dos agujeros para las orejas y una espiga en la cinta, overol de mezclilla con
un tirante cortado y parches, una mazorca a medio comer en el bolsillo, la horca oxidada con las puntas rojas, el collar rojo del gato con
su cascabel de oro, y una pulga que vive en el ala del sombrero.

Cuerpo: pelaje pardo erizado con calvas de sarna y cicatrices, panza clara, hocico largo con bigotes, nariz rosada que no para,
dientes largos amarillos, ojos rojos con párpados y cejas de pelo, orejas redondas rosadas (la izquierda mordida), brazos con
manos rosadas de cuatro dedos y uñas, patas traseras de rata con pies largos, y una cola larga, pelada y con anillos.

Las piezas Fx (granos, esporas, ratitas, estrellas, polvo...) esperan escondidas en escala 0.002; las usan rata_clips.py.

Uso: python3 herramientas/rata.py [salida.glb] [Clip1,Clip2 | -]   (por defecto arte3d/pruebas/rata/Rata_granero.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

F0, F1, F2, F3, F4 = (rgb(c) for c in ('#9a8470', '#76634f', '#594a3c', '#40352c', '#2b231d'))          # pelaje pardo
B0, B1 = rgb('#c2ad92'), rgb('#9c8a73')                                                               # panza
PIEL0, PIEL1, PIEL2 = rgb('#e8a4a2'), rgb('#c27c80'), rgb('#8e525c')                                 # piel rosada (orejas, manos, cola)
SARNA = rgb('#c98582')
DIENTE0, DIENTE1 = rgb('#f0d27a'), rgb('#b08a2e')
OJO0, NEGRO, BLANCO = rgb('#f3dfb0'), rgb('#120d0c'), rgb('#fff8ea')
ROJO, ROJO2, ROJO3 = rgb('#ff2828'), rgb('#b01a1c'), rgb('#5e0d10')
JEAN0, JEAN1, JEAN2 = rgb('#5d6f92'), rgb('#41517a'), rgb('#2a3654')
PAJA0, PAJA1, PAJA2 = rgb('#e2c172'), rgb('#bd9a4e'), rgb('#86692f')
MADERA0, MADERA1, MADERA2 = rgb('#8a6844'), rgb('#664a30'), rgb('#40301f')
FIERRO0, FIERRO1, OXIDO = rgb('#7a716c'), rgb('#4b4542'), rgb('#8e4224')
ORO0, ORO1 = rgb('#f0c858'), rgb('#9c7a2e')
PARCHE0, PARCHE1 = rgb('#8a5a3a'), rgb('#6b7a44')
HILO = rgb('#d8c79a')
MAIZ0, MAIZ1, HOJA0, HOJA1 = rgb('#f4c94a'), rgb('#c8962a'), rgb('#9cad62'), rgb('#6e7d3e')
VENDA0, VENDA1 = rgb('#e6dcc4'), rgb('#b8a684')
PELO = ((0, .55), (.35, 1.0), (.75, .55), (1, .05))


def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Nuez', (0.5, 0.5, 0.5), met=0.35, rug=0.35)          # lustre (dientes, metal, nariz)
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('Iris', (0.04, 0.01, 0.01), emis=(1.0, 0.16, 0.12), fuerza=1.0, rug=0.5)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.70, 0.30), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('FxVerde', (0.02, 0.03, 0.01), emis=(0.55, 0.85, 0.20), fuerza=1.0, rug=0.7)


def pelo(m, p0, d, L, w, c0, c1, arriba=Y, dobla=(0, 0, 0), perfil=PELO, t=.006):
    m.mechon(p0, d, L, w, t, c0, c1, arriba=arriba, dobla=dobla, perfil=perfil, quilla=.4)


# ------------------------------------------------------------------------------ tronco: encorvado, panzón abajo
EJE = uni(V(0, 1, .42)); BASE = V(0, .175, -.060); ADELANTE = uni(np.cross(X, EJE))
TRONCO = [(0, .050, .050, .050), (.030, .118, .122, .118), (.085, .165, .172, .150), (.150, .178, .186, .158), (.215, .165, .170, .146), (.275, .140, .140, .124), (.330, .110, .108, .098), (.370, .080, .078, .074), (.395, .050, .048, .048)]
def en_tronco(t): return BASE + EJE*t
def ancho(t):
    T = np.array(TRONCO); return float(np.interp(t, T[:, 0], T[:, 1])), float(np.interp(t, T[:, 0], T[:, 2])), float(np.interp(t, T[:, 0], T[:, 3]))

def color_tronco(u, k, c, n):
    f = float(np.dot(n, ADELANTE)); s = max(0.0, float(np.dot(n, uni(V(-.4, .8, -.3)))))
    if f > .45: return mz(B1, B0, .4 + .4*s)
    return mz(mz(F2, F1, .5 + .5*float(n[1])), F0, .35*s)

def tronco(m):
    m.pieza('Rata', (0, 0, 0)); m.pieza('Cuerpo', (0, .300, 0), 'Rata')
    m.loft([ovalo(en_tronco(t), X, ADELANTE, rx, rf, rb, n=18, p=2.2) for t, rx, rf, rb in TRONCO], color_tronco, jit=.05)
    # pelaje erizado en filas: espalda, costados y hombros (adelante lo tapa el overol hasta el pecho)
    for k_, t in enumerate(np.linspace(.39, .05, 12)):
        rx, rf, rb = ancho(t); n_ = int(10 + 70*rx); c = en_tronco(t)
        for i in range(n_):
            g = TAU*(i + .5*(k_ % 2))/n_; o = X*math.sin(g) + ADELANTE*math.cos(g)
            if math.cos(g) > (.15 if t < .30 else .75): continue
            q = m.pegar(['Cuerpo'], [c + o*.6], [-o], .8)[0]
            if q is None: continue
            p, nn = q; espalda = max(0.0, -math.cos(g)); L = .040 + .020*espalda + .010*((i*7 + k_) % 3)
            c0 = mz(F2, F1, .3); c1 = mz(F1, F0, .2 + .3*espalda*((i + k_) % 2))
            pelo(m, p - EJE*.003 - nn*.004, uni(-EJE*.9 + o*.22 + V(0, 0, -.2*espalda)), L, .030, c0, c1, arriba=nn, dobla=-nn*.030)
    # sarna y cicatrices en la espalda
    for t, g, r in ((.20, 2.6, .030), (.12, 3.6, .022), (.30, 3.3, .018)):
        o = X*math.sin(g) + ADELANTE*math.cos(g); q = m.pegar(['Cuerpo'], [en_tronco(t) + o*.6], [-o], .8)[0]
        if q: p, nn = q; m.gema(p, nn, r, .004, SARNA, 'Pelo', n=9, h2=.002, aplana=.8)
    for t0, t1, g0, g1 in ((.16, .28, 2.9, 3.4), (.24, .30, 3.7, 3.9)):
        P = m.pegar(['Cuerpo'], [en_tronco(mz(t0, t1, u)) + (X*math.sin(mz(g0, g1, u)) + ADELANTE*math.cos(mz(g0, g1, u)))*.6 for u in np.linspace(0, 1, 5)], [-(X*math.sin(mz(g0, g1, u)) + ADELANTE*math.cos(mz(g0, g1, u))) for u in np.linspace(0, 1, 5)], .8)
        m.trazo(P, .0045, .004, PIEL2, 'Pelo')
        for a, b in zip(P[:-1:2], P[1::2]):
            if a and b: c_ = (a[0] + b[0])/2; d_ = uni(np.cross(a[1], b[0] - a[0])); m.trazo([(c_ - d_*.010, a[1]), (c_ + d_*.010, a[1])], .0016, .003, PIEL2, 'Pelo')


# ------------------------------------------------------------------------------ overol de mezclilla: pantalón corto, peto, un tirante cortado
def arco(t, a0, a1, dr, n=11):
    rx, rf, rb = ancho(t); c = en_tronco(t); out = []
    for g in np.linspace(a0, a1, n):
        e = rf if math.cos(g) >= 0 else rb; out.append(c + X*math.sin(g)*(rx + dr) + ADELANTE*math.cos(g)*(e + dr))
    return out

def overol(m):
    m.en('Cuerpo')
    col = lambda u, k, c, n: mz(JEAN1, JEAN0, max(0.0, float(np.dot(n, uni(V(-.3, .7, .4)))))*.8)
    secs = [ovalo(en_tronco(t), X, ADELANTE, ancho(t)[0] + d, ancho(t)[1] + d, ancho(t)[2] + d, n=18, p=2.2) for t, d in ((.012, .010), (.035, .014), (.085, .014), (.135, .013))]
    m.loft(secs, col, jit=.03, tapas=(False, False))
    m.loft([ovalo(en_tronco(.135), X, ADELANTE, ancho(.135)[0] + .016, ancho(.135)[1] + .016, ancho(.135)[2] + .016, n=18, p=2.2), ovalo(en_tronco(.150), X, ADELANTE, ancho(.15)[0] + .010, ancho(.15)[1] + .010, ancho(.15)[2] + .010, n=18, p=2.2)], JEAN2, jit=0, tapas=(False, False))          # pretina
    # peto: lámina con grosor que sube por la panza hasta el pecho
    S = []
    for t, a in ((.14, .95), (.20, .82), (.26, .70), (.29, .66)):
        fuera = arco(t, -a, a, .016); dentro = arco(t, a, -a, .004); S.append(np.array(fuera + dentro))
    m.loft(S, col, jit=.03)
    for s in (1, -1):          # costuras y botones del peto
        b = arco(.285, -.6, .6, .019, 3); m.gema(b[0 if s > 0 else 2], uni(b[0 if s > 0 else 2] - en_tronco(.285)), .011, .005, ORO1, 'Nuez', n=8)
    P = [(p, uni(p - en_tronco(t))) for t, p in ((t, arco(t, -.55, -.55, .018, 1)[0]) for t in np.linspace(.15, .28, 6))]; m.trazo(P, .0015, .002, HILO, 'Pelo')
    P = [(p, uni(p - en_tronco(t))) for t, p in ((t, arco(t, .55, .55, .018, 1)[0]) for t in np.linspace(.15, .28, 6))]; m.trazo(P, .0015, .002, HILO, 'Pelo')
    # bolsillo del peto (ahí va la mazorca) y parches
    c = en_tronco(.225) + ADELANTE*(ancho(.225)[1] + .020) + X*.035; m.caja(c, X, EJE, ADELANTE, (.040, .036, .006), JEAN2, b=.3)
    m.trazo([(c + X*x + EJE*.036 + ADELANTE*.007, ADELANTE) for x in np.linspace(-.04, .04, 5)], .0016, .002, HILO, 'Pelo')
    for t, g, w, h, col2 in ((.06, -1.0, .034, .028, PARCHE0), (.09, 2.5, .030, .030, PARCHE1)):
        o = X*math.sin(g) + ADELANTE*math.cos(g); q = m.pegar(['Cuerpo'], [en_tronco(t) + o*.6], [-o], .8)[0]
        if q: p, nn = q; S_, N_ = marco(nn, EJE); m.caja(p + nn*.003, S_, N_, nn, (w, h, .003), col2, b=.2); m.trazo([(p + nn*.007 + S_*w*x + N_*h*.9, nn) for x in np.linspace(-.9, .9, 5)], .0014, .002, HILO, 'Pelo')
    # tirantes: el izquierdo cruza el hombro, el derecho está cortado y cuelga
    for s in (-1,):
        P = []
        for u in np.linspace(0, 1, 9):
            t = mz(.29, .38, min(1, u*1.6)); g = mz(s*.55, s*1.25, u) if u < .62 else mz(s*1.25, s*2.6, (u - .62)/.38); t = t if u < .62 else mz(.38, .22, (u - .62)/.38)
            q = arco(t, g, g, .018, 1)[0]; P.append(q)
        m.tubo(P, [.010]*len(P), JEAN1, n=5, aplana=.35, arriba=EJE)
    p = arco(.29, .55, .55, .018, 1)[0]; m.pieza('Tirante', p, 'Cuerpo')
    m.mechon(p, uni(V(.15, -1, .25)), .085, .011, .0035, JEAN1, JEAN2, arriba=ADELANTE, perfil=((0, 1), (.85, 1), (.92, .6), (1, .9)))
    m.gema(p + V(.010, -.006, .012), ADELANTE, .009, .004, ORO1, 'Nuez', n=6)


# ------------------------------------------------------------------------------ cabeza: hocico largo, orejas, dientes, bigotes
HC = V(0, .640, .190)
CRANEO = [(-.110, .035, .032, .032, 0), (-.088, .085, .086, .078, 0), (-.045, .112, .108, .098, 0), (0, .118, .108, .100, 0), (.040, .104, .094, .086, -.006), (.080, .080, .072, .066, -.016),
          (.118, .057, .052, .046, -.026), (.150, .038, .036, .032, -.034), (.172, .022, .022, .020, -.038)]
def color_cabeza(u, k, c, n):
    s = max(0.0, float(np.dot(n, uni(V(-.4, .8, .2))))); y = c[1] - HC[1]
    if y < -.060 and n[1] < -.2: return mz(B1, B0, .5)
    return mz(mz(F2, F1, .5 + .5*float(n[1])), F0, .45*s)

def cabeza(m):
    m.cabeza_c = HC.copy(); m.pieza('Cuello', (0, .560, .110), 'Cuerpo')
    m.loft([ovalo(V(0, y, z), X, Z, r, r*1.05, n=12, p=2.2) for y, z, r in ((.530, .080, .100), (.575, .120, .092), (.615, .150, .086))], lambda u, k, c, n: F2 if n[2] < .3 else B1, jit=.05)
    for i in range(16):          # gorguera de pelo erizado alrededor del cuello
        g = TAU*i/16; o = V(math.sin(g), .1, math.cos(g)); p = V(0, .565, .118) + V(math.sin(g)*.094, 0, math.cos(g)*.090)
        pelo(m, p, uni(o + V(0, -.5, 0)), .055 + .012*(i % 3), .022, F3, mz(F1, F0, .4) if math.cos(g) < .3 else mz(B1, B0, .3), arriba=Y)
    m.pieza('Cabeza', (0, .600, .150), 'Cuello')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=18, p=2.15) for z, w, a, b, dy in CRANEO], color_cabeza, jit=.03)
    # nariz rosada que no para quieta
    m.pieza('Nariz', HC + V(0, -.036, .170), 'Cabeza')
    n0 = HC + V(0, -.034, .186); m.loft([ovalo(n0 + Z*z, X, Y, w, w*.85, w*.75, n=10, p=2.2) for z, w in ((-.016, .018), (-.006, .026), (.006, .024), (.014, .014))], lambda u, k, c, n: PIEL0 if n[1] > -.2 else PIEL1, 'Nuez', jit=.02)
    for s in (1, -1): m.gema(n0 + V(s*.010, -.004, .012), uni(V(s*.4, -.3, 1)), .0055, .002, PIEL2, 'Pelo', n=6, aplana=.6)
    # bigotes: tres por lado, largos y finos, en abanico
    m.pieza('Bigotes', HC + V(0, -.028, .150), 'Nariz')
    for s in (1, -1):
        for j, (a, b, L) in enumerate(((.25, .10, .19), (.30, -.02, .22), (.20, -.14, .18), (.40, .04, .15))):
            p0 = HC + V(s*.030, -.028 - .006*j, .148 - .004*j); d = uni(V(s*1.0, b, -.1 + a*.5))
            m.tubo([p0, p0 + d*L*.5 + V(0, .006, 0), p0 + d*L], [.0018, .0012, .0006], mz(B0, BLANCO, .5), n=3)
        for j in range(5): m.gema(HC + V(s*(.024 + .006*(j % 2)), -.030 - .005*(j//2), .145 - .008*(j % 3)), uni(V(s, 0, .4)), .0028, .001, F3, 'Pelo', n=4)
    # boca, dientes de arriba y mandíbula
    m.en('Cabeza')
    for s in (1, -1): m.tubo([HC + V(s*.028, -.058, .110), HC + V(s*.014, -.064, .150), HC + V(s*.004, -.060, .166)], [.0035, .0030, .0025], PIEL2, n=4)
    for s in (1, -1): m.caja(HC + V(s*.0075, -.074, .163), X, uni(V(0, 1, .2)), uni(V(0, -.2, 1)), (.0072, .020, .0040), lambda u, k, c, n: mz(DIENTE1, DIENTE0, max(0.0, float(n[2]))), 'Nuez', b=.3, punta=(.8, .6))
    m.pieza('Mandibula', HC + V(0, -.060, .050), 'Cabeza')
    m.loft([ovalo(HC + V(0, -.072 + .004*u, z), X, Y, w, .014, .018, n=10, p=2.2) for u, (z, w) in enumerate(((.040, .050), (.080, .040), (.120, .028), (.148, .016)))], lambda u, k, c, n: mz(B1, B0, .5) if n[1] < 0 else PIEL1, jit=.03)
    m.loft([ovalo(HC + V(0, -.066, z), X, Y, w, .004, .004, n=8, p=2) for z, w in ((.060, .028), (.110, .020), (.135, .010))], rgb('#9a3a48'))          # lengua
    for s in (1, -1): m.caja(HC + V(s*.0055, -.066, .146), X, uni(V(0, 1, -.3)), uni(V(0, .3, 1)), (.0050, .010, .0030), DIENTE0, 'Nuez', b=.3, punta=(.7, .6))
    for i in range(6): pelo(m, HC + V((i - 2.5)*.010, -.086, .085 + .010*abs(i - 2.5)), uni(V((i - 2.5)*.1, -1, .4)), .030, .010, B1, B0)          # barbita
    # pelo de la cabeza en filas, peinado hacia atrás, y mejillas
    m.en('Cabeza')
    for z, n_, L in ((-.090, 11, .046), (-.060, 13, .050), (-.028, 15, .052), (.006, 13, .046), (.040, 9, .040)):
        for i in range(n_):
            g = math.pi*(.10 + .80*i/(n_ - 1)); o = V(math.cos(g), math.sin(g)*.95, 0)
            q = m.pegar(['Cabeza'], [HC + V(0, 0, z) + o*.5], [-o], .8)[0]
            if q is None: continue
            p, nn = q; pelo(m, p - nn*.002, uni(V(0, -.15, -1) - nn*.2 + o*.10), L, .026, F2, mz(F1, F0, .2 + .3*max(0.0, float(o[1]))), arriba=nn, dobla=-nn*.02)
    for z, n_, L in ((-.080, 9, .044), (-.040, 9, .048), (0, 7, .046)):
        for i in range(n_):
            g = -math.pi*(.12 + .76*i/(n_ - 1)); o = V(math.cos(g), math.sin(g)*.95, 0)
            q = m.pegar(['Cabeza'], [HC + V(0, 0, z) + o*.5], [-o], .8)[0]
            if q is None: continue
            p, nn = q; pelo(m, p - nn*.002, uni(V(0, -.4, -1) - nn*.2 + o*.15), L, .026, F2, mz(F2, B1, .4), arriba=nn, dobla=-nn*.02)
    for s in (1, -1):          # mechones de las mejillas, hacia atrás
        for j in range(4): pelo(m, HC + V(s*.095, -.030 - .010*j, .040 - .012*j), uni(V(s*.7, -.3, -1)), .060 - .006*j, .020, F2, mz(B1, F0, .5), arriba=V(s, .3, 0))
    for r_, n_ in ((.070, 8), (.035, 5), (0, 1)):          # remolino de atrás
        for i in range(n_):
            g = TAU*i/max(1, n_) + .3*r_; o = V(math.cos(g)*r_, math.sin(g)*r_, 0)
            q = m.pegar(['Cabeza'], [HC + o + V(0, 0, -.30)], [Z], .8)[0]
            if q is None: continue
            p, nn = q; pelo(m, p - nn*.002, uni(V(0, -.8, -.6) + o*3), .046, .028, F2, mz(F2, F1, .3), arriba=nn, dobla=-nn*.02)


def orejas(m):
    """Orejas redondas, finas y rosadas por dentro; la izquierda tiene un mordiscón. Salen por dos agujeros del sombrero."""
    m.oreja = {}
    for l, s in (('D', 1), ('I', -1)):
        b = HC + V(s*.058, .072, -.028); d = uni(V(s*.38, 1, -.10)); S, N = marco(d, Z); S = S*s
        m.pieza('Oreja' + l, b, 'Cabeza'); e_ = np.cross(d, S); e_ = e_ if np.dot(e_, Z) > 0 else -e_; m.oreja[l] = dict(b=b, d=d, S=S, e=e_)
        def borde(f, mordida=False):
            out = []
            for k in range(16):
                a = TAU*k/16; r = .056*f
                if mordida and 1 <= k <= 3: r *= .72          # el mordiscón
                out.append(b + d*(.070 + r*math.cos(a)) + S*r*.92*math.sin(a))
            return np.array(out)
        e = np.cross(d, S); e = e if np.dot(e, Z) > 0 else -e          # hacia adelante: el lado de adentro
        for f, off, col, hueco in ((1.0, -.004, PIEL1, False),):
            pass
        R = [borde(1.0, l == 'I'), borde(.80, l == 'I'), borde(.50)]
        A = [q - e*.010 for q in R]; Bq = [q + e*(.004 + .010*(1 - j/2)) for j, q in enumerate(R)]
        m.loft([A[0], A[1] - e*.004, A[2] - e*.006, np.array([b + d*.070 - e*.010]*16)], lambda u, k, c, n: mz(F2, F1, .5), jit=.03, tapas=(False, False))          # por fuera: pelito pardo
        m.loft([R[0] + e*.000, R[1] + e*.008, R[2] + e*.012, np.array([b + d*.070 + e*.010]*16)], lambda u, k, c, n: mz(PIEL1, PIEL0, u), jit=.03, tapas=(False, False))          # por dentro: rosada
        m.loft([A[0], R[0] - e*.0, R[0] + e*.002, A[0] + e*.002], lambda u, k, c, n: PIEL2, jit=0, tapas=(False, False)) if False else None
        m.tubo(list(borde(1.0, l == 'I')) + [borde(1.0, l == 'I')[0]], [.0040]*17, PIEL1, n=4, tapas=(False, False))          # borde
        for j in range(4): pelo(m, b + d*.010 + S*(j - 1.5)*.016 - e*.004, uni(d + S*(j - 1.5)*.2), .040, .012, F3, F2, arriba=-e)          # pelos de la base


OJO = dict(r=.036, hondo=.022)
def ojos(m):
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        e = uni(V(s*.62, .12, .78)); q = m.pegar(['Cabeza'], [HC + V(s*.060, .028, .060) + e*.5], [-e], 1.0)[0]
        p = q[0]; S, N = marco(e, Y); c = p - e*OJO['hondo']; r = OJO['r']
        m.ojo[l] = dict(c=c, e=e, S=S, N=N)
        m.pieza('Ojo' + l, c, 'Cabeza')
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        Q = [np.array([c + dirp(a, TAU*(k + .5)/16)*r for k in range(16)]) for a in (0, 12, 26, 40, 56, 72, 90, 110, 130, 150, 170, 180)]
        def pinta(u, k, x, n_, c=c, e=e):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e))))))
            return NEGRO if a < 14 else (ROJO if a < 32 else (ROJO3 if a < 36 else OJO0))
        m.loft(Q, pinta, 'Pelo', tapas=(False, False), jit=0, jit_p=0)
        m.loft([np.array([c + dirp(a, TAU*(k + .5)/16)*r*1.004 for k in range(16)]) for a in (0, 14, 29, 33)], lambda u, k, x, n_: NEGRO if u < .4 else ROJO, 'Iris', tapas=(False, False), jit=0, jit_p=0)
        m.en('Cabeza')
        for a, b_, rr in ((-16, 20, .0100), (15, -14, .0048)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b_))); m.gema(c + d*r*1.02, d, rr, .0010, BLANCO, 'Brillo', n=7, h2=.002, arriba=N)
        m.tubo([c + (S*math.cos(g) + N*math.sin(g))*r*1.04 + e*r*.25 for g in np.linspace(0, TAU, 17)], [.0045]*17, F3, n=4, tapas=(False, False))          # ojera oscura
        m.pieza('Parpado' + l, c, 'Cabeza')
        m.loft([np.array([c + (e*math.cos(math.radians(a))*math.cos(math.radians(g)) + S*math.sin(math.radians(g))*math.cos(math.radians(a)) + N*math.sin(math.radians(a)))*r*1.08 for g in np.linspace(-95, 95, 13)]) for a in (190, 150, 115, 90, 70, 48, 30, 22)],
               lambda u, k, x, n_: F3 if u > .9 else F2, tapas=(False, False), jit=.02, jit_p=0)
        m.pieza('Ceja' + l, c + N*r*1.05 - e*.008, 'Cabeza')
        for i in range(5):
            f = i/4; q0 = c + N*r*(.98 + .14*math.sin(f*math.pi)) - S*s*r*(.95 - 1.9*f) + e*.006
            pelo(m, q0, uni(S*s*.85 + N*(.25 + .3*f) - e*.30), .040 + .022*f, .016, F4, mz(F3, F1, .5), arriba=uni(N + e*.4), dobla=-N*.04, perfil=((0, .6), (.35, 1), (1, .1)))


# ------------------------------------------------------------------------------ sombrero de paja con agujeros para las orejas
def sombrero(m):
    c = HC + V(0, .098, -.012); m.pieza('Sombrero', c, 'Cabeza'); ad = uni(V(0, 1, .10))
    S, N = X, uni(np.cross(ad, X))
    def ala_(r, y, irreg=0.0, n=28):
        out = []
        for k in range(n):
            a = TAU*k/n; rr = r*(1 + irreg*m.az.uniform(-1, .2)) if irreg else r
            out.append(c + ad*y + S*math.cos(a)*rr*1.08 + N*math.sin(a)*rr)
        return np.array(out)
    col = lambda u, k, q, n: mz(PAJA1, PAJA0, .3 + .4*((k*5) % 3)/2)*(1 - .25*max(0.0, -float(n[1])))
    borde = ala_(.168, -.004, .10)
    m.loft([borde, ala_(.150, .000), ala_(.080, .006), ala_(.066, .008)], col, jit=.05)          # ala de arriba
    m.loft([ala_(.066, .002), ala_(.080, -.002), ala_(.150, -.010), borde - ad*.010], lambda u, k, q, n: PAJA2, jit=.05)          # ala de abajo
    m.loft([ala_(.066, .006), ala_(.068, .040), ala_(.062, .072), ala_(.052, .086), ala_(.028, .090)], col, jit=.05)          # copa abollada
    for k in range(0, 28, 3): a = TAU*k/28; q = c + S*math.cos(a)*.17*1.08 + N*math.sin(a)*.17; pelo(m, q, uni(S*math.cos(a)*1.08 + N*math.sin(a) - ad*.4), .030 + .010*(k % 2), .008, PAJA1, PAJA0, arriba=ad, t=.003)          # pajitas sueltas
    for k in range(8): a = TAU*(k + .5)/8; m.tubo([c + ad*.010 + S*math.cos(a + b)*.070*1.04 + N*math.sin(a + b)*.068 for b in (-.25, 0, .25)], [.0018]*3, PAJA2, n=3)          # tejido
    m.loft([ala_(.069, .010), ala_(.070, .028)], lambda u, k, q, n: ROJO2 if k % 4 else ROJO3, jit=.04, tapas=(False, False))          # cinta de trapo rojo
    m.mechon(c + ad*.020 + S*-.06 + N*-.03, uni(V(-.6, -.6, -.4)), .050, .012, .002, ROJO2, ROJO3, arriba=Y)          # nudo
    m.pieza('Espiga', c + ad*.020 + S*.064 + N*.02, 'Sombrero')
    b = c + ad*.020 + S*.064 + N*.02; d = uni(V(.25, 1, -.35)); m.tubo([b, b + d*.10, b + d*.16], [.0022, .0018, .0012], PAJA1, n=3)
    for i in range(7): q = b + d*(.10 + .009*i); [m.gema(q + uni(np.cross(d, Z))*k*.005, uni(d + uni(np.cross(d, Z))*k*.5), .0040, .007, PAJA0, 'Pelo', n=5) for k in (1, -1)]
    for i in range(4): m.tubo([b + d*(.10 + .015*i), b + d*(.10 + .015*i) + uni(V(.6*(-1)**i, .8, -.2))*.040], [.0007, .0004], PAJA0, n=3)          # barbas de la espiga
    for l, s in (('D', 1), ('I', -1)):          # agujeros por donde pasan las orejas: borde deshilachado alrededor de la oreja, a la altura del ala
        o = m.oreja[l]; t = (c[1] + .002 - o['b'][1])/max(1e-6, o['d'][1]); q = o['b'] + o['d']*t; So = o['S']; Eo = o['e']
        ring = [q + So*math.cos(a)*.046 + Eo*math.sin(a)*.020 for a in np.linspace(0, TAU, 15)]
        m.tubo(ring, [.0050]*15, PAJA2, n=4, tapas=(False, False))
        for k in range(7): a = TAU*k/7; pelo(m, ring[2*k], uni(So*math.cos(a) + Eo*math.sin(a)*.5 + Y*.5), .020, .005, PAJA1, PAJA0, arriba=Y, t=.002)
    m.pieza('Pulga', c + S*-.12 + N*.06 + ad*.006, 'Rata')          # la pulga vive en el ala del sombrero
    p = c + S*-.12 + N*.06 + ad*.020
    m.loft([ovalo(p + Z*z*2, X, Y, w*2, w*2.4, w*1.8, n=8, p=2.2) for z, w in ((-.010, .002), (-.006, .0060), (.002, .0068), (.008, .0045), (.012, .002))], lambda u, k, q, n: mz(rgb('#5a3420'), rgb('#9a6a3a'), max(0.0, float(n[1]))), 'Nuez', jit=0)
    for s in (1, -1):
        m.tubo([p + 2*V(s*.004, -.002, .004), p + 2*V(s*.010, .006, -.006), p + 2*V(s*.012, -.008, -.012)], [.0024, .0020, .0016], rgb('#3a2014'), n=3)          # patas de salto
        m.tubo([p + 2*V(s*.004, -.003, .008), p + 2*V(s*.007, -.009, .010)], [.0016, .0012], rgb('#3a2014'), n=3)
        m.gema(p + 2*V(s*.0035, .002, .011), uni(V(s, .2, .6)), .0036, .0024, ROJO, 'Iris', n=5)


# ------------------------------------------------------------------------------ el collar del gato del granero: cuero rojo con un cascabel de oro
def collar(m):
    m.en('Cuerpo'); c = V(0, .545, .085)
    m.tubo([c + V(.106*math.sin(a), -.018*math.cos(a), .100*math.cos(a)) for a in np.linspace(0, TAU, 21)], [.0090]*21, ROJO2, n=5, aplana=.5, tapas=(False, False))
    for a in (-1.2, -.6, .6, 1.2): m.gema(c + V(.106*math.sin(a), -.018*math.cos(a), .100*math.cos(a))*1.06, V(math.sin(a), 0, math.cos(a)), .0045, .003, ORO0, 'Nuez', n=6)          # tachas
    m.caja(c + V(.096, -.010, .050)*1.05, uni(V(-.4, 0, .9)), Y, uni(V(.9, 0, .4)), (.010, .012, .005), ORO1, 'Nuez')          # hebilla
    m.pieza('Cascabel', c + V(0, -.020, .102), 'Cuerpo'); o = c + V(0, -.044, .110)
    m.tubo([c + V(0, -.018, .104), o + V(0, .014, 0)], [.0028, .0028], ORO1, 'Nuez', n=4)
    m.loft([ovalo(o + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((-.017, .004), (-.012, .014), (0, .019), (.010, .015), (.017, .005))], lambda u, k, q, n: mz(ORO1, ORO0, max(0.0, float(n[1]) + .3)), 'Nuez', jit=0)
    m.caja(o + V(0, -.004, .016), X, Y, Z, (.012, .0020, .003), NEGRO, b=.3); m.gema(o + V(0, -.009, .017), Z, .0040, .002, NEGRO, 'Pelo', n=6)
    m.caja(o + V(0, .000, .019), X, uni(V(0, 1, .4)), Z, (.010, .0015, .0015), ORO0, 'Nuez', b=.2)          # placa con el nombre del gato (rayado)
    m.tubo([o + V(-.006, -.002, .0195), o + V(.006, .003, .0195)], [.0006, .0006], ROJO3, n=3)


# ------------------------------------------------------------------------------ brazos y manos (armados colgando, un poco adelante)
def brazos(m):
    m.brazo = {}
    for l, s in (('D', 1), ('I', -1)):
        S_ = V(s*.122, .478, .040); E = S_ + V(s*.030, -.112, .036); W = E + V(s*.004, -.090, .062)
        m.brazo[l] = dict(S=S_, E=E, W=W)
        m.pieza('Brazo' + l, S_, 'Cuerpo'); m.hueso(S_, E, [(-.15, .036, .038, .036), (.35, .034, .036, .032), (1.05, .024, .026, .024)], lambda u, k, c, n: mz(F2, F1, max(0.0, float(n[1]))*.7), n=9)
        for i in range(7):
            g = TAU*i/7; o = V(math.cos(g), 0, math.sin(g)); p = mz(S_, E, .2 + .1*(i % 2)) + o*.034
            pelo(m, p, uni(E - S_ + o*.6), .050, .020, F3, mz(F1, F0, .3), arriba=o)
        m.pieza('Codo' + l, E, 'Brazo' + l); m.hueso(E, W, [(-.10, .022, .024, .022), (.5, .020, .022, .020), (1.0, .015, .016, .015)], lambda u, k, c, n: mz(F2, F1, max(0.0, float(n[1]))*.7), n=8)
        for i in range(5): g = TAU*i/5; o = V(math.cos(g), 0, math.sin(g)); pelo(m, mz(E, W, .55) + o*.020, uni(W - E + o*.4), .040, .014, F3, F1, arriba=o)
        m.pieza('Mano' + l, W, 'Codo' + l); d = uni(W - E); S2, N2 = marco(d, V(s, 0, 0))
        m.loft([ovalo(W + d*z, S2, N2, w, w*.55, w*.55, n=10, p=2.2) for z, w in ((-.006, .014), (.012, .020), (.030, .022), (.038, .018))], lambda u, k, c, n: mz(PIEL1, PIEL0, .5), jit=.03)
        m.mano = getattr(m, 'mano', {}); m.mano[l] = dict(W=W, d=d, S=S2, N=N2)
        for j in range(4):          # dedos largos con uñas
            f = (j - 1.5)/1.5; b = W + d*.034 + S2*f*.016; dd = uni(d + S2*f*.25 - N2*.25)
            m.tubo([b, b + dd*.020, b + dd*.034 - N2*.010], [.0050, .0042, .0034], PIEL0, n=5)
            m.gema(b + dd*.038 - N2*.014, uni(dd - N2*1.2), .0030, .007, rgb('#3a2a22'), 'Nuez', n=4, h2=.002)
        b = W + d*.010 - S2*.020*s*0 + S2*(-.022); m.tubo([b, b + uni(d - S2*.8 - N2*.3)*.022], [.0050, .0040], PIEL0, n=5)          # pulgar


# ------------------------------------------------------------------------------ la horca del granjero, en la mano derecha
def horca(m):
    W = m.brazo['D']['W']; md = m.mano['D']; g = W + md['d']*.022 - md['N']*.004
    m.pieza('Horca', g, 'Rata'); m.horca = dict(g=g)
    a, b = V(g[0], .015, g[2] + .010), V(g[0], .880, g[2] - .010)
    m.tubo([a, mz(a, b, .3) + V(.004, 0, 0), mz(a, b, .7) - V(.003, 0, 0), b], [.0125, .0120, .0118, .0122], [MADERA1, MADERA0, MADERA1, MADERA0], n=7, jit=.06)          # mango
    for y in (.33, .37): m.tubo([V(g[0] + .0125*math.cos(q), g[1] + y - .30, g[2] + .0125*math.sin(q)) for q in np.linspace(0, TAU, 9)], [.0030]*9, MADERA2, n=4, tapas=(False, False))          # atadura donde agarra
    for y in (.22, .58, .70): m.gema(V(g[0], y, mz(a, b, (y - .015)/.865)[2]) + V(.012, 0, 0), X, .0035, .002, MADERA2, 'Pelo', n=5)          # nudos de la madera
    c = b + V(0, .012, 0); m.caja(c, X, Y, Z, (.060, .014, .012), FIERRO1, 'Nuez', b=.3)          # travesaño
    m.tubo([c + V(0, -.012, 0), c + V(0, -.040, 0)], [.016, .013], FIERRO1, 'Nuez', n=6)          # casquillo
    for x in (-.050, 0, .050):          # tres dientes oxidados con la punta roja
        p0 = c + V(x, .010, 0); p1 = p0 + V(x*.15, .14, -.010); p2 = p1 + V(x*.05, .07, .004)
        m.tubo([p0, p1, p2 - V(0, .015, 0), p2], [.0070, .0060, .0045, .0005], [FIERRO0, OXIDO, ROJO2, ROJO], 'Nuez', n=5)
        m.gema(mz(p0, p1, .45) + V(0, 0, .006), Z, .0045, .0015, OXIDO, 'Pelo', n=5)
    m.loft([ovalo(c + V(0, y, 0), X, Z, w, .010, n=8, p=2) for y, w in ((.012, .058), (.020, .052))], FIERRO1, 'Nuez', jit=0)


# ------------------------------------------------------------------------------ patas traseras de rata: muslo grueso, pie largo y rosado
def patas(m):
    m.pata = {}
    for l, s in (('D', 1), ('I', -1)):
        H = V(s*.078, .235, -.040); K = V(s*.086, .145, .055); A = V(s*.090, .055, -.045); T = V(s*.092, .012, .110)
        m.pata[l] = dict(H=H, K=K, A=A)
        m.pieza('Muslo' + l, H, 'Cuerpo'); m.hueso(H, K, [(-.15, .060, .066, .062), (.45, .058, .062, .058), (1.08, .036, .038, .036)], lambda u, k, c, n: mz(F2, F1, max(0.0, float(n[1]))*.6), n=11)
        hoyo = lambda u, k, c, n: mz(JEAN1, JEAN0, max(0.0, float(n[1]))*.7)
        m.hueso(H, K, [(-.12, .066, .070, .066), (.20, .066, .070, .066), (.42, .064, .066, .062)], hoyo, n=11, tapas=(False, False))          # pierna corta del overol
        for i in range(10): g = TAU*i/10; o = V(math.sin(g), 0, math.cos(g)); pelo(m, mz(H, K, .42) + o*.062, uni(K - H + o*.5), .022, .010, JEAN2, JEAN0, arriba=o, t=.003)          # ruedo deshilachado
        for i in range(8): g = TAU*i/8; o = V(math.sin(g), 0, math.cos(g)); pelo(m, mz(H, K, .62) + o*.054, uni(K - H + o*.4), .050, .020, F3, mz(F1, F0, .3), arriba=o)
        m.pieza('Pierna' + l, K, 'Muslo' + l); m.hueso(K, A, [(-.10, .032, .034, .032), (.5, .024, .026, .024), (1.05, .018, .020, .018)], lambda u, k, c, n: mz(F2, F1, max(0.0, float(n[1]))*.6), n=9)
        for i in range(6): g = TAU*i/6; o = V(math.sin(g), 0, math.cos(g)); pelo(m, mz(K, A, .3) + o*.028, uni(A - K + o*.5), .040, .016, F3, F1, arriba=o)
        m.pieza('Pie' + l, A, 'Pierna' + l)
        h = V(A[0], .016, A[2] - .020); d = uni(T - h)
        m.loft([ovalo(mz(h, T, u) + V(0, .006*math.sin(math.pi*u), 0), X, Y, w, a, .010, n=10, p=2.2) for u, w, a in ((-.06, .012, .012), (.15, .022, .024), (.55, .026, .018), (.85, .024, .012), (1.0, .018, .008))], lambda u, k, c, n: mz(PIEL1, PIEL0, max(0.0, float(n[1]))*.7), jit=.03)
        m.hueso(A, h + V(0, .016, .010), [(-.2, .018, .020, .018), (1.0, .018, .022, .018)], F2, n=8)          # talón peludo
        for j in range(5):          # cinco dedos con uñas
            f = (j - 2)/2; b = T + V(f*.020, -.002, -.010 + -.006*abs(f)); dd = uni(V(f*.35, -.1, 1))
            m.tubo([b, b + dd*.020, b + dd*.030 - V(0, .006, 0)], [.0055, .0045, .0035], PIEL0, n=5)
            m.gema(b + dd*.034 - V(0, .008, 0), uni(dd - V(0, .9, 0)), .0032, .007, rgb('#3a2a22'), 'Nuez', n=4, h2=.002)


# ------------------------------------------------------------------------------ cola: larga, pelada, con anillos; una ratonera trabada cerca de la punta
COLA = [V(0, .215, -.180), V(0, .150, -.265), V(.005, .085, -.335), V(.025, .035, -.415), V(.065, .016, -.495), V(.125, .016, -.550), V(.190, .022, -.570), V(.250, .032, -.548), V(.290, .045, -.505)]
def cola(m):
    R = np.linspace(.030, .007, len(COLA))
    for i in range(len(COLA) - 1):
        m.pieza(f'Cola{i}', COLA[i], 'Cuerpo' if i == 0 else f'Cola{i - 1}')
        a, b = COLA[i], COLA[i + 1]
        m.tubo([a - uni(b - a)*.004, mz(a, b, .5), b + uni(b - a)*.003], [R[i]*1.02, (R[i] + R[i + 1])/2, R[i + 1]], lambda u, k, c, n: mz(PIEL1, PIEL0, max(0.0, float(n[1]))*.7), n=8, jit=.03)
        for f in (.25, .5, .75): q = mz(a, b, f); r = mz(R[i], R[i + 1], f); m.tubo([q + (marco(b - a)[0]*math.cos(g) + marco(b - a)[1]*math.sin(g))*r*1.03 for g in np.linspace(0, TAU, 9)], [.0011]*9, PIEL2, n=3, tapas=(False, False))          # anillos
        if i == 0:
            for k in range(8): g = TAU*k/8; o = marco(b - a)[0]*math.cos(g) + marco(b - a)[1]*math.sin(g); pelo(m, a + o*R[0], uni(b - a + o*.4), .045, .016, F3, F2, arriba=o)          # pelo de la base
    m.en('Cola4'); a, b = COLA[4], COLA[5]          # una venda sucia
    for f in (.2, .35, .5): q = mz(a, b, f); m.tubo([q + (marco(b - a)[0]*math.cos(g) + marco(b - a)[1]*math.sin(g))*.0175 + uni(b - a)*.006*g/TAU for g in np.linspace(0, TAU, 9)], [.0040]*9, VENDA0 if f != .35 else VENDA1, n=4, tapas=(False, False))
    # la ratonera: tabla de madera con el resorte y la barra apretando la cola
    a, b = COLA[6], COLA[7]; c = mz(a, b, .45) - V(0, .022, 0); d = uni(b - a); S, N = marco(d, Y)
    m.pieza('Ratonera', c, 'Cola6')
    m.caja(c, S, N, d, (.046, .007, .072), lambda u, k, q, n: mz(MADERA1, MADERA0, max(0.0, float(n[1]))), b=.15)
    for z in (-.044, .044): m.tubo([c + N*.008 + d*z + S*x for x in (-.030, .030)], [.0018, .0018], FIERRO1, 'Nuez', n=4)          # grapas
    for s in (1, -1): m.tubo([c + N*.010 + S*s*(.012 + .006*math.cos(g)) + d*(.006*math.sin(g) + g*.0012) for g in np.linspace(0, TAU*2, 13)], [.0016]*13, FIERRO0, 'Nuez', n=3, tapas=(False, False))          # resortes
    m.gema(c + N*.008 + d*-.030, N, .010, .002, rgb('#e8c04a'), 'Pelo', n=6, aplana=.6)          # el queso que nunca se comió
    m.pieza('Barra', c + N*.010, 'Ratonera')
    m.tubo([c + N*.010 + S*.028, c + N*.010 + S*.028 + d*.040, c + N*.010 - S*.028 + d*.040, c + N*.010 - S*.028], [.0022]*4, FIERRO0, 'Nuez', n=4)


# ------------------------------------------------------------------------------ la mazorca del bolsillo
def mazorca(m):
    c = en_tronco(.245) + ADELANTE*(ancho(.245)[1] + .030) + X*.035; d = uni(EJE + X*.25 - ADELANTE*.15)
    m.pieza('Mazorca', c, 'Rata'); m.mazorca = dict(c=c, d=d)
    S, N = marco(d, ADELANTE)
    for i in range(7):
        u = i/6; q = c + d*(-.010 + .075*u); r = .015*math.sin(math.pi*min(1, .15 + .9*u)) + .004
        for k in range(8):
            a = TAU*(k + .5*(i % 2))/8; o = S*math.cos(a) + N*math.sin(a)
            if i > 3 and k in (1, 2, 3): continue          # mordida
            m.gema(q + o*r, o, .0058, .0035, MAIZ0 if (i + k) % 5 else MAIZ1, 'Pelo', n=4, arriba=d)
    m.tubo([c - d*.010, c + d*.068], [.010, .006], rgb('#d8b06a'), n=6)          # marlo
    for k in range(3): a = TAU*k/3; o = S*math.cos(a) + N*math.sin(a); m.mechon(c - d*.004 + o*.012, uni(-d + o*.4), .050, .016, .002, HOJA1, HOJA0, arriba=o, perfil=((0, .8), (.5, 1), (1, .1)))


# ------------------------------------------------------------------------------ efectos escondidos
FX = dict(Grano=10, Espora=4, Ratita=3, Estrella=3, Polvo=4, Astilla=4)
def ratita(m, o, k):
    """Una ratita del montón: cuerpo, cabeza, orejas, ojitos rojos y cola."""
    c0, c1 = (F2, F1) if k % 2 else (F3, F2)
    m.loft([ovalo(o + V(0, .030, z), X, Y, w, w*.9, w*.7, n=9, p=2.2) for z, w in ((-.050, .010), (-.035, .028), (-.005, .034), (.025, .028), (.045, .018), (.062, .006))], lambda u, kk, c, n: mz(c0, c1, max(0.0, float(n[1]))), jit=.05)
    for s in (1, -1):
        m.gema(o + V(s*.016, .056, .030), uni(V(s*.4, .6, .3)), .012, .003, PIEL1, 'Pelo', n=7); m.gema(o + V(s*.010, .040, .052), uni(V(s*.5, .2, 1)), .0045, .002, ROJO, 'Iris', n=5)
        for z in (-.020, .025): m.tubo([o + V(s*.020, .016, z), o + V(s*.026, .002, z + .008)], [.004, .003], PIEL1, n=4)
    m.tubo([o + V(0, .026, -.048), o + V(.02, .012, -.080), o + V(.045, .006, -.100)], [.0045, .003, .0015], PIEL1, n=4)
    m.gema(o + V(0, .028, .066), Z, .004, .002, PIEL0, 'Nuez', n=5)

def efectos(m):
    o = V(0, .40, 0); chico = lambda n: m.pieza(n, o, 'Rata', escala=.002)
    for i in range(FX['Grano']):
        chico(f'FxGrano{i}'); m.gema(o, uni(V(.3, 1, .2)), .010, .016, MAIZ0 if i % 3 else PAJA0, 'Pelo', n=5, h2=.010)
    for i in range(FX['Espora']):          # nube de peste: verde sucio con motas rojas
        chico(f'FxEspora{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=8, p=2) for y, r in ((-.060, .016), (-.040, .050), (.002, .066), (.040, .048), (.060, .016))], mz(rgb('#6f7a3a'), rgb('#4a5226'), .5*(i % 2)), jit=.06)
        for k in range(5): a = TAU*k/5 + i; m.gema(o + V(math.cos(a)*.05, .02*math.sin(a*2), math.sin(a)*.05), uni(V(math.cos(a), .3, math.sin(a))), .010, .006, ROJO, 'FxRojo', n=5)
        for k in range(3): a = TAU*k/3 + i; m.gema(o + V(math.cos(a)*.04, .04, math.sin(a)*.04), Y, .012, .008, BLANCO, 'FxVerde', n=5)
    for i in range(FX['Ratita']): chico(f'FxRatita{i}'); ratita(m, o, i)
    for i in range(FX['Estrella']):
        chico(f'FxEstrella{i}')
        for r1, r2, h, mat in ((.090, .036, .022, 'FxRojo'), (.050, .022, .030, 'Brillo')):
            A = [V(math.cos(TAU*k/10), math.sin(TAU*k/10), 0)*(r1 if k % 2 == 0 else r2) for k in range(10)]
            for s in (1, -1):
                for k in range(10): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % 10]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, BLANCO, mat)
    for i in range(FX['Polvo']):          # polvo de granero, pardo claro
        chico(f'FxPolvo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=7, p=2) for y, r in ((-.050, .012), (-.030, .042), (.002, .052), (.030, .038), (.048, .012))], mz(rgb('#b8a27e'), rgb('#8a7658'), .5*(i % 2)), jit=.06)
    for i in range(FX['Astilla']): chico(f'FxAstilla{i}'); m.caja(o, X, Y, Z, (.006, .020, .004), MADERA0 if i % 2 else PAJA0, b=.3, punta=(.5, .3))
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.045, .016), (.10, .034), (.115, .028))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.085, 0), X, Y, Z, (.020, .019, .017), BLANCO, 'FxRojo')
    chico('FxTajo')          # el arco rojo que deja el barrido de la horca
    Q = []
    for j in range(10): a = mz(-1.4, 1.4, j/9); d = V(math.sin(a), 0, math.cos(a)); f = math.sin(math.pi*j/9); Q.append(np.array([o + d*(.60 + .050*f), o + d*.58 + V(0, .022*f, 0), o + d*(.60 - .070*f), o + d*.58 - V(0, .022*f, 0)]))
    m.loft(Q, BLANCO, 'FxRojo', jit=0, jit_p=0)


def construir(con_clips=True, solo=None):
    m = Modelo('Rata_granero', 17); materiales(m)
    tronco(m); overol(m); cabeza(m); orejas(m); ojos(m); sombrero(m); collar(m); brazos(m); horca(m); patas(m); cola(m); mazorca(m); efectos(m)
    suelto = lambda n: n.startswith(('Fx', 'Ojo', 'Parpado', 'Pulga'))
    m.hornear_luz(sin_piezas=[n for n in m.orden if suelto(n)], sin_mats=('Brillo', 'Iris', 'FxSol', 'FxRojo', 'FxVerde'), dist=.34, minimo=.42, gama=.80, tinte=(1.0, .94, .90))
    if con_clips:
        import rata_clips; rata_clips.animar(m, solo)
    return m


if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/rata/Rata_granero.glb')
    solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    m = construir(solo != {'-'}, None if solo in (None, {'-'}) else solo); print(m.escribir(sal))

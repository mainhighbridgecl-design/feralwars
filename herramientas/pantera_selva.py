"""El claro de los mil faroles: donde pelea Nin. Un ring de templo olvidado en la Selva Esmeralda, de noche, con una luna roja enorme detrás y el cielo lleno de faroles.

Cada farol que sube es un rival que perdió. Los que cuelgan de los postes y las raíces son de los que todavía no llegan.

claro() arma el ring, los postes, las raíces y la selva; cielo() devuelve los triángulos pintados del fondo (brillan solos); noche() son las luces y el aire, para pantera_luz.foto. Todo va un
tono más frío y apagado que él, y la luna queda justo detrás: una pantera negra sobre fondo oscuro no se vería.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from pantera_formas import *
from estudio import hx, dire, srgb2lin
F = .36
def c_(h, k=F): return rgb(h)*k
PIS = [c_(h, .30) for h in ('#5d8a8c', '#527d82', '#6b979a', '#48717a', '#5f8f88')]; PIE = [c_(h, .44) for h in ('#5d8a8c', '#527d82', '#6b979a', '#48717a', '#5f8f88')]; PIE_O = c_('#1d3a42', .55); MUS = [c_(h, .56) for h in ('#4fa05a', '#3b8850', '#6cba5e', '#2c6e48')]; RAI = [c_(h, .55) for h in ('#5a4a52', '#47394a', '#6d5a5c', '#382d42')]; HOJ = [c_(h, .56) for h in ('#2f8f63', '#237a5c', '#46a968', '#1a5f55', '#5cc07a')]
WHITE = V(1, 1, 1); LADO = 2.95; ALTO = 1.62                    # medio lado del ring y alto de los postes
CZ = -.35
def pol(a, r, y=0.0, cz=CZ): a = math.radians(a); return V(math.sin(a)*r, y, cz + math.cos(a)*r)
def materiales_(m):
    for i, (c, f) in enumerate((((1.0, .78, .34), 1.06), ((1.0, .55, .14), .92), ((1.0, .37, .07), .78), ((.84, .22, .05), .62))): m.material(f'Farol{i}', (.05, .03, .01), emis=c, fuerza=f)
    m.material('Vela', (.05, .03, .01), emis=(1.0, .52, .13), fuerza=1.5); m.material('Bicho', (.02, .03, .01), emis=(.72, 1.0, .30), fuerza=1.3); m.material('Oro2', (.5, .5, .5), met=.2, rug=.6)

# ------------------------------------------------------------------------------ faroles
def huella(m, f, r, perro=False, giro_=0.0):
    """Una huella pintada con tinta: la firma del que perdió. La de perro lleva las uñas marcadas. f(x, y, alto) da el punto sobre el papel."""
    c, s_ = math.cos(giro_), math.sin(giro_); g = lambda x, y, h: f((x*c - y*s_)*r, (x*s_ + y*c)*r, h); T_ = c_('#2a0f0a', .5)
    def pon(P, ce): Q = np.array([g(x, y, .0016) for x, y in P]); o = g(*ce, .0024); [(lambda t: (lambda n: m.cara(t if np.dot(n, f(0, 0, .02) - f(0, 0, 0)) > 0 else t[::-1], uni(f(0, 0, .02) - f(0, 0, 0)), T_, 'Pelo'))(Modelo._normal(t)))(np.array([o, Q[i], Q[(i + 1) % len(Q)]])) for i in range(len(Q))]
    pon([(-.46, -.50), (-.52, -.22), (-.30, .02), (0, .12), (.30, .02), (.52, -.22), (.46, -.50), (.20, -.42), (0, -.38), (-.20, -.42)], (0, -.20))
    for x, y, a, b, t in ((-.62, .22, .17, .24, .45), (-.24, .56, .17, .26, .14), (.24, .56, .17, .26, -.14), (.62, .22, .17, .24, -.45)): pon([(x + a*math.cos(w)*math.cos(t) - b*math.sin(w)*math.sin(t), y + a*math.cos(w)*math.sin(t) + b*math.sin(w)*math.cos(t)) for w in (TAU*k/8 for k in range(8))], (x, y)); perro and pon([(x - .05 - math.sin(t)*.32, y + .30), (x - math.sin(t)*.52, y + .50), (x + .05 - math.sin(t)*.32, y + .30)], (x - math.sin(t)*.40, y + .36))
def farol_cielo(m, p, s=1.0, gira=0.0, inclina=0.0, n=12, firma=None):
    """Un farol de papel, de los que suben: gajos de papel sobre varillas, la llama abajo y la boca de alambre. firma: qué huella lleva (0 a 1 gato, 2 perro); sin firma, está en blanco."""
    e = uni(V(math.sin(inclina)*math.cos(gira), math.cos(inclina), math.sin(inclina)*math.sin(gira))); S_, N_ = marco(e, Z); P = ((0, .118), (.05, .138), (.15, .168), (.27, .184), (.37, .172), (.445, .124), (.475, .044)); q = lambda y, r: [p + e*y*s + (S_*math.cos(a) + N_*math.sin(a))*r*s for a in (TAU*k/n + gira for k in range(n))]; R_ = [q(*z) for z in P]
    for i in range(len(P) - 1):
        for k in range(n): t = np.array([R_[i][k], R_[i][(k + 1) % n], R_[i + 1][(k + 1) % n], R_[i + 1][k]]); nn = Modelo._normal(t); o = t.mean(0) - (p + e*.22*s); t, nn = (t, nn) if np.dot(nn, o) > 0 else (t[::-1], -nn); m.cara(t, uni(nn), WHITE, f'Farol{min(3, (0, 0, 1, 1, 2, 3)[i] + (k % 2)*(i not in (0,)))}')
    m.cara(np.array(R_[-1]), e, WHITE, 'Farol3'); aro(m, p, e, .120*s, .0085*s, c_('#4a2a16', .8), 'Cuerda', n=n, n2=4); m.gema(p + e*.030*s, e, .040*s, .070*s, WHITE, 'Llama', n=7)
    for k in range(0, n, 2): m.tubo([R_[i][k] for i in range(len(P))], [.0034*s]*len(P), c_('#6a3414', .8), 'Cuerda', n=3, jit=0)          # las varillas
    if firma is not None:
        a0 = math.atan2(float(N_[2]), float(S_[2])) + .35*math.sin(gira*3.1 + s*9); rr = lambda y: float(np.interp(y, [z[0] for z in P], [z[1] for z in P])); f = lambda x, y, h=0.0: (lambda yy: p + e*yy*s + (S_*math.cos(a0 + x/rr(yy)) + N_*math.sin(a0 + x/rr(yy)))*(rr(yy)*math.cos(math.pi/n*.55) + h/s + .003)*s)(.235 + y); huella(m, f, .082, firma == 2, .25*math.sin(gira*5))
def farol_colgado(m, p, s=1.0, col=0):
    """Farol de bambú y papel con borla: los que cuelgan de los postes y las raíces."""
    P = ((-.30, .055), (-.26, .105), (-.15, .150), (-.02, .150), (.08, .105), (.12, .055)); q = lambda y, r: ovalo(p + Y*(y - .14)*s, X, Z, r*s, r*s, n=8, p=2)
    for i in range(len(P) - 1): m.loft([q(*P[i]), q(*P[i + 1])], WHITE, f'Farol{(1, 0, 0, 1, 2)[i]}', (False, False), jit=0, jit_p=0)
    for y, r in ((-.26, .108), (-.15, .153), (-.02, .153), (.08, .108)): aro(m, p + Y*(y - .14)*s, Y, r*s, .0075*s, c_('#5a2f1c'), 'Cuerda', n=8, n2=4, arriba=Z)
    for y, r in ((-.30, .060), (.12, .060)): m.loft([ovalo(p + Y*(y - .14 + d)*s, X, Z, r*s, r*s, n=8, p=2) for d in (-.016, .016)], c_('#a8783a'), 'Oro2', jit=.03)
    m.tubo([p, p - Y*.03*s], [.006*s, .006*s], c_('#5a2f1c'), 'Cuerda', n=4); [m.mechon(p - Y*.455*s + V(math.cos(a), 0, math.sin(a))*.012*s, uni(-Y + V(math.cos(a), 0, math.sin(a))*.14), .13*s, .012*s, .008*s, c_('#b01a20', .7), c_('#e8362a', .7), arriba=V(math.cos(a), 0, math.sin(a)), mat='Saten', perfil=((0, .8), (.6, 1), (1, .4))) for a in (TAU*k/6 for k in range(6))]

# ------------------------------------------------------------------------------ piedra, raíces y hojas
def losa(m, P, y, col, g=.05):
    P = np.array(P); Q = P.copy(); P[:, 1] = y; Q[:, 1] = y - g; n = len(P); ce = P.mean(0); T_ = ce + (P - ce)*(1 - .018/np.maximum(.05, np.linalg.norm(P - ce, axis=1)))[:, None]; T_[:, 1] = y; P[:, 1] = y - .010; q = T_ if Modelo._normal(T_)[1] > 0 else T_[::-1]; m.cara(q, Y, col, 'Mojado')
    for i in range(n):
        for A, B_ in ((T_, P), (P, Q)): f = np.array([A[i], A[(i + 1) % n], B_[(i + 1) % n], B_[i]]); nn = Modelo._normal(f); f, nn = (f, nn) if np.dot(nn, f.mean(0) - ce) > 0 else (f[::-1], -nn); np.linalg.norm(nn) > 1e-10 and m.cara(f, uni(nn), col*(.92 if A is T_ else .72), 'Mojado' if A is T_ else 'Piedra')
def poste(m, c, s=1.0, sem=0):
    """Poste del ring: columna de templo con capitel de loto y musgo."""
    az = m.az; q = lambda y, a, n=8, p=3.4: ovalo(c + Y*y, X, Z, a, a, n=n, p=p, fase=.5); G = lambda u, k, cc, n: PIE[(k + int(u*9)*2) % 5]*(1.10 if n[1] > .5 else 1.0)
    m.loft([q(y, a) for y, a in ((-.08, .235), (.10, .235), (.12, .205), (.20, .205), (.22, .160), (.40, .150), (ALTO*s - .30, .138), (ALTO*s - .28, .165), (ALTO*s - .20, .170))], G, 'Piedra', jit=.07)
    for y in (.62, .98): m.loft([q(y + d, .150 + e) for d, e in ((-.045, 0), (-.035, .014), (.035, .014), (.045, 0))], lambda u, k, cc, n: c_('#b01a20', .60)*(1 if k % 2 else .85), 'Saten', jit=.05)          # vueltas de tela
    for k in range(8): a = TAU*k/8; o = V(math.cos(a), 0, math.sin(a)); m.mechon(c + Y*(ALTO*s - .22) + o*.10, uni(Y + o*.62), .22, .090, .035, PIE[k % 5], PIE[2]*1.12, arriba=o, dobla=-o*.25 + Y*.1, mat='Piedra', perfil=((0, .7), (.45, 1), (.8, .62), (1, .05)))
    m.loft([q(ALTO*s - .14, .10, 8, 2), q(ALTO*s + .02, .12, 8, 2)], PIE[3], 'Piedra'); [mata(m, c + V(math.cos(a)*.20, .10 + .02*i, math.sin(a)*.20), uni(V(math.cos(a), .8, math.sin(a))), .10 + .05*az.random()) for i, a in enumerate((sem + .4, sem + 2.5, sem + 4.4))]
    [mata(m, c + V(math.cos(a)*.15, y, math.sin(a)*.15), uni(V(math.cos(a), .4, math.sin(a))), .06 + .03*az.random()) for a, y in ((sem + 1.2, ALTO*s - .20), (sem + 3.6, .45), (sem + 5.3, .75))]
def mata(m, p, n, r, cols=None):
    cols = cols or MUS; n = uni(n); S_, N_ = marco(n, Y if abs(n[1]) < .9 else Z); az = m.az; m.gema(p, n, r, r*.30, cols[1], 'Pelo', n=7, h2=r*.15, jit=.1)
    for i in range(7): a = TAU*(i*.618 + az.uniform(-.05, .05)); f = math.sqrt((i + .5)/7); o = S_*math.cos(a) + N_*math.sin(a); m.mechon(p + o*r*.6*f, uni(n*(1.1 - .7*f) + o*(.3 + .8*f)), r*az.uniform(.5, .9), r*.28, r*.14, cols[(i + 1) % 4], cols[2 if i % 3 == 0 else 0], arriba=n, mat='Pelo', perfil=((0, .8), (.4, 1), (1, .05)))
def raiz(m, P, r0, r1, n=8, col=None, hebras=None, vuelta=.9, musgo=True):
    """Raíz de higuera vieja: hebras gruesas que se trenzan alrededor de la misma línea, con musgo arriba. Las finas son de una sola hebra."""
    P = [np.asarray(q, float) for q in P]; cl = list(zip(np.linspace(0, 1, len(P)), P)); az = m.az; K = 6*len(P); hebras = hebras or (1 if r0 < .06 else 7 if r0 > .4 else 5); ce = [curva(cl, i/(K - 1)) for i in range(K)]; N_ = V(.2, .3, 1); ma = []
    for i in range(K): S_, N_ = marco(uni(ce[min(K - 1, i + 1)] - ce[max(0, i - 1)]), N_); ma.append((S_, N_))
    R = [mz(r0, r1, (i/(K - 1))**.8) for i in range(K)]
    if hebras == 1: m.tubo([c + V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))*r1*.18 for c in ce], [r*az.uniform(.90, 1.12) for r in R], (col or RAI)[0], 'Corteza', n=n, jit=.05); return
    m.tubo(ce, [r*.62 for r in R], RAI[3]*.7, 'Corteza', n=8, jit=.04)
    for h in range(hebras):
        f0, w, fr, ph, tono = TAU*h/hebras + az.uniform(-.25, .25), az.uniform(.80, 1.28), az.uniform(1.2, 2.6), az.uniform(0, TAU), (col or RAI)[h % 4]*az.uniform(.86, 1.14); Q, r_ = [], []
        for i in range(K): t = i/(K - 1); a = f0 + TAU*vuelta*t + .55*math.sin(fr*TAU*t + ph); o = ma[i][0]*math.cos(a) + ma[i][1]*math.sin(a); Q.append(ce[i] + o*R[i]*(.62 + .10*math.sin(fr*2.3*TAU*t + ph))); r_.append(R[i]*.46*w*(1 + .10*math.sin(7*TAU*t + ph))); musgo and o[1] > .55 and az.random() < .16 and mata(m, Q[-1] + o*r_[-1]*.8, o, R[i]*az.uniform(.22, .42))
        m.tubo(Q, r_, lambda u, k, c, nn, tono=tono, ph=ph: tono*(1.20 if nn[1] > .4 else 1.0)*(1 + .06*math.sin(u*31 + ph)), 'Corteza', n=max(6, n - 2), jit=.04)
def hoja_grande(m, b, d, L, w, cols=None, cae=.55, nervio=True, parte=0):
    """Hoja de banano: ancha, partida en los bordes y con el nervio claro."""
    cols = cols or HOJ; d = uni(d); S_ = uni(np.cross(Y, d)) if abs(d[1]) < .95 else X; N = 9; az = m.az; c = lambda t: b + d*L*t - Y*cae*L*t*t; W = lambda t: w*float(np.interp(t, (0, .10, .35, .70, .92, 1), (.10, .55, 1, .88, .45, .02)))
    for s in (1, -1):
        for i in range(N):
            t0, t1 = i/N, (i + 1)/N; k = cols[int(az.random()*3.99)]*az.uniform(.9, 1.08); g = .012*(parte and i % 2); a0, a1 = c(t0 + g), c(t1 - g); ca = -Y*(.22 + .3*(az.random() if parte else 0)); b0, b1 = c(t0 + g) + (S_*s + ca + d*.25)*W(t0 + g), c(t1 - g) + (S_*s + ca + d*.25)*W(t1 - g)
            for q in (np.array([a0, a1, b1]), np.array([a0, b1, b0])):
                n = np.cross(q[1] - q[0], q[2] - q[0]); L_ = np.linalg.norm(n)
                if L_ < 1e-9: continue
                n = n/L_; q, n = (q, n) if n[1] > 0 else (q[::-1], -n); m.cara(q, n, k, 'Hoja'); m.cara(q[::-1] - n*.004, -n, k*.55, 'Hoja')
    if nervio: m.tubo([c(t) + Y*.006 for t in np.linspace(0, .97, 7)], [w*.055*(1 - .8*t) + .003 for t in np.linspace(0, 1, 7)], HOJ[4]*1.2, 'Hoja', n=5)
def banano(m, b, s=1.0, sem=0, n=8):
    """El árbol de banano: tronco blando de capas y hojas enormes. Contra uno de estos entrena las canillas."""
    az = np.random.default_rng(sem); tr = [b + V(.03*math.sin(i*1.7 + sem), .30*i, .03*math.cos(i*1.3))*s for i in range(6)]; m.tubo(tr, [(.105 - .008*i)*s for i in range(6)], lambda u, k, c, nn: mz(c_('#8fa04e', .55), c_('#6b7a3a', .55), (k % 3)/2), 'Hoja', n=9, jit=.09); t = tr[-1]
    for i in range(n): a = 137.5*i + sem*40; o = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); hoja_grande(m, t, uni(o + Y*(1.25 - .13*i)), (1.15 + .30*az.random())*s, .20*s, cae=.50 + .06*i, parte=1)
def helecho(m, b, s=1.0, n=9):
    for i in range(n): a = TAU*i/n + m.az.uniform(-.2, .2); o = V(math.cos(a), 0, math.sin(a)); hoja_grande(m, b, uni(o + Y*m.az.uniform(.7, 1.3)), .52*s*m.az.uniform(.8, 1.2), .060*s, cae=.75, nervio=False)

def petalos(m, n=110, sem=4):
    """Pétalos de cempasúchil y hojas secas pegados al piso mojado."""
    az = np.random.default_rng(sem); CO = [c_(h, .62) for h in ('#ffb01f', '#ff8a1c', '#f7d13a', '#c8332a', '#8a5a2c')]
    for i in range(n):
        a, r = az.uniform(0, TAU), .9 + 2.5*az.random()**.7; p = V(math.sin(a)*r, .010, CZ + math.cos(a)*r); t = az.uniform(0, TAU); d, l_ = V(math.sin(t), 0, math.cos(t)), V(math.cos(t), 0, -math.sin(t)); g = az.uniform(.018, .034); P = [p - d*g, p + l_*g*.55 + Y*az.uniform(0, .010), p + d*g + Y*az.uniform(0, .014), p - l_*g*.55 + Y*az.uniform(0, .008)]; c = CO[int(az.random()*4.99)]
        for q in ((0, 1, 2), (0, 2, 3)): f = np.array([P[k] for k in q]); nn = Modelo._normal(f); m.cara(f if nn[1] > 0 else f[::-1], uni(nn if nn[1] > 0 else -nn), c*az.uniform(.85, 1.1), 'Hoja')
def guirnalda(m, c, r, y, n=30, cae=.10, fase=0.0):
    """Collar de flores de ofrenda alrededor de un poste, con su borla."""
    for i in range(n): a = TAU*i/n; o = V(math.sin(a), 0, math.cos(a)); p = c + o*(r + .012) + Y*(y - cae*(.5 + .5*math.cos(a - fase))); m.gema(p, uni(o + Y*.25), .030, .026, c_(('#ffb01f', '#ff8a1c', '#fff2d8')[(i % 5 == 0)*2 or i % 2], .66), 'Flor', n=6, h2=.018, jit=.06)
    o = V(math.sin(fase), 0, math.cos(fase)); p = c + o*(r + .03) + Y*(y - cae - .02)
    for k in range(4): m.gema(p - Y*.036*k, uni(o + Y*.1), .026 - .002*k, .024, c_(('#fff2d8', '#ffb01f', '#c8332a', '#ff8a1c')[k], .66), 'Flor', n=6, h2=.016, jit=.06)
    [m.mechon(p - Y*.14 + V(math.cos(a), 0, math.sin(a))*.008, uni(-Y + V(math.cos(a), 0, math.sin(a))*.16), .15, .012, .007, c_('#ff8a1c', .66), c_('#ffb01f', .66), arriba=V(math.cos(a), 0, math.sin(a)), mat='Saten', perfil=((0, .8), (.6, 1), (1, .3))) for a in (TAU*k/6 for k in range(6))]
SELLO = (V(0, 0, .02), 1.52)          # dónde está y qué tan grande
def dibuja_sello(m, prendido):
    """Su emblema en el piso: la estrella de ocho puntas entre dos aros, en oro metido en la piedra. prendido: el mismo dibujo hecho luz."""
    import pantera_cuerpo as B
    c, R = SELLO; f = lambda x, y, h=0.0: V(c[0] + x, .0050 + (.0040 if prendido else 0) + h, c[2] - y); az = np.random.default_rng(9)
    def aro_(r, w, n=96): [tinta(m, f, [(math.sin(a0)*(r - w), math.cos(a0)*(r - w)), (math.sin(a0)*(r + w), math.cos(a0)*(r + w)), (math.sin(a1)*(r + w), math.cos(a1)*(r + w)), (math.sin(a1)*(r - w), math.cos(a1)*(r - w))], prendido, h=.0022) for a0, a1 in ((TAU*k/n, TAU*(k + 1)/n) for k in range(n))]
    aro_(R, .030); aro_(R*.90, .010); [tinta(m, f, P, prendido, centro=None, h=.0022) for P in B._estrella8(R*.735)]
    for k in range(32): tinta(m, f, B._gira([(-R*.030, R*1.045), (R*.030, R*1.045), (0, R*1.115)], 11.25*k + 5.6), prendido, h=.0022)
def sello():
    """El sello encendido, para poner encima del ring."""
    m = Modelo('Sello', 3); m.jit, m.jit_p = 0, 0; materiales(m); materiales_(m); m.pieza('A', (0, 0, 0)); dibuja_sello(m, True); return _cosas(m)
def claro(luz=True):
    """El ring y lo que tiene cerca. luz: pintar la sombra de los rincones (para el juego); la luz nueva ya la calcula sola."""
    m = Modelo('Claro', 47); m.jit, m.jit_p = .05, .05; materiales(m); materiales_(m); az = m.az; m.pieza('Piso', (0, 0, 0))
    # la plataforma: losas grandes con musgo en las juntas
    R = LADO + .55; m.cara(np.array([V(-R, -.030, CZ - R), V(-R, -.030, CZ + R), V(R, -.030, CZ + R), V(R, -.030, CZ - R)]), Y, c_('#234a40', .55), 'Pelo'); N = 9; h = 2*R/N
    for i in range(N):
        x = -R
        while x < R - .02:
            w = min(az.uniform(.50, .98), R - x); w = R - x if R - x - w < .25 else w; z0 = CZ - R + h*i; g = .016; P = [V(x + g, 0, z0 + g), V(x + g, 0, z0 + h - g), V(x + w - g, 0, z0 + h - g), V(x + w - g, 0, z0 + g)]; roto = az.random() < .10
            if roto: P[2] = P[2] + V(-w*.30, 0, 0); P.insert(3, V(x + w - g, 0, z0 + h*.6))
            losa(m, P, az.uniform(-.006, .004), PIS[int(az.random()*4.99)]*az.uniform(.86, 1.02)); az.random() < .34 and mata(m, V(x + g*.5, -.004, z0 + h*az.random()), Y, az.uniform(.035, .075)); x += w
    dibuja_sello(m, False)          # el sello del medio es el mismo que lleva tatuado
    # el talud de la plataforma, dos escalones
    for q, (dr, yy) in enumerate(((0, -.03), (.34, -.30))):
        for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o = V(sx, 0, sz); la = V(sz, 0, -sx); n = 9
            for k in range(n): a, b = -1 + 2*k/n, -1 + 2*(k + 1)/n; rr = R + dr; P = np.array([V(0, 0, CZ) + o*rr + la*rr*a + Y*yy, V(0, 0, CZ) + o*rr + la*rr*b + Y*yy, V(0, 0, CZ) + o*(rr + .02) + la*rr*b + Y*(yy - .27), V(0, 0, CZ) + o*(rr + .02) + la*rr*a + Y*(yy - .27)]); nn = Modelo._normal(P); m.cara(P if np.dot(nn, o) > 0 else P[::-1], o, PIS[int(az.random()*4.99)]*.78, 'Piedra'); P = np.array([V(0, 0, CZ) + o*rr + la*rr*a, V(0, 0, CZ) + o*rr + la*rr*b, V(0, 0, CZ) + o*(rr + .34) + la*(rr + .34)*b, V(0, 0, CZ) + o*(rr + .34) + la*(rr + .34)*a]) + Y*(yy - .27); nn = Modelo._normal(P); m.cara(P if nn[1] > 0 else P[::-1], Y, PIS[int(az.random()*4.99)]*.90, 'Mojado')
    # postes y cuerdas (las de adelante no: ahí está la cámara)
    m.pieza('Postes', (0, 0, 0)); PO = {(sx, sz): V(sx*LADO, 0, CZ + sz*LADO) for sx in (1, -1) for sz in (1, -1)}; [(poste(m, PO[q], 1.0, i), guirnalda(m, PO[q], .150, 1.17, fase=math.atan2(-q[0]*.6, 1.0))) for i, q in enumerate(((1, -1), (-1, -1), (1, 1), (-1, 1)))]; petalos(m)
    m.pieza('Cuerdas', (0, 0, 0))
    for a, b in (((-1, -1), (1, -1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))):
        A, B_ = PO[a], PO[b]
        for j, yy in enumerate((.52, .88, 1.24)):
            L = [mz(A, B_, u) + Y*(yy - .05*4*u*(1 - u)*(1 + .3*j)) for u in np.linspace(.03, .97, 22)]; soga(m, L, .044, [c_('#e6cd98', .60), c_('#d6b97e', .60), c_('#b8231f', .62) if j == 1 else c_('#c6a567', .60)], hilos=3, paso=5.0, n=9)
            for u in (.10, .50, .90): d = uni(B_ - A); q = mz(A, B_, u) + Y*(yy - .05*4*u*(1 - u)*(1 + .3*j)); m.loft([ovalo(q + d*x, Y, uni(np.cross(d, Y)), .054 + e, .054 + e, n=9, p=2) for x, e in ((-.085, -.004), (-.080, .004), (-.062, .004), (-.060, 0), (.060, 0), (.062, .004), (.080, .004), (.085, -.004))], lambda u_, k, cc, nn: c_('#d9b45a', .70) if u_ < .30 or u_ > .70 else c_('#b8231f', .66)*(1 if k % 2 else .86), 'Saten', jit=.04)
        for u in (.33, .67): q = mz(A, B_, u); soga(m, [q + Y*.44, q + Y*.8, q + Y*1.22], .017, [c_('#d6b97e', .60), c_('#c6a567', .60)], hilos=2, n=6)
    m.pieza('Faroles', (0, 0, 0)); global LUGARES; LUGARES = []
    def cuelga(p, s): farol_colgado(m, p, s); LUGARES.append((p - Y*.22*s, s))
    for q in PO.values(): farol_colgado(m, q + Y*(ALTO + .46), .92); LUGARES.append((q + Y*(ALTO + .24), .92))
    A, B_ = PO[(-1, -1)] + Y*(ALTO + .10), PO[(1, -1)] + Y*(ALTO + .10); cu = [mz(A, B_, u) + Y*(.75 - .50*4*(u - .5)**2*-1 - .5) for u in np.linspace(0, 1, 19)]
    # raíces de higuera que abrazan el fondo, con lianas y faroles
    m.pieza('Raices', (0, 0, 0)); D = V(-5.2, -.55, -4.7); raiz(m, [D + V(-.6, 0, .2), D + V(-.1, 1.7, .1), D + V(.5, 3.4, -.1), D + V(1.9, 4.9, -.3), D + V(4.2, 5.75, -.5), D + V(6.6, 5.80, -.5), D + V(8.6, 5.2, -.2)], .62, .13, 10); raiz(m, [D + V(1.0, 0, .5), D + V(.7, 1.6, .5), D + V(.9, 3.2, .3), D + V(2.1, 4.6, .1), D + V(4.4, 5.6, .0), D + V(6.0, 6.2, -.3)], .34, .10); raiz(m, [D + V(-1.6, 0, .9), D + V(-.8, 1.1, .5), D + V(-.2, 2.6, .2)], .30, .18); raiz(m, [D + V(1.9, 0, .9), D + V(1.5, 1.0, .5), D + V(1.0, 2.4, .2)], .20, .11)
    D2 = V(5.4, -.55, -5.0); raiz(m, [D2 + V(.7, 0, 0), D2 + V(.2, 1.8, 0), D2 + V(-.3, 3.6, -.1), D2 + V(-1.7, 5.1, -.2), D2 + V(-4.0, 5.9, -.1), D2 + V(-6.6, 5.7, .1), D2 + V(-8.4, 5.0, .2)], .56, .13, 10); raiz(m, [D2 + V(-.9, 0, .6), D2 + V(-.6, 1.4, .5), D2 + V(-.4, 3.0, .3), D2 + V(-1.6, 4.7, .3), D2 + V(-3.6, 6.2, 0)], .30, .10); raiz(m, [D2 + V(1.7, 0, .8), D2 + V(1.0, 1.4, .4), D2 + V(.2, 3.0, .1)], .32, .15)
    for x, z, L, r in ((-3.3, -5.0, 2.3, .030), (-2.0, -5.1, 1.5, .024), (2.7, -5.1, 1.7, .028), (3.9, -5.0, 2.5, .032)):
        t = V(x, 5.05, z); raiz(m, [t, t + V(.08, -L*.35, .05), t + V(-.05, -L*.7, 0), t + V(.03, -L, .04)], r, r*.6, 5, [HOJ[3], HOJ[1], RAI[0], HOJ[0]]); cuelga(t + V(.03, -L - .02, .04), .82)
    for x, y0, z, L in ((-4.3, 4.0, -4.6, 1.9), (-3.8, 4.5, -4.7, 1.2), (-2.6, 5.0, -4.9, 1.6), (-1.3, 5.2, -5.0, .8), (1.5, 5.2, -5.0, .8), (2.3, 5.1, -4.9, .9), (3.4, 4.8, -4.9, 1.3), (4.4, 4.2, -4.8, 2.1)):          # lianas con hojas
        c = [V(x + .05*math.sin(u*7 + x), y0 - L*u, z + .04*math.cos(u*6)) for u in np.linspace(0, 1, 9)]; m.tubo(c, [.016]*9, HOJ[3], 'Hoja', n=4)
        for i, q in enumerate(c[1:]): o = V(math.sin(i*2.4 + x), 0, math.cos(i*2.4 + x)); m.mechon(q, uni(o - Y*.9), .20 + .06*(i % 2), .060, .014, HOJ[(i + 1) % 4], HOJ[2 if i % 3 else 4], arriba=o, dobla=-Y*.35, mat='Hoja', perfil=((0, .3), (.35, 1), (.7, .75), (1, .04)))
    m.pieza('Velas', (0, 0, 0)); global VELAS; VELAS = []; rv = np.random.default_rng(8)          # lámparas de barro en el borde: ofrendas, y la luz que recorta las piernas
    def vela(p, k): c = c_('#a8552e', .8)*rv.uniform(.85, 1.1); m.loft([ovalo(p + Y*y*k, X, Z, r*k, r*k, n=9, p=2) for y, r in ((0, .034), (.012, .050), (.034, .060), (.040, .056), (.030, .046))], c, 'Corteza', (True, True), jit=.05); m.gema(p + Y*.036*k, Y, .034*k, .008*k, c_('#ffcf7a', .7), 'Marfil', n=8, h2=.002); m.mechon(p + Y*.040*k, Y, .085*k, .017*k, .017*k, WHITE, WHITE, arriba=Z, mat='Vela', perfil=((0, .45), (.25, 1), (.6, .6), (1, .02)))
    for x0, n in ((-2.62, 5), (-1.75, 4), (-.95, 3), (-.20, 4), (.62, 3), (1.45, 5), (2.30, 4), (2.72, 3)):
        c = V(x0, .0, CZ - LADO - .20); VELAS.append(c + Y*.10)
        for i in range(n): vela(c + V(rv.uniform(-.22, .22), 0, rv.uniform(-.13, .13)), rv.uniform(.85, 1.35))
    for sx in (1, -1):
        for z0 in (-1.9, -.6, .7): c = V(sx*(LADO + .22), 0, CZ + z0); VELAS.append(c + Y*.10); [vela(c + V(rv.uniform(-.10, .10), 0, rv.uniform(-.20, .20)), rv.uniform(.85, 1.3)) for _ in range(3)]
    m.pieza('Plantas', (0, 0, 0)); banano(m, V(-4.35, -.55, -2.3), 1.12, 3); banano(m, V(4.55, -.55, -2.1), 1.18, 8); banano(m, V(-6.0, -.6, -3.8), 1.35, 12); banano(m, V(6.3, -.6, -4.0), 1.4, 5)
    for x, z, s in ((-3.9, -3.7, 1.3), (3.8, -3.9, 1.4), (-4.4, -.9, 1.1), (4.5, -.7, 1.15), (-2.2, -4.5, 1.1), (2.0, -4.6, 1.2), (.1, -4.9, 1.0), (-4.2, 1.0, 1.0), (4.3, 1.2, 1.0)): helecho(m, V(x, -.58, z), s)
    for i in range(15): x = -5.6 + 11.2*i/14; z = -4.75 - .55*(i % 3); helecho(m, V(x + .2*math.sin(i*2.2), -.62, z), 1.35 + .35*((i*7) % 4)/3, 10)
    for i, (x, z, L) in enumerate(((-4.9, -5.6, 1.9), (-3.4, -6.1, 1.7), (-1.6, -6.3, 1.35), (.4, -6.4, 1.2), (2.0, -6.2, 1.45), (3.6, -6.0, 1.75), (5.0, -5.7, 2.0))):          # hojas de elefante y bananos bajos
        for k in range(6): a = TAU*k/6 + i; hoja_grande(m, V(x, -.6, z), uni(V(math.cos(a), 2.0 + .4*math.sin(k*2.1), math.sin(a))), L*(1 - .06*k), .24, cae=.42, parte=k % 2)
    luz and m.hornear_luz(dist=.7, minimo=.42, gama=.85, tinte=(.86, .96, 1.0), sin_mats=SIN_LUZ + ('Farol0', 'Farol1', 'Farol2', 'Farol3', 'Vela', 'Bicho')); return m
LUGARES = []; VELAS = []

# ------------------------------------------------------------------------------ las luces, para pantera_luz.foto
def noche(g=0.0, luna=None, clave=1.0, contra=1.0, relleno=1.0, faroles=1.0, lado=38, alto=40, aire=1.0, extra=()):
    """(luces, ambiente) mirando desde el azimut g. La luna pega de atrás por los dos costados, que es lo que recorta al negro; la clave es la luz de los faroles que tiene enfrente."""
    import pantera_luz as L
    LU = luna or LUNA; a = LU[0]
    lz = [L.sol(g + lado, alto, hx('ffdcae')*2.9*clave, 9), L.sol(a + 34, 24, hx('ff7434')*3.6*contra, 7), L.sol(a - 38, 20, hx('ff5a30')*3.2*contra, 7), L.sol(g - 68, 16, hx('58c8e0')*.62*relleno, 18)]
    return lz + [L.farol(p, hx('ff9a45')*1.15*s*faroles, .14*s) for p, s in LUGARES] + [L.farol(p, hx('ff8a34')*.20*faroles, .05) for p in VELAS] + list(extra), L.ambiente(hx('30508a')*.62*relleno, hx('2f7f86')*.60*relleno, hx('4a3026')*.34*relleno, (a, LU[1]), hx('ff7038')*1.3*contra, 4, hx('17505a')*.34, .030*aire, 6)
# ------------------------------------------------------------------------------ el cielo
LUNA = (180.0, 5.0, 8.6)          # azimut (180 = detrás del ring), altura y radio, en grados
def _dir(a, e, r=60.0): a, e = math.radians(a), math.radians(e); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))*r
def lin(h, k=1.0): return hx(h.lstrip('#'))*k
NOCHE_ = [(-30, '#04161d'), (-6, '#0a2f36'), (-1, '#145558'), (2, '#1e706c'), (6, '#1c676c'), (11, '#175168'), (18, '#133a58'), (27, '#102548'), (42, '#0d1736'), (62, '#090e27'), (90, '#06091d')]
def cielo(luna=None, faroles=1.0, sem=5, oscuro=0.0, guarda=None):
    """Los triángulos del fondo. luna: (azimut, altura, radio); faroles: cuántos; oscuro: 0 a 1, cuando se apaga todo. guarda: (azimut, altura, radio) donde no van faroles, para no ensuciar una cara."""
    LU = luna or LUNA; az = np.random.default_rng(sem); T, E = [], []; ap = 1 - oscuro; xs = [q[0] for q in NOCHE_]; cs = np.array([lin(q[1]) for q in NOCHE_]); os_ = 1 - .80*oscuro
    grad = lambda e: np.array([np.interp(e, xs, cs[:, i]) for i in range(3)])*.80*(1 - .84*oscuro)
    def cara(P, c):
        for i in range(1, len(P) - 1): T.append([P[0], P[i], P[i + 1]]); E.append(c)
    el = [-30, -14, -8, -4, -2, 0, 2, 4, 6.5, 9, 12, 15, 19, 24, 30, 38, 50, 66, 84]
    for i in range(len(el) - 1):
        for j in range(72): a0, a1 = 5*j, 5*j + 5; m_ = (el[i] + el[i + 1])/2; g = math.exp(-((((a0 + 2.5) - LU[0] + 180) % 360 - 180)/24)**2 - ((m_ - LU[1])/15)**2); cara([_dir(a0, el[i]), _dir(a1, el[i]), _dir(a1, el[i + 1]), _dir(a0, el[i + 1])], grad(m_)*az.uniform(.955, 1.055)*(1 - .35*g*ap) + lin('#ff5a34')*.13*g*ap)
    A, H, R_ = LU
    for _ in range(520):          # estrellas
        a, e = A + az.uniform(-90, 90), 6 + 50*az.random()**.9; s = az.uniform(.05, .12)*(1 + 1.7*(az.random() < .08)); c = lin(('#fff4d8', '#d8f4ff', '#e4ffe9')[int(az.random()*2.99)])*az.uniform(.35, 1.0)*(1 - .5*oscuro)
        if math.hypot((a - A)*math.cos(math.radians(e)), e - H) < R_ + 1.2: continue
        for q in (0, 90): cara([_dir(a + s*math.cos(math.radians(q + w))*l, e + s*math.sin(math.radians(q + w))*l, 58) for w, l in ((0, 1), (90, .20), (180, 1), (270, .20))], c)
    q = lambda r, w, d=56.0, x=0.0, y=0.0: _dir(A + (x + r*math.cos(w))/math.cos(math.radians(H + (y + r*math.sin(w))*.6)), H + y + r*math.sin(w), d); n = 48
    def corona(r0, r1, d, c):          # anillo pegado a la esfera: un disco grande y plano se hunde al medio y tapa lo de adelante
        R0 = np.linspace(r0, r1, max(2, int((r1 - r0)/2.5) + 2)); [cara([q(a, TAU*i/n, d), q(b, TAU*i/n, d), q(b, TAU*(i + 1)/n, d), q(a, TAU*(i + 1)/n, d)], c) for a, b in zip(R0[:-1], R0[1:]) for i in range(n)]
    for i in range(44): k_ = math.exp(-i*.078); corona(R_*(.97 + .029*i), R_*(.97 + .029*(i + 1.02)), 57.5 - .01*i, grad(H + 1)*(1 - .62*k_) + (lin('#ff4a26')*.40*k_ + lin('#ff7a3c')*.16*k_*k_)*ap)          # el resplandor, en vueltas finas
    L0, L1, L2 = (lin(h_)*k*os_ for h_, k in (('#ff9a58', 1.02), ('#f0622f', .92), ('#c23a20', .84))); ra = [0, .17, .34, .50, .65, .79, .91, 1.0]; de_ = np.random.default_rng(11)
    pu = [[(0.0, 0.0)]*n if i == 0 else [(R_*r*(1 + (0 if i == len(ra) - 1 else de_.uniform(-.030, .030))), TAU*(j + (i % 2)*.5 + (0 if i == len(ra) - 1 else de_.uniform(-.22, .22)))/n) for j in range(n)] for i, r in enumerate(ra)]          # la cara de la luna, en facetas: más clara al centro y hacia donde le da la luz
    def tono(x, y): r = math.hypot(x, y)/R_; u = lim_(.80 - .62*r**2.2 + .30*(x*.45 + y*.89)/R_, 0, 1); return mz(L2, mz(L1, L0, lim_(u*1.6 - .6, 0, 1)), lim_(u*1.7, 0, 1))*de_.uniform(.965, 1.035)
    for i in range(len(ra) - 1):
        for j in range(n):
            j1 = (j + 1) % n; a_, b_, c1, d_ = pu[i][j], pu[i][j1], pu[i + 1][j1], pu[i + 1][j]
            for t in ((a_, b_, c1), (a_, c1, d_)): x, y = (sum(r*f(w) for r, w in t)/3 for f in (math.cos, math.sin)); i == 0 and t[0] == t[1] or cara([q(r, w, 56.0) for r, w in t], tono(x, y))
    k = R_/5.4
    for x, y, r in ((-2.9, 2.0, 1.10), (1.5, 3.1, .74), (3.2, .5, .96), (-1.2, -2.8, .85), (-4.0, -.7, .58), (.6, 1.1, .46), (3.4, 2.6, .42), (-.9, 4.2, .42), (1.9, -3.4, .62), (-2.8, -3.4, .40), (4.2, -1.6, .44)):          # cráteres: el borde de arriba en sombra y el de abajo iluminado
        n2 = 26; f1, f2 = de_.uniform(0, TAU, 2); ir = [1 + .055*math.sin(2*TAU*i/n2 + f1) + .040*math.sin(5*TAU*i/n2 + f2) + de_.uniform(-.018, .018) for i in range(n2)]; bo = lambda e, dx=0, dy=0, d=55.6: [q(r*k*e*ir[i], TAU*i/n2, d, x*k + dx*r*k, y*k + dy*r*k) for i in range(n2)]; b0 = tono(x*k, y*k); cara(bo(1.10, -.04, -.10), mz(b0, L0*1.08, .38)); cara(bo(1.0, 0, 0, 55.5), mz(b0, L2*.92, .46)); cara(bo(.80, -.06, -.13, 55.4), mz(b0, L2, .30))
    def nube(a, e, w, h, c, d=54.0): up = [(a - w/2 + w*u, e + h*math.sin(math.pi*u)**.7*(.55 + .45*abs(math.sin(u*9 + a)))) for u in np.linspace(0, 1, 15)]; [cara([_dir(p[0], e - .12*h, d), _dir(p2[0], e - .12*h, d), _dir(*p2, d), _dir(*p, d)], c*(1 - .85*oscuro)) for p, p2 in zip(up[:-1], up[1:])]
    nube(A - R_*1.02, H - R_*.36, R_*1.30, .95, lin('#a8412f')*.66); nube(A + R_*1.02, H + R_*.30, R_*1.20, .85, lin('#b84a34')*.70); nube(A + R_*.55, H - R_*.62, R_*.95, .60, lin('#c9502f')*.70); nube(A + 27, 9, 17, 1.5, lin('#2f8a96')*.66); nube(A - 30, 13, 19, 1.6, lin('#2a6f94')*.66); nube(A - 14, H + 13, 11, .9, lin('#2f7a9a')*.66); nube(A + 17, H + 17, 13, 1.0, lin('#29598c')*.70)
    # montes y templos lejanos: cada fila más oscura y más cerca
    def monte(P, c, d, va=.02): [cara([_dir(a0, -14, d), _dir(a1, -14, d), _dir(a1, e1, d), _dir(a0, e0, d)], c*az.uniform(1 - va, 1 + va)*(1 - .82*oscuro)) for (a0, e0), (a1, e1) in zip(P[:-1], P[1:])]
    AN = lambda p: np.arange(A - 100, A + 101, p)
    monte([(a, 1.5 + 1.5*math.sin(a*.17) + .8*math.sin(a*.43 + 1)) for a in AN(2.5)], lin('#23807e')*.72, 52)
    def prang(a, w, h, c, d=50, luz=True):
        """Torre de templo: mazorca de piedra con sus pisos y la aguja."""
        L = [(1.45, -14), (1.45, -1), (1.45, .2), (1.12, .4), (1.06, h*.17), (1.26, h*.185), (1.26, h*.205), (.94, h*.24), (.97, h*.38), (1.12, h*.395), (1.12, h*.415), (.86, h*.45), (.84, h*.56), (.97, h*.575), (.97, h*.59), (.70, h*.63), (.62, h*.73), (.70, h*.745), (.48, h*.79), (.31, h*.88), (.16, h*.92), (.10, h*.95), (.045, h*1.02), (0, h*1.16)]
        for (w0, e0), (w1, e1) in zip(L[:-1], L[1:]):
            for s0, s1, kk in ((-1, -.38, .74), (-.38, .38, .92), (.38, 1, 1.16)): cara([_dir(a + w*w0*s0, e0, d), _dir(a + w*w0*s1, e0, d), _dir(a + w*w1*s1, e1, d), _dir(a + w*w1*s0, e1, d)], c*kk*az.uniform(.97, 1.03)*(1 - .82*oscuro))
        for s in (1, -1):          # las hojas de piedra en cada esquina
            for f, y in ((1.20, .21), (1.06, .42), (.92, .595)): cara([_dir(a + s*w*f*.72, h*y, d - .1), _dir(a + s*w*f, h*y, d - .1), _dir(a + s*w*f*1.06, h*(y + .075), d - .1)], c*(1.0 if s < 0 else 1.22)*(1 - .82*oscuro))
        if luz:
            for x, y, t in ((0, .25, 1.0), (0, .46, .8), (-.52, .06, .8), (.52, .06, .8), (0, .06, 1.1)): cara([_dir(a + w*(x - .13*t), h*y, d - .3), _dir(a + w*(x + .13*t), h*y, d - .3), _dir(a + w*(x + .13*t), h*(y + .065*t), d - .3), _dir(a + w*x, h*(y + .10*t), d - .3), _dir(a + w*(x - .13*t), h*(y + .065*t), d - .3)], lin('#ffb14a')*.95*ap)
    prang(A - 15.5, 2.0, 12.6, lin('#17626a')*.74); prang(A - 21.5, 1.35, 7.8, lin('#186870')*.74); prang(A - 10.0, 1.05, 5.8, lin('#1a6d74')*.76); prang(A + 14.6, 1.75, 10.6, lin('#17626a')*.74); prang(A + 20.4, 1.25, 7.0, lin('#186870')*.74); prang(A + 9.6, .95, 4.8, lin('#1a6d74')*.76); prang(A - 32, 2.2, 11, lin('#14565f')*.72); prang(A + 31, 2.2, 12, lin('#14565f')*.72); prang(A - 46, 2.6, 13, lin('#14565f')*.72); prang(A + 46, 2.6, 13, lin('#14565f')*.72)
    def copa(P, c, d, r, alto_):
        """Una fila de árboles: copas redondas y desparejas."""
        for a in P: h = alto_*(1 + .35*math.sin(a*.7) + .25*math.sin(a*1.9 + 2)); rr = r*az.uniform(.8, 1.25); k_ = c*az.uniform(.93, 1.07)*(1 - .82*oscuro); bru = lambda e, q: mz(q, (lin('#2fa094')*.70 + lin('#ff7a3c')*.13*math.exp(-((a - A)/22)**2))*(1 - .8*oscuro), .74*lim_((h + 1.6 - e)/6.5, 0, 1)**1.3); NI = np.linspace(-6, h - rr*.3, 16); [cara([_dir(a - rr*.9, e0, d), _dir(a + rr*.9, e0, d), _dir(a + rr*.9, e1, d), _dir(a - rr*.9, e1, d)], bru((e0 + e1)/2, k_)) for e0, e1 in zip(NI[:-1], NI[1:])]; cara([_dir(a + rr*math.cos(w)*(1 + .10*math.sin(3*w + a)), h + rr*.72*math.sin(w), d) for w in np.linspace(0, TAU, 12)[:-1]], k_); cara([_dir(a + rr*(.18 + .62*math.cos(w)), h + rr*(.24 + .34*math.sin(w)), d - .05) for w in np.linspace(0, TAU, 9)[:-1]], k_*1.18)
    copa(AN(2.1), lin('#0f5a55')*.70, 48, 1.55, .9); copa(AN(2.6) + 1.1, lin('#0a4544')*.66, 46, 1.9, -.9)
    def palma(a, e, s, c, d=44.0):
        P = [(a + .5*s*math.sin(u*1.6), -14 + (e + 14)*u) for u in np.linspace(0, 1, 6)]; [cara([_dir(p[0] - .16*s, p[1], d), _dir(p[0] + .16*s, p[1], d), _dir(p2[0] + .13*s, p2[1], d), _dir(p2[0] - .13*s, p2[1], d)], c*(1 - .82*oscuro)) for p, p2 in zip(P[:-1], P[1:])]; tx, ty = P[-1]
        for g in range(-10, 191, 25): g_ = math.radians(g); L = s*(3.0 + .5*math.sin(g*3)); pts = [(tx + math.cos(g_)*L*u, ty + math.sin(g_)*L*u*.8 - 1.5*s*u*u) for u in np.linspace(0, 1, 6)]; [cara([_dir(p[0], p[1] - .34*s*w0, d - .1), _dir(p2[0], p2[1] - .34*s*w1, d - .1), _dir(p2[0], p2[1] + .10*s*w1, d - .1), _dir(p[0], p[1] + .10*s*w0, d - .1)], c*az.uniform(.9, 1.1)*(1 - .82*oscuro)) for p, p2, w0, w1 in zip(pts[:-1], pts[1:], (.4, 1, 1, .8, .5), (1, 1, .8, .5, .05))]
    for a, e, s in ((A - 26, 7.0, 1.15), (A - 18.6, 3.6, .8), (A + 24.6, 7.8, 1.2), (A + 17.4, 3.4, .8), (A - 38, 9, 1.5), (A + 38, 9.5, 1.5), (A - 52, 10, 1.7), (A + 53, 9, 1.6), (A + 11.8, 1.6, .55), (A - 12.6, 1.8, .55)): palma(a, e, s, lin('#0a3541')*.72)
    # los faroles que ya soltó: suben en bandada, más chicos cuanto más lejos
    FA = [lin(h_)*k for h_, k in (('#ffd88a', 1.25), ('#ff9f3c', 1.15), ('#ff7a22', 1.0), ('#d9561a', .82))]
    for i in range(int(560*faroles)):
        u = az.random(); a = A + az.normal(0, 1)*(13 + 26*u); e = -1 + 52*u**.9; s = (.20 + 1.05*az.random()**4.2)*(1.0 + .35*u); no = math.hypot(a - A, e - H) < R_*.96 and az.random() < .80
        if no or (guarda and math.hypot(a - guarda[0], e - guarda[1]) < guarda[2]): continue
        k_ = az.uniform(.62, 1.0)*ap; ti = az.uniform(-.22, .22); p = lambda x, y: _dir(a + (x + ti*y)*s/math.cos(math.radians(e)), e + y*s, 43.0 - .3*(i % 7)); P = ((-.5, .34), (-.2, .44), (.15, .52), (.5, .46), (.72, .24))
        for (y0, w0), (y1, w1), c in zip(P[:-1], P[1:], FA): cara([p(-w0, y0), p(w0, y0), p(w1, y1), p(-w1, y1)], c*k_)
    T, E = np.array(T), np.array(E); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m_ = (n*T.mean(1)).sum(1) > 0; T[m_] = T[m_][:, ::-1]; import pantera_luz as L; return L.de_colores((T, np.zeros((len(T), 3)), E))

# ------------------------------------------------------------------------------ lo que vuela y lo que se rompe
def brasas(n=60, sem=3, lo=(-3, .2, -2.5), hi=(3, 3.6, 1.8), libre=None):
    """Chispas que suben de los faroles y hojas secas en el viento. libre: (centro, radio) donde no van, para no tapar la cara."""
    az = np.random.default_rng(sem); T, C, E = [], [], []
    for i in range(n):
        p = V(*[az.uniform(a, b) for a, b in zip(lo, hi)]); hoja = i % 4 == 0
        if libre is not None and np.linalg.norm((p - np.asarray(libre[0], float))[:2]) < libre[1]: continue
        R = giro(*az.uniform(0, 360, 3)); r = az.uniform(.030, .055) if hoja else az.uniform(.008, .020); P = [R @ V(0, -1, 0)*r, R @ V(.50, -.05, .24)*r, R @ V(0, 1.2, 0)*r, R @ V(-.50, -.05, .24)*r]; c = hx(('#5a6a2a', '#7a4a1e', '#3f5a34')[i % 3])*.60 if hoja else hx(('#ffb347', '#ff7a2a', '#ffd98a')[i % 3])
        for a, b, d, k in ((0, 1, 2, 1.0), (0, 2, 3, .82)): T.append([p + P[a], p + P[b], p + P[d]]); C.append(c*k*1.2 if hoja else c*.1); E.append(c*0 if hoja else c*1.5)
    import pantera_luz as L; return L.de_colores((np.array(T).reshape(-1, 3, 3), np.array(C).reshape(-1, 3), np.array(E).reshape(-1, 3)))
def _cosas(m): import pantera_luz as L; return L.de_mundo(m)
def pilar_roto(b, corte=1.36, cae=(8, 0, -40), vuela_=(.40, .40, -.05), s=1.0, sem=4):
    """Entrena la canilla contra los pilares del templo: el tocón, el pedazo que sale volando y la piedra molida."""
    global PIE
    guarda_ = PIE; PIE = [q*.80 for q in PIE]; m = Modelo('Pilar', 5); m.jit, m.jit_p = .05, .05; materiales(m); materiales_(m); az = np.random.default_rng(sem); b = np.asarray(b, float); n = 8; col = lambda u, k, c, nn: PIE[(k*3 + int(u*7)*2) % 5]*(1.10 if nn[1] > .4 else 1.0); claro_ = np.clip(PIE[2]*1.35, 0, 1); q = lambda y, a: ovalo(b + Y*y, X, Z, a*s, a*s, n=n, p=3.2, fase=.5)
    m.pieza('A', (0, 0, 0)); A = [q(y, a) for y, a in ((-.02, .215), (.10, .215), (.12, .185), (.20, .185), (.22, .150), (.70, .142), (.72, .165), (.80, .165), (.82, .140), (corte - .20, .136))]; top = np.array([p + Y*(.20 + (.13 if k % 3 == 0 else -.09)*az.uniform(.6, 1.2)) for k, p in enumerate(A[-1])]); m.loft(A + [top], col, 'Piedra', (False, False), jit=.10); m.loft([ovalo(b + Y*y, X, Z, a*s, a*s, n=n, p=3.2, fase=.5) for y, a in ((.42, .148), (.43, .164), (.52, .164), (.53, .148))], lambda u, k, c, nn: c_('#b01a20', .66)*(1 if k % 2 else .86), 'Saten', (False, False), jit=.05); [mata(m, b + V(math.cos(t)*r_, y, math.sin(t)*r_)*V(1, 1, 1), uni(V(math.cos(t), .5, math.sin(t))), g_) for t, y, r_, g_ in ((.9, .10, .20, .07), (2.6, .22, .15, .06), (1.9, .82, .14, .05), (4.0, .12, .20, .07), (.4, .62, .14, .05))]
    ce = top.mean(0) - Y*.05; [m.cara(np.array([top[k], top[(k + 1) % n], ce])[::-1 if Modelo._normal(np.array([top[k], top[(k + 1) % n], ce]))[1] < 0 else 1], Y, claro_*az.uniform(.8, 1.0), 'Piedra') for k in range(n)]
    for k in range(9):          # grietas que bajan desde el quiebre
        a = TAU*k/9 + az.uniform(-.2, .2); y0 = corte - .02 + .05*az.random(); P_ = [(a, y0)]; [P_.append((P_[-1][0] + az.uniform(-.22, .22), P_[-1][1] - az.uniform(.05, .10))) for _ in range(int(3 + 3*az.random()))]; m.tubo([b + V(math.cos(w)*.139*s, y, math.sin(w)*.139*s) for w, y in P_], [.0052*(1 - .8*i/len(P_)) for i in range(len(P_))], c_('#1a2a2c', .30), 'Piedra', n=4, jit=0)
    m.pieza('B', (0, 0, 0)); B_ = [ovalo(Y*y, X, Z, a*s, a*s, n=n, p=3.2, fase=.5) for y, a in ((.12, .134), (.42, .130), (.44, .156), (.54, .160), (.62, .115), (.70, .06))]; bot = np.array([p - Y*(.12 + (.10 if k % 3 == 1 else -.07)*az.uniform(.6, 1.2)) for k, p in enumerate(B_[0])]); m.loft([bot] + B_, col, 'Piedra', (False, True), jit=.09); ce = bot.mean(0) + Y*.05; [m.cara(np.array([bot[k], bot[(k + 1) % n], ce])[::-1 if Modelo._normal(np.array([bot[k], bot[(k + 1) % n], ce]))[1] > 0 else 1], -Y, claro_*az.uniform(.8, 1.0), 'Piedra') for k in range(n)]
    for k in range(8): a = TAU*k/8; o = V(math.cos(a), 0, math.sin(a)); m.mechon(Y*.56 + o*.10, uni(Y + o*.62), .20, .085, .035, PIE[k % 5], PIE[2]*1.12, arriba=o, dobla=-o*.25 + Y*.1, mat='Piedra', perfil=((0, .7), (.45, 1), (.8, .62), (1, .05)))
    RR = giro(*cae); d = b + Y*corte + V(*vuela_)
    for f in m.piezas['B']['caras']: f[0] = f[0] @ RR.T + d; f[1] = RR @ f[1]
    m.pieza('C', (0, 0, 0)); im = b + Y*corte
    for i in range(44): k = uni(V(az.uniform(-.35, 1.0), az.uniform(-.7, .9), az.uniform(-.8, .8))); p = im + k*az.uniform(.16, 1.0); w = az.uniform(.012, .052)*(1.5 if i < 5 else 1); m.gema(p, uni(az.normal(0, 1, 3)), w, w*az.uniform(.5, 1.0), PIE[i % 5] if i % 3 else claro_, 'Piedra', n=5, h2=w*.6, jit=.12)
    for i in range(12): w = az.uniform(.03, .08); a = az.uniform(0, TAU); m.gema(b + V(math.cos(a)*az.uniform(.25, .7), .02, math.sin(a)*az.uniform(.25, .7)), uni(V(az.uniform(-.4, .4), 1, az.uniform(-.4, .4))), w, w*.6, PIE[i % 5], 'Piedra', n=5, h2=.02, jit=.12)
    PIE = guarda_; return _cosas(m)
def farolitos(P):
    """Faroles de papel sueltos, cada uno con la huella del que perdió: [(posición, tamaño, giro, inclinación)]."""
    m = Modelo('Faroles', 3); m.jit, m.jit_p = .0, .0; materiales(m); materiales_(m); m.pieza('A', (0, 0, 0)); [farol_cielo(m, V(*p), s, g, i, firma=k % 3) for k, (p, s, g, i) in enumerate(P)]; return _cosas(m)
def hojas_cerca(L, cols=None, k=.42):
    """Hojas oscuras pegadas a la cámara, para enmarcar: [(base, hacia dónde, largo, ancho)]."""
    m = Modelo('Cerca', 3); m.jit, m.jit_p = .05, .05; materiales(m); materiales_(m); m.pieza('A', (0, 0, 0)); co = cols or [q*k for q in HOJ]; [hoja_grande(m, V(*b), V(*d), l, w, co, cae=.30, parte=1) for b, d, l, w in L]; return _cosas(m)

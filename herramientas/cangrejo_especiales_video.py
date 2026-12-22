"""Video de los tres ataques especiales del Cangrejo boxeador: Gancho arpón, Perla de marea y Uppercut de fuego, de noche en el ring.

    python3 herramientas/cangrejo_especiales_video.py prueba <toma> 0.8,1.6 [salida.jpg]    cuadros sueltos (segundos de la película)
    python3 herramientas/cangrejo_especiales_video.py rodar [<toma> ...]                    graba tomas (un .mp4 cada una)
    python3 herramientas/cangrejo_especiales_video.py lamina [salida.jpg]                   lámina con los momentos de cada ataque
    python3 herramientas/cangrejo_especiales_video.py junta salida.mp4                      une todo y le pone el sonido

Cada toma tiene un reloj: dice qué segundo del ataque se ve en cada segundo de la película (así hay cámara lenta y golpes que congelan).
El cangrejo pega hacia +z. Los clips no traen lo que sale volando: el arpón, la perla y el fuego los pone este archivo, como lo hará el juego.
"""
import math, os, subprocess, sys
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
NV = nivel_de('cangrejo')
import cangrejo_video as CV
from cangrejo_video import C, RING, hacer_ring, GENTE, VIEJO, MR, ks
import leon_alba_video as LV, leon_alba_ataques_video as LA
from leon_alba_video import M4, RY, RX, RZ, suave, mz, lin, CRECE, CHISPA, ORO as ORO_R, FPS
from leon_alba_ataques_video import nada, pon, listo, losa, rampa, HUMO, vuela, cuerpo, parado, pelea, orto, eje_ang
import vfx
from vfx import emisor, luz, halo, tramo
from cangrejo_clips import ARPON_SALE, LATE_ARPON, T_ARPON, T_PERLA, PERLA_SALE, T_FUEGO, FUEGO_GOLPE, FUEGO_CAE, FUEGO_ALTO
from cangrejo_sonido import *
GLB = CV.GLB; OUT = os.environ.get('SALIDA', '/tmp/cangrejo_especiales'); W, H = 1280, 720; TAU = 2*math.pi; Y1 = np.array([0, 1.0, 0]); Z1 = np.array([0, 0, 1.0]); PUNO = [0, .165, 0]          # el centro del guante, desde la muñeca
MAINE, SIAMES, NEGRO, HUSKY, GOLDEN, BEAGLE = LA.MAINE, LA.SIAMES, LA.NEGRO, LA.HUSKY, LA.GOLDEN, LA.BEAGLE
def V3(*a): return np.array(a, float)

# ------------------------------------------------------------------------------ colores
ORO_L = [[0, [3.0, 2.2, 1.0, 0]], [.15, [3.0, 2.0, .8, .9]], [1, [2.2, .9, .2, 0]]]
AGUA = [[0, [.05, .30, .85, 0]], [.12, [.06, .36, .95, .80]], [.70, [.10, .46, 1.0, .60]], [1, [.2, .62, 1.0, 0]]]; AGUA_L = [[0, [.1, .6, 1.1, 0]], [.15, [.15, .75, 1.3, .34]], [1, [.1, .5, 1.0, 0]]]
ESPUMA = [[0, [.80, .95, 1.0, 0]], [.15, [.80, .95, 1.0, .70]], [1, [.9, .97, 1.0, 0]]]; GOTA = [[0, [.16, .50, .98, .95]], [.85, [.18, .54, 1.0, .85]], [1, [.2, .55, 1.0, 0]]]; BURB = [[0, [.8, .96, 1.0, 0]], [.15, [.8, .96, 1.0, .85]], [1, [.8, .96, 1.0, 0]]]; ARO_A = [[0, [.55, 1.6, 2.3, .62]], [1, [.10, .60, 1.4, 0]]]; NIEBLA = [[0, [.62, .84, 1.0, 0]], [.3, [.62, .84, 1.0, .20]], [1, [.8, .95, 1.0, 0]]]
FUEGO = [[0, [2.7, 1.7, .7, 0]], [.08, [2.8, 1.25, .30, .50]], [.32, [2.6, .62, .08, .50]], [.68, [1.9, .20, .03, .30]], [1, [.6, .03, .02, 0]]]; LLAMA = [[0, .45], [.2, 1], [.7, .75], [1, .2]]; CENIZA = [[0, [3.4, 1.5, .4, 0]], [.12, [3.4, 1.4, .3, .95]], [.6, [2.4, .5, .08, .85]], [1, [.8, .06, .03, 0]]]
def polvo_n(a): c = [.42, .47, .62]; return [[0, c + [0]], [.12, c + [a]], [1, c + [0]]]
def polvo(t, pos, n=10, r=.25, v=(.6, 1.6), tam=(.28, .60), alfa=.40, vida=.8, dt=.05, nodo='Mundo', dir=(0, 1, 0), vel=(.15, .5)): return emisor(nombre='polvo', nodo=nodo, pos=list(pos), sin_escala=True, ventana=[t, t + dt], una_vez=True, tex='humo', add=False, cantidad=n, vida=vida, forma='anillo', anillo=[r, .04], vel_radial=list(v), vel=list(vel), dir=list(dir), abre=30, amort=2.4, tam=list(tam), curva=CRECE, rampa=polvo_n(alfa), giro=[-1.2, 1.2], suave=.25)
def aro(t, pos, r, vida=.45, col=None, nodo='Mundo', add=True): return emisor(nombre='aro', nodo=nodo, pos=[pos[0], .035, pos[2]], ventana=[t, t + .05], una_vez=True, tex='onda', plano=True, add=add, cantidad=1, vida=vida, radio=0, vel=[0, 0], tam=[2*r, 2*r], curva=[[0, .12], [.35, .72], [1, 1]], rampa=col or [[0, [2.8, 2.0, .9, .85]], [1, [2.2, .9, .2, 0]]])
def choque(t, pos, dir, n=40, fz=1.0, chispa=CHISPA, brillo=(3.0, 2.2, 1.1), luz_=(1, .74, .36), q=1.0):
    """El golpe que llega: chispas largas, estrellas, anillo, destello y luz. q: cuánto dura el destello (menos si se ve en cámara lenta)."""
    k = dict(nodo='Mundo', pos=list(pos)); v = dict(ventana=[t, t + .05], una_vez=True); b = list(brillo)
    return ([emisor(nombre='chispas', tex='chispa', cantidad=n, vida=.55, radio=.18, vel=[2.4*fz, 8.0*fz], dir=list(dir), abre=70, grav=[0, -7.5, 0], amort=2.2, alinear=True, estira=.10, est_max=6, tam=[.07, .15], rampa=chispa, **k, **v),
             emisor(nombre='estrellas', tex='destello', cantidad=12, vida=.6, radio=.25, vel=[.8, 3.0], dir=list(dir), abre=90, amort=2.6, tam=[.14, .36], curva=[[0, .4], [.15, 1], [1, .2]], rampa=[[0, b + [0]], [.12, b + [.9]], [1, [x*.6 for x in b] + [0]]], giro=[-2, 2], **k, **v),
             emisor(nombre='anillo', tex='anillo', cantidad=1, vida=.32*q, radio=0, vel=[0, 0], tam=[2.7*fz]*2, curva=[[0, .18], [.35, .72], [1, 1]], rampa=[[0, b + [.50]], [1, [x*.6 for x in b] + [0]]], **k, **v)],
            [luz(color=list(luz_), energia=3.0*fz, alcance=4.2, ventana=[t, t + .30*q], curva_t=[[t, .3], [t + .03*q, 1], [t + .30*q, 0]], **k)],
            [halo(tex='destello', tam=3.2*fz, color=b + [.70], ventana=[t, t + .22*q], curva_t=[[t, .4], [t + .03*q, 1], [t + .22*q, 0]], pulso=0, **k), halo(tex='suave', tam=2.2*fz, color=b + [.28], ventana=[t, t + .22*q], curva_t=[[t, .4], [t + .03*q, 1], [t + .22*q, 0]], pulso=0, **k)])
def doble(E):
    """La mitad de los salpicones usa el segundo dibujo, para que no se note que se repite."""
    L = []
    for e in E:
        if e['tex'] == 'salpica': n = e['cantidad']; L += [dict(e, cantidad=n - n//2), dict(e, tex='salpica2', cantidad=n//2, nombre=e['nombre'] + '2')]
        else: L.append(e)
    return L
class Defs:
    def __init__(s, **nodos): s.E, s.L, s.H, s.nodos = [], [], [], dict(Mundo=lambda t: np.eye(4), **nodos)
    def suma(s, g): s.E += g[0]; s.L += g[1]; s.H += g[2]
    def dic(s): return dict(emisores=doble(s.E), luces=s.L, halos=s.H, nodos=s.nodos)
def lugar_(p): return M4(np.eye(3), np.asarray(p, float))
def cruz(P, c, d, tam, col, est=6.0, tex='suave', su=.03): pon(P, c, tam, col, tex, su=su, dir=np.asarray(d, float), est=max(1.01, est))
def plano(c, r, eje, col, tex='onda', add=True, giro_=0.0):
    """Un aro parado en el aire, mirando hacia "eje"."""
    e = np.asarray(eje, float)/np.linalg.norm(eje); u = np.cross(e, Y1 if abs(e[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(e, u); a, b = (u*math.cos(giro_) + v*math.sin(giro_))*r, (-u*math.sin(giro_) + v*math.cos(giro_))*r; c = np.asarray(c, float); return ([c - a - b, c + a - b, c + a + b, c - a + b], vfx.TEX[tex], list(col), add)
def cinta(P, sim, nodo, t, ta, tb, dura, tam, col, alfa=.30, n=64, caliente=(3.2, 2.8, 2.0), pos=PUNO):
    """Estela suave de por dónde pasó un guante entre ta y tb."""
    for j in range(n):
        q = t - dura*j/n
        if not ta <= q <= tb: continue
        a = 1 - j/n; M = sim.nodo(q, nodo); p = M[:3, :3] @ np.asarray(pos, float) + M[:3, 3]; h = max(0, 1 - (j/n)/.35); pon(P, p, tam*(.25 + .75*a), [*(np.array(col)*(1 - h) + np.array(caliente)*h), alfa*a**1.4], su=.05)
def brasa(P, sim, nodo, t, ojo, tam, col, alfa, giro_=None, pos=PUNO, cerca=.34):
    """Luz por delante del guante (hacia la cámara), para que el cuero se vea caliente."""
    if alfa < .004: return
    M = sim.nodo(t, nodo); p = M[:3, :3] @ np.asarray(pos, float) + M[:3, 3]; q = ojo - p; pon(P, p + q/np.linalg.norm(q)*cerca, tam, [*col, alfa], 'suave' if giro_ is None else 'destello', su=.02, rot=giro_ or 0.0)
def rival(raza, t, th, x, z, v, antes, vueltas=1, cara=math.pi, alto=.95, tinte=2.6):
    """En su lugar hasta que le pegan (th); después vuela, cae de espaldas y resbala."""
    if t < th: return antes(t)
    c, R, _ = vuela(t - th, (x, alto, z), v, cara, vueltas); return cuerpo(raza, 'quieto', c, R, tinte if t - th < .05 else 1.0)
def centro(t, th, x, z, v, alto=.95): return vuela(max(0, t - th), (x, alto, z), v, math.pi)[0]
def cae(th, x, z, v, alto=.95): c, _, u1 = vuela(9, (x, alto, z), v, 0); return th + u1, c

# ------------------------------------------------------------------------------ 1 · el gancho que sale como una lanza
ZA = -3.2; VA = 17.0
def t_arpon():
    t0 = .20; tS = t0 + ARPON_SALE; c0, c1 = t0 + .30, t0 + 1.08; G = 'GuanteI'; esc_ = 1.08; PUNTA = 1.14*esc_; x1, z1, x2, z2 = .10, 1.80, -.12, 3.0; v1, v2 = V3(2.4, 6.6, 5.2), V3(-2.3, 6.2, 5.4)
    def pA(t): return V3(-.01, .915, ZA + 1.50 + VA*(t - tS))          # el centro del arpón
    th1, th2 = tS + (z1 - .30 - (ZA + 1.50 + PUNTA))/VA, tS + (z2 - .30 - (ZA + 1.50 + PUNTA))/VA; fin = tS + .62
    def gatos(t, sim):
        m = suave((t - t0 - .45)/.45)
        def husky(t): return parado(HUSKY, x1 + .012*math.sin(t*47)*m, z1 + .10*m, math.pi, 'quieto', inc=-.16*m)
        def maine(t): return parado(MAINE, x2 + .012*math.sin(t*43 + 1)*m, z2 + .06*m, math.pi, 'quieto', inc=-.13*m)
        return [rival(HUSKY, t, th1, x1, z1 + .10, v1, husky, 2), rival(MAINE, t, th2, x2, z2 + .06, v2, maine, 2)]
    d = Defs(Arpon=lambda t: lugar_(pA(max(tS, t))), Piso=lambda t: lugar_(pA(max(tS, t))*[1, 0, 1])); g = dict(nodo=G, pos=PUNO, sin_escala=True); lat = [t0 + a for a in LATE_ARPON]
    d.E += [emisor(nombre='absorbe', tex='trazo', ventana=[c0, c1], cantidad=130, vida=.40, forma='superficie', radio=1.45, vel_radial=[-3.7, -2.9], vel=[0, 0], alinear=True, estira=.34, est_max=7, tam=[.05, .11], rampa=[[0, [3.0, 1.9, .6, 0]], [.4, [3.0, 1.9, .6, .75]], [1, [3.2, 2.8, 1.8, .95]]], **g),
            emisor(nombre='motas', tex='destello', ventana=[c0, c1], cantidad=46, vida=.45, forma='superficie', radio=.30, vel=[.2, .7], abre=180, vel_tangente=[-1.4, 1.4], tam=[.07, .20], curva=[[0, .3], [.3, 1], [1, .1]], rampa=ORO_L, giro=[-3, 3], **g),
            emisor(nombre='piedritas', nodo='Mundo', pos=[-.05, .02, ZA], tex='chispa', ventana=[c0 + .2, c1], cantidad=34, vida=.55, forma='anillo', anillo=[.75, .02], vel=[1.0, 2.6], abre=14, grav=[0, -4, 0], tam=[.03, .07], rampa=ORO_L), polvo(c0 + .05, (-.05, .04, ZA), 12, .5, (.2, .9), alfa=.24), polvo(c0 + .45, (-.05, .04, ZA), 14, .6, (.4, 1.3), alfa=.30), polvo(tS, (-.05, .04, ZA - .15), 20, .4, (1.0, 2.6), (.35, .8), .42, dir=(0, .6, -1), vel=(.4, 1.6)), aro(tS, (0, 0, ZA + .5), 2.3, .40)]
    for a in lat: d.E.append(emisor(nombre='late', tex='anillo', ventana=[a - .20, a - .15], una_vez=True, cantidad=1, vida=.22, radio=0, vel=[0, 0], tam=[2.1, 2.1], curva=[[0, 1], [1, .16]], rampa=[[0, [3.0, 1.6, .4, 0]], [.5, [3.0, 1.6, .4, .22]], [1, [3.2, 2.4, 1.2, .55]]], **g)); d.H.append(halo(tex='destello', tam=1.9, color=[3.0, 2.3, 1.1, .70], ventana=[a - .02, a + .16], curva_t=[[a - .02, .3], [a + .02, 1], [a + .16, 0]], pulso=0, **g))
    en = [[c0, 0], [c0 + .30, .55], [c1, 1.1], [tS, 1.15], [tS + .03, .55], [tS + .5, 0]]; d.H += [halo(tex='suave', tam=1.25, color=[3.0, 1.2, .22, .40], ventana=[c0, tS + .5], curva_t=en, pulso=.06, **g), halo(tex='suave', tam=.74, color=[3.2, 1.9, .6, .62], ventana=[c0, tS + .5], curva_t=en, pulso=.10, **g), halo(tex='suave', tam=.40, color=[3.2, 2.9, 2.2, .55], ventana=[c0, tS + .3], curva_t=[[c0, 0], [c0 + .35, .3], [c1, 1.1], [tS, 1.1], [tS + .3, 0]], pulso=.12, **g)]
    d.L += [luz(color=[1, .66, .26], energia=6.0, alcance=3.6, ventana=[c0, tS + .5], curva_t=[[c0, 0], [c0 + .15, .35], [c1, 1], [tS, 1.1], [tS + .5, 0]], parpadeo=.10, **g), luz(nodo='Arpon', color=[1, .74, .34], energia=3.2, alcance=4.0, ventana=[tS, fin], curva_t=[[tS, 1.4], [fin - .1, 1], [fin, 0]])]
    g_ = choque(tS, (0, .915, ZA + 1.35), (0, .1, 1), 60, .80, q=.16); g_[0].pop(); d.suma(g_); d.E += [emisor(nombre='fogonazo', nodo='Mundo', pos=[0, .915, ZA + 1.3], tex='trazo', ventana=[tS, tS + .05], una_vez=True, cantidad=46, vida=.30, radio=.12, dir=[0, 0, 1], abre=24, vel=[6, 17], amort=2.0, alinear=True, estira=.10, est_max=7, tam=[.07, .15], rampa=ORO_L),
            emisor(nombre='estela', nodo='Arpon', pos=[0, 0, -.5], tex='suave', ventana=[tS, fin], cantidad=260, vida=.30, radio=.05, vel=[0, .2], tam=[.18, .32], curva=[[0, 1], [1, .1]], rampa=[[0, [3.0, 1.8, .6, .20]], [.4, [2.8, 1.1, .2, .16]], [1, [1.6, .3, .05, 0]]]),
            emisor(nombre='estela_chispa', nodo='Arpon', tex='chispa', ventana=[tS, fin], cantidad=170, vida=.50, radio=.12, vel=[.4, 1.8], abre=180, vel_tangente=[-2, 2], grav=[0, -3, 0], tam=[.05, .11], rampa=CHISPA),
            emisor(nombre='surco', nodo='Piso', pos=[0, .06, 0], tex='humo', add=False, ventana=[tS, fin], cantidad=150, vida=.75, forma='caja', caja=[.16, .02, .3], dir=[0, 1, 0], abre=70, vel=[.7, 2.2], amort=2.6, tam=[.28, .66], curva=CRECE, rampa=polvo_n(.34), giro=[-1, 1], suave=.25)]
    for th, x, z, v, sg in ((th1, x1, z1, v1, 1), (th2, x2, z2, v2, -1)):
        d.suma(choque(th, (x, 1.0, z - .1), (sg*.5, .6, .5), 70, 1.10, q=.34)); tc, c = cae(th, x, z, v); d.E.append(polvo(tc, (c[0], .05, c[2]), 16, .4, (.8, 2.4), (.35, .8), .42)); d.E.append(emisor(nombre='tras', nodo=f'Volando{sg}', tex='destello', ventana=[th, th + .5], cantidad=36, vida=.5, radio=.3, vel=[.1, .5], tam=[.08, .20], rampa=ORO_L, giro=[-2, 2])); d.nodos[f'Volando{sg}'] = lambda t, th=th, x=x, z=z, v=v: lugar_(centro(t, th, x, z, v))
    def extra(t, sim):
        P, L, S, M = nada(), [], [], {}; cinta(P, sim, G, t, c1 - .02, tS + .04, .16, .46, (2.9, 1.2, .25), .30); k = float(np.interp(t, [c0, c0 + .4, c1, tS, tS + .05, tS + .45], [0, .45, 1, 1, .5, 0])); late = sum(LA.campana(t, a, .07) for a in lat); brasa(P, sim, G, t, sim.ojo, .52, (3.0, 1.1, .20), .34*k); brasa(P, sim, G, t, sim.ojo, .30, (3.2, 2.2, .9), .30*k*k + .22*late); brasa(P, sim, G, t, sim.ojo, 1.5 + .5*late, (3.0, 1.9, .7), (.26*k*k + .35*late)*(t < tS + .02), giro_=2.2*t)
        u = t - tS
        for k in range(9):                                                          # aros de aire que deja al pasar
            zk = ZA + 1.5 + .75*k; q = u - (zk - (ZA + 1.5))/VA
            if 0 <= q < .34: a = q/.34; S.append(plano((-.01, .915, zk), (.22 + .85*(1 - (1 - a)**2.2)), Z1, [2.8, 1.9, .8, .55*(1 - a)**1.5], 'onda'))
        if u >= 0:                                                                  # el camino que dejó: una raya que se apaga
            for zk in np.arange(ZA + 1.3, min(pA(t)[2], 9), .20): q = u - (zk - ZA - 1.5)/VA; a = max(0, 1 - q/.42); cruz(P, (-.01, .915, zk), Z1, .20*a + .02, [2.9, 1.6, .5, .16*a*a], 3.2) if a > .02 else None; S.append(losa((-.01, 0, zk), .34, [2.6, 1.5, .5, .16*a*a], y=.02)) if a > .02 else None
        if 0 <= u < fin - tS:
            f = min(1, u/.02)*(1 - suave((u - .50)/.12)); c = pA(t); tip = c + Z1*PUNTA; e = esc_*(.45 + .55*min(1, u/.03)); M['FxArpon'] = M4(RZ(26*u*TAU/6)*e, c); tit = 1 + .10*math.sin(t*131)
            cruz(P, c - Z1*.35, Z1, .86*tit, [2.8, .80, .10, .22*f], 3.8, su=.10); cruz(P, c - Z1*.55, Z1, .26, [3.0, 1.4, .3, .26*f], 7.0); cruz(P, c - Z1*1.2, Z1, .10, [3.2, 2.6, 1.4, .50*f], 16.0, su=.01)
            pon(P, tip, .85*tit, [3.2, 2.2, 1.0, .42*f], 'destello', su=.05)
            for sg, w in ((1, 1), (-1, 1)):                                         # el aire se abre en la punta
                for ax in (Y1, V3(1, 0, 0)): q = -Z1*math.cos(.50) + sg*ax*math.sin(.50); [cruz(P, tip + q*r_ + Z1*.12, q, .13 - .05*i, [2.8, 2.0, 1.0, (.42 - .15*i)*f], 5.0) for i, r_ in enumerate((.34, .78))]
            for h in range(3):                                                      # tres hilos de luz enroscados
                for j in range(46): s_ = j/46; a = h*TAU/3 + 10.5*s_ - 46*u; r = (.12 + .30*s_)*esc_; pon(P, c + Z1*(-.10 - 2.7*s_) + V3(math.cos(a)*r, math.sin(a)*r, 0), .115*(1 - s_) + .03, [2.9, 1.5 - .8*s_, .4 - .3*s_, .34*(1 - s_)**1.2*f], su=.02)
        k = t - (t0 + 1.72)                                                         # sopla el guante: sale humo
        return listo(P), L, S, M
    soplo = [t0 + 2.04, t0 + 2.36]; d.E += [emisor(nombre='humito', tex='humo', add=False, ventana=[t0 + 1.55, t0 + 2.75], cantidad=26, vida=1.0, radio=.05, vel=[.35, .75], abre=12, turb=.12, tam=[.10, .24], curva=CRECE, rampa=[[0, [.72, .76, .90, 0]], [.2, [.72, .76, .90, .42]], [1, [.8, .84, .95, 0]]], giro=[-1, 1], **dict(g, pos=[0, .30, 0]))] + [emisor(nombre='soplo', tex='humo', add=False, ventana=[a, a + .10], cantidad=60, vida=.55, radio=.05, dir=[.75, .35, .55], abre=16, vel=[1.4, 2.8], amort=3, tam=[.10, .26], curva=CRECE, rampa=[[0, [.85, .90, 1.0, 0]], [.15, [.85, .90, 1.0, .40]], [1, [.9, .94, 1.0, 0]]], **dict(g, pos=[0, .24, 0])) for a in soplo]
    # película: cerca mientras carga, de costado y en cámara lenta cuando sale, y cerca otra vez cuando sopla
    reloj = [(0, 0), (1.34, 1.34), (1.44, tS), (2.16, th1), (2.22, th1 + .003), (2.62, th2), (2.68, th2 + .004), (2.80, th2 + .09), (3.42, th2 + .71), (3.44, 2.06), (4.56, 3.18)]
    return dict(nombre='Gancho arpón', hace='Carga el gancho y lo tira como una lanza: atraviesa la fila', dur=4.50, reloj=reloj, z=ZA, tramos=[(0, 'Idle_loop', .6), (t0, 'Gancho_arpon', 0), (t0 + T_ARPON, 'Idle_loop', 0)], gatos=gatos, extra=extra, defs=d.dic(),
                oscuro=lambda t: suave((t - c0)/.35)*(1 - suave((t - th2 - .02)/.18)), tiembla=[(1.44, .030), (2.18, .050), (2.64, .060)], flash=[(1.44, .16), (2.17, .12), (2.63, .16)],
                cam=[C(0, -30, 6, 4.3, 0, .74, ZA + .05), C(.9, -44, 4, 3.5, -.16, .70, ZA - .12), C(1.34, -52, 3, 3.3, -.18, .70, ZA - .15), C(1.36, -62, 4, 6.0, 0, .92, ZA + 1.10, 'p'), C(1.50, -64, 4, 6.0, 0, .92, ZA + 1.30), C(2.16, -74, 4, 6.4, 0, .98, .55, 'l'), C(2.68, -70, 5, 7.0, 0, 1.02, 1.75, 'l'), C(3.42, -60, 8, 8.8, 0, 1.35, 3.1, 'd'), C(3.44, -24, 5, 3.7, -.02, .78, ZA + .12, 'p'), C(4.50, -8, 4, 3.3, -.02, .80, ZA + .12)])

# ------------------------------------------------------------------------------ 2 · la perla de marea
ZP = -2.6; VP = 7.2
def t_perla():
    t0 = .20; tS = t0 + PERLA_SALE; c0, c1 = t0 + .28, t0 + 1.06; x1, z1, x2, z2 = 0.0, 1.95, .95, 2.05; v1, v2 = V3(-1.7, 6.6, 4.9), V3(3.6, 5.8, 3.6); P1 = V3(0, .80, ZP + 1.16); tE = tS + (z1 - .45 - P1[2])/VP; PE = V3(0, .88, z1 - .40); memo = {}
    def r_(t): return float(np.interp(t, [c0, c1, tS, tE], [.10, 1.0, 1.05, 1.50]))
    def pP(t, sim=None):
        if t < t0 + 1.08 or sim is None and 'q' not in memo: return None
        k = lin((t - t0 - 1.08)/(PERLA_SALE - 1.08)); k = k**1.6
        if t < tS: return memo['q']*(1 - k) + P1*k
        return P1 + Z1*VP*(min(t, tE) - tS) + Y1*.05*math.sin(math.pi*lin((t - tS)/(tE - tS)))
    def nodo_perla(t):
        sim = memo['sim']
        if t < t0 + 1.08: M = sim.base(t, 'FxPerla'); return lugar_(M[:3, 3])
        if 'q' not in memo: memo['q'] = sim.base(t0 + 1.0667, 'FxPerla')[:3, 3]
        return lugar_(pP(t))
    def gatos(t, sim):
        m = suave((t - t0 - .5)/.45)
        def golden(t): return parado(GOLDEN, x1 + .010*math.sin(t*41)*m, z1 + .08*m, math.pi, 'quieto', inc=-.14*m)
        def siames(t): return parado(SIAMES, x2, z2, math.pi - .35, 'quieto', inc=-.10*m)
        return [rival(GOLDEN, t, tE, x1, z1 + .08, v1, golden, 2, tinte=np.array([1.1, 1.5, 1.9])), rival(SIAMES, t, tE + .04, x2, z2, v2, siames, 1, tinte=np.array([1.1, 1.5, 1.9]))]
    d = Defs(Perla=nodo_perla, Piso=lambda t: lugar_(nodo_perla(t)[:3, 3]*[1, 0, 1])); p = dict(nodo='Perla', sin_escala=True); vu, ca = [tS - .02, tE], [c0, t0 + 1.12]
    d.E += [emisor(nombre='absorbe', tex='trazo', ventana=ca, cantidad=120, vida=.42, forma='superficie', radio=1.25, vel_radial=[-2.9, -2.2], vel_tangente=[1.6, 2.6], vel=[0, 0], alinear=True, estira=.40, est_max=7, tam=[.045, .09], rampa=[[0, [.3, 1.2, 1.9, 0]], [.4, [.3, 1.3, 2.0, .80]], [1, [1.2, 2.2, 2.6, .95]]], **p),
            emisor(nombre='absorbe_agua', tex='gotita', add=False, ventana=ca, cantidad=90, vida=.45, forma='superficie', radio=1.05, vel_radial=[-2.2, -1.7], vel_tangente=[1.4, 2.2], vel=[0, 0], alinear=True, estira=.35, est_max=2.2, tam=[.028, .070], rampa=GOTA, **p),
            emisor(nombre='gotas_giran', tex='gotita', add=False, ventana=[c0 + .15, tE], cantidad=60, vida=.40, forma='superficie', radio=.36, vel_tangente=[3.0, 4.6], vel=[0, .5], abre=180, alinear=True, estira=.5, est_max=3, tam=[.03, .065], rampa=GOTA, **p),
            emisor(nombre='burbujas_piso', nodo='Mundo', pos=[-.1, .04, ZP], tex='burbuja', add=False, ventana=[c0, tS + .1], cantidad=34, vida=.95, forma='anillo', anillo=[.62, .02], vel=[.5, 1.3], abre=16, turb=.20, tam=[.05, .15], curva=[[0, .3], [.2, 1], [1, 1]], rampa=BURB),
            emisor(nombre='remolino_piso', nodo='Mundo', pos=[-.1, .05, ZP], tex='trazo', ventana=[c0, tS], cantidad=90, vida=.60, forma='anillo', anillo=[.85, .02], vel_tangente=[2.0, 3.2], vel_radial=[-.7, -.3], vel=[0, .15], alinear=True, estira=.8, est_max=6, tam=[.07, .13], rampa=[[0, [.2, .9, 1.8, 0]], [.3, [.3, 1.2, 2.0, .60]], [1, [.2, .8, 1.6, 0]]], suave=.10),
            emisor(nombre='estela_agua', tex='salpica', add=False, ventana=vu, cantidad=210, vida=.50, forma='esfera', radio=.22, dir=[0, .1, -1], abre=30, vel=[.4, 1.8], amort=2.5, tam=[.26, .56], curva=CRECE, rampa=AGUA, giro=[-3, 3], **p),
            emisor(nombre='estela_luz', tex='chorro', ventana=vu, cantidad=200, vida=.38, forma='esfera', radio=.26, dir=[0, .1, -1], abre=16, vel=[.5, 2.0], amort=2.5, alinear=True, estira=.6, est_max=3, tam=[.18, .34], rampa=AGUA_L, **p),
            emisor(nombre='estela_gotas', tex='gotita', add=False, ventana=vu, cantidad=220, vida=.70, forma='superficie', radio=.30, abre=180, vel=[.3, 1.4], vel_tangente=[1, 2.4], grav=[0, -6, 0], alinear=True, estira=.5, est_max=3, tam=[.03, .07], rampa=GOTA, **p),
            emisor(nombre='estela_burbujas', tex='burbuja', add=False, ventana=vu, cantidad=80, vida=1.0, forma='superficie', radio=.30, abre=180, vel=[.2, .8], grav=[0, .7, 0], turb=.2, tam=[.05, .15], rampa=BURB, **p), emisor(nombre='estela_niebla', tex='humo', add=False, ventana=vu, cantidad=70, vida=.75, forma='esfera', radio=.2, abre=180, vel=[.1, .4], tam=[.35, .7], curva=CRECE, rampa=NIEBLA, giro=[-1, 1], suave=.2, **p),
            emisor(nombre='surco', nodo='Piso', pos=[0, .04, 0], tex='gotita', add=False, ventana=vu, cantidad=170, vida=.55, forma='caja', caja=[.14, .02, .15], abre=48, vel=[1.0, 2.8], grav=[0, -7, 0], alinear=True, estira=.5, est_max=3.5, tam=[.03, .07], rampa=GOTA), polvo(tS, (0, .04, ZP - .1), 14, .4, (.8, 2.0), alfa=.26)]
    d.H += [halo(tex='suave', tam=1.9, color=[.10, .75, 1.7, .40], ventana=[c0, tE], curva_t=[[c0, 0], [c1, .85], [tS, 1.0], [tE, 1.25]], pulso=.06, **p), halo(tex='anillo', tam=.86, color=[.30, 1.3, 2.0, .55], ventana=[c0, tE], curva_t=[[c0, 0], [c1, .9], [tS, 1.0], [tE, 1.4]], pulso=.08, **p), halo(tex='suave', tam=.55, color=[1.6, 2.4, 2.8, .50], ventana=[c0, tE], curva_t=[[c0, 0], [c1, .9], [tE, 1.35]], pulso=.10, **p), halo(tex='destello', tam=1.8, color=[1.0, 2.0, 2.6, .55], ventana=[c1 - .15, tE], curva_t=[[c1 - .15, 0], [c1, .6], [tS, 1.15], [tE, 1.2]], pulso=.16, **p)]
    d.L += [luz(color=[.28, .78, 1.0], energia=3.4, alcance=3.4, ventana=[c0, tE + .1], curva_t=[[c0, 0], [c1, 1], [tS, 1.35], [tE, 1.3], [tE + .1, 0]], parpadeo=.08, **p)]
    d.E += [emisor(nombre='suelta_gotas', nodo='Mundo', pos=list(P1), tex='gotita', add=False, ventana=[tS, tS + .05], una_vez=True, cantidad=90, vida=.7, forma='superficie', radio=.30, vel_radial=[1.2, 3.4], vel=[0, .8], grav=[0, -7, 0], alinear=True, estira=.6, est_max=4, tam=[.04, .08], rampa=GOTA), aro(tS, P1, 2.1, .45, ARO_A)]
    e = dict(nodo='Mundo', pos=list(PE), ventana=[tE, tE + .05], una_vez=True)          # la perla revienta: columna, corona de gotas, olas y neblina
    d.E += [emisor(nombre='revienta_gotas', tex='gotita', add=False, cantidad=460, vida=1.25, forma='esfera', radio=.35, dir=[0, 1, .15], abre=84, vel=[2.0, 8.2], amort=.7, grav=[0, -9.5, 0], alinear=True, estira=.16, est_max=2.4, tam=[.03, .095], rampa=GOTA, **e), emisor(nombre='revienta_agua', tex='salpica', add=False, cantidad=120, vida=.85, forma='esfera', radio=.35, dir=[0, 1, .1], abre=74, vel=[1.6, 6.2], amort=1.6, grav=[0, -7, 0], tam=[.34, .86], curva=[[0, .45], [.3, .95], [1, 1.35]], rampa=[[0, [.05, .32, .92, 0]], [.08, [.06, .38, 1.0, .92]], [.6, [.10, .48, 1.0, .72]], [1, [.25, .70, 1.0, 0]]], giro=[-3, 3], **e),
            emisor(nombre='revienta_espuma', tex='salpica', add=False, cantidad=70, vida=.75, forma='esfera', radio=.30, dir=[0, 1, .1], abre=95, vel=[1.4, 5.4], amort=2.0, grav=[0, -5, 0], tam=[.20, .52], curva=CRECE, rampa=ESPUMA, giro=[-4, 4], **e), emisor(nombre='revienta_luz', tex='trazo', cantidad=80, vida=.42, forma='esfera', radio=.3, abre=180, vel=[3.0, 9.0], amort=2.4, alinear=True, estira=.10, est_max=7, tam=[.10, .22], rampa=[[0, [1.2, 2.4, 3.0, .9]], [1, [.2, .8, 1.8, 0]]], **e),
            emisor(nombre='columna', nodo='Mundo', pos=[PE[0], .10, PE[2]], tex='salpica', add=False, ventana=[tE + .02, tE + .22], cantidad=170, vida=.72, forma='disco', radio=.42, vel=[4.0, 8.5], abre=9, amort=.6, grav=[0, -10, 0], tam=[.34, .78], curva=[[0, .5], [.4, 1], [1, 1.3]], rampa=AGUA, giro=[-3, 3]), emisor(nombre='corona', nodo='Mundo', pos=[PE[0], .06, PE[2]], tex='gotita', add=False, ventana=[tE, tE + .05], una_vez=True, cantidad=170, vida=.80, forma='anillo', anillo=[.55, .03], vel=[2.6, 5.6], abre=9, vel_radial=[1.2, 3.2], grav=[0, -10, 0], alinear=True, estira=.18, est_max=2.4, tam=[.04, .11], rampa=GOTA), emisor(nombre='niebla', tex='humo', add=False, cantidad=22, vida=1.3, forma='esfera', radio=.5, abre=180, vel=[.5, 2.2], amort=2.2, tam=[.8, 1.7], curva=CRECE, rampa=NIEBLA, giro=[-1, 1], suave=.3, **e),
            emisor(nombre='burbujas', tex='burbuja', add=False, cantidad=60, vida=1.9, forma='esfera', radio=.7, abre=180, vel=[.4, 2.2], amort=2.4, grav=[0, .55, 0], turb=.25, tam=[.07, .24], curva=[[0, .3], [.12, 1], [.96, 1.05], [1, 1.4]], rampa=BURB, **e), emisor(nombre='lluvia', nodo='Mundo', pos=[0, 2.9, PE[2] + .3], tex='gotita', add=False, ventana=[tE + .40, tE + 1.4], cantidad=170, vida=.70, forma='caja', caja=[1.7, .5, 1.6], dir=[0, -1, 0], abre=6, vel=[1.5, 3.5], grav=[0, -8, 0], alinear=True, estira=.25, est_max=3.4, tam=[.025, .055], rampa=GOTA), emisor(nombre='charco', nodo='Mundo', pos=[PE[0], .02, PE[2]], tex='charco', add=False, plano=True, ventana=[tE + .05, tE + .10], una_vez=True, cantidad=1, vida=2.4, radio=0, vel=[0, 0], tam=[3.4, 3.4], curva=[[0, .2], [.12, .9], [1, 1]], rampa=[[0, [.10, .42, .85, 0]], [.05, [.12, .46, .90, .55]], [.7, [.14, .50, .92, .45]], [1, [.2, .6, 1, 0]]]),
            aro(tE, PE, 3.0, .60, ARO_A), aro(tE + .08, PE, 4.4, .80, ARO_A), aro(tE + .02, PE, 3.4, .45, [[0, [.4, 1.6, 2.4, .8]], [1, [.1, .6, 1.4, 0]]])]
    d.suma(choque(tE, PE, (0, .7, .5), 40, 1.35, [[0, [1.8, 3.0, 3.6, 1]], [.5, [.6, 1.8, 3.0, .95]], [1, [.1, .5, 1.4, 0]]], (1.0, 2.2, 3.0), (.36, .82, 1.0)))
    for th, x, z, v, n in ((tE, x1, z1, v1, 'A'), (tE + .04, x2, z2, v2, 'B')):
        d.nodos['Volando' + n] = lambda t, th=th, x=x, z=z, v=v: lugar_(centro(t, th, x, z, v)); tc, c = cae(th, x, z, v); d.E += [emisor(nombre='chorrea', nodo='Volando' + n, tex='gotita', add=False, ventana=[th, th + 1.5], cantidad=80, vida=.7, radio=.30, abre=180, vel=[.3, 1.2], grav=[0, -7, 0], alinear=True, estira=.4, est_max=3, tam=[.03, .07], rampa=GOTA), emisor(nombre='cae_agua', nodo='Mundo', pos=[c[0], .05, c[2]], tex='gotita', add=False, ventana=[tc, tc + .05], una_vez=True, cantidad=70, vida=.6, forma='anillo', anillo=[.35, .02], vel=[1.0, 2.6], abre=40, vel_radial=[.6, 1.8], grav=[0, -8, 0], alinear=True, estira=.4, est_max=3, tam=[.03, .07], rampa=GOTA), aro(tc, c, 1.5, .6, ARO_A)]
    def extra(t, sim):
        P, L, S, M = nada(), [], [], {}; memo['sim'] = sim
        if c0 < t < tE:
            c = nodo_perla(t)[:3, 3]; r = r_(t); vuela_ = t >= tS; tit = 1 + .06*math.sin(t*41); M['FxPerla'] = M4(RY(6*t) @ RX(4*t)*(.78*r*tit), c); M['FxRemolino'] = M4(RZ(.25) @ RY(-17*t)*(1.06*r), c)
            for h in range(4):                                                      # brazos de agua enroscados alrededor
                for j in range(26): s_ = j/26; a = h*TAU/4 + 5.2*s_ - 15*t; f = math.sin(math.pi*min(1, s_ + .12)); el = (s_ - .5)*2.5; q = V3(math.cos(a)*math.cos(el), math.sin(el), math.sin(a)*math.cos(el))*.275*r; pon(P, c + q, .10*r*f + .02, [.35, 1.3, 2.0, .34*f], su=.02)
            if vuela_:                                                              # la cola: un tirabuzón que se abre hacia atrás
                for h in range(3):
                    for j in range(44): s_ = j/44; back = 1.75*s_*min(1, (t - tS)/.12); a = h*TAU/3 + 8.2*s_ - 24*t; R_ = (.24 + .22*s_)*r; pon(P, c - Z1*back + V3(math.cos(a)*R_, math.sin(a)*R_, 0), (.17*(1 - s_) + .04)*r, [.30, 1.2, 2.0, .36*(1 - s_)], su=.03)
                S.append(losa((c[0], 0, c[2]), 1.0*r, [.15, .8, 1.5, .55], y=.025))
        for k in range(5):
            zk = P1[2] + .52*k; q = t - tS - (zk - P1[2])/VP
            if 0 <= q < .40 and zk < PE[2]: a = q/.40; S.append(plano((0, .84, zk), .28 + .75*(1 - (1 - a)**2), Z1, [.45, 1.4, 2.1, .50*(1 - a)**1.4], 'onda'))
        return listo(P), L, S, M
    reloj = [(0, 0), (1.26, 1.26), (1.38, tS), (2.02, tE), (2.10, tE + .012), (2.30, tE + .14), (3.60, tE + 1.42)]
    return dict(nombre='Perla de marea', hace='El agua gira hasta hacerse perla; la empuja y revienta', dur=3.20, reloj=reloj, z=ZP, tramos=[(0, 'Idle_loop', .2), (t0, 'Perla_de_marea', 0), (t0 + T_PERLA, 'Idle_loop', 0)], gatos=gatos, extra=extra, defs=d.dic(),
                oscuro=lambda t: suave((t - c0)/.35)*(1 - suave((t - tE - .02)/.22)), tiembla=[(1.38, .022), (2.03, .070)], flash=[(1.38, .14), (2.03, .28)],
                cam=[C(0, -22, 5, 4.1, 0, .76, ZP + .08), C(.8, -38, 3, 3.3, -.10, .66, ZP + .06), C(1.26, -44, 2, 3.15, -.12, .66, ZP + .08), C(1.28, -72, 5, 6.8, 0, .92, ZP + 1.0, 'p'), C(2.02, -62, 5, 6.8, 0, .95, .75, 'l'), C(2.30, -58, 6, 8.2, 0, 1.15, 1.3, 'd'), C(3.60, -44, 9, 9.0, 0, 1.15, 1.2)])

# ------------------------------------------------------------------------------ 3 · el uppercut de fuego
ZF = -.55
def t_fuego():
    t0 = .20; r0, r1, tP, tH = t0 + .24, t0 + .50, t0 + FUEGO_GOLPE, t0 + FUEGO_GOLPE + .035; G = 'GuanteI'; g = dict(nodo=G, pos=PUNO, sin_escala=True); zr = ZF + 1.02; v = V3(.9, 7.9, 3.0); alto = t0 + 1.26; apaga = t0 + 1.42; tL = t0 + FUEGO_CAE; memo = {}
    def maine(t): return parado(MAINE, 0, zr + .10 - .16*LA.campana(t, t0 + .42, .12), math.pi, 'ataque1' if t < t0 + .30 else 'ataque2' if t < t0 + .56 else 'quieto')
    def gatos(t, sim): return [rival(MAINE, t, tH, 0, zr + .10, v, maine, 2, tinte=np.array([2.0, 1.2, .8]))]
    def raiz(t): return V3(0, float(ks(t - t0, (0, 0), (.74, 0), (1.26, FUEGO_ALTO, 'd'), (1.36, FUEGO_ALTO), (FUEGO_CAE, 0, 'a'), (3, 0))), ZF)
    def espira(k):
        def f(t): u = lin((t - tP)/.52); a = TAU*(2.35*(1 - (1 - u)**1.7)) + math.pi*k; r = .74 - .26*u; return lugar_(raiz(t) + V3(math.sin(a)*r, .12 + .40*u, math.cos(a)*r))
        return f
    d = Defs(Espira0=espira(0), Espira1=espira(1), Centro=lambda t: lugar_(raiz(t)), Rival=lambda t: lugar_(centro(t, tH, 0, zr + .10, v))); sube = [tP - .01, alto - .12]
    d.E += [emisor(nombre='raspa', tex='trazo', ventana=[r0, r1 + .02], cantidad=330, vida=.46, radio=.05, dir=[-.30, .55, .85], abre=36, vel=[2.4, 7.5], grav=[0, -9, 0], amort=.8, alinear=True, estira=.55, est_max=8, tam=[.035, .075], rampa=[[0, [4.0, 3.0, 1.6, 1]], [.5, [3.6, 1.6, .3, .95]], [1, [2.0, .4, .1, 0]]], **dict(g, pos=[0, .30, 0])), emisor(nombre='raspa_humo', tex='humo', add=False, ventana=[r0, r1 + .1], cantidad=40, vida=.7, radio=.08, vel=[.3, .9], abre=40, tam=[.16, .36], curva=CRECE, rampa=polvo_n(.34), giro=[-1, 1], suave=.15, **dict(g, pos=[0, .28, 0])),
            emisor(nombre='prende', tex='fogata', ventana=[r1 - .10, tP + .06], cantidad=130, vida=.42, radio=.19, vel=[.5, 1.5], abre=24, grav=[0, 1.6, 0], turb=.2, tam=[.26, .58], curva=LLAMA, rampa=FUEGO, giro=[-2, 2], **g), emisor(nombre='puno', tex='fogata', ventana=[tP - .02, apaga], cantidad=230, vida=.42, radio=.15, vel=[.5, 1.6], abre=35, grav=[0, 1.6, 0], turb=.2, tam=[.34, .78], curva=LLAMA, rampa=FUEGO, giro=[-3, 3], **g), emisor(nombre='puno_brasas', tex='chispa', ventana=[r1, apaga], cantidad=110, vida=.75, radio=.2, abre=120, vel=[.8, 3.2], grav=[0, -4, 0], alinear=True, estira=.10, est_max=4, tam=[.04, .10], rampa=CENIZA, **g),
            emisor(nombre='apaga_humo', tex='humo', add=False, ventana=[apaga - .1, t0 + 2.55], cantidad=34, vida=.9, radio=.12, vel=[.4, 1.0], abre=25, turb=.15, tam=[.18, .40], curva=CRECE, rampa=[[0, [.20, .19, .24, 0]], [.2, [.20, .19, .24, .46]], [1, [.3, .3, .36, 0]]], giro=[-1, 1], **g)]
    for k in (0, 1): d.E += [emisor(nombre=f'espira{k}', nodo=f'Espira{k}', tex='fogata', ventana=sube, cantidad=250, vida=.60, radio=.09, vel=[.1, .8], abre=40, grav=[0, .5, 0], tam=[.36, .78], curva=LLAMA, rampa=FUEGO, giro=[-2.5, 2.5]), emisor(nombre=f'espira_luz{k}', nodo=f'Espira{k}', tex='suave', ventana=sube, cantidad=220, vida=.32, radio=.03, vel=[0, .2], tam=[.20, .34], curva=[[0, 1], [1, .15]], rampa=[[0, [3.0, 1.8, .7, .34]], [.5, [2.9, .9, .15, .20]], [1, [1.5, .2, .04, 0]]]), emisor(nombre=f'espira_ch{k}', nodo=f'Espira{k}', tex='chispa', ventana=sube, cantidad=90, vida=.8, radio=.1, abre=100, vel=[1.0, 3.6], vel_radial=[.5, 2], grav=[0, -5, 0], alinear=True, estira=.10, est_max=5, tam=[.05, .11], rampa=CENIZA)]
    d.E += [emisor(nombre='columna', nodo='Mundo', pos=[0, .05, ZF], tex='fogata', ventana=[tP, tP + .50], cantidad=150, vida=.60, forma='anillo', anillo=[.50, .04], vel=[2.0, 5.0], abre=8, vel_radial=[-.2, .5], vel_tangente=[1.5, 3], tam=[.50, 1.05], curva=LLAMA, rampa=FUEGO, giro=[-2, 2], suave=.15), emisor(nombre='corona', nodo='Mundo', pos=[0, .06, ZF], tex='fogata', ventana=[tP, tP + .05], una_vez=True, cantidad=110, vida=.60, forma='anillo', anillo=[.40, .03], vel=[.8, 2.4], abre=20, vel_radial=[2.2, 5.2], amort=2.6, tam=[.45, 1.0], curva=LLAMA, rampa=FUEGO, giro=[-2, 2], suave=.15),
            emisor(nombre='brasas_piso', nodo='Mundo', pos=[0, .05, ZF], tex='fogata', ventana=[tP + .1, tL - .30], cantidad=60, vida=.50, forma='anillo', anillo=[.95, .03], vel=[.4, 1.2], abre=14, tam=[.20, .46], curva=LLAMA, rampa=FUEGO, giro=[-1.5, 1.5], suave=.1), emisor(nombre='humo_col', nodo='Mundo', pos=[0, .5, ZF], tex='humo', add=False, ventana=[tP + .25, tP + .85], cantidad=46, vida=1.1, forma='anillo', anillo=[.5, .5], vel=[1.4, 3.2], abre=14, tam=[.6, 1.2], curva=CRECE, rampa=HUMO, giro=[-1, 1], suave=.3),
            emisor(nombre='cenizas', nodo='Mundo', pos=[0, 2.2, ZF], tex='chispa', ventana=[tP + .3, t0 + 2.2], cantidad=120, vida=1.6, forma='caja', caja=[1.1, 1.4, 1.1], abre=180, vel=[.1, .6], grav=[0, -.9, 0], turb=.45, tam=[.035, .085], rampa=CENIZA), emisor(nombre='rival_fuego', nodo='Rival', tex='fogata', ventana=[tH, tH + 1.0], cantidad=130, vida=.50, radio=.28, vel=[.2, .8], abre=40, tam=[.28, .62], curva=LLAMA, rampa=FUEGO, giro=[-2, 2]), emisor(nombre='rival_humo', nodo='Rival', tex='humo', add=False, ventana=[tH + .2, tH + 1.9], cantidad=46, vida=.9, radio=.2, vel=[.3, .8], tam=[.30, .65], curva=CRECE, rampa=HUMO, giro=[-1, 1], suave=.2),
            polvo(tP, (0, .05, ZF), 26, .5, (1.4, 3.6), (.40, .95), .46, .9), aro(tP, (0, 0, ZF), 2.7, .42, [[0, [3.0, 1.5, .5, .9]], [1, [2.2, .5, .08, 0]]]), aro(tP + .08, (0, 0, ZF), 3.6, .55, [[0, [2.8, 1.0, .25, .6]], [1, [1.8, .3, .05, 0]]]), polvo(tL, (0, .05, ZF + .05), 20, .35, (1.0, 2.6), (.35, .8), .46)]
    g_ = choque(tH, (0, 1.10, zr - .15), (0, 1, .25), 70, 1.35, [[0, [4.0, 2.6, 1.2, 1]], [.45, [3.6, 1.0, .2, .95]], [1, [1.4, .1, .03, 0]]], (3.2, 1.7, .6), (1, .52, .20), q=.45); g_[0].pop(); d.suma(g_); tc, c = cae(tH, 0, zr + .10, v); d.E.append(polvo(tc, (c[0], .05, c[2]), 22, .4, (1.0, 2.8), (.4, .9), .46))
    en = [[r1 - .1, 0], [tP - .05, .55], [tP + .05, 1.15], [alto, 1.1], [apaga, 0]]; d.H += [halo(tex='suave', tam=1.5, color=[3.0, 1.0, .18, .40], ventana=[r1 - .1, apaga], curva_t=en, pulso=.12, **g), halo(tex='suave', tam=.80, color=[3.2, 2.2, 1.0, .36], ventana=[r1 - .1, apaga], curva_t=en, pulso=.14, **g), halo(tex='destello', tam=2.6, color=[3.2, 1.8, .7, .42], ventana=[tP, apaga], curva_t=[[tP, .4], [tP + .06, .8], [alto - .1, .6], [alto + .02, 1.35], [apaga, 0]], pulso=.12, **g)]
    d.L += [luz(color=[1, .50, .18], energia=4.0, alcance=4.2, ventana=[r0, apaga], curva_t=[[r0, .15], [r1, .30], [tP - .05, .6], [tP + .05, 1.2], [alto, 1.1], [apaga, 0]], parpadeo=.14, **g), luz(nodo='Mundo', pos=[0, .7, ZF + .2], color=[1, .46, .16], energia=4.2, alcance=5.0, ventana=[tP, tP + 1.2], curva_t=[[tP, .5], [tP + .06, 1], [tP + .5, .7], [tP + 1.2, 0]], parpadeo=.12)]
    def extra(t, sim):
        P, L, S, M = nada(), [], [], {}; cinta(P, sim, G, t, tP - .06, alto, .20, .50, (3.0, .9, .15), .26, caliente=(3.2, 2.2, 1.0)); q = t - r0
        for j in range(26):                                                         # la raya que deja al raspar la lona: al rojo y después negra
            tj = r0 + (r1 - r0)*j/25
            if t < tj: continue
            if j not in memo: Mg = sim.nodo(tj, G); memo[j] = (Mg[:3, :3] @ V3(0, .30, 0) + Mg[:3, 3])
            b = memo[j]; e = t - tj; hot = math.exp(-e/.30); ap = 1 - suave((e - 1.9)/.5); S.append(losa(b, .13, [.03, .025, .03, .42*ap], add=False, y=.012)); S.append(losa(b, .16 + .05*hot, [3.6*hot + .3, 1.2*hot + .03, .3*hot, .42*max(hot, .12*(1 - suave((e - .8)/.6)))], y=.016))
        k = t - tP
        if 0 <= k < 1.6: S.append(losa((0, 0, ZF), 1.25, [2.8, .75, .12, .60*(1 - suave((k - .3)/1.2))], y=.014)); S.append(losa((0, 0, ZF), 1.0, [.03, .02, .03, .34*suave(k/.2)*(1 - suave((k - 1.1)/.5))], add=False, y=.010))
        return listo(P), L, S, M
    reloj = [(0, 0), (.86, .86), (1.00, tH), (1.10, tH + .010), (1.42, tH + .22), (1.62, alto), (2.02, alto + .10), (2.26, alto + .34), (3.60, alto + 1.58)]
    return dict(nombre='Uppercut de fuego', hace='Raspa el guante, se le prende y sube girando entre llamas', dur=3.55, reloj=reloj, z=ZF, tramos=[(0, 'Idle_loop', 1.1), (t0, 'Uppercut_de_fuego', 0), (t0 + T_FUEGO, 'Idle_loop', 0)], gatos=gatos, extra=extra, defs=d.dic(),
                oscuro=lambda t: suave((t - r0 + .05)/.25)*(1 - suave((t - tL + .3)/.35)), tiembla=[(1.01, .075), (2.48, .034)], flash=[(1.01, .05)],
                cam=[C(0, -70, 5, 5.0, 0, .92, ZF + .55), C(.42, -84, 3, 4.5, -.05, .84, ZF + .42), C(.86, -80, 2, 4.2, -.05, .82, ZF + .40), C(1.00, -72, 0, 4.7, 0, 1.05, ZF + .5), C(1.10, -68, -1, 5.2, 0, 1.22, ZF + .5), C(1.62, -50, -5, 8.0, 0, 2.62, ZF + .75, 'd'), C(2.02, -36, -5, 7.0, 0, 2.86, ZF + .35), C(2.20, -34, -3, 6.8, 0, 2.30, ZF + .3), C(2.47, -32, 3, 5.6, 0, 1.00, ZF + .2, 'l'), C(3.55, -22, 5, 4.2, 0, .82, ZF + .1, 'd')])

TOMAS = [t_arpon, t_perla, t_fuego]

# ------------------------------------------------------------------------------ la noche del puerto
def noche(g, o):
    """El ring de noche con un foco encima. o: cuánto se apaga todo mientras carga (0 a 1)."""
    k = 1 - .66*o; q = 1 - .50*o
    return dict(clave=(dire(g + 36, 54), hx('fff0dc')*1.50*k), relleno=(dire(g - 58, 18), hx('7f9bff')*.36*k), contraluz=(dire(g + 186, 30), hx('9ad6ff')*1.00*(1 - .35*o)), amb=(hx('8fa3e0')*.46*k, hx('5a62a8')*.30*k), borde=hx('bfe0ff')*.30,
                cielo=(hx('33407a')*.55*q, hx('222b60')*.46*q, hx('151a44')*.42*q, hx('080b22')*.42*q), lejos=hx('2c386c')*.46*q, sol=(dire(g + 180, -60), np.zeros(3)), nubes=0.0, estrellas=1.0, piso=dict(piedra=hx('4a68b0')*.50*k, junta=hx('5c7ccc')*.52*k, oro=hx('4a68b0'), emblema=0.0, reflejo=.06, niebla=18.0, baldosa=.62))
_r = np.random.default_rng(5); FLASH = [(a, r, y, f, k) for a, r, y, f, k in zip(_r.uniform(0, TAU, 90), _r.uniform(9, 16, 90), _r.uniform(.6, 3.0, 90), _r.uniform(.12, .5, 90), _r.uniform(0, 9, 90))]
def ambiente(P, tf, o):
    """Guirnaldas de ampolletas alrededor del ring y los flashes del público."""
    for i in range(6):
        a0, a1 = TAU*i/6 + .3, TAU*(i + 1)/6 + .3; p, q = V3(math.sin(a0)*6.6, 3.3, math.cos(a0)*6.6), V3(math.sin(a1)*6.6, 3.3, math.cos(a1)*6.6)
        for j in range(12): u = j/12; c = p*(1 - u) + q*u - Y1*.85*math.sin(math.pi*u); col = ((2.6, 1.7, .8), (2.4, .7, .5), (.8, 1.5, 2.4))[j % 3]; w = (.8 + .2*math.sin(tf*2.1 + i*3 + j))*(1 - .55*o); pon(P, c, .11, [*col, .85*w], su=.02); pon(P, c, .55, [*col, .10*w], su=.05)
    for a, r, y, f, k in FLASH:
        u = (tf*f*2.2 + k) % 3.1
        if u < .07: pon(P, (math.sin(a)*r, y, math.cos(a)*r), .55, [2.2, 2.4, 2.8, .8*(1 - u/.07)*(1 - .5*o)], 'destello', su=.02)

def rotulo(nombre, hace):
    """El nombre del ataque en grande, arriba a la izquierda, con el nivel y qué hace."""
    f0, f1, f2 = letra(20, 800), letra(46, 900), letra(21, 600); d = ImageDraw.Draw(Image.new('L', (4, 4))); w = int(max(d.textlength(nombre.upper(), font=f1), d.textlength(hace, font=f2), 330)) + 54; h = 126; k = 3; R = Image.new('RGBA', (w, h), (12, 15, 36, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), 18*k, fill=132); R.putalpha(ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(R)
    d.rounded_rectangle((13, 18, 19, h - 18), 3, fill=(*ORO, 255)); d.text((33, 11), NV, font=f0, fill=(*ORO, 255)); d.text((33 + d.textlength(NV, font=f0) + 12, 11), 'CANGREJO BOXEADOR', font=f0, fill=(214, 220, 246, 255)); d.text((31, 31), nombre.upper(), font=f1, fill=(255, 255, 255, 255)); d.text((33, 89), hace, font=f2, fill=(230, 234, 252, 255)); return np.array(R)
class Sim(LV.Sim):
    def base(s, t, n): k = t*s.fps*2; a = math.floor(k + 1e-6); f = k - a; i = s.idx[n]; A = s.mundo(a/(s.fps*2))[i]; return A if f < 1e-3 else A*(1 - f) + s.mundo((a + 1)/(s.fps*2))[i]*f
    def _borde(s, e, t):          # con cámara lenta el reloj no cae justo en los cuadros: lo que estalla una vez nace cuando se abre su ventana
        v = e.get('ventana'); return (v[0] if 0 <= t - v[0] <= e['vida'] else None) if e['una_vez'] and v else super()._borde(e, t)
ANCHO = np.diag([1.5, 1.0, 1.5, 1.0])          # el ring, más grande que en el otro video: los ataques son de lejos
class Rodaje:
    def __init__(s, i):
        os.makedirs(OUT, exist_ok=True); os.makedirs(CV.OUT, exist_ok=True); s.i, s.e, s.a = i, TOMAS[i](), Escena(GLB); s.st = Estudio(W, H, ss=2, R=2048); s.st.sin_sombra = .5; s.g = {}
        if not os.path.exists(RING): hacer_ring(RING)
        s.ring = Escena(RING); s.ix = {n['name']: k for k, n in enumerate(s.a.nodos)}; s.toma = LV.Toma(s.a, dict(tramos=s.e['tramos'], lugar=lambda t: (0, 0, s.e['z']))); s.sim = Sim(s.toma, s.e['defs'], fps=FPS); s.sim.fijar('toma'); s.R = rotulo(s.e['nombre'], s.e['hace'])
    def cuadro(s, tf, letras=True):
        e = s.e; r = e['reloj']; e = dict(e, cam=[C(0, *map(float, os.environ['CAM'].split(':')))]) if os.environ.get('CAM') else e; t = float(np.interp(tf, [q[0] for q in r], [q[1] for q in r])); o = float(e['oscuro'](t)); v = ks(tf, *e['cam']); s.sim.ojo = camara(giro=math.radians(v[0]), altura=math.radians(v[1]), distancia=v[2], foco=(v[3], v[4], v[5]))[0]; m = s.toma.pose(None, t); P, L, S, mov = e['extra'](t, s.sim)
        for n in ('FxPerla', 'FxRemolino', 'FxArpon'): m[s.ix[n]] = mov.get(n, M4(np.eye(3)*1e-4, (0, -5, 0)))
        T = [s.st.sobre_piso(s.st.triangulos(s.a, m, **LUZ_JUEGO))]; dx = dy = 0.0
        for a, am in e['tiembla']:
            if tf >= a: u = tf - a; dy += am*math.exp(-8*u)*math.sin(u*70 + 1.3); dx += am*.7*math.exp(-8*u)*math.sin(u*57)
        g = v[0]; c = dict(giro=math.radians(g), altura=math.radians(v[1]), distancia=v[2], foco=(v[3] + dx, v[4] + dy, v[5])); dr = V3(math.sin(math.radians(g)), 0, math.cos(math.radians(g)))
        T.append(s.st.triangulos(s.ring, {k: ANCHO @ x for k, x in s.ring.pose(None, 0).items()}, ocultar=[f'Lado{i}' for i, q in enumerate((V3(1, 0, 0), -Z1, V3(-1, 0, 0), Z1)) if np.dot(q, dr) > .30], **LUZ_JUEGO))
        for raza, pose, Mg, tin in e['gatos'](t, s.sim):
            k = (raza, pose)
            if k not in s.g: s.g[k] = Escena(f'{GENTE}/{raza}/{pose}.glb')
            T.append(s.st.sobre_piso(s.st.triangulos(s.g[k], {i: Mg @ x for i, x in s.g[k].pose(None, 0).items()}, tinte=tin, **VIEJO)))
        A = nada(); ambiente(A, tf, o); Pt, pl = s.sim.particulas(t); Pt = LV.con_mirada(LV.con_mirada(Pt, P), listo(A)); U = s.st.dibujar(T, camara(**c), fov=26, amb=noche(g, o), luces=[*s.sim.luces(t), *L], particulas=Pt, planos=[*S, *pl], centro=(c['foco'][0], 1.0, c['foco'][2]), radio=2.8 if v[2] < 5 else 4.2, vineta=.34 + .16*o, emblema=0)
        for a, f in e['flash']:
            if 0 <= tf - a < .12: U = cv2.convertScaleAbs(U, alpha=1 + 3.2*f*(1 - (tf - a)/.12), beta=18*f)
        if letras:
            pg = CV.Rodaje._pega; pg(U, s.R, 26, 24, suave((tf - .02)/.16)*(1 - suave((tf - e['dur'] + .16)/.14)) if s.i or tf > .2 else 1.0)
        return U
def cuadros(i): return int(round(TOMAS[i]()['dur']*FPS))
def rodar(i):
    r = Rodaje(i); fin, tmp = f'{OUT}/toma_{i}.mp4', f'{OUT}/toma_{i}.tmp.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(cuadros(i)): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, fin); print('toma', i, r.e['nombre'], cuadros(i), 'cuadros', flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'prueba':
        r = Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; c = min(int(os.environ.get('COL', 2)), len(ims)); o = Image.new('RGB', (W*c, H*math.ceil(len(ims)/c)))
        for k, q in enumerate(ims): o.paste(q, ((k % c)*W, (k//c)*H))
        q = float(os.environ.get('ACHICA', 1)); o = o.resize((int(o.width*q), int(o.height*q)), Image.LANCZOS) if q != 1 else o; o.save(a[3] if len(a) > 3 else f'{OUT}/prueba_{a[1]}.jpg', quality=90)
    elif a[0] == 'tira':          # la toma entera, un cuadro cada tanto
        r = Rodaje(int(a[1])); n = int(a[3]) if len(a) > 3 else 40; w, h = 384, 216; c = 6; T_ = np.linspace(0, r.e['dur'] - 1/FPS, n); o = Image.new('RGB', (w*c, h*math.ceil(n/c)))
        for k, t in enumerate(T_): q = Image.fromarray(r.cuadro(float(t), False)).resize((w, h), Image.LANCZOS); ImageDraw.Draw(q).text((6, 4), f'{t:.2f}', font=letra(16, 700), fill=(255, 230, 120)); o.paste(q, ((k % c)*w, (k//c)*h))
        o.save(a[2], quality=86)
    elif a[0] == 'rodar': [rodar(int(i)) for i in (a[1:] or range(len(TOMAS)))]
    elif a[0] == 'lamina':
        Q = [(0, (1.24, 1.34, 1.95, 2.82), ('carga el gancho', 'lo suelta', 'vuela como lanza', 'atraviesa la fila')), (1, (.95, 1.24, 1.80, 2.46), ('junta el agua', 'se hace perla', 'la empuja', 'revienta')), (2, (.64, .84, 1.14, 1.80), ('raspa el guante', 'se le prende', 'pega y sube', 'girando entre llamas'))]; w, h = 580, 348
        L = Lamina(2400, 1248, NV, 'CANGREJO BOXEADOR', 'ataques especiales')
        for f, (i, T_, tx) in enumerate(Q):
            r = Rodaje(i)
            for c, (t, n) in enumerate(zip(T_, tx)): im = Image.fromarray(r.cuadro(t, False)); q = 720*w/h; x = (1280 - q)/2; L.panel(20 + c*(w + 13), 140 + f*(h + 22), w, h, im.crop((int(x), 0, int(x + q), 720)), n, tam=27)
        L.guardar(a[1] if len(a) > 1 else os.path.join(CV.RAIZ, 'referencias/monstruos/cangrejo_boxeador_especiales.jpg'))
    elif a[0] == 'junta': import cangrejo_especiales_sonido as S; S.junta(a[1])

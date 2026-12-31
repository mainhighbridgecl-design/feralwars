"""La ulti de los dos: el dragón de fuego del Tigre y el dragón de rayo de la Pantera.

Sale de las palmas (Pantera) o del puño (Tigre), barre el camino en espiral a ras de los que estén, sube, ruge arriba y cae de cabeza donde quedaste. El golpe es doble: la franja y el círculo.

    U = Ulti('fuego', h, W, P0)        h: el segundo en que lo suelta; W: dónde está el mob; P0: de dónde sale, medido desde él
    U.cosas(t, ojo)                    el dragón de ese segundo, listo para la luz de rayos
    U.defs(armas)                      llamas, chispas, humo, relámpagos y luces de toda la ulti, para muay_thai_fx.Sim
Los segundos se cuentan desde que sale: SUBE, ARRIBA y CAE. Los usa también el juego (muay_thai.gd).
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from scipy.interpolate import PchipInterpolator
import muay_thai_dragon as DR, muay_thai_fx as F
from muay_thai_fx import aro, mancha, V, TAU, Y, lim, suave, uni, ks, emisor, luz, halo, FUEGO, BRAVO, LLAMA, CENIZA, HUMO, CRECE, CHISPA_F, LUZ_F, AZUL, CIAN, VIOLETA, BLANCO, CLARO_R, CHISPA_R, MOTA_R, PLASMA, HUMO_R
K = 1.24; Z_CAE = 6.7; SUBE, ARRIBA, CAE = .85, 1.78, 2.20          # tamaño, dónde cae y cuándo pasa cada cosa
CAMINO = [(0, 0, 0), (.10, .12, 1.0), (.98, .42, 2.5), (-.10, 1.02, 3.9), (-1.02, .10, 5.3), (.05, -.12, 6.7), (1.00, .62, 8.1), (.10, 1.75, 9.6), (-1.05, 3.3, 10.7), (-1.5, 5.2, 10.4), (-.85, 6.6, 8.9), (.45, 6.8, 7.4), (1.0, 5.7, 6.2), (.45, 3.4, 5.65), (0, .7, 5.45), (0, -2, 5.45), (0, -6, 5.45), (0, -24, 5.45)]          # desde donde sale
def _catmull(P, n=40):
    P = np.asarray(P, float); P = np.vstack([2*P[0] - P[1], P, 2*P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t**2 + (3*b - a - 3*c + d)*t**3))
    return np.vstack(o + [P[-2:-1]])
_D = {}
def modelo(fino=1.0):
    if fino not in _D: _D[fino] = DR.Dragon(fino=fino)
    return _D[fino]
def quema(R, pts, w, col, luz_, halo_=1.0, al=13): R.linea(pts, w, col, luz_, 1.0, halo_, al)

class Ulti:
    def __init__(s, cual, h, W=None, P0=(0, 1.30, 1.25), k=K, zc=Z_CAE, fino=1.0):
        s.cual, s.h, s.k = cual, h, k; s.W = np.eye(4) if W is None else np.asarray(W, float); s.P0 = np.asarray(P0, float); s.b = h + CAE; s.D = modelo(fino); fu = cual == 'fuego'
        C = np.array(CAMINO, float); q = np.clip((C[:, 2] - 0)/5.45, 0, None); dz = zc - s.P0[2] - 5.45; C[:, 2] += dz*np.clip(C[:, 2]/5.45, 0, 1); C[:, 0] -= s.P0[0]*np.clip(np.arange(len(C))/4, 0, 1); C[:, 0] *= (1 if fu else -1) if True else 1
        P = _catmull(C + s.P0); P[:, 1] = np.maximum(P[:, 1], np.where(np.arange(len(P)) < 7*40, .92, -99)); u = np.concatenate([[0], np.cumsum(np.linalg.norm(P[1:] - P[:-1], axis=1))]); s._P, s._u = P, u; piso = np.nonzero((P[:, 1] < .15) & (np.arange(len(P)) > 11*40))[0][0]; s.U = float(u[piso]); s.Uz = lambda i: float(u[i*40])
        s.M = DR.marcos(s.en, -DR.LARGO*k*1.25 - 2*k, float(u[-1]) - .1, 1400); s.LARGO = DR.LARGO*k
        s._c = PchipInterpolator([-1, 0, .10, SUBE, 1.28, ARRIBA, CAE, CAE + .62], [-.6, .0, 1.5, s.Uz(6) + .8, s.Uz(8) + .8, s.Uz(11), s.U, s.U + s.LARGO + 2.0]); s.fin = CAE + .62
    def en(s, u): return V(0, 0, u) + s.P0 if u < 0 else np.array([np.interp(u, s._u, s._P[:, i]) for i in range(3)])
    def cab(s, t): return float(s._c(lim(t - s.h, -1, s.fin)))
    def boca(s, t): return float(ks(t - s.h, (0, 40), (.35, 24), (1.1, 22), (1.45, 44), (1.75, 46), (2.0, 34), (2.2, 48)))
    def cuando(s, u):
        """El segundo en que la punta de la cabeza pasa por el punto u del camino."""
        x = np.linspace(0, s.fin, 400); return s.h + float(np.interp(u, s._c(x), x))
    def marco(s, u):
        """Matriz de un punto del camino: x a su lado, y su lomo, z hacia donde va."""
        P, X, Y_, Z_ = s.M(np.array([u])); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X[0], Y_[0], Z_[0], P[0]; return M
    def nodo(s, z, x=0.0, y=0.0): return lambda t: s.marco(s.cab(t) + z*s.k) @ np.array([[1, 0, 0, x*s.k], [0, 1, 0, y*s.k], [0, 0, 1, 0], [0, 0, 0, 1.0]])
    def cosas(s, t, ojo=None, brillo=1.0):
        """El dragón de ese segundo: [Cosas] o []."""
        import pantera_luz as L
        if not s.h - .02 <= t < s.h + s.fin: return []
        T, viv = s.D.dobla(s.M, s.cab(t), t, s.boca(t), s.k, ondea=1.15); viv &= T[..., 1].max(1) > 0; T = T @ s.W[:3, :3].T.astype(np.float32) + s.W[:3, 3].astype(np.float32); d = lim((t - s.b - .10)/.50)
        if d > 0: viv &= (np.sin(s.D.fase*7.3)*.5 + .5) > d          # al reventar se deshace
        return [L.de_colores(s.D.pinta(T, s.cual, t, ojo, viv, brillo*(1 + .25*lim((t - s.b)/.1))))] if viv.any() else []
    # ------------------------------------------------------------------------ efectos
    def _tramo(s, z):
        """Entre qué segundos ese punto del cuerpo está afuera: después de salir y antes de meterse en el piso."""
        return [s.cuando(-z*s.k + .15), min(s.cuando(s.U - z*s.k), s.b + .45)]
    def defs(s, armas=(), junta=None, g0=None):
        """armas: [(pieza, segundo)] que se van encendiendo. junta: la pieza donde se carga (o una función que da su lugar). g0: desde cuándo carga."""
        return (s._fuego if s.cual == 'fuego' else s._rayo)(armas, junta, s.h - .62 if g0 is None else g0)
    def _nodos(s):
        N = {f'D{i}': s.nodo(-.15 - i*.80) for i in range(13)}; N.update(Boca=s.nodo(1.0, 0, -.12), Nuca=s.nodo(.1, 0, .1), Cae=lambda t: np.array([[1, 0, 0, s._P[-1][0]], [0, 1, 0, 0], [0, 0, 1, s._P[-1][2]], [0, 0, 0, 1.0]]))
        def suelo(t): M = np.eye(4); p = s.en(s.cab(t) - .6); M[:3, 3] = (p[0], .03, p[2]); return M
        def sale(t): M = np.eye(4); M[:3, 3] = s.P0; return M
        N['Suelo'], N['Sale'] = suelo, sale; return N
    def _fuego(s, armas, junta, g0):
        h, b, k = s.h, s.b, s.k; E, Ls, H, N = [], [], [], s._nodos(); A = lambda r, a: [[u, [*c[:3], c[3]*a]] for u, c in r]; f = lambda **q: E.append(emisor(**{**dict(tex='fogata', curva=LLAMA, rampa=FUEGO, giro=[-3, 3], suave=.12), **q})); c = lambda **q: E.append(emisor(**{**dict(tex='chispa', rampa=CENIZA, alinear=True, estira=.08, est_max=4, suave=.05), **q}))
        # ---- las ocho armas, y todo el fuego que se junta en el puño
        for i, (pz, t0) in enumerate(armas):
            q = dict(nodo=pz, sin_escala=True); f(nombre=f'arma{i}', ventana=[t0, h + .05], cantidad=44, vida=.36, radio=.11, vel=[.4, 1.4], abre=35, grav=[0, 1.6, 0], turb=.2, tam=[.20, .46], **q); f(nombre=f'pum{i}', ventana=[t0, t0 + .02], una_vez=True, cantidad=26, vida=.32, radio=.05, abre=180, vel=[1.2, 3.2], amort=4, tam=[.22, .50], **q); c(nombre=f'ch{i}', ventana=[t0, t0 + .02], una_vez=True, cantidad=26, vida=.55, radio=.05, abre=180, vel=[2, 6.5], grav=[0, -6, 0], amort=1.2, tam=[.04, .08], **q)
            Ls.append(luz(color=[1, .48, .16], energia=7.5, alcance=3.2, ventana=[t0, t0 + .5], curva_t=[[t0, 1], [t0 + .5, .0]], **q)); H.append(halo(tex='destello', tam=1.6, color=[3.2, 1.7, .6, .8], ventana=[t0, t0 + .16], curva_t=[[t0, .6], [t0 + .04, 1.2], [t0 + .16, .1]], **q))
        if junta:
            q = dict(nodo=junta, sin_escala=True); f(nombre='carga', ventana=[g0, h + .10], cantidad=170, vida=.34, radio=.17, vel=[.5, 1.7], abre=45, grav=[0, 1.6, 0], turb=.25, tam=[.32, .80], **q); f(nombre='viene', ventana=[g0, h - .10], cantidad=70, vida=.42, forma='esfera', radio=1.5, vel=[0, .1], vel_radial=[-3.8, -2.8], tam=[.18, .42], curva=[[0, .3], [.6, 1], [1, .2]], **q); c(nombre='vienen', ventana=[g0 - .2, h - .12], cantidad=110, vida=.50, radio=2.0, vel=[0, .1], vel_radial=[-4.4, -3.2], tam=[.03, .08], **q)
            H += [halo(tex='suave', tam=2.4, color=[3.0, 1.0, .16, .42], ventana=[g0, h + .05], curva_t=[[g0, .2], [h - .1, 1.1], [h + .05, 1.4]], **q), halo(tex='destello', tam=3.0, color=[3.2, 1.8, .7, .60], ventana=[g0, h + .02], curva_t=[[g0, .1], [h - .1, 1], [h, 1.6]], **q)]; Ls.append(luz(color=[1, .50, .18], energia=12, alcance=5, parpadeo=.12, ventana=[g0, h + .1], curva_t=[[g0, .1], [h - .05, 1], [h + .1, 1]], **q))
            f(nombre='pies', nodo='Mundo', tex='lengua', pos=[0, .03, 0], ventana=[g0, h], cantidad=110, vida=.55, forma='anillo', anillo=[.95, .10], vel=[1.2, 3.6], abre=8, vel_radial=[-1.2, -.3], vel_tangente=[1.0, 2.4], alinear=True, estira=.08, est_max=2.0, tam=[.30, .70])
        # ---- sale
        f(nombre='salida', nodo='Sale', ventana=[h, h + .02], una_vez=True, cantidad=110, vida=.50, radio=.15, dir=[0, .1, 1], dir_mundo=False, abre=62, vel=[3, 11], amort=5, tam=[.6, 1.5]); c(nombre='sal2', nodo='Sale', ventana=[h, h + .02], una_vez=True, cantidad=150, vida=.9, radio=.1, dir=[0, .1, 1], dir_mundo=False, abre=48, vel=[5, 17], amort=2.2, grav=[0, -5, 0], tam=[.04, .10])
        f(nombre='sigue', nodo='Sale', ventana=[h, s.cuando(s.LARGO)], cantidad=120, vida=.34, radio=.25, dir=[0, .1, 1], dir_mundo=False, abre=30, vel=[1.5, 6], tam=[.45, 1.05]); f(nombre='corona', nodo='Mundo', pos=[0, .06, .3], ventana=[h, h + .02], una_vez=True, cantidad=110, vida=.62, forma='anillo', anillo=[.5, .05], vel=[.6, 2.0], abre=20, vel_radial=[3.0, 7.0], amort=2.8, tam=[.5, 1.3]); E.append(emisor(nombre='polvo', nodo='Mundo', pos=[0, .1, .2], tex='humo', add=False, ventana=[h, h + .02], una_vez=True, cantidad=46, vida=1.2, forma='anillo', anillo=[.7, .1], vel=[.2, .8], vel_radial=[2.0, 5.0], amort=2.2, tam=[.7, 1.6], curva=CRECE, rampa=HUMO, giro=[-.6, .6], suave=.3))
        AR = [aro(h + .05*i, .42 + .06*i, .3, 2.0 + .9*i, [3.4, 1.4, .28], 'Sale', (0, 0, .1 + .5*i), .95, 'z', en=h + .05*i) for i in range(3)] + [aro(h, .55, .4, 3.6, [3.2, 1.2, .22], alfa=.8)] + [aro(b + .06*i, .60 + .10*i, .5, 5.0 + 1.3*i, [3.4, 1.3, .25], 'Cae', (0, .05 + .02*i, 0), 1.0) for i in range(3)]; MA = [mancha(b, 3.2, 3.5, [.012, .006, .004], 'Cae', alfa=.86, y=.010), mancha(h, 2.6, 1.5, [.012, .006, .004], alfa=.6)] + [mancha(s.cuando(u_ + .6), 2.4, 1.15, [.012, .006, .004], 'Suelo', alfa=.62, en=s.cuando(u_ + .6), entra=.10, queda=.4) for u_ in np.arange(1.4, s.Uz(6) + .8, 1.0)]
        H += [halo(nodo='Sale', tex='destello', tam=7.5, color=[3.6, 2.2, .9, .95], ventana=[h - .01, h + .20], curva_t=[[h - .01, .7], [h + .03, 1.1], [h + .20, .1]]), halo(nodo='Sale', tex='suave', tam=4.6, color=[3.0, 1.1, .2, .40], ventana=[h, h + 1.2], curva_t=[[h, 1.2], [h + .3, .8], [h + 1.2, .2]])]; Ls.append(luz(nodo='Sale', color=[1, .50, .18], energia=26, alcance=8, parpadeo=.1, ventana=[h, s.cuando(s.LARGO)], curva_t=[[h, 1.4], [h + .15, .8], [h + 1.3, .5]]))
        # ---- el dragón: arde por el lomo y deja su camino en llamas
        for i in range(13):
            z = -.15 - i*.80; q = dict(nodo=f'D{i}', ventana=s._tramo(z)); g = float(np.interp(-z, [0, 3, 6, 10], [1, 1.05, .85, .35])); f(nombre=f'lomo{i}', pos=[0, .42*g*k, 0], cantidad=int(30 + 16*g), vida=.40, forma='caja', caja=[.26*g*k, .18*k, .42*k], vel=[.2, 1.1], abre=60, grav=[0, 1.2, 0], tam=[.45*g*k, .95*g*k], rampa=A(FUEGO, .62), **q); f(nombre=f'leng{i}', pos=[0, .40*g*k, 0], tex='lengua', cantidad=16, vida=.34, forma='caja', caja=[.32*g*k, .20*k, .40*k], dir=[0, .55, -1], dir_mundo=False, abre=22, vel=[2.0, 5.0], alinear=True, estira=.06, est_max=2.0, tam=[.40*k, .85*k*g + .1], rampa=A(FUEGO, 1.15), **q)
            if i % 2 == 0: c(nombre=f'bra{i}', cantidad=22, vida=1.0, radio=.45*k*g, vel=[.3, 2.0], abre=180, grav=[0, .9, 0], turb=.7, tam=[.035, .095], **q); E.append(emisor(nombre=f'hum{i}', tex='humo', add=False, cantidad=12, vida=1.1, radio=.4*k, vel=[.4, 1.3], tam=[.7*k, 1.6*k], curva=CRECE, rampa=[[u, [*c_[:3], c_[3]*.55]] for u, c_ in HUMO], giro=[-.6, .6], suave=.4, **q))
        q = dict(nodo='Boca', ventana=s._tramo(1.0)); f(nombre='aliento', cantidad=80, vida=.26, radio=.10*k, dir=[0, -.25, 1], dir_mundo=False, abre=15, vel=[4, 9], amort=3, tam=[.22*k, .70*k], curva=CRECE, **q); c(nombre='baba', cantidad=40, vida=.5, radio=.1*k, dir=[0, -.4, 1], dir_mundo=False, abre=30, vel=[3, 9], grav=[0, -4, 0], tam=[.03, .08], **q); H.append(halo(nodo='Nuca', tex='suave', tam=3.6*k, color=[2.8, .85, .12, .26], ventana=s._tramo(0)))
        tp = [s.cuando(.8), s.cuando(s.Uz(6) + 1)]; f(nombre='camino', nodo='Suelo', ventana=tp, cantidad=130, vida=.90, forma='caja', caja=[.55, .02, .30], vel=[.5, 1.8], abre=14, grav=[0, .8, 0], tam=[.34, .95], suave=.15); f(nombre='camino2', nodo='Suelo', tex='lengua', ventana=tp, cantidad=170, vida=.95, forma='caja', caja=[.60, .02, .30], vel=[1.2, 3.4], abre=8, turb=.3, alinear=True, estira=.08, est_max=2.0, tam=[.36, .85], suave=.12); c(nombre='salta', nodo='Suelo', ventana=tp, cantidad=90, vida=.8, forma='caja', caja=[.7, .02, .2], vel=[1.5, 5], abre=40, grav=[0, -6, 0], tam=[.03, .08])
        for i in (0, 2, 4, 7, 10): Ls.append(luz(nodo=f'D{i}', color=[1, .46, .15], energia=9.5 if i < 8 else 6, alcance=6.5, parpadeo=.10, ventana=s._tramo(-.15 - i*.80)))
        # ---- cae
        q = dict(nodo='Cae'); f(nombre='col', ventana=[b, b + .70], cantidad=150, vida=.74, forma='anillo', anillo=[1.0, .3], vel=[4, 13], abre=11, vel_radial=[-.6, 1.4], vel_tangente=[1, 4], tam=[.9, 2.3], rampa=BRAVO, suave=.2, **q); f(nombre='col2', tex='lengua', ventana=[b, b + .75], cantidad=130, vida=.62, forma='anillo', anillo=[1.15, .5], vel=[6, 16], abre=14, vel_tangente=[1, 4], alinear=True, estira=.05, est_max=2.2, tam=[.7, 1.6], rampa=BRAVO, suave=.2, **q); E.append(emisor(nombre='humo3', tex='humo', add=False, ventana=[b + .08, b + .70], cantidad=70, vida=.95, forma='anillo', anillo=[1.0, .5], vel=[3, 9], abre=16, tam=[.9, 2.2], curva=CRECE, rampa=[[0, [.10, .05, .04, 0]], [.2, [.10, .05, .04, .50]], [1, [.16, .12, .12, 0]]], giro=[-1.5, 1.5], suave=.4, **q)); f(nombre='rueda', ventana=[b, b + .02], una_vez=True, cantidad=170, vida=.85, forma='anillo', anillo=[.7, .1], vel=[.6, 3.2], abre=24, vel_radial=[4.5, 11], amort=2.4, tam=[.7, 1.8], rampa=BRAVO, suave=.2, **q); f(nombre='queda', pos=[0, .04, 0], ventana=[b + .1, b + 1.5], cantidad=110, vida=.70, forma='disco', radio=2.2, vel=[.6, 2.0], abre=12, tam=[.35, .95], suave=.15, **q)
        c(nombre='piedras', ventana=[b, b + .02], una_vez=True, cantidad=330, vida=1.5, radio=.4, dir=[0, 1, 0], abre=72, vel=[5, 17], grav=[0, -13, 0], amort=.6, tam=[.05, .15], **q); E.append(emisor(nombre='humo2', tex='humo', add=False, ventana=[b + .05, b + .10], una_vez=True, cantidad=80, vida=1.9, forma='anillo', anillo=[1.2, .3], vel=[1.0, 3.6], abre=30, vel_radial=[2.0, 5.5], amort=2.0, tam=[1.2, 2.8], curva=CRECE, rampa=HUMO, giro=[-.6, .6], suave=.5, **q))
        H += [halo(tex='destello', pos=[0, .8, 0], tam=13, color=[3.8, 2.6, 1.2, 1.0], ventana=[b - .01, b + .24], curva_t=[[b - .01, .8], [b + .03, 1.1], [b + .24, .1]], **q), halo(tex='suave', pos=[0, 1.6, 0], tam=9.0, color=[2.8, .72, .10, .26], ventana=[b, b + 1.1], curva_t=[[b, 1.2], [b + .35, .9], [b + 1.1, .15]], **q)]; Ls.append(luz(pos=[0, 1.6, 0], color=[1, .50, .18], energia=52, alcance=11, parpadeo=.08, ventana=[b, b + 1.7], curva_t=[[b, 1.5], [b + .10, 1.1], [b + .7, .5], [b + 1.7, 0]], **q))
        def grietas(R, t, sim):
            """El piso queda rajado y encendido."""
            if not b <= t < b + 1.7: return
            az = np.random.default_rng(77); u = lim((t - b)/.14); a = 1 - lim((t - b - .5)/1.2); C_ = sim.W[:3, :3] @ N['Cae'](t)[:3, 3] + sim.W[:3, 3]
            for i in range(11):
                g = TAU*(i + az.uniform(-.3, .3))/11; L_ = az.uniform(2.2, 4.2)*u; d = V(math.sin(g), 0, math.cos(g)); P = F.quiebra([C_ + d*.3 + V(0, .02, 0), C_ + d*(.3 + L_) + V(0, .02, 0)], az, .13, 4); P[:, 1] = .02; R.linea(P, .022*(.4 + .6*a), V(3.6, .85, .07), 1.35*a, 0.0, 1.6, 7, .15)
                for _ in range(2): j = int(az.integers(3, len(P) - 2)); g2 = g + az.uniform(-1, 1); d2 = V(math.sin(g2), 0, math.cos(g2)); Q = F.quiebra([P[j], P[j] + d2*L_*.35], az, .15, 3); Q[:, 1] = .02; R.linea(Q, .013*(.4 + .6*a), V(3.6, .85, .07), 1.1*a, 0.0, 1.6, 7, .1)
        return dict(emisores=E, luces=Ls, halos=H, nodos=N, rayos=[grietas], aros=AR, manchas=MA)
    def _rayo(s, armas, junta, g0):
        h, b, k = s.h, s.b, s.k; E, Ls, H, N = [], [], [], s._nodos(); p = lambda **q: E.append(emisor(**{**dict(tex='fogata', curva=LLAMA, rampa=PLASMA, giro=[-7, 7], suave=.12), **q})); c = lambda **q: E.append(emisor(**{**dict(tex='trazo', rampa=CHISPA_R, alinear=True, estira=.42, est_max=7, suave=.05), **q})); m = lambda **q: E.append(emisor(**{**dict(tex='chispa', rampa=MOTA_R, suave=.05), **q}))
        for i, (pz, t0) in enumerate(armas):
            q = dict(nodo=pz, sin_escala=True); p(nombre=f'arma{i}', ventana=[t0, h + .05], cantidad=16, vida=.20, radio=.10, vel=[.2, .8], abre=180, tam=[.18, .38], **q); c(nombre=f'pum{i}', ventana=[t0, t0 + .02], una_vez=True, cantidad=42, vida=.42, radio=.05, abre=180, vel=[3, 10], grav=[0, -6, 0], amort=2.5, tam=[.03, .06], **q); m(nombre=f'mo{i}', ventana=[t0, h], cantidad=12, vida=.6, radio=.22, abre=180, vel=[.2, 1.2], turb=.5, tam=[.03, .08], **q)
            Ls.append(luz(color=[.34, .60, 1.0], energia=9.5, alcance=3.4, parpadeo=.3, ventana=[t0, t0 + .5], curva_t=[[t0, 1.2], [t0 + .5, 0]], **q)); H.append(halo(tex='destello', tam=1.8, color=[1.4, 2.4, 3.6, .9], ventana=[t0, t0 + .16], curva_t=[[t0, .6], [t0 + .04, 1.2], [t0 + .16, .1]], **q))
        if junta:
            q = dict(nodo=junta, sin_escala=True); p(nombre='carga', ventana=[g0, h + .06], cantidad=54, vida=.18, radio=.14, vel=[.2, 1.0], abre=180, tam=[.26, .62], **q); m(nombre='viene', ventana=[g0 - .2, h - .08], cantidad=130, vida=.42, radio=2.1, vel=[0, .1], vel_radial=[-5.4, -4.0], tam=[.04, .10], **q); c(nombre='bota', ventana=[g0, h], cantidad=60, vida=.30, radio=.12, abre=180, vel=[2, 7], grav=[0, -5, 0], amort=2, tam=[.03, .06], **q)
            H += [halo(tex='suave', tam=2.6, color=[.35, 1.1, 3.2, .44], ventana=[g0, h + .05], curva_t=[[g0, .2], [h - .1, 1.1], [h + .05, 1.5]], **q), halo(tex='suave', tam=.80, color=[3.0, 3.6, 4.2, .95], ventana=[g0, h + .05], curva_t=[[g0, .1], [h - .1, 1.0], [h + .05, 1.5]], **q), halo(tex='destello', tam=3.2, color=[1.5, 2.5, 3.8, .75], ventana=[g0, h + .02], curva_t=[[g0, .1], [h - .1, 1], [h, 1.7]], **q)]; Ls.append(luz(color=[.36, .62, 1.0], energia=15, alcance=5.5, parpadeo=.35, ventana=[g0, h + .1], curva_t=[[g0, .1], [h - .05, 1], [h + .1, 1]], **q))
        c(nombre='sal2', nodo='Sale', ventana=[h, h + .02], una_vez=True, cantidad=190, vida=.6, radio=.1, dir=[0, .1, 1], dir_mundo=False, abre=66, vel=[6, 22], amort=3.0, grav=[0, -6, 0], tam=[.04, .08]); p(nombre='salida', nodo='Sale', ventana=[h, h + .02], una_vez=True, cantidad=50, vida=.34, radio=.15, dir=[0, .1, 1], dir_mundo=False, abre=70, vel=[2, 9], amort=5, tam=[.6, 1.4]); E.append(emisor(nombre='polvo', nodo='Mundo', pos=[0, .1, .2], tex='humo', add=False, ventana=[h, h + .02], una_vez=True, cantidad=46, vida=1.2, forma='anillo', anillo=[.7, .1], vel=[.2, .8], vel_radial=[2.0, 5.0], amort=2.2, tam=[.7, 1.6], curva=CRECE, rampa=HUMO_R, giro=[-.6, .6], suave=.3))
        AR = [aro(h + .05*i, .38 + .06*i, .3, 2.0 + .9*i, [.9, 2.2, 3.9], 'Sale', (0, 0, .1 + .5*i), 1.0, 'z', en=h + .05*i) for i in range(3)] + [aro(h, .50, .4, 3.6, [.8, 2.0, 3.8], alfa=.8)] + [aro(b + .06*i, .52 + .10*i, .5, 5.0 + 1.3*i, [.9, 2.2, 3.9], 'Cae', (0, .05 + .02*i, 0), 1.0) for i in range(3)]; MA = [mancha(b, 3.0, 3.3, [.006, .008, .014], 'Cae', alfa=.80, y=.010)]
        H += [halo(nodo='Sale', tex='destello', tam=8.5, color=[2.2, 3.0, 4.0, 1.0], ventana=[h - .01, h + .18], curva_t=[[h - .01, .8], [h + .03, 1.1], [h + .18, .1]]), halo(nodo='Sale', tex='suave', tam=4.2, color=[.35, 1.1, 3.2, .42], ventana=[h, h + 1.2], curva_t=[[h, 1.3], [h + .3, .8], [h + 1.2, .2]])]; Ls.append(luz(nodo='Sale', color=[.36, .62, 1.0], energia=30, alcance=8, parpadeo=.35, ventana=[h, s.cuando(s.LARGO)], curva_t=[[h, 1.5], [h + .15, .8], [h + 1.3, .5]]))
        for i in range(13):
            z = -.15 - i*.80; q = dict(nodo=f'D{i}', ventana=s._tramo(z)); g = float(np.interp(-z, [0, 3, 6, 10], [1, 1.05, .85, .35])); p(nombre=f'aura{i}', tex='suave', cantidad=9, vida=.16, radio=.25*k*g, vel=[0, .4], abre=180, tam=[1.0*g*k, 1.7*g*k], rampa=[[0, [.08, .32, 2.0, 0]], [.3, [.08, .36, 2.2, .10]], [1, [.20, .10, 1.4, 0]]], **q); c(nombre=f'chi{i}', cantidad=20, vida=.38, radio=.4*k*g, abre=180, vel=[2, 8], grav=[0, -7, 0], amort=1.5, tam=[.028, .055], **q)
            if i % 2 == 0: m(nombre=f'mot{i}', cantidad=24, vida=.85, radio=.6*k*g, abre=180, vel=[.2, 1.8], turb=.9, tam=[.035, .10], **q)
        q = dict(nodo='Boca', ventana=s._tramo(1.0)); p(nombre='aliento', cantidad=7, vida=.16, radio=.10*k, dir=[0, -.25, 1], dir_mundo=False, abre=20, vel=[3, 8], tam=[.3*k, .7*k], **q); H += [halo(nodo='Nuca', tex='suave', tam=3.8*k, color=[.14, .50, 2.4, .13], ventana=s._tramo(0)), halo(tex='suave', tam=.7*k, color=[.3, 1.0, 3.0, .16], **q)]
        for i in (0, 2, 4, 7, 10): Ls.append(luz(nodo=f'D{i}', color=[.34, .60, 1.0], energia=11 if i < 8 else 7, alcance=6.5, parpadeo=.32, ventana=s._tramo(-.15 - i*.80)))
        q = dict(nodo='Cae'); c(nombre='piedras', ventana=[b, b + .02], una_vez=True, cantidad=420, vida=1.0, radio=.4, dir=[0, 1, 0], abre=78, vel=[7, 24], grav=[0, -14, 0], amort=1.2, tam=[.05, .11], **q); m(nombre='sube', ventana=[b, b + 1.4], cantidad=170, vida=1.0, forma='disco', radio=2.6, vel=[1.0, 5.0], abre=10, turb=.8, tam=[.05, .14], **q); p(nombre='col', ventana=[b, b + .55], cantidad=80, vida=.26, forma='anillo', anillo=[.7, .4], vel=[4, 12], abre=12, tam=[1.0, 2.3], suave=.2, **q); p(nombre='rueda', ventana=[b, b + .02], una_vez=True, cantidad=110, vida=.42, forma='anillo', anillo=[.7, .1], vel=[.4, 1.6], abre=20, vel_radial=[6, 14], amort=3.4, tam=[.9, 1.9], suave=.2, **q); E.append(emisor(nombre='humo2', tex='humo', add=False, ventana=[b + .05, b + .10], una_vez=True, cantidad=80, vida=1.8, forma='anillo', anillo=[1.2, .3], vel=[1.0, 3.6], abre=30, vel_radial=[2.0, 5.5], amort=2.0, tam=[1.2, 2.8], curva=CRECE, rampa=HUMO_R, giro=[-.6, .6], suave=.5, **q))
        H += [halo(tex='destello', pos=[0, .8, 0], tam=11, color=[1.1, 2.0, 3.6, .62], ventana=[b - .01, b + .22], curva_t=[[b - .01, .8], [b + .03, 1.1], [b + .22, .1]], **q), halo(tex='suave', pos=[0, 1.4, 0], tam=8.5, color=[.22, .80, 3.0, .30], ventana=[b, b + 1.0], curva_t=[[b, 1.3], [b + .3, .8], [b + 1.0, .1]], **q)]; Ls.append(luz(pos=[0, 1.6, 0], color=[.38, .62, 1.0], energia=62, alcance=11, parpadeo=.35, ventana=[b, b + 1.4], curva_t=[[b, 1.6], [b + .10, 1.1], [b + .6, .45], [b + 1.4, 0]], **q))
        tr = {i: s._tramo(-.15 - i*.80) for i in range(13)}
        def rayos(R, t, sim):
            q = int(t*22); az = np.random.default_rng(q*31 + 7); W = sim.W; lle = lambda x: W[:3, :3] @ np.asarray(x, float) + W[:3, 3]; e = lambda f, x=(0, 0, 0): (lambda M: lle(M[:3, :3] @ (np.asarray(x, float)*k) + M[:3, 3]))(f(t))
            # se cargan las ocho armas; después todo corre hacia las palmas
            act = [(pz, t0) for pz, t0 in armas if t0 <= t < h + .02]; J = None
            if junta: J = sim.punto(t, junta)
            for pz, t0 in act:
                P = sim.punto(t, pz); n = 3 if t < t0 + .14 else 1
                for _ in range(n): a = az.uniform(0, TAU); d = uni(az.normal(0, 1, 3)); R.arco(P, uni(np.cross(d, (.3, 1, .2))), uni(np.cross(d, np.cross(d, (.3, 1, .2)))), az.uniform(.13, .24), a, a + az.uniform(2, 5), az, .007, CIAN, .9, .25)
                if t < t0 + .14: [R.rayo(P, P + uni(az.normal(0, 1, 3))*az.uniform(.4, 1.0), az, .010, AZUL, 1.1, ramas=2) for _ in range(4)]
                if J is not None and g0 <= t < h and az.random() < .55: R.rayo(P, J, az, .010, AZUL if az.random() < .6 else VIOLETA, 1.0, .20, ramas=2)
            if J is not None and g0 <= t < h + .02:
                u = lim((t - g0)/(h - g0))
                for i in range(3): d = uni(az.normal(0, 1, 3)); a = az.uniform(0, TAU); R.arco(J, uni(np.cross(d, (.3, 1, .2))), uni(np.cross(d, np.cross(d, (.3, 1, .2)))), .16 + .30*u, a, a + az.uniform(3, 6), az, .010, CIAN, 1.1, .16)
                for i in range(int(2 + 4*u)): d = uni(az.normal(0, 1, 3)); R.rayo(J, J + d*az.uniform(.5, .7 + 1.2*u), az, .011, AZUL if i % 3 else VIOLETA, 1.0, ramas=3)
                if u > .35: [R.rayo(lle((math.sin(a)*1.5, .02, math.cos(a)*1.5)), J, az, .014, CIAN, 1.1*u, .16, ramas=4) for a in az.uniform(0, TAU, 2)]
            if h <= t < h + .16: P = lle(s.P0); f = 1 - (t - h)/.16; [R.rayo(P, P + W[:3, :3] @ uni(V(az.normal(0, .8), az.normal(.1, .8), az.uniform(.0, 1)))*az.uniform(1.2, 3.4), az, .020*f + .006, CLARO_R if i < 3 else AZUL, 1.3, ramas=4) for i in range(10)]
            viv = [i for i in tr if tr[i][0] <= t < tr[i][1]]
            for i in viv:
                f = N[f'D{i}']; g = float(np.interp(i*.8, [0, 3, 6, 10], [1, 1.05, .85, .35])); M = f(t); X, Yv = W[:3, :3] @ M[:3, 0], W[:3, :3] @ M[:3, 1]; C_ = lle(M[:3, 3])
                for _ in range(1): a = az.uniform(0, TAU); R.arco(C_ + W[:3, :3] @ M[:3, 2]*az.uniform(-.5, .2 if i == 0 else .5)*k, X, Yv, (.50*g + .06)*k, a, a + az.uniform(1.6, 3.8), az, .0075*k, CIAN, .95, .13, 18, .6, 10)
                if az.random() < .38: d = uni(X*az.normal() + Yv*az.normal() + az.normal(0, .3, 3)); R.rayo(C_ + d*.4*g*k, C_ + d*az.uniform(1.0, 2.4)*k, az, .009*k, AZUL if az.random() < .7 else VIOLETA, 1.0, ramas=3, halo=.8)
                if C_[1] < 4.2 and az.random() < .30: R.rayo(C_ - Yv*.3*g*k, V(C_[0] + az.normal(0, .8), .02, C_[2] + az.normal(0, .8)), az, .017, CIAN, 1.2, .16, ramas=5)
            if len(viv) > 1: q_ = [e(N[f'D{i}'], (0, .62*float(np.interp(i*.8, [0, 3, 6, 10], [1, 1.05, .85, .35])), 0)) for i in viv]; R.linea(F.quiebra(q_, az, .10, 3), .010*k, CIAN, 1.0, 1.0, .6, 11, .3)
            if 0 in viv:
                M = s.nodo(0); R.rayo(e(M, (.62, 1.70, -1.70)), e(M, (-.62, 1.70, -1.70)), az, .014*k, CIAN, 1.2, .20, ramas=2)
                for l in (1, -1): R.rayo(e(M, (l*.62, 1.70, -1.70)), e(M, (l*az.uniform(.8, 1.7), az.uniform(1.9, 2.9), az.uniform(-2.4, -.9))), az, .012*k, AZUL, 1.0, ramas=3)
                if q % 2: R.rayo(e(M, (0, -.25, .8)), e(M, (az.normal(0, .35), az.normal(-.5, .25), az.uniform(1.6, 2.4))), az, .010*k, CIAN, .9, ramas=2)
            tm = t - h
            if SUBE + .1 < tm < CAE and az.random() < .75:          # arriba, el cielo le contesta
                P = e(s.nodo(-1.5)); R.rayo(P, P + V(az.uniform(-4, 4), az.uniform(4, 8), az.uniform(-3, 3)), az, .034, CIAN, 1.4, .14, ramas=7)
            u1 = min(s.cab(t) - .5, s.Uz(6) + 1)
            if u1 > 1 and tm < SUBE + .7:          # el piso por donde pasó queda con corriente
                f = 1 - lim((tm - SUBE)/.7)
                for _ in range(6): u = az.uniform(.5, u1); p0, p1 = s.en(u), s.en(min(u1, u + az.uniform(.8, 2.0))); g = V(1, 0, 1); a, b_ = lle(p0*g + V(az.normal(0, .35), .025, 0)), lle(p1*g + V(az.normal(0, .35), .025, 0)); R.rayo(a, b_, az, .013, AZUL, f, .2, ramas=3, piso=a[1])
            if b <= t < b + 1.35:
                C_ = lle(N['Cae'](t)[:3, 3]); f = 1 - lim((t - b)/1.35)
                if t < b + .42: [R.rayo(C_ + V(az.normal(0, 1.3), 15, az.normal(0, 1.3)), C_ + V(az.normal(0, .25), 0, az.normal(0, .25)), az, (.050 if i == 0 else .024)*(1 - lim((t - b)/.42)*.6), CIAN if i else CLARO_R, 1.5, .10, 6, ramas=9, larga=.28) for i in range(4)]
                for i in range(int(4 + 11*f)): a = az.uniform(0, TAU); L_ = az.uniform(1.8, 5.4)*(.5 + .5*min(1, (t - b)/.12)); d = V(math.sin(a), 0, math.cos(a)); P = F.quiebra([C_ + V(0, .03, 0), C_ + d*L_ + V(0, .03, 0)], az, .16, 5); P[:, 1] = np.abs(P[:, 1] - .03)*.5 + .025; R.linea(P, .020*(.4 + .6*f), CIAN if i % 3 else VIOLETA, .3 + .9*f, 1.0, 1.0, 13, .3)
                for i in range(int(5*f)): d = uni(V(az.normal(), abs(az.normal()) + .2, az.normal())); R.rayo(C_ + V(0, .3, 0), C_ + d*az.uniform(1.5, 3.6), az, .017, AZUL, f, ramas=4)
        return dict(emisores=E, luces=Ls, halos=H, nodos=N, rayos=[rayos], aros=AR, manchas=MA)

_REF = {}
def _ref(cual='fuego', p0=(0, 1.30, 1.25), zc=Z_CAE):
    q = (cual, tuple(p0), zc)
    if q not in _REF: _REF[q] = Ulti(cual, 0.0, P0=p0, zc=zc, fino=.5)
    return _REF[q]
def LLEGA(z):
    """Cuánto tarda la boca en llegar al que está a z bloques."""
    u = _ref(); x = np.linspace(0, SUBE + .3, 200); q = [u.en(u.cab(a) + .7*K)[2] for a in x]; return float(np.interp(z, q, x))
def en_la_boca(t, h, b, z, cual='fuego', p0=(0, 1.30, 1.25), zc=Z_CAE):
    """El rival desde que lo muerde: sube con él, cae con él y queda tirado."""
    import caracol_rival as R
    from caracol_rival import pose, VUELA, GOLPE, vuelo
    u = _ref(cual, p0, zc); tm = t - h
    if t < b:
        M = u.marco(u.cab(tm) + .95*K); p = M[:3, 3] + M[:3, 1]*(-.20*K); d = M[:3, 2]; al = math.degrees(math.asin(lim(d[1], -1, 1))); q = suave((t - h - LLEGA(z))/.10); P = R.mezcla(GOLPE, VUELA, q); an = float(ks(tm, (LLEGA(z), -30), (LLEGA(z) + .15, -80), (SUBE, -80), (1.35, -10), (ARRIBA, 70), (CAE, 170)))
        return [pose(P, lugar=tuple(np.array([0, 0, z])*(1 - q) + (p + V(0, -.55, 0))*q), girar=(an, 0, 14*math.sin(9*tm)), piso=False)]
    return [vuelo(t, b, .62, 1.5, zc, .9, x0=0, dx=1.3 if cual == 'fuego' else -1.3, vueltas=1.0)]

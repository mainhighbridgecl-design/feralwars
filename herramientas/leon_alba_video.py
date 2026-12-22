"""Video del León del Alba con sus 11 primeras animaciones (los ataques nuevos: leon_alba_ataques_video.py), en su escenario del amanecer (1280x720, 30 cuadros).

    python3 herramientas/leon_alba_video.py prueba 5 0.67,1.53      hoja con cuadros sueltos de una toma, a tamaño real
    python3 herramientas/leon_alba_video.py 0 2 4 6 8                dibuja esas tomas (una por archivo; se pueden correr dos a la vez)
    python3 herramientas/leon_alba_video.py junta salida.mp4         une las tomas y les pone el sonido

El león y el gato se mueven aquí como lo hará el juego: los clips no traen desplazamiento.
"""
import math, os, subprocess, sys, wave
import numpy as np, cv2
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'espectro_elementos'))
from estudio import *
import vfx, sonidos_marea as SN
from vfx import emisor, luz, halo
from vista import slerp
from video_mover import F, FC, FM
from leon_alba_lamina import LEON, RAIZ, LUZ_JUEGO
from leon_alba_clips import FASE_CAM, FASE_COR, FASE_CAM as FASE_ACE, T_CAM, T_COR, T_ACE, V_CAM, V_COR, V_ACE, GOLPES_RUG, T_MUE_RODILLAS, T_MUE_CAE, T_MUE_CABEZA
W, H, FPS = 1280, 720, 30
OUT = os.environ.get('LEON_VIDEO', '/tmp/leon/video'); RUTA = os.environ.get('LEON', LEON); GATOS = os.path.join(RAIZ, 'arte3d/personajes/gato_maine_coon')
def suave(u): u = min(1.0, max(0.0, u)); return u*u*(3 - 2*u)
def sale(u): u = min(1.0, max(0.0, u)); return 1 - (1 - u)**3
def mz(a, b, f): return a + (b - a)*f
def RX(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def RY(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def RZ(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def M4(R, p): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = p; return m


# ------------------------------------------------------------------------------ poner los clips en el tiempo
class Toma:
    """tramos = [(cuándo, clip, desde qué segundo del clip)]: cambia de un clip a otro mezclando las dos posturas."""
    MEZCLA = .16
    def __init__(s, esc, e): s.esc, s.e, s.nodos, s.anims = esc, e, esc.nodos, esc.anims; s.lugar = e.get('lugar', lambda t: (0, 0, 0))
    def _loc(s, k, t):
        t0, clip, tc = s.e['tramos'][k]; d = s.esc.duracion(clip); u = tc + t - t0; return s.esc.locales(clip, u % d if clip.endswith('_loop') else min(d, max(0, u)))
    def pose(s, _, t):
        k = max([i for i, q in enumerate(s.e['tramos']) if q[0] <= t] or [0]); L = s._loc(k, t); f = (t - s.e['tramos'][k][0])/s.MEZCLA
        if k and f < 1:
            f = suave(f); A = s._loc(k - 1, t); L = {i: [A[i][0]*(1 - f) + L[i][0]*f, slerp(A[i][1], L[i][1], f), A[i][2]*(1 - f) + L[i][2]*f] for i in L}
        P = M4(np.eye(3), s.lugar(t)); m = s.esc.componer(L); return {i: P @ v for i, v in m.items()}

class Sim(vfx.Simulador):
    suelo = -.01
    def nodo(s, t, n):
        """Pieza en el instante exacto (entre dos posturas), para que lo que se mueve rápido no suelte partículas a montones. defs['nodos'] agrega puntos sueltos del mundo."""
        v = s.defs.get('nodos', {}).get(n)
        if v: return v(t)
        if not s.defs.get('nodos'): return super().nodo(t, n)
        k = t*s.fps*2; a = math.floor(k + 1e-6); f = k - a; i = s.idx[n]; A = s.mundo(a/(s.fps*2))[i]; return A if f < 1e-3 else A*(1 - f) + s.mundo((a + 1)/(s.fps*2))[i]*f
    def mundo(s, t):                                       # deja mirar antes del comienzo, así la toma empieza con partículas
        k = int(round(t*s.fps*2)); c = (s.anim, k)
        if c not in s.cache: s.cache[c] = s.esc.pose(s.anim, k/(s.fps*2))
        return s.cache[c]


# ------------------------------------------------------------------------------ partículas
ORO = [[0, [2.6, 1.9, .8, 0]], [.2, [2.8, 2.0, .8, .9]], [1, [2.0, 1.1, .3, 0]]]; CHISPA = [[0, [4.0, 3.0, 1.5, 1]], [.5, [3.2, 1.6, .4, .95]], [1, [1.6, .4, .1, 0]]]
BRASA = [[0, [3.0, 1.7, .5, 0]], [.15, [3.0, 1.5, .4, .95]], [.6, [2.2, .6, .12, .8]], [1, [.8, .1, .05, 0]]]
def polvo_r(a): c = [.56, .42, .47]; return [[0, c + [0]], [.12, c + [a]], [1, c + [0]]]
CRECE = [[0, .35], [.3, .85], [1, 1.55]]

def comunes(n=34):
    E = [emisor(nombre='motas', nodo='Leon_del_Alba', pos=[0, 1.7, .1], forma='caja', caja=[1.9, 1.3, 2.3], cantidad=n, vida=3.0, vel=[.10, .36], abre=40, turb=.22, tam=[.045, .11], tex='destello', rampa=ORO, giro=[-1, 1]),
         emisor(nombre='brasas', nodo='Mecha', pos=[0, .30, 0], radio=.13, cantidad=13, vida=.95, vel=[.35, .9], abre=25, turb=.28, tam=[.035, .085], tex='suave', rampa=BRASA)]
    for l, sg in (('D', 1), ('I', -1)):
        k = dict(pos=[sg*.13, .05, 0], radio=.03, dir=[sg*.5, .55, -1], abre=26, turb=.35, tex='destello', giro=[-2, 2]); at = [float(x) for x in ATAQUE*3.2]
        E += [emisor(nombre='chispa_ojo' + l, nodo='Ojo' + l, cantidad=9, vida=.95, vel=[.5, 1.3], tam=[.035, .085], rampa=[[0, [2.6, 2.6, 2.5, 0]], [.15, [2.6, 2.6, 2.5, .9]], [1, [1.8, 1.7, 1.5, 0]]], **k),
              emisor(nombre='chispa_furia' + l, nodo='Furia' + l, siempre=False, cantidad=26, vida=.70, vel=[1.2, 3.2], tam=[.05, .13], umbral=.25, rampa=[[0, at + [0]], [.12, at + [.95]], [.6, at + [.7]], [1, [x*.5 for x in at] + [0]]], **k)]
    L = [luz(nodo='SolPecho', color=[1, .72, .36], energia=1.2, alcance=2.5, parpadeo=.05), luz(nodo='Mecha', color=[1, .46, .16], energia=.8, alcance=1.8, parpadeo=.12)]
    HL = [halo(nodo='SolPecho', tam=1.5, color=[2.2, 1.6, .7, .20], pulso=.10), halo(nodo='Mecha', pos=[0, .3, 0], tam=1.5, color=[2.2, .8, .2, .15], pulso=.12)]
    return E, L, HL

def polvo(t, nodo='Leon_del_Alba', pos=(0, .05, 0), n=8, r=.25, v=(.5, 1.3), tam=(.30, .6), vida=.75, alfa=.34, dir=(0, 1, 0), vel=(.15, .5), nombre='polvo', dt=.05):
    return emisor(nombre=nombre, nodo=nodo, pos=list(pos), sin_escala=True, ventana=[t, t + dt], una_vez=True, tex='humo', add=False, cantidad=n, vida=vida, forma='anillo', anillo=[r, .04], vel_radial=list(v), vel=list(vel), dir=list(dir), abre=30, amort=2.4, tam=list(tam), curva=CRECE, rampa=polvo_r(alfa), giro=[-1.2, 1.2], suave=.25)

def golpe(t, pos, dir, n=34, fuerza=1.0):
    """Impacto: chispas de oro, destello y anillo."""
    k = dict(nodo='Leon_del_Alba', pos=list(pos)); E = [
        emisor(nombre='chispas', ventana=[t, t + .05], una_vez=True, tex='chispa', cantidad=n, vida=.55, radio=.18, vel=[2.2*fuerza, 7.5*fuerza], dir=list(dir), abre=62, grav=[0, -7.5, 0], amort=2.4, alinear=True, estira=.10, est_max=6, tam=[.07, .15], rampa=CHISPA, **k),
        emisor(nombre='estrellas', ventana=[t, t + .05], una_vez=True, tex='destello', cantidad=10, vida=.6, radio=.25, vel=[.8, 2.6], dir=list(dir), abre=80, amort=2.6, tam=[.14, .34], curva=[[0, .4], [.15, 1], [1, .2]], rampa=ORO, giro=[-2, 2], **k),
        emisor(nombre='anillo', ventana=[t, t + .05], una_vez=True, tex='anillo', cantidad=1, vida=.34, radio=0, vel=[0, 0], tam=[2.5*fuerza]*2, curva=[[0, .18], [.35, .72], [1, 1]], rampa=[[0, [2.6, 1.9, .9, .85]], [1, [2.0, 1.0, .3, 0]]], **k)]
    HL = [halo(tex='destello', tam=2.5*fuerza, color=[3.0, 2.2, 1.1, .62], ventana=[t, t + .24], curva_t=[[t, .3], [t + .04, 1], [t + .24, 0]], pulso=0, **k), halo(tex='suave', tam=1.9*fuerza, color=[2.6, 1.5, .5, .26], ventana=[t, t + .24], curva_t=[[t, .3], [t + .04, 1], [t + .24, 0]], pulso=0, **k)]
    return E, [luz(color=[1, .74, .36], energia=2.6*fuerza, alcance=3.8, ventana=[t, t + .26], curva_t=[[t, .3], [t + .04, 1], [t + .26, 0]], **k)], HL

def juntar(*g): return dict(emisores=[x for q in g for x in q[0]], luces=[x for q in g for x in q[1]], halos=[x for q in g for x in q[2]])


# ------------------------------------------------------------------------------ la mirada: luz blanca con estela, que ataca en rojo
BLANCO, ATAQUE = np.array([1.0, .98, .94]), np.array(eval(os.environ.get('LEON_ATAQUE', '(1.0, .018, .030)')))
class Mirada:
    """Cada ojo deja una cinta de luz: los puntos por donde pasó, empujados hacia atrás y hacia arriba, que corren por encima de la
    melena (nunca por dentro) y se afinan. El tamaño de las piezas Ojo, Furia y Parpado del clip manda el brillo y el color."""
    N = 96; MEL = ((0, .40), (.22, .60), (.41, .84), (.65, 1.07), (.93, 1.21), (1.27, 1.26), (1.6, 1.16), (3.0, 1.10))          # radio de la melena detrás del ojo
    def __init__(s, toma, sim): s.sim = sim; ix = {n['name']: i for i, n in enumerate(toma.nodos)}; s.cab = ix['Cabeza']; s.o = [(sg, ix['Ojo' + l], ix['Furia' + l], ix['Parpado' + l]) for l, sg in (('D', 1), ('I', -1))]
    @staticmethod
    def _m(sim, t):
        k = t*sim.fps*2; a = math.floor(k); return sim.mundo(a/(sim.fps*2)), sim.mundo((a + 1)/(sim.fps*2)), k - a
    def _nodo(s, i, t): a, b, f = s._m(s.sim, t); return a[i]*(1 - f) + b[i]*f
    def en(s, t):
        """Sprites y luces de este instante."""
        P = {k: [] for k in ('pos', 'tam', 'rot', 'tex', 'col', 'add', 'suave', 'dir', 'estira')}; L = []; H = s._nodo(s.cab, t); Hi = np.linalg.inv(H)
        vel = float(np.linalg.norm((s._nodo(s.cab, t) - s._nodo(s.cab, t - .05))[:3, 3]))/.05
        def pon(p, tam, col, add, tex='suave', su=.02): P['pos'].append(p); P['tam'].append(tam); P['rot'].append(0.0); P['tex'].append(vfx.TEX[tex]); P['col'].append(col); P['add'].append(add); P['suave'].append(su); P['dir'].append(np.zeros(3)); P['estira'].append(1.0)
        for sg, io, ifu, ipa in s.o:
            e = lambda m, i: float(np.linalg.norm(m[:3, 0]))
            mo = s._nodo(io, t); fu = min(1.25, e(s._nodo(ifu, t), 0)); fu = 0 if fu < .02 else fu; pa = float(np.linalg.norm(s._nodo(ipa, t)[:3, 1])); lu = min(1.2, e(mo, 0))*(1 - suave((pa - .15)/.6)); f = min(1, fu)
            if lu < .02 and fu < .02: continue
            brillo = lu*(1 + .55*fu); dura = min((.62 + .16*f), 2.4/max(vel, .1)); esq = np.array([sg*.105, .022, -.022]); cen = (mo @ np.array([sg*.036, .002, .070, 1.0]))[:3]
            f2 = suave(f*1.15); col = BLANCO*(1 - f2) + ATAQUE*f2; pasoa = 1/s.N
            for j in range(s.N, -1, -1):
                a = j/s.N; ed = a*dura; mh = s._nodo(io, t - ed); R = mh[:3, :3]/max(1e-6, e(mh, 0)); p = mh[:3, 3] + R @ esq + s._nodo(s.cab, t - ed)[:3, :3] @ (np.array([sg*.42, .58 + .16*f, -1.0])*(1.55 + .85*f)*ed) + np.array([0, .5*ed*ed, 0])
                q = (Hi @ np.append(p, 1))[:3] - np.array([0, .06, 0]); d = .30 - q[2]; r = math.hypot(q[0], q[1]); on = math.sin(11*t - 9*a + sg*.8)*a; Rm = float(np.interp(d, *zip(*s.MEL))) + .030*on
                if d > 0 and r < Rm: k = Rm/max(r, 1e-3); q[0], q[1] = q[0]*k, q[1]*k
                q[1] += .055*on; p = H[:3, :3] @ (q + np.array([0, .06, 0])) + H[:3, 3]; g = (.066 + .040*f)*(1 - a)**.80*(.22 + .78*suave(a/.16)) + .003; af = (1 - a)**1.7; hot = max(0, 1 - a/.22)*f2
                pon(p, g*4.2, [*(col*(1.3 + .7*f2)), .030*af*brillo], True); pon(p, g*1.75, [*col, min(1, .55*af*lu)], False); pon(p, g*.95, [*(col*(1 - .6*hot) + np.array([1, .80, .72])*.6*hot)*(1.6 - .3*f2), .13*af*brillo], True)
            pon(cen, .30 + .26*fu, [*(col*(1.4 + .6*f2)), .12*brillo + .08*fu], True, su=.10); pon(cen, .75 + .75*fu, [*(col*1.3), .05*brillo + .06*fu], True, su=.25)
            pon(cen, (.62 + .80*fu)*(1 + .10*math.sin(17*t + sg)), [*(col*2.0), .06*lu + .20*fu], True, tex='destello', su=.08)
            L.append((cen + H[:3, :3] @ np.array([sg*.10, .02, .16]), col, (.22 + .75*fu)*lu, .9 + .7*fu))
        return {k: np.array(v, float) for k, v in P.items()}, L

def con_mirada(P, q):
    """Suma los sprites de la mirada a los de la toma."""
    if not len(q['pos']): return P
    out = {k: (np.concatenate([np.asarray(P[k], float).reshape(len(P['pos']), *np.shape(q[k])[1:]), q[k]]) if P is not None and len(P['pos']) else q[k]) for k in q}; out['add'] = out['add'].astype(bool); return out


# ------------------------------------------------------------------------------ las tomas
def sol_a(g, d=0): return 180 + math.degrees(g) + d         # el sol "d" grados a la izquierda de lo que mira la cámara
def cama(t, T, a, b, f=suave): u = f(t/T); return dict(giro=mz(a[0], b[0], u), altura=mz(a[1], b[1], u), distancia=mz(a[2], b[2], u), foco=np.array(a[3], float)*(1 - u) + np.array(b[3], float)*u)
def lin(u): return min(1.0, max(0.0, u))
def temblor(t, t0, dur, amp):
    k = (t - t0)/dur; return amp*(1 - k)**2*np.array([math.sin(t*71), math.sin(t*89 + 1), math.sin(t*63 + 2)]) if 0 <= k < 1 else np.zeros(3)

def t_quieto():
    return dict(dur=4.0, etq='quieto', titulo=True, tramos=[(0, 'Idle_loop', 0)], amb=alba(sol_a(-.46, 7), 8, -64), cam=lambda t: cama(t, 4.0, (-.98, .015, 9.0, (0, 1.95, .35)), (-.46, .05, 11.2, (.10, 2.30, 0)), lambda u: suave(.12 + .88*lin(u))), defs=juntar(comunes()))

def t_atras():
    a, L, h = comunes(26); return dict(dur=4.4, etq='lomo, ancas y cola', tramos=[(0, 'Idle_loop', 3.0)], amb=alba(sol_a(2.95, 24), 7, 118), cam=lambda t: cama(t, 4.4, (2.02, .36, 9.0, (.0, 1.75, -.55)), (3.62, .20, 7.6, (.0, 1.72, -.95)), lambda u: suave(.06 + .94*lin(u))), defs=juntar((a, L, h)))

def t_vigila():
    return dict(dur=3.3, etq='vigila', tramos=[(0, 'Vigilar_loop', 2.0)], amb=alba(sol_a(-.30, -13), 6, -50), cam=lambda t: cama(t, 3.2, (-.36, .02, 5.7, (.10, 2.40, 1.1)), (-.22, .03, 5.0, (.06, 2.44, 1.15)), lin), defs=juntar(comunes(26)))

def t_sacude():
    a, L, h = comunes(); a += [emisor(nombre='polvo_oro', nodo='Cuello', ventana=[.42, 1.75], cantidad=70, vida=1.0, forma='superficie', radio=1.05, vel_radial=[.6, 2.2], vel_tangente=[-1.5, 1.5], vel=[0, .4], grav=[0, -.8, 0], amort=1.6, tex='destello', tam=[.05, .13], rampa=ORO, giro=[-2, 2])]
    return dict(dur=2.4, etq='sacude la melena', tramos=[(0, 'Sacudir_melena', 0)], amb=alba(sol_a(-.62, 14), 7, -70), cam=lambda t: cama(t, 2.4, (-.70, .04, 9.0, (.0, 1.95, .45)), (-.58, .05, 8.5, (.0, 2.0, .5)), lin), defs=juntar((a, L, h)))

def pisadas(fases, T, dur, **k):
    E = []
    for l, f in fases.items():
        nd = {'F': 'PieFrente', 'T': 'PieTrasera'}[l[0]] + l[1]
        for i in range(-1, int(dur/T) + 1):
            t = (i + f)*T
            if 0 < t < dur: E.append(polvo(t, nd, (0, -.05, .1), **k))
    return E

def t_camina():
    T = 2*T_CAM; a, L, h = comunes()
    return dict(dur=T, etq='camina', tramos=[(0, 'Caminar_loop', 0)], lugar=lambda t: (0, 0, V_CAM*t), sigue=True, amb=alba(sol_a(-1.02, 15), 6, -96), cam=lambda t: cama(t, T, (-1.18, .055, 12.0, (0, 1.80, -.10)), (-.88, .05, 11.4, (0, 1.82, .05)), lin), defs=juntar((a + pisadas(FASE_CAM, T_CAM, T, n=4, v=(.2, .6), tam=(.18, .34), alfa=.20), L, h)))

def t_corre():
    T = 5*T_COR; a, L, h = comunes(80); a[0].update(vida=1.4, turb=.35, caja=[1.5, 1.2, 2.0]); a[1].update(cantidad=34, vida=.8)
    a += pisadas(FASE_COR, T_COR, T, n=9, v=(.5, 1.6), tam=(.35, .75), alfa=.40, dir=(0, .8, 1.0), vel=(1.2, 3.2)) + [emisor(nombre='viento', nodo='Leon_del_Alba', pos=[0, 1.6, 5.0], forma='caja', caja=[2.6, 1.5, 1.5], cantidad=22, vida=.8, vel=[.3, .6], dir=[0, 0, -1], tex='trazo', alinear=True, estira=0, tam=[.05, .09], rampa=[[0, [1.6, 1.2, .8, 0]], [.3, [1.6, 1.2, .8, .4]], [1, [1.6, 1.0, .6, 0]]])]
    return dict(dur=T, etq='corre', tramos=[(0, 'Correr_loop', 0)], lugar=lambda t: (0, 0, V_COR*t), sigue=True, amb=alba(sol_a(-1.05, 16), 6, -96), cam=lambda t: cama(t, T, (-1.44, .05, 12.4, (0, 1.72, -.10)), (-.72, .035, 11.0, (0, 1.80, .2))), defs=juntar((a, L, h)))

G1, G2 = .25 + .42, 1.20 + .42
def t_zarpazos():
    def gato(t):
        p = np.array([.0, 0, 3.05]); inc = rol = y = 0; tin = 1.0; g = math.pi
        for tg, sg in ((G1, -1), (G2, 1)):
            u = t - tg
            if u >= 0:
                p = p + np.array([sg*(.42 if tg == G1 else .75), 0, .26 if tg == G1 else .55])*sale(u/.30); y = max(y, .26*math.sin(math.pi*min(1, u/.32))); r = math.exp(-max(0, u - .08)*6)*sale(u/.06); inc -= .42*r; rol -= sg*.50*r; g += sg*.35*r
                if u < .07: tin = 2.6
        p[1] = y; return 'quieto', p, RY(g) @ RZ(rol) @ RX(inc), tin
    return dict(dur=2.8, etq='zarpazos, con cada mano', tramos=[(0, 'Idle_loop', 0), (.25, 'Zarpazo_D', 0), (1.20, 'Zarpazo_I', 0), (2.18, 'Idle_loop', 0)], gato=gato, amb=alba(sol_a(-.98, 17), 6, -84), tiembla=lambda t: temblor(t, G1, .28, .075) + temblor(t, G2, .32, .10),
                cam=lambda t: cama(t, 2.8, (-1.06, .075, 10.6, (0, 1.70, .95)), (-.94, .07, 10.2, (0, 1.70, 1.05)), lin), defs=juntar(comunes(), golpe(G1, (.10, 1.05, 2.72), (-.9, .35, .5)), golpe(G2, (-.35, 1.05, 2.95), (.9, .35, .5), 42, 1.15), ([polvo(G1 + .02, pos=(-.2, .05, 3.2), n=9, r=.3), polvo(G2 + .30, pos=(.3, .05, 3.8), n=12, r=.35, alfa=.4)], [], [])))

TS = 1.60; TGS = TS + .92
def t_salto():
    def lugar(t):
        z = -3.3 - V_ACE*(TS - t) if t < TS else -3.3; return (0, 0, z + 3.3*sum(((lambda k: k*(2 - k)*.5 + k*.5)(lin((t - TS - .46)/.46)),)))
    def gato(t):
        u = t - TGS; p = np.array([0, 0, 2.75]); inc = 0; tin = 1.0; pose = 'quieto'
        if u >= 0:
            k = lin(u/.52); p = np.array([.12*k, .85*math.sin(math.pi*k), 2.75 + 1.75*sale(k*.9)]); inc = -1.25*math.sin(math.pi*min(1, k*.85))
            if u > .52: v = u - .52; p = np.array([.12, .08*abs(math.sin(math.pi*min(1, v/.2))), 2.75 + 1.75 + .25*sale(v/.4)]); inc = -.42*(1 - suave((v - .1)/.35))
            if u < .07: tin = 2.6
        return pose, p, RY(math.pi) @ RX(inc), tin
    e, L, h = golpe(TGS, (0, .95, 2.45), (0, .5, 1), 46, 1.25)
    e += [polvo(TS + .47, pos=(0, .05, -1.0), n=16, r=.55, v=(.8, 2.0), tam=(.35, .8), alfa=.42), polvo(TGS + .02, pos=(0, .05, 1.5), n=26, r=.8, v=(1.6, 3.6), tam=(.45, 1.0), alfa=.46, vida=.95),
          emisor(nombre='onda', nodo='Leon_del_Alba', pos=[0, .04, 1.5], ventana=[TGS, TGS + .05], una_vez=True, tex='onda', plano=True, cantidad=1, vida=.5, radio=0, vel=[0, 0], tam=[6.0, 6.0], curva=[[0, .15], [.4, .75], [1, 1]], rampa=[[0, [2.4, 1.6, .6, .8]], [1, [1.8, .8, .2, 0]]])]
    return dict(dur=3.7, etq='acecha y salta', tramos=[(0, 'Acechar_loop', .55), (TS, 'Salto_de_caza', 0), (TS + 1.55, 'Idle_loop', 0)], lugar=lugar, gato=gato, amb=alba(sol_a(-1.16, 18), 6, -100), tiembla=lambda t: temblor(t, TGS, .42, .15),
                cam=lambda t: cama(t, 3.7, (-1.24, .085, 13.0, (0, 1.75, -1.2)), (-1.10, .07, 12.6, (0, 1.80, 1.25)), lambda u: suave((u - .32)/.46)), defs=juntar(comunes(), (e, L, h)))

def t_rugido():
    def gato(t):
        k = lin((t - .95)/1.35); z = 4.35 + 2.0*(k*k*(3 - 2*k)); r = suave((t - .92)/.12)*(1 - suave((t - 2.35)/.35)); return ('camina1' if .92 < t < 2.5 else 'quieto'), np.array([.55 + .012*math.sin(t*70)*r, 0, z]), RY(math.pi - .05) @ RX(.34*r + .03*math.sin(t*47)*r), 1.0
    env = [[.84, 0], [.95, 1], [2.05, .9], [2.6, 0]]
    a, L, h = comunes(); a += [emisor(nombre='estallido', nodo='Cuello', ventana=[.88, 2.15], cantidad=130, vida=1.15, forma='superficie', radio=1.1, vel_radial=[1.4, 4.2], amort=1.5, turb=.4, tex='destello', tam=[.06, .17], rampa=ORO, giro=[-2, 2]),
        emisor(nombre='soplo', nodo='FxFulgor', ventana=[.88, 2.2], sin_escala=True, radio=.18, cantidad=46, vida=.55, vel=[6, 12], dir=[0, -.03, 1], abre=20, tex='trazo', alinear=True, estira=.05, est_max=7, tam=[.10, .20], rampa=[[0, [2.8, 2.0, 1.0, 0]], [.2, [2.8, 2.0, 1.0, .55]], [1, [2.2, 1.0, .3, 0]]]),
        emisor(nombre='polvo_suelo', nodo='Leon_del_Alba', pos=[0, .06, 1.4], ventana=[.92, 2.0], tex='humo', add=False, cantidad=34, vida=.95, forma='anillo', anillo=[1.5, .05], vel_radial=[2.2, 4.6], vel=[.1, .5], amort=1.5, tam=[.4, .9], curva=CRECE, rampa=polvo_r(.30), giro=[-1, 1], suave=.25)]
    h += [halo(nodo='FxFulgor', sin_escala=True, tam=3.0, color=[2.8, 1.5, .45, .085], ventana=[.84, 2.6], curva_t=env, pulso=.12), halo(nodo='FxFulgor', sin_escala=True, tex='destello', tam=2.6, color=[3, 2.1, .9, .12], ventana=[.84, 2.6], curva_t=env, pulso=.2)]
    L += [luz(nodo='FxFulgor', sin_escala=True, pos=[0, 0, .9], color=[1, .72, .36], energia=1.25, alcance=6.5, ventana=[.84, 2.6], curva_t=env, parpadeo=.12)]
    return dict(dur=3.4, etq='rugido del alba', tramos=[(0, 'Rugido', 0), (3.2, 'Idle_loop', 0)], gato=gato, amb=alba(sol_a(-.60, 14), 8, -66), tiembla=lambda t: .05*np.interp(t, *zip(*env))*np.array([math.sin(t*77), math.sin(t*93 + 1), math.sin(t*61 + 2)]) + temblor(t, .86, .3, .09),
                cam=lambda t: cama(t, 3.4, (-.62, .010, 6.3, (.02, 2.42, 1.15)), (-.56, .045, 11.9, (.2, 2.12, 1.75)), lambda u: .05*lin(u/.36) + .95*suave((u - .335)/.25)), brillo=lambda t: 1 + .06*float(np.interp(t, *zip(*env))), defs=juntar((a, L, h)))

def t_muerte():
    a, L, h = comunes(20); a[0].update(ventana=[-9, 2.0])
    a += [polvo(T_MUE_RODILLAS, pos=(-.1, .05, 1.0), n=14, r=.55, v=(.7, 1.7), tam=(.30, .65), alfa=.34), polvo(T_MUE_CAE, pos=(-.55, .05, .2), n=30, r=1.0, v=(1.3, 3.0), tam=(.45, 1.0), alfa=.44, vida=1.0), polvo(T_MUE_CABEZA, pos=(-.6, .05, 1.9), n=10, r=.35, v=(.6, 1.5), tam=(.28, .55), alfa=.32),
          emisor(nombre='alma', nodo='Lomo', ventana=[1.9, 3.5], cantidad=90, vida=1.8, forma='caja', caja=[.7, .8, 1.5], vel=[.4, 1.3], abre=16, turb=.45, tex='destello', tam=[.06, .16], rampa=ORO, giro=[-1.5, 1.5])]
    for i in range(0, 17, 2):                              # cada rayo que toca el piso suelta un poco de luz
        t = .98 + .038*((i*7) % 17) + .72; a.append(emisor(nombre='brasa_rayo', nodo=f'Rayo{i}', sin_escala=True, ventana=[t, t + .05], una_vez=True, cantidad=6, vida=.7, radio=.10, vel=[.3, 1.1], abre=70, grav=[0, -1.2, 0], amort=1.5, tex='destello', tam=[.05, .13], rampa=ORO))
    ap = [[0, 1], [1.05, .9], [1.9, .25], [3.0, .08]]; L[0].update(curva_t=ap); h[0].update(curva_t=ap); L[1].update(curva_t=[[0, 1], [2.0, .8], [3.3, .45]]); h[1].update(curva_t=[[0, 1], [2.0, .7], [3.3, .3]])
    return dict(dur=4.1, etq='muerte', tramos=[(0, 'Muerte', 0)], amb=alba(sol_a(.80, -15), 5, 84), tiembla=lambda t: temblor(t, T_MUE_RODILLAS, .22, .05) + temblor(t, T_MUE_CAE, .38, .11), cam=lambda t: cama(t, 4.1, (.92, .085, 12.4, (-.05, 1.85, .1)), (.72, .17, 10.6, (.05, 1.05, .15)), lambda u: suave((u - .10)/.62)), defs=juntar((a, L, h)))

def t_final():
    return dict(dur=2.9, etq=None, titulo=True, tramos=[(0, 'Idle_loop', .4)], amb=alba(sol_a(-.52, 5), 9, -66), cam=lambda t: cama(t, 2.9, (-.62, -.02, 10.2, (.05, 2.25, .2)), (-.50, -.03, 9.2, (.05, 2.35, .25)), lin), apaga=.55, defs=juntar(comunes(44)))

TOMAS = [t_quieto, t_vigila, t_sacude, t_camina, t_corre, t_zarpazos, t_salto, t_rugido, t_muerte, t_final, t_atras]; ORDEN = [0, 10, 1, 2, 3, 4, 5, 6, 7, 8, 9]


# ------------------------------------------------------------------------------ dibujo
def rotulo(texto, f, col, pad=(16, 9), fondo=(20, 16, 36, 205)):
    w = int(f.getlength(texto)) + 2*pad[0]; a, d_ = f.getmetrics(); h = a + d_ + 2*pad[1]; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if fondo: d.rounded_rectangle((0, 0, w - 1, h - 1), radius=11, fill=fondo)
    d.text((pad[0], pad[1]), texto, font=f, fill=col); return np.array(im)

def rotulo2(nombre, que_hace):
    a, b = rotulo(nombre, F(FC, 36), (255, 240, 208, 255), (0, 0), None), rotulo(que_hace, F(FM, 20, 500), (236, 224, 214, 255), (0, 0), None); w, h = max(a.shape[1], b.shape[1]) + 36, a.shape[0] + b.shape[0] + 15
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=(20, 16, 36, 205)); im.alpha_composite(Image.fromarray(a), (18, 4)); im.alpha_composite(Image.fromarray(b), (18, 5 + a.shape[0])); return np.array(im)

def pegar(U, R, x, y, alfa):
    if alfa <= .003: return
    h, w = R.shape[:2]; q = U[y:y + h, x:x + w].astype(np.float32); a = R[..., 3:].astype(np.float32)/255*alfa; U[y:y + h, x:x + w] = (q*(1 - a) + R[..., :3]*a + .5).astype(np.uint8)

class Rodaje:
    def __init__(s, i):
        s.leon = Escena(RUTA); s.e = TOMAS[i](); s.toma = Toma(s.leon, s.e); s.sim = Sim(s.toma, s.e['defs'], fps=FPS); s.sim.fijar('toma'); s.st = Estudio(W, H); s.g = {}; s.mir = Mirada(s.toma, s.sim)
        s.T1, s.T2 = rotulo('León del Alba', F(FC, 66), (255, 246, 226, 255), (0, 0), None), rotulo(s.e.get('sub', 'LUZ'), F(FM, 22, 700), (255, 206, 120, 255), (0, 0), None)
        s.R = (rotulo2(s.e['etq'], s.e['des']) if s.e.get('des') else rotulo(s.e['etq'], F(FM, 25, 600), (247, 236, 214, 255))) if s.e['etq'] else None
    def cuadro(s, t):
        e = s.e; m = s.toma.pose(None, t); off = np.array(s.toma.lugar(t), float) if e.get('sigue') else np.zeros(3); Q = M4(np.eye(3), -off)
        T = [s.st.triangulos(s.leon, {i: Q @ v for i, v in m.items()}, **LUZ_JUEGO)]
        if 'gato' in e:
            pose, p, R, tin = e['gato'](t)
            if pose not in s.g: s.g[pose] = Escena(f'{GATOS}/{pose}.glb')
            g = s.g[pose]; T.append(s.st.triangulos(g, {i: M4(R, p) @ v for i, v in g.pose().items()}, tinte=tin))
        for raza, pose, Mg, tin in e['gatos'](t, s.sim) if 'gatos' in e else ():                       # varias víctimas, puestas en el mundo
            k = (raza, pose)
            if k not in s.g: s.g[k] = Escena(f'{RAIZ}/arte3d/personajes/{raza}/{pose}.glb')
            T.append(s.st.triangulos(s.g[k], {i: Q @ Mg @ v for i, v in s.g[k].pose().items()}, tinte=tin))
        P, pl = s.sim.particulas(t); q, Lm = s.mir.en(t); P = con_mirada(P, q)
        if 'extra' in e: q, lx, px = e['extra'](t, s.sim); P = con_mirada(P, q); Lm = [*Lm, *lx]; pl = [*px, *pl]
        P['pos'] = P['pos'] - off; pl = [([np.asarray(q) - off for q in esq], tx, c, ad) for esq, tx, c, ad in pl]; L = [(c - off, *r) for c, *r in [*s.sim.luces(t), *Lm]]
        cam = camara(**e['cam'](t)); tb = e['tiembla'](t) if 'tiembla' in e else 0; cam = (cam[0] + tb, *cam[1:]) if 'tiembla' in e else cam
        lu = np.array(s.toma.lugar(t)) - off; U = s.st.dibujar(T, cam, fov=30, amb=e['amb'], luces=L, particulas=P, planos=pl, corre=(off[0], off[2]), centro=(lu[0], 1.8, lu[2] + e.get('sombra', (.9, 6.4) if 'gato' in e else (0, 5.2))[0]), radio=e.get('sombra', (.9, 6.4) if 'gato' in e else (0, 5.2))[1], brillo=e['brillo'](t) if 'brillo' in e else 1.0, emblema=0 if e.get('sigue') else None)
        if e.get('titulo'): a = suave((t - .25)/.6)*(1 if e.get('apaga') else 1 - suave((t - e['dur'] + .55)/.45)); pegar(U, s.T1, W - 54 - s.T1.shape[1], 34, a); pegar(U, s.T2, W - 56 - s.T2.shape[1], 118, a)
        if s.R is not None: pegar(U, s.R, 32 if e.get('des') else 44, H - (26 if e.get('des') else 44) - s.R.shape[0], suave((t - .08)/.2)*(1 - suave((t - e['dur'] + .16)/.14)))
        if s.e is not None and e.get('apaga') and t > e['dur'] - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0, 1 - (t - e['dur'] + e['apaga'])/(e['apaga'] - 1/FPS)))
        if (e['etq'] == 'quieto' or e.get('abre')) and t < .5: U = cv2.convertScaleAbs(U, alpha=suave((t + 1/FPS)/.5))
        return U

def n_cuadros(e): return int(round(e['dur']*FPS))
def rodar(i):
    os.makedirs(OUT, exist_ok=True); r = Rodaje(i); fin = f'{OUT}/toma_{i}.mp4'; tmp = f'{OUT}/toma_{i}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(n_cuadros(r.e)): p.stdin.write(r.cuadro(k/FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, fin); print('toma', i, r.e['etq'], n_cuadros(r.e), 'cuadros', flush=True)


# ------------------------------------------------------------------------------ sonido (efectos del juego, más graves, y un fondo suave)
SR = SN.SR; _fx = {}
def fx(n, tono=1.0):
    if n not in _fx:
        _fx[n] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{RAIZ}/juego/audio/efectos/{n}.ogg', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.int16)/32768.0
    x = _fx[n]; return x if tono == 1 else np.interp(np.arange(int(len(x)/tono))*tono, np.arange(len(x)), x)
def pum(f=62, d=.22, c=.07): n = int(d*SR); return np.sin(2*np.pi*np.cumsum(f*(1 + .8*np.exp(-np.arange(n)/SR/.02)))/SR)*SN.env(n, .002, c)
def aliento(d=1.0, f=900): n = int(d*SR); return SN.banda(SN.ruido(n), 250, f)*np.sin(np.pi*np.linspace(0, 1, n))**1.6
def brillo_(d=1.6, notas=(1174.7, 1480, 1760, 2349)):
    n = int(d*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for i, f in enumerate(notas): a = int(i*.07*SR); y[a:] += (np.sin(2*np.pi*f*t[:n - a]) + .3*np.sin(2*np.pi*f*2.01*t[:n - a]))*np.exp(-t[:n - a]/.5)
    return y/len(notas)

def sonido_toma(i, y, t0):
    e = TOMAS[i](); p = lambda x, t, g: SN.poner(y, x, t0 + t, g); k = e['etq']
    if i in (0, 1, 9, 10):
        for q in np.arange(.35, e['dur'] - .6, 2.0): p(aliento(.85, 800), q, .10); p(aliento(.95, 500), q + .95, .085)
    if i == 0: p(brillo_(), .25, .10); p(fx('hab_luz', .8), .15, .22)
    if i == 1: p(fx('animal_pantera', .62), .75, .32)
    if i == 10: p(brillo_(1.6, (1480, 1760, 2349)), .5, .06); p(fx('perro_sacudir', .55), 2.0, .16)
    if i == 2: p(fx('perro_sacudir', .66), .30, .75); p(brillo_(1.2, (1760, 2349, 2637)), .7, .05); p(aliento(.5, 1100), 1.75, .16)
    if i in (3, 4):
        F_, T, g = (FASE_CAM, T_CAM, .55) if i == 3 else (FASE_COR, T_COR, 1.0); n = 0
        for c in range(5):
            for l, f in sorted(F_.items(), key=lambda q: q[1]):
                t = (c + f)*T
                if t < e['dur'] - .03: n += 1; p(fx(f'paso_piedra_{n%3 + 1}', .72 + .05*(n % 2)), t, .75*g); p(pum(58 + 4*(n % 3), .2, .05), t, .34*g + (.2 if i == 4 else 0))
        if i == 4: p(SN.soplo(e['dur'], 350, 800), 0, .30); [p(aliento(.24, 1200), (c + .30)*T, .20) for c in range(4)]
        else: p(aliento(1.0, 700), .5, .07); p(aliento(1.0, 500), 1.6, .07)
    if i == 5:
        for q, tg in enumerate((G1, G2)): p(fx('lince_rugido', .74 + .06*q), tg - .36, .42); p(SN.soplo(.20, 500, 2600), tg - .15, .60); p(fx('hab_garras', .85), tg - .05, .85); p(fx('impacto_corte', .8), tg, .9); p(pum(70, .25, .08), tg, .75); p(fx('gato_herido', 1.0 + .06*q), tg + .06, .34)
        p(fx('aterrizar'), G2 + .32, .5)
    if i == 6:
        p(fx('animal_pantera', .55), .15, .36); [p(fx(f'paso_piedra_{q%3 + 1}', .7), .10 + .5*q, .28) for q in range(3)]
        p(fx('salto', .7), TS + .46, .7); p(SN.soplo(.5, 300, 1500), TS + .46, .6); p(fx('lince_rugido', .66), TS + .42, .6); p(fx('impacto_critico', .85), TGS, .8); p(fx('impacto_contundente', .8), TGS, .9); p(pum(48, .5, .16), TGS, 1.1); p(fx('gato_herido'), TGS + .06, .36); p(fx('aterrizar', .9), TGS + .52, .6)
    if i == 7:
        p(brillo_(.9, (880, 1320, 1760)), .74, .12); p(aliento(.75, 1500), .10, .26); p(fx('jefe_rugido', .92), .84, 1.0); p(fx('animal_pantera', .50), .86, .55); p(fx('hab_luz', .75), .86, .40); p(pum(42, .9, .35), .86, 1.0); n = int(1.6*SR); p(SN.pasa(SN.ruido(n), 160)*np.sin(np.pi*np.linspace(0, 1, n))**.5, .86, .9); p(SN.soplo(1.5, 500, 1100), .9, .45)
    if i == 8:
        p(fx('monstruo_herido', .6), .04, .7); p(fx('animal_pantera', .56), .10, .55); p(fx('paso_piedra_2', .7), .38, .5); p(fx('paso_piedra_1', .7), .64, .5); p(aliento(.35, 900), .66, .16)
        p(pum(62, .35, .09), T_MUE_RODILLAS, .75); p(fx('aterrizar', .7), T_MUE_RODILLAS - .01, .6); p(fx('monstruo_muere', .60), T_MUE_RODILLAS + .10, .55)
        p(pum(46, .6, .16), T_MUE_CAE, 1.1); p(fx('aterrizar', .55), T_MUE_CAE - .01, .95); p(fx('impacto_contundente', .65), T_MUE_CAE, .42); p(pum(70, .25, .07), T_MUE_CABEZA, .5); p(fx('aterrizar', .8), T_MUE_CABEZA, .4)
        for q in range(0, 17, 2): p(brillo_(.5, (1760 + 110*(q % 7), 2640 + 90*(q % 5))), .98 + .038*((q*7) % 17) + .72, .030)
        p(aliento(.9, 520), 2.15, .15); p(aliento(1.0, 340), 2.95, .10); p(brillo_(1.6, (2349, 1760, 1480, 1174.7)), 2.75, .07)
    if i == 9: p(brillo_(1.8), .15, .10); p(fx('animal_pantera', .58), .9, .26)

def sonido(salida):
    d = [n_cuadros(TOMAS[i]())/FPS for i in ORDEN]; T = sum(d); y = np.zeros(int(round(T*SR))); t0 = 0
    for i, q in zip(ORDEN, d): sonido_toma(i, y, t0); t0 += q
    pk = np.percentile(np.abs(y), 99.9) + 1e-9; y = np.tanh(y/pk*.85)*.86
    n = len(y); t = np.arange(n)/SR; f = np.zeros(n)                                 # fondo: acorde cálido y viento
    for k, (hz, g) in enumerate(((73.4, .5), (110, .42), (146.8, .36), (220, .22), (293.7, .16), (370, .12))): f += g*np.sin(2*np.pi*hz*t + 1.5*np.sin(2*np.pi*(.07 + .013*k)*t))*(.75 + .25*np.sin(2*np.pi*(.05 + .017*k)*t + k))
    f = f*.030 + SN.pasa(SN.ruido(n), 420)*.018*(.7 + .3*np.sin(2*np.pi*.11*t)); f *= np.minimum(1, t/1.2)*np.minimum(1, (T - t)/.9); y = np.clip(y*np.minimum(1, (T - t)/.4) + f, -1, 1); SN.escribir(salida, y)

def junta(salida):
    with open(f'{OUT}/lista.txt', 'w') as f: f.writelines(f"file '{OUT}/toma_{i}.mp4'\n" for i in ORDEN)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/lista.txt', '-c', 'copy', f'{OUT}/solo.mp4'], check=True); sonido(f'{OUT}/sonido.wav')
    tmp = salida.replace('.mp4', '.tmp.mp4'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/solo.mp4', '-i', f'{OUT}/sonido.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'prueba':
        r = Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; c = 2 if len(ims) > 1 else 1; o = Image.new('RGB', (W*c, H*((len(ims) + c - 1)//c)))
        for k, q in enumerate(ims): o.paste(q, ((k % c)*W, (k//c)*H))
        os.makedirs(OUT, exist_ok=True); o.save(a[3] if len(a) > 3 else f'{OUT}/prueba_{a[1]}.jpg', quality=90)
    elif a[0] == 'junta': junta(a[1])
    else:
        for i in a: rodar(int(i))

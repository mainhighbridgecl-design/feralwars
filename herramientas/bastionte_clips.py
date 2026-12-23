"""Lo que hace Bastionte: las 30 animaciones del V3, pasadas al cuerpo nuevo, más lo que les faltaba para que esté vivo, y las dos cornadas del ataque básico.

El movimiento de cada hueso original es el mismo (se lee de arte3d/pruebas/bastionte/Bastionte_V3.glb) y los golpes caen en el mismo instante. Encima va lo
que antes no existía: respira por el pecho y la panza, mira, parpadea con párpados de verdad, mueve las cejas de piedra, abre los ollares, las losas le
traquetean cuando pega o frena, la llave y la bandera llegan tarde, y en la torre el vigía vive su propia vida (avisa primero, se agacha cuando sube el
escudo, y si Bastionte se desmaya baja a cuidarlo). Las patas se vuelven a calcular para que cada pie quede plantado justo donde lo dejaba el V3.

Uso: python3 herramientas/bastionte_clips.py [salida.glb [clip,clip]]     (por defecto juego3d/mascotas/bastionte/Bastionte_V4.glb)
"""
import json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
import bastionte as B
from bastionte import TAU, X, Y, Z

V3 = os.path.join(B.RAIZ, 'arte3d/pruebas/bastionte/Bastionte_V3.glb'); FPS = 30

# ------------------------------------------------------------------ leer el V3
def q2m(q): x, y, z, w = q; return np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])
class Viejo:
    def __init__(s, ruta=V3):
        b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; N = s.j['nodes']
        s.nom = [q['name'] for q in N]; s.pa = {c: i for i, q in enumerate(N) for c in q.get('children', [])}; s.ix = {q: i for i, q in enumerate(s.nom)}; s.huesos = [q for q in s.nom if q.startswith('Rig_')]
        s.rest = {q: s.mundo(q, {}) for q in s.huesos}; s.clips = {}
        for a in s.j['animations']:
            c = {}; T = 0
            for ch in a['channels']:
                sa = a['samplers'][ch['sampler']]; t = s.dato(sa['input'])[:, 0].astype(float); c[(s.nom[ch['target']['node']], ch['target']['path'])] = (t, s.dato(sa['output']).astype(float)); T = max(T, t[-1])
            s.clips[a['name']] = (T, c)
    def dato(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; t = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}[a['componentType']]
        return np.frombuffer(s.b, t, a['count']*c, o).reshape(a['count'], c)
    def local(s, n, X_): q = s.j['nodes'][s.ix[n]]; return [np.asarray(X_.get((n, k), q.get(k, d)), float) for k, d in (('rotation', (0, 0, 0, 1)), ('translation', (0, 0, 0)), ('scale', (1, 1, 1)))]
    def mundo(s, n, X_):
        """Giro (sin escala) y lugar en el mundo."""
        R, M, P = np.eye(3), np.eye(3), np.zeros(3); cad = []; i = s.ix[n]
        while True:
            cad.append(i)
            if i not in s.pa: break
            i = s.pa[i]
        for i in cad[::-1]: r, t, e = s.local(s.nom[i], X_); q = q2m(r/np.linalg.norm(r)); P = P + M @ t; R = R @ q; M = M @ q @ np.diag(e)
        return R, P
    def en(s, clip, t):
        T, c = s.clips[clip]; X_ = {}
        for k, (ts, v) in c.items():
            i = min(len(ts) - 1, max(1, int(np.searchsorted(ts, t)))) if len(ts) > 1 else 0
            if len(ts) == 1: X_[k] = v[0]; continue
            u = min(1, max(0, (t - ts[i - 1])/(ts[i] - ts[i - 1]))); a, b = v[i - 1], v[i]
            if k[1] == 'rotation':
                if np.dot(a, b) < 0: b = -b
                X_[k] = uni(a*(1 - u) + b*u)
            else: X_[k] = a*(1 - u) + b*u
        return X_
VIEJO = Viejo()
# el ataque básico (dos cornadas cortas, un lado y el otro) no venía en el V3: el cuerpo parte parado como en la espera y todo el golpe lo pone vida()
CORNADA, T_CORNADA = .80, .31          # cuánto dura y cuándo pega
for _q in ('cornada_1', 'cornada_2'): VIEJO.clips[_q] = (CORNADA, {k: (np.zeros(1), v[:1]) for k, (ts, v) in VIEJO.clips['idle'][1].items()})
EJES = {n: VIEJO.rest[n][0] for n in VIEJO.huesos}          # hacia dónde mira cada hueso en reposo: los mismos ejes del V3


# ------------------------------------------------------------------ ayudas de ritmo
def pul(t, a, b, c, d): return float(suave((t - a)/max(1e-6, b - a))*(1 - suave((t - c)/max(1e-6, d - c))))          # sube de a a b, baja de c a d
def guino(t, t0, c=.07, q=.03, a=.13): return pul(t, t0 - c, t0, t0 + q, t0 + q + a)
def golpe(t, t0, f=26.0, am=8.0): return 0.0 if t < t0 else math.exp(-am*(t - t0))*math.sin(f*(t - t0))          # un sacudón que se apaga
def arco(a, b):
    a, b = uni(a), uni(b); e = np.cross(a, b); s = np.linalg.norm(e); return np.eye(3) if s < 1e-7 else eje_giro(e/s, math.atan2(s, float(np.dot(a, b))))
def entre(A, Bm, u):
    """De un giro a otro, u de 0 a 1."""
    R = np.asarray(A).T @ np.asarray(Bm); c = max(-1, min(1, (np.trace(R) - 1)/2)); a = math.acos(c)
    if a < 1e-6: return np.asarray(A)
    e = np.array((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]))
    if np.linalg.norm(e) < 1e-6: w, v = np.linalg.eigh((R + R.T)/2); e = v[:, -1]
    return np.asarray(A) @ eje_giro(e, a*u)
SEG = lambda n: VIEJO.clips[n][0]
BUCLES = {'idle', 'caminar', 'correr', 'sprint', 'aturdido', 'dormir'}
# cuándo traquetean las losas (segundo, fuerza): son los golpes y pisadas del V3
SACUDE = {'cornada_1': [(T_CORNADA, .55)], 'cornada_2': [(T_CORNADA, .55)], 'cuerno_barrido': [(.55, .7)], 'cuerno_estocada': [(.47, .8)], 'embestida': [(.78, .35), (1.02, .4), (1.26, .45), (1.45, 1.3)], 'pisoton': [(.72, 1.6)], 'escudo': [(.50, .9), (1.62, .35)], 'interceptar': [(.69, 1.2)], 'recibir_golpe': [(.12, 1.2)], 'ko': [(.98, 1.5)],
          'levantarse': [(1.30, .5)], 'victoria': [(.45, .5), (1.10, .9)], 'salto': [(.78, 1.1)], 'recuperar_aturdimiento': [(.14, .4), (.34, .4)], 'alegria': [(.70, .5), (1.52, .5)], 'enojo': [(.42, .5), (1.05, .7)], 'sorpresa': [(.64, .8)], 'caminar': [(.12, .16), (.42, .16), (.72, .16), (1.02, .16)]}

# ------------------------------------------------------------------ lo que hace cada animación, encima del V3
def vida(c, t, T):
    """Grados y ganas. ojo: (arriba, abajo) 1 = abierto, abajo < 0 = sonríe · ladeo > 0 enojo · ceja (altura, enojo) · mira (lado, arriba) · nar: ollares ·
    boca: grados de más · len: cuánto saca la lengua · cab/cue/pec/gru: giro de más (cabecea, gira, ladea) · tor: corrimiento del cuerpo con los pies quietos ·
    inf: cuánto hincha el pecho · abre: losas separadas del cuerpo · ore: (derecha, izquierda) hacia atrás."""
    s = math.sin; w = TAU/T; g = guino; v = dict(ojo=[1.0, 1.0], ladeo=0.0, ceja=[0.0, 0.0], cejaR=0.0, mira=[0.0, 0.0], nar=0.0, boca=0.0, len=0.0, lado=0.0, cab=[0, 0, 0], cue=[0, 0, 0], pec=[0, 0, 0], gru=[0, 0, 0], tor=[0, 0, 0], inf=None, abre=0.0, ore=[0.0, 0.0], cola=[0, 0])
    if c == 'idle':
        r = .5 - .5*math.cos(w*t); v.update(inf=r, nar=.35*r, cab=[1.6*s(w*t + .6), 3.2*s(w*t), 1.1*s(w*t + 2)], tor=[.009*s(w*t), 0, 0], pec=[0, 0, -.8*s(w*t)], gru=[0, 0, .8*s(w*t)]); v['mira'] = [.20*pul(t, .35, .45, 1.22, 1.32) - .16*pul(t, 1.75, 1.85, 2.55, 2.65), .10*pul(t, 1.75, 1.85, 2.55, 2.65)]; v['ore'] = [14*pul(t, 2.04, 2.12, 2.16, 2.30), 9*pul(t, .70, .78, .82, .96)]; v['ceja'] = [.18*pul(t, 1.7, 1.9, 2.5, 2.7), 0]
    elif c == 'vigilancia':
        a = pul(t, .10, .35, 2.1, 2.4); mm = curva([(0, 0), (.22, -.50), (.80, -.30), (1.02, .55), (1.62, .35), (T, 0)], t); v.update(ojo=[1 + .15*a - .0*t, 1 + .06*a], ceja=[.55*a, .25*a], mira=[mm, .06*a], nar=.5*pul(t, .4, .55, .8, 1.0) + .5*pul(t, 1.3, 1.45, 1.7, 1.9), ore=[-10*a + 8*g(t, 1.2), -10*a + 8*g(t, .6)], cue=[-3*a, 0, 0], inf=.6*a)
    elif c == 'caminar': v.update(cab=[1.5*s(2*w*t + .8), -2.5*s(w*t), 0], pec=[0, 3.6*s(w*t), 1.6*s(w*t + .4)], gru=[0, -3.6*s(w*t), -1.6*s(w*t + .4)], mira=[.10*s(w*t), 0], nar=.2, ojo=[1 - g(t, .96), 1.0], inf=.4 + .3*s(2*w*t))
    elif c in ('correr', 'sprint'):
        k = c == 'sprint'; v.update(ojo=[.80 if k else .94, .72 if k else .86], ladeo=.16 if k else .04, ceja=[-.10 if k else .15, .45 if k else .10], nar=.7 + .3*s(w*t), boca=3 if k else 11 + 3*s(w*t), len=0 if k else .96, lado=.45*s(w*t + 1), pec=[4*s(w*t), 0, 0], gru=[-5*s(w*t + .5), 0, 0], ore=[10, 10], inf=.5 + .5*s(w*t), cab=[-2 if k else -4, 0, 1.5*s(w*t)])
    elif c in ('cornada_1', 'cornada_2'):          # baja la nariz hacia un costado y engancha para arriba, con todo el cuello; el cuerpo empuja sin despegar los pies
        q = 1 if c == 'cornada_1' else -1; h = T_CORNADA; a = pul(t, .03, .16, .44, .72); K = lambda *k: curva([(0, 0), *k, (T, 0)], t)
        v.update(ojo=[1 - .24*a - .72*g(t, h + .02, .04, .03, .10), 1 - .28*a], ladeo=.28*a, ceja=[-.30*a, .85*a], nar=.9*a, boca=5*pul(t, .22, .30, .38, .60), inf=.7*pul(t, .02, .18, .24, .36), ore=[7*a, 7*a], mira=[.22*q*pul(t, .20, .30, .40, .60), .10*pul(t, .20, .30, .40, .60)],
            cue=[K((.18, 15), (h, -13), (.42, -10), (.60, -2)), q*K((.18, -13), (h, 13), (.44, 9), (.62, 1)), q*K((.18, 9), (h, -10), (.46, -5))], cab=[K((.18, 15), (h, -16), (.42, -11), (.60, 1)), q*K((.18, -9), (h, 12), (.44, 7)), q*K((.18, 12), (h, -16), (.46, -6))],
            tor=[q*K((.18, -.020), (h, .026), (.50, .006)), K((.18, -.016), (h, .010), (.50, 0)), K((.18, -.055), (h, .140), (.42, .112), (.62, .020))], pec=[K((.18, 5), (h, -7), (.52, -1)), q*K((.18, -6), (h, 7), (.50, 1)), 0], gru=[K((.18, -4), (h, 5), (.52, 0)), q*K((.18, 4), (h, -5), (.50, 0)), 0])
    elif c == 'cuerno_barrido':
        a = pul(t, .05, .28, .60, 1.05); v.update(ojo=[1 - .26*a - .75*g(t, .58, .05, .04, .12), 1 - .30*a], ladeo=.30*a, ceja=[-.35*a, .9*a], mira=[curva([(0, 0), (.25, .45), (.45, -.35), (.7, -.45), (1.1, 0), (T, 0)], t), 0], nar=.9*a, boca=5*pul(t, .42, .52, .62, .85), pec=[0, curva([(0, 0), (.30, 7), (.55, -9), (.85, -3), (T, 0)], t), 0], gru=[0, curva([(0, 0), (.25, -4), (.55, 6), (.9, 1), (T, 0)], t), 0], inf=.8*pul(t, .05, .32, .44, .60))
    elif c == 'cuerno_estocada':
        a = pul(t, .05, .26, .52, .95); v.update(ojo=[1 - .28*a - .72*g(t, .49, .04, .04, .12), 1 - .30*a], ladeo=.30*a, ceja=[-.35*a, .9*a], nar=.9*a, boca=6*pul(t, .36, .46, .55, .8), pec=[curva([(0, 0), (.28, 5), (.47, -7), (.75, -1), (T, 0)], t), 0, 0], gru=[curva([(0, 0), (.25, -4), (.47, 5), (.8, 0), (T, 0)], t), 0, 0], inf=.8*pul(t, .05, .30, .38, .55))
    elif c == 'embestida':
        a = pul(t, .06, .30, 1.42, 1.95); pi = pul(t, 1.40, 1.45, 1.50, 1.66); v.update(ojo=[1 - .44*a - .56*pi, 1 - .34*a - .3*pi], ladeo=.40*a, ceja=[-.40*a, 1.0*a], nar=1.0*a, ore=[12*a, 12*a], inf=.9*pul(t, .05, .38, .55, .75), pec=[curva([(0, 0), (.42, 6), (.70, -3), (1.35, 2), (1.45, -8), (1.75, 0), (T, 0)], t), 0, 0], gru=[curva([(0, 0), (.42, -6), (.70, 5), (1.35, 0), (1.45, 7), (1.75, 0), (T, 0)], t), 0, 0], cab=[0, 7*golpe(t, 1.60, 21, 4.5), 5*golpe(t, 1.62, 21, 4.5)], boca=7*pul(t, 1.44, 1.52, 1.62, 1.85))
        if t > 1.7: v['ojo'][0] -= .8*g(t, 2.08)
    elif c == 'pisoton':
        a = pul(t, .06, .34, .66, 1.05); pi = pul(t, .68, .73, .80, .98); v.update(ojo=[1 + .16*pul(t, .15, .35, .55, .68) - .85*pi, 1 - .55*pi], ladeo=.24*a, ceja=[.35*pul(t, .1, .35, .55, .68) - .45*pi, .7*a], nar=.8*a, boca=13*pul(t, .30, .48, .66, .78), len=.25*pul(t, .30, .48, .66, .78), inf=.9*pul(t, .05, .40, .62, .74), pec=[curva([(0, 0), (.45, -5), (.72, 9), (1.0, -1), (T, 0)], t), 0, 0], cab=[curva([(0, 0), (.45, -4), (.73, 7), (.95, -2), (T, 0)], t), 0, 0])
    elif c == 'provocacion':
        ai = pul(t, .05, .42, .52, .64); r = pul(t, .56, .68, 1.28, 1.50); v.update(ojo=[1 - .10*ai - .30*r, 1 - .30*r], ladeo=.34*r, ceja=[.25*ai - .30*r, .95*r], nar=.9*ai + .7*r, inf=1.25*ai + .25*r, boca=-2*ai + 24*r + 1.8*r*s(t*46), len=.42*r, cab=[1.2*r*s(t*46), 2.0*r*s(t*23), 0], ore=[-8*r + 5*r*s(t*30), -8*r + 5*r*s(t*30 + 1)], pec=[-4*ai + 2*r, 0, 0], abre=.35*r*(.6 + .4*s(t*40)))
        if t > 1.5: v['ojo'][0] -= .9*g(t, 1.74)
    elif c == 'escudo':
        a = pul(t, .10, .42, 1.58, 1.88); v.update(ojo=[1 - .40*a - .40*g(t, .52, .05, .04, .14), 1 - .34*a], ladeo=.34*a, ceja=[-.25*a, .85*a], nar=.8*pul(t, .1, .3, .5, .7), inf=.9*pul(t, .05, .34, .48, .62) + .25*a, abre=1.0*pul(t, .20, .42, .47, .53) + .30*pul(t, 1.55, 1.68, 1.72, 1.90), pec=[2*a, 0, 0], ore=[9*a, 9*a], tor=[.0035*a*s(t*31)*pul(t, .5, .6, 1.3, 1.6), 0, 0])
    elif c == 'interceptar':
        a = pul(t, .04, .20, .85, 1.25); pi = pul(t, .66, .70, .76, .92); v.update(ojo=[1 + .12*pul(t, .1, .3, .5, .64) - .60*pi - .16*a, 1 - .24*a - .3*pi], ladeo=.26*a, ceja=[.20*pul(t, .1, .3, .5, .64) - .35*pi, .8*a], nar=.8*a, boca=9*pul(t, .28, .40, .60, .74), pec=[curva([(0, 0), (.30, -4), (.69, 8), (.95, 0), (T, 0)], t), 0, 0], abre=.5*pul(t, .36, .50, .62, .69), ore=[8*a, 8*a])
    elif c == 'recibir_golpe': k = pul(t, .04, .12, .28, .55); v.update(ladeo=-.24*k, ceja=[.10*k, -.9*k], boca=11*pul(t, .06, .14, .26, .48), len=.3*pul(t, .06, .14, .26, .48), cab=[0, 7*golpe(t, .12, 24, 8), 6*golpe(t, .12, 24, 8)], ore=[16*k, 16*k], nar=.6*k)
    elif c == 'ko': k = suave((t - .10)/.5); f = pul(t, .94, .98, 1.05, 1.22); v.update(ladeo=-.20*k, ceja=[.15*k, -.95*k], boca=6*k + 8*f + 5*suave((t - 1.0)/.3), len=.15 + .85*suave((t - 1.0)/.3) if t > 1.0 else .15*k, lado=.6*suave((t - 1.0)/.3), ore=[12*k, 18*k], cab=[5*golpe(t, .98, 22, 8), curva([(0, 0), (.80, 0), (1.12, -11), (1.22, -7), (1.34, -10), (T, -10)], t), 0], cue=[0, curva([(0, 0), (.80, 0), (1.10, -9), (1.20, -7), (1.32, -9), (T, -9)], t), 0], inf=.6*pul(t, 1.15, 1.35, 1.40, T + .2))
    elif c == 'levantarse': k = 1 - suave((t - .55)/.7); v.update(ladeo=-.20*k, ceja=[.15*k, -.95*k], boca=11*(1 - suave((t - .15)/.35)), len=1 - suave((t - .02)/.32), lado=.6*(1 - suave(t/.4)), ore=[12*k, 18*k], cab=[0, 6*golpe(t, 1.34, 24, 5) - 10*(1 - suave((t - .18)/.40)), 7*golpe(t, 1.34, 24, 5)], cue=[0, -9*(1 - suave((t - .22)/.42)), 0], nar=.6*pul(t, .5, .8, 1.1, 1.4), inf=.8*pul(t, .15, .5, .8, 1.1))
    elif c == 'olfatear': n = pul(t, .30, .42, .46, .56) + pul(t, .58, .66, .70, .78) + pul(t, .80, .88, .94, 1.06); v.update(ojo=[.82 - .75*g(t, 1.28), .95], mira=[.12*s(t*5), -.42*pul(t, .15, .4, 1.1, 1.4)], nar=1.15*n, cab=[2.5*n, 2.0*s(t*9)*pul(t, .3, .45, .95, 1.1), 0], ore=[-9*pul(t, .2, .4, 1.0, 1.3), -9*pul(t, .2, .4, 1.0, 1.3)], ceja=[.25*pul(t, .2, .4, 1.1, 1.4), 0], inf=.5*n)
    elif c == 'recoger': a = pul(t, .10, .32, .66, .95); v.update(ojo=[1 - .20*a - .75*g(t, .60), 1.0], mira=[0, -.45*a], boca=13*pul(t, .34, .48, .56, .66), len=.55*pul(t, .36, .50, .56, .68), nar=.5*a, ore=[-7*a, -7*a], ceja=[.2*a, 0], cab=[0, 0, 4*pul(t, .5, .6, .7, .9)])
    elif c == 'victoria': k = pul(t, .16, .38, .92, 1.08) + .8*pul(t, 1.22, 1.42, 1.80, 2.08); v.update(ojo=[1 - .10*k, 1 - 1.16*k], ceja=[.60*k, 0], boca=10*k, len=.40*k, nar=.5*k, inf=.9*pul(t, .05, .4, .8, 1.05), ore=[-10*k, -10*k], cab=[-3*k, 0, 4*k*s(t*9)], abre=.4*pul(t, .30, .45, .85, 1.08))
    elif c == 'salto': v.update(ojo=[1 + .20*pul(t, .24, .40, .66, .78) - .7*pul(t, .76, .81, .86, 1.0), 1 - .35*pul(t, .76, .81, .86, 1.0)], ceja=[.7*pul(t, .24, .40, .66, .78) - .2*pul(t, .76, .81, .9, 1.05), 0], boca=11*pul(t, .26, .42, .66, .80), len=.3*pul(t, .26, .42, .66, .80), pec=[curva([(0, 0), (.24, 5), (.42, -6), (.66, 3), (.79, 8), (1.0, 0), (T, 0)], t), 0, 0], gru=[curva([(0, 0), (.24, -4), (.42, 6), (.66, -3), (.79, -6), (1.0, 0), (T, 0)], t), 0, 0], mira=[0, .25*pul(t, .2, .35, .5, .62) - .3*pul(t, .55, .66, .78, .9)], nar=.6*pul(t, .05, .2, .8, 1.0), abre=.45*pul(t, .34, .50, .70, .78))
    elif c == 'aturdido': v.update(ladeo=-.10, ceja=[.10 + .12*s(w*t), -.55], cejaR=.35*s(2*w*t), mira=[.40*math.cos(2*w*t), .32*s(2*w*t)], boca=9 + 2*s(2*w*t), len=.92, lado=.75, ore=[16 + 8*s(w*t), 16 - 8*s(w*t)], nar=.2, inf=.5 + .5*s(2*w*t))
    elif c == 'recuperar_aturdimiento': k = 1 - suave((t - .10)/.45); v.update(ladeo=-.10*k, ceja=[.10*k + .35*pul(t, .62, .74, .85, 1.0), -.55*k], mira=[.40*k*math.cos(5*t), .32*k*s(5*t)], boca=9*k, len=.92*(1 - suave(t/.22)), lado=.75*(1 - suave(t/.22)), ore=[16*k + 14*golpe(t, .12, 30, 4), 16*k - 14*golpe(t, .12, 30, 4)]); v['ojo'][0] = 1 - .7*g(t, .80)
    elif c == 'alegria': k = pul(t, .12, .32, 1.55, 1.85); v.update(ojo=[1 - .08*k, 1 - 1.18*k], ceja=[.70*k, -.12*k], boca=8*k + 2*k*s(t*19), len=.55*k, lado=.25*s(t*9)*k, ore=[-9*k + 8*s(t*17)*k, -9*k - 8*s(t*17)*k], gru=[0, 9*k*s(t*15.7), 0], pec=[0, -5*k*s(t*15.7), 0], cab=[-3*k, 0, 5*k*s(t*7.8)], inf=.6*k)
    elif c == 'enojo': k = pul(t, .10, .32, 1.55, 1.85); b = pul(t, .30, .42, .52, .74) + pul(t, .94, 1.05, 1.15, 1.40); v.update(ojo=[1 - .46*k, 1 - .34*k], ladeo=.42*k, ceja=[-.50*k, 1.0*k], nar=.45*k + .75*b, boca=2*k, inf=.9*pul(t, .10, .30, .36, .48) + .9*pul(t, .70, .96, 1.0, 1.12), ore=[10*k, 10*k], cab=[3*b, 1.6*k*s(t*26), 0], abre=.35*b)
    elif c == 'miedo': k = pul(t, .05, .22, 1.62, 1.92); v.update(ojo=[1 + .22*k - .95*g(t, .98, .05, .02, .08), 1 + .10*k], ladeo=-.22*k, ceja=[.55*k, -1.0*k], mira=[.14*k*s(t*21) - .20*k, .05*k], boca=4*k + 1.6*k*s(t*52), nar=.5*k, tor=[.0052*k*s(t*58), 0, 0], ore=[14*k, 14*k], inf=.4 + .4*s(t*14)*k, cab=[0, 1.2*k*s(t*55), 0], abre=.10*k*(1 + s(t*60)))
    elif c == 'tristeza': k = pul(t, .15, .55, 1.55, 2.0); v.update(ojo=[1 - .12*k - .60*g(t, 1.18, .18, .10, .26), 1 - .10*k], ladeo=-.34*k, ceja=[.25*k, -1.0*k], mira=[.05*k, -.36*k], inf=1.0*pul(t, .55, .88, .95, 1.35), nar=.7*pul(t, .55, .85, .95, 1.3), ore=[16*k, 16*k], boca=2*pul(t, .9, 1.05, 1.2, 1.4), cab=[1.5*k, 0, 2*k*s(t*2.8)])
    elif c == 'curiosidad': k = pul(t, .15, .42, 1.50, 1.85); v.update(ojo=[1 + .12*k - g(t, .92), 1.04], ceja=[.40*k, 0], cejaR=.75*k, mira=[.30*k*s(w*t), .10*k], nar=.8*(pul(t, .5, .6, .66, .78) + pul(t, 1.08, 1.18, 1.24, 1.36)), ore=[-12*k, 6*k*s(t*6)], cue=[-3*k, 0, 0], boca=1.5*k)
    elif c == 'sorpresa': k = pul(t, .12, .24, .82, 1.20); v.update(ojo=[1 - g(t, .10, .06, .02, .08) + .26*k, 1 + .12*k], ceja=[1.0*k, -.20*k], boca=13*pul(t, .14, .26, .70, 1.0), len=.15*k, mira=[0, .10*k], ore=[-12*k, -12*k], nar=.6*k, inf=.8*pul(t, .08, .22, .5, .9), abre=.9*pul(t, .14, .22, .44, .64))
    elif c == 'dormir': r = .5 - .5*math.cos(w*t); v.update(ojo=[-.02, -.02], ceja=[-.10, -.10], inf=1.1*r, nar=.5*r, boca=2.5 + 2.5*r, ore=[8 + 12*pul(t, 2.08, 2.16, 2.20, 2.36), 10], len=.10)
    elif c == 'afecto': k = pul(t, .25, .52, 1.42, 1.75); v.update(ojo=[1 - .35*k, 1 - .95*k], ceja=[.40*k, -.25*k], boca=2*k, cab=[0, 3*k*s(t*7), 6*k*s(t*7 + .8)], gru=[0, 7*k*s(t*14), 0], ore=[8*k*s(t*8), -8*k*s(t*8)], nar=.5*pul(t, .45, .55, .65, .85) + .5*pul(t, 1.2, 1.3, 1.4, 1.6), inf=.7*pul(t, .5, .8, 1.0, 1.4))
    elif c == 'despertar': bo = pul(t, .34, .52, .74, .96); v.update(ojo=[-.8*g(t, 1.20), 0], ceja=[.55*bo, -.35*bo], boca=17*bo, len=.50*bo, nar=.7*bo, inf=1.2*pul(t, .28, .55, .66, .98), ore=[10*bo + 12*golpe(t, .98, 26, 6), 10*bo - 12*golpe(t, .98, 26, 6)], cab=[0, 3*golpe(t, .98, 26, 5), 3*golpe(t, .98, 26, 5)])
    return v

def ojo_v3(c, t): return float(VIEJO.en(c, t).get(('Rig_Parpadeo_1', 'scale'), (1, 1, 1))[1])


# ------------------------------------------------------------------ el vigía
def vigia(c, t, T, W):
    """Qué hace el pajarito: lugar (sobre el nido, en bloques), cuerpo y cabeza (grados), alas (abiertas 0 a 1, aleteo en grados). mundo = va volando."""
    s = math.sin; w = TAU/T; p = dict(l=[0, 0, 0], c=[0, 0, 0], h=[0, 0, 0], ala=0.0, al=0.0, cola=0.0, mundo=None, sq=1.0)
    paso = lambda K: curva([(a, b) for a, b in K], t)
    def saltos(K):          # los pájaros miran a tirones: quieto, y de golpe a otro lado
        x = K[0][1]
        for a, b in K[1:]: x = x + (b - x)*suave((t - a)/.07)
        return x
    ale = lambda f=11.0, a=46: a*s(TAU*f*t)
    if c == 'idle': p['h'] = [saltos([(0, 0), (.50, 8), (1.15, -6), (1.9, 16), (2.62, 0)]), saltos([(0, 0), (.30, 42), (.95, -38), (1.55, -10), (2.05, 28), (2.60, 0)]), saltos([(0, 0), (.62, 14), (1.2, 0), (1.95, -12), (2.62, 0)])]; p['cola'] = 16*(guino(t, .98) + guino(t, 2.10)); p['l'][1] = .012*guino(t, 1.56, .06, .01, .08)
    elif c == 'vigilancia': k = pul(t, .03, .10, 2.1, 2.35); p['h'] = [-6*k, saltos([(0, 0), (.06, -62), (.86, 66), (1.70, 20), (2.15, 0)]), 0]; p['c'] = [-8*k, saltos([(0, 0), (.12, -26), (.92, 30), (2.1, 0)]), 0]; p['l'][1] = .020*k; p['cola'] = 20*k; p['ala'] = .35*guino(t, .10, .05, .02, .12) + .35*guino(t, .90, .05, .02, .12)
    elif c == 'caminar': p['h'] = [-3*s(2*w*t), saltos([(0, -8), (.22, 26), (.70, -30), (1.10, -8)]), 0]; p['c'] = [2*s(2*w*t + 1), 0, 4*s(w*t)]
    elif c in ('correr', 'sprint'): k = 1.0 if c == 'sprint' else .6; p.update(ala=.30*k + .10*s(w*t), al=12*s(w*t*(2 if c == 'correr' else 2)), cola=14*k); p['c'] = [18*k + 5*s(w*t), 0, 5*s(w*t + 1)]; p['h'] = [-16*k - 4*s(w*t), 0, 0]; p['l'] = [0, .010 + .010*s(w*t - .9), .004]
    elif c in ('cornada_1', 'cornada_2'): h = T_CORNADA; k = pul(t, h - .04, h + .03, h + .08, h + .30); q = 1 if c == 'cornada_1' else -1; p.update(ala=.55*k, al=ale()*k, cola=18*k); p['l'] = [-.010*q*k, .026*k, 0]; p['c'] = [-10*pul(t, .04, .15, h - .05, h) + 12*k, 0, -9*q*k]; p['h'] = [-6*k, 14*q*k, 0]
    elif c in ('cuerno_barrido', 'cuerno_estocada'): h = .55 if c == 'cuerno_barrido' else .47; k = pul(t, h - .03, h + .04, h + .12, h + .40); p.update(ala=.75*k, al=ale()*k, cola=20*k); p['l'][1] = .035*k; p['c'] = [-12*pul(t, .05, .25, h - .05, h) + 16*k, 0, 0]; p['h'] = [-8*k, 18*s(t*7)*pul(t, .05, .2, h, h + .3), 0]
    elif c == 'embestida': a = pul(t, .30, .55, 1.40, 1.46); v = pul(t, 1.44, 1.54, 1.72, 2.06); p.update(ala=.22*a + 1.0*v, al=ale()*v + 6*s(t*40)*a, cola=18*a); p['c'] = [30*a - 18*v, 0, 0]; p['h'] = [-26*a, 0, 0]; p['l'] = [0, -.012*a + .150*v, .05*v]
    elif c == 'pisoton': a = pul(t, .12, .40, .62, .72); v = pul(t, .72, .84, .92, 1.24); p.update(ala=.35*a + 1.0*v, al=ale()*v, cola=16*v); p['l'][1] = .15*v - .010*a; p['c'] = [12*a, 0, 0]; p['h'] = [-14*a, saltos([(0, 0), (.95, 30), (1.25, 0)]), 0]
    elif c == 'provocacion': r = pul(t, .56, .66, 1.28, 1.46); p.update(ala=.95*r, al=18*s(t*30)*r, cola=24*r); p['l'][1] = .020*r; p['c'] = [14*r, 0, 3*r*s(t*33)]; p['h'] = [-20*pul(t, .15, .4, .5, .6) + 10*r + 3*r*s(t*40), 0, 0]
    elif c == 'escudo': k = pul(t, .30, .46, 1.60, 1.84); p['l'][1] = -.050*k; p['c'] = [10*k, 0, 0]; p['h'] = [6*k - 14*pul(t, .95, 1.05, 1.45, 1.6), saltos([(0, 0), (.85, 40), (1.22, -40), (1.60, 0)]), 0]; p['ala'] = .30*guino(t, 1.80)
    elif c == 'interceptar': v = pul(t, .38, .48, .62, .70); k = pul(t, .68, .74, 1.0, 1.25); p.update(ala=.9*v, al=ale()*v, cola=16*v); p['l'][1] = .055*v - .040*k; p['h'] = [-6*v + 8*k, saltos([(0, 0), (1.05, 26), (1.30, 0)]), 0]
    elif c == 'recibir_golpe': v = pul(t, .10, .18, .30, .56); p.update(ala=.95*v, al=ale()*v, cola=20*v); p['l'][1] = .060*v; p['h'] = [0, saltos([(0, 0), (.16, 44), (.52, 0)]), 0]; p['c'] = [-10*v, 0, 0]
    elif c == 'salto': v = pul(t, .40, .58, .84, 1.06); p.update(ala=.25*pul(t, .2, .3, .4, .45) + 1.0*v, al=ale()*v, cola=20*v); p['l'][1] = -.012*pul(t, .24, .32, .36, .42) + .11*v; p['h'] = [12*v, 0, 0]
    elif c == 'olfatear': k = pul(t, .15, .35, 1.05, 1.35); p['c'] = [20*k, 0, 0]; p['h'] = [16*k, saltos([(0, 0), (.35, 18), (.75, -22), (1.10, 0)]), 0]; p['l'] = [0, .004*k, .014*k]
    elif c == 'recoger': k = pul(t, .15, .35, .65, .90); p['c'] = [16*k, 0, 0]; p['h'] = [14*k - 16*guino(t, .82, .06, .02, .08), 10*k, 0]; p['l'][2] = .012*k
    elif c in ('victoria', 'alegria'):
        k = pul(t, .30, .48, T - .42, T - .14); u = min(1, max(0, (t - .34)/(T - .60))); a = TAU*u*(2 if c == 'alegria' else 1); h = math.sin(math.pi*u) if 0 < u < 1 else 0; p.update(ala=1.0*k, al=ale(10)*k, cola=14*k); p['l'] = [.17*math.sin(a)*h, .05*k + .15*h, .17*(math.cos(a) - 1)*.5*h]; p['c'] = [-6*k, math.degrees(a) % 360 if k > .02 else 0, 14*h]
    elif c == 'enojo': k = pul(t, .15, .32, 1.55, 1.80); b = pul(t, .36, .42, .48, .60) + pul(t, .98, 1.05, 1.12, 1.25); p.update(ala=.34*k + .5*b, al=20*b, cola=22*k); p['c'] = [12*k + 8*b, 0, 0]; p['h'] = [-6*k + 10*b, saltos([(0, 0), (.55, -24), (.90, 24), (1.5, 0)]), 0]; p['sq'] = 1 + .12*k
    elif c == 'miedo': k = pul(t, .12, .24, 1.62, 1.90); p['l'] = [.0035*k*s(t*66), -.052*k, 0]; p['h'] = [4*k, saltos([(0, 0), (.60, 34), (.95, -34), (1.35, 10), (1.7, 0)]), 0]; p['sq'] = 1 - .10*k
    elif c == 'tristeza': k = pul(t, .35, .70, 1.60, 1.95); p['c'] = [14*k, 0, 0]; p['h'] = [20*k, 0, 16*k]; p['l'] = [0, .002, .016*k]
    elif c == 'curiosidad': k = pul(t, .10, .26, 1.50, 1.80); p['h'] = [-4*k, saltos([(0, 0), (.20, 26), (1.05, -20), (1.60, 0)]), saltos([(0, 0), (.18, 30), (1.02, -30), (1.60, 0)])]; p['l'][1] = .012*k
    elif c == 'sorpresa': v = pul(t, .10, .20, .42, .72); p.update(ala=1.0*v, al=ale()*v*.8, cola=26*v); p['l'][1] = .085*v; p['h'] = [-10*v, 0, 0]; p['sq'] = 1 + .08*v
    elif c == 'dormir': r = .5 - .5*math.cos(w*t); p['h'] = [32, 58, 22]; p['l'][1] = -.018 + .003*r; p['sq'] = 1.02 + .06*r; p['c'] = [6, 0, 0]
    elif c == 'afecto': k = pul(t, .30, .50, 1.45, 1.75); p['c'] = [16*k, 0, 0]; p['h'] = [12*k + 9*k*s(t*14), 0, 14*k*s(t*7)]; p['l'] = [0, .006*k*abs(s(t*14)), .018*k]; p['ala'] = .22*k*abs(s(t*7))
    elif c == 'despertar': d = 1 - suave((t - .55)/.20); e = pul(t, .80, .94, 1.08, 1.26); p['h'] = [32*d - 14*e, 58*d, 22*d]; p['l'][1] = -.018*d + .010*e; p['sq'] = 1.02 - .02*(1 - d); p['c'] = [6*d - 8*e, 0, 0]; p.update(ala=.95*e, al=26*s(t*26)*e, cola=20*e)
    elif c in ('ko', 'levantarse', 'aturdido', 'recuperar_aturdimiento'):
        nido = lambda: (W['Torre'][1] + W['Torre'][0] @ (np.array(B.H['Vigia'][0]) - np.array(B.H['Torre'][0])), W['Torre'][0])
        if c in ('ko', 'levantarse'):          # se cae el gigante: vuela, da una vuelta y se le posa encima, a cuidarlo
            tt = t if c == 'ko' else None; fl = W['Rig_Torso'][1] + W['Rig_Torso'][0] @ LADO; mira = np.eye(3) @ ry(math.radians(-35)); N, RN = nido()
            if c == 'ko':
                u = suave((t - .42)/.34); z = suave((t - 1.16)/.34); ai = N*(1 - u) + (np.array((.02, 1.18, .10)) + .16*np.array((math.sin(t*5.2), .22*s(t*9), math.cos(t*5.2))))*u; P = ai*(1 - z) + fl*z; R = entre(RN, mira, u); vu = pul(t, .40, .50, 1.40, 1.52); p['h'] = [14*z + 10*u, saltos([(0, 0), (.30, 30), (1.52, -14)]), 12*z]
            else:
                z = 1 - suave((t - .52)/.26); u = 1 - suave((t - 1.18)/.36); ai = N*(1 - u) + (np.array((.02, 1.22, .06)) + .13*np.array((math.sin(t*5.2), .22*s(t*9), math.cos(t*5.2))))*u; P = ai*(1 - z) + fl*z; R = entre(RN, mira, max(u, z)); vu = pul(t, .50, .60, 1.44, 1.60); p['h'] = [14*z, saltos([(0, -14), (.24, 22), (.44, -10), (1.6, 0)]), 12*z]; p['ala'] = .3*guino(t, .30)
            p.update(ala=max(p['ala'], vu), al=ale()*vu, cola=14*vu, mundo=(P, R))
        else:          # mareado también: da vueltas sobre la cabeza
            C_ = W['Rig_Cabeza'][1] + V(0, .56, .16); N, RN = nido(); a = 2*TAU*t/SEG('aturdido'); q = 1.0 if c == 'aturdido' else 1 - suave((t - .20)/.42); P = C_ + V(.27*math.sin(a), .045*s(2*a + .7), .27*math.cos(a)); R = ry(a + math.pi/2) @ rz(-.35) @ rx(.10*s(a*2)); P = P*q + N*(1 - q); R = entre(RN, R, q); vu = 1.0 if c == 'aturdido' else 1 - suave((t - .56)/.14); f = 25/SEG('aturdido') if c == 'aturdido' else 10
            p.update(ala=vu, al=44*s(TAU*f*t)*vu, cola=10*vu, mundo=(P, R)); p['h'] = [8*s(2*a), 0, 24*s(a)] if c == 'aturdido' else [8*s(2*a)*q, 40*(guino(t, .80) - guino(t, .94)), 24*s(a)*q]
    return p
LADO = V(.470, .030, -.020)          # dónde se posa cuando Bastionte está tumbado: siempre cae con el costado de +x hacia arriba

def ala(q, ab, al):
    """Giro del ala: plegada contra el cuerpo (ab = 0) o abierta hacia el lado, batiendo al grados."""
    f = uni((q*.10, -.55, -.80)); n = uni(V(q, .1, 0) - f*np.dot(V(q, .1, 0), f)); M0 = np.stack([f, n, np.cross(f, n)], 1); a = math.radians(al); o = uni((q*math.cos(a), math.sin(a) + .10, -.22)); u = uni(V(0, 1, 0) - o*o[1]); M1 = np.stack([o, u, np.cross(o, u)], 1); return entre(np.eye(3), M1 @ M0.T, ab)


# ------------------------------------------------------------------ peso: lo que cuelga llega tarde
def resorte(obj, dt, T, bucle, k, c, vueltas=5):
    n = len(obj); m = n - 1; x, v = obj[0].copy(), np.zeros(3); S = 6; h = dt/S; out = np.zeros_like(obj)
    for vu in range(vueltas if bucle else 1):
        for i in range(m if bucle else n):
            out[i] = x
            for s in range(S): o = obj[i]*(1 - s/S) + obj[min(i + 1, n - 1)]*(s/S); v = v + ((o - x)*k - v*c)*h; x = x + v*h
    if bucle: out[m] = out[0]
    return out


# ------------------------------------------------------------------ las patas: el pie donde lo dejaba el V3
def tramos(Hp, F, rod, l1, l2):
    d = F - Hp; L = np.linalg.norm(d); D = min(l1 + l2 - .002, max(abs(l1 - l2) + .01, L)); e = d/max(1e-6, L); a = (l1*l1 - l2*l2 + D*D)/(2*D); h = math.sqrt(max(0, l1*l1 - a*a)); q = rod - Hp; q = q - e*np.dot(q, e); return Hp + e*a + uni(q)*h, Hp + e*D
REP = {h: np.array(p, float) for h, (p, _) in B.H.items()}
def pata(D, W, k, F, Rp, rod, Dm0, Dp0):
    """F: tobillo, Rp: giro del pie, rod: hacia dónde queda la rodilla. Dm0, Dp0: giros del V3, para no torcer la pata."""
    mu, pi, pe = (f'Rig_{k}_{x}' for x in ('Muslo', 'Pierna', 'Pie')); v1, v2 = REP[pi] - REP[mu], REP[pe] - REP[pi]; Hp = W['Rig_Torso'][1] + W['Rig_Torso'][0] @ (REP[mu] - REP['Rig_Torso']); K, F2 = tramos(Hp, F, rod, np.linalg.norm(v1), np.linalg.norm(v2))
    D[mu] = arco(Dm0 @ v1, K - Hp) @ Dm0; D[pi] = arco(Dp0 @ v2, F2 - K) @ Dp0; D[pe] = Rp

# ------------------------------------------------------------------ echado: el V3 dormía flotando en el aire; acá apoya la panza y la pera
ECHADO = dict(t=V(0, -.236, 0), torso=giro(1.5, 0, 0), cuello=giro(12, 0, 0), cabeza=giro(23, 0, 5), pies={'FL': V(-.300, .084, .470), 'FR': V(.285, .084, .400), 'RL': V(-.375, .084, -.300), 'RR': V(.360, .084, -.330)}, rod={'F': V(.45, .60, -.70), 'R': V(.55, .55, .9)})


SALTAN = {'correr', 'sprint', 'embestida', 'interceptar', 'salto', 'alegria', 'sorpresa', 'ko', 'levantarse', 'dormir', 'despertar'}          # en los demás el V3 levantaba el cuerpo entero para no clavar la nariz; acá los pies no se despegan
HOCICO = [('Rig_Cabeza', V(0, .600, .950), 0.0), ('Rig_Cabeza', V(.10, .60, .93), 0.0), ('Rig_Cabeza', V(-.10, .60, .93), 0.0), ('Rig_Cabeza', B.pcu(1.0), .004), ('Rig_Mandibula', V(0, .440, .80), 0.0), ('Rig_Mandibula', V(.14, .455, .82), 0.0), ('Rig_Mandibula', V(-.14, .455, .82), 0.0), ('Rig_Mandibula', V(0, .425, .70), 0.0), ('Rig_Mandibula', V(0, .490, .935), 0.0), ('Rig_Mandibula', V(.17, .440, .68), 0.0), ('Rig_Mandibula', V(-.17, .440, .68), 0.0)]
def en_mundo(W, h, p): return W[h][1] + W[h][0] @ (np.asarray(p, float) - REP[h])
def alisa(th, bucle):          # el mayor de los vecinos, y después suave
    n = len(th); m = np.maximum(th, np.maximum(np.roll(th, 1) if bucle else np.r_[th[0], th[:-1]], np.roll(th, -1) if bucle else np.r_[th[1:], th[-1]])); k = np.array([1, 3, 4, 3, 1])/12.0; return np.convolve(np.r_[m[-3:-1], m, m[1:3]] if bucle else np.r_[m[:1], m[:1], m, m[-1:], m[-1:]], k, 'valid')


def armar(clip):
    """Todas las poses de un clip: (duración, [pose por cuadro])."""
    T = VIEJO.clips[clip][0]; n = max(2, int(round(T*FPS)) + 1); ts = np.linspace(0, T, n); dt = ts[1]; bucle = clip in BUCLES; H = B.H; PO, VI = [], []; REL = {}
    for t in ts:
        t = float(t); X_ = VIEJO.en(clip, t); v = vida(clip, t, T); VI.append(v); V_ = {h: VIEJO.mundo(h, X_) for h in VIEJO.huesos}; D0 = {h: V_[h][0] @ EJES[h].T for h in VIEJO.huesos}; D = {}
        rel = lambda h, p: D0[p].T @ D0[h]
        tr = V_['Rig_Torso'][1] - REP['Rig_Torso'] + np.asarray(v['tor'], float); D['Rig_Torso'] = D0['Rig_Torso']; cu, ca = rel('Rig_Cuello', 'Rig_Torso'), rel('Rig_Cabeza', 'Rig_Cuello')
        e = 0.0
        if clip == 'dormir': e = 1.0
        elif clip == 'despertar': e = 1 - suave((t - .50)/.52)
        if e > 0: tr = tr*(1 - e) + ECHADO['t']*e + (0, .010*VI[-1]['inf']*e, 0); D['Rig_Torso'] = entre(D0['Rig_Torso'], ECHADO['torso'], e); cu = entre(cu, ECHADO['cuello'], e); ca = entre(ca, ECHADO['cabeza'], e)
        if clip not in SALTAN: baja = min(V_[f'Rig_{k}_Pie'][1][1] for k in B.PATAS) - .084; tr = tr - (0, max(0, baja), 0)
        else: baja = 0.0
        D['Rig_Cuello'] = D['Rig_Torso'] @ cu @ giro(*v['cue']); D['Rig_Cabeza'] = D['Rig_Cuello'] @ ca @ giro(*v['cab']); D['Rig_Mandibula'] = D['Rig_Cabeza'] @ rel('Rig_Mandibula', 'Rig_Cabeza') @ rx(math.radians(v['boca']))
        for l, q, s in (('1', 0, 1), ('-1', 1, -1)): D['Rig_Oreja_' + l] = D['Rig_Cabeza'] @ rel('Rig_Oreja_' + l, 'Rig_Cabeza') @ rx(-math.radians(v['ore'][q])) @ rz(-s*math.radians(max(0, v['ore'][q])*.8))
        D['Rig_Cola'] = D['Rig_Torso'] @ rel('Rig_Cola', 'Rig_Torso'); D['Rig_Cola_Punta'] = D['Rig_Cola'] @ rel('Rig_Cola_Punta', 'Rig_Cola')
        if e > 0: D['Rig_Cola'] = D['Rig_Torso'] @ entre(rel('Rig_Cola', 'Rig_Torso'), giro(-26, 24, 0), e); D['Rig_Cola_Punta'] = D['Rig_Cola'] @ entre(rel('Rig_Cola_Punta', 'Rig_Cola'), giro(-34, 20, 0), e)
        W = {'Rig_Torso': (D['Rig_Torso'], REP['Rig_Torso'] + tr)}
        for k, (q, ad) in B.PATAS.items():
            F, Rp, rod = V_[f'Rig_{k}_Pie'][1] - (0, max(0, baja), 0), D0[f'Rig_{k}_Pie'], V_[f'Rig_{k}_Pierna'][1]; F[1] = max(F[1], .084) if Rp[1, 1] > .985 else F[1]
            if e > 0: h = W['Rig_Torso'][1] + W['Rig_Torso'][0] @ (REP[f'Rig_{k}_Muslo'] - REP['Rig_Torso']); r = ECHADO['rod']['F' if ad > 0 else 'R']*(q, 1, 1); u = suave(e*1.15); F = F*(1 - u) + ECHADO['pies'][k]*u; F[1] = max(F[1], .084); Rp = entre(np.eye(3), Rp, 1 - e) if e < 1 else np.eye(3); rod = rod*(1 - e) + (h + r)*e
            pata(D, W, k, F, Rp, rod, D0[f'Rig_{k}_Muslo'], D0[f'Rig_{k}_Pierna'])
        for h, ex in (('Pecho', v['pec']), ('Grupa', v['gru'])): D[h] = D['Rig_Torso'] @ giro(*ex)
        PO.append([D, tr])
    def lugares(D, tr, off={}):
        W = {'Rig_Torso': (D['Rig_Torso'], REP['Rig_Torso'] + tr)}
        for h, (_, pa) in H.items():
            if pa is None: continue
            R0, P0 = W[pa]; W[h] = (D.get(h, R0), P0 + R0 @ (REP[h] - REP[pa] + off.get(h, 0)))
        return W
    # la cabeza no se clava: donde el hocico (el de ahora, con la boca abierta) tocaría el piso, levanta el cuello lo justo
    th = np.zeros(n)
    for j, (D, tr) in enumerate(PO):
        for k in range(60):
            a = -math.radians(k); A = D['Rig_Torso'] @ rx(a*.55) @ D['Rig_Torso'].T; D2 = dict(D); D2['Rig_Cuello'] = A @ D['Rig_Cuello']; Ah = D2['Rig_Cuello'] @ (D['Rig_Cuello'].T @ D['Rig_Cabeza']); Ah = Ah @ rx(a*.45); D2['Rig_Mandibula'] = Ah @ (D['Rig_Cabeza'].T @ D['Rig_Mandibula']); D2['Rig_Cabeza'] = Ah; W = lugares(D2, tr)
            if min(en_mundo(W, h, p)[1] - b for h, p, b in HOCICO) >= .010: break
        th[j] = k
    if clip not in ('ko', 'levantarse') and th.any():
        th = alisa(th, bucle)
        for j, (D, tr) in enumerate(PO):
            if th[j] < .01: continue
            a = -math.radians(th[j]); A = D['Rig_Torso'] @ rx(a*.55) @ D['Rig_Torso'].T; C0 = D['Rig_Cuello']; H0 = D['Rig_Cabeza']; D['Rig_Cuello'] = A @ C0; D['Rig_Cabeza'] = D['Rig_Cuello'] @ (C0.T @ H0) @ rx(a*.45)
            for h in ('Rig_Mandibula', 'Rig_Oreja_1', 'Rig_Oreja_-1'): D[h] = D['Rig_Cabeza'] @ (H0.T @ D[h])
    WW = [lugares(*q) for q in PO]; ex = [dict() for _ in ts]; off = [dict() for _ in ts]
    # puntas de las orejas, mecha de la cola, llave, bandera
    def cuelga(h, base, d, lg, k, c, maxi=.8, peso=0.0):
        """El tramo h apunta de reposo hacia d (con la madre base) y llega tarde. peso: cuánto lo tira para abajo."""
        ob = np.array([W[h][1] + uni((ex[j].get(base, W[base][0])) @ d + V(0, -peso, 0))*lg for j, W in enumerate(WW)]); re = resorte(ob, dt, T, bucle, k, c)
        for j, W in enumerate(WW): R0 = ex[j].get(base, W[base][0]); a = arco(R0 @ d, re[j] - W[h][1]); an = math.acos(max(-1, min(1, (np.trace(a) - 1)/2))); a = a if an < maxi else entre(np.eye(3), a, maxi/an); ex[j][h] = a @ R0
    for l, v in (('R', '1'), ('L', '-1')): cuelga('Oreja_Punta_' + l, 'Rig_Oreja_' + v, uni(REP['Oreja_Punta_' + l]*0 + np.array(B.OREJA['punta'])*(1 if l == 'R' else -1, 1, 1) - np.array(B.OREJA['medio'])*(1 if l == 'R' else -1, 1, 1)), .16, 340, 15, .55)
    cuelga('Cola_Mecha', 'Rig_Cola_Punta', uni(REP['Cola_Mecha'] - REP['Rig_Cola_Punta']), .22, 150, 10, .8, .55)
    COLA = [('Rig_Cola_Punta', REP['Rig_Cola_Punta'], .045), ('Cola_Mecha', REP['Cola_Mecha'], .040), ('Cola_Mecha', REP['Cola_Mecha'] + V(0, -.085, -.012), .056), ('Cola_Mecha', REP['Cola_Mecha'] + V(0, -.165, -.016), .046)]; th = np.zeros(n); PA = (('Rig_Cola', .55), ('Rig_Cola_Punta', 1.1), ('Cola_Mecha', 1.35))
    def alza(j, g):
        D = {**PO[j][0], **ex[j]}; W = lugares(D, PO[j][1]); d = en_mundo(W, *COLA[-1][:2]) - W['Rig_Cola'][1]; e = np.cross(d, Y); e = uni(e) if np.linalg.norm(e) > 1e-3 else X; return {h: eje_giro(e, math.radians(g)*f) @ D[h] for h, f in PA}
    for j in range(n):
        for k in range(0, 76, 2):
            W = lugares({**PO[j][0], **ex[j], **alza(j, k)}, PO[j][1])
            if min(en_mundo(W, h, p)[1] - b for h, p, b in COLA) >= .004: break
        th[j] = k
    if th.any():
        th = alisa(th, bucle)
        for j in range(n):
            if th[j] > .01: ex[j].update(alza(j, th[j]))
    ob = np.array([W['Llave'][1] + V(0, -.16, 0) for W in WW]); re = resorte(ob, dt, T, bucle, 230, 5.0)
    for j, W in enumerate(WW): lib = arco((0, -1, 0), re[j] - W['Llave'][1]); fr = uni(W['Rig_Cuello'][0] @ Z*(1, 0, 1)); li = uni(lib @ V(0, -1, 0)); alt = W['Llave'][1][1]; piso = -min(1.0, max(0.0, (alt - .012)/.165)); lib = arco((0, -1, 0), uni(V(li[0], 0, li[2])*(1 if math.hypot(li[0], li[2]) > .05 else 0) + fr*.4)*math.sqrt(max(0, 1 - piso*piso)) + V(0, piso, 0)) if li[1] < piso else lib; ex[j]['Llave'] = lib @ ry(math.atan2(fr[0], fr[2]))
    ob = np.array([W['Bandera'][1] + W['Bandera'][0] @ V(0, .30, 0) for W in WW]); re = resorte(ob, dt, T, bucle, 420, 9)
    for j, W in enumerate(WW): a = arco(W['Bandera'][0] @ Y, re[j] - W['Bandera'][1]); an = math.acos(max(-1, min(1, (np.trace(a) - 1)/2))); ex[j]['Bandera'] = (a if an < .5 else entre(np.eye(3), a, .5/an)) @ W['Bandera'][0]
    W2 = [lugares({**q[0], **ex[j]}, q[1]) for j, q in enumerate(PO)]
    ob = np.array([W['Bandera_Tela'][1] + uni(W['Bandera_Tela'][0] @ V(0, 0, -1)*(1, .35, 1) + V(0, -.12, 0))*.16 for W in W2]); re = resorte(ob, dt, T, bucle, 95, 7)
    for j, W in enumerate(W2): a = arco(W['Bandera_Tela'][0] @ V(0, 0, -1), re[j] - W['Bandera_Tela'][1]); an = math.acos(max(-1, min(1, (np.trace(a) - 1)/2))); ex[j]['Bandera_Tela'] = (a if an < 1.1 else entre(np.eye(3), a, 1.1/an)) @ W['Bandera_Tela'][0]
    # las losas: pesadas, llegan un pelo tarde, y saltan con cada golpe
    for i, nl in enumerate(B.LOSAS):
        h = 'Placa_' + nl; pa = H[h][1]; ob = np.array([W[h][1] for W in WW]); re = resorte(ob, dt, T, bucle, 1500, 34); nn = B.centro_losa(nl)[1]; f0 = 1.7*i
        for j, W in enumerate(WW):
            t = float(ts[j]); d = W[pa][0].T @ (re[j] - ob[j]); d = d*min(1, .014/max(1e-6, np.linalg.norm(d))); sa = 0.0
            for t0, fu in SACUDE.get(clip, []):
                x = (t - t0) % T if bucle else t - t0; x -= .05*np.linalg.norm(REP[h] - (0, .5, .5))
                if x > 0: sa += fu*.024*math.exp(-8.5*x)*abs(math.sin(21*x + .25*f0))
            off[j][h] = d + nn*(sa + .032*VI[j]['abre'])
            if sa > 1e-4: s_, t_ = marco(nn, (0, 0, 1)); ex[j][h] = W[pa][0] @ eje_giro(s_*math.cos(f0) + t_*math.sin(f0), min(.10, sa*3.0))
    WT = [lugares({**q[0], **ex[j]}, q[1], off[j]) for j, q in enumerate(PO)]; out = []; ciclos = max(1, round(T/1.6)); PJ = []
    for j, t in enumerate(ts):
        t = float(t); D, tr = PO[j]; D = {**D, **ex[j]}; v = VI[j]; p = {}
        for h, (_, pa) in H.items():
            if h in D: p[h] = dict(r=(D[pa] if pa and pa in D else (WT[j][pa][0] if pa else np.eye(3))).T @ D[h] if pa else D[h])
        p['Rig_Torso']['t'] = np.asarray(tr, float)
        for h, x in off[j].items(): p.setdefault(h, {})['t'] = np.asarray(x, float)
        # respirar
        r = v['inf'] if v['inf'] is not None else .5 - .5*math.cos(TAU*ciclos*t/T); r2 = r
        p.setdefault('Pecho', {})['s'] = (1 + .020*r, 1 + .026*r, 1 + .010*r); p.setdefault('Grupa', {})['s'] = (1 + .008*r2, 1 + .010*r2, 1); p['Panza'] = dict(s=(1 + .030*r2, 1 + .055*r2, 1 + .012*r2), t=(0, -.006*r2, 0))
        p['Nariz'] = dict(s=(1 + .22*v['nar'], 1 + .16*v['nar'], 1 + .10*v['nar']), t=(0, .003*v['nar'], 0))
        # la cara
        ab = math.acos(max(-1, min(1, (np.trace(D['Rig_Cabeza'].T @ D['Rig_Mandibula']) - 1)/2))); sale = v['len']*min(1, ab/.14)          # la lengua: sale derecha por encima del labio, y recién afuera se vence
        p['Lengua'] = dict(r=eje_giro((0, 1, 0), .20*v['lado']*sale) @ eje_giro((1, 0, 0), -.30*ab*(1 - sale) - .07*sale), t=(.050*v['lado']*sale, .014*sale, .135*sale)); p['Lengua_Punta'] = dict(r=eje_giro((0, 0, 1), -.30*v['lado']*sale) @ eje_giro((1, 0, 0), 1.15*suave((sale - .62)/.36) - .25*ab*(1 - sale)))
        o3 = ojo_v3(clip, t); a, b = v['ojo']
        if clip in ('alegria', 'afecto', 'victoria'): pass
        elif clip == 'despertar': a = max(-.02, o3*1.06 + a); b = o3
        elif clip == 'enojo': pass
        else: a = a*o3 if a > 0 else a; b = b*(.35 + .65*o3) if a > 0 else b
        if clip in ('ko',) and t > 1.0: a, b = min(a, .0), min(b, .0)
        for l, q in (('R', 1), ('L', -1)):
            c = B.parpados(l, a, b, v['ladeo']); p.update(c); n_ = B.OJO_N*(q, 1, 1); tt = marco(n_, (0, 1, 0))[1]; e = np.cross(n_, tt); p['Rig_Parpadeo_' + ('1' if q > 0 else '-1')] = dict(r=eje_giro((0, 1, 0), v['mira'][0]) @ eje_giro(e, v['mira'][1]*.8))
            al, en = v['ceja']; al = al + (v['cejaR'] if q > 0 else -.3*v['cejaR']); al = al - .16*max(0, 1 - max(0, a)); p['Ceja_' + l] = dict(r=eje_giro(n_, q*(.42 if en < 0 else .36)*en) @ eje_giro(e, .10*al), t=(0, .026*al*(1.0 if al > 0 else .25) + .010*max(0, en), .004*en))
        # el vigía
        g = vigia(clip, t, T, WT[j]); R = giro(*g['c']); d = np.asarray(g['l'], float)
        if g['mundo'] is not None: P, Rm = g['mundo']; Rt, Pt = WT[j]['Torre']; R = Rt.T @ Rm @ R; d = Rt.T @ (P - Pt) - (REP['Vigia'] - REP['Torre']) + d
        p['Vigia'] = dict(r=R, t=d, s=(1/math.sqrt(g['sq']), g['sq'], 1/math.sqrt(g['sq'])) if g['sq'] < 1 else (g['sq'],)*3); p['Vigia_Cabeza'] = dict(r=giro(*g['h'])); p['Vigia_Cola'] = dict(r=rx(-math.radians(g['cola'])))
        for l, q in (('R', 1), ('L', -1)): p['Vigia_Ala_' + l] = dict(r=ala(q, g['ala'], g['al']))
        out.append(p)
    if bucle:          # el último cuadro es el primero
        out[-1] = out[0]
    return T, out

_guardado = {}
def poses(clip):
    if clip not in _guardado: _guardado[clip] = armar(clip)
    return _guardado[clip]
def animar(m, solo=None):
    for c in VIEJO.clips:
        if solo and c not in solo: continue
        T, P = poses(c); m.clip(c, T, lambda t, P=P, T=T: P[min(len(P) - 1, int(round(t*FPS*(len(P) - 1)/max(1, round(T*FPS)))))], FPS)
    return m


if __name__ == '__main__':
    import time
    t = time.time(); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B.RAIZ, 'juego3d/mascotas/bastionte/Bastionte_V4.glb'); solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    m = B.construir(); animar(m, solo); b = B.construir(.45); print(m.escribir_suave(sal, ejes=EJES, fps=FPS, otras=[('PielBaja', b)]), sal, round(time.time() - t, 1), 's')

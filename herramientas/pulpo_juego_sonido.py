"""Los sonidos del Pulpo vanidoso que usa el juego: juego/audio/efectos/pulpo_*.ogg y su volumen en indice.json.

    python3 herramientas/pulpo_juego_sonido.py [nombre ...]          (sin nombres, todos: un minuto)

Son los mismos de su video (pulpo_sonido.py), sin el muñeco de práctica. En el juego cada ataque se prepara más lento de lo que pega: esos
cambios de velocidad están en PLAN y en `acciones` de juego3d/combate/pulpo_vanidoso.gd, y de ahí los lee para correr los sonidos igual."""
import json, os, re, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import pulpo_sonido as S, pulpo_ataques as A
from pulpo_sonido import *
RAIZ = os.path.dirname(AQUI); GD = open(os.path.join(RAIZ, 'juego3d/combate/pulpo_vanidoso.gd'), encoding='utf-8').read()
PLAN = {k: json.loads(v) for k, v in re.findall(r'^\t"(\w+)": (\[[\d.]+, [\d.]+, \[.*\]\]),?$', re.search(r'const PLAN := \{(.*?)\n\}', GD, re.S).group(1), re.M)}
PLAN.update({k: [0, 0, []] for k in re.findall(r'"(\w+)": \[[\d.]+, [\d.]+, \[\]\]', GD) if k not in PLAN})
ACCIONES = {son: (nombre, clip, float(v)) for nombre, clip, v, son in re.findall(r'"(\w+)": \["(\w+)", ([\d.]+), [\d.]+, "(pulpo_\w+)"\]', GD) if nombre != 'burla'}
DURA = {n.replace('_loop', ''): T for n, T, f in A.TODOS}
CONTACTO, DESPUES = .44, 1.15                                      # su golpe normal: cuándo llega el daño (dura_aviso x .55) y a qué velocidad termina
S.tumbo = lambda k=0: np.zeros(8)                                  # el muñeco de práctica no está


def reloj(tramos):
    """Del segundo del clip al de verdad, con sus tramos lentos y rápidos."""
    def w(t):
        r = t
        for a, b, v in tramos: q = max(0.0, min(t, b) - a); r += q/v - q
        return r
    return w

class Corrida(Mezcla):
    """La mezcla de siempre, con cada sonido corrido a cuando pasa en el juego. Lo que arranca justo antes de un golpe sigue pegado a él."""
    def __init__(self, seg, w): super().__init__(w(seg) + 1.0, False); self.w = w
    def poner(self, mono, t, vol=1.0, pan=0.0, rev=.2): super().poner(mono, self.w(t) if t > 0 else t, vol, 0.0, rev)          # en el juego la voz ya viene de un lado

def cerrar(Z, techo=.85):
    ir = respuesta_sala(.9, .5, 9); moj = signal.oaconvolve(Z.envio[0], ir[0])[:Z.n]; x = paso_alto(Z.seco[0] + moj*.55, 45)
    e = np.abs(x) > .004*np.abs(x).max(); k = min(len(x), int(np.nonzero(e)[0][-1]) + int(.05*SR)); x = x[:k]; f = int(.06*SR); x[-f:] *= np.linspace(1, 0, f)**1.5
    p = np.abs(x).max(); x = np.tanh(x/p*1.35)/np.tanh(1.35); return x*techo

def de_clip(clip, w=lambda t: t):
    Z = Corrida(DURA[clip], w); nombre = next(n for n, T, f in A.TODOS if n.replace('_loop', '') == clip); efectos(Z, nombre, 0.0, DURA[clip]); return cerrar(Z)
def corto(*P):
    y = junto(*P); f = int(.03*SR); y[-f:] *= np.linspace(1, 0, f); return y*.85
def bofetada(): c = CONTACTO; return corto((0, mm(.9, .16, 201), .16), (c - .18, fuu(.18, 500, 2400), .42), (c - .02, golpe(1), .95), (c - .02, ventosa(1), .45), (c + .16, mm(1.35, .24, 202), .30))
def abanicazo(): c = CONTACTO; return corto((.04, varillas(9, .10), .34), (c - .20, latigo(1), .46), (c - .02, golpe(2), .90), (c - .02, rui(.07, 2500, 9000, 203)*baja(int(.07*SR), .018), .34), (c + .14, varillas(7, .09, True), .26))
def herido(k): return lambda: corto((0, ay((1.0, .88, 1.12)[k], (.30, .34, .26)[k], 205 + k), .9), (.02, ventosa(k, .8), .35), (.05, perla(k), .20))
def paso(): return corto((0, ventosa(0), .8), (.03, perla(1), .16), (.18, ventosa(1, 1.15), .6), (.21, perla(3), .12))

VOL = dict(retoque=-14, colores=-13, estornudo=-13, duerme=-16, te_vio=-7, celebra=-6, abanico=-5, cachetadas=-5, pirueta=-5, andanada=-4, cambio_look=-4, falda=-4, peinazo=-5, espejazo=-4, berrinche=-3, devuelve=-5,
           salon=-3, beso=-5, hipnosis=-5, perfume=-6, autografo=-4, reflejos=-5, ovacion=-4)
JUEGO = {**{son: ((lambda c=clip, n=nombre, v=v: de_clip(c, reloj(PLAN[n][2]) if n in PLAN else (lambda t: t/v))), VOL[son[6:]]) for son, (nombre, clip, v) in ACCIONES.items()},
         **{'pulpo_' + c.lower(): ((lambda c=c: de_clip(c)), VOL[c.lower()]) for c in ('Retoque', 'Colores', 'Estornudo', 'Duerme')},
         'pulpo_muere': (lambda: de_clip('Muerte', lambda t: t/float(re.search(r'r_muerte = ([\d.]+)', GD).group(1))), -2), 'pulpo_bofetada': (bofetada, -7), 'pulpo_abanicazo': (abanicazo, -7),
         **{f'pulpo_herido_{k + 1}': (herido(k), -10) for k in range(3)}, 'pulpo_paso': (paso, -18)}

if __name__ == '__main__':
    base = os.path.join(RAIZ, 'juego/audio/efectos'); ind = os.path.join(base, 'indice.json'); d = json.load(open(ind, encoding='utf-8'))
    for n in sys.argv[1:] or JUEGO:
        f, db = JUEGO[n]; x = f(); guardar(x, os.path.join(base, n + '.ogg'), 3); d['volumen_db'][n] = db; al = paso_alto(x, 250); print('%-20s %.2f s  rms %.3f  sobre 250 Hz %.3f  %d dB' % (n, len(x)/SR, float(np.sqrt((x**2).mean())), float(np.sqrt((al**2).mean())), db))
    with open(ind, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)

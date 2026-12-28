"""Los sonidos del Dragón Esmeralda para el juego: juego/audio/efectos/esmeralda_*.ogg y su volumen en indice.json.
Son los mismos de la película (esmeralda_sonido.py), sin la música, sin el gato y sin el aviso, que en el juego son otros. Cada uno va corrido con el reloj de
su ataque: en el juego se prepara más lento de lo que pega («plan», en juego3d/combate/dragon_esmeralda.gd; se lee de ahí, así nunca quedan distintos).
python3 esmeralda_sonidos_juego.py [nombre ...]"""
import os, re, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, os.path.join(AQ, '..')]
import esmeralda_sonido as E
from esmeralda_sonido import *
from sonidos_juego import golpe_en, preparado, a as ritmo, lufs, FUERTE, BASE
from sinte import respuesta_sala, guardar
KIT = open(os.path.join(AQ, '../../juego3d/combate/dragon_esmeralda.gd'), encoding='utf-8').read()
def tabla(nombre): t = re.search(r'\t%s = \{(.*?)\n\t\}' % nombre, KIT, re.S).group(1); return {k: v for k, v in re.findall(r'"(\w+)": \[([^\]]*)\]', t)}
PLAN = {k: [float(x) for x in v.split(',')] for k, v in tabla('plan').items()}; ACC = {k: [x.strip().strip('"') for x in v.split(',')] for k, v in tabla('acciones').items()}
AVISO = float(re.search(r'dura_aviso = ([\d.]+)', KIT).group(1))*.55; SALA = respuesta_sala(1.7, .42, 9)[0]
def reloj(k): p = PLAN[k]; return preparado(p[1], p[2], p[3]) if p[2] > p[1] else (lambda t: t)

class Uno:
    """Junta lo que suena en una acción, con su reloj. Lo del gato (patitas, su espada) no se oye: se reconoce por el sonido que se está armando."""
    def __init__(s, seg, w=lambda t: t): s.w, s.n = w, N(w(seg)) + N(.35); s.seco = np.zeros(s.n); s.moj = np.zeros(s.n)
    def poner(s, x, t, v=.5, pan=0, rev=.2):
        x = np.asarray(x, float); i = N(s.w(t)) if t > 0 else 0; k = min(len(x), s.n - i)
        if k > 0 and len(x) > 16: s.seco[i:i + k] += x[:k]*v; s.moj[i:i + k] += x[:k]*v*rev
        return s
    def fin(s):
        x = s.seco + .75*signal.oaconvolve(s.moj, SALA)[:s.n]; k = N(.30); x[-k:] *= np.linspace(1, 0, k)**1.6; return np.tanh(x*.9/max(1, np.abs(x).max()*.8))
def de(escena, k, seg=None, w=None, desde=0.0, clip=lambda t: t):
    """Lo de una toma de la película. clip: de los segundos de la toma a los de la animación."""
    seg = seg or float(ACC[k][2]); w = w or reloj(k); U = Uno(seg, w)
    class T_(dict):
        def __missing__(s, n): return 0.0
    class F_(dict):
        def __missing__(s, n): return (0.0, 99.0) if n == escena else (1e9, 1e9)
    class S:
        def poner(s, x, t, v, pan, rev): U.poner(x, clip(t), v, pan, rev) if clip(t) < seg else None
    g = dict(patitas=E.patitas, acero=E.acero, aviso=E.aviso); nada = lambda *a_, **k_: np.zeros(8)
    E.patitas = E.acero = E.aviso = nada
    try: E.efectos(S(), T_(), F_())
    finally: [setattr(E, q, f) for q, f in g.items()]
    return U
def suelto(seg, *capas):
    U = Uno(seg); [U.poner(x, t, v, 0, rev) for t, x, v, rev in capas]; return U.fin()

def golpe(clip, c):
    w = golpe_en(c, AVISO, 1.15); U = Uno(1.6, w); U.poner(grunido(.55, 1.15, 500), .05, .35)
    if clip == 'Manotazo': U.poner(fuu(.28, 380, 2700, 501), c - .20, .9); U.poner(golpazo(.7, 23), c, .8); U.poner(topon(6), c + .01, .8)
    else: U.poner(fuu(.22, 520, 2500, 502), c - .18, .7); U.poner(pico(mix((tac(4), 1), (pum(150, .2), .9), (rui(.09, 700, 5200, 503)*cae(.09, .02), 1))), c, 1.15); U.poner(grunido(.5, .95, 504), c + .08, .4)
    return U.fin()
def reflejo():
    U = Uno(2.55, reloj('reflejo')); U.poner(tintin(3, 1.4), .42, .42, 0, .7); U.poner(pico(rugido(.7, 1.1, 480)), .45, .32); U.poner(fuu(.34, 350, 2600, 481), 1.06, .95); U.poner(golpazo(.8, 19), 1.26, .85); U.poner(topon(1), 1.28, .6)
    U.poner(fuu(.34, 900, 5200, 482), 2.00, .8); U.poner(pico(mix((golpazo(.7, 20), .8), (quiebra(.7, 6), 1))), 2.20, .95, 0, .4); return U.fin()
def muere():
    U = de('m1_cae', '', 10.4, lambda t: t)
    U.poner(dice('a-ho-ra te to-ca a ti', 1.75, 'triste', 41, .80), 2.22, .95, 0, .5); [U.poner(corazon(.80 - .06*i), q, .5 - .09*i) for i, q in enumerate((4.4, 5.7, 7.2))]
    [U.poner(crece(.7, 50 + i, 9), 5.40 + .36*i, .30, 0, .6) for i in range(7)]; [U.poner(tintin(i, 1.8), 8.45 + .22*i, .28, 0, .8) for i in range(4)]; U.poner(huevo(.5), 9.0, .5, 0, .8); return U.fin()

VIVO = lambda t: t
JUEGO = dict(
    esmeralda_manotazo=(lambda: golpe('Manotazo', .62), 'golpe'), esmeralda_mordisco=(lambda: golpe('Mordisco', .60), 'golpe'),
    **{'esmeralda_' + k: ((lambda e=e, k=k: de(e, k).fin()), q) for k, e, q in (('zarpazo', '01_zarpazo', 'ataque'), ('dentellada', '02_dentellada', 'ataque'), ('coletazo', '03_coletazo', 'ataque'), ('derrumbe', '04_derrumbe', 'grande'),
        ('aletazo', '05_aletazo', 'ataque'), ('embestida', '06_embestida', 'ataque'), ('picada', '07_picada', 'grande'), ('garra', '08_bajo_la_garra', 'ataque'), ('aliento', '09_aliento', 'grande'), ('raices', '10_raices', 'ataque'),
        ('lluvia', '11_lluvia', 'ataque'), ('prisma', '12_prisma', 'ataque'), ('muralla', '13_muralla', 'ataque'), ('estrella', '14_estrella', 'ataque'), ('corazon', '16_corazon', 'grande'))},
    esmeralda_reflejo=(reflejo, 'ataque'),
    esmeralda_furia=(lambda: de('f2_furia', 'furia', w=VIVO).fin(), 'grande'), esmeralda_rugido=(lambda: de('a6_rugido', 'sorpresa', w=VIVO).fin(), 'grande'),
    esmeralda_despierta=(lambda: de('a4_levanta', 'aparece', w=ritmo(1.25), clip=lambda t: 1.9 + t*1.05).fin(), 'entrada'), esmeralda_desprecio=(lambda: de('b5_desprecio', 'gana', w=VIVO).fin(), 'gana'),
    esmeralda_desconfia=(lambda: de('b4_desconfia', 'burla', w=VIVO).fin(), 'burla'), esmeralda_ternura=(lambda: de('b1_ternura', '', 5.9, VIVO).fin(), 'burla'),
    esmeralda_orgullo=(lambda: de('b2_orgullo', '', 3.5, VIVO).fin(), 'gracia'), esmeralda_pena=(lambda: de('b3_pena', '', 4.6, VIVO).fin(), 'gracia'),
    esmeralda_alas=(lambda: suelto(3.6, (.95, ala(.7, 2), 1.0, .4), (1.15, fuu(.7, 300, 2600, 413), .4, .4), (1.4, tintin(1, 1.2), .25, .6), (2.4, resopla(.8, 505), .4, .3)), 'gracia'),
    **{'esmeralda_herido_%d' % (i + 1): ((lambda i=i: suelto(.75, (0, garganta(.55, [(0, 120 + 14*i), (.2, 160 + 12*i), (1, 78)], [(0, 'a'), (1, 'o')], ((0, 0), (.05, 1), (1, 0)), .8, .72, 510 + i, .35, 27, .7), .9, .2), (.02, quiebra(.4, 12 + i, 7), .22, .4))), 'herido') for i in range(3)},
    esmeralda_paso=(lambda: suelto(.5, (0, paso(0), 1.0, .15), (0, roca(.22, 61), .30, .15), (0, rui(.12, 300, 1800, 520)*cae(.12, .03), .55, .1)), 'paso'), esmeralda_muere=(muere, 'muere'))
FUERTE_ = dict(FUERTE, paso=-33.0, gracia=-31.0, herido=-24.5)

def hace(n):
    f, que = JUEGO[n]; x = np.asarray(f(), float); F = np.abs(np.fft.rfft(x))**2; fr = np.fft.rfftfreq(len(x), 1/SR); x = x*.45 + paso_alto(x, 330)*1.1 if F[fr > 250].sum()/F.sum() < .42 else x      # solo graves, en un teléfono no se oye
    p = np.abs(x).max(); x = x/max(p, 1e-6)*.90; ruta = os.path.join(BASE, n + '.ogg'); guardar(x, ruta, 4); l = lufs(ruta); db = round(min(6.0, max(-24.0, FUERTE_[que] - l))*2)/2; F = np.abs(np.fft.rfft(x))**2; fr = np.fft.rfftfreq(len(x), 1/SR)
    return n, db, '%-24s %5.2f s  %.1f LUFS  %+.1f dB  %d KB  sobre 250 Hz: %d %%' % (n, len(x)/SR, l, db, os.path.getsize(ruta)//1024, 100*F[fr > 250].sum()/F.sum())
if __name__ == '__main__':
    import json
    cuales = [q if q.startswith('esmeralda_') else 'esmeralda_' + q for q in sys.argv[1:]] or list(JUEGO); ind = os.path.join(BASE, 'indice.json')
    with ProcessPoolExecutor(4) as X: R = list(X.map(hace, cuales))
    d = json.load(open(ind, encoding='utf-8'))
    for n, db, q in R: d['volumen_db'][n] = db; print(q)
    json.dump(d, open(ind, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

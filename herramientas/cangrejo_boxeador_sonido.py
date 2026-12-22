"""Sonidos del Cangrejo boxeador para el juego: juego/audio/efectos/cangrejo_*.ogg.

    python3 herramientas/cangrejo_boxeador_sonido.py            los escribe todos
    python3 herramientas/cangrejo_boxeador_sonido.py jab combo   solo esos

Usa las mismas piezas que sus videos (cangrejo_sonido.py y cangrejo_especiales_sonido.py), sin los golpes en el saco ni los rivales: lo que
pasa cuando pega lo pone el juego. Los de sus animaciones van calzados con el ritmo que les da juego3d/combate/cangrejo_boxeador.gd.
"""
import json, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from cangrejo_especiales_sonido import *
CARPETA = os.path.join(os.path.dirname(AQUI), 'juego/audio/efectos')
def junto(seg, *q):
    """Une (sonido, segundo, volumen) en una pista de `seg` segundos."""
    y = np.zeros(int(seg*SR))
    for x, t, v in q:
        a = int(max(0, t)*SR); n = min(len(x), len(y) - a)
        if n > 0: y[a:a + n] += x[:n]*v
    return y
def tiro(t, fz=1.0): return [(tss(.12), t - .05, .34), (aire(.16 + .05*fz, 2400 + 700*fz), t - .13, .40 + .20*fz)]          # el soplido del boxeador y el puño cortando el aire
def pasos(*T, v=.24): return [(lona(k % 2), t, v) for k, t in enumerate(T)]
def grito(a, b, seg=.26, v='ao'): return pico(voz(a, b, seg, v, ronco=.38))

def hechos():
    r = 1/1.25          # sus golpes comunes van a 1,25 veces el ritmo de la animación
    s = dict(
        jab=junto(.55, *tiro(.24, .5), (lona(0), .16, .20)), unodos=junto(.85, *tiro(.185*r, .4), *tiro(.465*r, 1.0), (chirrido(1900), .43*r, .10), *pasos(.16*r, .62)),
        gancho=junto(.80, (chirrido(1500), .20*r, .07), *tiro(.44*r, 1.1), (gruñido(.14, 175), .40*r, .16), (lona(1), .62, .22)), uppercut=junto(1.0, (gruñido(.18, 140), .26*r, .24), *tiro(.545*r, 1.2), (chirrido(1600), .44*r, .08), (lona(0), .78, .30)),
        combo=junto(2.4, *tiro(.185, .4), *tiro(.435, .5), *tiro(.695, .9), *tiro(1.075, 1.0), (gruñido(.18, 130), 1.50, .30), *tiro(1.725, 1.3), *pasos(.86, .94, 1.52, 2.16, v=.26)), pendulo=junto(2.7, *[(aire(.22, 1500), a/1.08, .22) for a in (.16, .86, 1.56, 2.20)], *[q for a in (.665, 1.365, 2.045, 2.415) for q in tiro(a/1.08, .9)], *[(chirrido(1500 + 200*k), a/1.08, .07) for k, a in enumerate((.55, 1.26, 1.95, 2.36))]),
        contra=junto(1.1, (aire(.20, 2200), .06, .46), (chirrido(1500), .12, .08), *tiro(.65/1.15, 1.2), (lona(0), .86, .24)), cubre=junto(1.5, (guante(.9), .10, .55), (gruñido(.16, 200), .12, .16), (lona(0), .16, .22), (chillido(500, 640, .16), 1.20, .10)),
        aparta=junto(.50, (aire(.22, 1700), .0, .50), (lona(0), .06, .30), (chirrido(1450), .10, .08), (lona(1), .28, .28)),
        te_vio=junto(1.2, (chillido(700, 1300, .20), .02, .26), (aire(.18), .36, .20), (guante(1.0), .74/1.5, .85), (guante(1.1), 1.04/1.5, 1.0), (pum(120, 48, .3), 1.04/1.5, .5), (gruñido(.30, 150), .80, .34)),
        sale=junto(1.9, *[(ras(.10, 1500 + 300*q), .04 + .07*q, .26) for q in range(3)], (pop(330, .09), .08, .22), (pop(420, .09), .11, .20), (ras(.30, 900), .84, .60), (pum(150, 50, .30), .87, .75), (aire(.36, 3600), .86, .50), (lona(0), 1.27, .70), (pum(110, 52, .20), 1.27, .50)),
        victoria=junto(4.2, (aire(.30, 2600), .28, .34), *[(lona(0), a, .55) for a in (.82, 1.30)], *[(pum(110, 50, .2), a, .4) for a in (.82, 1.30)], (tin(1568, .8), 1.66, .24), (aire(.28, 2400), 1.72, .30), (brillitos(('C6', 'E6', 'G6', 'C7', 'E7')), 2.05, .40), (pop(620, .10), 3.50, .30), (guante(1.0), 3.40, .5)),
        provoca=junto(2.5, (chillido(430, 380, .20, .6), .22, .16), *[(guante(.35), a/1.1, .30) for a in (.66, .90)], *[(aire(.10, 1300), a/1.1, .18) for a in (1.52, 1.88)], *[(voz(210 + 20*(q % 2), 180, .10, 'a', ronco=.3), 1.29 + .12*q, .26) for q in range(5)]),
        sombra=junto(3.6, *[q for a, f in ((.32, .4), (.57, .4), (1.21, .9), (1.56, .9), (2.95, 1.1)) for q in tiro(a, f)], *pasos(.28, .55, 1.20, 1.55, 1.95, 2.90, 3.30, v=.20)), cuerda=junto(3.75, *[x for k in range(8) for x in ((fuu(.20, 700, 2800, .5), .275 + .40*k + .08, .32), (madera(1300, .04), .275 + .40*k + .205, .30), (ras(.05, 2600), .275 + .40*k + .205, .14), (lona(k % 2), .275 + .40*k + .33, .30))]),
        afloja=junto(2.8, *[(cruje(.30, 26), a, .14) for a in (.35, .85)], (tss(.22), 1.30, .18), *[(aire(.07, 1500), 1.50 + .072*q, .11) for q in range(9)]), pies=junto(2.1, *[(lona(q % 2), .36 + .10*q, .30) for q in range(11)], *[(chirrido(1500 + 120*(q % 3)), .40 + .20*q, .07) for q in range(5)]),
        descansa=junto(4.6, (lona(1), .30, .30), (madera(420, .10), .32, .34), *[x for k in range(3) for x in ((pico(paso_banda(ruido(int(.42*SR)), 500, 2200)*np.sin(np.pi*np.arange(int(.42*SR))/(.42*SR))), .42 + 1.333*k, .18), (pico(paso_banda(ruido(int(.40*SR)), 350, 1500)*np.sin(np.pi*np.arange(int(.40*SR))/(.40*SR))), 1.02 + 1.333*k, .16))], *[(hojas(.14, 7), .42 + .333*k, .10) for k in range(11)]),
        esquiva=junto(.40, (aire(.20, 2800), .0, .8), (chirrido(1600), .04, .12)), guardia=junto(.40, (guante(.8), .0, .9), (golpe_seco(210, 100, .12, .5, 1300), 0, .5)), pega=junto(.45, (guante(1.2), 0, 1.0), (pum(150, 46, .26), 0, .7)), paso=junto(.30, (madera(900, .04), .0, .30), (madera(1080, .04), .05, .24), (madera(980, .04), .10, .24), (lona(0), .06, .30)),
        herido_1=junto(.40, (grito(230, 190, .22), 0, .8)), herido_2=junto(.40, (grito(260, 200, .20, 'ea'), 0, .8)), herido_3=junto(.40, (grito(205, 175, .24, 'oa'), 0, .8)),
        muere=junto(2.9, (grito(240, 150, .42, 'oau'), .02, .62), (madera(900, .06), .68, .26), (madera(1020, .06), .86, .22), (tobogan(420, 300, .80, .13, 2.0), .18, .14), (tobogan(620, 190, .40, .02), .98, .20), (pum(105, 30, .8, 900), 1.373, 1.0), (madera(210, .25), 1.373, .6), (lona(0), 1.576, .4), *[(campanazo(), a, v) for a, v in ((2.05, .34), (2.20, .30), (2.35, .30))]),
        # los especiales: la carga dura lo que tarda en el juego
        arpon_carga=junto(.93, (carga_oro(.90, tuple((a - .34)/.80 for a in (.46, .70, .92))), 0, .62), (gruñido(.20, 120), .72, .22)), arpon_sale=junto(1.3, (sale_arpon(), 0, 1.0), (tss(.2), 0, .28)), arpon_pega=junto(.95, (pega_arpon(0), 0, 1.0)), sopla=junto(.30, (sopla_guante(), 0, .8)),
        perla_carga=junto(1.12, (carga_agua(1.08), 0, .62), (gruñido(.18, 140), .90, .18)), perla_sale=junto(1.0, (sale_perla(), 0, 1.0), (vuela_perla(.8)*np.linspace(1, 0, int(.8*SR)), .06, .38)), perla_revienta=junto(1.95, (revienta_perla(), 0, 1.0)),
        fuego_carga=junto(1.05, (raspa_fosforo(.42)*np.linspace(1, .6, int(.42*SR)), .0, .70), (prende(.60), .38, .60), (gruñido(.22, 130), .42, .26)), fuego_sube=junto(1.5, (columna_fuego(1.35), 0, 1.0), *[(aire(.16 + .03*k, 3000 - 300*k), .14 + .11*k, .24 - .03*k) for k in range(4)]), fuego_pega=junto(.7, (gancho_fuego(), 0, 1.0)), cae=junto(.5, (pum(118, 44, .34), 0, .9), (lona(0), 0, .7)))
    return s

FUERTE = ('arpon_sale', 'arpon_pega', 'perla_revienta', 'perla_sale', 'fuego_sube', 'fuego_pega', 'pega', 'te_vio', 'muere', 'sale')
SUAVE = ('paso', 'afloja', 'pies', 'descansa', 'sombra', 'cuerda', 'sopla', 'aparta')
DB = {**{n: -4.0 for n in FUERTE}, **{n: -13.0 for n in SUAVE}, 'pega': -6.0, 'muere': -6.0, 'te_vio': -7.0, 'sale': -7.0, 'paso': -18.0, 'victoria': -7.0, 'perla_revienta': -3.0}          # el volumen de cada uno en el juego (los demás, -8)

if __name__ == '__main__':
    S = hechos(); solo = sys.argv[1:]; ir = respuesta_sala(.45, .4, 9); ind = os.path.join(CARPETA, 'indice.json'); d = json.load(open(ind, encoding='utf-8')); largo = {}
    for n, y in S.items():
        if solo and n not in solo: continue
        m = int(len(y)); y = y + signal.oaconvolve(y, ir[0])[:m]*.16; y = paso_alto(y, 42); u = np.nonzero(np.abs(y) > np.abs(y).max()*10**(-50/20))[0]; y = y[:u[-1] + 1].copy(); f = min(int(.03*SR), len(y)); y[-f:] *= np.linspace(1, 0, f)
        y = np.tanh(y/np.abs(y).max()*(1.7 if n in FUERTE else 1.3))/np.tanh(1.7 if n in FUERTE else 1.3)*.90; guardar(y, os.path.join(CARPETA, f'cangrejo_{n}.ogg'), calidad=3); largo[n] = round(len(y)/SR, 2); d['volumen_db'][f'cangrejo_{n}'] = DB.get(n, -8.0)
    open(ind, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1)); print(len(largo), 'sonidos', largo)

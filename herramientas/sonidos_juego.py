"""Los sonidos de un monstruo, de la película al juego: juego/audio/efectos/<prefijo>_*.ogg y su volumen en indice.json.

En el juego cada ataque se prepara más lento de lo que pega (plan en su script de juego3d/combate/) y el golpe normal se calza con el instante en que
llega el daño: acá se corren los sonidos igual, dándole a cada animación otro reloj. El volumen sale solo: se mide cuán fuerte quedó cada uno
(LUFS) y se lleva a lo que corresponde según qué es, para que ninguno tape a los demás monstruos ni a la música.

    from sonidos_juego import *
    JUEGO = {'lobo_hachazo': (lambda: hacer('Hachazo', golpe_en(.64, .5775)), 'golpe'), ...}
    guarda(JUEGO)
"""
import json, os, re, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
from sinte import SR, guardar
from raton_ladron_sonidos import N_, Pista

BASE = os.path.join(os.path.dirname(AQUI), 'juego', 'audio', 'efectos')
FUERTE = dict(golpe=-23.5, chico=-25.5, ataque=-22.5, grande=-20.5, muere=-21.5, sorpresa=-23.0, entrada=-25.0, gana=-25.0, burla=-27.0, gracia=-34.0, herido=-23.5, queja=-26.0, paso=-39.5, tropa=-30.0)      # medido en los del Búho hechicero (chico: los golpes de los comunes, que se oyen de a varios; medido en el Ratón ladrón)


def golpe_en(c, llega, despues=1.15):
    """El reloj de un golpe normal: su segundo `c` cae en `llega` (dura_aviso x 0,55) y lo que sigue va a la velocidad con que termina el gesto."""
    return lambda t: t*llega/c if t <= c else llega + (t - c)/despues
def preparado(d, h, v):
    """El reloj de un ataque que entre los segundos d y h va a velocidad v. Lo que arranca justo antes del tirón va pegado a él."""
    w = lambda t: t + max(0, min(t, h) - d)*(1/v - 1); return lambda t: w(h) - (h - t) if h - .20 < t < h else w(t)
def a(r): return lambda t: t/r
def corto(seg, *capas):
    P = Pista(seg, False)
    for t, x, v in capas: P.pon(t, x, v)
    x = P.x*min(.85/np.abs(P.x).max(), 1.6); k = N_(.04); x[-k:] *= np.linspace(1, 0, k)**1.5; return x


def lufs(ruta):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', ruta, '-af', 'apad=pad_dur=0.5,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])


def guarda(juego, solo=None):
    ind = os.path.join(BASE, 'indice.json')
    for n, (f, que) in juego.items():
        if solo and n not in solo: continue
        x = np.asarray(f(), float); pico = np.abs(x).max(); x = x*min(1.0, .92/max(pico, 1e-6)) if pico > .92 else x*min(4.0, .80/max(pico, 1e-6)) if pico < .40 else x; ruta = os.path.join(BASE, n + '.ogg'); guardar(x, ruta); l = lufs(ruta); db = round(min(6.0, FUERTE[que] - l)*2)/2
        d = json.load(open(ind, encoding='utf-8')); d['volumen_db'][n] = db
        with open(ind, 'w', encoding='utf-8') as h: json.dump(d, h, ensure_ascii=False, indent=1)
        print('%-22s %5.2f s  pico %.2f  %.1f LUFS  %+.1f dB  %d KB' % (n, len(x)/SR, np.abs(x).max(), l, db, os.path.getsize(ruta)//1024), flush=True)

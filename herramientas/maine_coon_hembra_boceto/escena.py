"""Las tomas del boceto de la Maine Coon hembra en el cerro, al alba."""
import sys, os, time, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, foto as F
from prismas import rgb, V
def cerro_(nombre, matas, sol):
    pi = 'prado' not in nombre
    r = F.TMP + f'/M/{nombre}.npz'
    if not os.path.exists(r):
        import alba; m = alba.base(sol, piedras=pi); alba.pasto(m, matas); m.hornear_luz(sin_piezas=[n for n in m.orden if n not in ('Piso', 'PastoAlto')], dirs=30, dist=.6, suelo=-9); F.guarda(m, r)
    return F.abre(r)
def cielo(arriba='3f5fa0', medio='c08fc0', bajo='ffb98a', piso='6a5a80', sol=None, col='ffd9a0'):
    A, M, B, P = (rgb(q) for q in (arriba, medio, bajo, piso)); C = rgb(col); s = None if sol is None else np.array(sol, float)/np.linalg.norm(sol)
    def f(d):
        e = d[:, 1:2]; a = np.clip((e + .02)/.20, 0, 1); a = a*a*(3 - 2*a); b = np.clip((e - .14)/.46, 0, 1); b = b*b*(3 - 2*b); c = B*(1 - a) + M*a; c = c*(1 - b) + A*b; c = np.where(e < -.02, P, c)
        if s is not None: g = np.clip((d*s).sum(1, keepdims=True), 0, 1); c = c + C*(g**18*.22 + g**90*.35)
        return c.astype(np.float32)
    return f
def luces(clave=-32, k=1.0, contra=1.0, az_sol=168, el=38, cie=.66, bajo=0):
    L = F.luz; return dict(luces=[L(clave, el, 'fff0d6', 2.15*k, True, espec=.5, deja=.10), L(az_sol, 16, 'ffb070', 1.9*contra, True, espec=.5), L(az_sol + 34, 40, 'ffcf9a', 1.1*contra, solo=True), L(clave + 105, 14, 'a9bcff', .60*k, solo=True)] + ([L(0, -14, 'ffe6d6', bajo, solo=True, espec=0)] if bajo else []), cielo='b9bdf4', cielo_e=cie, suelo='a08a90', suelo_e=.40, borde='ffd9b0', borde_e=.34, refleja='ffe9e0', refleja_e=1.0)
NIEBLA = ('e7b4c0', 7.0, 34.0, .80)
def toma(modelos, cam, W, H, matas=(), nombre='cerro', sol=(-9.6, 9.4, -52), l=None, ss=2, abre=2.0, centro=(0, 1.0, 0), radio=3.0, **k):
    fondo = cerro_(nombre, matas, sol); c = [(fondo, 0)] + [(F.pon(F.abre(F.TMP + f'/M/{q["m"]}.npz'), q.get('giro', 0), q.get('esc', 1), q.get('x', (0, 0, 0)), q.get('tono', 1.0)), 1) for q in modelos]
    d = F.dire(cam.get('giro', 0), cam.get('alt', 0)); ojo = np.array(cam['mira']) + d*cam['dist']; return F.foto(c, cam, W, H, l or luces(), ss=ss, fondo=cielo(sol=np.array(sol) - ojo), abre=abre, centro=centro, radio=radio, niebla=NIEBLA, glow=.6, satura=1.10, contraste=1.06, **k)

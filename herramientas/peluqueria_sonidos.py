"""Los sonidos de la peluquería de Rulo: juego/audio/efectos/pelu_*.ogg y su volumen en indice.json.

    python3 herramientas/peluqueria_sonidos.py [nombre ...]

pelu_tijeras: el corte, cuando paga (tijeretazos con ritmo, el cepillo y el brillo del final) · pelu_tris: dos tijeretazos al aire, mientras espera clientes ·
pelu_hola y pelu_divino: la voz de Rulo, más fina y más teatral que la del jugador. Los pone juego3d/mundo/peluqueria.gd.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import maine_coon_sonidos as MS
from maine_coon_sonidos import ef, S, N_, SR, ruido, paso_banda, env, tin, tela, zum, suma, estrellitas, habla, miau, prr, peinada

J = {}
def suena(n, que): return lambda f: J.__setitem__('pelu_' + n, (f, que))
def tris(v=1.0, sem=1, abre=.075):
    """Un tijeretazo: las hojas se rozan al cerrarse, cada vez más agudo, y chocan al final."""
    n = N_(abre); u = np.linspace(0, 1, n); roce = paso_banda(ruido(n, sem), 2600, 9000)*u**1.6*.55; t = np.arange(n)/SR; canta = np.sin(2*math.pi*np.cumsum(2900 + 1900*u)/SR)*u**2*.10
    return suma((0, roce + canta, 1), (abre*.92, ef.golpe_seco(2350 + 90*(sem % 3), 1500, .020, .9, 8200)*.42, 1), (abre*.92, tin(4300 + 170*(sem % 4), 5, .10, sem, .6)*.35, 1))*v
def voz(seg, f, vs, amp=((0, 0), (.05, 1), (.72, .85), (1, 0)), v=1.0, sem=1, **k): return habla(seg, f, vs, amp, v=v*1.2, sem=sem, **{**dict(ronco=.10, aire=.14, talla=1.26, vib=.020, vib_hz=6.4), **k})

@suena('tijeras', 'golpe_')
def _(): return S.corto(2.15, *[(t, tris(v, 2 + i), 1) for i, (t, v) in enumerate(((.00, 1), (.17, .8), (.34, 1), (.60, .9), (.73, .7), (.86, 1), (.99, .75)))], (1.05, peinada(.34, .9, 4), 1), (1.32, zum(.34, 700, 3600, .5, .6, .3, 4), .7), (1.46, estrellitas(9, .55, 5, .05, base='D6'), .8), (1.50, tin(3520, 7, .7, 2, .7), .8))
@suena('tris', 'habito')
def _(): return S.corto(.46, (0, tris(.9, 3), 1), (.17, tris(1, 5), 1))
@suena('hola', 'voz')
def _(): return S.corto(1.20, (0, prr(.20, 236, .7, 4), 1), (.18, voz(.34, [(0, 262), (.4, 392), (1, 330)], [(0, 'm'), (.2, 'i'), (.6, 'a'), (1, 'u')], v=.9, sem=3), 1), (.56, voz(.50, [(0, 330), (.25, 440), (.7, 392), (1, 262)], [(0, 'a'), (.5, 'a'), (1, 'o')], v=1.0, sem=5), 1))
@suena('divino', 'voz')
def _(): return S.corto(1.75, (0, voz(.26, [(0, 294), (1, 330)], [(0, 'a'), (1, 'i')], v=.8, sem=2), 1), (.30, voz(.22, [(0, 330), (1, 349)], [(0, 'i'), (1, 'i')], v=.8, sem=3), 1), (.52, voz(.78, [(0, 349), (.18, 523), (.6, 494), (1, 330)], [(0, 'i'), (.3, 'i'), (.62, 'o'), (1, 'o')], ((0, 0), (.08, 1), (.7, .8), (1, 0)), v=1.1, sem=6, vib=.034), 1), (1.05, estrellitas(6, .4, 7, .06, base='A5'), .6))

if __name__ == '__main__': S.FUERTE.update(voz=-27.0, habito=-33.0, golpe_=-25.0); S.guarda(J, [n if n.startswith('pelu_') else 'pelu_' + n for n in sys.argv[1:]] or None)

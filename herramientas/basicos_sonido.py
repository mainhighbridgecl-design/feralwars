"""Los sonidos de los ataques básicos de las mascotas. Se oyen muchas veces seguidas: son cortos, suaves y sin cola, y el juego les cambia un poco el tono cada vez.
(El de Astarco está en astarco_sonido.py.)

    python3 herramientas/basicos_sonido.py [nombre nombre...]          (en juego3d/mascotas/<mascota>/sonidos/*.ogg)
"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from sinte import *
from efectos import T, sen, barrido, golpe_seco, metalico, crepitar, voz
from ardilla_sonido import pico, env, pop, glup, boing, tin, fuu, pum, tobogan
from cromante_sonido import en, hab, chapoteo
from zarpamiel_sonido import zarpa, shing, tierra
RAIZ = os.path.join(os.path.dirname(AQUI), 'juego3d/mascotas'); S = {}
def son(mascota):
    def f(g): S[g.__name__] = (mascota, g); return g
    return f
def baja(x, c): return x*np.exp(-np.arange(len(x))/SR/c)
def mojado(seg, f0, f1, k=0): n, t = T(seg); r = np.random.default_rng(k); m = np.interp(t, np.linspace(0, seg, max(4, int(seg*70))), r.uniform(.25, 1, max(4, int(seg*70)))); return pico(paso_banda(ruido(n, 70 + k), f0, f1)*env(n, .002, seg*.30)*m)

# --- Bastionte: el cuello que engancha, y piedra contra lo que sea. El golpe cae a los 0,12
@son('bastionte')
def cornada(): return en((fuu(.17, 260, 1500, .75), 0, .42), (pum(150, 56, .17, 1300), .12, 1.0), (pico(golpe_seco(330, 190, .07, .7, 2600)), .12, .62), (baja(pico(metalico(520, .20, (1, 1.52, 2.31, 3.4), 9)), .045), .122, .22), (tierra(.13, 90, .04), .13, .30))

# --- Cromante: junta, y ¡ptui! El globo sale a los 0,13
@son('cromante')
def escupo(): return en((tobogan(260, 430, .10, .0), 0, .28), (pico(paso_banda(ruido(int(.05*SR), 5), 1500, 8200)*env(int(.05*SR), .001, .011)), .125, .80), (hab(980, 520, .085, 'ui'), .130, .72), (pop(540, .06), .135, .60), (fuu(.14, 900, 3000, .3), .14, .26))
@son('cromante')
def plaf(): return en((mojado(.15, 350, 3600, 1), 0, .95), (pum(210, 88, .09, 1400), 0, .60), (pop(300, .07), .004, .55), (pop(620, .045), .055, .26), (pop(880, .04), .105, .16))

# --- Lumisán: infla la garganta y larga una burbuja de agua. Sale a los 0,17
@son('lumisan')
def chorrito(): return en((tobogan(300, 620, .13, .0), .02, .30), (glup(), .10, .42), (mojado(.13, 700, 4600, 2), .165, .70), (tobogan(900, 380, .10, .0), .165, .42), (hab(1180, 760, .09, 'uo'), .17, .30))
@son('lumisan')
def salpica(): return en((mojado(.20, 600, 6200, 3), 0, .90), (pum(180, 80, .08, 1200), 0, .45), (pop(420, .07), .006, .50), *[(pop(f, .045), a, v) for f, a, v in ((760, .05, .30), (1020, .085, .24), (680, .13, .20), (1240, .165, .14))])

# --- Zarpamiel: tres rayas y nada más
@son('zarpamiel')
def aranazo_1(): return ara(0)
@son('zarpamiel')
def aranazo_2(): return ara(1)
def ara(k): n = int(.09*SR); return en((pico(paso_banda(ruido(n, 80 + k), 1300, 8200)*env(n, .001, .017)), 0, .85), (pum(205 - 22*k, 84, .10, 1500), 0, .62), *[(pico(paso_banda(ruido(int(.04*SR), 84 + k + i), 2400, 8800)*env(int(.04*SR), .001, .010)), .015*(i + 1), .50) for i in range(2)], (shing(2700 + 380*k, .08), .004, .14))


if __name__ == '__main__':
    que = sys.argv[1:] or list(S)
    for q in que:
        m, g = S[q]; x = paso_alto(np.asarray(g(), float), 40); i = np.nonzero(np.abs(x) > np.abs(x).max()*10**(-48/20))[0]; x = x[:i[-1] + 1].copy(); f = min(int(.03*SR), len(x)); x[-f:] *= np.linspace(1, 0, f)
        x = np.tanh(x/np.abs(x).max()*1.35)/np.tanh(1.35)*.92; d = os.path.join(RAIZ, m, 'sonidos'); os.makedirs(d, exist_ok=True); guardar(x, os.path.join(d, q + '.ogg')); print(f'{m}/{q} {len(x)/SR:.2f}', end='  ', flush=True)
    print(len(que), 'sonidos')

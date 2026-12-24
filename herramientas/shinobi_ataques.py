"""Ataques del Sapo ninja: casi todos con sus armas (la estrella gigante, los kunais, los shurikens). Cada uno avisa, pega y vuelve a la guardia.

T_[nombre] = segundos en que pega (los usan el video, el sonido y, algún día, el juego). BL = dónde se para el rival de práctica.
"""
import math
import numpy as np
from prismas import *
from shinobi_poses import *
from shinobi_fx import *
from shinobi_clips import *
from shinobi_clips import GUARDIA_

BL = V(0, 0, 1.15); T_ = {}
FRENTE_D = dict(n=(1, 0, 0)); LADO_D = lugar('raiz', (.46, .46, .10), disco((1, 0, 0)))
SACA = [(.26, dict(mD=funda(), pec=(6, -14, 0), c='enojo', gojo=1), 's', .22)]                               # manotazo a la funda
def desenvaina(m, t=.27, dos=True):
    """Los kunais pasan de la funda a las manos (el segundo, de una mano a la otra, en un lanzamiento corto)."""
    kd, ki = kunai_en(m, 'D'), kunai_en(m, 'I'); K = [(t, dict(k0=kd), 'p', .02)]
    if dos: K += [(t, dict(k1=lugar('manoD', kd['p'], kd['g'])), 'p', .02), (t + .17, dict(k1=dict(ki, arco=.03)), 'l', .15)]
    return K
def envaina(t): return [(t, dict(mD=funda()), 's', .16), (t + .03, dict(k0=None, k1=None), 's', .12)]
FILO = lambda i, k, dura=.15, f=1.0: dict(k=k, a=(f'Kunai{i}', CASAK[i] + Y*.030), b=(f'Kunai{i}', CASAK[i] + Y*.235), dura=dura, f=f)
ASPA = lambda j, k, dura=.13, f=1.0, r=(.24, .50): dict(k=k, a=('Estrella', LOMO + rz(math.radians(23 + 90*j)) @ V(r[0], 0, 0)), b=('Estrella', LOMO + rz(math.radians(32 + 90*j)) @ V(r[1], 0, 0)), dura=dura, f=f)
CASAK = [None, None]
def salto_atras(t0, t1, z0, z1=0.0, alto=.24):
    """Vuelve a su lugar de un brinco."""
    return lambda t: (z0 + (z1 - z0)*suave((t - t0)/(t1 - t0)), alto*4*lim((t - t0)/(t1 - t0))*(1 - lim((t - t0)/(t1 - t0)))) if t > t0 else (None, 0.0)
def brinco(K, t0, t1, cara_='enojo'):
    """Claves de las patas y el cuerpo para el brinco de vuelta: se agacha, recoge las patas y cae amortiguando."""
    K += [(t0, dict(cad=(0, -.10, .02), cadg=(16, 0, 0), cin=(4, 0, 0), pec=(10, 0, 0), cab=(-18, 0, 0), c=cara_), 's', .14), (t0 + .10, dict(cad=(0, .01, 0), pD=pie(-.03, .06, .10, 6, 34), pI=pie(.02, .08, .16, -6, 34)), 'd', .10), (t1 - .04, dict(pD=pie(.05, .01, .02, 14, 0), pI=pie(-.05, .01, .08, -10, 0)), 's', .16), (t1 + .06, dict(cad=(0, -.10, 0), cadg=(12, -8, 0), pD=pie(.05, 0, -.06, 14), pI=pie(-.04, 0, .08, -8)), 'd', .09)]; return K
def con_suelo(q, l, x, z, yaw=0, y=0.0, talon=0.0): q['p' + l] = [(1, pie(x, y, z, yaw, talon, en='mundo'))]

# ------------------------------------------------------------------------------ kunais
def triple_corte(m):
    """Un, dos, ¡TRES! Avanza cortando: derecha, izquierda y un giro en el aire con los dos kunais."""
    T = 2.75; h1, h2, h3 = T_['Triple_corte'] = (.62, .94, 1.44); CASAK[:] = [c[0] for c in m.fundaK]
    K = [(0, {})] + SACA + desenvaina(m) + [
        (.50, dict(c='furia', cad=(-.02, -.10, -.05), cadg=(12, 34, 0), cin=(4, 16, 0), pec=(6, 26, 0), cab=(-20, -44, 0), mD=arma('D', (.44, .60, -.10), (.3, .7, -.6), (-.5, -.7, -.3), 'raiz', inv=False), mI=arma('I', (-.16, .42, .42), (.7, .3, .5), (0, -.3, -1))), 's', .20), (.50, paso('D', .03, -.12, 26)),
        (h1, dict(raiz=(0, 0, .38), cadg=(16, -22, 0), cin=(4, -14, 0), pec=(10, -30, 0), cab=(-24, 40, 0), mD=arma('D', (.02, .46, .52), (-.2, .1, 1), (-.8, -.5, -.1), 'raiz', inv=False)), 'a', .11), (h1 + .09, dict(mD=arma('D', (-.30, .34, .22), (-.9, -.3, .1), (-.2, -.9, -.4), 'raiz', inv=False)), 'd', .09), (h1, paso('I', -.03, .54, -4, .10), 'a', .16),
        (h2 - .10, dict(mI=arma('I', (-.46, .52, -.02), (-.4, .3, -.8), (.4, -.9, 0), 'raiz', inv=False), cadg=(14, -34, 0), pec=(8, -34, 0), cab=(-22, 50, 0)), 's', .16), (h2 - .02, paso('D', .03, .68, 10, .10), 's', .22),
        (h2, dict(raiz=(0, 0, .58), cadg=(16, 20, 0), cin=(4, 14, 0), pec=(10, 30, 0), cab=(-24, -40, 0), mI=arma('I', (-.02, .52, .52), (.2, .1, 1), (.8, -.5, -.1), 'raiz', inv=False)), 'a', .10), (h2 + .09, dict(mI=arma('I', (.30, .56, .24), (.9, .2, .1), (.2, -.9, -.4), 'raiz', inv=False)), 'd', .09),
        (h2 + .20, dict(cad=(0, -.13, 0), cadg=(18, 0, 0), pec=(16, 0, 0), cab=(-24, 0, 0), aplasta=.94, mD=arma('D', (.32, .34, -.12), (.2, -.3, -.9), (-1, 0, .1), 'raiz'), mI=arma('I', (-.32, .34, -.12), (-.2, -.3, -.9), (1, 0, .1), 'raiz')), 's', .13), (h2 + .20, paso('I', -.05, .72, -8, .06), 's', .16), (h2 + .30, dict(pD=pie(-.03, .04, .02, 8, 40), pI=pie(.03, .08, .08, -8, 40), aplasta=1.04, cad=(0, .02, 0), cadg=(-6, 0, 0), pec=(-14, 0, 0), cab=(4, 0, 0), mD=arma('D', (.30, .86, .08), (.1, .9, -.4), (-1, 0, 0), 'raiz', inv=False), mI=arma('I', (-.30, .86, .08), (-.1, .9, -.4), (1, 0, 0), 'raiz', inv=False)), 'd', .14),
        (h3, dict(cadg=(26, 0, 0), cin=(8, 0, 0), pec=(26, 0, 0), cab=(-42, 0, 0), aplasta=.92, cad=(0, -.13, 0), mD=arma('D', (-.14, .30, .46), (-.7, -.5, .5), (-.4, -.6, -.7), 'raiz', inv=False), mI=arma('I', (.14, .36, .50), (.7, -.5, .5), (.4, -.6, -.7), 'raiz', inv=False)), 'A', .11), (h3 - .02, pies(.05, .60, -.06, .86, 16, -14), 'a', .12), (h3 + .10, dict(aplasta=1, mD=arma('D', (-.30, .24, .20), (-.8, -.4, -.2), (-.2, -.8, -.5), 'raiz', inv=False), mI=arma('I', (.30, .28, .24), (.8, -.4, -.2), (.2, -.8, -.5), 'raiz', inv=False)), 'd', .10),
        (h3 + .34, dict(c='sereno', cad=(0, -.12, 0), pec=(18, 0, 0), cab=(-20, 0, 0)), 's', .16)]
    a, b = h3 + .62, h3 + .98; brinco(K, a, b, 'astuto'); K += envaina(b + .12) + [(T, dict(GUARDIA_), 's', .22)]; vu = salto_atras(a + .04, b, .76, 0, .26)
    def ex(t, q):
        z, y = vu(t); o = {}
        if z is not None: o['raiz'] = (0, y, z)
        elif t > h2: o['raiz'] = (0, .30*math.sin(math.pi*lim((t - h2 - .24)/(h3 - h2 - .24))), k1(t, (h2, .58), (h2 + .20, .56), (h3, .76))); o['gir'] = (0, -360*k1(t, (h2 + .23, 0), (h3 - .05, 1, 'l')) if t < h3 - .05 else 0, 0)
        e = [];
        if h1 - .10 < t < h1 + .22: e.append(FILO(0, 0))
        if h2 - .09 < t < h2 + .22: e.append(FILO(1, 1))
        if h2 + .24 < t < h3 + .24: e = [FILO(0, 0, .10), FILO(1, 1, .10)]
        o['estelas'] = tuple(e); return o
    fx = lambda t, c: une(chispa(0, t, h1, (.05, .52, 1.00), 1.5), chispa(1, t, h2, (-.05, .58, 1.12), 1.5), chispa(2, t, h3, (0, .50, 1.28), 2.3, .24), chispa(3, t, h3 + .04, (.22, .72, 1.24), 1.0), tajo(0, t, h1 - .02, (0, .50, .48), giro(0, 0, -24), .60, s=-1), tajo(1, t, h2 - .02, (0, .55, .62), giro(0, 0, -14), .60), tajo(2, t, h3 - .03, (0, .50, .74), giro(0, 0, 58), .66, .18), tajo(3, t, h3 - .03, (0, .50, .74), giro(0, 0, -58), .66, .18, s=-1), polvo(t, h1, (-.1, 0, .55), .20, (0, 3), s=.5), polvo(t, h2, (.1, 0, .80), .20, (3, 6), s=.5), polvo(t, h3, (0, 0, .98), .36, (6, 10)), dict(FxBrillo0=dict(p=(.20, .98, 1.25), s=1.5*campana(t, h3 + .42, .16), g=(0, 0, t*250))))
    return T, actuar(K, ex, fx, pestañea=(2.62,))

def corte_fantasma(m):
    """Se agacha, se le encienden los ojos... y ya está al otro lado. El corte llega después."""
    T = 3.05; D0 = .70; D1 = .84; C_ = 1.42; T_['Corte_fantasma'] = (C_, C_ + .07, C_ + .14); CASAK[:] = [c[0] for c in m.fundaK]; Z1 = 2.15
    K = [(0, {})] + SACA + desenvaina(m) + [
        (.52, dict(c='furia', cad=(0, -.155, -.06), cadg=(34, 14, 0), cin=(8, 6, 0), pec=(14, 10, 0), cab=(-54, -20, 0), mD=arma('D', (.40, .34, -.26), (.35, .30, -.9), (-.3, -1, 0)), mI=mano((-.12, .085, .40), 'raiz', (-.05, -.5, .9), (0, -1, -.3), 'garra', codo=(-1, .3, -.1)), k1=lugar('manoI', kunai_en(m, 'I')['p'], kunai_en(m, 'I')['g'])), 's', .22), (.52, pies(.05, -.34, -.04, .16, 26, -4, TD=0)), (D0, dict(cad=(0, -.170, -.09), aplasta=.93), 's', .16),
        (D0 + .05, dict(aplasta=1.0, cad=(0, -.09, .06), cadg=(44, 0, 0), pec=(14, -10, 0), cab=(-60, 10, 0), mD=arma('D', (.46, .46, .12), (.9, .05, .35), (0, -1, 0), inv=False), mI=arma('I', (-.46, .46, .12), (-.9, .05, .35), (0, -1, 0), inv=False), pD=pie(-.02, .06, -.42, 4, 60), pI=pie(.02, .02, .26, 0, 0)), 'd', .05),
        (D1 + .10, dict(cad=(0, -.15, -.02), cadg=(24, -24, 0), cin=(6, -8, 0), pec=(12, -16, 0), cab=(-34, 0, 0), c='sereno', mD=arma('D', (.48, .42, .02), (.85, .10, -.5), (-.2, -1, 0), inv=False), mI=arma('I', (-.10, .44, .40), (.9, .15, .3), (0, -.3, -1))), 's', .10), (D1 + .02, {**paso('D', .06, Z1 - .24, 30, 0), **paso('I', -.05, Z1 + .20, -6, 0)}, 'l', .06),
        (C_ - .16, dict(up=(-10, 24), lo=(14, 24)), 'f', .08), (C_ + .32, dict(c='astuto', cab=(-26, 8, 0)))]
    P0 = 2.02; K += [(P0 - .16, dict(cad=(0, -.05, 0), cadg=(4, 0, 0), pec=(4, 0, 0), cab=(-6, 0, 0), **junta_manos()), 's', .2), (P0 - .18, dict(k0=None, k1=None), 's', .14), (P0, dict(vis=0), 'p', .02), (P0 + .28, dict(vis=1), 'p', .02), (P0 + .10, dict(pD=pie(.035, 0, -.075, 12), pI=pie(-.03, 0, .085, -4)), 'p', .02), (P0 + .36, dict(cad=(0, -.09, 0), aplasta=.94), 'f', .08), (P0 + .52, dict(aplasta=1)), (T, dict(GUARDIA_), 's', .40)]
    def ex(t, q):
        z = k1(t, (D0, 0), (D1, Z1, 's'), (D1 + .26, Z1 + .10, 'd')) if t < P0 + .05 else 0.0; o = dict(raiz=(0, 0, z), viento=2.2*pulso(t, D0, D0 + .03, D1, D1 + .10))
        if D0 < t < D1 + .22: o['estelas'] = (FILO(0, 0, .24, 1.2), FILO(1, 1, .24, 1.2))
        return o
    def fx(t, c):
        o = une(junta(t, .34, D0, (0, .42, .10), .60, (0, 4)), polvo(t, D0, (0, 0, -.15), .30, (0, 6), .5, .9, dirige=(0, .10, -.45)), polvo(t, D1, (0, 0, Z1 - .1), .28, (6, 10), .4, .6, dirige=(0, .04, .30)), bocanada(t, P0 - .06, (0, .42, Z1), .40, (0, 8), .7, 1.8), bocanada(t, P0 + .20, (0, .42, .05), .40, (8, 16), .8, 1.8))
        for i, (a, g) in enumerate(((0, 32), (.07, -40), (.14, 4))): o.update(tajo(i, t, C_ + a, (0, .52, .62), giro(0, 0, g), .78, .20, s=1 if i % 2 else -1)); o.update(chispa(i, t, C_ + a, (.10*(i - 1), .50 + .10*i, 1.12), 1.7, .20))
        for i in range(3):          # sombras que van quedando en el camino
            u = (t - (D0 + .035 + .035*i))/.30
            if 0 < u < 1: o[f'FxClon{0 if i % 2 == 0 else 2}' if i < 2 else 'FxClon1'] = dict(p=(0, 0, .35 + .62*i), s=(1 - u*.15)*(1 if u < .75 else (1 - u)/.25))
        if D1 + .02 < t < C_ + .1: o['FxBrillo1'] = dict(p=c.espacio('Kunai0')[1](CASAK[0] + Y*.15), s=1.6*campana(t, D1 + .22, .16), g=(0, 0, t*260))
        return o
    return T, actuar(K, ex, fx)

def espalda_humo(m):
    """Bomba de humo: desaparece y sale por la espalda del rival."""
    T = 3.0; B = .44; A = .98; H = T_['Emboscada'] = 1.26; V_ = 1.86; CASAK[:] = [c[0] for c in m.fundaK]; kd = kunai_en(m, 'D')
    K = [(0, {}), (.18, dict(mI=mano((-.200, .300, -.090), 'raiz', (.2, -.8, -.5), (.9, 0, -.2), 'agarra', codo=(-1, .2, -.8)), pec=(6, 12, 0), c='astuto', cab=(-6, -10, 0)), 's', .17), (.34, dict(mI=mano((-.30, .78, .16), 'raiz', (-.1, 1, .2), (0, .2, 1), 'agarra'), pec=(-8, 10, 0), cad=(0, .01, 0), cab=(-10, 0, 0)), 's', .15), (B, dict(mI=mano((-.10, .26, .42), 'raiz', (0, -.6, .8), (0, -.8, -.5), 'abierta'), pec=(20, -6, 0), cad=(0, -.10, 0), cab=(-24, 0, 0)), 'A', .10), (B + .10, dict(vis=0), 'p', .02),
         (A - .06, dict(k0=kd, cad=(0, .0, 0), cadg=(0, 26, 0), pec=(-6, 26, 0), cab=(-6, -40, 0), c='furia', mD=arma('D', (.40, .74, -.04), (.2, .8, -.5), (-1, 0, .1), 'raiz', inv=False), mI=mano((-.20, .52, .36), 'raiz', (.1, .4, 1), (.4, -.9, 0), 'abierta'), pD=pie(.04, 0, -.10, 20), pI=pie(-.04, 0, .10, -8)), 'p', .02), (A, dict(vis=1), 'p', .02), (A + .10, dict(cad=(0, -.03, -.05)), 's', .1), (H - .11, dict(mD=arma('D', (.42, .80, -.12), (.2, .7, -.7), (-1, 0, .1), 'raiz', inv=False), cad=(0, .01, -.06)), 's', .12), (H, dict(mD=arma('D', (.02, .42, .50), (-.1, -.3, 1), (-.9, .2, 0), 'raiz', inv=False), cadg=(18, -20, 0), pec=(20, -30, 0), cab=(-30, 44, 0), cad=(0, -.10, .08)), 'A', .10), (H, dict(pD=pie(.03, 0, .16, 10)), 'a', .12), (H + .11, dict(mD=arma('D', (-.28, .28, .20), (-.8, -.5, .2), (-.3, -.7, -.5), 'raiz', inv=False)), 'd', .11),
         (H + .40, dict(c='astuto', cad=(0, -.04, 0), cadg=(4, 0, 0), pec=(2, 0, 0), cab=(-6, 0, 0), k0=None, mI=silencio('I'), mD=cadera_('D')), 's', .2), (V_, dict(vis=0), 'p', .02), (V_ + .02, dict(PARADO), 'p', .02), (V_ + .34, dict(vis=1), 'p', .02), (V_ + .42, dict(cad=(0, -.10, 0), aplasta=.94), 'f', .08), (V_ + .58, dict(aplasta=1)), (T, dict(GUARDIA_), 's', .44)]
    def ex(t, q):
        o = dict(raiz=(0, 0, 2.05 - .18*sube(t, H - .1, H)), gir=(0, 180, 0)) if B + .10 < t < V_ + .02 else dict(raiz=(0, 0, 0), gir=(0, 0, 0))
        if B + .1 < t < V_ + .02: o['eje'] = (0, .42, 0)
        o['estelas'] = (FILO(0, 0, .17),) if H - .09 < t < H + .24 else (); return o
    fx = lambda t, c: une(bocanada(t, B, (0, .34, .14), .46, (0, 16), .95, 2.0) if t < A - .10 else {}, bocanada(t, A - .10, (0, .40, 2.05), .36, (0, 8), .60, 1.6), dice('FxPuf', t, B + .02, B + .56, (.42, .92, .20), .95), chispa(0, t, H, (0, .55, 1.32), 2.1, .22), chispa(1, t, H + .03, (.2, .74, 1.3), 1.0), tajo(0, t, H - .02, (0, .50, 1.85), giro(0, 180, 0) @ giro(0, 0, -50), .64, .17, s=-1), bocanada(t, V_ - .08, (0, .40, 1.87), .36, (0, 8), .7, 1.7), bocanada(t, V_ + .24, (0, .42, .05), .38, (8, 16), .75, 1.7))
    return T, actuar(K, ex, fx, pestañea=(H + .5,))

def kunai_explosivo(m):
    """Clava un kunai con papel explosivo, da la espalda y no mira la explosión."""
    T = 3.35; L = .60; C_ = .74; B = 1.72; T_['Kunai_explosivo'] = (B,); P0 = V(.02, .16, 1.02); G0_ = disco((0, 0, 1)) @ rx(math.radians(150))
    K = [(0, {}), (.20, dict(mD=funda(), pec=(6, -14, 0), c='concentra'), 's', .18), (.46, dict(mD=mano((.44, .72, -.10), 'raiz', (-.1, .9, -.3), (-.2, .1, 1), 'pinza'), cad=(0, -.04, -.06), cadg=(0, 24, 0), pec=(-6, 24, 0), cab=(-6, -40, 0), mI=mano((-.14, .52, .40), 'raiz', (0, .3, 1), (.6, -.8, 0), 'dos')), 's', .24), (L, dict(mD=mano((.12, .50, .46), 'raiz', (-.1, -.2, 1), (-.4, -.9, 0), 'abierta'), cadg=(14, -20, 0), pec=(16, -24, 0), cab=(-20, 34, 0), cad=(0, -.08, .05)), 'A', .11), (L, paso('D', .02, .16, 6, .06), 'a', .14),
         (1.00, dict(c='astuto', cab=(-8, 0, 0), pec=(2, 0, 0), cadg=(4, 0, 0), cad=(0, -.03, 0), mD=cadera_('D'), mI=mano((-.10, .56, .38), 'raiz', (.3, 1, .1), (.8, 0, -.5), 'apunta')), 's', .26), (1.36, dict(cadg=(6, 0, 0), pec=(8, 0, 0), cab=(6, 0, 0), c='sereno', mD=mano((.345, .660, .040), 'cabeza', (-.25, 1, -.1), (-1, 0, 0), 'apunta', codo=(1, -.4, 0)), mI=mano((-.345, .660, .040), 'cabeza', (.25, 1, -.1), (1, 0, 0), 'apunta', codo=(-1, -.4, 0))), 's', .22), (1.22, pies(-.33, .02, .33, .02, 188, 172, TD=0), 's', .22),
         (B + .05, dict(cad=(0, -.09, .02), pec=(20, 0, 0), aplasta=.95), 'd', .06), (B + .30, dict(aplasta=1, pec=(4, 0, 0), cad=(0, -.04, 0))), (B + .55, dict(cab=(-10, 0, 0), up=(-10, 26), lo=(14, 26)), 'f', .12), (B + .80, dict(c='astuto', cab=(-6, 34, 4), mD=mano((.26, .62, .28), 'pecho', (.1, 1, .2), (0, .1, 1), 'dos'), mI=cadera_('I')), 's', .24), (B + 1.18, dict(PARADO), 's', .22), (T, dict(GUARDIA_), 's', .34)]
    G = [(B - .1, dict(gcab=(0, 60, 0))), (B + .06, dict(gri=(.03, 14, 0, 0), gI=(-120, 0, -20)), 'd', .06), (B + .3, dict(gri=(0, 0, 0, 0))), (B + .8, dict(gI=(0, 0, 0), gcab=(0, 0, 0)))]
    def ex(t, q): return dict(gir=(0, 180*sube(t, 1.02, 1.30) + 180*sube(t, B + 1.0, B + 1.30), 0), viento=2.4*pulso(t, B, B + .05, B + .35, B + .8))
    def fx(t, c):
        o = {}
        if .24 < t < B:
            if t < L: Re, f = c.espacio('manoD'); q = m.mano['D']; o['FxPapel0'] = dict(p=f(q['t']*.10), g=Re @ np.column_stack([np.cross(q['t'], q['p']), q['t'], q['p']]))
            else: u = lim((t - L)/(C_ - L)); a = V(.12, .55, .62); o['FxPapel0'] = dict(p=a + (P0 - a)*u, g=(118 + 22*u + (6*math.sin(t*60)*math.exp(-(t - C_)*9) if t > C_ else 0), 0, 0))
            if t > C_: o.update({f'FxEstrella{i}': dict(p=P0 + V(.05*math.sin(t*37 + i*2), .16 + .05*math.sin(t*51 + i), -.10), g=(0, 0, t*700 + 60*i), s=.40*(.6 + .4*math.sin(t*44 + i*2))) for i in range(2)})
        c0 = V(0, .42, 1.15); return une(o, polvo(t, C_, P0, .14, (0, 3), .35, .4), bocanada(t, B, c0, .52, (0, 8), .55, 3.4, .35, .9, 'FxFuego'), bocanada(t, B + .08, c0, .74, (0, 16), 1.25, 2.3, .55, .8), dice('FxPum', t, B + .02, B + .85, (.0, 1.35, 1.05), 1.35, tiembla=.012, gy=180), aro(0, t, B, (0, .02, 1.15), (.15, 1.5), .42, que='FxOnda'), aro(1, t, B + .06, (0, .02, 1.15), (.1, 1.1), .45, que='FxOnda'), chispa(2, t, B, c0, 4.2, .20), polvo(t, B + .02, (0, 0, 1.15), .95, (3, 10), .8, 1.1), dict(FxBrillo0=dict(p=c.espacio('cabeza')[1]((.14, .96, .30)), s=1.6*campana(t, B + .72, .16), g=(0, 0, t*200))))
    return T, actuar(K + G, ex, fx, pestañea=(3.1,))

# ------------------------------------------------------------------------------ la estrella gigante
def caida_del_cielo(m):
    """Salta, desaparece en humo... aparece un círculo rojo... y cae encima con la estrella."""
    T = 3.55; S0_, DES, AP = .34, .72, 1.62; H = 1.88; T_['Caida_del_cielo'] = (H,); Zb = 1.15; E1 = lugar('mundo', (0, .42, Zb), disco((0, .10, 1), 45)); arriba_ = lugar('raiz', (0, .13, .20), disco((0, .15, 1), 45))
    K = [(0, {}), (.26, dict(c='enojo', cad=(0, -.15, 0), cadg=(18, 0, 0), pec=(16, 0, 0), cab=(-30, 0, 0), aplasta=.92, mira=(0, 24), mD=mano((.32, .26, -.14), 'raiz', (.2, -.6, -.7), (-1, 0, 0), 'abierta'), mI=mano((-.32, .26, -.14), 'raiz', (-.2, -.6, -.7), (1, 0, 0), 'abierta')), 's', .25), (S0_ + .06, dict(cad=(0, .03, 0), cadg=(-4, 0, 0), pec=(-8, 0, 0), cab=(-12, 0, 0), aplasta=1.14, pD=pie(-.03, 0, -.02, 6, 66), pI=pie(.03, 0, -.02, -6, 66), mD=mano((.34, .22, -.06), 'raiz', (.2, -1, -.2), (-1, 0, 0), 'plana'), mI=mano((-.34, .22, -.06), 'raiz', (-.2, -1, -.2), (1, 0, 0), 'plana')), 'd', .08), (.60, dict(aplasta=1, **junta_manos())), (DES, dict(vis=0), 'p', .02),
         (AP - .10, dict(estrella=arriba_, mD=en_anillo(-1, (0, 1, 0)), mI=en_anillo(-1, (0, 1, 0)), c='furia', furia=1, cad=(0, 0, 0), cadg=(24, 0, 0), cin=(10, 0, 0), pec=(26, 0, 0), cab=(-40, 0, 0), pD=pie(.06, .22, -.10, 24, 30), pI=pie(-.06, .22, -.10, -24, 30)), 'p', .02), (AP, dict(vis=1), 'p', .02), (H, dict(estrella=E1), 'a', .05), (H + .02, dict(pD=pie(.09, .40, .06, 30, 10), pI=pie(-.09, .40, .06, -30, 10), cad=(0, -.05, 0), aplasta=.88), 'D', .05), (H + .14, dict(aplasta=1.03)), (H + .24, dict(aplasta=1, cab=(-34, 0, 0), furia=1)), (H + .52, dict(furia=0, c='enojo'))]
    a, b = 2.55, 2.98; K += [(a - .02, dict(cad=(0, -.10, 0), pec=(20, 0, 0)), 's', .14), (a + .14, dict(estrella=lugar('raiz', (.40, .50, .10), disco((.9, .1, .3), 45)), pD=pie(-.02, .16, .14, 0, 30), pI=pie(.02, .16, .14, 0, 30), mD=en_anillo(-1), mI=mano((-.32, .46, .14), 'raiz', (-.6, .2, .7), (0, -1, 0), 'abierta'), cad=(0, 0, 0), pec=(16, 0, 0), cab=(6, 0, 0)), 'd', .16), (b - .04, dict(pD=pie(.05, .02, 0, 14, 10), pI=pie(-.05, .02, .06, -10, 10), cadg=(4, 0, 0), cin=(3, 0, 0), pec=(4, 0, 0), cab=(-8, 0, 0)), 's', .18), (b + .05, dict(cad=(0, -.12, 0), cadg=(12, -8, 0), aplasta=.93, pD=pie(.05, 0, -.06, 14), pI=pie(-.04, 0, .08, -8)), 'd', .08), (b + .18, dict(aplasta=1)), (b + .26, dict(estrella=None, mD=lomo()), 's', .20), (T, dict(GUARDIA_), 's', .28)]
    def ex(t, q):
        o = {}
        if t < DES + .05: o['raiz'] = (0, 1.75*k1(t, (S0_, 0), (DES + .02, 1, 'd')), .18*sube(t, S0_, DES)); o['gir'] = (0, 540*k1(t, (S0_ + .08, 0), (DES + .1, 1, 'l')), 0)
        elif t < H + .02: o['raiz'] = (0, k1(t, (AP - .02, 2.65), (AP + .08, 2.55), (H, .46, 'a')), Zb - .16)
        elif t < a: o['raiz'] = (0, .46 + .05*campana(t, H + .13, .10), Zb - .16)
        else: u = lim((t - a)/(b - a)); s = suave(u)*.4 + u*.6; o['raiz'] = (0, .46*(1 - u) + 1.05*4*u*(1 - u)*.62, (Zb - .16)*(1 - s)); o['gir'] = (-360*suave(u) if u < 1 else 0, 0, 0)
        o['estelas'] = (ASPA(0, 0, .22, 1.3, (.10, .50)), ASPA(2, 1, .22, 1.3, (.10, .50))) if AP + .05 < t < H + .12 else (); return o
    def fx(t, c):
        o = {}; k = pulso(t, DES + .10, DES + .32, H - .02, H + .06)
        if k > .01: o['FxMarca'] = dict(p=(0, .012, Zb), g=(0, 180 + t*70, 0), s=(1.25 + .10*math.sin(t*16))*k); o['FxOnda2'] = dict(p=(0, .010, Zb), s=(k*(1.0 - .55*((t*1.7) % 1)), 1, k*(1.0 - .55*((t*1.7) % 1))))
        return une(o, polvo(t, S0_ + .02, (0, 0, 0), .34, (0, 10), .5, .9), bocanada(t, DES - .10, (0, 2.10, .16), .42, (0, 16), .85, 2.0) if t < AP - .2 else bocanada(t, H, (0, .10, Zb), .85, (0, 16), .95, 1.7, .10, .25), dice('FxPuf', t, DES, DES + .48, (.40, 2.35, .2), .9), chispa(0, t, H, (0, .30, Zb + .12), 3.6, .26), chispa(1, t, H + .03, (.35, .5, Zb), 1.6, .22), chispa(2, t, H + .05, (-.35, .45, Zb), 1.5, .22), aro(2, t, H, (0, .02, Zb), (.2, 1.55), .42, que='FxOnda') if t >= H + .06 else {}, aro(1, t, H + .05, (0, .02, Zb), (.15, 1.15), .46, que='FxOnda'), polvo(t, H, (0, 0, Zb), .95, (0, 10), .7, 1.3) if t > H - .01 else {})
    return T, actuar(K, ex, fx, pestañea=(3.3,))

def bumeran(m):
    """Lanza la estrella gigante, la dirige con los dedos y la ataja a la vuelta (con lo justo)."""
    T = 3.35; L = .78; V_ = 2.02; T_['Estrella_bumeran'] = (1.03, 1.72); plano_ = lambda i=0: disco((math.sin(i)*.12, 1, .10))
    ruta = [(L, V(.30, .52, .42)), (1.03, V(.06, .50, 1.15)), (1.32, V(-.55, .56, 2.35)), (1.45, V(-.10, .62, 2.62)), (1.56, V(.42, .58, 2.20)), (1.72, V(.10, .54, 1.18)), (V_, V(.40, .58, .30))]
    KR = [(t, np.asarray(p, float), 'f') for t, p in ruta]; vuela = lambda t: _curva(KR, t)
    K = [(0, {}), (.24, dict(mD=lomo(), pec=(2, -14, 0), c='enojo'), 's', .22), (.46, dict(estrella=lugar('raiz', (.48, .48, .02), disco((.7, .7, 0))), mD=en_anillo(-1, (0, -1, 0)), cadg=(6, 24, 0), pec=(6, 24, 0), cab=(-10, -34, 0), cad=(0, -.05, 0), mI=mano((-.20, .52, .36), 'raiz', (.2, .3, 1), (.5, -.8, 0), 'dos')), 's', .24), (.66, dict(estrella=lugar('raiz', (.42, .44, -.26), disco((.25, 1, 0))), cadg=(10, 54, 0), cin=(4, 16, 0), pec=(8, 30, 0), cab=(-14, -76, 0), cad=(.01, -.10, -.05), c='furia', furia=.8, pI=pie(-.02, .07, .10, 0, 0)), 's', .20), (L, dict(estrella=lugar('raiz', tuple(ruta[0][1]), disco((0, 1, .1))), cadg=(14, -26, 0), cin=(4, -14, 0), pec=(14, -26, 0), cab=(-22, 46, 0), cad=(0, -.10, .06), mD=en_anillo(-1, (0, -1, 0))), 'a', .12), (L, dict(pI=pie(-.04, 0, .26, -4)), 'a', .11), (L + .10, dict(mD=mano((-.16, .52, .44), 'raiz', (-.6, 0, .8), (-.3, -.9, -.2), 'abierta'), cadg=(14, -44, 0), pec=(16, -34, 0), cab=(-24, 60, 0)), 'd', .10),
         (1.14, dict(mD=mano((.16, .60, .42), 'raiz', (0, .5, 1), (-.5, -.9, .3), 'dos'), mI=mano((-.14, .46, .36), 'raiz', (.3, .9, .2), (.9, 0, -.2), 'dos'), cadg=(8, -8, 0), cin=(3, 0, 0), pec=(8, -6, 0), cab=(-14, 0, 0), c='concentra', cad=(0, -.06, .02), furia=.8), 's', .20), (1.42, dict(mD=mano((-.06, .74, .40), 'raiz', (-.4, 1, .4), (-.6, -.2, .8), 'dos'), cab=(-16, -10, 0)), 's', .22), (1.62, dict(mD=mano((.34, .66, .32), 'raiz', (.5, .8, .3), (-.8, .2, .5), 'dos'), cab=(-14, 14, 0), c='alerta'), 's', .18), (V_ - .10, dict(mD=mano((.44, .56, .26), 'raiz', (.3, .2, 1), (-.2, 1, 0), 'abierta'), c='susto', cadg=(4, 18, 0), pec=(0, 18, 0)), 's', .18),
         (V_, dict(estrella=lugar('raiz', tuple(ruta[-1][1]), disco((.1, 1, .1))), mD=en_anillo(-1, (0, -1, 0))), 's', .03), (V_ + .14, dict(estrella=lugar('raiz', (.42, .54, -.22), disco((.3, 1, 0), 60)), cadg=(-4, 52, 0), pec=(-6, 30, 0), cab=(-4, -60, 0), cad=(0, -.10, -.08), c='dolor', furia=0), 'd', .13), (V_ + .62, dict(estrella=lugar('raiz', (.46, .46, .10), disco((1, 0, 0), 90)), cadg=(4, 0, 0), cin=(3, 0, 0), pec=(4, 0, 0), cab=(-8, 0, 0), cad=(0, -.05, 0), c='sorpresa'), 's', .24), (V_ + .86, dict(c='astuto', cab=(-4, 0, 4))), (V_ + 1.02, dict(mD=lomo(), estrella=lugar('Pecho', tuple(LOMO), disco(a=90))), 's', .22), (T, dict(GUARDIA_, estrella=lugar('Pecho', tuple(LOMO), disco(a=90))), 's', .28)]
    def ex(t, q):
        o = dict(raiz=(0, 0, -.26*k1(t, (V_, 0), (V_ + .22, 1, 'd'), (V_ + .60, 1), (V_ + 1.0, 0, 's'))), gir=(0, 360*k1(t, (V_ + .12, 0), (V_ + .46, 1, 's')) if t < V_ + .46 else 0, 0))
        if L <= t < V_: p = vuela(t); o['estrella'] = [(1, lugar('mundo', tuple(p), disco((.10*math.sin(t*5), 1, .10*math.cos(t*5)))))]
        o['giro_e'] = -1500*(t - L) if L < t < V_ else (0 if t <= L else -1500*(V_ - L)); o['estelas'] = tuple(ASPA(j, i, .11, 1.0) for i, j in enumerate((0, 2))) if L + .02 < t < V_ + .05 else ()
        return o
    fx = lambda t, c: une(polvo(t, L, (0, 0, .10), .26, (0, 4), s=.6), chispa(0, t, 1.03, (0, .55, 1.12), 2.2, .22), chispa(1, t, 1.07, (.2, .7, 1.1), 1.1), chispa(2, t, 1.72, (0, .58, 1.22), 2.2, .22), chispa(3, t, 1.76, (-.2, .45, 1.2), 1.1), chispa(0, t, V_, (.42, .60, .42), 1.3, .16) if t > V_ - .01 else {}, polvo(t, V_ + .02, (0, 0, -.05), .30, (4, 10), .5, .8, dirige=(0, .03, .25)), sudor(t, V_ + .50, V_ + 1.0), aro(0, t, 1.03, (0, .5, 1.1), (.1, .55), .24), aro(2, t, 1.72, (0, .5, 1.1), (.1, .55), .24))
    G = [(V_ - .1, dict(gojo=1)), (V_ + .1, dict(gri=(.02, 0, 0, -20)), 'd', .08), (V_ + .5, dict(gri=(0, 0, 0, 0))), (V_ + .8, dict(gojo=0))]
    return T, actuar(K + G, ex, fx, pestañea=(1.0, 3.1))
def _curva(K, t):
    from shinobi_poses import _fluido
    # paramétrica por el tiempo con tangentes de Catmull (pasa redondo por cada punto)
    if t <= K[0][0]: return K[0][1]
    if t >= K[-1][0]: return K[-1][1]
    i = next(j for j in range(len(K) - 1) if t < K[j + 1][0]); a, b = K[i], K[i + 1]; h = b[0] - a[0]; u = (t - a[0])/h
    tg = lambda j: (K[min(len(K) - 1, j + 1)][1] - K[max(0, j - 1)][1])/(K[min(len(K) - 1, j + 1)][0] - K[max(0, j - 1)][0])*h
    return a[1]*(2*u**3 - 3*u*u + 1) + tg(i)*(u**3 - 2*u*u + u) + b[1]*(3*u*u - 2*u**3) + tg(i + 1)*(u**3 - u*u)

def rueda(m):
    """Se abraza a la estrella y rueda como una sierra. Al final queda mareadísimo."""
    T = 3.65; R0, R1_, R2_ = .62, 1.12, 1.72; T_['Rueda_de_cuchillas'] = (.86, .94, 1.02); ce = lugar('raiz', (0, .42, .02), disco((1, 0, 0)))
    bola_ = dict(cadg=(40, 0, 0), cin=(18, 0, 0), pec=(24, 0, 0), cab=(16, 0, 0), cad=(0, .02, -.04), pD=pie(-.01, .22, .20, 0, 20, rod=1.5), pI=pie(.01, .22, .20, 0, 20, rod=1.5), mD=mano((.20, .24, .22), 'raiz', (-.4, -.2, 1), (-1, 0, 0), 'puno'), mI=mano((-.20, .24, .22), 'raiz', (.4, -.2, 1), (1, 0, 0), 'puno'))
    K = [(0, {}), (.22, dict(mD=lomo(), c='enojo', pec=(2, -10, 0)), 's', .20), (.46, dict(estrella=lugar('raiz', (.10, .58, .36), disco((1, 0, .2))), mD=en_anillo(1, (-1, 0, 0)), mI=en_anillo(-1, (-1, 0, 0)), c='furia', furia=1, cad=(0, .02, 0), cadg=(-4, 0, 0), pec=(-8, 0, 0), cab=(-10, 0, 0), pD=pie(0, 0, 0, 8, 30), pI=pie(0, 0, 0, -8, 30)), 's', .24), (R0, dict(bola_, estrella=ce), 'a', .16), (R0 + .14, dict(c='concentra')), (R2_ - .02, dict(bola_)), (R2_ + .10, dict(estrella=lugar('raiz', (.46, .40, .06), disco((1, 0, .1))), mD=en_anillo(-1), mI=mano((-.36, .50, .20), 'raiz', (-.8, .3, .4), (0, -1, 0), 'abierta'), cadg=(10, 0, 0), cin=(4, 0, 0), pec=(8, 0, 0), cab=(-10, 0, 0), cad=(0, -.09, 0), pD=pie(.09, 0, .10, 22), pI=pie(-.09, 0, -.10, -22), furia=0, c='mareo'), 'd', .12), (R2_ + .60, dict(boca=6)), (R2_ + 1.25, dict(c='normal', boca=0), 'f', .1), (R2_ + 1.30, dict(cab=(-6, 0, 0)), 's', .1), (R2_ + 1.50, dict(mD=lomo(), estrella=None, c='serio'), 's', .22), (T, dict(GUARDIA_), 's', .30)]
    def ex(t, q):
        z = k1(t, (R0 - .04, 0), (R0, .02), (R1_, 2.05, 's'), (R1_ + .06, 2.05), (R2_, .05, 's')); gx = 360*4*k1(t, (R0 - .06, 0), (R1_ + .02, 1, 's')) - 360*3*k1(t, (R1_ + .02, 0), (R2_ - .02, 1, 's')) if t < R2_ - .02 else 0; y = .16*pulso(t, R0 - .10, R0, R2_ - .06, R2_ + .04) + .20*campana(t, R0 - .05, .12) + .10*campana(t, R1_ + .02, .10); o = dict(raiz=(0, y, z), gir=(gx, 0, 0), eje=(0, .42, .02))
        if R2_ + .12 < t < R2_ + 1.25: k = pulso(t, R2_ + .12, R2_ + .3, R2_ + 1.0, R2_ + 1.25); w = (t - R2_)*6.5; o.update({'+cad': (.05*math.sin(w)*k, 0, .03*math.cos(w)*k), '+pec': (7*math.cos(w)*k, 0, 7*math.sin(w)*k), '+cab': (11*math.cos(w - .6)*k, 0, 13*math.sin(w - .6)*k), '+gri': (0, 9*math.cos(w)*k, 0, 13*math.sin(w - 1)*k)})
        o['estelas'] = (ASPA(0, 0, .10, 1.0, (.36, .50)), ASPA(2, 1, .10, 1.0, (.36, .50))) if R0 < t < R2_ + .02 else (); return o
    def fx(t, c):
        o = {}
        if R0 < t < R2_:
            z = float(c.pr[2]); back = -1 if t < R1_ else 1
            for i in range(2): v = (t*7 + i*.5) % 1.0; o[f'FxEstrella{3 + i}'] = dict(p=(.06*(1 - 2*i), .06 + .10*v, z + back*.18), g=(0, 90, v*200), s=.75*(1 - v))
        for i, a in enumerate(T_['Rueda_de_cuchillas']): o.update(chispa(i, t, a, (.12*(i - 1), .35 + .18*i, 1.12), 2.0, .20))
        if t > R2_ + .15 and t < R2_ + 1.2:
            k = pulso(t, R2_ + .15, R2_ + .3, R2_ + 1.05, R2_ + 1.2)
            for i in range(4): a = TAU*(t*.7 + i/4); o[f'FxEstrella{i}'] = dict(p=c.espacio('cabeza')[1]((.28*math.cos(a), 1.06, .05 + .22*math.sin(a))), g=(0, 0, t*200 + i*40), s=.60*k)
        return une(o, polvo(t, R2_ + .02, (0, 0, .1), .4, (0, 10), .5, .9) if t > R2_ else {}, dice('FxPregunta', t, 9, 9.1, (0, 0, 0)))
    return T, actuar(K, ex, fx, pestañea=(R2_ + 1.32, 3.5))

def helice(m):
    """Remolino: gira con la estrella estirada y barre todo a la redonda."""
    T = 2.7; A, B = .62, 1.56; T_['Torbellino'] = (.80, 1.02, 1.26, 1.46); fu = lugar('raiz', (.50, .46, .10), disco((.12, 1, 0)))
    K = [(0, {}), (.22, dict(mD=lomo(), c='enojo', pec=(2, -12, 0)), 's', .20), (.50, dict(estrella=lugar('raiz', (.46, .42, -.18), disco((.2, 1, 0))), mD=en_anillo(-1, (0, -1, 0)), c='furia', furia=1, cad=(0, -.11, 0), cadg=(10, 44, 0), pec=(6, 26, 0), cab=(-14, -60, 0), mI=mano((-.24, .46, .32), 'raiz', (.3, .2, 1), (.4, -.9, 0), 'abierta')), 's', .25), (A + .06, dict(estrella=fu, cadg=(10, 0, 0), pec=(4, 0, -8), cab=(-12, 0, 0), cad=(0, -.04, 0), mI=mano((-.46, .54, .04), 'raiz', (-1, .1, .1), (0, -1, 0), 'abierta'), pD=pie(-.09, 0, .0, 0, 40), pI=pie(.09, .0, .0, 0, 40)), 'a', .14), (B, dict(cad=(0, -.02, 0))), (B + .14, dict(estrella=lugar('mundo', (.24, .40, .62), disco((1, .0, .25), 45)), cad=(0, -.15, .02), cadg=(22, -16, 0), pec=(20, -14, 0), cab=(-36, 20, 0), pD=pie(.08, 0, -.12, 24), pI=pie(-.07, 0, .16, -8), mD=en_anillo(-1, (0, 1, 0)), mI=mano((-.36, .52, -.14), 'raiz', (-.6, .5, -.6), (0, 1, 0), 'abierta'), aplasta=.93), 'a', .12), (B + .28, dict(aplasta=1, furia=0)), (B + .60, dict(c='astuto', cab=(-26, 0, 0)))]
    K += [(B + .82, dict(estrella=lugar('raiz', (.46, .46, .06), disco((1, 0, 0), 90)), mD=en_anillo(-1), cad=(0, -.04, 0), cadg=(4, -8, 0), pec=(2, -10, 0), cab=(-6, 6, 0)), 's', .2), (T - .20, dict(mD=lomo(), estrella=lugar('Pecho', tuple(LOMO), disco(a=90))), 's', .16), (T, dict(GUARDIA_, estrella=lugar('Pecho', tuple(LOMO), disco(a=90))), 's', .18)]
    def ex(t, q): return dict(gir=(0, -360*4*k1(t, (A - .04, 0), (B + .10, 1, 's')) if t < B + .10 else 0, 0), raiz=(0, .10*pulso(t, A, A + .2, B - .12, B + .10), .22*sube(t, A, B) - .22*sube(t, B + .55, B + .85)), estelas=(ASPA(0, 0, .16, 1.1), ASPA(2, 1, .16, 1.1)) if A - .05 < t < B + .16 else ())
    def fx(t, c):
        o = {}; k = pulso(t, A, A + .2, B - .05, B + .1)
        if k > .02:
            for i in range(12): a = -t*17 + i*TAU/12*1.0; v = (t*1.3 + i*.21) % 1.0; o[f'FxHoja{i}'] = dict(p=(math.cos(a)*(.55 + .45*v), .12 + .85*v, .2 + math.sin(a)*(.55 + .45*v)), g=(t*500 + i*50, t*300, i*40), s=1.3*k*math.sin(math.pi*v))
        for i, a in enumerate(T_['Torbellino']): o.update(chispa(i, t, a, (.10*math.sin(i*3), .50 + .06*i, 1.02), 1.7, .16))
        return une(o, chispa(4, t, B + .14, (.24, .05, .66), 1.8, .2), polvo(t, B + .14, (.24, 0, .62), .4, (0, 10), .5, .9) if t > B + .12 else {}, aro(0, t, B + .14, (.24, .02, .62), (.1, .8), .34, que='FxOnda'))
    return T, actuar(K, ex, fx, pestañea=(2.5,))

def bloqueo(m):
    """Se cubre con la estrella abierta, aguanta y devuelve el golpe de un empujón."""
    T = 2.05; H = T_['Bloqueo_estrella'] = .56; P = 1.10; fr = lambda z=.44, a=0: lugar('raiz', (0, .52, z), disco((0, .10, 1), a))
    K = [(0, {}), (.18, dict(mD=lomo(), c='alerta'), 's', .15), (.38, dict(estrella=fr(), mD=en_anillo(-1, (.3, 1, 0)), mI=en_anillo(-1, (-.3, 1, 0)), cad=(0, -.10, -.03), cadg=(14, 0, 0), pec=(8, 0, 0), cab=(-14, 0, 0), c='concentra', pD=pie(.05, 0, -.18, 24), pI=pie(-.04, 0, .14, -8)), 's', .20), (H + .05, dict(estrella=fr(.36), cad=(0, -.13, -.08), pec=(-4, 0, 0), cab=(-4, 0, 0), c='dolor', aplasta=.95), 'D', .05), (H + .28, dict(estrella=fr(.42), cad=(0, -.12, -.05), pec=(8, 0, 0), cab=(-16, 0, 0), c='enojo', aplasta=1)), (P - .14, dict(cad=(0, -.15, -.12), c='furia', estrella=fr(.32), pec=(0, 0, 0), furia=1), 's', .14), (P, dict(estrella=fr(.60), cad=(0, -.07, .12), cadg=(24, 0, 0), pec=(18, 0, 0), cab=(-34, 0, 0), pD=pie(.05, 0, -.18, 20, 30)), 'a', .10), (P + .28, dict(estrella=fr(.55)), 's', .1), (P + .52, dict(estrella=lugar('raiz', (.44, .48, .10), disco((1, 0, 0))), mD=en_anillo(-1), mI=cadera_('I'), cad=(0, -.03, 0), cadg=(4, 0, 0), pec=(2, -10, 0), cab=(-6, 0, 0), furia=0, c='astuto', pD=pie(.035, 0, -.075, 12), pI=pie(-.03, 0, .085, -4)), 's', .24), (P + .72, dict(estrella=None, mD=lomo()), 's', .18), (T, dict(GUARDIA_), 's', .22)]
    ex = lambda t, q: dict(raiz=(0, 0, -.14*k1(t, (H, 0), (H + .16, 1, 'd'), (P - .1, 1), (P, -.6, 'a'), (P + .3, -.6), (P + .6, 0))), giro_e=(5*math.sin((t - H)*60)*math.exp(-(t - H)*9) if t > H else 0) + 360*k1(t, (P - .05, 0), (P + .20, 1, 'd')) if t < P + .20 else 0)
    return T, actuar(K, ex, lambda t, c: une(chispa(0, t, H, (.06, .58, .50), 2.4, .22), chispa(1, t, H + .02, (-.14, .70, .50), 1.3), chispa(2, t, H + .05, (.20, .42, .50), 1.1), aro(0, t, H, (0, .54, .52), (.12, .60), .26), polvo(t, H + .02, (0, 0, -.1), .24, (0, 5), .4, .6), aro(2, t, P, (0, .54, .72), (.2, .95), .30), chispa(3, t, P, (0, .56, .95), 2.2, .2), polvo(t, P, (0, 0, .2), .3, (5, 10), .4, .6)), pestañea=(1.9,))

# ------------------------------------------------------------------------------ shurikens, patadas y cuerpo
def lluvia(m):
    """Salta girando y suelta un abanico de shurikens."""
    T = 2.6; S0_ = .30; F0 = .74; T_['Lluvia_de_shurikens'] = tuple(F0 + .16 + .045*i for i in range(5)); az = np.random.default_rng(5); DST = [V((i - 4.5)*.125 + az.uniform(-.04, .04), .055, 1.15 + az.uniform(-.30, .32)) for i in range(10)]
    sac = mano((-.215, .305, .035), 'raiz', (.35, -.75, -.2), (.95, 0, 0), 'agarra', codo=(-1, .1, -.6))
    K = [(0, {}), (.20, dict(mI=sac, mD=funda(), c='enojo', cad=(0, -.14, 0), cadg=(14, 0, 0), pec=(12, 0, 0), cab=(-22, 0, 0), aplasta=.93), 's', .19), (S0_ + .06, dict(cad=(0, .02, 0), cadg=(0, 0, 0), pec=(-6, 0, 0), aplasta=1.10, mD=mano((-.16, .52, .34), 'raiz', (-.8, .5, .2), (0, -.4, -1), 'pinza'), mI=mano((.16, .44, .36), 'raiz', (.8, .5, .2), (0, -.4, -1), 'pinza'), pD=pie(-.03, 0, 0, 0, 60), pI=pie(.03, 0, 0, 0, 60)), 'd', .09), (.52, dict(aplasta=1, pD=pie(-.02, .20, .10, 0, 30), pI=pie(.02, .14, .02, 0, 40), c='furia', cab=(0, 0, 0), pec=(10, 0, 0))), (F0, dict(mD=mano((.44, .60, .20), 'raiz', (.8, .1, .7), (.1, -1, .1), 'abierta'), mI=mano((-.44, .60, .20), 'raiz', (-.8, .1, .7), (-.1, -1, .1), 'abierta'), pec=(24, 0, 0), cadg=(18, 0, 0), cab=(-6, 0, 0)), 'A', .10), (1.02, dict(pD=pie(.05, .02, 0, 14, 20), pI=pie(-.05, .02, .06, -14, 20), cadg=(4, 0, 0), pec=(6, 0, 0), cab=(-10, 0, 0)), 's', .2), (1.16, dict(cad=(0, -.13, 0), cadg=(16, 0, 0), aplasta=.92, pD=pie(.07, 0, -.10, 20), pI=pie(-.06, 0, .12, -10), mD=mano((.40, .40, -.16), 'raiz', (.5, -.2, -.8), (0, 1, 0), 'plana'), mI=mano((-.12, .46, .38), 'raiz', (.2, 1, .1), (.9, 0, -.3), 'dos'), cab=(-26, 0, 0)), 'd', .10), (1.30, dict(aplasta=1)), (1.75, dict(c='astuto')), (T, dict(GUARDIA_), 's', .40)]
    ex = lambda t, q: dict(raiz=(0, .95*4*lim((t - S0_)/.78)*(1 - lim((t - S0_)/.78)), -.05*pulso(t, .3, .6, 1.6, 2.4)), gir=(0, 720*k1(t, (S0_ + .02, 0), (F0 - .06, 1, 's')) if t < F0 - .06 else 0, 0))
    def fx(t, c):
        o = {}
        for i in range(10):
            a = F0 + .022*(i % 5); b = a + .15; l = 'D' if i >= 5 else 'I'; o0 = V((.34 if l == 'D' else -.34), 1.45, .30)
            if a < t < 2.05: u = lim((t - a)/(b - a)); p = o0 + (DST[i] - o0)*u; gi = giro(0, 0, 0) @ lleva(Z, DST[i] - o0); o[f'FxShuriken{i}'] = dict(p=p, g=((90 - 62, i*50, 0) if u >= 1 else disco((0, 1, .3), t*2000)), s=1.9*(1 if t < 1.95 else (2.05 - t)/.10))
        for i in range(5): o.update(chispa(i, t, T_['Lluvia_de_shurikens'][i], DST[i*2] + V(0, .05 + (.45 if i in (1, 2, 3) else 0), 0), 1.2, .15))
        return une(o, polvo(t, S0_, (0, 0, 0), .28, (0, 5)), polvo(t, 1.10, (0, 0, 0), .34, (5, 10)), dict(FxBrillo0=dict(p=(0, 1.75, .3), s=1.6*campana(t, F0 - .08, .10), g=(0, 0, t*300))))
    return T, actuar(K, ex, fx, pestañea=(2.4,))

def patada(m):
    """Dos patadas giratorias seguidas, y la segunda con todo."""
    T = 1.95; h1, h2 = T_['Patada_giratoria'] = (.50, .86)
    ab = dict(mD=mano((.36, .50, .02), 'raiz', (.8, .2, -.3), (0, -1, 0), 'puno'), mI=mano((-.14, .50, .32), 'raiz', (.4, .6, .5), (.6, -.3, -.6), 'puno'))
    pat = lambda y, z, yaw=0: pie(-.10, y, z, yaw, -38, 0, 10); K = [(0, {}), (.20, dict(cad=(0, -.12, 0), cadg=(12, 30, 0), pec=(8, 24, 0), cab=(-18, -44, 0), c='enojo', **ab), 's', .19), (.38, dict(cad=(0, .02, 0), pD=pie(-.02, .16, .10, 0, 20), pI=pie(.03, 0, 0, -20, 34), pec=(-6, 0, 0), cadg=(-8, 0, 0), cab=(0, 0, 0)), 's', .16), (h1, dict(pD=pat(.36, .52), cadg=(-26, 0, 10), pec=(-14, 0, 0), cab=(22, 0, 0)), 'a', .11), (h1 + .10, dict(pD=pat(.30, .40)), 's', .09), (h2 - .12, dict(pD=pie(-.02, .18, .12, 0, 20), cadg=(-10, 0, 0), pI=pie(.04, .10, .02, -20, 40)), 's', .14), (h2, dict(pD=pat(.46, .62), cadg=(-30, 0, 14), pec=(-16, 0, 0), cab=(26, 0, 0), c='furia'), 'A', .10), (h2 + .10, dict(pD=pat(.36, .44)), 's', .09), (h2 + .30, dict(pD=pie(.05, 0, -.02, 16), pI=pie(-.05, 0, .10, -10), cad=(0, -.13, 0), cadg=(16, -14, 0), pec=(10, 10, 0), cab=(-24, 0, 0), aplasta=.93, mD=mano((.36, .40, -.10), 'raiz', (.3, -.1, -1), (0, 1, 0), 'plana'), mI=mano((-.08, .50, .40), 'raiz', (.1, .5, 1), (.6, -.7, 0), 'plana')), 'd', .14), (h2 + .44, dict(aplasta=1)), (T, dict(GUARDIA_), 's', .40)]
    ex = lambda t, q: dict(gir=(0, -360*k1(t, (.24, 0), (h1 - .02, 1, 's')) if t < h1 - .02 else (-360*k1(t, (h1 + .08, 0), (h2 - .02, 1, 's')) if t < h2 - .02 else 0), 0), raiz=(0, .22*campana(t, h2 - .06, .30) + .05*campana(t, h1, .12), .68*k1(t, (.24, 0), (h1, .62), (h2, 1), (1.42, 1), (1.72, 0, 's'))), estelas=(dict(k=0, a=('PieD', m.pata['D']['A']), b=('PieD', m.pata['D']['A'] + m.pata['D']['F']*.16), dura=.14, f=1.2),) if h1 - .12 < t < h1 + .1 or h2 - .13 < t < h2 + .1 else ())
    return T, actuar(K, ex, lambda t, c: une(chispa(0, t, h1, (0, .50, 1.02), 1.7), chispa(1, t, h2, (0, .62, 1.34), 2.6, .24), aro(0, t, h2, (0, .62, 1.32), (.12, .75), .28), tajo(0, t, h1 - .03, (0, .44, .35), giro(0, 0, 4), .68, .16), tajo(1, t, h2 - .03, (0, .58, .70), giro(0, 0, 8), .72, .18), polvo(t, .24, (0, 0, 0), .24, (0, 4), s=.6), polvo(t, h2 + .22, (0, 0, .5), .34, (4, 10))), pestañea=(1.8,))

def sustitucion(m):
    """¡Le pegaste! ...a un tronco. El sapo cae desde arriba con una patada."""
    T = 3.05; G0_, P, AP, H = .16, .30, 1.02, 1.30; T_['Sustitucion'] = (H,)
    K = [(0, {}), (G0_ + .07, dict(c='equis', cab=(-20, 14, 10), pec=(-16, 10, 0), cad=(0, -.03, -.05), mD=mano((.33, .44, .10), 'pecho', (.7, .2, .5), (0, -1, 0), 'abierta'), mI=mano((-.30, .52, .20), 'pecho', (-.6, .7, .3), (0, 0, 1), 'abierta')), 'D', .07), (P, dict(vis=0), 'p', .02), (AP - .06, dict(cad=(0, 0, 0), cadg=(-24, 0, 0), cin=(-6, 0, 0), pec=(-10, 0, 0), cab=(28, 0, 0), c='furia', pD=pie(-.08, .06, .42, 0, -30), pI=pie(.03, .20, .10, 0, 30), mD=mano((.40, .66, -.06), 'raiz', (.6, .6, -.4), (0, -.3, 1), 'puno'), mI=mano((-.36, .60, -.10), 'raiz', (-.6, .5, -.4), (0, -.3, 1), 'puno'), mira=(0, -20)), 'p', .02), (AP, dict(vis=1), 'p', .02), (H + .03, dict(pD=pie(-.08, .10, .28, 0, -30), aplasta=.92), 'D', .05), (H + .20, dict(pD=pie(-.02, .16, .12, 0, 20), pI=pie(.02, .16, .12, 0, 20), cadg=(24, 0, 0), pec=(20, 0, 0), cab=(6, 0, 0), aplasta=1, mD=mano((.24, .30, .20), 'raiz', (-.3, -.3, .8), (-1, 0, 0), 'puno'), mI=mano((-.24, .30, .20), 'raiz', (.3, -.3, .8), (1, 0, 0), 'puno')), 's', .16), (1.76, dict(pD=pie(.05, .01, .0, 14, 10), pI=pie(-.05, .01, .06, -14, 10), cadg=(4, 0, 0), pec=(4, 0, 0), cab=(-6, 0, 0)), 's', .16), (1.88, dict(cad=(0, -.13, 0), cadg=(14, -10, 0), cab=(-20, 0, 0), aplasta=.92, pD=pie(.06, 0, -.08, 18), pI=pie(-.05, 0, .10, -10), c='astuto', mira=(0, 0), mD=mano((.26, .60, .30), 'pecho', (.1, 1, .2), (0, .1, 1), 'dos'), mI=cadera_('I')), 'd', .10), (2.02, dict(aplasta=1)), (T, dict(GUARDIA_), 's', .40)]
    def ex(t, q):
        if P + .02 <= t < H: u = lim((t - AP)/(H - AP)); return dict(raiz=(0, 1.75 - 1.40*u**1.5, -.35 + 1.0*u), gir=(0, 0, 0))
        if t >= H: u = lim((t - H - .03)/.50); return dict(raiz=(0, .35*(1 - u) + 1.0*4*u*(1 - u)*.62, .65*(1 - suave(u))), gir=(-360*suave(lim((u - .05)/.9)) if u < .95 else 0, 0, 0))
        return {}
    def fx(t, c):
        o = {}
        if P - .02 < t < 2.55: y = k1(t, (P, .40), (P + .12, .52, 'd'), (P + .34, .305, 'a'), (P + .42, .36, 'd'), (P + .50, .305, 'a')); tb = sube(t, 1.05, 1.45); o['FxTronco'] = dict(p=(0, y - .16*tb**2, -.02 - .22*tb), g=(-88*tb**2 if tb < 1 else -88, 0, 12*math.sin(t*20)*math.exp(-(t - P)*4)*(1 - tb)), s=1.0*(1 if t < 2.4 else max(.002, (2.55 - t)/.15)))
        return une(o, chispa(0, t, G0_, (.04, .62, .36), 1.9, .18), bocanada(t, P - .10, (0, .45, .05), .46, (0, 16), .85, 2.1) if t < AP - .08 else bocanada(t, AP - .08, (0, 2.0, -.35), .34, (0, 10), .55, 1.4), dice('FxPuf', t, P, P + .5, (.42, .95, .2), .95), chispa(1, t, H, (0, .68, 1.05), 2.7, .24), aro(0, t, H, (0, .68, 1.05), (.12, .75), .28), chispa(2, t, H + .03, (.2, .85, 1.05), 1.2), polvo(t, 1.84, (0, 0, 0), .34), bocanada(t, 2.42, (0, .15, -.2), .22, (10, 16), .5, .9))
    return T, actuar(K, ex, fx, pestañea=(2.5,))

def clones_(m):
    """Multiplicación: tres sombras salen del humo y atacan una tras otra. Él remata."""
    T = 3.75; J = .92; C_ = (1.46, 1.66, 1.86); F_ = 2.32; T_['Clones_de_sombra'] = C_ + (F_,); SAL = (V(-.95, 0, -.10), V(0, 0, -.75), V(.95, 0, -.10))
    K = [(0, {}), (.24, dict(c='concentra', cad=(0, -.05, 0), cadg=(0, 0, 0), pec=(6, 0, 0), cab=(2, 0, 0), **junta_manos()), 's', .24), (.42, junta_manos((0, .47, .28), (.75, .60, .2), 'dos'), 's', .11), (.60, junta_manos((0, .52, .27), (-.75, .60, .2), 'puno'), 's', .11), (.80, dict(mD=mano((.02, .54, .30), 'pecho', (-1, .1, .1), (0, -.4, -1), 'sello', codo=(1, -.4, .1)), mI=mano((-.02, .50, .33), 'pecho', (0, 1, .1), (.3, 0, -1), 'sello', codo=(-1, -.6, .1))), 's', .13), (J, dict(c='furia', cad=(0, -.08, 0), cab=(-10, 0, 0), aplasta=.96), 's', .1), (J + .14, dict(aplasta=1)), (1.98, dict(cad=(0, -.13, 0), cadg=(18, 0, 0), pec=(14, 0, 0), cab=(-28, 0, 0), aplasta=.94, mD=mano((.36, .36, -.20), 'raiz', (.2, -.3, -.9), (-.6, .5, 0), 'puno'), mI=mano((-.16, .50, .36), 'raiz', (.2, .4, 1), (.6, -.7, 0), 'abierta')), 's', .14), (2.12, dict(cad=(0, 0, 0), aplasta=1.05, cadg=(8, 30, 0), pec=(0, 26, 0), cab=(-10, -40, 0), pD=pie(-.03, .06, -.16, 6, 46), pI=pie(.03, .14, .14, 0, 24), mD=mano((.42, .56, -.24), 'raiz', (.1, 0, -1), (-.3, -1, 0), 'puno')), 'd', .12), (F_, dict(mD=mano((.03, .56, .56), 'raiz', (0, 0, 1), (-.3, -1, 0), 'puno'), cadg=(18, -20, 0), pec=(14, -30, 0), cab=(-24, 40, 0), aplasta=1), 'A', .10), (F_ + .22, dict(pD=pie(.05, 0, -.10, 20), pI=pie(-.05, 0, .14, -8), cad=(0, -.12, 0), mD=mano((-.10, .50, .50), 'raiz', (-.2, 0, 1), (-.3, -1, 0), 'puno')), 'd', .16)]
    a, b = 2.86, 3.18; brinco(K, a, b, 'astuto'); K += [(T, dict(GUARDIA_), 's', .34)]; vu = salto_atras(a + .04, b, .56, 0, .22)
    def ex(t, q):
        z, y = vu(t)
        return dict(raiz=(0, y, z)) if z is not None else dict(raiz=(0, .30*4*lim((t - 2.02)/(F_ + .16 - 2.02))*(1 - lim((t - 2.02)/(F_ + .16 - 2.02))), .56*k1(t, (2.0, 0), (F_, .92, 'l'), (F_ + .2, 1, 'd'))))
    def fx(t, c):
        o = {}
        for i, (h, s) in enumerate(zip(C_, SAL)):
            sal_ = h - .34; k = k1(t, (J, 0), (J + .14, 1.08, 'd'), (J + .24, 1)); d = uni(BL - s); y0 = -.0
            if J < t < h + .16:
                u = k1(t, (sal_, 0), (h, 1, 'a'), (h + .16, 1.12, 'd')); L = float(np.linalg.norm(BL - s)) - .42; al = .42*math.sin(math.pi*lim((t - sal_)/(h + .12 - sal_))) if i == 1 else 0; tem = .012*math.sin(t*30 + i) if t < sal_ else 0; p = s + d*L*u + V(0, al + tem, 0); o[f'FxClon{i}'] = dict(p=p, g=(-10*math.sin(math.pi*u) if i == 1 else 0, math.degrees(math.atan2(d[0], d[2])), 0), s=max(.002, k*(1 if t < h + .10 else max(0, (h + .16 - t)/.06))*(1, 1, 1)[i]))
            o.update(chispa(i, t, h, (.10*(i - 1), .52 + .08*(i == 1), 1.06), 1.9, .20)); o.update(tajo(i, t, h - .03, BL + V(0, .52, 0) - d*.55, giro(0, math.degrees(math.atan2(d[0], d[2])), 0) @ giro(0, 0, (-30, 70, 30)[i]), .62, .17))
        if t < 1.40: [o.update(bocanada(t, J - .06, s + V(0, .42, 0), .34, (i*5, i*5 + 5), .62, 2.1)) for i, s in enumerate(SAL)]
        else: [o.update(bocanada(t, h + .10, BL + V(0, .45, -.35) + V(-.30 + .30*i, 0, 0), .26, (i*5, i*5 + 5), .55, 1.3)) for i, h in enumerate(C_)]
        for i, a_ in enumerate((.40, .58, .78)): o.update(chispa(3, t, a_, (0, .50, .42), .8, .13)) if t < .95 else None
        return une(o, chispa(4, t, F_, (0, .60, 1.10), 3.2, .26), aro(0, t, F_, (0, .60, 1.10), (.15, .95), .30), polvo(t, 2.02, (0, 0, 0), .24, (0, 4), s=.6), polvo(t, F_ + .20, (0, 0, .5), .30, (4, 10)))
    return T, actuar(K, ex, fx, pestañea=(3.55,))

# ------------------------------------------------------------------------------ cosas de sapo
def lenguetazo(m):
    """Le tira la lengua, lo engancha y lo recibe de un cabezazo."""
    T = 2.75; L, G0_, J, H = .56, .66, .86, 1.10; T_['Lenguetazo'] = (G0_, H)
    K = [(0, {}), (.20, dict(mI=jala_mascara(), c='astuto'), 's', .18), (.32, dict(mI=jala_mascara(.510), masc=0), 's', .11), (.46, dict(cab=(-26, 0, 0), pec=(-10, 0, 0), cad=(0, -.05, -.06), cach=1.15, c='concentra', mI=mano((-.32, .40, .04), 'raiz', (-.4, -.3, .8), (.6, -.8, 0), 'garra'), mD=mano((.32, .40, .04), 'raiz', (.4, -.3, .8), (-.6, -.8, 0), 'garra')), 's', .16), (L + .02, dict(cab=(-2, 0, 0), pec=(16, 0, 0), cad=(0, -.10, .06), boca=30, cach=.8, c='furia'), 'A', .08), (J - .04, dict(cad=(0, -.12, .02), pec=(12, 0, 0), pD=pie(.05, 0, -.16, 18), pI=pie(-.05, 0, .18, -8)), 's', .14), (H - .10, dict(cab=(-34, 0, 0), pec=(-16, 0, 0), cad=(0, -.08, -.10), mI=mano((-.36, .44, -.10), 'raiz', (-.4, -.1, -.8), (0, 1, 0), 'puno'), mD=mano((.36, .44, -.10), 'raiz', (.4, -.1, -.8), (0, 1, 0), 'puno')), 'a', .14), (H - .02, dict(boca=0, masc=0), 's', .08), (H, dict(cab=(24, 0, 0), pec=(26, 0, 0), cad=(0, -.09, .14), c='dolor'), 'A', .08), (H + .14, dict(cab=(4, 0, 0), pec=(6, 0, 0), cad=(0, -.05, 0)), 'd', .12), (H + .40, dict(c='mareo', cab=(-4, 0, 12)), 's', .16), (H + .62, dict(cab=(-4, 0, -12)), 's', .18), (H + .84, dict(c='normal', cab=(-6, 0, 0), mD=mano((.080, .800, .330), 'cabeza', (-.6, .7, -.2), (0, -.3, -1), 'plana', codo=(1, -.4, .2)), mI=cadera_('I')), 's', .18), (H + 1.12, dict(mI=jala_mascara(.530), mD=cadera_('D'), c='astuto'), 's', .16), (H + 1.26, dict(mI=jala_mascara(.615), masc=0), 's', .12), (H + 1.27, dict(masc=1), 'p', .01), (T, dict(GUARDIA_), 's', .34)]
    G = [(H + .02, dict(gojo=1, gri=(.05, 20, 0, 0)), 'd', .06), (H + .24, dict(gri=(0, 0, 0, 0)), 'a', .18), (T - .2, dict(gojo=0))]
    def fx(t, c):
        o = {}
        if L - .02 < t < H - .02:
            a = c.espacio('Mandibula')[1]((0, .668, .18)); b = V(0, .56, .98); u = k1(t, (L - .02, .05), (G0_, 1, 'd'), (J, 1), (H - .06, .22, 'a'), (H - .02, .04, 'l')); q = a + (b - a)*u; te = math.sin((t - G0_)*70)*.03*math.exp(-(t - G0_)*9) if t > G0_ else 0; o.update(lengua_(c, q, comba=(0, .10*(1 - sube(t, G0_, J)) + te, 0), gordo=.060)); o['FxLenguaP']['s'] = 1.5
        return une(o, chispa(0, t, G0_, (0, .58, 1.02), 1.5), chispa(1, t, H, (0, .74, .55), 3.0, .26), aro(0, t, H, (0, .74, .56), (.12, .80), .30), chispa(2, t, H + .03, (.24, .92, .5), 1.2), chispa(3, t, H + .04, (-.24, .88, .5), 1.1), polvo(t, H, (0, 0, .2), .30, (0, 6)), sudor(t, H + .3, H + .9))
    return T, actuar(K + G, None, fx, pestañea=(H + .95, 2.6))

def niebla(m):
    """Llena los cachetes y sopla una nube de veneno (la receta del afiche del husky no era mentira)."""
    T = 3.35; S0_, S1 = 1.00, 2.05; T_['Niebla_venenosa'] = (1.35, 1.60, 1.85)
    K = [(0, {}), (.20, dict(mI=jala_mascara(), c='astuto'), 's', .18), (.32, dict(mI=jala_mascara(.510), masc=0), 's', .11), (.60, dict(boca=9, cab=(-24, 0, 0), pec=(-12, 0, 0), cad=(0, .0, -.05), mI=mano((-.10, .36, .24), 'pecho', (.7, -.2, .3), (0, 0, -1), 'plana'), mD=mano((.10, .36, .24), 'pecho', (-.7, -.2, .3), (0, 0, -1), 'plana'), c='sorpresa'), 's', .26), (.82, dict(boca=0, cach=1.7, buche=1.9, c='concentra', cab=(-28, 0, 0))), (S0_, dict(cab=(-4, 0, 0), pec=(20, 0, 0), cad=(0, -.09, .05), boca=11, cach=1.5, c='dolor', mI=mano((-.17, .58, .42), 'raiz', (.1, .5, 1), (.9, -.2, 0), 'plana'), mD=mano((.17, .58, .42), 'raiz', (-.1, .5, 1), (-.9, -.2, 0), 'plana')), 'a', .12), (S1, dict(cach=.75, buche=1.0, boca=9, cab=(0, 0, 0)), 'f', .9), (S1 + .16, dict(boca=0, c='feliz', cab=(-8, 0, 0), pec=(2, 0, 0), cad=(0, -.03, 0))), (S1 + .44, dict(c='sorpresa', buche=1.6, mI=mano((-.050, .580, .365), 'cabeza', (.7, .6, .1), (0, 0, -1), 'plana'), mD=cadera_('D')), 's', .18), (S1 + .56, dict(boca=8, buche=1, cab=(-14, 0, 0)), 'd', .07), (S1 + .72, dict(boca=0, c='feliz')), (S1 + .92, dict(masc=1), 'p', .02), (T, dict(GUARDIA_), 's', .32)]
    G = [(.7, dict(gojo=1, gcab=(10, 0, 0))), (S1 + .5, dict(gI=(-70, 0, 20)), 's', .15)] + [(S1 + .62 + .1*i, dict(gI=(-70, 0, 20 - (44 if i % 2 == 0 else 0))), 'f', .09) for i in range(6)] + [(T - .05, dict(gI=(0, 0, 0), gojo=0, gcab=(0, 0, 0)))]
    def ex(t, q): return {'+cach': (.08*math.sin(t*60), .08*math.sin(t*60 + 1))} if S0_ < t < S1 else {}
    def fx(t, c):
        o = {}; b = c.espacio('Mandibula')[1]((0, .655, .30)); fin = S1 + .55
        for pref, N, vel, s0, s1, lar in (('FxVeneno', 10, 1.15, .5, 1.9, 1.25), ('FxBurbuja', 6, .95, .5, 1.6, 1.35), ('FxHumo', 10, 1.0, .4, 1.2, 1.15)):
            for i in range(N):
                na = S0_ + ((i + .5)/N)*(1/vel); k = math.floor((t - na)*vel) if t > na else -1
                if k < 0: continue
                n0 = na + k/vel; v = (t - n0)*vel
                if n0 > S1: v = 2
                if v >= 1: continue
                a = i*2.4 + k; r = .06 + .42*v; p = b + V(math.cos(a)*r, -.10*v + math.sin(a)*r*.55 + .05*math.sin(t*5 + i), .10 + lar*(1 - (1 - v)**1.8)); p[1] = max(.10, p[1]); o[f'{pref}{i}'] = dict(p=p, g=(t*80 + i*40, i*70, t*50), s=(s0 + (s1 - s0)*v)*(1 if v < .7 else (1 - v)/.3)*(1 if t < fin else 0.002))
        u = (t - S1 - .56)/.5
        if 0 < u < 1: o['FxVeneno0'] = dict(p=b + V(.05, .05 + .25*u, .08 + .10*u), s=1.0*math.sin(math.pi*u)); o['FxBurbuja0'] = dict(p=b + V(-.06, .10 + .30*u, .10), s=.9*math.sin(math.pi*u))
        return une(o, rubor(t, S1 + .5, T - .2))
    return T, actuar(K + G, ex, fx, pestañea=(.45, S1 + 1.1))

def croac_sonico(m):
    """Esta vez el croac es a propósito."""
    T = 3.0; H = T_['Croac_sonico'] = 1.02; F_ = 1.72
    K = [(0, {}), (.24, dict(mI=jala_mascara(), c='concentra'), 's', .22), (.36, dict(mI=jala_mascara(.510), masc=0), 's', .11), (.62, dict(cad=(0, -.13, -.03), cadg=(10, 0, 0), pec=(4, 0, 0), cab=(-26, 0, 0), pD=pie(.09, 0, -.06, 26), pI=pie(-.09, 0, .06, -26), mD=mano((.34, .30, .06), 'raiz', (.4, -.7, .4), (-.8, -.4, 0), 'puno'), mI=mano((-.34, .30, .06), 'raiz', (-.4, -.7, .4), (.8, -.4, 0), 'puno'), buche=1.8), 's', .26), (H - .08, dict(buche=3.6, cach=1.6, cab=(-36, 0, 0), pec=(-8, 0, 0), c='dolor', aplasta=.94)), (H, dict(buche=1.0, cach=.8, boca=36, cab=(-14, 0, 0), pec=(20, 0, 0), cad=(0, -.12, .08), c='furia', aplasta=1.04), 'A', .07), (F_, dict(boca=34)), (F_ + .14, dict(boca=6, aplasta=1, pec=(6, 0, 0), cab=(-8, 0, 0), c='sereno', cad=(0, -.07, 0))), (F_ + .46, dict(buche=1.35, boca=0), 's', .1), (F_ + .58, dict(boca=7, buche=1, cab=(-16, 0, 0), c='sorpresa'), 'd', .08), (F_ + .74, dict(boca=0, c='astuto', mI=jala_mascara(.530)), 's', .16), (F_ + .88, dict(mI=jala_mascara(.615), masc=0), 's', .12), (F_ + .89, dict(masc=1), 'p', .01), (T, dict(GUARDIA_), 's', .36)]
    G = [(.55, dict(gojo=1, gcab=(6, 0, 0))), (.78, dict(gI=(-140, 0, -46), gD=(-140, 0, 46), gcab=(30, 0, 0)), 's', .14), (F_ + .3, dict(gI=(-140, 0, -46), gD=(-140, 0, 46))), (F_ + .7, dict(gI=(0, 0, 0), gD=(0, 0, 0), gcab=(0, 0, 0))), (T - .1, dict(gojo=0))]
    def ex(t, q):
        k = pulso(t, H, H + .05, F_, F_ + .12); return dict(raiz=(0, 0, -.16*k1(t, (H, 0), (F_, 1, 'd'), (F_ + .5, 1), (T, 0, 's')))) | {'+boca': 5*math.sin(t*75)*k, '+cab': (2.2*math.sin(t*68)*k, 0, 1.6*math.sin(t*83)*k), '+cad': (.006*math.sin(t*90)*k, .006*math.sin(t*77)*k, 0), 'viento': 1.5*k, '+buche': .5*(1 + math.sin(t*40))*k}
    def fx(t, c):
        o = {}; b = c.espacio('cabeza')[1]((0, .62, .36)); b[1] = .56
        for i in range(4):
            for r in range(2):
                a = H + .02 + .17*i + .70*r*0; u = (t - a)/.52
                if r == 0 and 0 < u < 1: k = .08 + .44*u; o[f'FxAnillo{i}'] = dict(p=b + V(0, 0, .06 + 1.55*u), g=(0, 0, t*50), s=(k, k, k*max(.05, 1 - u)*1.3))
        return une(o, dice('FxCroac', t, H + .02, F_ + .12, (0, 1.30, .22), 1.15, tiembla=.014), polvo(t, H, (0, 0, .25), .40, (0, 10), .7, 1.0, dirige=(0, .05, .8)), aro(1, t, H, (0, .02, .4), (.2, 1.3), .5, que='FxOnda'), bocanada(t, F_ + .56, b + V(0, .04, .05), .12, (0, 4), .55, .55, .20), sudor(t, F_ + .1, F_ + .6), chispa(0, t, H + .24, (0, .55, 1.15), 1.6), chispa(1, t, H + .42, (.1, .65, 1.15), 1.6), chispa(2, t, H + .60, (-.1, .5, 1.2), 1.6))
    return T, actuar(K + G, ex, fx, pestañea=(F_ + .9,))

def invocacion(m):
    """Desenrolla el pergamino, golpea el suelo... y baja el pie del Gran Ancestro."""
    T = 4.6; S_, H, U = 1.18, 1.98, 3.05; T_['Invocacion'] = (H,)
    K = [(0, {}), (.26, dict(mD=mano((.18, .34, -.20), 'raiz', (-.6, .1, -.8), (-.2, -1, 0), 'agarra', codo=(1, .1, -.6)), pec=(4, -14, 0), c='concentra'), 's', .24), (.30, dict(perg=lugar('manoD', tuple(m.mano['D']['p']*.03), giro(0, 0, 90))), 's', .08), (.52, dict(mD=mano((.20, .56, .40), 'raiz', (-.3, .3, 1), (-.8, -.4, 0), 'agarra'), pec=(-4, 6, 0), cab=(-8, 0, 0)), 's', .20), (.66, dict(perg=lugar('raiz', (0, .06, .34), giro(0, 0, 0)), mD=mano((.10, .22, .46), 'raiz', (0, -.4, 1), (0, -1, -.2), 'abierta'), cad=(0, -.11, 0), cadg=(18, 0, 0), pec=(18, 0, 0), cab=(-30, 0, 0)), 'a', .13), (.88, dict(perg=lugar('raiz', (0, .045, 1.02), giro(720, 0, 0), .8)), 'd', .20), (.96, dict(cad=(0, -.02, 0), cadg=(4, 0, 0), pec=(-4, 0, 0), cab=(-10, 0, 0), mI=mano((-.02, .58, .32), 'pecho', (0, 1, .1), (.3, 0, -1), 'sello'), mD=mano((.36, .82, .14), 'raiz', (.2, 1, 0), (0, 0, 1), 'abierta'), c='furia'), 's', .20), (1.08, dict(cad=(0, .01, 0))), (S_, dict(mD=mano((.06, .075, .50), 'raiz', (-.1, -.15, 1), (0, -1, 0), 'plana', codo=(1, .4, .1)), cad=(0, -.15, .05), cadg=(34, -8, 0), cin=(8, 0, 0), pec=(26, -10, 0), cab=(-58, 14, 0), pI=pie(-.06, 0, .04, -14), pD=pie(.09, 0, -.20, 24, 22), aplasta=.95), 'A', .10), (S_ + .14, dict(aplasta=1)), (1.62, dict(mira=(0, 30), c='sorpresa')), (H - .04, dict(cab=(-62, 0, 0))), (H + .06, dict(c='susto', aplasta=1.06, raiz=(0, .06, -.06), mira=(0, 0)), 'd', .06), (H + .22, dict(raiz=(0, 0, -.10), aplasta=.95), 'a', .14), (H + .36, dict(aplasta=1)), (H + .60, dict(c='feliz', cadg=(6, 0, 0), cin=(3, 0, 0), pec=(4, 0, 0), cab=(-20, 0, 0), cad=(0, -.03, 0), mD=mano((.36, .70, .18), 'raiz', (.3, 1, 0), (0, 0, 1), 'puno'), mI=mano((-.36, .70, .18), 'raiz', (-.3, 1, 0), (0, 0, 1), 'puno'), pD=pie(.035, 0, -.075, 12), pI=pie(-.03, 0, .085, -4)), 's', .22), (U + .16, dict(c='sereno', **junta_manos((0, .50, .27), (0, 1, .1), 'plana')), 's', .22), (U + .40, dict(cadg=(30, 0, 0), cin=(10, 0, 0), pec=(26, 0, 0), cab=(14, 0, 0), cad=(0, -.02, -.05)), 's', .24), (U + .78, dict(cad=(0, -.02, -.05))), (T - .12, dict(perg=lugar('Cintura', tuple(m.piezas['Pergamino']['pivote']))), 's', .05), (T, dict(GUARDIA_, raiz=(0, 0, 0)), 's', .42)]
    G = [(H - .3, dict(gojo=1, gcab=(-24, 0, 0))), (H + .04, dict(gri=(.06, 0, 0, 0)), 'd', .06), (H + .24, dict(gri=(0, 0, 0, 0), gcab=(0, 0, 0)), 'a', .2), (U + .4, dict(gcab=(20, 0, 0))), (T - .3, dict(gcab=(0, 0, 0), gojo=0))]
    Zp = BL[2] + .06
    def ex(t, q):
        s = 1.0 if t < .92 or t > T - .10 else .002; o = {}
        if q['perg'] is not None and t > .90 and t < T - .12: o['perg'] = [(1, lugar('raiz', (0, .045, 1.02), giro(720, 0, 0), max(.002, .8*(1 - sube(t, .90, 1.0)))))]
        if t >= T - .16: o['perg'] = [(1, lugar('Cintura', tuple(m.piezas['Pergamino']['pivote']), (0, 0, 0), max(.002, k1(t, (T - .16, 0), (T - .02, 1, 'r')))))]
        if H < t < H + .5: k = math.exp(-(t - H)*9); o['+cab'] = (3*math.sin(t*70)*k, 0, 3*math.sin(t*80)*k)
        return o
    def fx(t, c):
        o = {}; ku = k1(t, (.66, 0), (.90, 1, 'd')); fuera_ = sube(t, H - .02, H + .04)
        if .66 < t < H + .04: o['FxRollo'] = dict(p=(0, 0, .30), s=(1, 1, max(.002, .78*ku*(1 - .98*fuera_))))
        k = pulso(t, S_, S_ + .18, H - .04, H + .02)
        if k > .01: o['FxMarca'] = dict(p=(0, .014, Zp), g=(0, 180 + t*50, 0), s=(1.6 + .1*math.sin(t*15))*k); r = 1 - ((t*1.5) % 1)*.7; o['FxOnda2'] = dict(p=(0, .012, Zp), s=(1.0*k*r, 1, 1.0*k*r))
        y = k1(t, (H - .20, 3.2), (H, 0, 'a'), (H + .05, .05, 'd'), (H + .10, 0, 'a'), (U - .16, 0), (U + .34, 3.4, 'a')); ap = 1.0 if H - .20 < t < U + .34 else .002
        if ap > .5: o['FxPata'] = dict(p=(0, y, Zp), s=(1, 1 - .10*campana(t, H + .03, .06), 1))
        o.update(junta(t, 1.00, S_, (.2, .6, .3), .5, (0, 3)))
        return une(o, aro(0, t, S_, (0, .02, .5), (.1, .7), .32, que='FxOnda') if t < H - .02 else aro(0, t, H, (0, .02, Zp), (.3, 1.9), .50, que='FxOnda'), aro(1, t, H + .06, (0, .02, Zp), (.3, 1.5), .5, que='FxOnda'), chispa(3, t, S_, (.06, .06, .54), 1.6, .2), polvo(t, S_, (.06, 0, .5), .3, (0, 10), .4, .6) if t < H - .05 else polvo(t, H, (0, 0, Zp), 1.25, (0, 10), .95, 1.9), bocanada(t, H, (0, .08, Zp), 1.05, (0, 16), 1.1, 2.0, .12, .22) if t < U - .1 else bocanada(t, U + .10, (0, 1.1, Zp + .1), .55, (0, 12), .8, 1.7, .6), dice('FxPum', t, H + .02, H + .95, (-.72, 1.22, .85), 1.30, tiembla=.012))
    return T, actuar(K + G, ex, fx, pestañea=(1.4, 2.9))

CLIPS = dict(Triple_corte=triple_corte, Corte_fantasma=corte_fantasma, Caida_del_cielo=caida_del_cielo, Estrella_bumeran=bumeran, Rueda_de_cuchillas=rueda, Torbellino=helice, Lluvia_de_shurikens=lluvia, Kunai_explosivo=kunai_explosivo, Emboscada=espalda_humo, Clones_de_sombra=clones_, Sustitucion=sustitucion, Patada_giratoria=patada, Lenguetazo=lenguetazo, Niebla_venenosa=niebla, Croac_sonico=croac_sonico, Invocacion=invocacion, Bloqueo_estrella=bloqueo)

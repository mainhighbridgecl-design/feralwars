"""Lince Comando: su guardia de Krav Maga, sus caras y todo lo que el motor (marcial.py) necesita saber de su cuerpo.

Cara: up, lo (abertura de los párpados en grados), ceno (enojo), ceja = (alto, giro), mira, pup (ancho, alto de la pupila), abre (tamaño del ojo), parp,
feliz, equis, mareo, amor, llama, agua (lágrimas al borde), boca (grados), comis (-1 triste, 1 sonrisa), grun (hocico arriba: muestra los colmillos),
lengua, cach, ore = (hacia atrás, hacia afuera) por oreja, cola = (alto, lado).
El Cabo Cascarón: pel = (alto, giros) del cuerpo, pcab, palD y palI = alas (al costado, adelante), pfeliz, pceja, ppico, pesc (1 = metido en el bolsillo), pcasco (grados de casco chueco).
Cosas: pollo, boina, carta, armo, manta, mari (mariposa), arbusto. None = en su lugar de siempre.
"""
import math
import numpy as np
from prismas import *
from marcial import *
import comando
from comando import KC, CUE, grande, TOE, A_J, GPIE

NADA = lugar('raiz', (0, .6, .5), s=.002); NADAP = lugar('piso', (0, .05, .5), s=.002)
OBJETOS = ('pollo', 'boina', 'carta', 'armo', 'manta', 'mari', 'arbusto')
GUARDIA = dict(cad=(0, -.045, .010), cadg=(7, 0, 0), cin=(3, 0, 0), pec=(8, 0, 0), tw=-40, cab=(-3, -2, 0), pD=pie(.105, .150, 3), pI=pie(-.120, -.150, -36, 20),
               mD=mano((.075, 1.000, .400), 'raiz', (-.10, 1, .30), (-.75, .05, .45), 'suave', codo=(.55, -1, .15)), mI=mano((-.085, .990, .285), 'raiz', (.10, 1, .22), (.75, .05, .40), 'suave', codo=(-.55, -1, .1)),
               up=(36, 36), lo=(36, 36), ceno=(9, 9), ceja=((-3, 9), (-3, 9)), mira=(0, 0), pup=(.85, 1.0), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, llama=0.0, agua=0.0, boca=0.0, comis=(0, 0), grun=0.0, lengua=0.0, cach=(.80, .80), ore=((0, 0), (0, 0)), cola=(0, 0),
               pel=(0, 0, 0, 0), pcab=(0, 0, 0), palD=(0, 0), palI=(0, 0), pfeliz=0.0, pceja=0.0, ppico=0.0, pesc=0.0, pcasco=0.0, pollo=None, boina=None, carta=NADA, armo=NADA, manta=NADAP, mari=NADA, arbusto=NADAP)
_c = lambda up, lo, ceno, al, an, pw=.85, ph=1.0, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, ph), feliz=0, equis=0, mareo=0, amor=0, llama=0, agua=0, grun=0), **k)
CARAS = dict(serio=_c(36, 36, 9, -3, 9), alerta=_c(46, 44, 6, 3, 8, .70), enojo=_c(28, 27, 20, -13, 22, .60, grun=.4), furia=_c(29, 26, 23, -14, 26, .45, 1, llama=1, grun=1.0), concentra=_c(25, 23, 14, -9, 16, .55), sorpresa=_c(62, 56, 0, 13, -10, 1.35, .85), susto=_c(66, 58, -4, 15, -20, .40, .45), miedo=_c(52, 46, -12, 6, -26, .5, .6), triste=_c(34, 46, -15, 3, -26, 1.7, 1), llora=_c(22, 26, -17, 0, -30, 1.8, 1, agua=1), emocion=_c(48, 48, -10, 8, -22, 2.1, 1.05, agua=1),
             aburrido=_c(14, 38, 2, -8, 2, 1.1), astuto=_c(20, 24, 9, -9, 14, .8), tierno=_c(44, 46, -4, 8, -14, 2.1, 1.05), sereno=_c(-12, 14, 0, 2, -4), feliz=_c(24, 24, 0, 9, -8, 1.5, 1, feliz=1), dolor=_c(-14, 9, 6, -10, 24, grun=.5), normal=_c(42, 42, 3, 3, 2, 1.2), equis=_c(-12, 14, 0, 6, -14, equis=1), mareo=_c(56, 52, 0, 8, -14, mareo=1), amor=_c(54, 50, 0, 12, -10, amor=1), caza=_c(56, 52, 2, 8, 2, 2.35, 1.10))

def cara(c, q, t):
    W, S, P = c.W, c.S, c.P; pon = c.pon; b = q['boca']; gr = float(q['grun']); pon('Mandibula', giro(b, 0, 0)); le = float(q['lengua']); pon('Lengua', giro(26*le, 5*le*math.sin(t*9), 0), (0, -.004*le, .060*le)); S['Lengua'] = np.array([1, 1, 1 + .25*le]); gi = c.gira = {}
    for i, (l, g) in enumerate(LADO):
        k = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*k; co = q['comis'][i]; pon('Comisura' + l, eje_giro(V(g*.8, -.2, .55), g*math.radians(46*co)), (0, .008*co, 0)); S['Comisura' + l] = np.ones(3)*(1 + .35*abs(co)); pon('Hocico' + l, eje_giro(Z, g*math.radians(14*gr)), (0, .007*gr + .0015*math.sin(t*3 + g)*(gr < .1), 0))
        ab = q['abre']; pon('Ojo' + l, giro(0, g*TOE, 0)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.75, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
        f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 14*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
        pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
        for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Llama', q['llama']*(1 + .10*math.sin(t*31 + g))), ('Agua', q['agua']*(1 + .06*math.sin(t*17 + g)))): v = float(v); pon(n + l, rz(g*t*7.0) if n == 'Mareo' else I3); S[n + l] = np.ones(3)*max(.002, v) if n != 'Llama' else np.maximum(.002, np.array([1, 1 + .16*math.sin(t*23 + g), 1])*v)
        o = c.m.oreja[l]; ba, fu = q['ore'][i]; pon('Oreja' + l, eje_giro(o['la'], math.radians(-ba)) @ eje_giro(o['fr'], math.radians(-g*fu)))
    y, x = q['cola']; gi['Cola0'] = giro(y, x, 0); gi['Cola1'] = giro(y*.6, x*.7, 0)

ACA = lambda c: None
def extra(c, q, t):
    """El Cabo Cascarón: actúa aparte, esté en el bolsillo o en el piso."""
    e = lim(float(q['pesc'])); y, *g = q['pel']; n = 'Pollo'; dentro = q['pollo'] is None; R, p = c.W[n], c.pos[n]; c.W[n], c.pos[n] = R @ giro(*g), p + R @ V(0, y - (.074*e if dentro else 0), 0)
    for h in c.m.familia['Pollo']:
        if h != n: c.W.pop(h, None)
    f = float(q['pfeliz']); c.pon('PolCuerpo'); c.pon('PolCabeza', giro(*q['pcab'])); c.pon('PolPico', giro(34*float(q['ppico']), 0, 0)); c.pon('PolCasco', giro(6*e, 0, float(q['pcasco'])), (0, -.010*e, 0))
    for l, s in LADO:
        a, d = q['pal' + l]; c.pon('PolAla' + l, rz(math.radians(s*a)) @ rx(math.radians(-d))); c.pon('PolOjo' + l); c.S['PolOjo' + l] = np.ones(3)*max(.002, 1 - f if f < .5 else .002); c.pon('PolFeliz' + l); c.S['PolFeliz' + l] = np.ones(3)*max(.002, f if f >= .5 else .002); c.pon('PolCeja' + l, rz(math.radians(s*16*float(q['pceja']))), (0, .0015*abs(float(q['pceja'])), 0))
    for h in c.m.familia['Pollo']:
        if h not in c.W: c.pon(h)

def montar(m):
    q = m.nido; m.raiz = 'Lince'; m.objetos = dict(pollo='Pollo', boina='Boina', carta='Carta', armo='Armonica2', manta='Manta', mari='Mariposa', arbusto='Arbusto')
    m.casa = dict(pollo=lugar('Pecho', tuple(m.polo), np.column_stack([q['t'], q['u'], q['n']])), boina=lugar('Cabeza', tuple(m.piezas['Boina']['pivote'])), carta=NADA, armo=NADA, manta=NADAP, mari=NADA, arbusto=NADAP)
    m.cara, m.extra = cara, extra; m.tobillo, m.bola, m.taco, m.gpie = A_J[1], .085, .050, GPIE; m.apoya = ['Cadera', 'Cintura', 'Pecho', 'Cabeza', 'MusloD', 'MusloI', 'BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI', 'PiernaD', 'PiernaI', 'PieD', 'PieI']
    m.cuelga = [('PatillaD', 3.4, .30, 20, .5, .05), ('PatillaI', 3.2, .30, 20, .5, .05), ('PincelD', 3.8, .22, 38, 1.0, 0), ('PincelI', 3.6, .22, 38, 1.0, 0), ('Chapas', 2.4, .20, 62, .5, .30), ('Cantimplora', 3.0, .26, 26, .2, .05), ('BolsaCarta', 3.8, .30, 14, .2, .02), ('Rollo', 3.6, .30, 12, .2, .02), ('Cola0', 3.4, .26, 40, .7, 0), ('Cola1', 3.0, .24, 45, .8, 0), ('Cola2', 2.8, .22, 45, .9, 0)]
    fam = lambda n: [n] + [k for h in m.orden if m.piezas[h]['padre'] == n for k in fam(h)]; m.familia = {'Pollo': fam('Pollo')}; m.rebota = [('Pollo', 'Pecho', 3.6, .22, .05, -.030, .045)]; m.salta = {'Pollo': ('Pecho', q['u'])}; m.dueno = {'Pollo': 'pollo'}; return m

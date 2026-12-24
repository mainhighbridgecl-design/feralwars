"""Zorrillo Granadero: su guardia con el lanzagranadas, sus caras y todo lo que el motor (marcial.py) necesita saber de su cuerpo.

Cara: up, lo (abertura de los párpados en grados), ceno (enojo), ceja = (alto, giro), mira, pup (ancho, alto de la pupila), abre (tamaño del ojo), parp,
feliz, equis, mareo, amor, llama, agua (lágrimas al borde), boca (grados), comis (-1 triste, 1 sonrisa), grun (hocico arriba), lengua, cach,
ore = (hacia atrás, hacia afuera) por oreja, nariz (1 = olfatea).
abraza = 1: sentado, la cola da la vuelta hasta la falda.   cola = (alto, lado, envuelve): alto 1 = parada entera, la señal de peligro; 0 = como siempre; -1 = arrastrando de pena. pelu = cuánto se le eriza.   ladea = 1: la cola entera hacia su derecha; -1: hacia su izquierda.
flor = 1 fresca, 0 marchita; petalos = cuántos le quedan.   carga = qué le queda en la bandolera (5 números).   tam = giro del tambor en grados.
Mechita: me = (alto, giros), mcab, mbD y mbI = brazos (al costado, adelante), mfeliz, mant (antenas: 1 paradas, -1 caídas).
El Cabo Cascarón: pel, pcab, palD, palI, pfeliz, pceja, ppico, pcasco, como en el lince.
Cosas: ver OBJETOS. None = en su lugar de siempre.
"""
import math
import numpy as np
from prismas import *
from marcial import *
import zorrillo
from zorrillo import KC, CUE, grande, TOE, A_J, GPIE, EJE_C

NADA = lugar('raiz', (0, .5, .5), s=.002); NADAP = lugar('piso', (0, .05, .5), s=.002)
COSAS = dict(casco='Casco', arma='Arma', mechita='Mechita', gn='GN', gt='GT', gc='GC', gh='GH', ga='GA', calce='Calce', mina='MinaO', colonia='Colonia', pala='PalaO', esponja='Esponja', trapo='Trapo', patito='Patito', ducha='Ducha', mesa='Mesa', plato='Plato', plato2='Plato2', cartel='Reservado', banca='Banca', foto='Foto', sacos='Sacos', pollo='Pollo', mascarita='MascaritaO')
OBJETOS = tuple(COSAS)
PISO = ('ducha', 'mesa', 'plato', 'plato2', 'cartel', 'banca', 'sacos', 'pollo', 'mina')
APUNTA = lugar('raiz', (.115, .500, .185), (1, 0, 0)); LISTA = lugar('Pecho', (.075, .500, .262), (26, -58, 6)); CUELGA = lugar('Cadera', (.262, .430, .030), (78, 12, 0))          # el arma: apuntando, descansando y colgada
A_ = zorrillo.KA
EMP = mano((0, -.036*A_, -.014*A_), 'Arma', (-.10, -.22, 1), (-1, 0, .05), 'agarra', codo=(.9, -.55, -.5)); FORE = mano((-.004, -.030*A_, .235*A_), 'Arma', (.30, .10, 1), (1, .10, -.2), 'agarra', codo=(-.75, -.9, .1)); BAJO_T = mano((-.018, -.090*A_, .150*A_), 'Arma', (.55, 0, .85), (.10, 1, 0), 'suave', codo=(-.75, -.9, .1))
GUARDIA = dict(cad=(0, -.028, 0), cadg=(4, 0, 0), cin=(3, 0, 0), pec=(6, 0, 0), tw=46, cab=(-1, -3, 0), pD=pie(.135, -.120, 48), pI=pie(-.110, .130, 4), mD=EMP, mI=FORE, arma=APUNTA,
               up=(38, 38), lo=(38, 38), ceno=(7, 7), ceja=((-2, 8), (-2, 8)), mira=(0, 0), pup=(.92, .92), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, llama=0.0, agua=0.0, boca=0.0, comis=(0, 0), grun=0.0, lengua=0.0, cach=(.86, .86), ore=((0, 0), (0, 0)), nariz=0.0,
               cola=(0, 0, 0), ladea=0.0, abraza=0.0, pelu=0.0, flor=1.0, petalos=9.0, carga=(1, 1, 1, 1, 1), tam=0.0, me=(0, 0, 0, 0), mcab=(0, 0, 0), mbD=(0, 0), mbI=(0, 0), mfeliz=0.0, mant=0.0,
               pel=(0, 0, 0, 0), pcab=(0, 0, 0), palD=(0, 0), palI=(0, 0), pfeliz=0.0, pceja=0.0, ppico=0.0, pcasco=0.0, **{k: (NADAP if k in PISO else NADA) for k in OBJETOS if k not in ('casco', 'arma', 'mechita', 'mascarita')}, casco=None, mechita=None, mascarita=None)
_c = lambda up, lo, ceno, al, an, pw=.92, ph=None, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, pw if ph is None else ph), feliz=0, equis=0, mareo=0, amor=0, llama=0, agua=0, grun=0), **k)
CARAS = dict(serio=_c(38, 38, 7, -2, 8), alerta=_c(50, 48, 4, 5, 6, .74), enojo=_c(30, 29, 18, -11, 20, .72, grun=.4), furia=_c(31, 28, 21, -12, 24, .6, llama=1, grun=1.0), concentra=_c(26, 25, 12, -7, 14, .70), sorpresa=_c(64, 58, 0, 14, -8, .78), susto=_c(68, 60, -4, 16, -18, .46), miedo=_c(54, 48, -12, 7, -26, .55), triste=_c(33, 48, -15, 3, -27, 1.28), llora=_c(23, 26, -17, 1, -31, 1.30, agua=1), emocion=_c(52, 52, -10, 9, -22, 1.45, agua=1),
             aburrido=_c(13, 38, 2, -7, 2, 1.0), astuto=_c(20, 25, 8, -8, 13, .85), tierno=_c(48, 48, -4, 9, -13, 1.40), sereno=_c(-12, 14, 0, 2, -4), feliz=_c(24, 24, 0, 10, -8, 1.2, feliz=1), dolor=_c(-14, 9, 6, -9, 24, grun=.5), normal=_c(44, 44, 2, 3, 2, 1.02), equis=_c(-12, 14, 0, 6, -14, equis=1), mareo=_c(56, 52, 0, 8, -14, mareo=1), amor=_c(54, 50, 0, 12, -10, amor=1), verguenza=_c(36, 50, -13, 8, -24, .85), orgullo=_c(17, 34, 0, 6, -5, .95), asco=_c(22, 14, 6, -4, 16, .8, grun=.8), esfuerzo=_c(12, 8, 15, -9, 19, .7, grun=.7), ilusion=_c(56, 54, -5, 13, -13, 1.48))

ALTO, BAJA = (43, -10, -12, -17, -18, -22), (-50, -15, -4, -12, -18, -18)
def cara(c, q, t):
    S = c.S; pon = c.pon; b = q['boca']; gr = float(q['grun']); pon('Mandibula', giro(b, 0, 0)); le = float(q['lengua']); pon('Lengua', giro(24*le, 5*le*math.sin(t*9), 0), (0, -.004*le, .055*le)); S['Lengua'] = np.array([1, 1, 1 + .25*le]); gi = c.gira = {}
    ol = float(q['nariz']); pon('Nariz', giro(-10*gr - 7*ol*math.sin(t*26), 0, 5*ol*math.sin(t*19)), (0, .005*gr + .0028*ol*math.sin(t*26) + .0008*math.sin(t*4.1), 0)); S['Nariz'] = np.ones(3)*(1 + .07*ol*math.sin(t*26))
    for i, (l, g) in enumerate(LADO):
        k = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*k; co = q['comis'][i]; pon('Comisura' + l, eje_giro(V(g*.8, -.2, .55), g*math.radians(46*co)), (0, .008*co, 0)); S['Comisura' + l] = np.ones(3)*(1 + .35*abs(co)); pon('Hocico' + l, eje_giro(Z, g*math.radians(14*gr)), (0, .006*gr + .0015*math.sin(t*3 + g)*(gr < .1) + .0016*ol*math.sin(t*26 + g), 0))
        ab = q['abre']; pon('Ojo' + l, giro(0, g*TOE, 0)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.75, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
        f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 14*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
        pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
        for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Llama', q['llama']*(1 + .10*math.sin(t*31 + g))), ('Agua', q['agua']*(1 + .06*math.sin(t*17 + g)))): v = float(v); pon(n + l, rz(g*t*7.0) if n == 'Mareo' else I3); S[n + l] = np.ones(3)*max(.002, v) if n != 'Llama' else np.maximum(.002, np.array([1, 1 + .16*math.sin(t*23 + g), 1])*v)
        o = c.m.oreja[l]; ba, fu = q['ore'][i]; pon('Oreja' + l, eje_giro(o['la'], math.radians(-ba)) @ eje_giro(o['fr'], math.radians(-g*fu)))
    v, la, en = (float(x) for x in q['cola']); K = ALTO if v > 0 else BAJA; pe = float(q['pelu'])
    for i in range(6): gi[f'Cola{i}'] = giro(K[i]*abs(v) + 1.6*math.sin(t*1.7 - i*.7), en*(.6 if i == 0 else 1.0)*24, la*(3 + 3.2*i) + 1.3*math.sin(t*2.3 - i*.8) + pe*2.2*math.sin(t*47 + i*1.9)*(v > .5))
    lad = float(q['ladea'])
    if abs(lad) > .01: gi['Cola0'] = mezcla_giro(gi['Cola0'], giro(0, 0, -84*(1 if lad > 0 else -1)), abs(lad))          # de espaldas en el piso la cola sale por un costado: si apunta derecho al suelo, salta de adelante a atrás
    ab = lim(float(q['abraza']))
    if ab > .001:
        for i, R in enumerate(c.m.abrazo): gi[f'Cola{i}'] = mezcla_giro(gi[f'Cola{i}'], R, ab)          # sentado, la cola da la vuelta y queda en la falda
    S['Cola0'] = np.ones(3)*(1 + .17*pe)

def _otra_vez(c, raiz):
    """Lo que cuelga de un objeto se vuelve a ubicar después de moverlo."""
    for h in c.m.familia[raiz]:
        if h != raiz: c.W.pop(h, None)
def extra(c, q, t):
    """La margarita, Mechita, el Cabo, el tambor y lo que queda en la bandolera."""
    S, m = c.S, c.m; f = lim(float(q['flor'])); fn = m.flor; m_ = 1 - f; eje = uni(np.cross(V(-.55, .85, .42), V(-.55, -1, .75))); vv = math.sin(t*2.1)*2.5*f; c.pon('Tallo0', eje_giro(eje, math.radians(46*m_ + vv))); c.pon('Tallo1', eje_giro(eje, math.radians(64*m_ + vv*1.4))); c.pon('Flor', eje_giro(eje, math.radians(26*m_ + vv)))
    for k in range(9): a = TAU*k/9; o = fn['S']*math.cos(a) + fn['U']*math.sin(a); e = np.cross(o, fn['n']); c.pon(f'Petalo{k}', eje_giro(e, math.radians((44 + 12*math.sin(k*2.3))*m_ - 5*f*math.sin(t*2.6 + k)*.4))); S[f'Petalo{k}'] = np.ones(3)*(max(.002, (1 - .18*m_)*lim(float(q['petalos']) - k)))
    c.pon('Tambor', rz(math.radians(float(q['tam'])))); vis = S.get('Arma', np.ones(3))
    for k in range(5): c.pon(f'Carga{k}'); S[f'Carga{k}'] = np.ones(3)*max(.002, float(q['carga'][k]))
    # Mechita
    n = 'Mechita'; y, *g = q['me']; R, p = c.W[n], c.pos[n]; c.W[n], c.pos[n] = R @ giro(*g), p + R @ V(0, y, 0); _otra_vez(c, n); h = float(q['mfeliz']); an = float(q['mant']); c.pon('MeCuerpo', I3, (0, .0025*math.sin(t*5.2), 0)); c.pon('MeCabeza', giro(*q['mcab']))
    for l, s in LADO: c.pon('MeOjo' + l); S['MeOjo' + l] = np.ones(3)*max(.002, 1 - h if h < .5 else .002); c.pon('MeFeliz' + l); S['MeFeliz' + l] = np.ones(3)*max(.002, h if h >= .5 else .002); a, d = q['mb' + l]; c.pon('MeBrazo' + l, rz(math.radians(s*a)) @ rx(math.radians(-d))); c.pon('MeAnt' + l, giro(-10*an + 34*max(0, -an) + 5*math.sin(t*6.1 + s), 0, -s*(8*math.sin(t*3.7 + s) - 46*max(0, -an))))
    # el Cabo Cascarón
    y, *g = q['pel']; n = 'Pollo'; R, p = c.W[n], c.pos[n]; c.W[n], c.pos[n] = R @ giro(*g), p + R @ V(0, y, 0); _otra_vez(c, n); f = float(q['pfeliz']); c.pon('PolCuerpo'); c.pon('PolCabeza', giro(*q['pcab'])); c.pon('PolPico', giro(34*float(q['ppico']), 0, 0)); c.pon('PolCasco', giro(0, 0, float(q['pcasco'])))
    for l, s in LADO: a, d = q['pal' + l]; c.pon('PolAla' + l, rz(math.radians(s*a)) @ rx(math.radians(-d))); c.pon('PolOjo' + l); S['PolOjo' + l] = np.ones(3)*max(.002, 1 - f if f < .5 else .002); c.pon('PolFeliz' + l); S['PolFeliz' + l] = np.ones(3)*max(.002, f if f >= .5 else .002); c.pon('PolCeja' + l, rz(math.radians(s*16*float(q['pceja']))), (0, .0015*abs(float(q['pceja'])), 0))
    for r in ('Mechita', 'Pollo'):
        for h_ in m.familia[r]:
            if h_ not in c.W: c.pon(h_)

LOMO = grande(V(0, 1.232, -.004))          # el mejor asiento de Mechita: arriba del casco
def abrazo_():
    """Los seis giros que llevan la cola por el piso, alrededor de la cadera, hasta las manos."""
    C_ = [q[0] for q in zorrillo.COLA]; C_ = C_[:6] + [C_[7]]; P = [V(0, .452, -.17), V(-.12, .425, -.235), V(-.30, .415, -.21), V(-.455, .425, -.05), V(-.475, .45, .16), V(-.36, .52, .335), V(-.04, .62, .43)]; W = I3; o = []
    for i in range(6): W2 = lleva(W @ (C_[i + 1] - C_[i]), P[i + 1] - P[i]) @ W; o.append(W.T @ W2); W = W2
    return o
def montar(m):
    m.abrazo = abrazo_()
    m.raiz = 'Zorrillo'; m.objetos = dict(COSAS); p = m.piezas['MascaritaC']['pivote'].copy(); o = zorrillo.rumbo(98, 0)
    m.casa = dict({k: (NADAP if k in PISO else NADA) for k in COSAS}, casco=lugar('Cabeza', tuple(m.piezas['Casco']['pivote'])), arma=CUELGA, mechita=lugar('Casco', tuple(LOMO)), mascarita=lugar('raiz', (0, .4, 0), s=.002))
    m.cara, m.extra = cara, extra; m.tobillo, m.bola, m.taco, m.gpie = A_J[1], .090, .055, GPIE; m.apoya = ['Cadera', 'Cintura', 'Pecho', 'Cabeza', 'Casco', 'MusloD', 'MusloI', 'BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI', 'PiernaD', 'PiernaI', 'PieD', 'PieI']
    m.cuelga = [(f'Cola{i}', 4.2 - .22*i, 1.0, 8.5 + 1.6*i, .20 + .10*i, .01) for i in range(6)] + [('Letrero', 2.6, .20, 55, .4, .30), ('PatillaD', 3.4, .30, 18, .5, .05), ('PatillaI', 3.2, .30, 18, .5, .05), ('BarbijoD', 2.5, .20, 60, .5, .30), ('BarbijoI', 2.3, .20, 60, .5, .30), ('Mascara', 2.9, .26, 26, .2, .05), ('JabonC', 2.5, .20, 48, .3, .30), ('Funda', 3.6, .30, 12, .2, .02), ('MascaritaC', 3.1, .26, 24, .2, .05)]
    fam = lambda n: [n] + [k for h in m.orden if m.piezas[h]['padre'] == n for k in fam(h)]; m.familia = {'Pollo': fam('Pollo'), 'Mechita': fam('Mechita')}; m.rebota = []; m.salta = {}; m.dueno = {}; return m

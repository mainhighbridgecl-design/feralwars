"""Bisonte Blindado: su guardia con el escudo, sus caras y todo lo que el motor (marcial.py) necesita saber de su cuerpo.

Cara: up, lo (abertura de los párpados en grados), ceno (enojo), ceja = (alto, giro), mira, pup (ancho, alto de la pupila), abre (tamaño del ojo), parp,
feliz, equis, mareo, amor, llama, agua (lágrimas al borde), boca (grados), comis (-1 triste, 1 sonrisa), grun (labio arriba), lengua, cach,
ore = (hacia atrás, hacia afuera) por oreja, nariz (1 = olfatea), sopla (0 a 1: los ollares se abren).
visor: 1 = abajo (de tanque), 0 = arriba.   faro: 0 amarillo, 1 rojo, -1 apagado.   tapa: 1 = escotilla abierta, 0 = cerrada.
cola: 1 = parada (así avisan los bisontes que van a embestir), 0 = colgando, -1 = metida entre las piernas.   menea = cuánto la mueve.
Bolita: bo = (alto, giros), bocab, boD y boI = brazos (al costado, adelante), bofel, boore (1 paradas, -1 caídas).
Cosas: ver OBJETOS. None = en su lugar de siempre: las fundas en los cuernos y Bolita en la escotilla.
"""
import math
import numpy as np
from prismas import *
from marcial import *
import bisonte as B
from bisonte import CUE, TOE, A_J, GPIE, ESC_C, ESC_N, EJE_CU, esp, tor

NADA = lugar('raiz', (0, .6, .4), s=.002); NADAP = lugar('piso', (0, .05, .5), s=.002)
COSAS = dict(escudo='Escudo', fundaD='FundaD', fundaI='FundaI', bolita='Bolita', bolaf='BolaF', ovillo='Ovillo', ovilloa='OvilloA', pal0='Palillo0', pal1='Palillo1', tej0='Tejido0', tej1='Tejido1', tej2='Tejido2', bufb='BufandaB', mate='Mate', flor='FlorP', poste='Poste', poste0='Poste0', poste1='Poste1', mata='Mata', tronco='Tronco', pesa='PesaB', bandera='BanderaB')
OBJETOS = tuple(COSAS)
PISO = ('poste', 'poste0', 'poste1', 'mata', 'tronco', 'flor', 'ovillo', 'ovilloa')
def _funda(l):
    s = 1 if l == 'D' else -1; a, b = esp(EJE_CU[-1], s), esp(EJE_CU[-2], s); d = uni(a - b); x = uni(np.cross(d, Z)); return lugar('Cabeza', tuple(a - d*.004), np.column_stack([x, d, np.cross(x, d)]))
FUNDA = {l: _funda(l) for l in 'DI'}
def _cinto(az, y=.545, sale=.052): p = tor(.690, az, sale); return lugar('Cadera', (p[0], y, p[2]), (180 - 8, 0, 0))
CINTO = dict(D=_cinto(27), I=_cinto(-26))          # las fundas colgando del cinturón, mientras pelea
_n = ESC_N; _z = uni(Z - _n*(_n @ Z)); _u = uni(_n*.55 + Y*.45); _z = uni(Z - _u*(_u @ Z)); PUESTO = lugar('Torax', tuple(ESC_C - ESC_N*.055), np.column_stack([np.cross(_u, _z), _u, _z]))          # Bolita en su escotilla

# el escudo se ubica en el espacio del cuerpo y la zurda lo sigue por la manilla
def esc(x=-.345, y=.672, z=.600, gx=-3, gy=-14, gz=2, en='raiz', **k): return lugar(en, (x, y, z), (gx, gy, gz), **k)
ESC = esc(); MANGO = mano((0, 0, -.068), 'Escudo', (.80, -.05, .60), (.60, .05, -.80), 'agarra', codo=(-.95, -.65, -.45)); MANGOD = mano((0, 0, -.068), 'Escudo', (-.80, -.05, .60), (-.60, .05, -.80), 'agarra', codo=(.95, -.65, -.45))
PUNO = mano((.400, .800, .300), 'raiz', (-.15, .55, 1), (-1, .1, -.1), 'puno', codo=(1, -.6, -.6))
GUARDIA = dict(cad=(0, -.052, 0), cadg=(4, 0, 0), cin=(3, 0, 0), pec=(5, 0, 0), tw=40, cab=(2, -4, 0), pD=pie(.215, -.165, 40), pI=pie(-.205, .150, 2), mD=PUNO, mI=MANGO, escudo=ESC,
               up=(38, 38), lo=(34, 34), ceno=(8, 8), ceja=((-2, 8), (-2, 8)), mira=(0, 0), pup=(1.0, 1.0), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, llama=0.0, agua=0.0, boca=0.0, comis=(0, 0), grun=0.0, lengua=0.0, cach=(.90, .90), ore=((0, 0), (0, 0)), nariz=0.0, sopla=0.0,
               visor=0.0, faro=0.0, tapa=1.0, cola=0.0, menea=.25, bo=(0, 0, 0, 0), bocab=(0, 0, 0), boD=(0, 0), boI=(0, 0), bofel=0.0, boore=0.0,
               **{k: (NADAP if k in PISO else NADA) for k in OBJETOS if k not in ('escudo', 'bolita', 'fundaD', 'fundaI')}, bolita=None, fundaD=CINTO['D'], fundaI=CINTO['I'])
_c = lambda up, lo, ceno, al, an, pw=1.0, ph=None, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, pw if ph is None else ph), feliz=0, equis=0, mareo=0, amor=0, llama=0, agua=0, grun=0), **k)
CARAS = dict(serio=_c(36, 34, 8, -2, 8), alerta=_c(50, 46, 4, 5, 6, .84), enojo=_c(29, 27, 19, -11, 20, .80, grun=.5), furia=_c(31, 27, 21, -12, 24, .66, llama=1, grun=1.0), concentra=_c(26, 24, 13, -7, 14, .78), sorpresa=_c(64, 56, 0, 14, -8, .84), susto=_c(68, 58, -4, 16, -18, .55), miedo=_c(54, 46, -12, 7, -26, .62), triste=_c(33, 46, -15, 3, -27, 1.24), llora=_c(24, 27, -17, 1, -31, 1.28, agua=1), emocion=_c(52, 50, -10, 9, -22, 1.34, agua=1),
             aburrido=_c(13, 36, 2, -7, 2, 1.05), astuto=_c(20, 24, 8, -8, 13, .92), tierno=_c(48, 46, -5, 9, -14, 1.30), sereno=_c(-12, 14, 0, 2, -4), feliz=_c(24, 24, 0, 10, -8, 1.2, feliz=1), dolor=_c(-14, 9, 6, -9, 24, grun=.5), normal=_c(42, 42, 1, 3, 0, 1.08), equis=_c(-12, 14, 0, 6, -14, equis=1), mareo=_c(56, 52, 0, 8, -14, mareo=1), amor=_c(54, 50, 0, 12, -10, amor=1), verguenza=_c(36, 48, -13, 8, -24, .92), orgullo=_c(17, 32, 0, 6, -5, 1.0), esfuerzo=_c(12, 8, 15, -9, 19, .8, grun=.8), ilusion=_c(56, 52, -6, 13, -14, 1.38), cuidado=_c(46, 34, -6, 8, -16, 1.15))

SUBE_, METE = (-62, -30, -14, -8), (34, 18, 12, 10)          # la cola: parada y metida
def cara(c, q, t):
    S = c.S; pon = c.pon; b = q['boca']; gr = float(q['grun']); pon('Mandibula', giro(b, 0, 0)); le = float(q['lengua']); pon('Lengua', giro(20*le, 6*le*math.sin(t*9), 0), (0, -.004*le, .075*le)); S['Lengua'] = np.array([1, 1, 1 + .35*le]); gi = c.gira = {}
    ol = float(q['nariz']); so = lim(float(q['sopla']), 0, 1.4); pon('Nariz', giro(-7*gr - 6*ol*math.sin(t*24) - 5*so, 0, 4*ol*math.sin(t*19)), (0, .006*gr + .004*so + .003*ol*math.sin(t*24) + .0012*math.sin(t*3.5), 0)); S['Nariz'] = np.array([1 + .10*so + .05*ol*math.sin(t*24), 1 + .05*so, 1.0])
    for i, (l, g) in enumerate(LADO):
        S['Ollar' + l] = np.ones(3)*(1 + .42*so + .12*ol*math.sin(t*24 + g) + .05*math.sin(t*3.5)); pon('Ollar' + l)
        k = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*k; co = q['comis'][i]; pon('Comisura' + l, eje_giro(V(g*.8, -.2, .55), g*math.radians(46*co)), (0, .010*co + .004*gr, 0)); S['Comisura' + l] = np.ones(3)*(1 + .40*abs(co))
        ab = q['abre']; pon('Ojo' + l, giro(0, g*TOE, 0)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.75, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
        f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 14*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
        pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
        for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Llama', q['llama']*(1 + .10*math.sin(t*31 + g))), ('Agua', q['agua']*(1 + .06*math.sin(t*17 + g)))): v = float(v); pon(n + l, rz(g*t*7.0) if n == 'Mareo' else I3); S[n + l] = np.ones(3)*max(.002, v) if n != 'Llama' else np.maximum(.002, np.array([1, 1 + .16*math.sin(t*23 + g), 1])*v)
        o = c.m.oreja[l]; ba, fu = q['ore'][i]; pon('Oreja' + l, eje_giro(o['la'], math.radians(-ba)) @ eje_giro(o['fr'], math.radians(-g*(fu + 3*math.sin(t*1.3 + g) + 26*campana((t*.31 + .5*g) % 1.0, .5, .035)))))          # cada tanto espanta una mosca con una oreja
    v = float(q['cola']); K = SUBE_ if v > 0 else METE; me = float(q['menea'])
    for i in range(4): gi[f'Rabo{i}'] = giro(-K[i]*abs(v)*(-1 if v > 0 else 1), 0, (6 + 5*i)*me*math.sin(t*4.2 - i*.8) + 1.5*math.sin(t*1.5 - i*.6))
    gi['Antena0'] = giro(1.2*math.sin(t*1.9), 0, 1.6*math.sin(t*2.6)); gi['Banderin'] = giro(0, 10*math.sin(t*3.1) + 6*math.sin(t*5.3), 0)

def _otra_vez(c, raiz):
    """Lo que cuelga de un objeto se vuelve a ubicar después de moverlo."""
    for h in c.m.familia[raiz]:
        if h != raiz: c.W.pop(h, None)
def extra(c, q, t):
    """El visor, el faro, la escotilla y Bolita."""
    S, m = c.S, c.m; f = float(q['faro']); c.pon('Casco'); c.pon('Faro'); c.pon('Visor', rx(math.radians(-66*(1 - float(q['visor']))))); la = 1 + .05*math.sin(t*(23 if f > .5 else 3))
    c.pon('FaroA'); c.pon('FaroR'); S['FaroA'] = np.ones(3)*(la if -.5 < f < .5 else .002); S['FaroR'] = np.ones(3)*(la if f >= .5 else .002); b = m.bis; c.pon('Tapa', eje_giro(b['eje'], math.radians(114*float(q['tapa']))))
    n = 'Bolita'; y, *g = q['bo']; R, p = c.W[n], c.pos[n]; c.W[n], c.pos[n] = R @ giro(*g), p + R @ V(0, y, 0); _otra_vez(c, n); h = float(q['bofel']); an = float(q['boore']); c.pon('BoCuerpo', giro(1.5*math.sin(t*2.3), 0, 0), (0, .0018*math.sin(t*4.6), 0)); S['BoCuerpo'] = np.array([1 + .012*math.sin(t*4.6), 1, 1 + .018*math.sin(t*4.6)]); c.pon('BoCabeza', giro(*(np.asarray(q['bocab'], float) + V(1.5*math.sin(t*2.3 + 1), 2.5*math.sin(t*.9), 0)))); c.pon('BoCasco')
    for l, s in LADO: c.pon('BoOjo' + l); S['BoOjo' + l] = np.ones(3)*max(.002, 1 - h if h < .5 else .002); c.pon('BoFeliz' + l); S['BoFeliz' + l] = np.ones(3)*max(.002, h if h >= .5 else .002); a, d = q['bo' + l]; c.pon('BoBrazo' + l, rz(math.radians(s*a)) @ rx(math.radians(-d))); c.pon('BoOreja' + l, giro(-14*max(0, an) + 40*max(0, -an) + 4*math.sin(t*5.1 + s), 0, -s*(5*math.sin(t*3.3 + s) + 34*max(0, -an))))
    for h_ in m.familia[n]:
        if h_ not in c.W: c.pon(h_)

def _escudo_en_el_piso():
    """El escudo se apoya en el piso, no lo atraviesa: si una punta queda más de 5 cm abajo, sube entero, y las manos van con él."""
    import marcial as MA; K = next(v for v in vars(MA).values() if isinstance(v, type) and hasattr(v, '_objeto')); antes = K._objeto
    if getattr(antes, 'con_piso', False): return
    def _objeto(s, k, n, L):
        antes(s, k, n, L); Q = getattr(s.m, 'borde_escudo', None)
        if n == 'Escudo' and Q is not None:
            y = float((s.pos[n][1] + Q @ s.W[n][1]).min())
            if y < -.05: s.pos[n] = s.pos[n] + V(0, -.05 - y, 0)
    _objeto.con_piso = True; K._objeto = _objeto
_escudo_en_el_piso()
def montar(m):
    m.raiz = 'Bisonte'; m.objetos = dict(COSAS); m.casa = dict({k: (NADAP if k in PISO else NADA) for k in COSAS}, escudo=ESC, bolita=PUESTO, fundaD=FUNDA['D'], fundaI=FUNDA['I'])
    m.cara, m.extra = cara, extra; m.tobillo, m.bola, m.taco, m.gpie = A_J[1], .085, .085, GPIE; m.apoya = ['Cadera', 'Cintura', 'Torax', 'Cabeza', 'Casco', 'Nariz', 'CuernoD', 'CuernoI', 'MusloD', 'MusloI', 'BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI', 'PiernaD', 'PiernaI', 'PieD', 'PieI', 'PuntaD', 'PuntaI']
    m.cuelga = [(f'Rabo{i}', 3.0 - .2*i, .55, 24, .3 + .1*i, .04) for i in range(4)] + [(f'Barba{i}', 2.7 - .2*i, .26, 34, .3, .08) for i in range(3)] + [(f'Bufanda{i}', 2.3 - .2*i, .22, 46, .7 + .3*i, .12) for i in range(3)] + [(f'Falda{l}{i}', 3.4 + .2*i, .30, 20, .15, .06) for l in 'DI' for i in range(3)] + [('Bidon', 2.8, .22, 24, .2, .08), ('Llave', 2.6, .16, 40, .15, .12), ('Copete', 4.0, .35, 12, .2, .0)] + [(f'Antena{i}', 3.6 - .5*i, .13, 26, .5, .0) for i in range(3)] + [('Banderin', 2.6, .20, 50, 1.6, .06)]
    fam = lambda n: [n] + [k for h in m.orden if m.piezas[h]['padre'] == n for k in fam(h)]; m.familia = {'Bolita': fam('Bolita')}; m.rebota = []; m.salta = {}; m.dueno = {}
    from scipy.spatial import ConvexHull; Q = np.concatenate([f[0] for f in m.piezas['Escudo']['caras']]) - m.piezas['Escudo']['pivote']; m.borde_escudo = Q[ConvexHull(Q).vertices]; return m

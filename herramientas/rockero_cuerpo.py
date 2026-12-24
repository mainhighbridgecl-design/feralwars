"""Jabalí Rockero: su guardia con la guitarra, sus caras y todo lo que el motor (marcial.py) necesita saber de su cuerpo.

Cara: up, lo (abertura de los párpados en grados), ceno (enojo), ceja = (alto, giro), mira, pup (ancho, alto de la pupila), abre (tamaño del ojo), parp,
feliz, equis, mareo, amor, llama, agua (lágrimas al borde), corrido (delineador que baja), boca (grados), comis (-1 triste, 1 sonrisa), grun (jeta arriba),
lengua, cach, ore = (hacia atrás, hacia afuera) por oreja, nariz (1 = olfatea).
cresta: 1 parada y abierta, 0 como siempre, -1 caída para el lado de pena.   cola = (alto, lado).
vol = la perilla del amplificador (0 a 1). late = cuánto saltan los parlantes; cada = segundos por golpe; desf = desfase.
Fusa: fu = (alto, giros), fcab, fbD y fbI = brazos (al costado, adelante), ffeliz, fant (antenas: 1 paradas, -1 caídas), fceja (1 enojo, -1 pena), plat = platillazo, tplat = tamaño del platillo (0 cuando lo tiró).
El caracol: car = (alto, giros), carcab, cartel (giro).
Cosas: ver COSAS. None = en su lugar de siempre.
La guitarra: gui(punto, mástil, hoja) la ubica diciendo por dónde pasa, hacia dónde apunta el mástil y hacia dónde mira la hoja grande.
"""
import math
import numpy as np
from prismas import *
from marcial import *
import rockero
from rockero import CUE, HC, EC, TOE, A_J, GPIE, AW, AH, AD, cara_

NADA = lugar('raiz', (0, .6, .5), s=.002); NADAP = lugar('piso', (0, .05, .6), s=.002)
COSAS = dict(arma='Arma', ampli='Ampli', fusa='Fusa', micro='Micro', carta='Carta', sobre='Sobre', peine='Peine', espejo='Espejo', gel='Gel', foto='Foto', plumon='Plumon', telon='Telon', antifaz='AntifazO', rosa='Rosa', caracol='Caracol')
OBJETOS = tuple(COSAS); PISO = ('micro', 'gel', 'telon', 'caracol')
def gui(p, mastil, hoja, a=0.0, en='raiz', arco=0.0, s=1.0):
    """p = lugar del punto «a» del mástil (0 = el centro de la caja, .56 = donde agarra la mano de atrás)."""
    y = uni(np.asarray(mastil, float)); x = np.asarray(hoja, float); x = uni(x - y*np.dot(x, y)); z = np.cross(x, y); return lugar(en, tuple(np.asarray(p, float) - y*a), np.column_stack([x, y, z]), s, arco=arco)
TOCA = gui((-.115, .705, .352), (.87, .47, .10), (.47, -.87, .02))          # colgando delante de la guata, como se toca
def toca(dx=0, dy=0, dz=0, sube_=0.0): return gui((-.115 + dx, .705 + dy, .352 + dz), (.87, .47 + sube_, .10), (.47 + sube_*.9, -.87, .02))
PLANTADA = gui((.485, .352, .215), (-.10, 1, -.06), (1, .10, .15))          # clavada en el piso por la punta de la hoja, para apoyarse en ella
TRASTE = lambda a=.44, pose='agarra': mano((0, a, .002), 'Arma', (-1, .05, .16), (-.12, 0, 1), pose, codo=(.95, -.75, -.05))
def RASG(u=0.0, y=.015): return mano((-.010 + .050*u, y, .062 + .006*abs(u)), 'Arma', (.90, .34, .12 - .10*u), (.10, -.05, -1), 'pinza', codo=(-1, -.10, -.35))          # u de -1 a 1: el rasgueo
HD, HI = mano((0, .575, .004), 'Arma', (1, .05, 0), (0, 0, -1), 'puno', codo=(.9, -.6, -.2)), mano((0, .300, .006), 'Arma', (1, .05, 0), (0, 0, 1), 'puno', codo=(-.9, -.6, -.2))          # de hacha: las dos manos en el mástil
HI2 = mano((0, .430, .004), 'Arma', (1, .05, 0), (0, 0, 1), 'puno', codo=(-.9, -.6, -.2))
FUSA0 = lugar('Cabeza', tuple(cara_(0, 80, -.004) + V(0, 0, .004)))          # su lugar: en la frente, entre la batería y la cresta
ESPALDA = lugar('Pecho', (0, .905, -.335), (0, 180, 0))
GUARDIA = dict(cad=(0, -.030, 0), cadg=(4, 0, 0), cin=(2, 0, 0), pec=(4, 0, 0), tw=-14, cab=(2, 0, 0), pD=pie(.185, .110, 4), pI=pie(-.190, -.120, -40), mD=TRASTE(), mI=RASG(), arma=TOCA,
               up=(38, 38), lo=(38, 38), ceno=(7, 7), ceja=((-2, 8), (-2, 8)), mira=(0, 0), pup=(.92, .92), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, llama=0.0, agua=0.0, corrido=0.0, boca=0.0, comis=(0, 0), grun=0.0, lengua=0.0, cach=(.92, .92), ore=((0, 0), (0, 0)), nariz=0.0,
               cresta=0.0, cola=(0, 0), vol=.45, late=0.0, cada=.4, desf=0.0, fu=(0, 0, 0, 0), fcab=(0, 0, 0), fbD=(0, 0), fbI=(0, 0), ffeliz=0.0, fant=0.0, fceja=0.0, plat=0.0, tplat=1.0, car=(0, 0, 0, 0), carcab=(0, 0, 0), cartel=0.0,
               **{k: (NADAP if k in PISO else NADA) for k in OBJETOS if k not in ('arma', 'ampli', 'fusa')}, ampli=None, fusa=None)
_c = lambda up, lo, ceno, al, an, pw=.92, ph=None, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, pw if ph is None else ph), feliz=0, equis=0, mareo=0, amor=0, llama=0, agua=0, grun=0), **k)
CARAS = dict(serio=_c(36, 38, 7, -3, 8), alerta=_c(50, 48, 4, 5, 6, .74), enojo=_c(29, 29, 18, -12, 20, .72, grun=.4), furia=_c(30, 28, 21, -13, 24, .6, llama=1, grun=1.0), concentra=_c(25, 25, 12, -8, 14, .70), sorpresa=_c(64, 58, 0, 14, -8, .78), susto=_c(68, 60, -4, 16, -18, .46), miedo=_c(54, 48, -12, 7, -26, .55), triste=_c(32, 48, -15, 3, -27, 1.28), llora=_c(22, 26, -17, 1, -31, 1.30, agua=1), emocion=_c(52, 52, -10, 9, -22, 1.45, agua=1),
             aburrido=_c(12, 38, 2, -7, 2, 1.0), astuto=_c(19, 25, 8, -9, 13, .85), tierno=_c(48, 48, -4, 9, -13, 1.40), sereno=_c(-12, 14, 0, 2, -4), feliz=_c(24, 24, 0, 10, -8, 1.2, feliz=1), dolor=_c(-14, 9, 6, -9, 24, grun=.5), normal=_c(42, 44, 2, 2, 2, 1.02), equis=_c(-12, 14, 0, 6, -14, equis=1), mareo=_c(56, 52, 0, 8, -14, mareo=1), amor=_c(54, 50, 0, 12, -10, amor=1), verguenza=_c(35, 50, -13, 8, -24, .85), orgullo=_c(16, 34, 0, 5, -5, .95), asco=_c(22, 14, 6, -5, 16, .8, grun=.8), esfuerzo=_c(12, 8, 15, -10, 19, .7, grun=.7), ilusion=_c(56, 54, -5, 13, -13, 1.48), rock=_c(-14, 12, 14, -9, 22, grun=.8), trance=_c(-12, 14, -4, 12, -18))

def cara(c, q, t):
    S = c.S; pon = c.pon; b = float(q['boca']); gr = float(q['grun']); pon('Mandibula', giro(b, 0, 0)); le = float(q['lengua']); pon('Lengua', giro(24*le, 6*le*math.sin(t*9), 0), (0, -.004*le, .075*le)); S['Lengua'] = np.array([1, 1, 1 + .25*le]); gi = c.gira = {}
    ol = float(q['nariz']); pon('Nariz', giro(-9*gr - 7*ol*math.sin(t*26), 0, 5*ol*math.sin(t*19)), (0, .006*gr + .0030*ol*math.sin(t*26) + .0010*math.sin(t*4.1), 0)); S['Nariz'] = np.ones(3)*(1 + .06*ol*math.sin(t*26) + .010*math.sin(t*2.7))
    for i, (l, g) in enumerate(LADO):
        k = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*k; co = q['comis'][i]; pon('Comisura' + l, eje_giro(V(g*.8, -.2, .55), g*math.radians(46*co)), (0, .010*co, 0)); S['Comisura' + l] = np.ones(3)*(1 + .35*abs(co))
        ab = q['abre']; pon('Ojo' + l, giro(0, g*TOE, 0)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.75, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
        f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 14*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
        pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
        for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Llama', q['llama']*(1 + .10*math.sin(t*31 + g))), ('Agua', q['agua']*(1 + .06*math.sin(t*17 + g)))): v = float(v); pon(n + l, rz(g*t*7.0) if n == 'Mareo' else I3); S[n + l] = np.ones(3)*max(.002, v) if n != 'Llama' else np.maximum(.002, np.array([1, 1 + .16*math.sin(t*23 + g), 1])*v)
        v = float(q['corrido']); pon('Corrido' + l); S['Corrido' + l] = np.maximum(.002, np.array([1, v, 1]) if v > .02 else np.zeros(3))
        o = c.m.oreja[l]; ba, fu = q['ore'][i]; pon('Oreja' + l, eje_giro(o['la'], math.radians(-ba)) @ eje_giro(o['fr'], math.radians(-g*fu)))
    cr = float(q['cresta']); up, dn = max(0, cr), max(0, -cr)
    for i in range(5):                                                             # la cresta es el ánimo: parada, como siempre o caída hacia su izquierda
        gi[f'Cresta{i}'] = rz(math.radians(dn*(74 + 9*math.sin(i*2.1)) + (i - 2)*0)) @ rx(math.radians(-13*(1 - up)*(1 - dn) + 10*dn*(i - 1.5)*.6)) @ rz(math.radians(1.5*math.sin(t*2.1 + i))); S[f'Cresta{i}'] = np.array([1 + .25*up, .95 + .14*up, 1 + .12*up])
    al, la = (float(x) for x in q['cola'])
    for i in range(4): gi[f'Cola{i}'] = giro((26 if al > 0 else 30)*al*(1.2 if i == 0 else .9), (la*22 + 5*math.sin(t*3.1 - i*.8))*(1 if i else .6), 0)

def _otra_vez(c, raiz):
    for h in c.m.familia[raiz]:
        if h != raiz: c.W.pop(h, None)
def ampli_jack(c): return c.pos['Ampli'] + c.W['Ampli'] @ V(AW, -.150, -.030), c.W['Ampli'] @ X
def extra(c, q, t):
    """Fusa y su batería, el amplificador, el cable y el caracol."""
    S, m = c.S, c.m
    n = 'Fusa'; y, *g = q['fu']; R, p = c.W[n], c.pos[n]; c.W[n], c.pos[n] = R @ giro(*g), p + R @ V(0, y, 0); _otra_vez(c, n); h = float(q['ffeliz']); an = float(q['fant']); c.pon('FuCuerpo', I3, (0, .0025*math.sin(t*5.2), 0)); c.pon('FuCabeza', giro(*q['fcab'])); ce = float(q['fceja'])
    for l, s in LADO: c.pon('FuOjo' + l); S['FuOjo' + l] = np.ones(3)*max(.002, 1 - h if h < .5 else .002); c.pon('FuFeliz' + l); S['FuFeliz' + l] = np.ones(3)*max(.002, h if h >= .5 else .002); c.pon('FuCeja' + l, rz(math.radians(s*24*ce)), (0, -.003*max(0, ce) + .003*max(0, -ce), 0)); a, d = q['fb' + l]; c.pon('FuBrazo' + l, rz(math.radians(s*a)) @ rx(math.radians(-d))); c.pon('FuAnt' + l, giro(-10*an + 34*max(0, -an) + 5*math.sin(t*6.1 + s), 0, -s*(8*math.sin(t*3.7 + s) - 46*max(0, -an))))
    c.pon('Platillo', giro(float(q['plat'])*16*math.sin(t*38), 0, float(q['plat'])*20*math.cos(t*33))); S['Platillo'] = np.ones(3)*max(.002, float(q['tplat']))
    ca = max(.05, float(q['cada'])); u = ((t - float(q['desf']))/ca) % 1.0; k = float(q['late'])*(math.exp(-5*u) + .35*math.sin(t*61)*math.exp(-2*u)); c.pon('Perilla', rz(math.radians(125 - 250*float(q['vol']))))
    for i in (0, 1): c.pon(f'Cono{i}', I3, (0, 0, .016*k)); S[f'Cono{i}'] = np.array([1 + .05*k, 1 + .05*k, 1 + 1.2*max(-.6, k)])
    n = 'Caracol'; y, *g = q['car']; R, p = c.W[n], c.pos[n]; c.W[n], c.pos[n] = R @ giro(*g), p + R @ V(0, y, 0)*S[n][0]; _otra_vez(c, n); c.pon('CarCabeza', giro(*q['carcab'])); c.pon('CarCartel', giro(0, 0, float(q['cartel'])))
    for r in ('Fusa', 'Caracol'):
        for h_ in m.familia[r]:
            if h_ not in c.W: c.pon(h_)
    # el cable: del costado del amplificador al enchufe de la guitarra, por fuera del brazo
    N = m.ncable; ve = min(float(S['Arma'][0]), float(S['Ampli'][0])) > .5; a, da = ampli_jack(c); Ra, pa = c.W['Arma'], c.pos['Arma']; b = pa + Ra @ (m.arma['jack'] - c.P['Arma']); db = Ra @ V(-.25, -1, .10); D = float(np.linalg.norm(b - a)); fl = lim(1.15 - D, .05, 1.0); P1 = a + da*(.20 + .10*fl) - Y*.10*fl; P2 = b + db*(.14 + .10*fl) - Y*.10*fl
    B = lambda v: a*(1 - v)**3 + P1*3*v*(1 - v)**2 + P2*3*v*v*(1 - v) + b*v**3 + V(.010*math.sin(v*6 + t*3), 0, .010*math.sin(v*5 + t*2.3))*math.sin(math.pi*v); L = [B(k/N) for k in range(N + 1)]
    for v in L: v[1] = max(.02, v[1])
    for k in range(N): d = L[k + 1] - L[k]; ln = float(np.linalg.norm(d)); z = d/max(ln, 1e-5); x = uni(np.cross(Y, z) if abs(z[1]) < .95 else X); n = f'Cable{k}'; c.W[n] = np.column_stack([x, np.cross(z, x), z]); c.pos[n] = L[k]; w = lim(.11/max(ln, .02), .55, 1.25); S[n] = np.array([w, w, ln]) if ve else np.ones(3)*.002

def montar(m):
    m.raiz = 'Jabali'; m.objetos = dict(COSAS); m.casa = dict({k: (NADAP if k in PISO else NADA) for k in COSAS}, arma=TOCA, ampli=ESPALDA, fusa=FUSA0)
    m.cara, m.extra = cara, extra; m.tobillo, m.bola, m.taco, m.gpie = A_J[1], .118, .075, GPIE; m.apoya = ['Cadera', 'Cintura', 'Pecho', 'Cabeza', 'Nariz', 'Ampli', 'MusloD', 'MusloI', 'BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI', 'PiernaD', 'PiernaI', 'PieD', 'PieI']
    m.cuelga = [(f'Cresta{i}', 3.6 - .15*i, .42, 24, .25, .015) for i in range(5)] + [('Argolla', 2.6, .15, 60, .5, .35), ('PuaColgada', 2.9, .16, 70, .7, .25)] + [(f'Barba{i}', 3.4 - .3*i, .28, 40, .6, .12) for i in range(3)] + [('PatillaD', 3.4, .30, 16, .5, .05), ('PatillaI', 3.2, .30, 16, .5, .05), ('Cadena', 2.4, .20, 34, .3, .25), ('Panuelo', 2.8, .22, 60, 1.2, .15)] + [(f'Pua{i}', 2.6 + .15*i, .18, 38, .5, .30) for i in range(4)] + [(f'Cola{i}', 4.0 - .25*i, .32, 34, .6, .10) for i in range(4)]
    fam = lambda n: [n] + [k for h in m.orden if m.piezas[h]['padre'] == n for k in fam(h)]; m.familia = {'Fusa': fam('Fusa'), 'Caracol': fam('Caracol')}; m.rebota = []; m.salta = {}; m.dueno = {}; return m

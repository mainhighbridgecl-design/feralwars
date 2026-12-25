"""Hiena Carroñera: su guardia de bestia pesada, sus caras, Herrumbre, el tambor, los tres soldados y Tizón.

Cara: up, lo (abertura de los párpados en grados), ceno (enojo), ceja = (alto, giro), mira, pup (ancho, alto de la pupila), abre (tamaño del ojo), parp,
feliz, equis, mareo, amor, agua (lágrimas al borde), boca (grados), comis (-1 triste, 1 sonrisa), grun (nariz arriba), lengua, cach,
ore = (hacia atrás, hacia afuera) por oreja, nariz (1 = olfatea), risa (1 = se ríe: sacude la mandíbula y los hombros).
crin: 1 erizada, 0 como siempre, -1 caída.   cola = (alto, lado).   olla = (sube, cabecea, gira): la olla que lleva de casco; tapa = 1: le cubre los ojos.
Cosas: Herrumbre va en el puño derecho si no se dice otra cosa; el tambor y el estandarte, en la espalda; Tizón, parado en el borde del tambor.
golpe = 1: Tizón le está pegando al tambor (el cuero se hunde y él salta).
Tizón: ti = (alto, giros), tcab, tala = cuánto abre cada ala (0 a 1), tvu = aletea, tboca, tfel, tparp, tceja (1 enojo, -1 pena), tore (orejas atrás), thue = 1: lleva el huesito.
Los soldados (bal, col, esc) se ponen en el piso; bq, cq, eq = (cuerpo hacia adelante, cuerpo de lado, cabeza sí, cabeza no, cabeza de lado, brazos arriba) en grados.
bcab = 0: Balde sin cabeza (la lleva puesta otro).   cuch = cuánto baja la cuchara de la catapulta (grados).
"""
import math
import numpy as np
from prismas import *
from marcial import *
import carronera
from carronera import CUE, HC, EC, TOE, A_J, GPIE, PLANTA, ATRAS, ESCALA

NADA = lugar('raiz', (0, .7, .5), s=.002); NADAP = lugar('piso', (0, .05, .6), s=.002); K = ESCALA
COSAS = dict(cuch_='Cuchilla', tambor='Tambor', est='Estandarte', tizon='Tizon', bal='Balde', col='Colador', esc='Escoba', cubo='Cubo', salero='Salero', cuerno='Cuerno', redb='RedBola', reda='RedAbierta', olg='OllaG', cucharon='Cucharon', plato='Plato', plato2='Plato2', plato3='Plato3', cat='Catapulta', tronco='Tronco', mazo='Mazo', mazo2='Mazo2', frasco='Frasco', lista='Lista', piedra='Piedra', martillo='Martillo', manta='Manta')
OBJETOS = tuple(COSAS); PISO = ('bal', 'col', 'esc', 'reda', 'olg', 'cat', 'tronco', 'manta', 'plato', 'plato2', 'plato3')
FIJAS = ('cuch_', 'tambor', 'est', 'tizon')          # las que tienen su lugar y se ven siempre
def _marco(y_, z_): y_ = uni(y_); z_ = uni(np.asarray(z_, float) - y_*np.dot(z_, y_)); return np.column_stack([np.cross(y_, z_), y_, z_])
NT = uni(V(-.22, .74, -.64)); TAM = V(-.125, 1.475, -.505); ESPALDA = lugar('Pecho', TAM, _marco(NT, V(0, 1, 0)))          # el cuero mira hacia arriba y atrás
_t = uni(V(0, 1, 0) - NT*NT[1]); BORDE = TAM + NT*.066 + uni(_t + V(-.62, 0, .10))*.285          # el borde de adelante, a su izquierda: por ahí se asoma Tizón
PERCHA = lugar('Pecho', BORDE, (-26, 8, 6)); PALO = lugar('Pecho', (.225, 1.440, -.385), rz(math.radians(-9)) @ rx(math.radians(-16)), .80)

def empuña(p, hoja, filo=(0, 0, 1), codo=(.8, -.6, -.4), en='raiz', **k):
    """La mano derecha con Herrumbre: hoja = hacia dónde apunta la cuchilla, filo = hacia dónde corta."""
    h = uni(np.asarray(hoja, float)); f = uni(np.asarray(filo, float) - h*np.dot(filo, h)); return mano(p, en, tuple(f), tuple(np.cross(f, h)), 'agarra', codo=codo, **k)
def empuñaI(p, hoja, filo=(0, 0, 1), codo=(-.8, -.6, -.4), en='raiz', **k):
    """La mano izquierda con algo largo: hoja = hacia dónde apunta, filo = hacia dónde miran los dedos."""
    h = uni(np.asarray(hoja, float)); f = uni(np.asarray(filo, float) - h*np.dot(filo, h)); return mano(p, en, tuple(f), tuple(np.cross(h, f)), 'agarra', codo=codo, **k)
DOS = mano((0, -.155, 0), 'Cuchilla', (0, 0, 1), (1, 0, 0), 'agarra', codo=(-.8, -.6, -.3))          # la izquierda también toma el mango
GM = {}
GUARDIA = dict(cad=(0, -.095, -.050), cadg=(10, 0, 0), cin=(11, 0, 0), pec=(13, 0, 0), tw=12, cab=(2, 0, 0), pD=pie(.265, -.075, 24), pI=pie(-.255, .155, -14),
               mD=empuña((.560, .800, .330), (.28, .78, .56), (-.05, -.45, .9)), mI=mano((-.565, .690, .330), 'raiz', (.05, -.72, .70), (.85, .10, .50), 'garra', codo=(-.95, -.3, -.5)),
               up=(38, 38), lo=(34, 34), ceno=(10, 10), ceja=((-4, 9), (-4, 9)), mira=(0, 0), pup=(.78, .78), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, agua=0.0, boca=0.0, comis=(.1, .1), grun=0.0, lengua=0.0, cach=(1.0, 1.0), ore=((0, 0), (0, 0)), nariz=0.0, risa=0.0,
               crin=0.0, cola=(0, 0), olla=(0, 0, 0), tapa=0.0, golpe=0.0, ti=(0, 0, 0, 0), tcab=(0, 0, 0), tala=(.12, .12), tvu=0.0, tboca=0.0, tfel=0.0, tparp=0.0, tceja=.4, tore=0.0, thue=1.0, bq=(0,)*6, cq=(0,)*6, eq=(0,)*6, bcab=1.0, cuch=0.0,
               **{k: (NADAP if k in PISO else NADA) for k in OBJETOS if k not in FIJAS}, **{k: None for k in FIJAS})
_c = lambda up, lo, ceno, al, an, pw=.8, ph=None, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, pw if ph is None else ph), feliz=0, equis=0, mareo=0, amor=0, agua=0, grun=0), **k)
CARAS = dict(serio=_c(36, 35, 11, -5, 10), alerta=_c(50, 48, 6, 3, 8, .66), enojo=_c(28, 28, 22, -14, 22, .62, grun=.5), furia=_c(34, 30, 26, -15, 27, .42, grun=1.0), concentra=_c(22, 22, 16, -10, 15, .60), sorpresa=_c(64, 58, 0, 13, -8, .64), susto=_c(70, 62, -4, 15, -18, .38), miedo=_c(56, 50, -12, 7, -26, .46), triste=_c(30, 46, -16, 2, -28, 1.20), llora=_c(20, 24, -18, 0, -32, 1.25, agua=1), emocion=_c(54, 54, -10, 9, -22, 1.40, agua=1),
             aburrido=_c(10, 38, 3, -8, 2, .9), astuto=_c(18, 25, 12, -11, 15, .74), tierno=_c(48, 48, -5, 8, -15, 1.35), sereno=_c(-12, 14, 0, 1, -4), feliz=_c(24, 24, 0, 9, -8, 1.1, feliz=1), dolor=_c(-14, 9, 8, -10, 25, grun=.6), normal=_c(42, 42, 3, 0, 3, .95), equis=_c(-12, 14, 0, 6, -14, equis=1), mareo=_c(56, 52, 0, 8, -14, mareo=1), amor=_c(54, 50, 0, 12, -10, amor=1), verguenza=_c(33, 50, -14, 7, -25, .8), orgullo=_c(14, 32, 1, 4, -4, .85), asco=_c(20, 12, 8, -6, 18, .7, grun=.9),
             esfuerzo=_c(10, 6, 18, -12, 21, .6, grun=.8), ilusion=_c(58, 56, -5, 12, -14, 1.42), loca=_c(62, 58, 14, 2, 18, .34), nervio=_c(60, 52, -6, 10, -17, .46), mando=_c(30, 24, 18, -10, 18, .7, grun=.2))

def cara(c, q, t):
    S = c.S; pon = c.pon; ri = float(q['risa']); ja = ri*abs(math.sin(t*math.pi*5)); b = float(q['boca'])*(1 - .5*min(1, ri)*(1 - abs(math.sin(t*math.pi*5)))); gr = float(q['grun']); pon('Mandibula', giro(b, 0, 0)); le = float(q['lengua']); pon('Lengua', giro(24*le - 4*ja, 6*le*math.sin(t*9), 0), (0, -.004*le, .075*le)); S['Lengua'] = np.array([1, 1, 1 + .25*le]); gi = c.gira = {}
    ol = float(q['nariz']); pon('Nariz', giro(-9*gr - 7*ol*math.sin(t*26), 0, 5*ol*math.sin(t*19)), (0, .007*gr + .0032*ol*math.sin(t*26) + .0010*math.sin(t*4.1), 0)); S['Nariz'] = np.ones(3)*(1 + .06*ol*math.sin(t*26) + .012*math.sin(t*2.4))
    y, *g = q['olla']; ta = float(q['tapa']); pon('Olla', giro(g[0] + 9*ta, *g[1:]), (0, y - .185*ta, .075*ta)); S['Olla'] = np.ones(3)*(1 + .34*ta)          # tapa = 1: se le baja hasta los ojos
    for i, (l, g) in enumerate(LADO):
        k = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*k; co = q['comis'][i]; pon('Comisura' + l, eje_giro(V(g*.95, 0, .25), g*math.radians(34*co)), (0, .009*co, 0)); S['Comisura' + l] = np.ones(3)*(1 + .30*abs(co))
        ab = q['abre']; pon('Ojo' + l, giro(0, g*TOE, 0)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.75, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
        f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 14*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
        pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
        for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Agua', q['agua']*(1 + .06*math.sin(t*17 + g)))): v = float(v); pon(n + l, rz(g*t*7.0) if n == 'Mareo' else I3); S[n + l] = np.ones(3)*max(.002, v)
        o = c.m.oreja[l]; ba, fu = q['ore'][i]; pon('Oreja' + l, eje_giro(o['la'], math.radians(-ba - 5*ja)) @ eje_giro(o['fr'], math.radians(-g*(fu + 2*math.sin(t*1.7 + g)))))
    cr = float(q['crin']); up, dn = max(0, cr), max(0, -cr)
    for i in range(3): gi[f'Crin{i}'] = rx(math.radians((-34, -40, -46)[i]*up + 7*dn + 1.4*math.sin(t*1.9 + i))); S[f'Crin{i}'] = np.array([1 + .10*up, 1 + .30*up - .10*dn, 1 + .10*up])
    al, la = (float(x) for x in q['cola'])
    for i in range(4): gi[f'Cola{i}'] = giro((36 if al > 0 else 24)*al*(1.2 if i == 0 else .9), 0, (la*20 + 5*math.sin(t*2.6 - i*.8))*(1 if i else .6))

def _otra_vez(c, raiz):
    for h in c.m.familia[raiz]:
        if h != raiz: c.W.pop(h, None)
def _resto(c, raiz):
    for h in c.m.familia[raiz]:
        if h not in c.W: c.pon(h)

def tizon_(c, q, t):
    S, pon = c.S, c.pon; n = 'Tizon'; y, *g = q['ti']; R, p = c.W[n], c.pos[n]; go = float(q['golpe']); vu = float(q['tvu']); f = math.sin(t*TAU*6); c.W[n], c.pos[n] = R @ giro(*g), p + R @ V(0, y + .055*math.sin(math.pi*lim(go)) + .012*vu*f, 0); _otra_vez(c, n)
    pon('TiCuerpo', giro(22*vu + 10*go, 0, 0), (0, .003*math.sin(t*5.6)*(1 - vu), 0)); S['TiCuerpo'] = np.array([1 + .02*math.sin(t*5.6), 1 - .02*math.sin(t*5.6), 1 + .02*math.sin(t*5.6)]); pon('TiCabeza', giro(*q['tcab']) @ giro(-16*vu + 8*go, 0, 0)); pon('TiMandibula', giro(38*float(q['tboca']), 0, 0)); h = float(q['tfel']); pr = float(q['tparp']); ce = float(q['tceja']); at = float(q['tore']); pp = parpadeo(t % 3.1, (1.7,))
    for i, (l, s) in enumerate(LADO):
        a = float(q['tala'][i]); pl = 62*(1 - a)*(1 - vu); b = 40*a - 10*(1 - a) + 58*vu*f; pon('TiAla' + l, ry(math.radians(s*(38*(1 - a)*(1 - vu)))) @ rz(math.radians(s*b)) @ rx(math.radians(-10*vu))); pon('TiMano' + l, ry(math.radians(s*pl*1.5)) @ rz(math.radians(s*(-30*(1 - a)*(1 - vu) + 30*vu*math.sin(t*TAU*6 - 1.2)))))
        pon('TiOreja' + l, rx(math.radians(-46*at)) @ rz(math.radians(-s*(24*at - 3*math.sin(t*2.3 + s))))); pon('TiOjo' + l); S['TiOjo' + l] = np.ones(3)*(1 if h < .5 else .002); pon('TiFeliz' + l); S['TiFeliz' + l] = np.ones(3)*(1.0 if h >= .5 else .002); v = max(pr, pp); pon('TiParp' + l, rx(math.radians(-70 + 70*v))); S['TiParp' + l] = np.ones(3)*(1.0 if v > .05 and h < .5 else .002)
        pon('TiCeja' + l, rz(math.radians(s*24*ce)), (0, -.004*max(0, ce) + .004*max(0, -ce), 0)); pon('TiPata' + l, giro(48*vu + 6*vu*math.sin(t*9 + i), 0, 0))
    hu = float(q['thue']); pon('TiHueso', rx(math.radians(40 - 100*go))); S['TiHueso'] = np.ones(3)*max(.002, hu); _resto(c, n)

def soldado_(c, q, t, n, v, k):
    pon = c.pon; ad, la, si, no_, li, br = (float(x) for x in v); w = math.sin(t*1.5 + k*2.1); _otra_vez(c, n); pon(n + 'C', giro(ad + .8*w, 0, la + 1.2*math.sin(t*1.1 + k))); pon(n + 'K', giro(si + 1.2*w, no_, li + 1.5*math.sin(t*1.3 + k*1.7)))
    for l, s in LADO: pon(n + l, rz(math.radians(s*(br + 3*math.sin(t*1.7 + k + s)))) @ rx(math.radians(-.18*br)))
    _resto(c, n)

def faldas_(c):
    """Los paños siguen a los muslos: adelante y atrás se levantan con la pierna que los empuja."""
    gi = c.gira; R = c.W['Cadera'].T; v = {l: R @ uni(c.W['Muslo' + l] @ (c.P['Pierna' + l] - c.P['Muslo' + l])) for l in 'DI'}; av = {l: math.degrees(math.atan2(v[l][2], -v[l][1])) for l in 'DI'}; fu = {l: math.degrees(math.atan2(v[l][0]*(1 if l == 'D' else -1), -v[l][1])) for l in 'DI'}
    gi['FaldaF'] = rx(math.radians(-lim(max(av.values()) - 28, 0, 78)*.92)); gi['FaldaT'] = rx(math.radians(lim(-min(av.values()) - 2, 0, 60)*.8))
    for l, s in LADO: gi['Falda' + l] = rz(math.radians(s*lim(fu[l] - 6, 0, 60)*.8)) @ rx(math.radians(-lim(av[l] - 28, -30, 60)*.45))

def extra(c, q, t):
    S, m = c.S, c.m; faldas_(c); go = lim(float(q['golpe'])); c.pon('TaParche', dt=(0, -.022*go*math.cos(t*60)*.5 - .010*go, 0)); S['TaParche'] = np.array([1, 1 - .8*go, 1]); tizon_(c, q, t)
    for n, a, k in (('Balde', 'bq', 0), ('Colador', 'cq', 1), ('Escoba', 'eq', 2)): soldado_(c, q, t, n, q[a], k)
    S['BaldeK'] = np.ones(3)*max(.002, float(q['bcab'])); c.pon('CaCuchara', rx(math.radians(float(q['cuch'])))); c.pon('OllaCaldo', giro(1.5*math.sin(t*5), 0, 1.5*math.sin(t*4.1)))
    Rp = c.W['Pecho']
    for l, g in LADO:          # las hombreras acompañan al brazo, sin darse vuelta nunca
        d = Rp.T @ uni(c.pos['Antebrazo' + l] - c.pos['Brazo' + l]) if 'Antebrazo' + l in c.pos else m.d0[l]; e = d - m.d0[l]; c.pon('Hombrera' + l); c.W['Hombrera' + l] = Rp @ rz(math.radians(g*30*e[1])) @ rx(math.radians(-24*e[2]))

from leon_alba_clips import mezcla_giro
def _codo_lento(f=.45):
    """Con brazos tan gruesos, un codo que gira rápido se nota: aquí va más despacio que en los demás (solo en este programa, el motor no se toca)."""
    if getattr(Cuerpo, '_lento', False): return
    o = Cuerpo._dobla
    def d(s, k, S, T, polo, R, rapido=1.0): return o(s, k, S, T, polo, R, rapido*(f if str(k)[0] == 'b' else 1.0))
    Cuerpo._dobla = d; Cuerpo._lento = True
def montar(m):
    _codo_lento()
    h = m.mano['D']; t0, f0 = uni(h['t']), uni(h['f']); G = np.column_stack([np.cross(t0, f0), t0, f0]); GM['D'] = G; GM['EN_MANO'] = EN_MANO = lugar('ManoD', (0, 0, 0), G); m.d0 = {l: uni(m.piezas['Antebrazo' + l]['pivote'] - m.piezas['Brazo' + l]['pivote']) for l in 'DI'}; h = m.mano['I']; t1, f1 = uni(h['t']), uni(h['f']); GM['EN_MANO_I'] = lugar('ManoI', (0, 0, 0), np.column_stack([np.cross(t1, f1), t1, f1])); GM['PALMA_I'] = tuple(uni(h['p'])*.050)
    m.raiz = 'Hiena'; m.objetos = dict(COSAS); m.casa = dict({k: (NADAP if k in PISO else NADA) for k in COSAS}, cuch_=EN_MANO, tambor=ESPALDA, est=PALO, tizon=PERCHA)
    m.cara, m.extra = cara, extra; m.tobillo, m.bola, m.taco, m.gpie = A_J[1]*K, PLANTA*K, (ATRAS - .02)*K, GPIE; m.apoya = ['Cadera', 'Cintura', 'Torax', 'Cabeza', 'Nariz', 'Olla', 'MusloD', 'MusloI', 'BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI', 'PiernaD', 'PiernaI', 'PieD', 'PieI', 'PuntaD', 'PuntaI']
    m.cuelga = [(f'Crin{i}', 3.6 - .2*i, .55, 14, .12, .0) for i in range(3)] + [('FaldaF', 3.0, .55, 40, .7, .05), ('FaldaT', 2.9, .55, 40, .8, .05), ('FaldaD', 3.0, .55, 26, .5, .05), ('FaldaI', 3.0, .55, 26, .5, .05), ('PatillaD', 3.0, .45, 12, .4, .05), ('PatillaI', 3.0, .45, 12, .4, .05), ('Barba', 2.8, .35, 40, .6, .10), ('Argolla', 3.0, .20, 60, .3, .15), ('Collar', 3.4, .40, 14, .2, .05), ('Colgajos', 2.6, .25, 45, .4, .12), ('Bolsa', 2.8, .35, 30, .2, .12)]
    m.cuelga += [(f'Cola{i}', 3.4 - .2*i, .80, 32, .6, .06) for i in range(4)] + [('CuTrapo', 2.6, .35, 80, 1.0, .12)] + [(f'EsTrapo{i}', 2.0 - .15*i, .45, 34, 1.5, .06) for i in range(3)] + [(f'EsHueso{i}', 2.2 + .2*i, .15, 50, .5, .15) for i in range(3)] + [(f'TiCola{i}', 3.6, .70, 34, .4, .04) for i in range(3)]
    fam = lambda n: [n] + [k for h_ in m.orden if m.piezas[h_]['padre'] == n for k in fam(h_)]; m.familia = {n: fam(n) for n in ('Tizon', 'Balde', 'Colador', 'Escoba')}; m.rebota = []; m.salta = {}; m.dueno = {}; return m

"""El Labrador que uno ocupa: el brujo, él y ella, con todo lo que se pone y listo para moverse.

    import labrador_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

El cuerpo es el de labrador_cuerpo.py. Los huesos de la ropa y del báculo son los del Esfinge (esfinge_vivo.py): se arma su ropa, se le sacan las caras y quedan los huesos;
encima va la del Labrador (labrador_ropa.py). Así sirven sus posturas con báculo, su falda y su capa con el tajo para la cola.
Ranuras: casco, armadura, pantalones, zapatos y arma (el báculo); «_epico» y «_legendario», «sin_<ranura>» y «var_*», como en las otras razas. Sin nada puesto no lleva NADA.
"""
import math, random, sys
import numpy as np
import labrador_cuerpo as AC, negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP, mau_vivo as MV, esfinge_vivo as EV, esfinge as G, esfinge_cuerpo as C, esfinge_ropa as R, esfinge2_ropa as R2, negro_ropa as T, labrador_ropa as Q
import bipedo, esfinge_huesos as EH
from bipedo import punta as _punta
from prismas import *
from raton_ladron import bola
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = EV.NOMBRE = MV.NOMBRE = G.NOMBRE = 'Labrador'; h_ = C.h_; W1 = V(1, 1, 1); O_ = V(0, 0, 0); t_ = T.t_
def _pu(m, P, n): return m.puntas[n] if n in getattr(m, 'puntas', {}) else _punta(m, P, n)
bipedo.punta = EH.punta = _pu                                                                                             # la punta de cada hueso, aunque ya no tenga caras
RANURAS = EV.RANURAS; ESCALA = .78
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
CADENAS, FALDA, CAPA, MANGA, Vista, cola_de, nueva_falda, nueva_capa, nueva_manga = EV.CADENAS, EV.FALDA, EV.CAPA, EV.MANGA, EV.Vista, EV.cola_de, EV.nueva_falda, EV.nueva_capa, EV.nueva_manga
viste, ranura_de, cuelga_de, blanda, cristal, _ejes_arma = EV.viste, EV.ranura_de, EV.cuelga_de, EV.blanda, EV.cristal, EV._ejes_arma
RASGOS, formas, VARIANTES = MV.RASGOS, MV.formas, MV.VARIANTES
choques_falda, choques_manga = EV.choques_falda, EV.choques_manga
def choques_capa(E, **k):
    """Las alas cuelgan por fuera de la falda, que en estos dos es ancha."""
    a, b, c = (.425, .44, .370) if not S['ella'] else (.450, .44, .400); return EV.choques_capa(E, **k) + [EV.elipsoide(E.mundo('Cadera', V(0, .420, -.005)), E.W['Cadera'], (a, b, c))]
def quien(q): EV.QUIEN = q; G.sexo(q); R2.colores()
def materiales(m): EV.materiales(m); T.materiales(m); Q.materiales(m); AC.materiales(m)
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Huesito', 'Fueguito', 'Pulguita', 'Terron', 'HuesoG', 'Polilla', 'Lobito', 'SelloA', 'SelloM')
def sello(m, R_, n, arriba, fino=1.0):
    """El sello de su magia: la luna llena al medio, seis medialunas en ronda mirando para afuera, runas entre ellas y un aro de huesitos."""
    a, b = marco(n, arriba)[:2]; q = lambda r, t, z=0.0: (a*math.cos(t) + b*math.sin(t))*r*R_ + n*z*R_
    def media(c, u, r, w, mat):
        s = np.cross(u, n); K = 12; P = [c + (u*math.cos(t) + s*math.sin(t))*r for t in np.linspace(math.radians(48), math.radians(312), K)]; I_ = [c + u*w*.62 + (u*math.cos(t) + s*math.sin(t))*r*.80 for t in np.linspace(math.radians(38), math.radians(322), K)]
        for i in range(K - 1): m.cara(np.array([P[i], P[i + 1], I_[i + 1], I_[i]]), n, W1, mat); m.cara(np.array([P[i], P[i + 1], I_[i + 1], I_[i]])[::-1], -n, W1, mat)
    for r, g in ((.98, .012), (.90, .006), (.54, .010), (.27, .007)): h = [q(r, 2*math.pi*i/60) for i in range(60)]; m.tubo(h + h[:2], [g*R_*fino]*62, W1, 'LuzQ' if g > .009 else 'LuzP', n=4, jit=0, jit_p=0)
    m.cara(np.array([q(.17, 2*math.pi*i/20) for i in range(20)]), n, W1, 'LuzQ'); m.cara(np.array([q(.17, 2*math.pi*i/20) for i in range(20)])[::-1], -n, W1, 'LuzQ')
    for i in range(6):
        t = 2*math.pi*i/6; media(q(.72, t), uni(q(1, t)), .130*R_, .055*R_, 'LuzP'); t2 = t + math.pi/6; o = uni(q(1, t2)); Q.runa(m, q(.72, t2, .004), n, o, .115*R_, i, 'LuzQ')
        c, d = q(.405, t2), np.cross(n, o); m.tubo([c - d*.075*R_, c + d*.075*R_], [.012*R_*fino]*2, W1, 'LuzP', n=4, jit=0, jit_p=0); [m.gema(c + d*e*.082*R_ + o*g*.017*R_, n, .020*R_, .010*R_, W1, 'LuzP', n=6) for e in (1, -1) for g in (1, -1)]
def polilla(m, pa=NOMBRE):
    """Una polilla luna: cuerpito peludo, dos alas con ojo y las colas largas de abajo."""
    m.pieza('Polilla', (0, 0, 0), pa, .002); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=7, p=2, fase=.5) for z, r in ((-.060, .006), (-.030, .019), (.004, .022), (.026, .016), (.042, .019), (.058, .006))], W1, 'LuzQ', jit=0, jit_p=0)
    for sg in (1, -1):
        m.tubo([V(sg*.006, .008, .052), V(sg*.026, .034, .080), V(sg*.046, .040, .092)], [.003, .005, .002], W1, 'LuzP', n=4, jit=0); m.pieza('Polilla' + ('D' if sg > 0 else 'I'), (0, 0, 0), 'Polilla', 1.0)
        for d, L, w, mt, pf in ((V(sg, 0, .36), .165, .070, 'LuzP', ((0, .22), (.35, .85), (.7, 1.0), (.9, .72), (1, .12))), (V(sg*.62, 0, -1), .235, .044, 'LuzP', ((0, .5), (.22, 1.0), (.42, .62), (.62, .26), (.88, .34), (1, .05)))): x, zn = Q.recta(V(sg*.010, .012, .008), uni(d), Y, L, 8, 0, 0); Q.pico(m, x, zn, w, (W1, W1), mat=mt, g=.10, pf=pf)
        m.gema(V(sg*.095, .018, .044), Y, .020, .008, W1, 'VidM', n=7); m.gema(V(sg*.095, .024, .044), Y, .010, .008, W1, 'VidW', n=6)
def lobito(m):
    """El cachorro de la manada: un fantasmita cabezón, claro, con los ojos negros enormes, las orejas caídas y sin patas: termina en una colita de fuego."""
    m.pieza('Lobito', (0, 0, 0), NOMBRE, .002); o = lambda z, y, a, b, n=14: ovalo(V(0, y, z), X, Y, a, b, n=n, p=2, fase=.5)
    m.loft([o(-.120, .012, .030, .032), o(-.100, .014, .085, .088), o(-.045, .018, .136, .130), (o(.010, .016, .142, .132)), o(.060, .004, .118, .108), o(.092, -.008, .084, .076)], W1, 'LoboP', jit=0, jit_p=0)
    m.loft([o(.070, -.036, .072, .056), o(.108, -.038, .066, .050), o(.142, -.038, .046, .036), o(.158, -.036, .020, .016)], W1, 'LuzQ', jit=0, jit_p=0)
    for e in (1, -1):
        d = uni(V(e*.40, .16, 1)); m.gema(V(e*.066, .038, .094), d, .034, .014, W1, 'Sombra', n=10); m.gema(V(e*.060, .052, .108), d, .012, .008, W1, 'VidW', n=6); m.gema(V(e*.078, .026, .102), d, .006, .006, W1, 'VidW', n=5); m.gema(V(e*.098, -.010, .076), uni(V(e*.8, -.1, .8)), .018, .005, W1, 'VidM', n=8)
        m.pieza('Lobito' + ('D' if e > 0 else 'I'), V(e*.092, .112, -.010), 'Lobito', 1.0); x, zn = Q.recta(V(e*.086, .116, -.006), uni(V(e*.70, -.80, .10)), uni(V(e*.7, .6, .35)), .185, 7, .12, 0); Q.pico(m, x, zn, .056, (W1, W1), mat='LoboO', g=.26, pf=((0, .55), (.35, 1), (.72, .86), (1, .08))); m.en('Lobito')
        m.tubo([V(0, -.050, .160), V(e*.020, -.064, .152), V(e*.044, -.056, .128)], [.004, .006, .002], W1, 'Sombra', n=4, jit=0)
    m.gema(V(0, -.018, .160), Z, .024, .016, W1, 'Sombra', n=8)
    m.pieza('LobitoC', V(0, -.02, -.09), 'Lobito', 1.0)
    for j, (x, y, L, w) in enumerate(((0, .02, .34, .105), (.055, -.02, .27, .070), (-.055, -.02, .28, .070), (0, .08, .22, .060), (0, -.07, .25, .065))): m.mechon(V(x, y - .01, -.085), uni(V(x*2.2, y*2.0 - .15, -1)), L, w, w*.6, W1, W1, arriba=Y, dobla=V(0, .35, 0), mat='LoboP' if j in (0, 1, 2) else 'LoboO', quilla=.5, perfil=((0, .8), (.3, 1), (.7, .5), (1, 0)), jit=0, jit_p=0)
def efectos(m):
    """Lo que aparece en sus movimientos: las emociones, huesitos, fueguitos verdes, las pulgas, terrones, el hueso enterrado, la polilla luna, el cachorro fantasma, el sello del suelo, el de la palma y el brillo de la luna del báculo."""
    EV._emociones(m); ella = S['ella']; e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); az = random.Random(5)
    for i in range(6): e(f'Huesito{i}'); L = .070 + .018*(i % 3); Q.canilla(m, V(0, -L, 0), V(0, L, 0), .0155 + .002*(i % 2))
    for i in range(8): e(f'Fueguito{i}'); Q.llama(m, V(0, -.045, 0), V(.10*(1 if i % 2 else -1), 1, 0), .135 + .02*(i % 3))
    for i in range(6): e(f'Pulguita{i}'); m.gema(O_, Y, .017, .012, W1, 'LuzO', n=6); m.gema(V(0, .006, .010), Z, .009, .008, W1, 'LuzQ', n=5); [m.tubo([V(sg*.012, 0, -.006), V(sg*.030, .018, -.012), V(sg*.034, -.018, -.016)], [.003, .003, .002], W1, 'LuzP', n=3, jit=0) for sg in (1, -1)]
    ti = (rgb('#2b1c22'), rgb('#7a5a4c')) if not ella else (rgb('#33202c'), rgb('#8a6260'))
    for i in range(6): e(f'Terron{i}'); bola(m, O_, .034 + .010*(i % 3), lambda u, k, c, n: mz(ti[0], ti[1], min(1, max(0, .35 + .6*n[1]))), 'TelaP', n=6, jit=.014)
    e('HuesoG'); Q.canilla(m, V(-.205, 0, 0), V(.205, 0, 0), .050); [Q.runa(m, V(x, .040, .0), Y, X, .030, i, 'LuzP') for i, x in enumerate((-.09, 0, .09))]
    polilla(m); lobito(m); e('SelloA'); sello(m, 1.0, Y, Z); e('SelloM'); sello(m, .30, Z, Y, 1.6)
    if 'Cubo' in m.piezas:                                                                                              # el brillo de la luna del báculo: crece cuando junta magia
        G_, a, f, n = EV._ejes_arma(); c = m.piezas['Cubo']['pivote'] + (a*.172 if ella else 0); m.pieza('LuzB', np.array(c, float), 'Baston', .002)
        for i in range(20): t = 2*math.pi*(i/12 if i < 12 else (i - 11.5)/8); o = uni((n if i < 12 else f)*math.cos(t) + a*math.sin(t)); m.mechon(c + o*.02, o, .42 if i % 3 == 0 else .25, .030, .012, W1, W1, arriba=f if i < 12 else n, mat='LuzQ|arma' if i % 3 else 'LuzP|arma', quilla=.6, perfil=((0, 1), (.3, .6), (1, 0)), jit=0, jit_p=0)
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]
MV.efectos_de = efectos_de
SOBRAN = ('Punta', 'Farol', 'Papeles', 'Grimorio', 'Estuche', 'Embozo', 'Broche', 'Sello', 'Astro', 'Canillera', 'Sandalia', 'Aro0', 'Aro1', 'Aro2', 'Llama', 'Chispas', 'Cinto', 'Enagua', 'Pano', 'Faldon', 'Estola', 'Tunica', 'Pelerina', 'Venda', 'Capa', 'Capucha', 'Cogotera', 'Velo', 'Lazo', 'Libro', 'Tapa', 'Pagina', 'Runa', 'Chispita', 'Mota', 'Flor', 'Piso', 'Palma', 'Brillo')
def poda(m):
    """Los huesos de la ropa del mago que se quedaron sin nada encima."""
    while True:
        ma = {q['padre'] for q in m.piezas.values()}; L = [n for n, q in m.piezas.items() if not q['caras'] and n not in ma and (n.startswith(SOBRAN) or n in ('MangaD', 'MangaI'))]
        if not L: return
        for n in L: m.piezas.pop(n); m.orden.remove(n); m.blandas.pop(n, None)

def _ropa(P, g):
    """La piel que queda adentro de la túnica se guarda con ella puesta. El pelo que cede lo dice mau_pelo.despeja."""
    P = np.asarray(P, float); r = np.full(len(P), '', dtype='U16'); g = np.asarray(g); r[(g == 'tronco') & (P[:, 1] > .960) & (P[:, 1] < 1.330)] = 'sin_armadura'
    for l, sg in (('D', 1), ('I', -1)): H_, Co, Mu = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA')); a = ((P - H_) @ (Co - H_))/((Co - H_) @ (Co - H_)); t = ((P - Co) @ (Mu - Co))/((Mu - Co) @ (Mu - Co)); r[(g == 'brazo' + l) & (a > .30) & (t < .34)] = 'sin_armadura'          # el codo, bajo la manga: al doblarlo mucho la atravesaba
    for l, sg in (('D', 1), ('I', -1)): I_, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('INGLE', 'RODILLA', 'TOBILLO')); a = ((P - I_) @ (R_ - I_))/((R_ - I_) @ (R_ - I_)); t = ((P - R_) @ (K_ - R_))/((K_ - R_) @ (K_ - R_)); r[(g == 'pierna' + l) & (a > .06) & (t < .50)] = 'sin_pantalones'          # bajo la falda larga no se ven: al levantar la rodilla la atravesaban
    return r
def huesos(m, h=.0135, hc=.0095, fino=1.0):
    """El cuerpo y los huesos de todo lo que se pone. Devuelve la postura de reposo."""
    E = C.Postura0(m); S.pop('en_hombros', None); EV.MALLAS.clear(); CADENAS.clear(); MANGA.clear(); C._ropa_encima = _ropa; S['_R'] = AC.cuerpo(m, h, hc, fino); E.cola = [np.asarray(q, float) for q in C.COLA]; R2.colores()
    for q in m.piezas.values(): q['caras'] = [list(c) for c in q['caras']]
    R2.pegada(m, ())
    for f in (EV.zapatos, EV.pantalones, EV.armadura, EV.casco): viste(m, 'mago', f, m, E)                                # los huesos de la ropa: las caras se van
    viste(m, 'mago', EV.baston, m); viste(m, 'mago', EV.legendario, m, E)
    P_ = {n: q['pivote'] for n, q in m.piezas.items()}; m.puntas = {n: _punta(m, P_, n) for n, q in m.piezas.items() if len(q['caras']) > 1 and ranura_de(q['caras'][0][3]).startswith('mago')}
    for q in m.piezas.values(): q['caras'] = [c for c in q['caras'] if not ranura_de(c[3]).startswith(('mago', 'armadura_', 'casco_', 'zapatos_'))]
    for n in [n for n in m.blandas if not m.piezas[n]['caras'] and n in ('Tunica', 'Pelerina', 'Capa', 'Capucha', 'Cogotera', 'Estola', 'Enagua')]: m.blandas.pop(n)
    return E
def ropa(m, E):
    with Q.tonos():
        R2._cin.clear(); m.mats.setdefault('Pelaje|sin_zapatos', m.mats['Pelaje'])
        for n in [a + l for a in ('Pie', 'Garra', 'PeloPie') for l in 'DI']:                                              # las babuchas son cerradas: el pie se guarda entero
            for c in m.piezas[n]['caras']:
                if '|' not in c[3]: b = c[3] + '|sin_zapatos'; m.mats.setdefault(b, m.mats[c[3]]); c[3] = b
        for r, f in (('zapatos', Q.zapatos), ('pantalones', Q.pantalones), ('armadura', Q.armadura), ('casco', Q.casco), ('arma', Q.baston)): viste(m, r, f, m, E)
        MP.despeja(m); AC.gola_vestida(m, E); Q.epico(m, E, viste); Q.legendario(m, E, viste)
        for z in ('LuzP', 'LuzQ'): m.mats.setdefault(z + '|arma', m.mats[z])
        efectos(m)
    poda(m); [m.puntas.pop(n) for n in list(m.puntas) if n not in m.piezas or len(m.piezas[n]['caras']) > 1]          # lo que ya tiene lo suyo encima se mide de nuevo
    for n, q in m.piezas.items():
        if q['padre'] is None and n != NOMBRE: raise SystemExit(f'sin madre: {n}')
def armar(m, h=.0135, hc=.0095, fino=1.0): ropa(m, huesos(m, h, hc, fino))
CLAROS = dict(PeloCola=.35, PielCola=.35, PeloCabeza=.35, Gola=.25, GolaV=.30, Pelaje=.22, OrejaD=.30, OrejaI=.30)                # el pelo oscuro no se apaga del todo en los rincones
def luz(m, dirs=60, minimo=.60, tinte=None):
    ca = {n: CLAROS.get(n, 0) for n in m.piezas}; an = {n: [np.array(c[2], float) for c in m.piezas[n]['caras']] for n, k in ca.items() if k}; MV.luz(m, dirs, minimo=minimo, tinte=tinte or ((.97, .93, 1.0) if not S['ella'] else (1.0, .93, .98)))
    for n, L in an.items():
        for c, v in zip(m.piezas[n]['caras'], L): c[2] = mz(np.asarray(c[2], float), v, ca[n])
achica, se_ven, SIN_LUZ = EV.achica, MV.se_ven, MV.SIN_LUZ
def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60, h=.0135, hc=.0095):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    if con_clips: import labrador_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    return achica(m, escala)

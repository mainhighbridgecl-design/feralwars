"""El Mau egipcio que uno ocupa: el gato arquero, él y ella, con todo lo que se pone y listo para moverse.

    import mau_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

Ranuras del juego: casco, armadura, pantalones, zapatos y arma (arco, carcaj y flechas). «_epico» y «_legendario» son los adornos de esas rarezas y «sin_<ranura>» es el
pelo que se ve si esa ropa no está; «con_<ranura>», el pelo corto que lo reemplaza en las orillas cuando sí está. «var_*» son las formas para elegir (RASGOS). Sin nada puesto no lleva NADA.
El cuerpo está en mau_cuerpo.py, la ropa en mau_ropa.py y el esqueleto en mau_huesos.py. Las telas y las cadenas son las del Esfinge (esfinge_vivo.py).
"""
import math, random, sys
import numpy as np
import mau_cuerpo as B
import esfinge as G, esfinge2 as E2, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV, mau_ropa as T
from prismas import *
from raton_ladron import aro, bola
from pano import capsula, elipsoide
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = EV.NOMBRE = G.NOMBRE; h_ = C.h_; W1 = V(1, 1, 1); t_ = T.t_
RANURAS = EV.RANURAS; ESCALA = .78
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
CADENAS, FALDA, CAPA, Vista, cola_de, nueva_falda, nueva_capa = EV.CADENAS, EV.FALDA, T.CAPA, EV.Vista, EV.cola_de, EV.nueva_falda, T.nueva_capa
viste, ranura_de, cuelga_de, blanda, cristal = EV.viste, EV.ranura_de, EV.cuelga_de, EV.blanda, EV.cristal
def quien(q): EV.QUIEN = q; G.sexo(q); R2.colores()
# formas para elegir: qué ranuras var_* se ven con cada opción. La primera es la de fábrica
RASGOS = dict(marca=dict(nada=('var_entera',), oreja=('var_mordida',), cicatriz=('var_entera', 'var_cicatriz'), las_dos=('var_mordida', 'var_cicatriz')), mechon=dict(liso=(), jopo=('var_jopo',), patillas=('var_patillas',), los_dos=('var_jopo', 'var_patillas')))
def formas(marca='nada', mechon='liso'): return set(RASGOS['marca'][marca]) | set(RASGOS['mechon'][mechon])
VARIANTES = ('var_entera', 'var_mordida', 'var_cicatriz', 'var_jopo', 'var_patillas')

# ------------------------------------------------------------------------------ choques de las telas
def choques_falda(E): return R2.choques(E, x=.012)
def choques_capa(E, brazos=.150):
    """La media capa no toca el carcaj: por ahí tiene una pared."""
    L = R2.choques(E, True, .070)
    for l in 'DI': L += [capsula(E.pos['Antebrazo' + l], E.pos['Mano' + l], brazos, .120), capsula(E.pos['Mano' + l], E.mundo('Mano' + l, E.P['Dedos' + l]), .100, .085)]
    if getattr(E, 'cola', None) is not None: L += [capsula(a_, b_, .165, .160) for a_, b_ in zip(E.cola[:-1], E.cola[1:])]                    # el plumero: con sus mechones es el doble de ancho que el hueso
    L.append(capsula(E.mundo('Torso', V(-.255, 1.40, -.395)), E.mundo('Torso', V(-.10, .930, -.380)), .125, .105)); return L

# ------------------------------------------------------------------------------ vestir
def armadura(m, E):
    ella = S['ella']; [m.pieza('Hombrera' + l, V(sg*.185, 1.345, -.005), 'Torso') for l, sg in (('D', 1), ('I', -1))]; T.torso(m, E); [T.manga(m, E, l, sg) for l, sg in (('D', 1), ('I', -1))]; (T.collar_cuentas if ella else T.manto_plumas)(m, E); T.hombros(m, E); T.capa(m, E, choques_capa(E))
    if not ella: T.bufanda(m, E)
def pantalones(m, E): R2._cin.clear(); EV.campo_falda(m, E); T.faldellin(m, E); T.cinto(m, E); T.colgantes(m, E)
def arma(m, E): T.arco(m, E); T.carcaj(m, E)
def epico(m, E):
    ella = S['ella']; en = S['en_hombros']
    def hombros():
        m.en('AstroD')
        for i in range(5): a = 90 + (i - 2)*17; p, n = en(a, .98); o = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); cristal(m, p + n*.040, uni(o*.85 + Y*(.30 + .22*(i % 2))), .145 + .05*(i % 2), .026)
        m.en('AstroI')
        for i in range(3): a = 270 + (i - 1)*20; p, n = en(a, .92); o = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); cristal(m, p + n*.030, uni(o*.9 + Y*.25), .110 + .03*(i == 1), .022)
    def corona():
        m.en('Gorro')
        for l, a, k in ((-44, 84, .8), (-26, 82, 1.0), (26, 82, 1.0), (44, 84, .8)): p = R.casco(l, a, .050); n = uni(p - S['O_casco']); cristal(m, p, uni(n + Y*.6), .110*k, .020*k)
    def palas():
        G_, a, f, s = T.ejes_arco()
        for z, l in ((1, 'A'), (-1, 'B')):
            for pz, x, y in (('0', .20, .05), ('1', .56, -.05), ('1', .70, -.13)): m.en(f'Pala{l}{pz}'); [cristal(m, G_ + a*z*x + f*y + s*w*.030, uni(f*.8 + s*w*.7 + a*z*.5), .105, .020) for w in (1, -1)]
    viste(m, 'armadura_epico', hombros); viste(m, 'casco_epico', corona); viste(m, 'arma_epico', palas)
def legendario(m, E):
    """Alas de halcón de luz a la espalda, el disco del sol sobre la cabeza y plumas de luz en los tobillos y en las puntas del arco."""
    ella = S['ella']
    def alas():
        for l, sg in (('D', 1), ('I', -1)):
            m.pieza('Ala' + l, V(sg*.09, 1.300, -.400), 'Torso'); b = V(sg*.09, 1.300, -.430)
            for j, (g, L, w) in enumerate(((62, .56, .050), (44, .66, .056), (26, .70, .058), (8, .66, .056), (-10, .56, .052), (-28, .44, .046))): a = math.radians(g); d = uni(V(sg*math.cos(a), math.sin(a), -.30)); m.mechon(b + d*.10, d, L, w, .010, W1, W1, arriba=-Z, dobla=V(0, -.12, .06), quilla=.6, mat='Aureola' if j % 2 else 'OroLuz', perfil=((0, .35), (.25, .85), (.6, 1), (.85, .7), (1, 0)), jit=0, jit_p=0)
    def disco_sol():
        c = S['HC'] + V(0, .470, -.080); m.pieza('Aureola', c, 'Cabeza'); aro(m, c, Z, .155, .0150, W1, 'Aureola', n=36)
        for i in range(12): t = 2*math.pi*i/12; o = X*math.cos(t) + Y*math.sin(t); cristal(m, c + o*.175, o, .095 if i % 3 == 0 else .055, .016 if i % 3 == 0 else .011, 'Aureola' if i % 3 else 'Gema')
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            m.en('Zapato' + l); b = S['TOBILLO']*V(sg, 1, 1) + V(sg*.095, .035, -.040)
            for i in range(4): m.mechon(b + V(0, .012*i, 0), uni(V(sg*(.55 - .10*i), .35 + .26*i, -.80 + .05*i)), .200 + .030*i, .030, .008, W1, W1, arriba=V(sg, 0, .3), dobla=V(0, .25, 0), quilla=.6, mat='Aureola', perfil=((0, .5), (.35, 1), (.75, .7), (1, 0)), jit=0, jit_p=0)
    def puntas():
        G_, a, f, s = T.ejes_arco()
        for z, l in ((1, 'A'), (-1, 'B')):
            m.en(f'Pala{l}1')
            for i in range(3): m.mechon(G_ + a*z*(.60 + .09*i) + f*(-.04 - .05*i), uni(f*.9 + a*z*(.5 + .2*i)), .20 - .03*i, .030, .008, W1, W1, arriba=s, dobla=a*z*.2, quilla=.6, mat='Aureola', perfil=((0, .4), (.35, 1), (.75, .7), (1, 0)), jit=0, jit_p=0)
    viste(m, 'armadura_legendario', alas); viste(m, 'casco_legendario', disco_sol); viste(m, 'zapatos_legendario', tobillos); viste(m, 'arma_legendario', puntas)

# ------------------------------------------------------------------------------ lo que flota: emociones y gracias
def efectos(m):
    EV._emociones(m); e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); ella = S['ella']; az = random.Random(8)
    e('Bicho')                                                                                                          # la gracia: un escarabajo que se le posa. Es de verdad, no de oro
    n0 = len(m.piezas['Bicho']['caras']); T.escarabajo(m, V(0, 0, 0), Y, Z, .050); [m.pieza(f'Elitro{l}', V(sg*.004, .018, .010), 'Bicho', .002) for l, sg in (('D', 1), ('I', -1))]
    for l, sg in (('D', 1), ('I', -1)): m.en(f'Elitro{l}'); m.mechon(V(sg*.006, .020, .006), uni(V(sg*.75, .45, -.55)), .085, .026, .004, W1, W1, arriba=Y, mat='Papel', quilla=.6, perfil=((0, .3), (.45, 1), (.8, .8), (1, 0)), jit=0, jit_p=0)
    e('PlumaS'); T.pluma(m, V(0, 0, -.20), Z, Y, .42, .056, t_('M3'), t_('M0'), t_('I0'), punta=t_('G0'), nb=3); m.piezas['PlumaS']['caras'] += [[c[0][::-1] - c[1]*.004, -c[1], c[2], c[3]] for c in m.piezas['PlumaS']['caras']]             # la pluma con que juega
    for i in range(6): e(f'Hoja{i}'); m.mechon(V(0, 0, -.035), Z, .080, .024, .006, rgb('#4f9a3c'), rgb('#bfe86a'), arriba=Y, dobla=V(0, .3, 0), mat='Pluma')
    e('Mira'); aro(m, V(0, 0, 0), Z, .16, .008, W1, 'OroLuz', n=28); [m.tubo([V(math.cos(t), math.sin(t), 0)*.12, V(math.cos(t), math.sin(t), 0)*.21], [.007, .003], W1, 'OroLuz', n=5, jit=0) for t in (0, math.pi/2, math.pi, 1.5*math.pi)]
    for l, mt in (('V', 'LuzV'), ('B', 'LuzB'), ('F', 'Brasa'), ('S', 'LuzS')):                                              # la luz de la punta: apunta a +Z, como la flecha
        e('Fulgor' + l); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=8, p=2, fase=.5) for z, r in ((-.30, .004), (-.12, .020), (.0, .034), (.06, .022), (.16, .002))], W1, mt, jit=0, jit_p=0); [m.mechon(V(math.cos(t), math.sin(t), 0)*.03, V(math.cos(t), math.sin(t), -.55), .110, .018, .004, W1, W1, arriba=Z, mat=mt, quilla=.6, perfil=((0, .6), (.3, 1), (1, 0)), jit=0, jit_p=0) for t in (.4, 1.97, 3.54, 5.11)]
    for i in range(4): T.flecha(m, f'FlechaX{i}', V(0, 0, 0), Z, X, NOMBRE, .002)
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Bicho', 'Elitro', 'PlumaS', 'Hoja', 'Mira', 'Fulgor', 'FlechaX')
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]

# ------------------------------------------------------------------------------ armar todo
def materiales(m):
    EV.materiales(m); T.materiales(m); B.materiales(m)
    for n, c in (('LuzV', (.25, 1.0, .30)), ('LuzB', (.85, 1.0, .95)), ('LuzS', (.62, 1.0, .20))): m.material(n, tuple(q*.1 for q in c), emis=c, fuerza=1.3, rug=.4)
def _ropa(P, g):
    """Debajo de qué ropa queda cada punto del cuerpo: solo lo que de verdad se tapa."""
    r = np.full(len(P), '', dtype='U16'); g = np.asarray(g); y = P[:, 1]; r[(g == 'tronco') & (y > .930) & (y < 1.395)] = 'sin_armadura'; r[(g == 'tronco') & (y <= .930) & (y > .850)] = 'sin_pantalones'
    for l, sg in (('D', 1), ('I', -1)):
        H, Co, M, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA', 'RODILLA', 'TOBILLO')); q = g == 'brazo' + l; t1 = ((P - H) @ (Co - H))/((Co - H) @ (Co - H)); t2 = ((P - Co) @ (M - Co))/((M - Co) @ (M - Co)); r[q & (t1 < .34) & (t2 < 0)] = 'sin_armadura'; r[q & (t2 > (.30 if sg > 0 else .54)) & (t2 < .92)] = 'sin_armadura'
        t = ((P - R_) @ (K_ - R_))/((K_ - R_) @ (K_ - R_)); r[(g == 'pierna' + l) & (t > (.44 if not S['ella'] else .60))] = 'sin_zapatos'
    d = P - S['HC'] - V(0, -.010, 0); la = np.degrees(np.arcsin(np.clip(d[:, 0]/np.maximum(1e-9, np.linalg.norm(d, axis=1)), -1, 1))); fi = np.degrees(np.arctan2(d[:, 1], d[:, 2])); fi = np.where(fi < -80, fi + 360, fi); bo = np.interp(np.abs(la), (0, 14, 34, 60, 80), (72, 80, 88, 82, 80)); fin = np.interp(np.abs(la), (0, 44, 74, 84), (180, 174, 148, 112)); r[np.isin(g, ('cabeza', 'cuello')) & (fi > bo) & (fi < fin) & (np.abs(la) < 80)] = 'sin_casco'; return r
C._ropa_encima = _ropa
def armar(m, h=.0135, hc=.0095, fino=1.0):
    E = C.Postura0(m); S.pop('en_hombros', None); EV.MALLAS.clear(); CADENAS.clear(); S['_R'] = B.cuerpo(m, h, hc, fino); E.cola = [np.asarray(q, float) for q in C.COLA]; R2.colores()
    viste(m, 'zapatos', T.zapatos, m, E); viste(m, 'pantalones', pantalones, m, E); viste(m, 'armadura', armadura, m, E); viste(m, 'casco', T.diadema if S['ella'] else T.gorro, m, E); viste(m, 'arma', arma, m, E); B.mau_pelo.despeja(m); epico(m, E); legendario(m, E); efectos(m)
    for n, q in m.piezas.items():
        if q['padre'] is None and n != NOMBRE: raise SystemExit(f'sin madre: {n}')
SIN_LUZ = ('Petalo', 'PielLuz', 'OrejaLuz')
def luz(m, dirs=60, dist=.75, minimo=.44, gama=.85, tinte=(1.0, .92, .90)):
    """La sombra de los rincones según lo que lleve puesto: el cuerpo sin la ropa, la ropa con el cuerpo debajo, el arma sola."""
    L = EV.prismas_lib(); g = math.pi*(3 - math.sqrt(5)); D = []; LU = {n for n, q in m.mats.items() if q['emis'] is not None and n.split('|')[0] not in SIN_LUZ}
    for i in range(dirs): y = 1 - 2*(i + .5)/dirs; r = math.sqrt(1 - y*y); D.append((r*math.cos(g*i), y, r*math.sin(g*i)))
    D = np.ascontiguousarray(np.array(D, np.float32)); fx = set(efectos_de(m)); tn = np.asarray(tinte); base = lambda r: r == '' or r.startswith('sin_'); ropa = lambda r: r in RANURAS and r != 'arma'
    for tapan, reciben, mi in ((lambda r: base(r) or r == 'var_entera', lambda r: base(r) or r.startswith(('var_', 'con_')), minimo + .06), (lambda r: r == '' or ropa(r), ropa, minimo), (lambda r: r == 'arma', lambda r: r == 'arma', minimo + .08), (lambda r: r == '' or ropa(r), lambda r: r.endswith(('_epico', '_legendario')), minimo)):
        T_, F = [], []
        for n in m.orden:
            if n in fx or m.piezas[n]['escala'] < .5 and not n.startswith('ColaE'): continue
            for f in m.piezas[n]['caras']:
                r = ranura_de(f[3])
                if f[3] in LU: continue
                if tapan(r) and not n.startswith('ColaE'):
                    for a in range(1, len(f[0]) - 1): T_.append((f[0][0], f[0][a], f[0][a + 1]))
                if reciben(r): F.append(f)
        if not T_ or not F: continue
        T_ = np.ascontiguousarray(np.array(T_, np.float32)); L.preparar(T_.ctypes.data, len(T_)); P = np.ascontiguousarray(np.array([f[0].mean(0) for f in F], np.float32)); N = np.ascontiguousarray(np.array([f[1] for f in F], np.float32)); o = np.zeros(len(F), np.float32); L.ao(len(F), P.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, 0.0, o.ctypes.data); L.soltar()
        for f, a in zip(F, o): k = mi + (1 - mi)*float(a)**gama; f[2] = f[2]*k*(1 - (1 - tn)*(1 - k))
achica = EV.achica
def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60, h=.0135, hc=.0095):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    if con_clips: import mau_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    return achica(m, escala)
def se_ven(puesto, forma=None):
    """Las ranuras a la vista. puesto: {ranura: rareza}; forma: el conjunto de formas(...)."""
    return {''} | (formas() if forma is None else set(forma)) | {'sin_' + r for r in RANURAS if r not in puesto} | {'con_' + r for r in puesto} | set(puesto) | {f'{r}_{q}' for r, q in puesto.items()}

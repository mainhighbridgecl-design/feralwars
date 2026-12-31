"""El Rottweiler jugable, listo para el juego: arte3d/vivos/perro_rottweiler/.

    python3 herramientas/al_juego.py hornear rottweiler_vivo /tmp/rottweiler/juego/horno.pkl       modela y anima (tres minutos)
    python3 herramientas/rottweiler_juego.py --horno=/tmp/rottweiler/juego/horno.pkl               y con eso arma los archivos del juego

    modelo.glb   su cuerpo, la ropa y las dos hachas del Berserker (su clase de siempre) y sus 58 animaciones
    ojos.glb     sus ojos y los otros cinco para elegir (ojos_al_juego.py)
    datos.json   medidas, qué suena, qué gestos llevan piezas sueltas y los colores de cada rareza («rampas»)

Las mismas mallas y los mismos nombres que los demás (ver maine_coon_juego.py), para que juego3d/jugador/personaje_vivo.gd lo vista igual. Lo suyo:
  rarezas   como en el Golden: cada cara de la ropa sabe de qué familia es y qué tan oscura es dentro de ella, y personaje.gdshader la cambia por el mismo tono de la otra
            rareza. Eso se averigua armando el modelo dos veces: con sus colores y con una paleta que en vez de colores trae marcas
  brasas    el pelo de color fuego lleva UV2.x = 1: se enciende con la escala del hueso Furia (datos.json, «brasas»)
  furia     las llamas de la nuca, las orejas y el hombro peludo (malla «furia»), para cuando está con la Rabia o el Frenesí
  casco     el cuerno quebrado y su bola de bronce van en «casco_comun»: en el legendario ese cuerno está entero y encendido
Los golpes no traen sus chispas ni el rastro de los filos: eso lo dibuja el juego (juego3d/habilidades/recetas_yunta.gd). Sí van las de los gestos.
"""
import json, math, os, random, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, rottweiler as H, rottweiler_vivo as G, rottweiler_ropa as RO, rottweiler_adornos as AD
import maine_coon_juego as EL, maine_coon_vivo as MV
from maine_coon_juego import color_final
from aligerar import caras_vistas
from prismas import V, Modelo, color8, curva, uni

CARPETA = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_rottweiler'); OJOS = 'var_ojos_0'; DE_OJO = ('Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB', 'Feliz', 'Sueno')
FAMILIAS = dict(A=5, O=4, R=5, K=5, B=5, T=3, M=5)              # y cuántos tonos trae cada una, del más claro al más oscuro. El rol es su lugar, desde 1. El 5 y el 6 (la hoja y su temple) se encienden al pegar
PARIENTE = dict(C='O', L='M'); CUANTOS = dict(FAMILIAS, C=4, L=4)      # el shader solo tiene lugar para ocho: el cobre cambia con el bronce, y el cuero crudo con la madera
ROL = {f: i + 1 for i, f in enumerate(FAMILIAS)}; FUEGO = 8; BRASA_PELO = 9; TONOS = 5; RAREZAS = ('normal', 'superior', 'epico', 'legendario')
# ranura -> triángulos de cada malla (cerca, media, lejos): vestido suma lo mismo que los demás
CUENTA = {'': (14600, 6100, 1750), OJOS: (1900, 820, 0), 'sin_armadura': (7600, 3150, 860), 'sin_pantalones': (3300, 1350, 340), 'sin_zapatos': (1900, 720, 90), 'sin_casco': (1200, 480, 150),
          'armadura': (9400, 3950, 1120), 'pantalones': (4300, 1700, 420), 'zapatos': (1500, 580, 130), 'casco': (2500, 1000, 270), 'casco_comun': (170, 80, 34), 'arma': (3000, 1180, 430), 'casco_legendario': (190, 90, 40), 'arma_legendario': (700, 300, 110)}
PESO_OJOS = {n + l: w for n, w in (('Pupila', 7.0), ('PupilaG', 4.5), ('Ojo', 3.2), ('Parpado', 2.0), ('ParpadoB', 1.4), ('Feliz', 1.5), ('Sueno', 1.5)) for l in 'DI'}
QUEDAN = ('Cadera', 'Torso', 'Cuello', 'Cabeza', 'Mandoble', 'Hacha2', 'ManoD', 'ManoI', 'Bolsa', 'MusloD', 'MusloI', 'Furia', 'Fuelle', 'FuelleT', 'Puerta', 'PuertaH')      # huesos que el juego busca por su nombre
DEL_JUEGO = ('Escama', 'Onda', 'Grieta', 'Destello', 'Piedra', 'Llama', 'Rojo')                                         # esto lo dibuja el juego con su propio fuego
PELEA = ('Aterriza', 'Ataque1', 'Ataque2', 'Ataque3', 'Zarpazo1', 'Zarpazo2', 'Doble_hachazo', 'Torbellino', 'De_lado', 'Voladora', 'Ejecutar', 'Rabia', 'Salto_furioso', 'Cabezazo', 'Pisoton', 'Frenesi', 'Grunido', 'Segundo_aire', 'Reto', 'Hierro', 'Imparable', 'Impacto_fuerte', 'Cae')
DE_PELEA = ('Chi', 'Polvo', 'Humo', 'Tizon')                                                                            # en la pelea, tampoco las chispas ni el polvo; en los gestos, sí
QUIETOS = ('Idle', 'Libre')                                                                                             # acá está casi siempre: sin piezas sueltas, que son una malla más

# ------------------------------------------------------------------------------ las rarezas
def brasas(r):
    """Los siete colores del fuego en esa rareza, como quedan en el juego. En la normal casi no arde."""
    L = H.VIOLETA if r == 'epico' else H.BRASAS; return [EL.srgb(np.array(e, float)*(.42 if r == 'normal' else 1.0)) for e, f in L]
def rampas():
    """{rareza: los 40 colores: ocho familias de cinco tonos}, como quedan en el juego."""
    S = {}; aro = lambda T: np.stack([np.interp(np.linspace(0, len(T) - 1, TONOS), np.arange(len(T)), np.asarray(T, float)[:, k]) for k in range(3)], 1)
    for r in RAREZAS:
        RO.pal(r); q = []
        for f, n in FAMILIAS.items(): q += [np.asarray(color8([(*T_, 1.0)])[0][:3], float)/255*EL.srgb(np.array([.57]*3)) for T_ in aro([getattr(RO, f'{f}{i}') for i in range(n)])]
        S[r] = [[round(float(x), 4) for x in c] for c in q + list(aro(brasas(r)))]
    RO.pal(); return S
def marcas():
    """El modelo armado con la paleta de marcas: cada color dice (qué tan oscuro, de qué familia, 1), a la mitad para que el tono al azar no lo sature."""
    pal = RO.pal
    def pinta(r='superior', clase='berserker'):
        pal(r, clase)
        for f, n in CUANTOS.items():
            for i in range(n): setattr(RO, f'{f}{i}', .5*np.array([i/(n - 1), ROL[PARIENTE.get(f, f)]/8, 1.0]))
    RO.pal = pinta
    try: q = G.construir(False, luz_=0)
    finally: RO.pal = pal; pal()
    return q
def roles(m):
    """{cara: (familia, tono 0..1)} de todo lo que se equipa. m: el modelo recién cargado, antes de juntar piezas. Lo que sale igual con la paleta de marcas que con la suya no es de la ropa: es pelo."""
    q = marcas(); z = G.construir(False, luz_=0); R = {}; mal = 0; tot = {}
    for n in m.orden:
        a, b, c0 = m.piezas[n]['caras'], q.piezas[n]['caras'], z.piezas[n]['caras']
        if not len(a) == len(b) == len(c0): mal += 1; continue
        for f, g, h in zip(a, b, c0):
            r = G.ranura_de(f[3]); mt = f[3].split('|')[0]
            if not r or r.startswith(('sin_', 'var_')): continue
            if mt[:-1] in ('Brasa', 'FiI', 'FiD'): R[id(f)] = (FUEGO, int(mt[-1])/6); continue
            if mt == 'Chispa': R[id(f)] = (FUEGO, .75); continue
            c = np.asarray(g[2], float); ar = np.linalg.norm(np.cross(np.asarray(f[0][1]) - f[0][0], np.asarray(f[0][-1]) - f[0][0]))
            if np.allclose(c, h[2], atol=1e-4) or c[2] < .04: tot['pelo'] = tot.get('pelo', 0) + ar; continue
            t, k = c[0]/c[2], c[1]/c[2]*8; ro = int(round(k))
            if abs(k - ro) > .14 or not 1 <= ro <= 7 or not -.03 <= t <= 1.03: tot['mezcla'] = tot.get('mezcla', 0) + ar; continue
            R[id(f)] = (ro, float(np.clip(t, 0, 1))); tot[ro] = tot.get(ro, 0) + ar
    s = sum(tot.values()); print('familias', {k: f'{100*v/s:.1f}%' for k, v in sorted(tot.items(), key=str)}, 'piezas que no calzan:', mal); return R

# ------------------------------------------------------------------------------ lo que cambia de forma en el legendario
def punta_cuerno():
    """Dónde se quebró el cuerno derecho y hacia dónde seguía (con el casco puesto, sin agrandar)."""
    cl = [(i/6, q) for i, q in enumerate(RO.CUERNO)]; ce = lambda u: H.h_(*(curva(cl, u)*V(-1, 1, 1))); return ce(.66), uni(ce(.66) - ce(.61))
def legendario(m):
    """Lo que se suma: el cuerno entero, con la punta al rojo, y los filos de las dos hachas siempre encendidos. Devuelve [(pieza, cara)] y las caras del cuerno quebrado, que ahí no van."""
    RO.pal('legendario'); q = Modelo('X', 5); G.materiales_vivos(q); q.pieza('Casco', (0, 0, 0)); RO.cuerno(q, -1); RO.pal(); c, d = punta_cuerno(); L = []
    for f in q.piezas['Casco']['caras']:
        x = np.asarray(f[0], float).mean(0) - c
        if x @ d > -.004 and np.linalg.norm(x) < .5: L.append(('Casco', [np.asarray(f[0], float)*m.escala, f[1], f[2], f[3].split('|')[0] + '|casco_legendario']))
    for l, h in (('I', 'Mandoble'), ('D', 'Hacha2')): L += [(h, [f[0], f[1], f[2], f'Brasa{f[3].split("|")[0][-1]}|arma_legendario']) for f in m.piezas['Filo' + l]['caras']]
    for _, f in L: m.mats.setdefault(f[3], m.mats[f[3].split('|')[0]])
    return L
def quebrado(m, TR):
    c, d = punta_cuerno(); n = 0
    for f in m.piezas['Casco']['caras']:
        x = np.asarray(f[0], float).mean(0)/m.escala - c
        if G.ranura_de(f[3]) == 'casco' and TR.get(id(f), (0,))[0] == ROL['O'] and x @ d > -.05 and np.linalg.norm(x) < .13: f[3] = f[3].split('|')[0] + '|casco_comun'; m.mats.setdefault(f[3], m.mats[f[3].split('|')[0]]); n += 1
    print('el cuerno quebrado:', n, 'caras')

# ------------------------------------------------------------------------------ qué se cuida
def pesos():
    """Lo que hay que cuidar más al aligerar: la cara, lo que hace su silueta (cuernos, yunque, fuelle, hachas) y sus emblemas."""
    la = lambda w, *n: {q + l: w for q in n for l in 'DI'}
    P = {k: v for k, v in EL.pesos_cara().items() if not k.startswith(('Trenza', 'Rubor'))}
    P.update({**la(1.45, 'OrejaM'), **la(1.8, 'Sueno', 'Afuera'), **la(1.35, 'Hombrera'), **la(1.0, 'Patilla', 'Rubor')}, Lengua2=1.1, Casco=1.5, Collar=1.25, Mandil=1.35, PuertaH=1.9, Puerta=1.3, Fuelle=1.1, FuelleT=1.25, FuelleP=1.2, Tubo=.8, Tirantes=.9, Bolsa=1.4, Ruedo=1.35, Broche=1.8, Tenazas=1.3, Carbon=1.1, Lena=1.0,
             Tira0=1.1, Tira1=1.1, Tira2=1.1, Mandoble=1.5, Hacha2=1.5, Dije=1.1, Cinto=1.2, Chispas=.8)
    M = {**P, 'Arrugas': .8, 'FuelleT': 2.1, 'PuertaH': 2.3, 'Broche': 2.0, **la(1.8, 'OrejaM'), **{f'Cola{i}': 1.3 for i in range(9)}}
    L = {**P, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'Lengua1': .8, 'Lengua2': .9, 'BigotesD': 0, 'BigotesI': 0, 'Dije': 0, 'Bolsa': .8, 'Tenazas': .9, 'Carbon': .8, 'Lena': .9, 'Tira0': .7, 'Tira1': .7, 'Tira2': .7, 'Tubo': 0, 'Chispas': 0, **la(1.8, 'OrejaM'), **la(0, 'Rubor'), 'Cabeza': 1.6, 'Copete': 1.4, 'Nariz': 2.2, 'HocicoD': 1.8, 'HocicoI': 1.8, 'Casco': 1.9, 'Mandil': 1.3,
         'PuertaH': 1.8, 'Mandoble': 2.1, 'Hacha2': 2.1, 'HombreraD': 2.6, 'FuelleT': 1.6, **la(1.6, 'Afuera'), **{f'Cola{i}': 1.35 for i in range(9)}, **{f'{n}{i}': 1.2 for n in ('Gola', 'Gorja') for i in range(8)}, **la(0, 'Dedos', 'Puntas', 'Pulgar', 'Garra', 'Comisura', 'Colmillo', 'Feliz', 'Sueno', 'Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB')}
    return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes."""
    la = lambda *n: tuple(q + l for q in n for l in 'DI'); aro = tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + ('Copete', 'NucaP') + la('Patilla'); pi = ('Cadera',) + la('Muslo', 'Canilla')
    return {'': aro + ('Pecho', 'Torso') + tuple(f'Cola{i}' for i in range(9)) + la('Pie', 'OrejaM', 'Hombro'), 'sin_armadura': aro + ('Pecho', 'Torso') + la('Hombrera'), 'sin_pantalones': pi, 'sin_zapatos': la('Pie', 'Canilla'), 'sin_casco': aro, 'armadura': aro + ('Pecho', 'Torso', 'HombreraI', 'FuelleP'), 'pantalones': pi + ('Cinto',), 'zapatos': la('Pie', 'Canilla')}
Y = V(0, 1, 0)
BULTOS = tuple(n + l for n in ('Brazo', 'Antebrazo', 'Mano', 'Canilla', 'Pie') for l in 'DI')
bulto = None                                                    # del Golden: una pieza hecha de cien mechones, de lejos, en un solo bulto

def cuernos_lejos(m, TO):
    """Los cuernos, de lejos: al aligerarlos desaparecían. Cuatro caras y cuatro tramos cada uno. Devuelve [(triángulo, normal, tono dentro del fierro)]."""
    cl = [(i/6, q) for i, q in enumerate(RO.CUERNO)]; T = []
    for sg in (1, -1):
        ce = lambda u: H.h_(*(curva(cl, u)*V(sg, 1, 1)))*m.escala; S = []; N = V(0, 0, 1)
        for u, r in ((.04, .070), (.30, .060), (.56, .050), (.78, .034), (1.0, .010)) if sg > 0 else ((.04, .070), (.30, .060), (.56, .050), (.66, .046)):
            d = uni(ce(min(1, u + .03)) - ce(max(0, u - .03))); a = uni(np.cross(d, N)); b = np.cross(d, a); S.append([ce(u) + (a*math.cos(g) + b*math.sin(g))*r*m.escala for g in (.785, 2.356, 3.927, 5.498)])
        for i in range(len(S) - 1):
            for k in range(4):
                j = (k + 1) % 4; ce_ = (np.mean(S[i], 0) + np.mean(S[i + 1], 0))/2
                for t in ((S[i][k], S[i][j], S[i + 1][j]), (S[i][k], S[i + 1][j], S[i + 1][k])):
                    x = np.array(t); no = np.cross(x[1] - x[0], x[2] - x[0]); no = no/np.linalg.norm(no)
                    if no @ (x.mean(0) - ce_) < 0: x, no = x[::-1], -no
                    T.append((x, no, .66 - .24*no[1] if not (sg > 0 and i == 3) else -1.))                 # la punta, al rojo
    return T
def es_cuerno(P):
    """Qué puntos (sin agrandar) son de los cuernos, y no de la copa."""
    cl = [(i/6, q) for i, q in enumerate(RO.CUERNO)]; C_ = np.array([H.h_(*(curva(cl, u)*V(sg, 1, 1))) for sg in (1, -1) for u in np.linspace(.09, .72, 40)]); return np.sqrt(((P[:, None] - C_[None])**2).sum(2)).min(1) < .10
def ejes():
    """Los ejes de la cara y el centro de cada palma (el modelo ya está despierto)."""
    G0, *_ = G._ejes_arma(); p = G0 - G.MUNECA*np.array([-1.0, 1, 1]); return dict(ojos={l: (c, n, np.array(s, float), u, R) for l, (c, n, s, u, R) in G.MC.EJE_OJO.items()}, palma={'I': p, 'D': p*np.array([-1.0, 1, 1])})

def a_la_vista(m, guarda, fxs, cache, fresco):
    """Qué caras se ven alguna vez: vestido entero y sin nada."""
    if os.path.exists(cache) and os.path.getmtime(cache) > fresco: return np.load(cache, allow_pickle=True).item()
    ve = {n: [False]*len(guarda[n]) for n in m.orden}
    for va in ({'', OJOS, 'casco_comun', *G.RANURAS}, {'', OJOS} | {'sin_' + r for r in G.RANURAS}):
        t0 = time.time(); I_ = {n: [k for k, f in enumerate(guarda[n]) if G.ranura_de(f[3]) in va] for n in m.orden}
        for n in m.orden: m.piezas[n]['caras'] = [guarda[n][k] for k in I_[n]]
        v = caras_vistas(m, fuera=fxs, cada=1.4, n_lados=16)
        for n in m.orden:
            for k, x in zip(I_[n], v[n]): ve[n][k] = ve[n][k] or bool(x)
        print('  a la vista', sorted(va - {'', OJOS})[:2], '%.0f s' % (time.time() - t0), flush=True)
    for n in m.orden: m.piezas[n]['caras'] = guarda[n]
    np.save(cache, ve, allow_pickle=True); return ve

def ojos_lejos(m, ix, EJES):
    """De lejos los ojos se perdían: van dibujados. El botón negro con la brasa por dentro y su brillo, sobre un aro que lo despega del pelo."""
    T = []
    for l, (c0, n0, s0, u0, R0) in EJES.items():
        c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala; sg = 1 if l == 'D' else -1
        for a_, b_, h_, k_, tono, x_, y_ in ((.76, .60, .94, 8, (120, 54, 24, 255), 0, -.04), (.64, .50, 1.03, 8, (14, 9, 8, 255), 0, -.04), (.40, .20, 1.08, 6, (255, 120, 30, 110), 0, -.26), (.20, .18, 1.12, 6, (255, 255, 255, 255), .18, .12)):
            an = np.arange(k_)*2*np.pi/k_ + (np.pi/8 if k_ == 8 else 0); ce = c0 + n0*R0*h_ + s0*R0*x_ + u0*R0*y_; bo = ce + np.cos(an)[:, None]*s0*R0*a_ + np.sin(an)[:, None]*u0*R0*b_; ce = ce + n0*R0*.04; tr = np.array([(ce, bo[q], bo[(q + 1) % k_]) for q in range(k_)])
            if np.cross(tr[0, 1] - tr[0, 0], tr[0, 2] - tr[0, 0]) @ n0 < 0: tr = tr[:, ::-1]
            T.append((tr.reshape(-1, 3).astype(np.float32), np.repeat([n0], 3*k_, 0).astype(np.float32), np.repeat([tono], 3*k_, 0).astype(np.uint8), np.full(3*k_, ix['Cabeza'])))
    return T

# ------------------------------------------------------------------------------ la furia: llamas de verdad
def furia_viva(m, ix):
    """Lenguas de fuego en la nuca, detrás de las orejas, en el lomo, en el hombro peludo y en los filos: tres capas, cada una más corta y más clara. El juego las estira y las mece."""
    az = random.Random(77); F = []; pf = lambda: az.uniform(0, 1); CAPAS = ((0, 1.0, 1.0, 3), (1, .70, .72, 2), (2, .44, .50, 2)); Z = V(0, 0, 1)
    def mata(pieza, p, sale, sube, n0, L, w, n=1.0):
        for capa, kL, kw, cu in CAPAS:
            for _ in range(max(1, int(round(cu*n)))): MV.llama(F, pieza, np.asarray(p, float) + V(az.uniform(-.03, .03), az.uniform(-.03, .03), az.uniform(-.03, .03)), sale, sube + V(az.uniform(-.2, .2), 0, az.uniform(-.12, .12)), n0, L*kL*az.uniform(.75, 1.25), w*kw*az.uniform(.85, 1.15), capa, pf(), az.uniform(-.9, .9))
    for i in range(9):                                                                                                  # el cuello de toro, por atrás
        g = math.radians(180 + (i - 4)*20 + az.uniform(-5, 5)); d = V(math.sin(g), 0, math.cos(g)); mata(f'Gorja{int(round(math.degrees(g)/45)) % 8}', V(d[0]*.30, 1.55 + az.uniform(-.05, .05), .03 + d[2]*.26), d + Y*.5, Y + d*.35 + Z*-.15, d, .74, .100)
        if i % 2 == 0: mata(f'Gola{int(round(math.degrees(g)/45)) % 8}', V(d[0]*.36, 1.40, .0 + d[2]*.28), d + Y*.35, Y + d*.30 + Z*-.15, d, .60, .088, .8)
    for sg, l in ((1, 'D'), (-1, 'I')):                                                                                 # detrás de las orejas
        for i in range(3): d = uni(V(sg*.7, .2, -.7)); mata('Cabeza', H.h_(sg*(.325 + .01*i), .10 - .10*i, -.16 - .02*i), d + Y*.8, Y - Z*.45 + V(sg*.25, 0, 0), d, .54, .078, .8)
    fb = H.musculos(-1)[0]
    for i in range(7): q, n = fb(az.uniform(-75, 75), .04 + .11*i); mata('BrazoI', q, uni(np.asarray(n) + Y*.5), Y + np.asarray(n)*.25 - Z*.15, np.asarray(n), .50, .076, .8)      # el hombro peludo
    for pieza, (G0, a, f, n), K in (('Mandoble', G._ejes_arma(), G.K_HACHA), ('Hacha2', G._ejes_otra(), G.K_HACHA)):      # y los dos filos: el fuego sale del canto
        for i in range(10): u = i*5/9; p = G0 + a*(.36 + .10*u)*K + f*(.262 - .022*abs(u - 2.5)**1.6*.4)*K; mata(pieza, p, f, uni(f*.55 + Y*.95), f, (.32, .50, .40)[i % 3], .072, .55)
    P = np.array([q[1] for q in F]).reshape(-1, 3)*m.escala; n_ = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); n_ /= np.maximum(1e-9, np.linalg.norm(n_, axis=1))[:, None]; tono = np.array([(255, 106, 14, 255), (255, 184, 40, 255), (255, 244, 160, 255)], np.uint8)
    return ('furia_0', P.astype(np.float32), np.repeat(n_, 3, 0).astype(np.float32), np.repeat(tono[[q[3] for q in F]], 3, 0), np.repeat([ix[q[0]] for q in F], 3), np.arange(len(P), dtype=np.uint32).reshape(-1, 3), np.array([q[2] for q in F]).reshape(-1, 2).astype(np.float32), np.repeat([[q[3], q[4]] for q in F], 3, 0).astype(np.float32))

# ------------------------------------------------------------------------------ lo que el juego no puede adivinar
def huesos(m):
    """El esqueleto de las animaciones, cuando el modelo viene del horno y nadie lo armó en esta corrida: las listas de clips lo necesitan. Se mide con los pivotes sin agrandar."""
    import rottweiler_clips as C
    if 'e' in C.E_: return
    for q in m.piezas.values(): q['pivote'] = np.asarray(q['pivote'], float)/m.escala
    C.E_.update(e=C.CL.esqueleto(m, G) if hasattr(C.CL, 'esqueleto') else C.H.esqueleto(m, G), R=G, m=m)
    for q in m.piezas.values(): q['pivote'] = q['pivote']*m.escala
def poses():
    import rottweiler_clips as C
    return [(n.replace('_loop', ''), T, f) for n, T, f, fx, fps, u in C.clips(C.E_['e'], G)]
def apoyos(tol=.05):
    """Cuánto tiene ocupada cada mano con su hacha en los gestos, porque la lleva o porque se apoya en ella: {clip: [[segundo, izquierda, derecha]...]}. Sin las hachas puestas, esa mano quedaría
    agarrando el aire, y el juego cuelga ese brazo como en Libre (personaje_vivo.gd, _soltar_brazos)."""
    suave = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1)); sal = {}; propios = {'Idle', 'Herido', 'Libre', 'Guardia', 'Guardia_libre', 'Caminar', 'Caminar_libre', 'Correr', 'Correr_libre', 'Salto', 'Aire', 'Monta', 'Monta_corre'} | (set(PELEA) - {'Aterriza', 'Cae'})
    def cuanto(p):
        def una(q, h):
            q = np.asarray(q, float); k = float(np.clip(q[0], 0, 1)); a = q[4:7]/max(1e-6, np.linalg.norm(q[4:7])); v = np.asarray(h[:3], float) - q[1:4]; return max(1 - k, k*float(suave(1.35 - np.linalg.norm(v - a*(v @ a))/.17)))
        return una(p['hacL'], p['manoD']), una(p['espL'], p['manoI'])
    for n, T, f in poses():
        if n in propios: continue
        ts = np.arange(int(round(T*30)) + 1)/30; V_ = np.array([(t, *cuanto(f(min(float(t), T)))) for t in ts])
        if V_[:, 1:].max() < .03: continue
        def ralea(a, b):
            if b - a < 2: return [a]
            k = (V_[a:b + 1, 0] - V_[a, 0])/(V_[b, 0] - V_[a, 0]); e = np.abs(V_[a:b + 1, 1:] - (V_[a, 1:] + (V_[b, 1:] - V_[a, 1:])*k[:, None])).max(1); j = int(e.argmax()); return [a] if e[j] < tol else ralea(a, a + j) + ralea(a + j, b)
        sal[n] = [[round(float(x), 3) for x in V_[j]] for j in ralea(0, len(V_) - 1) + [len(V_) - 1]]
    return sal
def plantados(): return [n for n, T, f in poses() if f(0.0)['espL'][0] > .5]                                            # las animaciones que parten con las hachas en el suelo
def hachas(esc):
    """Dónde está el filo de cada hacha respecto de su hueso: de punta a punta y en el medio. De ahí sale el fuego."""
    r = lambda v: [round(float(x)*esc, 5) for x in v]; K = G.K_HACHA; D = {}
    for l, h, (G0, a, f, n) in (('I', 'Mandoble', G._ejes_arma()), ('D', 'Hacha2', G._ejes_otra())): a, f = np.asarray(a, float), np.asarray(f, float); D[l] = dict(hueso=h, abajo=r((a*.31 + f*.20)*K), arriba=r((a*.80 + f*.20)*K), medio=r((a*.55 + f*.29)*K), mango=r(a*0))
    return D

def main():
    horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); t0 = time.time(); m = A.cargar(horno, 'rottweiler_vivo'); G.despierta(m); huesos(m); G.GV.EFECTOS = AD.EFECTOS + ('Llama',); fx = [n for n in G.efectos_de(m) if n != 'Chispas']; fxs = set(fx)          # las chispas que lleva en el lomo son de su cuerpo
    TR = roles(m); print('roles %.0f s' % (time.time() - t0), flush=True)
    for n in DE_OJO:                                                                                                    # los ojos, en mallas suyas: son lo que se elige (ojos_al_juego.py)
        for l in 'DI':
            for f in m.piezas[n + l]['caras']: b = f[3].split('|')[0]; f[3] = b + '|' + OJOS; m.mats.setdefault(f[3], m.mats[b])
    quebrado(m, TR); LE = legendario(m); mejor = horno or '/tmp/rottweiler/juego/x'
    # lo que en el juego no va: el fuego de los golpes, y en la pelea las chispas y el polvo
    def limpia(n, p):
        n = n.replace('_loop', ''); no = DEL_JUEGO + (DE_PELEA if n in PELEA else ()) + (('Bufido', 'Chi') if n in QUIETOS else ()); return lambda t: {k: v for k, v in p(t).items() if not k.startswith(no)}
    m.clips = [(n, T, limpia(n, p), f) for n, T, p, f in m.clips]
    print('fundidas', A.fundir(m, menos=fxs | set(QUEDAN))); usa = A.usados(m, fx); fuera = [n for n in m.orden if n.startswith(DEL_JUEGO) or (n in fxs and not usa[n])]; print('fuera', len(fuera), 'efectos que quedan', {n: sorted(usa[n])[:4] for n in fx if usa[n]}, '%.0f s' % (time.time() - t0), flush=True)
    con_fx = sorted({c for n in fx for c in usa[n] if n not in fuera}); orden = [n for n in m.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; print('huesos', len(orden)); guarda = {n: m.piezas[n]['caras'] for n in m.orden}
    ve = a_la_vista(m, guarda, fxs, mejor + '.ve.npy', os.path.getmtime(horno) if horno and os.path.exists(horno) else time.time()); print('a la vista: %d de %d caras (%.0f s)' % (sum(sum(v) for v in ve.values()), sum(map(len, ve.values())), time.time() - t0), flush=True)
    # las mallas: por ranura; el alfa lleva la familia mientras se aligera, para no mezclar bronce con acero
    B = {}
    def mete(s, n, f, r, t):
        p, nor, c, mt = f; col, al = color_final(m, c, mt); p = np.asarray(p, float); D = B.setdefault(s, [[] for _ in range(7)]); b = len(D[0])
        for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n]); D[4].append(r); D[6].append(t)
        for a in range(1, len(p) - 1): D[5].append((b, b + a, b + a + 1))
    for n in orden:
        if n in fxs: continue
        for k, f in enumerate(guarda[n]):
            if not ve[n][k]: continue
            r, t = TR.get(id(f), (0, 0.0)); mt = f[3].split('|')[0]
            if mt == 'PeloF': r = BRASA_PELO
            elif mt in ('IrisMedio', 'IrisLuz'): r, t = (10 if n.endswith('D') else 11), (.15 if mt == 'IrisLuz' else .62)
            mete(G.ranura_de(f[3]), n, f, r, t)
    for n, f in LE: mete(G.ranura_de(f[3]), n if n in ix else 'Cabeza', f, 0, 0.0)                                                # el casco ya se fundió con la cabeza
    print('caras a la vista por ranura', {s or 'cuerpo': len(D[5]) for s, D in B.items()}); PL = pesos(); GR = pelo_grueso(); MA = []; cu = {}; e = ejes(); ropa = {*G.RANURAS, 'casco_comun'}
    from scipy.spatial import cKDTree
    import golden_retriever_juego as GJ
    for nivel in range(3):
        for s, cuenta in CUENTA.items():
            if not cuenta[nivel] or s not in B: continue
            P, N, C, J, R, I, TO = (np.array(x) for x in B[s]); I = I.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(C*255).astype(np.uint8); al0 = c8[:, 3].copy(); c8[:, 3] = al0 - R*4                                       # la familia, metida en el alfa (de a 4 no se confunde con otro material)
            cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, R)}; pe = {ix[n]: w for n, w in {**PL[nivel], **(PESO_OJOS if s == OJOS else {})}.items() if n in ix}; hechos = []; I0 = I
            if nivel == 2 and not s.endswith(('_comun', '_legendario')):
                for n in BULTOS:
                    if n not in ix: continue
                    k = J[I[:, 0]] == ix[n]
                    if k.sum() < 24: continue
                    b_ = GJ.bulto(P, N, c8, I[k])
                    if b_: hechos += [(x, no, c, ix[n]) for x, no, c in b_]; I = I[~k]
            if nivel == 2 and s == 'casco':                                                                            # los cuernos, aparte
                k = es_cuerno(P[I].mean(1)/m.escala); I = I[~k]; fi = np.where(R[I0[:, 0]] == ROL['A'])[0]; tn = TO[I0[fi, 0]]; cf = c8[I0[fi, 0]]
                ff = np.where(R[I0[:, 0]] == FUEGO)[0]; rojo = c8[I0[ff, 0]][np.argsort(TO[I0[ff, 0]])[len(ff)*2//5]]
                for x, no, t in cuernos_lejos(m, TO): hechos.append((x, no, tuple(int(q) for q in (cf[np.abs(tn - t).argmin()] if t >= 0 else rojo)), ix['Cabeza']))
            if cuenta[nivel] < len(I): p, nr, co, jo, ind = m._aligerar(P, N, c8, J, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, {ix[n] for n in GR.get(s, ()) if n in ix} if nivel == 2 else ())
            else: p, nr, co, jo, ind = P, N, c8, J, I
            if hechos: b_ = len(p); p, nr, co, jo = np.concatenate([p, np.array([h[0] for h in hechos], np.float32).reshape(-1, 3)]), np.concatenate([nr, np.repeat(np.array([h[1] for h in hechos], np.float32), 3, 0)]), np.concatenate([co, np.repeat(np.array([h[2] for h in hechos], np.uint8), 3, 0)]), np.concatenate([jo, np.repeat([h[3] for h in hechos], 3)]); ind = np.concatenate([ind, b_ + np.arange(3*len(hechos), dtype=np.uint32).reshape(-1, 3)]).astype(np.uint32)
            if nivel == 2 and s == '': lj = [np.concatenate(q) for q in zip(*ojos_lejos(m, ix, e['ojos']))]; MA.append(('ojos_siempre_2', *lj, np.arange(len(lj[0]), dtype=np.uint32).reshape(-1, 3)))
            cerca = lambda a: cod.get(int(a), (min(cod, key=lambda q: abs(q - int(a))), 0)); al, ro = (np.array(q) for q in zip(*(cerca(a) for a in co[:, 3]))); uv = np.zeros((len(p), 2), np.float32); uv2 = np.zeros((len(p), 2), np.float32); uv2[ro == BRASA_PELO, 0] = 1
            cen, coF, vf = P[I0].mean(1), c8[I0[:, 0], :3]/255.0, R[I0[:, 0]]; cn, k0 = p[ind].mean(1), ind[:, 0]
            for r in np.unique(ro):                                                                                    # el tono de cada cara: el de la cara vieja de su familia más parecida, entre las que le quedan cerca
                if r == 0 or r == BRASA_PELO: continue
                va, nu = np.where(vf == r)[0], np.where(ro[k0] == r)[0]
                if not len(va) or not len(nu): continue
                kk = min(12, len(va)); d, j = cKDTree(cen[va]).query(cn[nu], kk); d, j = d.reshape(-1, kk), j.reshape(-1, kk); q_ = (np.abs(coF[va[j]] - (co[k0[nu], :3]/255.0)[:, None]).sum(2) + d*.6).argmin(1); t = TO[I0[va[j[np.arange(len(nu)), q_]], 0]]
                for z in range(3):
                    if r < 9: uv[ind[nu, z], 0] = r/8; uv[ind[nu, z], 1] = t
                    else: uv2[ind[nu, z], 1] = np.round(np.clip(t, 0, 1)*255) + (127 << 8) + ((r - 7) << 16)              # lo que arde en el ojo: el color que elija el jugador
            co = co.copy(); co[:, 3] = al; ob = uv2.any(); MA.append((f"{'ojos_siempre' if s == OJOS else s or 'cuerpo'}_{nivel}", p, nr, co, jo, ind, *((uv if s in ropa else None, uv2 if ob else None) if s in ropa or ob else ()))); cu.setdefault(s or 'cuerpo', []).append(len(ind))
    print(cu); print('vestido', [sum(cu[s][k] for s in ('cuerpo', OJOS, 'casco_comun', *G.RANURAS) if k < len(cu[s])) for k in range(3)], 'sin nada', [sum(cu[s][k] for s in ('cuerpo', OJOS, 'sin_armadura', 'sin_pantalones', 'sin_zapatos', 'sin_casco') if k < len(cu[s])) for k in range(3)])
    # las piezas de los gestos
    D = [[], [], [], []]; I = []
    for n in orden:
        if n not in fxs: continue
        for p, nor, c, mt in guarda[n]:
            col, al = color_final(m, c, mt); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n])
            for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
    q = (np.array(D[0], np.float32), np.array(D[1], np.float32), np.round(np.array(D[2])*255).astype(np.uint8), np.array(D[3]), np.array(I, np.uint32)); print('efectos', len(I)); MA.append(('efectos_0', *(m._aligerar(*q, 3000, {ix[n]: 1.6 for n in orden if n.startswith(('Zeta', 'Cora', 'Admira', 'Estrella'))}, 46) if len(I) > 3000 else q)))
    fu = furia_viva(m, ix); MA.append(fu); print('furia', len(fu[5]))
    alto = lambda *S: max(float(x[1][:, 1].max()) for x in MA if x[0][:-2] in S); medidas = dict(alto=round(alto('cuerpo', 'sin_casco'), 3), alto_casco=round(alto('casco', 'casco_comun', 'cuerpo'), 3)); print('medidas', medidas, 'porte para 2,2:', round(2.2/medidas['alto'], 4))
    # Godot importa a 30 cuadros por segundo: lo que va horneado a 60 (los golpes) se guarda al doble de largo y el juego lo pasa al doble de velocidad
    m.clips = [(n + '_x2', T*2, (lambda t, p=p: p(t/2)), 30) if f == 60 else (n, T, p, f) for n, T, p, f in m.clips]
    a_ = G._ejes_arma(); vec = lambda v: [round(float(x), 5) for x in v]; esc = m.escala; K = G.K_HACHA
    try: from rottweiler_sonidos import SUENA
    except ImportError: SUENA = {}
    oj = json.load(open(os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_golden_retriever', 'datos.json')))['tonos']['ojo']; suyo = [[round(float(x), 4) for x in EL.srgb(np.array(m.mats[k]['emis']))] for k in ('IrisLuz', 'IrisMedio')]; suyo = [suyo[0], suyo[1], [round(x*.45, 4) for x in suyo[1]]]
    D_ = dict(escala=esc, **medidas, hoja=dict(eje=vec(a_[1]), filo=vec(a_[2]), desde=.30*K*esc, punta=.62*K*esc), hachas=hachas(esc), ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in e['ojos'].items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*esc) for l, v in e['palma'].items()}, de_siempre='berserker', rampas=dict(berserker=rampas()),
              brasas=dict(Furia=[.62, .165, .020]), apoya=apoyos(), clavado=plantados(), con_efectos=con_fx, **({'suena': SUENA} if SUENA else {}), tonos=dict(ojo=[dict(n='Brasa', c=suyo*2, muestra=[suyo[0]]*2)] + oj),
              clips={q[0].replace('_loop', '').replace('_x2', ''): dict(t=round(q[1]/(2 if q[0].endswith('_x2') else 1), 4), x2=q[0].endswith('_x2'), bucle='_loop' in q[0]) for q in m.clips})
    os.makedirs(CARPETA, exist_ok=True); json.dump(D_, open(os.path.join(CARPETA, 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':')); print('plantados', D_['clavado'], 'con efectos', con_fx)
    suelto = ('Cola', 'Gola', 'Gorja', 'Ruedo', 'Copete', 'NucaP', 'Bolsa', 'Tenazas', 'Carbon', 'Lena', 'Tira', 'Dije', 'OrejaP', 'OrejaM', 'Lengua2', 'Chispas', 'Patilla')
    r = m.escribir_juego(os.path.join(CARPETA, 'modelo.glb'), fuera=fuera, fps=None, bajo=0, sueltas=[n for n in fx if n not in fuera], mallas=MA, ralear=A.fino(m, fxs, suelto)); print('modelo', r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0), flush=True)

if __name__ == '__main__': main(); import ojos_al_juego; ojos_al_juego.pasa('perro_rottweiler')      # sus ojos, y los otros cinco para elegir: ojos.glb y «tonos» en datos.json

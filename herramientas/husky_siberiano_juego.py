"""El Husky siberiano jugable, listo para el juego: arte3d/vivos/perro_husky_siberiano/.

    python3 herramientas/husky_siberiano_juego.py [--horno=/tmp/husky.pkl]        con --horno guarda lo animado y la próxima vez tarda segundos. Para rehacerlo, se borra ese archivo

    modelo.glb      su cuerpo, los ojos, la ropa y las armas del Ninja (su clase de siempre) y las animaciones de todos: gestos, caminar, recibir golpes...
    brujo.glb       el abrigo de aurora, la capa de estrellas y el báculo de patín, con sus propias animaciones. Mismo esqueleto: personaje_vivo.gd se lo suma cuando es de esa clase
    berserker.glb   el manto, el arnés y las dos hachas de freno, lo mismo
    datos.json      medidas, y los colores de cada clase en cada rareza («rampas»)

El camino es el del Golden (golden_retriever_juego.py, en una copia privada). Lo que es de él: tres clases con otros nombres, un arma en cada mano, y los gestos de siempre con el arma
de cada clase: de esos, en brujo.glb y berserker.glb van solo las pistas del arma («Saludo_b», «Risa_k»), y el juego se las pone a la animación de todos.
"""
import json, os, sys, time, types
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, husky_siberiano_vivo as G, husky_siberiano_ropa as RO, husky_siberiano_adornos as AD, husky_siberiano_clips as C
from husky_siberiano_copias import copia
from prismas import color8

G.ARMAS_R = ()                                                                                                          # las tres armas del Rastreador son del Golden
J = copia('golden_retriever_juego', golden_retriever_vivo=G, golden_retriever_ropa=RO, golden_retriever_adornos=AD)
EL = J.EL; CARPETA = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_husky_siberiano'); OJOS, RAREZAS, TONOS = J.OJOS, J.RAREZAS, 5; ARCHIVO = dict(ninja='modelo', brujo='brujo', berserker='berserker'); r_ = G.en_ranura

# clase -> familia: cuántos tonos trae, del más claro al más oscuro. El rol es su lugar, desde 1; el 8 es la gema
FAMILIAS = {'ninja': dict(E=5, R=4, T=3, A=5, O=4, I=5, P=3), 'brujo': dict(E=5, R=4, O=4, A=5, I=5, P=3, M=5), 'berserker': dict(E=5, R=4, A=5, O=4, I=5, M=5, Q=5)}
# ranura -> triángulos de cada malla (cerca, media, lejos)
def adornos_de(c): return {r_('armadura', c) + '_epico': (300, 150, 80), r_('casco', c) + '_epico': (300, 150, 80), r_('arma', c) + '_epico': (340, 170, 80), r_('armadura', c) + '_legendario': (3600, 1400, 380) if c != 'berserker' else (2300, 900, 260), r_('zapatos', c) + '_legendario': (300, 130, 60)}
BASE = {'': (14600, 6100, 1750), OJOS: (2000, 860, 0), 'sin_armadura': (8600, 3500, 900), 'sin_pantalones': (3000, 1250, 340), 'sin_zapatos': (2600, 1000, 220), 'sin_casco': (1900, 760, 200)}
CUENTA = {'ninja': {'armadura': (12800, 4900, 1150), 'pantalones': (4300, 1650, 400), 'zapatos': (1900, 720, 150), 'casco': (3000, 1200, 320), 'arma': (2100, 800, 240), **adornos_de('ninja')},
          'brujo': {'armadura_brujo': (9200, 3700, 900), 'pantalones_brujo': (4400, 1800, 480), 'zapatos_brujo': (1200, 460, 130), 'casco_brujo': (2500, 1000, 280), 'arma_brujo': (3000, 1150, 320), **adornos_de('brujo')},
          'berserker': {'armadura_berserker': (12400, 4800, 1150), 'pantalones_berserker': (3600, 1400, 380), 'zapatos_berserker': (3200, 1200, 260), 'casco_berserker': (3300, 1300, 330), 'arma_berserker': (3200, 1250, 340), **adornos_de('berserker')}}
QUEDAN = ('Cadera', 'Torso', 'Cuello', 'Cabeza', 'Mandoble', 'Hacha2', 'Shuriken', 'ManoD', 'ManoI', 'DedosD', 'DedosI', 'Tronco', 'Vaina', 'BufT', 'MusloD', 'MusloI', 'PieD', 'PieI', 'Frasco', 'Pecho', 'Lengua2', 'Casco')      # huesos que el juego busca por su nombre
SUELTO = ('Cola', 'Gola', 'Gorja', 'Falda', 'Faldon', 'Manta', 'Manto', 'Tira', 'Copete', 'NucaP', 'Buf', 'Punta0', 'Punta1', 'Punta2', 'AstroC', 'Nudo', 'Obi', 'Frasco', 'Cascabel', 'CoposC', 'KunaiC', 'Cuaderno', 'HuesoC', 'CuerdaC', 'Dije', 'Borla', 'CuerdaT', 'CinA', 'CinB', 'OrejaP', 'OrejaM', 'Patilla', 'Lengua2', 'Correa', 'CintaAurora')

def color_final(m, c, mt): return EL.color_final(m, c, mt)

# ------------------------------------------------------------------------------ las rarezas
def rampas():
    """{clase: {rareza: los 40 colores: ocho familias de cinco tonos}}, como quedan en el juego. La clase de siempre se busca con la llave «chaman» (personaje_vivo.gd, _con_rampas)."""
    L = {}; srgb = EL.srgb; fin = lambda T: [[round(float(x), 4) for x in np.asarray(color8([(*q, 1.0)])[0][:3], float)/255*srgb(np.array([.57]*3))] for q in T]
    for c in G.CLASES:
        for r in RAREZAS:
            RO.pal(r, c); q = []
            for f, n in FAMILIAS[c].items(): T = np.array([getattr(RO, f'{f}{i}') for i in range(n)], float); q += fin(np.stack([np.interp(np.linspace(0, n - 1, TONOS), np.arange(n), T[:, k]) for k in range(3)], 1))
            q += [[0.5, 0.5, 0.5]]*TONOS*(7 - len(FAMILIAS[c])); ge = dict(normal=(.06, .74, .86), superior=(.10, 1.0, .46), epico=(.62, .22, 1.0), legendario=(1.0, .70, .18))[r]; q += [[round(float(x), 4) for x in srgb(np.array(ge))]]*TONOS; L.setdefault('chaman' if c == 'ninja' else c, {})[r] = q
    RO.pal(); return L
def marcas():
    """Armado con la paleta de marcas: cada color dice (qué tan oscuro, de qué familia, 1), a la mitad para que el tono al azar no lo sature. Las familias que no son de esa clase quedan con su color."""
    pal = RO.pal
    def pinta(r='superior', clase='ninja'):
        pal(r, clase)
        for k, (f, n) in enumerate(FAMILIAS[clase].items()):
            for i in range(n):
                x = .5*np.array([i/(n - 1), (k + 1)/8, 1.0]); setattr(RO, f'{f}{i}', x)
                if f == 'E': setattr(RO.GR, f'E{i}', x)
    RO.pal = pinta
    try: q = G.construir(False, luz_=0)
    finally: RO.pal = pal; pal()
    return q
J.marcas = marcas
def roles(m):
    """{cara: (familia, tono)} como en el del Golden, con dos cuidados: el pelo blanco y las bandas de aurora se parecen por casualidad a una marca (si armado con marcas sale del mismo
    color, no cambia con la rareza), y la bufanda, que trae además su copia legendaria. Aparte, la gema del broche del Brujo, que es de aurora como otras cosas que no cambian."""
    q = marcas(); R = {}; mal = []; tot = {}; c0 = np.array([0, 1.710])*m.escala; k_ = 0; uno = lambda v: v/max(1e-6, float(np.linalg.norm(v))); de_mas = lambda f: G.ranura_de(f[3]).endswith(('_epico', '_legendario'))
    for n in m.orden:
        a, b = ([f for f in x.piezas[n]['caras'] if not de_mas(f)] for x in (m, q))
        if len(a) != len(b): mal.append(n); continue
        for f, g in zip(a, b):
            r = G.ranura_de(f[3]); c, o = np.asarray(g[2], float), np.asarray(f[2], float)
            if not r or r.startswith(('sin_', 'var_')): continue
            if f[3].startswith('Gema|'): R[id(f)] = (8, 0.0); continue
            if f[3] == RO.GEMA + '|armadura_brujo' and np.linalg.norm(np.asarray(f[0], float).mean(0)[:2] - c0) < .070*m.escala: R[id(f)] = (8, 0.0); k_ += 1; continue
            if c[2] < .04 or np.linalg.norm(uno(c) - uno(o)) < .030: tot['fijo'] = tot.get('fijo', 0) + 1; continue
            t, k = c[0]/c[2], c[1]/c[2]*8; ro = int(round(k))
            if abs(k - ro) > .12 or not 1 <= ro <= 7 or not -.03 <= t <= 1.03 or c[2] > .90: tot[('mezcla', n)] = tot.get(('mezcla', n), 0) + 1; continue
            R[id(f)] = (ro, float(np.clip(t, 0, 1))); tot[ro] = tot.get(ro, 0) + 1
    print('familias', tot, 'no calzan', mal, 'caras de la gema', k_); return R

# ------------------------------------------------------------------------------ qué se cuida
la = lambda w, *n: {q + l: w for q in n for l in 'DI'}
def pesos():
    """La cara y lo que hace su silueta (orejas, gorguera, la cola en hoz), y lo que se reconoce de cada clase: la bufanda, Don Tronco, la aurora, los hierros."""
    P = {k: v for k, v in EL.pesos_cara().items() if not k.startswith(('Trenza', 'Rubor', 'Mejilla'))}; cola = lambda w: {f'Cola{i}': w for i in range(9)}; aro = lambda w: {f'{n}{i}': w for n in ('Gola', 'Gorja') for i in range(8)}
    P.update({**la(1.5, 'OrejaM'), **la(1.8, 'Sueno'), **la(1.25, 'Hombrera', 'Bota'), **la(1.0, 'Patilla', 'Rubor'), **la(1.4, 'Pie')}, Afuera=1.6, Lengua2=1.2, Casco=1.4, Mascara=1.5, Bufanda=1.5, Pechera=1.3, Emblema=5.0, CuerdaT=.8, CinAM=1.2, CinBM=1.2, CintaNudo=1.1, AbrigoCanto=1.4, BufAM=1.4, BufBM=1.4, Tronco=2.0, Solapas=.70, CuerdaPecho=.75, Jaqueta=1.4, Vaina=1.4, Shuriken=1.5, FrascoS=1.6, KunaiC=1.0, CoposC=.9, Cascabel=.9,
             Mandoble=1.4, Hacha2=1.4, Frasco=1.6, Abrigo=1.6, AbrigoFalda=1.6, RuedoLuz=1.4, Capa=1.7, Astros=1.6, CuelloPiel=1.45, PuntaM=1.6, AstroC=1.4, Cuaderno=1.5, HuesoC=1.3, FrascoA=1.2, FrascoB=1.2, FrascoC=1.2, MantoM=1.15, Arnes=.95, Cinto=1.0, **{f'Tira{i}': 1.3 for i in range(10)}, **{f'Faldon{i}': 1.3 for i in range(4)}, CintaAurora=1.0)
    M = {**P, 'Arrugas': .8, **la(1.9, 'OrejaM'), **cola(1.35), 'Tronco': 1.7}
    L = {**P, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'Afuera': 0, 'Lengua1': .8, 'Lengua2': .9, 'BigotesD': 0, 'BigotesI': 0, 'Cascabel': .5, 'CoposC': .5, 'KunaiC': .5, 'CuerdaPecho': .5, 'CuerdaT': .5, 'FrascoS': .9, **la(1.9, 'OrejaM'), **la(0, 'Dije', 'Rubor'), 'Borla': .5, 'Cabeza': 1.7, 'Copete': 1.4, 'Nariz': 2.2, 'HocicoD': 1.8, 'HocicoI': 1.8, 'Tronco': 1.6, 'Capa': 1.5, 'Casco': 1.6, 'MantoM': 1.3,
         **cola(1.4), **aro(1.2), **la(.9, 'Garra'), **la(0, 'Dedos', 'Puntas', 'Pulgar', 'Comisura', 'Colmillo', 'Feliz', 'Sueno', 'Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB')}
    return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes."""
    q = lambda *n: tuple(x + l for x in n for l in 'DI'); aro = tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + ('Copete', 'NucaP') + q('Patilla'); pi = ('Cadera',) + q('Muslo', 'Canilla')
    return {'': aro + tuple(f'Cola{i}' for i in range(9)) + q('Pie', 'OrejaM'), 'sin_armadura': aro + ('Pecho', 'Torso') + q('Hombrera'), 'sin_pantalones': pi, 'sin_zapatos': q('Pie', 'Canilla', 'Garra'), 'sin_casco': aro, 'armadura': ('Solapas', 'CuerdaPecho', 'Pechera', 'HombreraI'), 'pantalones': pi + ('Cinto', 'CoposC', 'Cascabel', 'KunaiC'), 'casco': ('Casco',),
            'armadura_brujo': aro, 'pantalones_brujo': pi, 'casco_brujo': ('Casco',), 'armadura_berserker': aro + ('MantoM', 'Pecho', 'Torso', 'Arnes') + q('Hombrera'), 'pantalones_berserker': pi + ('Cinto',), 'zapatos_berserker': q('Pie', 'Canilla', 'Garra'), 'casco_berserker': aro + ('Casco',)}

def ojos_lejos(m, ix, EJES):
    """De lejos los ojos se perdían: van dibujados. El botón negro con su brillo, el aro oscuro que lo despega de la cara blanca y, abajo, su luz: celeste el izquierdo, miel el derecho."""
    T = []
    for l, (c0, n0, s0, u0, R0) in EJES.items():
        c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala; luz = (96, 200, 255, 255) if l == 'D' else (255, 168, 60, 255)
        for a_, b_, h_, k_, tono, x_, y_ in ((.76, .74, .94, 8, (58, 62, 78, 255), 0, 0), (.64, .63, 1.03, 8, (14, 13, 18, 255), 0, 0), (.34, .15, 1.09, 6, luz, 0, -.32), (.21, .21, 1.10, 6, (255, 255, 255, 255), .18, .22)):
            an = np.arange(k_)*2*np.pi/k_ + (np.pi/8 if k_ == 8 else 0); ce = c0 + n0*R0*h_ + s0*R0*x_ + u0*R0*y_; bo = ce + np.cos(an)[:, None]*s0*R0*a_ + np.sin(an)[:, None]*u0*R0*b_; ce = ce + n0*R0*.04; tr = np.array([(ce, bo[q], bo[(q + 1) % k_]) for q in range(k_)])
            if np.cross(tr[0, 1] - tr[0, 0], tr[0, 2] - tr[0, 0]) @ n0 < 0: tr = tr[:, ::-1]
            T.append((tr.reshape(-1, 3).astype(np.float32), np.repeat([n0], 3*k_, 0).astype(np.float32), np.repeat([tono], 3*k_, 0).astype(np.uint8), np.full(3*k_, ix['Cabeza'])))
    return T
def ejes():
    """Los ejes de la cara y el centro de cada palma (el modelo ya está despierto)."""
    G0, *_ = G._ejes_arma(); p = G0 - G.MUNECA*np.array([-1.0, 1, 1]); return dict(ojos={l: (c, n, np.array(s, float), u, R) for l, (c, n, s, u, R) in G.EJE_OJO.items()}, palma={'I': p, 'D': p*np.array([-1.0, 1, 1])})
def huesos(m):
    """El esqueleto de las animaciones, cuando el modelo viene del horno. Se mide con los pivotes sin agrandar."""
    if 'e' in C.E_: return
    for q in m.piezas.values(): q['pivote'] = np.asarray(q['pivote'], float)/m.escala
    C.preparar(m, G)
    for q in m.piezas.values(): q['pivote'] = q['pivote']*m.escala
def grupos_de(m):
    import husky_siberiano_brujo as BR, husky_siberiano_berserker as BE
    n = lambda L: {q[0] for q in L}; g = {'brujo': n(BR.clips()), 'berserker': n(BE.clips())}; hay = n(m.clips)
    for c, ap in (('brujo', '_b'), ('berserker', '_k')): g[c + '_arma'] = {q for q in hay if C.VARIANTES(q) and q.replace('_loop', '').endswith(ap)}
    g[''] = hay - set().union(*g.values()); return g
def plantados(L):
    """{clase: las animaciones que parten con el arma en el suelo o en su vaina}: de ahí el juego la pasa a la mano sin cruzarle el pecho."""
    sal = {c: [] for c in G.CLASES}
    for n, T, f, fx, fps, u in L:
        n = n.replace('_loop', ''); p = f(0.0); q = float(p['espL'][0]) > .5 or float(p['enfu'][0] if np.ndim(p['enfu']) else p['enfu']) > .5
        if not q: continue
        if C.VARIANTES(n): sal['brujo' if n.endswith('_b') else 'berserker'].append(n[:-2])
        else: sal['brujo' if n in B_ else 'berserker' if n in K_ else 'ninja'].append(n)
    return sal
B_, K_ = set(), set()

def main():
    horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); t0 = time.time(); m = A.cargar(horno, 'husky_siberiano_vivo'); G.despierta(m); huesos(m); G.GV.EFECTOS = AD.EFECTOS; G.GV.LUCES_ = G.LUCES_; fx = G.efectos_de(m); fxs = set(fx); L_ = C.clips(C.E_['nuevo'], G); GR_ = grupos_de(m)
    B_.update(n.replace('_loop', '') for n in GR_['brujo']); K_.update(n.replace('_loop', '') for n in GR_['berserker']); ARMAS_ = {'brujo': ('Mandoble', 'Frasco'), 'berserker': ('Mandoble', 'Hacha2', 'DijeI', 'DijeD')}
    TR = roles(m); print('roles %.0f s' % (time.time() - t0), flush=True); mejor = horno or '/tmp/husky'
    print('fundidas', A.fundir(m, menos=fxs | set(QUEDAN))); usa = A.usados(m, fx); fuera = [n for n in fx if not usa[n]]; print('efectos sin usar', fuera, '%.0f s' % (time.time() - t0), flush=True)
    orden = [n for n in m.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; guarda = {n: m.piezas[n]['caras'] for n in m.orden}
    ve = a_la_vista(m, guarda, fxs, GR_, mejor + '.ve.npy', os.path.getmtime(horno) if horno and os.path.exists(horno) else time.time()); print('a la vista: %d de %d caras (%.0f s)' % (sum(sum(v) for v in ve.values()), sum(map(len, ve.values())), time.time() - t0), flush=True)
    # las mallas: por ranura; el alfa lleva la familia mientras se aligera, para no mezclar oro con acero
    B = {}
    for n in orden:
        if n in fxs: continue
        for k, f in enumerate(guarda[n]):
            p, nor, c, mt = f; s = G.ranura_de(mt)
            if not ve[n][k] and not s.endswith(('_epico', '_legendario')): continue
            col, al = color_final(m, c, mt); r, t = TR.get(id(f), (0, 0.0)); p = np.asarray(p, float); D = B.setdefault(s, [[] for _ in range(7)]); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n]); D[4].append(r); D[6].append(t)
            for a in range(1, len(p) - 1): D[5].append((b, b + a, b + a + 1))
    print('caras a la vista por ranura', {s or 'cuerpo': len(D[5]) for s, D in B.items()}); PL = pesos(); GR = pelo_grueso(); MA = {c: [] for c in G.CLASES}; cu = {}; e = ejes(); ropa = {r_(r, c) for r in G.RANURAS for c in G.CLASES}
    from scipy.spatial import cKDTree
    for clase in G.CLASES:
        for nivel in range(3):
            for s, cuenta in {**(BASE if clase == 'ninja' else {}), **CUENTA[clase]}.items():
                if not cuenta[nivel] or s not in B: continue
                P, N, C_, J_, R, I, TO = (np.array(x) for x in B[s]); I = I.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(C_*255).astype(np.uint8); al0 = c8[:, 3].copy(); c8[:, 3] = al0 - R*4                                       # la familia, metida en el alfa (de a 4 no se confunde con otro material)
                cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, R)}; pe = {ix[n]: w for n, w in {**PL[nivel], **(J.PESO_OJOS if s == OJOS else {})}.items() if n in ix}; hechos = []; I0 = I
                if nivel == 2 and not s.endswith(('_epico', '_legendario')):
                    for n in J.BULTOS:
                        if n not in ix: continue
                        k = J_[I[:, 0]] == ix[n]
                        if k.sum() < 24: continue
                        b_ = J.bulto(P, N, c8, I[k])
                        if b_: hechos += [(x, no, c, ix[n]) for x, no, c in b_]; I = I[~k]
                if cuenta[nivel] < len(I): p, nr, co, jo, ind = m._aligerar(P, N, c8, J_, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, {ix[n] for n in GR.get(s, ()) if n in ix} if nivel == 2 else ())
                else: p, nr, co, jo, ind = P, N, c8, J_, I
                if hechos: b_ = len(p); p, nr, co, jo = np.concatenate([p, np.array([h[0] for h in hechos], np.float32).reshape(-1, 3)]), np.concatenate([nr, np.repeat(np.array([h[1] for h in hechos], np.float32), 3, 0)]), np.concatenate([co, np.repeat(np.array([h[2] for h in hechos], np.uint8), 3, 0)]), np.concatenate([jo, np.repeat([h[3] for h in hechos], 3)]); ind = np.concatenate([ind, b_ + np.arange(3*len(hechos), dtype=np.uint32).reshape(-1, 3)]).astype(np.uint32)
                if nivel == 2 and s == '': lj = [np.concatenate(q) for q in zip(*ojos_lejos(m, ix, e['ojos']))]; MA[clase].append(('ojos_siempre_2', *lj, np.arange(len(lj[0]), dtype=np.uint32).reshape(-1, 3)))
                cerca = lambda a: cod.get(int(a), (min(cod, key=lambda q: abs(q - int(a))), 0)); al, ro = (np.array(q) for q in zip(*(cerca(a) for a in co[:, 3]))); uv = np.zeros((len(p), 2), np.float32)
                if s in ropa:                                                                                              # el tono de cada cara: el de la cara vieja de su familia más parecida, entre las que le quedan cerca
                    cen, coF, vf = P[I0].mean(1), c8[I0[:, 0], :3]/255.0, R[I0[:, 0]]; cn, k0 = p[ind].mean(1), ind[:, 0]
                    for r in np.unique(ro):
                        if r == 0: continue
                        va, nu = np.where(vf == r)[0], np.where(ro[k0] == r)[0]
                        if not len(va) or not len(nu): continue
                        kk = min(12, len(va)); d, j = cKDTree(cen[va]).query(cn[nu], kk); d, j = d.reshape(-1, kk), j.reshape(-1, kk); q_ = (np.abs(coF[va[j]] - (co[k0[nu], :3]/255.0)[:, None]).sum(2) + d*.6).argmin(1); t = TO[I0[va[j[np.arange(len(nu)), q_]], 0]]
                        for z in range(3): uv[ind[nu, z], 0] = r/8; uv[ind[nu, z], 1] = t
                co = co.copy(); co[:, 3] = al; MA[clase].append((f"{'ojos_siempre' if s == OJOS else s or 'cuerpo'}_{nivel}", p, nr, co, jo, ind, *((uv,) if s in ropa else ()))); cu.setdefault(s or 'cuerpo', []).append(len(ind))
    print(cu)
    for c in G.CLASES: print('vestido de', c, [sum(cu[s][k] for s in ('cuerpo', OJOS, *(r_(r, c) for r in G.RANURAS)) if k < len(cu[s])) for k in range(3)])
    # los efectos: los de todos van en modelo.glb
    D = [[], [], [], []]; I = []
    for n in orden:
        if n not in fxs: continue
        for p, nor, c, mt in guarda[n]:
            col, al = color_final(m, c, mt); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n])
            for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
    q = (np.array(D[0], np.float32), np.array(D[1], np.float32), np.round(np.array(D[2])*255).astype(np.uint8), np.array(D[3]), np.array(I, np.uint32)); print('efectos', len(I)); MA['ninja'].append(('efectos_0', *m._aligerar(*q, 9000, {ix[n]: 1.6 for n in orden if n.startswith(('Nota', 'Zeta', 'Corazon', 'Vena', 'Admira', 'SapoG', 'Secreto', 'LoboF', 'OjoF', 'HuesoF', 'KunaiG'))}, 46)))
    # Godot importa a 30 cuadros por segundo: lo que va horneado a 60 (los golpes) se guarda al doble de largo y el juego lo pasa al doble de velocidad
    invis = {}
    for c in ('brujo', 'berserker'):                                                                                       # lo que esa clase no lleva puesto no se mueve en sus animaciones
        va = {'', OJOS} | {'sin_' + r for r in G.RANURAS} | set(CUENTA[c]); hay = {n for n in orden if n in fxs or n in QUEDAN or any(G.ranura_de(f[3]) in va for f in guarda[n])}
        for n in list(hay):
            while n: hay.add(n); n = m.piezas[n]['padre']
        for b, f_ in m.blandas.items():
            if b in ix and b in hay: hay |= set(f_(np.zeros((1, 3)) + np.asarray(m.piezas[b]['pivote'])/m.escala)[0])
        invis[c] = [n for n in orden if n not in hay]; print('sin mover en', c, len(invis[c]))
    def ajusta(q, sin=(), con=None):
        n, T, p, f = q; g = (lambda t: p(t/2)) if f == 60 else p; h = (lambda t: {k: v for k, v in g(t).items() if k in con}) if con else (lambda t: {k: v for k, v in g(t).items() if k not in sin}) if sin else g; return (n + '_x2', T*2, h, 30) if f == 60 else (n, T, h, f)
    de = lambda n: next((c for c in ('brujo', 'berserker') if n in GR_[c] or n in GR_[c + '_arma']), 'ninja'); por = {c: [ajusta(q, set(invis.get(c, ())), ARMAS_[c] if c != 'ninja' and q[0] in GR_[c + '_arma'] else None) for q in m.clips if de(q[0]) == c] for c in G.CLASES}
    a_ = G._ejes_arma(); a2 = G._ejes_otra(); vec = lambda v: [round(float(x), 5) for x in v]; esc = m.escala; hoja = lambda desde, punta, a=a_: dict(eje=vec(a[1]), filo=vec(a[2]), desde=desde*esc, punta=punta*esc)
    D_ = dict(escala=esc, hoja=hoja(.254, 1.235), hojas=dict(brujo=hoja(.715, 1.43), berserker=hoja(.508, .99)), hacha2=hoja(.508, .99, a2), ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in e['ojos'].items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*esc) for l, v in e['palma'].items()},
              rampas=rampas(), plantado=plantados(L_), solo_arma={c: sorted(q.replace('_loop', '')[:-2] for q in GR_[c + '_arma']) for c in ('brujo', 'berserker')}, clips={q[0].replace('_loop', '').replace('_x2', ''): dict(t=round(q[1]/(2 if q[0].endswith('_x2') else 1), 4), x2=q[0].endswith('_x2'), bucle='_loop' in q[0]) for c in por for q in por[c]})
    D_['clavado'] = D_['plantado']['ninja'] + [x if x in s_ else x + ap for c, s_, ap in (('brujo', B_, '_b'), ('berserker', K_, '_k')) for x in D_['plantado'][c]]; os.makedirs(CARPETA, exist_ok=True); json.dump(D_, open(os.path.join(CARPETA, 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    for c in G.CLASES: m.clips = por[c]; r = m.escribir_juego(os.path.join(CARPETA, ARCHIVO[c] + '.glb'), fuera=fuera, fps=None, bajo=0, sueltas=fx, mallas=MA[c], ralear=A.fino(m, fxs, SUELTO)); print(c, r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0), flush=True)

def a_la_vista(m, guarda, fxs, grupos, cache, fresco):
    """Qué caras se ven alguna vez: con la ropa de cada clase en lo que esa clase hace, y sin nada."""
    if os.path.exists(cache) and os.path.getmtime(cache) > fresco: return np.load(cache, allow_pickle=True).item()
    from aligerar import caras_vistas
    ve = {n: [False]*len(guarda[n]) for n in m.orden}; todos = m.clips; suyo = lambda c: {r_(r, c) for r in G.RANURAS} | {'', OJOS}
    for va, cl in [(suyo(c), grupos[''] | grupos.get(c, set())) for c in G.CLASES] + [({'', OJOS} | {'sin_' + r for r in G.RANURAS}, grupos[''])]:
        t0 = time.time(); I_ = {n: [k for k, f in enumerate(guarda[n]) if G.ranura_de(f[3]) in va] for n in m.orden}
        for n in m.orden: m.piezas[n]['caras'] = [guarda[n][k] for k in I_[n]]
        m.clips = [q for q in todos if q[0] in cl]; v = caras_vistas(m, fuera=fxs, cada=1.4, n_lados=16)
        for n in m.orden:
            for k, x in zip(I_[n], v[n]): ve[n][k] = ve[n][k] or bool(x)
        print('  a la vista', sorted(va - {'', OJOS})[:2], '%.0f s' % (time.time() - t0), flush=True)
    m.clips = todos
    for n in m.orden: m.piezas[n]['caras'] = guarda[n]
    np.save(cache, ve, allow_pickle=True); return ve

if __name__ == '__main__':
    main(); import ojos_al_juego; ojos_al_juego.pasa('perro_husky_siberiano')      # sus ojos, y los otros cinco para elegir: ojos.glb y «tonos» en datos.json

"""El Golden Retriever jugable, listo para el juego: arte3d/vivos/perro_golden_retriever/.

    python3 herramientas/golden_retriever_juego.py [--horno=/tmp/golden.pkl]        con --horno guarda lo animado y la próxima vez tarda segundos

    modelo.glb      su cuerpo, los ojos, la ropa y el bastón del Chamán (su clase de siempre) y las animaciones de todos: gestos, caminar, recibir golpes...
    guardian.glb    la ropa, la lanza y la tabla del Guardián, con sus propias animaciones. Mismo esqueleto: personaje_vivo.gd se lo suma cuando es de esa clase
    rastreador.glb  lo mismo del Rastreador, con sus tres armas: escopeta, pistolas y rifle
    datos.json      medidas, y los colores de cada clase en cada rareza («rampas»)

Las mismas mallas y los mismos nombres que el Maine Coon (ver maine_coon_juego.py), para que juego3d/jugador/personaje_vivo.gd lo vista igual. Lo suyo son los colores de las
rarezas: cada cara de la ropa sabe de qué familia es (acero, oro, tela, ribete, hojas, azul, pañuelo o gema) y qué tan oscura es dentro de ella, y personaje.gdshader la cambia por
el mismo tono de la otra rareza. Eso se averigua armando el modelo otra vez con una paleta que en vez de colores trae marcas.
"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, golden_retriever_vivo as G, golden_retriever_ropa as RO, golden_retriever_adornos as AD
import maine_coon_juego as EL
from maine_coon_juego import LUZ, color_final as _color
from aligerar import caras_vistas
from prismas import color8

MC, GV = G.MC, G.GV; CARPETA = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_golden_retriever'); OJOS = 'var_ojos_0'
FAMILIAS = dict(A=5, O=4, E=5, T=3, H=5, B=5, P=3)               # y cuántos tonos trae cada una, del más claro al más oscuro. El rol es su lugar, desde 1; el 8 es la gema
ROL = {**{f: i + 1 for i, f in enumerate(FAMILIAS)}, 'G': 8}; TONOS = 5; RAREZAS = ('normal', 'superior', 'epico', 'legendario')
# ranura -> triángulos de cada malla (cerca, media, lejos): vestido suma lo mismo que los demás
BASE = {'': (15000, 6200, 1750), OJOS: (1900, 820, 0), 'sin_armadura': (7200, 3000, 820), 'sin_pantalones': (3300, 1350, 340), 'sin_zapatos': (1900, 720, 90), 'sin_casco': (1200, 480, 150)}
def adornos_de(c): r = lambda q: G.en_ranura(q, c); return {r('armadura') + '_epico': (300, 150, 80), r('casco') + '_epico': (180, 90, 48), r('armadura') + '_legendario': (2700, 1050, 340), r('casco') + '_legendario': (760, 340, 150), r('zapatos') + '_legendario': (300, 130, 60)}
CUENTA = {'chaman': {'armadura': (8200, 3400, 900), 'pantalones': (4300, 1700, 420), 'zapatos': (1200, 460, 110), 'casco': (2700, 1100, 280), 'arma': (2300, 900, 300), 'arma_epico': (280, 140, 70), **adornos_de('chaman')},
          'guardian': {'armadura_guardian': (9200, 3700, 950), 'pantalones_guardian': (4300, 1700, 430), 'zapatos_guardian': (2000, 760, 110), 'casco_guardian': (2600, 1050, 290), 'arma_guardian': (3500, 1350, 400), 'arma_guardian_epico': (340, 170, 80), **adornos_de('guardian')},
          'rastreador': {'armadura_rastreador': (7600, 3100, 820), 'pantalones_rastreador': (3500, 1400, 380), 'zapatos_rastreador': (1100, 420, 100), 'casco_rastreador': (1500, 620, 200), 'arma_rastreador': (1700, 640, 200), 'arma_rastreador_pistolas': (2000, 760, 200), 'arma_rastreador_rifle': (2300, 860, 230),
                         **{f'arma_rastreador{k}_epico': (144, 80, 48) for k in G.ARMAS_R}, **adornos_de('rastreador')}}
PESO_OJOS = {n + l: w for n, w in (('Pupila', 7.0), ('PupilaG', 4.5), ('Ojo', 3.2), ('Parpado', 2.0), ('ParpadoB', 1.4), ('Feliz', 1.5), ('Sueno', 1.5)) for l in 'DI'}      # los brillos son diminutos: con el peso de lo demás quedaban de tres puntas
QUEDAN = ('Cadera', 'Torso', 'Cuello', 'Cabeza', 'Mandoble', 'ManoD', 'ManoI', 'Escudo', 'Escopeta', 'PistolaD', 'PistolaI', 'Bolsa', 'Pato', 'MusloD', 'MusloI')      # huesos que el juego busca por su nombre

def de_clase(r):
    """De qué clase es una ranura: '' = de todas."""
    if r in ('', OJOS) or r.startswith('sin_'): return ''
    return next((c for c in ('guardian', 'rastreador') if '_' + c in r), 'chaman')
def color_final(m, c, mt): return _color(m, c, mt)

# ------------------------------------------------------------------------------ las rarezas
def rampas():
    """{clase: {rareza: los 40 colores: ocho familias de cinco tonos}}, como quedan en el juego."""
    L = {}
    for c in G.CLASES:
        for r in RAREZAS:
            RO.pal(r, c); q = []
            for f, n in FAMILIAS.items():
                T = np.array([getattr(RO, f'{f}{i}') for i in range(n)], float); q += [[round(float(x), 4) for x in np.asarray(color8([(*T_, 1.0)])[0][:3], float)/255*EL.srgb(np.array([.57]*3))] for T_ in np.stack([np.interp(np.linspace(0, n - 1, TONOS), np.arange(n), T[:, k]) for k in range(3)], 1)]
            ge = dict(Gema=(.10, .92, .30), GemaE=(.62, .22, 1.0), Sol=(1.0, .70, .18))[RO.GEMA]; q += [[round(float(x), 4) for x in EL.srgb(np.array(ge))]]*TONOS; L.setdefault(c, {})[r] = q
    RO.pal(); return L
def marcas():
    """El modelo armado con la paleta de marcas: cada color dice (qué tan oscuro, de qué familia, 1), a la mitad para que el tono al azar no lo sature."""
    pal = RO.pal
    def pinta(r='superior', clase='chaman'):
        pal(r, clase)
        for f, n in FAMILIAS.items():
            for i in range(n): setattr(RO, f'{f}{i}', .5*np.array([i/(n - 1), ROL[f]/8, 1.0]))
    RO.pal = pinta
    try: q = G.construir(False, luz_=0)
    finally: RO.pal = pal; pal()
    return q
def roles(m):
    """{cara: (familia, tono 0..1)} de todo lo que se equipa. m: el modelo recién cargado, antes de juntar piezas."""
    q = marcas(); R = {}; mal = 0; tot = {}
    for n in m.orden:
        a, b = m.piezas[n]['caras'], q.piezas[n]['caras']
        if len(a) != len(b): mal += 1; continue
        for f, g in zip(a, b):
            r = G.ranura_de(f[3])
            if not r or r.startswith(('sin_', 'var_')) or r.endswith(('_epico', '_legendario')): continue
            if f[3].startswith('Gema|'): R[id(f)] = (8, 0.0); continue
            c = np.asarray(g[2], float); ar = np.linalg.norm(np.cross(np.asarray(f[0][1]) - f[0][0], np.asarray(f[0][-1]) - f[0][0]))
            if np.allclose(c, f[2], atol=.002) or c[2] < .04: tot['fijo'] = tot.get('fijo', 0) + ar; continue
            t, k = c[0]/c[2], c[1]/c[2]*8; ro = int(round(k))
            if abs(k - ro) > .12 or not 1 <= ro <= 7 or not -.03 <= t <= 1.03 or not .04 <= c[2] <= .90: tot['mezcla'] = tot.get('mezcla', 0) + ar; continue
            R[id(f)] = (ro, float(np.clip(t, 0, 1))); tot[ro] = tot.get(ro, 0) + ar
    s = sum(tot.values()); print('familias', {k: f'{100*v/s:.1f}%' for k, v in sorted(tot.items(), key=str)}, 'piezas que no calzan:', mal); return R

# ------------------------------------------------------------------------------ qué se cuida
def pesos():
    """Lo que hay que cuidar más al aligerar: la cara y lo que hace su silueta (orejas, cola, gorguera), y lo que se reconoce de cada clase."""
    la = lambda w, *n: {q + l: w for q in n for l in 'DI'}
    P = {k: v for k, v in EL.pesos_cara().items() if not k.startswith(('Trenza', 'Rubor'))}
    P.update({**la(1.45, 'OrejaM'), **la(1.8, 'Sueno'), **la(1.25, 'Hombrera', 'Dije', 'Manga'), **la(1.0, 'Patilla', 'Rubor')}, Lengua2=1.1, Casco=1.35, Colgante=1.5, Capa=1.6, Toalla=2.2, Tunica=1.8, Falda=1.8, Chaleco=1.6, Panuelo=2.4, Bandolera=1.5, Mochila=1.5, Pato=1.8, Cuerno=1.5, Bolsa=1.5, Calabaza=1.5, Mandoble=1.4, Escudo=1.5, Escopeta=1.5,
             PistolaD=1.4, PistolaI=1.4, Cinto=1.2, PlumaS=1.6, Ola=1.2, FaldonM=1.4, **{f'Pluma{i}': .95 for i in range(1, 9)}, **{f'Faldon{i}': 1.2 for i in range(6)})
    M = {**P, 'Arrugas': .8, 'Toalla': 1.8, 'Panuelo': 1.9, **la(1.8, 'OrejaM'), **{f'Cola{i}': 1.3 for i in range(9)}, **{f'Pluma{i}': 1.35 for i in range(1, 9)}}
    L = {**P, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'Lengua1': .8, 'Lengua2': .9, 'BigotesD': 0, 'BigotesI': 0, 'Cordones': 0, 'Colgante': .6, 'Bolsa': .8, 'Calabaza': .8, 'Cuerno': 0, **la(1.8, 'OrejaM'), **la(0, 'Dije', 'Rubor'), 'Cabeza': 1.6, 'Copete': 1.4, 'Nariz': 2.2, 'HocicoD': 1.8, 'HocicoI': 1.8, 'Toalla': 1.5, 'Panuelo': 1.6,
         **{f'Cola{i}': 1.35 for i in range(9)}, **{f'Pluma{i}': 1.5 for i in range(1, 9)}, **{f'{n}{i}': 1.2 for n in ('Gola', 'Gorja', 'Hojas') for i in range(8)}, **la(0, 'Dedos', 'Puntas', 'Pulgar', 'Garra', 'Comisura', 'Colmillo', 'Feliz', 'Sueno', 'Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB')}
    return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes."""
    la = lambda *n: tuple(q + l for q in n for l in 'DI'); aro = tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + ('Copete', 'Remolino', 'NucaP') + la('Patilla'); pi = ('Cadera',) + la('Muslo', 'Canilla')
    D = {'': aro + tuple(f'Cola{i}' for i in range(9)) + tuple(f'Pluma{i}' for i in range(1, 9)) + la('Pie', 'OrejaM'), 'sin_armadura': aro + ('Pecho', 'Torso') + la('Hombrera'), 'sin_pantalones': pi, 'sin_zapatos': la('Pie', 'Canilla'), 'sin_casco': aro, 'armadura': aro + tuple(f'Hojas{i}' for i in range(8)) + ('Hojas',), 'pantalones': pi + ('Cinto', 'Faldones')}
    for c in ('guardian', 'rastreador'): D.update({f'armadura_{c}': aro, f'pantalones_{c}': pi + tuple(f'Faldon{i}' for i in range(6)) + ('Cinto',), f'casco_{c}': ('Ola',)})
    return D
BULTOS = tuple(n + l for n in ('Brazo', 'Antebrazo', 'Mano', 'Canilla', 'Pie') for l in 'DI')
def bulto(P, N, C, t):
    """Para verlo de lejos: una pieza hecha de cien mechones, en un solo bulto de unas veinte caras que la envuelve, cada una del color de lo que tiene debajo. Al aligerarlos,
    los brazos y las patas se deshacían. t: sus triángulos."""
    from scipy.spatial import ConvexHull
    D_ = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0) and abs(x) + abs(y) + abs(z) != 2], float); D_ /= np.linalg.norm(D_, axis=1)[:, None]; V_ = P[t].reshape(-1, 3).astype(float); ej = np.linalg.svd(V_ - V_.mean(0), full_matrices=False)[2]; Q = V_[np.unique((V_ @ (D_ @ ej).T).argmax(0))]
    if len(Q) < 5 or np.ptp(V_, axis=0).max() < .05: return None
    h = ConvexHull(Q, qhull_options='QJ'); ce = P[t].mean(1); ar = np.linalg.norm(np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]), axis=1) + 1e-9; nf = N[t[:, 0]]; cf = C[t[:, 0]].astype(float); T = []; medio = Q.mean(0)
    for f in h.simplices:
        x = Q[f]; no = np.cross(x[1] - x[0], x[2] - x[0]); L = np.linalg.norm(no)
        if L < 1e-9: continue
        no /= L
        if no @ (x.mean(0) - medio) < 0: x, no = x[::-1], -no
        w = ar*np.maximum(0, nf @ no)**2/(.0004 + ((ce - x.mean(0))**2).sum(1)); w = w if w.sum() > 1e-9 else ar; al = np.array([w[cf[:, 3] == a].sum() for a in np.unique(cf[:, 3])]); a = np.unique(cf[:, 3])[al.argmax()]; k = cf[:, 3] == a; T.append((x, no, (*np.round((cf[k, :3]*w[k, None]).sum(0)/w[k].sum()), a)))
    return T

def ejes():
    """Los ejes de la cara y el centro de cada palma (el modelo ya está despierto)."""
    G0, *_ = G._ejes_arma(); p = G0 - G.MUNECA*np.array([-1.0, 1, 1]); return dict(ojos={l: (c, n, np.array(s, float), u, R) for l, (c, n, s, u, R) in MC.EJE_OJO.items()}, palma={'I': p, 'D': p*np.array([-1.0, 1, 1])})

def a_la_vista(m, guarda, fxs, grupos, cache, fresco):
    """Qué caras se ven alguna vez: con la ropa de cada clase en lo que esa clase hace, y sin nada. grupos: {clase: nombres de sus animaciones, '': las de todos}."""
    if os.path.exists(cache) and os.path.getmtime(cache) > fresco: return np.load(cache, allow_pickle=True).item()
    ve = {n: [False]*len(guarda[n]) for n in m.orden}; todos = m.clips; suyo = lambda c, k='': {G.en_ranura(r, c) + (k if r == 'arma' else '') for r in G.RANURAS} | {'', OJOS}
    for va, cl in [(suyo(c, k), grupos[''] | grupos.get(c, set())) for c in G.CLASES for k in (G.ARMAS_R if c == 'rastreador' else ('',))] + [({'', OJOS} | {'sin_' + r for r in G.RANURAS}, grupos[''])]:
        t0 = time.time(); I_ = {n: [k for k, f in enumerate(guarda[n]) if G.ranura_de(f[3]) in va] for n in m.orden}
        for n in m.orden: m.piezas[n]['caras'] = [guarda[n][k] for k in I_[n]]
        m.clips = [q for q in todos if q[0] in cl]; v = caras_vistas(m, fuera=fxs, cada=1.4, n_lados=16)
        for n in m.orden:
            for k, x in zip(I_[n], v[n]): ve[n][k] = ve[n][k] or bool(x)
        print('  a la vista', sorted(va - {'', OJOS})[:2], '%.0f s' % (time.time() - t0), flush=True)
    m.clips = todos
    for n in m.orden: m.piezas[n]['caras'] = guarda[n]
    np.save(cache, ve, allow_pickle=True); return ve

def ojos_lejos(m, ix, EJES):
    """De lejos los ojos se perdían: van dibujados. El botón negro con su brillo, sobre un aro que lo despega del pelo."""
    T = []
    for l, (c0, n0, s0, u0, R0) in EJES.items():
        c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala; sg = 1 if l == 'D' else -1
        for a_, b_, h_, k_, tono, x_, y_ in ((.74, .72, .94, 8, (112, 62, 34, 255), 0, 0), (.63, .62, 1.03, 8, (14, 9, 8, 255), 0, 0), (.21, .21, 1.10, 6, (255, 255, 255, 255), .18, .22)):
            an = np.arange(k_)*2*np.pi/k_ + (np.pi/8 if k_ == 8 else 0); ce = c0 + n0*R0*h_ + s0*R0*x_ + u0*R0*y_; bo = ce + np.cos(an)[:, None]*s0*R0*a_ + np.sin(an)[:, None]*u0*R0*b_; ce = ce + n0*R0*.04; tr = np.array([(ce, bo[q], bo[(q + 1) % k_]) for q in range(k_)])
            if np.cross(tr[0, 1] - tr[0, 0], tr[0, 2] - tr[0, 0]) @ n0 < 0: tr = tr[:, ::-1]
            T.append((tr.reshape(-1, 3).astype(np.float32), np.repeat([n0], 3*k_, 0).astype(np.float32), np.repeat([tono], 3*k_, 0).astype(np.uint8), np.full(3*k_, ix['Cabeza'])))
    return T

def apoyos(tol=.05):
    """Cuánto lleva cada mano apoyada en lo que está plantado en el suelo (el bastón, la lanza o el rifle, y la tabla), en los gestos: {clip: [[segundo, izquierda, derecha]...]}. Sin eso, esa mano
    quedaría en el aire, y el juego cuelga ese brazo como en Libre (personaje_vivo.gd, _soltar_brazos)."""
    import golden_retriever_clips as C
    suave = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1)); sal = {}
    def cuanto(p):
        q, z = np.asarray(p['espL'], float), np.asarray(p['pta'], float)
        def en_vara(h):
            if q[0] < .02: return 0.0
            a = q[4:7]/max(1e-6, np.linalg.norm(q[4:7])); v = np.asarray(h[:3], float) - q[1:4]; return float(np.clip(q[0], 0, 1)*suave(1.35 - np.linalg.norm(v - a*(v @ a))/.17))
        def en_tabla(h):
            if z[0] < .02: return 0.0
            N = z[4:7]/max(1e-6, np.linalg.norm(z[4:7])); v = np.asarray(h[:3], float) - z[1:4]; return float(np.clip(z[0], 0, 1)*suave(1.35 - abs(v @ N)/.14)*(np.linalg.norm(v - N*(v @ N)) < .80))
        return max(en_vara(p['manoD']), en_tabla(p['manoD'])), en_vara(p['manoI'])
    propios = {'Idle', 'Herido'}
    for n, T, f, fx, fps, u in C.clips(C.E_['e'], G):
        n = n.replace('_loop', '')
        if n in propios or n.endswith(('_g', '_r', '_p')): continue
        ts = np.arange(int(round(T*30)) + 1)/30; V_ = np.array([(t, *cuanto(f(min(float(t), T)))) for t in ts])
        if V_[:, 1:].max() < .03: continue
        def ralea(a, b):
            if b - a < 2: return [a]
            k = (V_[a:b + 1, 0] - V_[a, 0])/(V_[b, 0] - V_[a, 0]); e = np.abs(V_[a:b + 1, 1:] - (V_[a, 1:] + (V_[b, 1:] - V_[a, 1:])*k[:, None])).max(1); j = int(e.argmax()); return [a] if e[j] < tol else ralea(a, a + j) + ralea(a + j, b)
        sal[n] = [[round(float(x), 3) for x in V_[j]] for j in ralea(0, len(V_) - 1) + [len(V_) - 1]]
    return sal

def bocas(esc):
    """La boca de cada cañón: su hueso, y dónde está respecto de él."""
    a = np.asarray(G._ejes_arma()[1], float); r = lambda v: [round(float(x)*esc, 5) for x in v]; P = {'': ['Escopeta', r(a)], 'rifle': ['Escopeta', r(a*1.22)]}
    for l in 'DI': u, up = G.ejes_pistola(l); P[l] = ['Pistola' + l, r(np.asarray(u)*.34 + np.asarray(up)*.05)]
    return P
def plantados():
    """Las animaciones que parten con el arma larga clavada en el suelo, y las que parten con las pistolas en su funda: de ahí el juego pasa el arma a la mano sin cruzarle el pecho."""
    import golden_retriever_clips as C
    q = [(n.replace('_loop', ''), f(0.0)) for n, T, f, fx, fps, u in C.clips(C.E_['e'], G)]; return dict(clavado=[n for n, p in q if p['espL'][0] > .5], enfundado=[n for n, p in q if min(p['pis']) > .5])

def huesos(m):
    """El esqueleto de las animaciones, cuando el modelo viene del horno y nadie lo armó en esta corrida: las listas de clips lo necesitan. Se mide con los pivotes sin agrandar."""
    import golden_retriever_clips as C
    if 'e' in C.E_: return
    for q in m.piezas.values(): q['pivote'] = np.asarray(q['pivote'], float)/m.escala
    C.E_.update(e=C.CL.esqueleto(m, G), R=G, m=m)
    for q in m.piezas.values(): q['pivote'] = q['pivote']*m.escala

def grupos_de(m):
    import golden_retriever_guardian as GU, golden_retriever_rastreador as RA
    n = lambda L: {q[0] for q in L}; g = {'guardian': n(GU.clips()), 'rastreador': n(RA.clips())}; g[''] = n(m.clips) - g['guardian'] - g['rastreador']; return g

def main():
    horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); t0 = time.time(); m = A.cargar(horno, 'golden_retriever_vivo'); G.despierta(m); huesos(m); GV.EFECTOS = AD.EFECTOS; GV.LUCES_ = G.LUCES_; fx = G.efectos_de(m); fxs = set(fx); GR_ = grupos_de(m)
    TR = roles(m); print('roles %.0f s' % (time.time() - t0), flush=True); mejor = horno or '/tmp/golden'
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
    print('caras a la vista por ranura', {s or 'cuerpo': len(D[5]) for s, D in B.items()}); PL = pesos(); GR = pelo_grueso(); MA = {c: [] for c in G.CLASES}; cu = {}; e = ejes(); ropa = {G.en_ranura(r, c) for r in G.RANURAS for c in G.CLASES} | {'arma_rastreador' + k for k in G.ARMAS_R}
    from scipy.spatial import cKDTree
    for clase, cuentas in (('chaman', {**BASE, **CUENTA['chaman']}), ('guardian', CUENTA['guardian']), ('rastreador', CUENTA['rastreador'])):
        for nivel in range(3):
            for s, cuenta in cuentas.items():
                if not cuenta[nivel] or s not in B: continue
                P, N, C, J, R, I, TO = (np.array(x) for x in B[s]); I = I.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(C*255).astype(np.uint8); al0 = c8[:, 3].copy(); c8[:, 3] = al0 - R*4                                       # la familia, metida en el alfa (de a 4 no se confunde con otro material)
                cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, R)}; pe = {ix[n]: w for n, w in {**PL[nivel], **(PESO_OJOS if s == OJOS else {})}.items() if n in ix}; hechos = []; I0 = I
                if nivel == 2 and not s.endswith(('_epico', '_legendario')):
                    for n in BULTOS:
                        if n not in ix: continue
                        k = J[I[:, 0]] == ix[n]
                        if k.sum() < 24: continue
                        b_ = bulto(P, N, c8, I[k])
                        if b_: hechos += [(x, no, c, ix[n]) for x, no, c in b_]; I = I[~k]
                if cuenta[nivel] < len(I): p, nr, co, jo, ind = m._aligerar(P, N, c8, J, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, {ix[n] for n in GR.get(s, ()) if n in ix} if nivel == 2 else ())
                else: p, nr, co, jo, ind = P, N, c8, J, I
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
    for c in G.CLASES: print('vestido de', c, [sum(cu[s][k] for s in ('cuerpo', OJOS, *(G.en_ranura(r, c) for r in G.RANURAS)) if k < len(cu[s])) for k in range(3)])
    # los efectos
    D = [[], [], [], []]; I = []
    for n in orden:
        if n not in fxs: continue
        for p, nor, c, mt in guarda[n]:
            col, al = color_final(m, c, mt); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n])
            for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
    q = (np.array(D[0], np.float32), np.array(D[1], np.float32), np.round(np.array(D[2])*255).astype(np.uint8), np.array(D[3]), np.array(I, np.uint32)); print('efectos', len(I)); MA['chaman'].append(('efectos_0', *m._aligerar(*q, 6500, {ix[n]: 1.6 for n in orden if n.startswith(('Nota', 'Zeta', 'Corazon', 'Vena', 'Admira', 'PatoG', 'BotonG', 'LlaveG', 'Mariposa', 'Mala'))}, 46)))
    # Godot importa a 30 cuadros por segundo: lo que va horneado a 60 (los golpes) se guarda al doble de largo y el juego lo pasa al doble de velocidad
    invis = {}
    for c in ('guardian', 'rastreador'):                                                                                   # lo que esa clase no lleva puesto no se mueve en sus animaciones
        va = {'', OJOS} | {'sin_' + r for r in G.RANURAS} | set(CUENTA[c]); hay = {n for n in orden if n in fxs or n in QUEDAN or any(G.ranura_de(f[3]) in va for f in guarda[n])}
        for n in list(hay):
            while n: hay.add(n); n = m.piezas[n]['padre']
        for b, f_ in m.blandas.items():
            if b in ix and b in hay: hay |= set(f_(np.zeros((1, 3)) + np.asarray(m.piezas[b]['pivote'])/m.escala)[0])
        invis[c] = [n for n in orden if n not in hay]; print('sin mover en', c, len(invis[c]))
    def ajusta(q, sin=()):
        n, T, p, f = q; g = (lambda t: p(t/2)) if f == 60 else p; h = (lambda t: {k: v for k, v in g(t).items() if k not in sin}) if sin else g; return (n + '_x2', T*2, h, 30) if f == 60 else (n, T, h, f)
    todos = [(q, next((c for c in ('guardian', 'rastreador') if q[0] in GR_[c]), 'chaman')) for q in m.clips]; por = {c: [ajusta(q, set(invis.get(c, ()))) for q, k in todos if k == c] for c in G.CLASES}
    a_ = G._ejes_arma(); vec = lambda v: [round(float(x), 5) for x in v]; esc = m.escala; g_, S_, U_, N_, c_ = G._ejes_escudo()
    D_ = dict(escala=esc, hoja=dict(eje=vec(a_[1]), filo=vec(a_[2]), desde=.52*esc, punta=1.10*esc), hojas=dict(guardian=dict(eje=vec(a_[1]), filo=vec(a_[2]), desde=.80*esc, punta=1.42*esc), rastreador=dict(eje=vec(a_[1]), filo=vec(a_[2]), desde=-.45*esc, punta=1.05*esc)), escudo=dict(centro=vec((c_ - g_)*esc), lado=vec(S_), arriba=vec(U_), cara=vec(N_)),
              ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in e['ojos'].items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*esc) for l, v in e['palma'].items()}, rampas=rampas(), apoya=apoyos(), bocas=bocas(esc), **plantados(),
              clips={q[0].replace('_loop', '').replace('_x2', ''): dict(t=round(q[1]/(2 if q[0].endswith('_x2') else 1), 4), x2=q[0].endswith('_x2'), bucle='_loop' in q[0]) for c in por for q in por[c]})
    os.makedirs(CARPETA, exist_ok=True); json.dump(D_, open(os.path.join(CARPETA, 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    suelto = ('Cola', 'Pluma', 'Manta', 'Gola', 'Gorja', 'Hojas', 'Falda', 'Faldon', 'Copete', 'Bolsa', 'Calabaza', 'Cordones', 'Colgante', 'Dije', 'MangaP', 'PanueloP', 'PanueloN', 'Pato', 'Cuerno', 'Ola', 'OrejaP', 'OrejaM', 'Lengua2', 'Remolino')
    for c, ar in (('chaman', 'modelo'), ('guardian', 'guardian'), ('rastreador', 'rastreador')):
        m.clips = por[c]; r = m.escribir_juego(os.path.join(CARPETA, ar + '.glb'), fuera=fuera, fps=None, bajo=0, sueltas=fx, mallas=MA[c], ralear=A.fino(m, fxs, suelto)); print(ar, r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0), flush=True)

if __name__ == '__main__': main(); import ojos_al_juego; ojos_al_juego.pasa('perro_golden_retriever')      # sus ojos, y los otros cinco para elegir: ojos.glb y «tonos» en datos.json

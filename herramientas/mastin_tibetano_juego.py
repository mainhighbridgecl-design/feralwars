"""El Mastín tibetano jugable, listo para el juego: arte3d/vivos/perro_mastin_tibetano/modelo.glb y datos.json.

    python3 herramientas/mastin_tibetano_juego.py [--horno=/tmp/mastin.pkl]        con --horno guarda lo animado y la próxima vez tarda segundos

Las mismas mallas y los mismos nombres que el Maine Coon (ver maine_coon_juego.py), para que juego3d/jugador/personaje_vivo.gd lo vista igual. Lo suyo:
    el arma son dos cosas, la maza (el hueso se llama Mandoble, como el arma de los demás) y la puerta (Puerta, con su Farol y su Argolla)
    no trae «furia»: lo que le pasa a él es que se le junta nieve, y eso lo hace personaje.gdshader (nevado)
    la nieve de los cerros del hombro y de la cumbre sigue blanca en todas las rarezas; la frazada cambia de tela y los tablones de la puerta, no
"""
import colorsys, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, mastin_tibetano_vivo as G, mastin_tibetano_ojos as OJ
import maine_coon_juego as EL
from maine_coon_juego import ROL, LUZ, color_final as _color
from aligerar import caras_vistas

MC = G.MC; SAL = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_mastin_tibetano', 'modelo.glb')
# ranura -> triángulos de cada malla (cerca, media, lejos): vestido suma lo mismo que el Maine Coon; con tanto pelo, acá la mitad se va en la melena, que cambia con la armadura
OJOS = ('var_ojos_0',)                                                       # los que trae puestos (Globo) van en su malla, ojos_siempre; los otros cinco los suma ojos_al_juego.py
CUENTA = {'': (13500, 5600, 1700), **{o: (1700, 760, 0) for o in OJOS}, 'armadura': (10600, 4400, 1050), 'pantalones': (3500, 1350, 340), 'zapatos': (1650, 620, 60), 'casco': (1900, 780, 240), 'arma': (3500, 1300, 340),
          'sin_armadura': (12600, 5300, 1500), 'sin_pantalones': (3000, 1250, 340), 'sin_zapatos': (2900, 1050, 90), 'sin_casco': (1900, 780, 220),
          'armadura_epico': (288, 144, 72), 'casco_epico': (288, 144, 60), 'arma_epico': (360, 170, 80), 'armadura_legendario': (2700, 1050, 340), 'casco_legendario': (780, 360, 150), 'zapatos_legendario': (300, 130, 60)}
PESO_OJOS = {n + l: w for n, w in (('Pupila', 7.0), ('PupilaG', 4.5), ('Ojo', 3.2), ('Parpado', 2.0), ('ParpadoB', 1.4), ('Feliz', 1.5), ('Sueno', 1.5)) for l in 'DI'}      # los brillos son diminutos: con el peso de lo demás quedaban de tres puntas
SUYO = ('Bandera', 'Bolsa', 'HuesoB', 'Llave', 'Farol')                                                                 # no se repinta con la rareza

def color_final(m, c, mt):
    """El mismo cálculo que en el Maine Coon, con los marrones más encendidos: la luz del juego, celeste en la sombra, le volvía el chocolate violeta y el fuego rosado."""
    col, al = _color(m, c, mt); h, sa, v = colorsys.rgb_to_hsv(*col); g = h*360
    if not mt.startswith('Pelo') or not 8 < g < 48 or sa < .20: return col, al
    k = min(1.0, max(0.0, (v - .28)/.42)); return np.array(colorsys.hsv_to_rgb((g + (31 - g)*(.20 + .16*k))/360, min(.90, sa*(1.20 - .14*k)), min(.98, v*(1.08 + .03*k)))), al

def rol(n, mt, col):
    """De qué está hecha cada cara de lo que se equipa, para pintarla con los colores de cada rareza (0 = queda como es)."""
    b, s = (mt.split('|') + [''])[:2]; h, sa, v = colorsys.rgb_to_hsv(*col); h *= 360
    if not s or s.startswith('sin_') or s.endswith(('_epico', '_legendario')) or n.startswith(SUYO): return 0
    if b == 'Metal':
        if v > .70 and sa < .12 and n != 'Mandoble': return 0                                                          # la nieve de los cerros
        if 185 < h < 260 or sa < .12: return ROL['hoja'] if n == 'Mandoble' else ROL['acero']
        return ROL['oro'] if 22 <= h <= 62 and v > .30 else 0
    return ROL['tela'] if b == 'Pelo' and (h < 13 or h > 338) and sa > .55 and v > .16 else 0

def pesos():
    """Lo que hay que cuidar más al aligerar: la cara, la frazada con su dibujo, la puerta y el penacho de la cola."""
    P = {k: v for k, v in EL.pesos_cara().items() if not k.startswith(('Trenza', 'Bigotes', 'Rubor', 'Mejilla'))}
    P.update({f'Aro{i}': 1.05 for i in range(10)}, Lengua2=1.1, Manta=2.9, Bandera=2.2, Puerta=1.35, Farol=1.7, Argolla=1.5, Mandoble=1.25, Llave=1.6, Bolsa=1.5, HuesoB=1.4, OrejaPD=1.35, OrejaPI=1.35, OrejaMD=1.35, OrejaMI=1.35, SuenoD=1.8, SuenoI=1.8, HombreraD=1.25, HombreraI=1.2, Casco=1.25, **{f'Pluma{i}': .95 for i in range(1, 9)})
    M = {**P, 'Manta': 2.0, 'Arrugas': .8, 'Bandera': 1.6, **{f'Cola{i}': 1.25 for i in range(9)}, **{f'Pluma{i}': 1.35 for i in range(1, 9)}, **{f'Nuca{a}{i}': 1.25 for a in 'AB' for i in range(5)}}
    L = {**P, 'Manta': 1.5, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'Lengua1': .7, 'Lengua2': .7, 'HuesoB': 0, 'Argolla': .6, 'Llave': .6, 'Bolsa': .6, 'Bandera': 1.5, 'OrejaPD': 1.7, 'OrejaPI': 1.7, 'OrejaD': 1.7, 'OrejaI': 1.7, **{f'Cola{i}': 1.3 for i in range(9)}, **{f'Pluma{i}': 1.5 for i in range(1, 9)},
         **{f'{n}{i}': 1.25 for n in ('Gola', 'Gorja') for i in range(8)}, **{f'Aro{i}': 1.4 for i in range(10)}, **{f'Nuca{a}{i}': 1.35 for a in 'AB' for i in range(5)}}
    L.update(Puerta=1.6, Farol=.8, Torso=1.2, Pecho=1.1, Peto=1.1, Collar=.9, **{n + l: 0 for n in ('Dedos', 'Puntas', 'Pulgar', 'Garra') for l in 'DI'})
    for l in 'DI': L.update({n + l: 0 for n in ('Comisura', 'Colmillo', 'Feliz', 'Sueno', 'Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB')})                     # los ojos de lejos van dibujados aparte
    return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes. Los brazos, las botas y la maza, no: se deshacían (van en BULTOS)."""
    la = lambda *n: tuple(q + l for q in n for l in 'DI'); aro = tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + tuple(f'Aro{i}' for i in range(10)) + tuple(f'Nuca{a}{i}' for a in 'AB' for i in range(5)) + ('Lomo0', 'Lomo1', 'Lomo2', 'Copete')
    return {'': aro + tuple(f'Cola{i}' for i in range(9)) + tuple(f'Pluma{i}' for i in range(1, 9)) + la('Muslo', 'Pie') + ('Cadera',), 'armadura': aro, 'pantalones': tuple(f'Faldon{i}' for i in range(6)) + ('FaldonM', 'Cadera') + la('Muslo'),
            'casco': aro, 'sin_casco': aro, 'sin_armadura': aro + ('Pecho', 'Torso'), 'sin_pantalones': ('Cadera',) + la('Muslo', 'Canilla') + tuple(f'Faldon{i}' for i in range(6)), 'sin_zapatos': la('Pie', 'Canilla')}

BULTOS = tuple(n + l for n in ('Brazo', 'Antebrazo', 'Mano', 'Canilla', 'Pie') for l in 'DI') + ('Mandoble',)
def bulto(P, N, C, t, corta=None):
    """Para verlo de lejos: una pieza hecha de cien mechones o placas, en un solo bulto de unas veinte caras que la envuelve, cada una del color de lo que tiene debajo.
    Al aligerarlas, los brazos, las botas y el mango de la maza se deshacían. t: sus triángulos."""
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

def ejes(m):
    """Los ejes de la cara y el centro de cada palma. Si el modelo vino del horno, hay que armar la cabeza de nuevo para saberlos."""
    if not MC.EJE_OJO or not G.EJE_COM: q = G.Modelo(G.NOMBRE, 5); G.materiales_vivos(q); G.armar(q)
    G0, *_ = G._ejes_arma(); p = G0 - G.MUNECA*np.array([-1.0, 1, 1]); return dict(ojos={l: (c, n, np.array(s, float), u, R) for l, (c, n, s, u, R) in MC.EJE_OJO.items()}, palma={'I': p, 'D': p*np.array([-1.0, 1, 1])})

def a_la_vista(m, guarda, fxs, cache, fresco):
    """Qué caras se ven alguna vez: vestido por un lado, sin nada por el otro, y con la ropa pero sin las manos ocupadas."""
    if os.path.exists(cache) and os.path.getmtime(cache) > fresco: return np.load(cache, allow_pickle=True).item()
    ve = {n: [False]*len(guarda[n]) for n in m.orden}
    for va in (lambda s: s in ('', 'var_ojos_0') or s in G.RANURAS, lambda s: s in ('', 'var_ojos_0') or s.startswith('sin_')):
        I_ = {n: [k for k, f in enumerate(guarda[n]) if va(G.ranura_de(f[3]))] for n in m.orden}
        for n in m.orden: m.piezas[n]['caras'] = [guarda[n][k] for k in I_[n]]
        v = caras_vistas(m, fuera=fxs, cada=1.1, n_lados=20)
        for n in m.orden:
            for k, x in zip(I_[n], v[n]): ve[n][k] = ve[n][k] or bool(x)
    for n in m.orden: m.piezas[n]['caras'] = guarda[n]
    for n in m.orden: ve[n] = [v or G.ranura_de(f[3]).startswith('var_ojos_') for v, f in zip(ve[n], guarda[n])]         # los otros ojos están en el mismo lugar que los de siempre: enteros
    np.save(cache, ve, allow_pickle=True); return ve

def ojos_lejos(m, ix, EJES):
    """De lejos los ojos se perdían: van dibujados. El botón negro con su brillo, sobre un aro canela que lo despega del chocolate."""
    T = []; miel = MC.ESTILO == 'miel'
    for l, (c0, n0, s0, u0, R0) in EJES.items():
        c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala
        for a_, b_, h_, k_, tono, x_, y_ in (((.62, .48, 1.02, 8, (232, 146, 34, 255), 0, -.04), (.27, .34, 1.05, 6, (14, 9, 8, 255), 0, -.04)) if miel else ((.66, .64, .94, 8, (190, 112, 56, 255), 0, 0), (.53, .52, 1.03, 8, (14, 9, 8, 255), 0, 0), (.20, .20, 1.10, 6, (255, 255, 255, 255), .16, .20))):
            an = np.arange(k_)*2*np.pi/k_ + (np.pi/8 if k_ == 8 else 0); ce = c0 + n0*R0*h_ + s0*R0*x_ + u0*R0*y_; bo = ce + np.cos(an)[:, None]*s0*R0*a_ + np.sin(an)[:, None]*u0*R0*b_; ce = ce + n0*R0*.04; tr = np.array([(ce, bo[q], bo[(q + 1) % k_]) for q in range(k_)])
            if np.cross(tr[0, 1] - tr[0, 0], tr[0, 2] - tr[0, 0]) @ n0 < 0: tr = tr[:, ::-1]
            T.append((tr.reshape(-1, 3).astype(np.float32), np.repeat([n0], 3*k_, 0).astype(np.float32), np.repeat([tono], 3*k_, 0).astype(np.uint8), np.full(3*k_, ix['Cabeza'])))
    return T

def apoyos(tol=.05):
    """Cuánto lleva apoyada cada mano en la puerta y en la maza plantadas, en los gestos: {clip: [[segundo, izquierda, derecha]...]}. Sin ellas, esa mano quedaría en el aire, y el
    juego cuelga ese brazo como en Libre (personaje_vivo.gd, _soltar_brazos)."""
    from prismas import Modelo
    import mastin_tibetano_clips as C
    q = Modelo(G.NOMBRE, 5); G.materiales_vivos(q); G.armar(q); C.preparar(q, G); I0 = C.EN_BASTON(); suave = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1)); sal = {}
    def cuanto(p):
        d, i = p['manoD'], p['manoI']; so = np.array(C.en_puerta(p['pta'], -.215, .812, -.168)); w = lambda q_, x, r: float(np.clip(q_[12], 0, 1)*suave(1.35 - np.linalg.norm(np.asarray(q_[:3], float) - x)/r)); return w(d, so, .20), w(i, np.asarray(I0[:3], float), .16)
    for n, T, f, fx, fps, u in C.clips(C.E_['e'], G):
        n = n.replace('_loop', '')
        if n in ('Idle', 'Herido') or not (n in ('Sentado', 'Dormido', 'Despierta', 'Se_duerme', 'Levanta', 'Se_para', 'Baile') or (not isinstance(u, str) and 'I' in u)): continue
        ts = np.arange(int(round(T*30)) + 1)/30; V_ = np.array([(t, *cuanto(f(min(float(t), T)))) for t in ts])
        if V_[:, 1:].max() < .03: continue
        def ralea(a, b):
            if b - a < 2: return [a]
            k = (V_[a:b + 1, 0] - V_[a, 0])/(V_[b, 0] - V_[a, 0]); e = np.abs(V_[a:b + 1, 1:] - (V_[a, 1:] + (V_[b, 1:] - V_[a, 1:])*k[:, None])).max(1); j = int(e.argmax()); return [a] if e[j] < tol else ralea(a, a + j) + ralea(a + j, b)
        sal[n] = [[round(float(x), 3) for x in V_[j]] for j in ralea(0, len(V_) - 1) + [len(V_) - 1]]
    return sal

QUEDAN = ('Cadera', 'Torso', 'Cuello', 'Cabeza', 'Mandoble', 'Puerta', 'Farol', 'ManoD', 'ManoI', 'Bolsa')              # huesos que el juego busca por su nombre
def main():
    horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); t0 = time.time(); m = A.cargar(horno, 'mastin_tibetano_vivo'); fx = G.efectos_de(m); fxs = set(fx)
    print('fundidas', A.fundir(m, menos=fxs | set(QUEDAN))); usa = A.usados(m, fx); fuera = [n for n in fx if not usa[n]]; print('efectos sin usar', fuera); orden = [n for n in m.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; guarda = {n: m.piezas[n]['caras'] for n in m.orden}
    ve = a_la_vista(m, guarda, fxs, (horno or '/tmp/mastin') + '.ve.npy', os.path.getmtime(horno) if horno and os.path.exists(horno) else time.time()); print('a la vista: %d de %d caras (%.0f s)' % (sum(sum(v) for v in ve.values()), sum(map(len, ve.values())), time.time() - t0), flush=True)
    # las mallas: por ranura; el alfa lleva el rol mientras se aligera, para no mezclar oro con acero
    B = {}; todo = []
    for n in orden:
        if n in fxs: continue
        for k, (p, nor, c, mt) in enumerate(guarda[n]):
            s = G.ranura_de(mt)
            if not ve[n][k] and not s.endswith(('_epico', '_legendario')): continue
            col, al = color_final(m, c, mt); r = rol(n, mt, col); p = np.asarray(p, float); D = B.setdefault(s, [[], [], [], [], [], []]); b = len(D[0]); todo.append((r, float(col @ LUZ), np.linalg.norm(np.cross(p[1] - p[0], p[-1] - p[0]))))
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n]); D[4].append(r)
            for a in range(1, len(p) - 1): D[5].append((b, b + a, b + a + 1))
    print('caras a la vista por ranura', {s or 'cuerpo': len(D[5]) for s, D in B.items()}); med = {}
    for r in ROL.values():
        q = sorted((l, a) for r_, l, a in todo if r_ == r)
        if q: w = np.cumsum([a for _, a in q]); med[r] = q[int(np.searchsorted(w, w[-1]/2))][0]
    print('claridad media de cada rol', {k: round(med[r], 3) for k, r in ROL.items() if r in med}); PL = pesos(); GR = pelo_grueso(); mallas = []; cu = {}; e = ejes(m)
    for nivel in range(3):
        for s, cuenta in CUENTA.items():
            if not cuenta[nivel]: continue
            P, N, C, J, R, I = (np.array(x) for x in B[s]); I = I.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(C*255).astype(np.uint8); al0 = c8[:, 3].copy(); c8[:, 3] = al0 - R*4                                                      # el rol, metido en el alfa (de a 4 no se confunde con otro material)
            cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, R)}; pe = {ix[n]: w for n, w in {**PL[nivel], **(PESO_OJOS if s in OJOS else {})}.items() if n in ix}
            hechos = []
            if nivel == 2:
                for n in BULTOS:
                    if n not in ix or s.endswith(('_epico', '_legendario')): continue
                    k = J[I[:, 0]] == ix[n]
                    if not k.any(): continue
                    t = I[k]; a_ = (P[t].mean(1) - np.asarray(m.piezas[n]['pivote'], float)) @ np.asarray(G._ejes_arma()[1], float) if n == 'Mandoble' else None
                    for q in ([t] if a_ is None else [t[a_ > .27], t[a_ <= .27]]):          # la maza: la cabeza y el mango
                        b_ = bulto(P, N, c8, q) if len(q) else None
                        if b_: hechos += [(x, no, c, ix[n]) for x, no, c in b_]
                    I = I[~k]
            if cuenta[nivel] < len(I): p, nr, co, jo, ind = m._aligerar(P, N, c8, J, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, {ix[n] for n in GR.get(s, ()) if n in ix} if nivel == 2 else ())
            else: p, nr, co, jo, ind = P, N, c8, J, I
            if hechos: b_ = len(p); p, nr, co, jo = np.concatenate([p, np.array([h[0] for h in hechos], np.float32).reshape(-1, 3)]), np.concatenate([nr, np.repeat(np.array([h[1] for h in hechos], np.float32), 3, 0)]), np.concatenate([co, np.repeat(np.array([h[2] for h in hechos], np.uint8), 3, 0)]), np.concatenate([jo, np.repeat([h[3] for h in hechos], 3)]); ind = np.concatenate([ind, b_ + np.arange(3*len(hechos), dtype=np.uint32).reshape(-1, 3)]).astype(np.uint32)
            if nivel == 2 and s == '': lj = [np.concatenate(q) for q in zip(*ojos_lejos(m, ix, e['ojos']))]; mallas.append(('ojos_siempre_2', *lj, np.arange(len(lj[0]), dtype=np.uint32).reshape(-1, 3)))
            uv = np.zeros((len(p), 2), np.float32); cerca = lambda a: cod.get(int(a), (min(cod, key=lambda q: abs(q - int(a))), 0)); al, ro = (np.array(q) for q in zip(*(cerca(a) for a in co[:, 3]))); co = co.copy(); co[:, 3] = al; lum = co[:, :3]/255.0 @ LUZ
            for r in med: k = ro == r; uv[k, 0] = r/8; uv[k, 1] = np.clip(lum[k]/med[r]/2.6, 0, 1)
            mallas.append((f"{'ojos_siempre' if s in OJOS else s or 'cuerpo'}_{nivel}", p, nr, co, jo, ind, *((uv,) if s in G.RANURAS else ()))); cu.setdefault(s or 'cuerpo', []).append(len(ind))
    print(cu); print('vestido:', [sum(cu[s or 'cuerpo'][k] for s in ('', 'var_ojos_0', *G.RANURAS) if k < len(cu[s or 'cuerpo'])) for k in range(3)], ' sin nada:', [sum(cu[s or 'cuerpo'][k] for s in ('', 'var_ojos_0', 'sin_armadura', 'sin_pantalones', 'sin_zapatos', 'sin_casco') if k < len(cu[s or 'cuerpo'])) for k in range(3)])
    # los efectos
    D = [[], [], [], []]; I = []
    for n in orden:
        if n not in fxs: continue
        for p, nor, c, mt in guarda[n]:
            col, al = color_final(m, c, mt); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n])
            for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
    q = (np.array(D[0], np.float32), np.array(D[1], np.float32), np.round(np.array(D[2])*255).astype(np.uint8), np.array(D[3]), np.array(I, np.uint32)); print('efectos', len(I)); mallas.append(('efectos_0', *m._aligerar(*q, 5400, {ix[n]: 1.6 for n in orden if n.startswith(('HuesoG', 'Nota', 'Zeta', 'Corazon', 'Vena', 'Admira'))}, 46)))
    # Godot importa a 30 cuadros por segundo: lo que va horneado a 60 (los golpes) se guarda al doble de largo y el juego lo pasa al doble de velocidad
    m.clips = [(n + '_x2', T*2, (lambda t, p=p: p(t/2)), 30) if f == 60 else (n, T, p, f) for n, T, p, f in m.clips]
    _, a_, f_, _ = G._ejes_arma(); vec = lambda v: [round(float(x), 5) for x in v]; esc = m.escala
    gp, sp, up, np_, cp = G._ejes_puerta(); D_ = dict(escala=esc, puerta=dict(centro=vec((cp - gp)*esc), lado=vec(sp), arriba=vec(up), cara=vec(np_)), hoja=dict(eje=vec(a_), filo=vec(f_), desde=.23*esc, punta=.86*esc), ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in e['ojos'].items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*esc) for l, v in e['palma'].items()},
              apoya=apoyos(), clips={n.replace('_loop', '').replace('_x2', ''): dict(t=round(T/(2 if n.endswith('_x2') else 1), 4), x2=n.endswith('_x2'), bucle='_loop' in n) for n, T, _, _ in m.clips})
    os.makedirs(os.path.dirname(SAL), exist_ok=True); json.dump(D_, open(os.path.join(os.path.dirname(SAL), 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    suelto = ('Cola', 'Pluma', 'Manta', 'Gola', 'Gorja', 'Nuca', 'Aro', 'Lomo', 'Bandera', 'Copete', 'Bolsa', 'HuesoB', 'Llave', 'Borla', 'Farol', 'Argolla', 'Faldon', 'OrejaP', 'Lengua2'); r = m.escribir_juego(SAL, fuera=fuera, fps=None, bajo=0, sueltas=fx, mallas=mallas, ralear=A.fino(m, fxs, suelto)); print(r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0))

if __name__ == '__main__': main(); import ojos_al_juego; ojos_al_juego.pasa('perro_mastin_tibetano')      # sus ojos, y los otros cinco para elegir: ojos.glb y «tonos» en datos.json

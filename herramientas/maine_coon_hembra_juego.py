"""La Maine Coon jugable, lista para el juego: arte3d/vivos/gato_maine_coon_hembra/modelo.glb y datos.json.

    python3 herramientas/maine_coon_hembra_juego.py [--horno=/tmp/gata.pkl]        con --horno guarda lo animado y la próxima vez tarda segundos

Las mismas mallas y los mismos nombres que el macho (ver maine_coon_juego.py), para que juego3d/jugador/personaje_vivo.gd la vista igual, con tres diferencias:
no hay sin_casco, porque el pelo y la trenza se le ven siempre; su acero es malva y su tela rosada; y la cortina, los nudos y las cintas de la trenza no cambian
con la rareza, que son suyos y no del equipo.
"""
import colorsys, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, maine_coon_hembra_vivo as G
from maine_coon_hembra_copias import V_
from maine_coon_juego import ROL, LUZ, color_final as _color
import maine_coon_juego as EL
from aligerar import caras_vistas

SAL = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'gato_maine_coon_hembra', 'modelo.glb')
# ranura -> triángulos de cada malla (cerca, media, lejos): vestida suma lo mismo que él
CUENTA = {'': (17500, 7650, 2200), 'armadura': (9000, 3500, 850), 'pantalones': (4700, 1750, 400), 'zapatos': (1100, 460, 170), 'casco': (1300, 540, 170), 'arma': (1600, 600, 200), 'sin_armadura': (6800, 2900, 760), 'sin_pantalones': (5700, 2300, 600), 'sin_zapatos': (1300, 520, 170),
          'armadura_epico': (432, 200, 110), 'casco_epico': (324, 150, 60), 'arma_epico': (144, 72, 40), 'armadura_legendario': (3000, 1150, 360), 'casco_legendario': (600, 280, 120), 'zapatos_legendario': (372, 180, 80)}
SUYO = ('Manta', 'Drapeado', 'Nudo', 'Trenza', 'Oreja', 'Cinta', 'Cascabel', 'Bolsa', 'BrocheOjos')                      # no se repinta con la rareza

def color_final(m, c, mt):
    """El mismo cálculo que él, y su pelaje más encendido: la luz del juego agrisa el durazno, y en el boceto se veía de caramelo."""
    col, al = _color(m, c, mt); b, s = (mt.split('|') + [''])[:2]
    if b != 'Pelo' or not (s == '' or s.startswith('sin_')): return col, al
    h, sa, v = colorsys.rgb_to_hsv(*col); g = h*360
    if not 5 < g < 60: return col, al
    k = min(1.0, max(0.0, (sa - .16)/.20)); return np.array(colorsys.hsv_to_rgb((g + k*max(0.0, 27 - g)*.55)/360, min(.86, sa*(1 + .34*k) + .045*(1 - k)), min(.97, v*(1 + .20*k)))), al

def rol(mt, col):
    b, s = (mt.split('|') + [''])[:2]; h, sa, v = colorsys.rgb_to_hsv(*col); h *= 360
    if not s or s.startswith('sin_') or s.endswith(('_epico', '_legendario')): return 0
    if b == 'Hoja': return ROL['hoja']
    if b == 'Filo': return ROL['filo']
    if b == 'Metal': return ROL['acero'] if 255 < h < 325 or sa < .12 else ROL['oro'] if 20 <= h <= 62 else 0
    if b == 'Pelo' and 298 < h < 352 and sa > .25: return ROL['tela']
    if b == 'Pelo' and 8 < h < 34 and v < .52 and sa > .3: return ROL['cuero']
    return 0

def pesos(m):
    """Lo que hay que cuidar más al aligerar: lo mismo que en él, y además lo que la hace ella (las pestañas, los pinceles de las orejas, la trenza, el broche)."""
    m_ColaE = [n for n in m.orden if n.startswith('ColaE')]; P = {k: v for k, v in EL.pesos_cara().items() if not k.startswith('Trenza')}; P.update({f'Trenza{i}': 1.0 for i in range(G.N_TRENZA)}, Broche=1.8, BrocheOjos=1.6, Casco=1.3, Drapeado=1.1, OrejaD=1.5, OrejaI=1.5, ParpadoD=2.1, ParpadoI=2.1, Bolsa=2.4, Manta=2.7, HombreraI=1.7, HombreraD=1.7, Cabeza=1.6, Torso=.75, CanillaD=.72, CanillaI=.72, **{f'Faldon{i}': 1.35 for i in range(7)}, **{f'NucaA{i}': 1.3 for i in range(5)}, **{n: .55 for n in m_ColaE})
    M = EL.medio(P); M.update({f'Trenza{i}': 1.3 for i in range(G.N_TRENZA)}, OrejaD=2.0, OrejaI=2.0, Bolsa=1.3, HombreraI=1.3, HombreraD=1.3); L = EL.lejos(P); L.update({f'Trenza{i}': 1.5 for i in range(G.N_TRENZA)}, OrejaD=2.0, OrejaI=2.0, BrocheOjos=0, Broche=.8, Drapeado=1.0, Bolsa=.5); return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes."""
    la = lambda *n: tuple(q + l for q in n for l in 'DI'); return {'': tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + tuple(f'Nuca{a}{i}' for a in 'AB' for i in range(5)) + la('Patilla') + tuple(f'Cola{i}' for i in range(9)) + tuple(f'Trenza{i}' for i in range(G.N_TRENZA)), 'zapatos': la('Pie', 'Canilla'),
        'armadura': ('Pecho', 'Torso', 'Peto', 'Drapeado', 'HombreraI') + la('Brazo', 'Antebrazo'), 'pantalones': tuple(f'Faldon{i}' for i in range(7)) + ('Cinto', 'Cadera') + la('Rodillera'), 'sin_armadura': ('Pecho', 'Torso') + la('Hombrera', 'Brazo', 'Antebrazo'), 'sin_pantalones': ('Cadera',) + la('Muslo', 'Canilla'), 'sin_zapatos': la('Pie')}

def ejes(m):
    """Los ejes de la cara y el centro de cada palma. Si el modelo vino del horno, hay que armar la cabeza de nuevo para saberlos."""
    MC = V_.MC
    if not MC.EJE_OJO: q = G.Modelo(G.NOMBRE, 5); G.materiales_vivos(q); G.armar(q)
    G0, *_ = G._ejes_arma(); p = G0 - V_.MUNECA*np.array([-1.0, 1, 1]); return dict(ojos={l: (c, n, np.array(s, float), u, R) for l, (c, n, s, u, R) in MC.EJE_OJO.items()}, palma={'I': p, 'D': p*np.array([-1.0, 1, 1])})

def a_la_vista(m, guarda, fxs, fuera, cache, fresco):
    """Qué caras se ven alguna vez: vestida por un lado y sin nada por el otro."""
    if os.path.exists(cache) and os.path.getmtime(cache) > fresco: return np.load(cache, allow_pickle=True).item()
    ve = {n: [False]*len(guarda[n]) for n in m.orden}
    for va in (lambda s: s == '' or s in G.RANURAS, lambda s: s == '' or s.startswith('sin_')):
        I_ = {n: [k for k, f in enumerate(guarda[n]) if va(G.ranura_de(f[3]))] for n in m.orden}
        for n in m.orden: m.piezas[n]['caras'] = [guarda[n][k] for k in I_[n]]
        v = caras_vistas(m, fuera=fxs, cada=1.1, n_lados=20)
        for n in m.orden:
            for k, x in zip(I_[n], v[n]): ve[n][k] = ve[n][k] or bool(x)
    for n in m.orden: m.piezas[n]['caras'] = guarda[n]
    np.save(cache, ve, allow_pickle=True); return ve

def ojos_lejos(m, ix, EJES):
    """De lejos los ojos se perdían: van dibujados, el iris amarillo, la pupila y la raya de pestañas."""
    T = []
    for l, (c0, n0, s0, u0, R0) in EJES.items():
        c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala
        for a_, b_, h_, k_, tono, sube in ((.62, .50, 1.02, 8, (255, 196, 48, 255), -.06), (.17, .44, 1.05, 4, (14, 9, 8, 255), -.06), (.70, .12, 1.07, 4, (40, 20, 18, 255), .44)):
            an = np.arange(k_)*2*np.pi/k_ + (np.pi/8 if k_ == 8 else 0); ce = c0 + n0*R0*h_ + u0*R0*sube; bo = ce + np.cos(an)[:, None]*s0*R0*a_ + np.sin(an)[:, None]*u0*R0*b_; ce = ce + n0*R0*.04; tr = np.array([(ce, bo[q], bo[(q + 1) % k_]) for q in range(k_)])
            if np.cross(tr[0, 1] - tr[0, 0], tr[0, 2] - tr[0, 0]) @ n0 < 0: tr = tr[:, ::-1]
            T.append((tr.reshape(-1, 3).astype(np.float32), np.repeat([n0], 3*k_, 0).astype(np.float32), np.repeat([tono], 3*k_, 0).astype(np.uint8), np.full(3*k_, ix['Cabeza'])))
    return T

def main():
    horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); t0 = time.time(); m = A.cargar(horno, 'maine_coon_hembra_vivo'); fx = G.efectos_de(m); fxs = set(fx); fuego = {n for n, *_ in m.extra['fuego']}
    print('fundidas', A.fundir(m, menos=fxs | fuego | {'Broche', 'Bolsa'})); usa = A.usados(m, fx); fuera = [n for n in fx if not usa[n]]; print('efectos sin usar', fuera); orden = [n for n in m.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; guarda = {n: m.piezas[n]['caras'] for n in m.orden}
    ve = a_la_vista(m, guarda, fxs, fuera, (horno or '/tmp/gata') + '.ve.npy', os.path.getmtime(horno) if horno and os.path.exists(horno) else time.time()); print('a la vista: %d de %d caras (%.0f s)' % (sum(sum(v) for v in ve.values()), sum(map(len, ve.values())), time.time() - t0), flush=True)
    # las mallas: por ranura; el alfa lleva el rol mientras se aligera, para no mezclar oro con acero
    B = {}; todo = []
    for n in orden:
        if n in fxs: continue
        for k, (p, nor, c, mt) in enumerate(guarda[n]):
            s = G.ranura_de(mt)
            if not ve[n][k] and not s.endswith(('_epico', '_legendario')): continue
            col, al = color_final(m, c, mt); r = 0 if n.startswith(SUYO) else rol(mt, col); p = np.asarray(p, float); D = B.setdefault(s, [[], [], [], [], [], []]); b = len(D[0]); todo.append((r, float(col @ LUZ), np.linalg.norm(np.cross(p[1] - p[0], p[-1] - p[0]))))
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n]); D[4].append(r)
            for a in range(1, len(p) - 1): D[5].append((b, b + a, b + a + 1))
    med = {}
    for r in ROL.values(): q = sorted((l, a) for r_, l, a in todo if r_ == r); w = np.cumsum([a for _, a in q]); med[r] = q[int(np.searchsorted(w, w[-1]/2))][0]
    print('claridad media de cada rol', {k: round(med[r], 3) for k, r in ROL.items()}); PL = pesos(m); GR = pelo_grueso(); CUIDA = {'sin_armadura': {'Torso': (1.15, 1.2, 1.2)}}; mallas = []; cu = {}; e = ejes(m)
    for nivel in range(3):
        for s, cuenta in CUENTA.items():
            P, N, C, J, R, I = (np.array(x) for x in B[s]); I = I.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(C*255).astype(np.uint8); al0 = c8[:, 3].copy(); c8[:, 3] = al0 - R*4                                                      # el rol, metido en el alfa (de a 4 no se confunde con otro material)
            cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, R)}; pe = {ix[n]: w for n, w in {**PL[nivel], **{n: w[nivel] for n, w in CUIDA.get(s, {}).items()}}.items() if n in ix}
            if cuenta[nivel] < len(I): p, nr, co, jo, ind = m._aligerar(P, N, c8, J, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, {ix[n] for n in GR.get(s, ()) if n in ix} if nivel == 2 else ())
            else: p, nr, co, jo, ind = P, N, c8, J, I
            if nivel == 2 and s == '': p, nr, co, jo = (np.concatenate(q) for q in zip((p, nr, co, jo), *ojos_lejos(m, ix, e['ojos']))); ind = np.arange(len(p), dtype=np.uint32).reshape(-1, 3)
            uv = np.zeros((len(p), 2), np.float32); cerca = lambda a: cod.get(int(a), (min(cod, key=lambda q: abs(q - int(a))), 0)); al, ro = (np.array(q) for q in zip(*(cerca(a) for a in co[:, 3]))); co = co.copy(); co[:, 3] = al; lum = co[:, :3]/255.0 @ LUZ
            for r in ROL.values(): k = ro == r; uv[k, 0] = r/8; uv[k, 1] = np.clip(lum[k]/med[r]/2.6, 0, 1)
            mallas.append((f"{s or 'cuerpo'}_{nivel}", p, nr, co, jo, ind, *((uv,) if s in G.RANURAS else ()))); cu.setdefault(s or 'cuerpo', []).append(len(ind))
    print(cu); print('vestida:', [sum(cu[s or 'cuerpo'][k] for s in ('', *G.RANURAS)) for k in range(3)], ' sin nada:', [sum(cu[s or 'cuerpo'][k] for s in ('', 'sin_armadura', 'sin_pantalones', 'sin_zapatos')) for k in range(3)])
    # los efectos
    D = [[], [], [], []]; I = []
    for n in orden:
        if n not in fxs: continue
        for p, nor, c, mt in guarda[n]:
            col, al = color_final(m, c, mt); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n])
            for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
    q = (np.array(D[0], np.float32), np.array(D[1], np.float32), np.round(np.array(D[2])*255).astype(np.uint8), np.array(D[3]), np.array(I, np.uint32)); print('efectos', len(I)); mallas.append(('efectos_0', *m._aligerar(*q, 5400, {ix[n]: 1.8 if n.startswith('Caja') else 1.6 for n in orden if n.startswith(('Caja', 'Polilla', 'Nota', 'Zeta', 'Corazon', 'Vena', 'Admira'))}, 46)))
    # el fuego: UV = (altura en la llama, cuánto se aparta del medio), UV2 = (capa, momento)
    F = m.extra['fuego']; P = np.array([f[1] for f in F]).reshape(-1, 3); n_ = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); n_ /= np.maximum(1e-9, np.linalg.norm(n_, axis=1))[:, None]; tono = np.array([(255, 74, 10, 255), (255, 158, 22, 255), (255, 232, 120, 255)], np.uint8)
    mallas.append(('furia_0', P.astype(np.float32), np.repeat(n_, 3, 0).astype(np.float32), np.repeat(tono[[f[3] for f in F]], 3, 0), np.repeat([ix[f[0]] for f in F], 3), np.arange(len(P), dtype=np.uint32).reshape(-1, 3), np.array([f[2] for f in F]).reshape(-1, 2).astype(np.float32), np.repeat([[f[3], f[4]] for f in F], 3, 0).astype(np.float32)))
    # Godot importa a 30 cuadros por segundo: lo que va horneado a 60 (los golpes) se guarda al doble de largo y el juego lo pasa al doble de velocidad
    m.clips = [(n + '_x2', T*2, (lambda t, p=p: p(t/2)), 30) if f == 60 else (n, T, p, f) for n, T, p, f in m.clips]
    _, a_, f_, _ = G._ejes_arma(); vec = lambda v: [round(float(x), 5) for x in v]; esc = m.escala
    D_ = dict(escala=esc, hoja=dict(eje=vec(a_), filo=vec(f_), desde=.42*esc, punta=1.80*esc), ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in e['ojos'].items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*esc) for l, v in e['palma'].items()},
              clips={n.replace('_loop', '').replace('_x2', ''): dict(t=round(T/(2 if n.endswith('_x2') else 1), 4), x2=n.endswith('_x2'), bucle='_loop' in n) for n, T, _, _ in m.clips})
    os.makedirs(os.path.dirname(SAL), exist_ok=True); json.dump(D_, open(os.path.join(os.path.dirname(SAL), 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    suelto = ('Cola', 'Manta', 'Gola', 'Gorja', 'Nuca', 'Patilla', 'Nudo', 'Trenza', 'Cinta', 'Cascabel', 'Copete', 'Bolsa', 'Faldon'); r = m.escribir_juego(SAL, fuera=fuera, fps=None, bajo=0, sueltas=fx, mallas=mallas, ralear=A.fino(m, fxs, suelto)); print(r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0))

if __name__ == '__main__': main()

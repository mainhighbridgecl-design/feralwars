"""El Mastín tibetano Berserker y Chamán, listos para el juego: arte3d/vivos/perro_mastin_tibetano/clase_berserker.glb y clase_chaman.glb, con sus .json.

    python3 herramientas/mastin_tibetano_clases_juego.py berserker|chaman [--horno=/tmp/mastin/cla_X.pkl] [Clip,Clip]        con clips: hornea solo esos sobre lo que ya había

Cada archivo trae lo que esa clase cambia y nada más: la ropa y las armas (con el pelo que se les ve debajo ya metido en cada malla), y todas sus animaciones, también los gestos de
siempre con sus armas. Va sobre los huesos de modelo.glb; el Chamán suma los suyos (el pajarito y el farol del tótem), que personaje_vivo.gd agrega al esqueleto.
"""
import colorsys, importlib, json, multiprocessing, os, struct, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, mastin_tibetano_vivo as G, mastin_tibetano_clips as C, mastin_tibetano_clases as Q, mastin_tibetano_juego as J
import bipedo
from aligerar import caras_vistas
from maine_coon_juego import ROL, LUZ
MOD = {'berserker': 'mastin_tibetano_berserker', 'chaman': 'mastin_tibetano_chaman'}; CAR = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_mastin_tibetano'); NUEVOS = {'berserker': (), 'chaman': ('FarolT', 'Pajaro', 'PajaroC', 'PajaroD', 'PajaroI')}
DEBAJO = {'berserker': ('casco', 'armadura', 'pantalones', 'zapatos'), 'chaman': ('casco', 'pantalones', 'zapatos')}      # en qué ranuras se le ve su propio pelo
# triángulos de cada malla: cerca, media, lejos
CUENTA = {'berserker': {'casco': (3100, 1250, 420), 'armadura': (14600, 5900, 1650), 'pantalones': (6000, 2300, 470), 'zapatos': (3500, 1300, 120), 'arma': (4300, 1600, 400), 'casco_epico': (240, 120, 48), 'armadura_epico': (240, 120, 48), 'arma_epico': (400, 190, 80)},
          'chaman': {'casco': (4400, 1650, 480), 'armadura': (12200, 5000, 1300), 'pantalones': (5800, 2200, 450), 'zapatos': (3200, 1200, 110), 'arma': (4200, 1550, 420), 'casco_epico': (200, 100, 40), 'armadura_epico': (240, 120, 48), 'arma_epico': (240, 120, 48)}}
SIGUE = {'Cae': 'Caido_loop', 'Se_duerme': 'Dormido_loop', 'Se_sienta': 'Sentado_loop'}

# ------------------------------------------------------------------------------ hornear
def arma_todo(clase):
    sys.path.insert(0, '/tmp/mastin'); import cla; m, _ = cla.arma(clase); e, ine = C.preparar(m, G); K = importlib.import_module(MOD[clase]); Q.alma(e, ine, clase, K); return m, e, ine, K
_G = {}
def _tanda(nombres):
    m, e, ine, L, base = (_G[k] for k in ('m', 'e', 'ine', 'L', 'base')); T_ = {q[0]: q for q in L}; out = []
    for n in nombres:
        _, T, f, fx, fps, u = T_[n]; sale, llega = (None, None) if isinstance(u, str) else (base.get(u[0]), base.get(u[1])); m.clips.clear(); C._FI.clear(); C.CL._FI.clear(); t0 = time.time(); q = bipedo.hornear(m, e, ine, n, T, f, fps, fx, G.ESCALA, sigue=False, llega=llega, sale=sale); out.append((n, T, q, fps))
        if SIGUE.get(n) in _G['van']: n2 = SIGUE[n]; _, T2, f2, fx2, fps2, _ = T_[n2]; m.clips.clear(); q = bipedo.hornear(m, e, ine, n2, T2, f2, fps2, fx2, G.ESCALA, sigue=True, calienta=T2*2); out.append((n2, T2, q, fps2))
        print('%-16s %.0f s' % (n, time.time() - t0), flush=True)
    return out
def hornea(clase, solo=None, viejo=None):
    """[(nombre, duración, cuadros, cuadros por segundo)] de toda la clase, en dos procesos."""
    m, e, ine, K = arma_todo(clase); L = Q.clips(K, e, clase); R_ = ('Idle_loop', 'Guardia_loop'); van = {q[0] for q in L if solo is None or q[0].replace('_loop', '') in solo or (q[0] in R_ and q[0] not in (viejo or {}))}; _G.update(m=m, e=e, ine=ine, L=L, base={}, van=van); H = dict(viejo or {})
    def reparte(N):
        g, w = [[], []], [0, 0]; D = {q[0]: q[1] for q in L}
        for n in sorted(N, key=lambda n: -D[n]): i = w.index(min(w)); g[i].append(n); w[i] += D[n] + 1.2
        with multiprocessing.get_context('fork').Pool(2) as po: H.update({n: (n, T, z, fps) for S in po.map(_tanda, [q for q in g if q]) for n, T, z, fps in S})
    if [n for n in R_ if n in van]: reparte([n for n in R_ if n in van])
    for a, n in zip('IG', R_): _G['base'][a] = {k: {**q, **({'t': np.asarray(q['t'])/G.ESCALA} if 't' in q else {})} for k, q in H[n][2][0].items() if k in ine.sueltas}
    reparte([n for n in van if n not in R_ and not (n in SIGUE.values() and next(k for k, v in SIGUE.items() if v == n) in van)]); return [H[q[0]] for q in L]

# ------------------------------------------------------------------------------ exportar
def huesos_del_juego():
    b = open(os.path.join(CAR, 'modelo.glb'), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); return [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
def rol(clase, n, mt, col):
    """De qué está hecha cada cara, para pintarla con la rareza. En el Chamán lo que cambia de tela es la lana verde; las hojas, los cuernos y la madera quedan como son."""
    b, s = (mt.split('|') + [''])[:2]; h, sa, v = colorsys.rgb_to_hsv(*col); h *= 360
    if not s or s.startswith('sin_') or s.endswith(('_epico', '_legendario')) or n.startswith(J.SUYO) or n.startswith('Pajaro'): return 0
    if b == 'Metal': return (ROL['hoja'] if n in ('Mandoble', 'Puerta') and v > .30 else ROL['acero']) if 185 < h < 260 or sa < .12 else ROL['oro'] if 22 <= h <= 62 and v > .30 else 0
    if b != 'Pelo': return 0
    if clase == 'chaman': return ROL['tela'] if 85 < h < 170 and sa > .25 else 0
    return ROL['tela'] if (h < 13 or h > 338) and sa > .55 and v > .16 and n not in ('Cabeza', 'HocicoD', 'Casco') else 0
def pesos(clase):
    """Lo que hay que cuidar más: la cara del tótem, el pajarito, las hachas y lo que cuelga."""
    P = {'Mandoble': 1.35, 'Puerta': 1.35, 'Manta': 2.3, 'Casco': 1.3, 'Cabeza': 1.3, 'Collar': 1.4, 'Pecho': 1.1, 'Borla': 1.5, 'Bolsa': 1.5, 'HuesoB': 1.4, 'Llave': 1.5, 'FarolT': 1.8, 'Pajaro': 3.2, 'PajaroC': 3.6, 'PajaroD': 2.6, 'PajaroI': 2.6, 'HombreraD': 1.3, 'HombreraI': 1.2, 'AntebrazoD': 1.2, **{f'Aro{i}': 1.05 for i in range(10)}}
    M = {**P, 'Manta': 1.7, 'Pajaro': 2.4, 'PajaroC': 2.8, 'PajaroD': 1.6, 'PajaroI': 1.6}; L = {**P, 'Manta': 1.4, 'HuesoB': 0, 'Llave': .5, 'Bolsa': .6, 'Borla': .6, 'Pajaro': 1.8, 'PajaroC': 1.8, 'PajaroD': 0, 'PajaroI': 0, 'Puerta': 1.6, 'Mandoble': 1.6, 'FarolT': .8, **{n + l: 0 for n in ('Dedos', 'Puntas', 'Pulgar', 'Garra') for l in 'DI'}, **{f'{n}{i}': 1.25 for n in ('Gola', 'Gorja') for i in range(8)}, **{f'Aro{i}': 1.4 for i in range(10)}}; return [P, M, L]

def exporta(clase, H):
    t0 = time.time(); sys.path.insert(0, '/tmp/mastin'); import cla; m, _ = cla.arma(clase); fx = G.efectos_de(m); fxs = set(fx); juego = huesos_del_juego(); quedan = [n for n in juego if n in m.piezas] + [n for n in NUEVOS[clase]]; van = set(quedan)
    for q in m.piezas.values(): q['pivote'] = q['pivote']*G.ESCALA; [f.__setitem__(0, f[0]*G.ESCALA) for f in q['caras']]
    m.escala = G.ESCALA; m.clips = [(n, T, A.Horneado(z, T), fps) for n, T, z, fps in H]
    # las piezas que en modelo.glb son parte de su madre, acá también
    for n in [n for n in m.orden if n not in van]:
        q = m.piezas[n]; p = q['padre']
        while p not in van: p = m.piezas[p]['padre']
        if n not in fxs: m.piezas[p]['caras'] += q['caras']
        for h in m.piezas.values(): h['padre'] = p if h['padre'] == n else h['padre']
        del m.piezas[n]
    m.orden[:] = [n for n in quedan]; ix = {n: i for i, n in enumerate(m.orden)}; su = lambda s: s.replace('_' + clase, '') if clase in s else None
    # qué se ve alguna vez: con todo puesto, y cada cosa sola (el casco sin la armadura, por ejemplo)
    guarda = {n: list(m.piezas[n]['caras']) for n in m.orden}; R5 = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma'); se = lambda puesto: cla.se_ven(clase, {r: 'superior' for r in puesto}); ve = {n: [False]*len(guarda[n]) for n in m.orden}
    for puesto in (R5, ('casco', 'pantalones'), ('armadura', 'zapatos')):
        va = se(puesto); I_ = {n: [k for k, f in enumerate(guarda[n]) if G.ranura_de(f[3]) in va] for n in m.orden}
        for n in m.orden: m.piezas[n]['caras'] = [guarda[n][k] for k in I_[n]]
        v = caras_vistas(m, fuera=fxs, cada=1.6, n_lados=18); mio = {f'{r}_{clase}' for r in puesto} | {f'sin_{r}' for r in puesto if r in DEBAJO[clase]}
        for n in m.orden:
            for k, x in zip(I_[n], v[n]): ve[n][k] = ve[n][k] or (bool(x) and G.ranura_de(guarda[n][k][3]) in mio)
    for n in m.orden: m.piezas[n]['caras'] = guarda[n]
    print('a la vista: %.0f s' % (time.time() - t0), flush=True); B, todo = {}, []
    for n in m.orden:
        if n in fxs: continue
        for k, (p, nor, c, mt) in enumerate(guarda[n]):
            s = G.ranura_de(mt); d = su(s) if clase in s else s[4:] if s.startswith('sin_') and s[4:] in DEBAJO[clase] else None
            if d is None or not (ve[n][k] or s.endswith('_epico')): continue
            col, al = J.color_final(m, c, mt); r = rol(clase, n, mt, col); p = np.asarray(p, float); D = B.setdefault(d, [[], [], [], [], [], []]); b = len(D[0]); todo.append((r, float(col @ LUZ), np.linalg.norm(np.cross(p[1] - p[0], p[-1] - p[0]))))
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n]); D[4].append(r)
            for a in range(1, len(p) - 1): D[5].append((b, b + a, b + a + 1))
    print('caras por ranura', {s: len(D[5]) for s, D in B.items()}); med = {}
    for r in ROL.values():
        q = sorted((l, a) for r_, l, a in todo if r_ == r)
        if q: w = np.cumsum([a for _, a in q]); med[r] = q[int(np.searchsorted(w, w[-1]/2))][0]
    PL = pesos(clase); mallas = []; cu = {}; grueso = J.pelo_grueso()
    for nivel in range(3):
        for s, cuenta in CUENTA[clase].items():
            P, N, Co, Jo, R, I = (np.array(x) for x in B[s]); I = I.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(Co*255).astype(np.uint8); al0 = c8[:, 3].copy(); c8[:, 3] = al0 - R*4; cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, R)}; pe = {ix[n]: w for n, w in PL[nivel].items() if n in ix}; hechos = []
            if nivel == 2 and not s.endswith('_epico'):
                for n in J.BULTOS + (('Puerta',) if clase == 'berserker' else ()):
                    if n not in ix or n == 'Mandoble' and clase == 'chaman': continue
                    k = Jo[I[:, 0]] == ix[n]
                    if not k.any(): continue
                    t = I[k]; q_ = [t]
                    if n in ('Mandoble', 'Puerta'): O, a, f, _ = Q.ejes_hacha('I' if n == 'Mandoble' else 'D'); u = (P[t].mean(1) - np.asarray(m.piezas[n]['pivote'], float)) @ a; q_ = [t[u > .20], t[u <= .20]]          # el hacha: la hoja y el mango
                    for q in q_:
                        b_ = J.bulto(P, N, c8, q) if len(q) else None
                        if b_: hechos += [(x, no, c, ix[n]) for x, no, c in b_]
                    I = I[~k]
            toscas = {ix[n] for r in (s, 'sin_' + s) for n in grueso.get(r, ()) if n in ix} if nivel == 2 else ()
            if cuenta[nivel] < len(I): p, nr, co, jo, ind = m._aligerar(P, N, c8, Jo, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, toscas)
            else: p, nr, co, jo, ind = P, N, c8, Jo, I
            if hechos: b_ = len(p); p, nr, co, jo = np.concatenate([p, np.array([h[0] for h in hechos], np.float32).reshape(-1, 3)]), np.concatenate([nr, np.repeat(np.array([h[1] for h in hechos], np.float32), 3, 0)]), np.concatenate([co, np.repeat(np.array([h[2] for h in hechos], np.uint8), 3, 0)]), np.concatenate([jo, np.repeat([h[3] for h in hechos], 3)]); ind = np.concatenate([ind, b_ + np.arange(3*len(hechos), dtype=np.uint32).reshape(-1, 3)]).astype(np.uint32)
            uv = np.zeros((len(p), 2), np.float32); cerca = lambda a: cod.get(int(a), (min(cod, key=lambda q: abs(q - int(a))), 0)); al, ro = (np.array(q) for q in zip(*(cerca(a) for a in co[:, 3]))); co = co.copy(); co[:, 3] = al; lum = co[:, :3]/255.0 @ LUZ
            for r in med: k = ro == r; uv[k, 0] = r/8; uv[k, 1] = np.clip(lum[k]/med[r]/2.6, 0, 1)
            nom = f"{s.split('_')[0]}_{clase}" + ('_epico' if s.endswith('_epico') else ''); mallas.append((f'{nom}_{nivel}', p, nr, co, jo, ind, *((uv,) if not s.endswith('_epico') else ()))); cu.setdefault(s, []).append(len(ind))
    print(cu, 'puesto:', [sum(v[k] for s, v in cu.items() if not s.endswith('_epico')) for k in range(3)])
    usa = A.usados(m, fx); m.clips = [(n + '_x2', T*2, (lambda t, p=p: p(t/2)), 30) if f == 60 else (n, T, p, f) for n, T, p, f in m.clips]
    vec = lambda v: [round(float(x), 5) for x in v]; esc = G.ESCALA; hojas = []
    if clase == 'berserker':
        for l, h in (('I', 'Mandoble'), ('D', 'Puerta')): O, a, f, n = Q.ejes_hacha(l); hojas.append(dict(hueso=h, eje=vec(a), filo=vec(f), lugar=vec(f*.44*esc), desde=.18*esc, punta=1.0*esc))
    else: O, a, f, n = Q.ejes_totem(); hojas.append(dict(hueso='Mandoble', eje=vec(a), filo=vec(f), lugar=[0, 0, 0], desde=.55*esc, punta=1.10*esc, farol=vec((a*Q.GANCHO_T[0] + f*Q.GANCHO_T[1])*esc), pie=round(abs(importlib.import_module(MOD[clase]).PIE_T)*esc, 5)))
    D_ = dict(hojas=hojas, huesos=[dict(n=n, padre=m.piezas[n]['padre'], t=vec(m.reposo(n))) for n in NUEVOS[clase]], efectos=sorted({c for v in usa.values() for c in v}), clips={n.replace('_loop', '').replace('_x2', ''): round(T/(2 if n.endswith('_x2') else 1), 4) for n, T, _, _ in m.clips}); json.dump(D_, open(os.path.join(CAR, f'clase_{clase}.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    suelto = ('Cola', 'Pluma', 'Manta', 'Gola', 'Gorja', 'Nuca', 'Aro', 'Lomo', 'Bandera', 'Copete', 'Bolsa', 'HuesoB', 'Llave', 'Borla', 'Farol', 'Argolla', 'Faldon', 'OrejaP', 'Lengua2'); fi = A.fino(m, fxs, suelto); nada = {'Asa', 'Argolla', 'Farol', 'Bandera', 'Bandera0', 'Bandera1', 'Bandera2'} | ({'Puerta'} if clase == 'chaman' else set())          # lo de la puerta y la cumbre no lo lleva: que no ocupe
    m.clips = [(n, T, (lambda t, p=p: {k: v for k, v in p(t).items() if k not in nada}), f) for n, T, p, f in m.clips]; sal = os.path.join(CAR, f'clase_{clase}.glb'); r = m.escribir_juego(sal, fuera=(), fps=None, bajo=0, sueltas=fx, mallas=mallas, ralear=fi); print(r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0))

if __name__ == '__main__':
    import cloudpickle
    ar = [a for a in sys.argv[1:] if not a.startswith('--')]; op = {a[2:].split('=')[0]: (a.split('=') + ['1'])[1] for a in sys.argv[1:] if a.startswith('--')}; clase = ar[0]; ho = op.get('horno', f'/tmp/mastin/cla_{clase}.pkl'); solo = ar[1].split(',') if len(ar) > 1 else None; t0 = time.time(); viejo = {q[0]: q for q in cloudpickle.load(open(ho, 'rb'))} if os.path.exists(ho) and (solo or 'malla' in op) else None
    if 'malla' in op: H = list(viejo.values())
    else: H = hornea(clase, solo, viejo); cloudpickle.dump(H, open(ho, 'wb')); print('horneado', len(H), 'clips %.0f s' % (time.time() - t0), flush=True)
    exporta(clase, H)

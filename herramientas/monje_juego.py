"""El gato negro monje en el formato del juego: <salida>/gato_gato_negro[_hembra]/monje.glb, monje.json, efectos_monje.glb. El modelo.glb del gato negro no se toca.

    python3 herramientas/monje_juego.py el|ella [--a=carpeta]         (antes hay que hornear: deja piel_*.npz, H_*.pkl, ejes_*.json y sale_*.json en MONJE_DATOS)

monje.glb trae la ropa, las armas y las animaciones sobre los mismos huesos que modelo.glb, en el mismo orden: el juego cuelga las mallas del esqueleto que ya tiene. Lo que se
mueve con las piezas del monje son huesos del ladrón, así que cada pieza nueva va con el hueso de donde cuelga. Las mallas:
<ranura>_monje_N · <ranura>_monje_epico_N · <ranura>_monje_legendario_N · con_<ranura>_monje_N (el pelo que esa prenda deja a la vista) · efectos_monje_0.
"""
import json, math, os, pickle, struct, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
DATOS = os.environ.get('MONJE_DATOS', '/tmp/evj'); os.environ['NEGRO_DATOS'] = DATOS
import negro_juego as J, negro_tonos as TO
from negro_juego import Glb, aligera, srgb, LUZ, RANURAS, cuat, _claves_utiles, cKDTree
REPO = os.path.dirname(AQUI); SUF = '_m'
# los tonos de cada rareza: acero, oro, la tela principal (naranja en él, rosada en ella) y la segunda (granate y jade). «superior» es el modelo tal cual
RAREZAS = {
    'el': {'normal': {1: ((.36, .35, .35), (.64, .62, .60)), 2: ((.42, .30, .18), (.72, .56, .38)), 3: ((.40, .33, .25), (.72, .62, .50)), 4: ((.25, .20, .17), (.50, .42, .36))},        # arpillera y hierro viejo
           'epico': {1: ((.46, .56, .82), (.92, .97, 1.0)), 2: ((.52, .58, .70), (.96, .98, 1.0)), 3: ((.30, .14, .60), (.62, .42, .96)), 4: ((.09, .12, .36), (.28, .38, .78))},       # violeta, azul noche y plata
           'legendario': {1: ((.80, .54, .12), (1.0, .91, .46)), 2: ((.80, .54, .12), (1.0, .91, .46)), 3: ((.70, .64, .54), (1.0, .96, .87)), 4: ((.50, .035, .055), (.88, .17, .14))}},   # marfil, carmesí y oro
    'ella': {'normal': {1: ((.38, .37, .37), (.66, .64, .62)), 2: ((.44, .32, .21), (.74, .59, .42)), 3: ((.46, .38, .36), (.77, .68, .64)), 4: ((.27, .27, .25), (.53, .53, .49))},
             'epico': {1: ((.52, .56, .80), (.95, .97, 1.0)), 2: ((.55, .58, .70), (.97, .98, 1.0)), 3: ((.36, .24, .72), (.72, .58, 1.0)), 4: ((.10, .30, .62), (.40, .72, .98))},
             'legendario': {1: ((.80, .54, .12), (1.0, .91, .46)), 2: ((.80, .54, .12), (1.0, .91, .46)), 3: ((.74, .65, .62), (1.0, .95, .93)), 4: ((.60, .05, .20), (.94, .30, .42))}}}
def tono_de(C): mx, mi = C.max(1), C.min(1); d = np.maximum(1e-6, mx - mi); return np.where(mx == C[:, 0], ((C[:, 1] - C[:, 2])/d) % 6, np.where(mx == C[:, 1], (C[:, 2] - C[:, 0])/d + 2, (C[:, 0] - C[:, 1])/d + 4))*60, (mx - mi)/np.maximum(1e-6, mx)
def papeles(z):
    """De qué está hecha cada cara de la ropa del monje. Lo crema, la madera, las cuentas y el cuero no cambian: son suyos."""
    MN = [str(x) for x in z['MN']]; RA = [str(x) for x in z['RA']]; MT, R = z['MT'], z['R']; C = np.clip(srgb(z['C']), 0, 1); h, sa = tono_de(C); es = lambda *n: np.isin(MT, [i for i, x in enumerate(MN) if x in n]); eq = np.isin(R, [i for i, x in enumerate(RA) if x in RANURAS]); r = np.zeros(len(C), np.int8); ella = bool((es('TelaP') & eq & (h > 280)).sum() > (es('TelaP') & eq & (h < 60)).sum())
    te = es('TelaP', 'TelaS') & (sa > .16); r[te & ((h > 280) if ella else (h >= 14) & (h < 60))] = 3; r[te & ((h > 130) & (h < 210) if ella else (h < 14) | (h > 330))] = 4; r[es('Metal') & (sa <= .25)] = 1; r[es('Metal') & (h > 20) & (h < 66) & (sa > .25)] = 2; r[~eq] = 0
    A = z['T']; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); lu = C @ LUZ; k = np.zeros(len(C), np.float32); med = {}
    for v in (1, 2, 3, 4):
        q = np.nonzero(r == v)[0]
        if len(q): o = q[np.argsort(lu[q])]; w = np.cumsum(ar[o]); med[v] = float(lu[o[np.searchsorted(w, w[-1]/2)]]); k[q] = lu[q]/med[v]
    return r, C, k, med
J.papeles, J.RAREZAS = papeles, RAREZAS                                                                          # el estudio de la película pinta con esto
J.TOSCAS = J.TOSCAS + ('Tunica', 'Manto', 'Petalos', 'Bombacho', 'Vuelo', 'Calzon', 'Collar', 'Cinta', 'Faja', 'Puntas', 'Calabaza', 'Rollo', 'Tetera', 'Campana', 'Sandalia', 'Venda', 'Brazal', 'Aros', 'Trenza', 'Mono')
CUENTA = {'el': {'armadura': (11200, 4700, 1250), 'pantalones': (5000, 2500, 520), 'zapatos': (1700, 640, 180), 'casco': (2700, 1100, 330), 'arma': (2900, 1100, 320), 'con_armadura': (1300, 620, 260), 'con_pantalones': (420, 200, 70), 'con_zapatos': (640, 260, 100), 'con_casco': (1000, 460, 180),
                 'armadura_epico': (352, 200, 100), 'casco_epico': (176, 90, 50), 'arma_epico': (264, 140, 70), 'armadura_legendario': (1500, 620, 240), 'casco_legendario': (620, 280, 110), 'zapatos_legendario': (200, 100, 50), 'arma_legendario': (220, 110, 50)}}
CUENTA['ella'] = {**CUENTA['el'], 'armadura': (12200, 5000, 1350), 'casco': (3900, 1600, 440), 'arma': (3600, 1350, 360), 'zapatos': (2000, 760, 200), 'armadura_legendario': (960, 480, 200)}
NO_LLEVA = ('DagaX', 'Moneda', 'Cascabel', 'Bomba', 'Saco')                                                       # de las piezas sueltas, las que son del ladrón
CAMBIA = {'Abanico_de_dagas': ('Patada_voladora', .45), 'Corte_bajo': ('Torbellino', .6)}

def leer_nodos(ruta):
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); bi = b[28 + n:]; s = g['skins'][0]; a = g['accessors'][s['inverseBindMatrices']]; v = g['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return g, np.frombuffer(bi, np.float32, a['count']*16, o).reshape(-1, 16)
def exporta(q, sal):
    t0 = time.time(); z = dict(np.load(f'{DATOS}/piel_{q}.npz')); H = pickle.load(open(f'{DATOS}/H_{q}.pkl', 'rb')); D = json.load(open(f'{DATOS}/ejes_{q}.json')); hu = [str(x) for x in z['hu']]; RA = [str(x) for x in z['RA']]; MN = [str(x) for x in z['MN']]; pa, pv, es = z['pa'], z['pv'].astype(float), z['es'].astype(float); n = len(hu); T, W, PZ = z['T'], z['W'], z['PZ']
    raza = 'gato_gato_negro' + ('_hembra' if q == 'ella' else ''); g0, ib0 = leer_nodos(f'{REPO}/arte3d/vivos/{raza}/modelo.glb'); jo = g0['skins'][0]['joints']; nj = [g0['nodes'][i]['name'] for i in jo]; nue = {h: i for i, h in enumerate(nj)}; assert jo == list(range(len(jo)))
    va = np.zeros(n, np.int64)
    for i in range(n):
        j = i
        while hu[j] not in nue: j = pa[j]
        va[i] = nue[hu[j]]
    perdidos = {h for nom, (TT, fps, P) in H.items() for p in P for h, o in p.items() if h not in nue and np.max(np.abs(o.get('s', es[hu.index(h)]))) > .03 and es[hu.index(h)] < .5}; assert not perdidos, perdidos          # piezas sueltas que el monje usa y no tienen hueso en modelo.glb
    corto = [x[3:] if x.startswith('MjP') else x[2:] if x.startswith('Mj') else x for x in hu]; nomb = np.array(corto); mj = np.array([x.startswith('Mj') and not x.startswith('MjP') for x in hu])[PZ]
    import negro_vivo as G; z['TI'] = np.zeros(len(T), np.float32); fx = np.array([h.startswith(G.EFECTOS) for h in corto]); r, C, k, med = papeles(z); z5 = dict(z, hu=np.array(corto)); r5, _, _, med5 = TO.clases(z5, RANURAS); r5[mj] = 0
    n0 = '/mnt/project-files/gato-negro-modelo/horneado/piel_%s.npz' % q
    if os.path.exists(n0): y = dict(np.load(n0)); y['TI'] = np.zeros(len(y['T']), np.float32); med5 = TO.clases(y, RANURAS)[3]                                    # el pelo, medido igual que en modelo.glb: si no, al elegir otro color se nota la costura
    r = np.where((r == 0) & (r5 > 0) & (r5 != TO.IRIS), r5, r); med = {**med, **med5}
    B = va[z['B']]; w_ = W.copy()
    for a in range(5):
        for b in range(a + 1, 6): ig = (B[:, a] == B[:, b]) & (w_[:, b] > 0); w_[ig, a] += w_[ig, b]; w_[ig, b] = 0
    o = np.argsort(-w_, 1)[:, :4]; W4 = np.take_along_axis(w_, o, 1); B4 = np.take_along_axis(B, o, 1); W4 /= W4.sum(1, keepdims=True); B4[W4 < 1e-4] = 0
    E = z['E']; f = E.max(1); luz = (f > 0) & ~np.isin(z['MT'], [i for i, m in enumerate(MN) if m in J.SIN_LUZ]); fu = np.clip(f, .3, 1.35); Cf = C.copy(); Cf[luz] = srgb(np.clip(E[luz]/fu[luz][:, None], 0, 1)); al = np.where(luz, .4*fu, np.where(z['M'] > 0, .8, 1.0)); al8 = np.round(al*255).astype(int); cu = np.unique(al8[luz]); K = np.where(luz, 40 + np.minimum(23, np.searchsorted(cu, al8)), r*4 + (z['M'] > 0)*1)
    cv = f'{DATOS}/ve_{q}.npy'
    if os.path.exists(cv) and os.path.getmtime(cv) > os.path.getmtime(f'{DATOS}/piel_{q}.npz'): ve = np.load(cv)
    else:
        import importlib.util as iu; s_ = iu.spec_from_file_location('estudio', AQUI + '/monje_pelicula/estudio.py'); m_ = iu.module_from_spec(s_); sys.modules['estudio'] = m_; s_.loader.exec_module(m_); ve = J.a_la_vista(q, z, ('superior', '', 'legendario', 'epico'), CAMBIA); np.save(cv, ve)
    print('a la vista %d de %d (%.0f s)' % (ve.sum(), len(ve), time.time() - t0), flush=True); zonas_h = TO.zona_de(nj); iris = [Cf[(z['MT'] == MN.index(m)) & np.isin(nomb[PZ], ('OjoD', 'OjoI'))].mean(0) for m in ('Iris', 'IrisMedio', 'IrisLuz')]
    g = Glb(); nh = len(jo); nodos = [{k_: v for k_, v in g0['nodes'][i].items() if k_ != 'mesh'} for i in range(nh)]; mallas, cuenta = [], {}
    def pon(nom, A):
        P = A['T'].reshape(-1, 3).astype(np.float32); nn = np.cross(A['T'][:, 1] - A['T'][:, 0], A['T'][:, 2] - A['T'][:, 0]); nn = nn/np.maximum(1e-12, np.linalg.norm(nn, axis=1))[:, None]; kk = A['K']; esl = kk >= 40; a8 = np.where(esl, cu[np.minimum(len(cu) - 1, np.maximum(0, kk - 40))], np.where(kk % 2 == 1, 204, 255)); ro = np.where(esl, 0, kk//4); c8 = np.concatenate([np.round(np.clip(A['C'], 0, 1)*255), a8[:, None]], 1).astype(np.uint8)
        lu = A['C'] @ LUZ; u = np.zeros((len(kk), 2), np.float32); pz_ = nomb[A['J']]; zo = zonas_h[A['B'][::3, 0]].astype(np.float32); zo = np.where(ro == TO.TINTA, np.where(np.char.startswith(pz_, 'Ceja'), 0, zo), np.where(ro == TO.BORLA, TO.COLA, np.where((ro == TO.ROSADO) & (pz_ == 'Nariz'), 1, 0)))
        for v, md in med.items(): qv = ro == v; u[qv, 0] = v/8; u[qv, 1] = np.clip(lu[qv]/md/2.6, 0, 1)
        w8 = np.floor(A['W']*255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); at = dict(POSITION=g.dato(P, 'VEC3', 5126, 34962, True), NORMAL=g.dato(np.repeat(nn, 3, 0).astype(np.float32), 'VEC3', 5126, 34962), COLOR_0=g.dato(np.repeat(c8, 3, 0), 'VEC4', 5121, 34962, norm=True), JOINTS_0=g.dato(A['B'].astype(np.uint16), 'VEC4', 5123, 34962), WEIGHTS_0=g.dato(w8.astype(np.uint8), 'VEC4', 5121, 34962, norm=True), TEXCOORD_0=g.dato(np.repeat(u, 3, 0), 'VEC2', 5126, 34962))
        if zo.any(): at['TEXCOORD_1'] = g.dato(np.repeat(np.stack([zo*0, zo/8], 1).astype(np.float32), 3, 0), 'VEC2', 5126, 34962)
        nodos.append(dict(name=nom, mesh=len(mallas), skin=0)); mallas.append(dict(name=nom, primitives=[dict(attributes=at, indices=g.dato(np.arange(len(P), dtype=np.uint32), 'SCALAR', 5125, 34963), material=0)])); cuenta[nom] = len(kk)
    ve3 = lambda q_: (np.nonzero(q_)[0][:, None]*3 + np.arange(3)).ravel(); saca = lambda q_: dict(T=T[q_].astype(np.float64), C=Cf[q_], K=K[q_], J=PZ[q_].astype(int), B=B4[ve3(q_)], W=W4[ve3(q_)])
    pieles = ('Piel', 'PielCabeza', 'PielCola'); de_piel = np.isin(nomb[PZ], pieles) & np.isin(z['R'], [i for i, x in enumerate(RA) if x == '' or x.startswith('con_')]); llave = np.round(T.reshape(-1, 3)/2e-4).astype(np.int64) @ np.array([1, 1 << 20, 1 << 40]); ncara = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float)
    def solapa(A, q0, an=.045, hu_=.0045):
        """Igual que en negro_juego.py: la piel sigue unos centímetros por debajo de la de al lado, para que no quede rendija."""
        a, b = np.nonzero(q0 & de_piel)[0], np.nonzero(de_piel & ~q0)[0]
        if not len(a): return A
        la, lb = llave.reshape(-1, 3)[a], llave.reshape(-1, 3)[b]; or_ = np.isin(lb, la)
        if not or_.any(): return A
        d = cKDTree(T[b].reshape(-1, 3)[or_.ravel()]).query(T[b].reshape(-1, 3))[0].reshape(-1, 3); e = d.max(1) < an; r_ = b[e]; B_ = saca(np.isin(np.arange(len(T)), r_)); v = llave.reshape(-1, 3)[r_].ravel(); u, i = np.unique(v, return_inverse=True); nv = np.zeros((len(u), 3)); np.add.at(nv, i, np.repeat(ncara[r_], 3, 0)); nv /= np.maximum(1e-12, np.linalg.norm(nv, axis=1))[:, None]
        B_['T'] = B_['T'] - (nv[i]*(hu_*np.clip(d[e].ravel()/.02, 0, 1))[:, None]).reshape(-1, 3, 3); return {k_: np.concatenate([A[k_], B_[k_]]) for k_ in A}
    MQ, MI = z['MQ'].astype(np.float64), z['MI']; bien = np.abs(T[MI[:, None] + np.arange(32, 36)] - MQ[:, 5, 0][:, None, None]).sum(-1).min(-1).max(-1) < 1e-4; MQ, MI = MQ[bien], MI[bien]; fxt = fx[PZ]; nm_ = RA.index('nunca')
    # nmalla apunta los mechones del ladrón; los del monje son copias de esas mismas caras: se buscan por su punta
    ce = np.round(T.astype(np.float64).reshape(len(T), 9)/1e-5).astype(np.int64); con = np.isin(z['R'], [i for i, x in enumerate(RA) if x.startswith('con_')]); ic = np.nonzero(con)[0]; dic = {tuple(ce[i]): i for i in ic}; MQ2, MI2 = [], []
    for a, i in zip(MQ, MI):
        j = dic.get(tuple(ce[i]))
        if j is not None and j + 36 <= len(T) and (ce[j:j + 36] == ce[i:i + 36]).all(): MQ2.append(a); MI2.append(j)
    MQ, MI = np.array(MQ2), np.array(MI2, int); es_mec = np.zeros(len(T), bool); es_mec[(MI[:, None] + np.arange(36)).ravel()] = True; col36 = Cf[MI[:, None] + np.arange(36)]; ve_m = ve[MI[:, None] + np.arange(36)].any(1); print('mechones', len(MI), 'a la vista', ve_m.sum(), flush=True)
    def baratos(s, nivel):
        i = np.nonzero((z['R'][MI] == RA.index(s)) & ve_m)[0]; i = i[::2] if nivel == 2 else i
        if not len(i): return None
        Q = MQ[i].copy(); sec = ((0, 2, 4, 5), (0, 3, 5), (1, 5))[nivel]; O = []
        if nivel == 2: me = (Q[:, 2, 0] + Q[:, 2, 2])/2; Q[:, 1] = Q[:, 2] + (Q[:, 2] - me[:, None])*.45 + (Q[:, 1].mean(1) - me)[:, None]*.8
        for u, (a, b) in enumerate(zip(sec[:-1], sec[1:])):
            for k0, k1 in (((0, 1), (1, 2), (2, 0)) if nivel == 0 else ((0, 1), (1, 2))):
                if nivel == 0 and k0 == 2 and a == 0: continue
                co = col36[i][:, (min(a, 4)*8 + (0 if k0 == 0 else 2 if k0 == 1 else 5)):][:, 0] if a < 4 else col36[i][:, 32 + min(k0, 2)]; co2 = col36[i][:, min(b - 1, 3)*8 + (0 if k0 == 0 else 2 if k0 == 1 else 5)]; c = (co + co2)/2
                O.append((np.stack([Q[:, a, k0], Q[:, a, k1], Q[:, b, k1]], 1), c))
                if b != 5: O.append((np.stack([Q[:, a, k0], Q[:, b, k1], Q[:, b, k0]], 1), c))
        N_ = Q[:, 2, 1] - Q[:, 2, 3]; R_ = []
        for t, c in O: no = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ce_ = Q[:, 1:5].mean((1, 2)); al_ = ((no*(t.mean(1) - ce_)).sum(1) < 0) if nivel == 0 else ((no*N_).sum(1) < 0); R_.append((np.where(al_[:, None, None], t[:, ::-1], t), c))
        nt = len(R_); v0 = MI[i]*3; return dict(T=np.concatenate([t for t, _ in R_]), C=np.concatenate([c for _, c in R_]), K=np.tile(K[MI[i]], nt), J=np.tile(PZ[MI[i]].astype(int), nt), B=np.repeat(np.tile(B4[v0], (nt, 1)), 3, 0), W=np.repeat(np.tile(W4[v0], (nt, 1)), 3, 0))
    for s, cta in CUENTA[q].items():
        if s not in RA: continue
        q0 = (z['R'] == RA.index(s)) & ~fxt & ~es_mec & (ve | s.endswith(('_epico', '_legendario'))); pelo = s.startswith('con_'); q1 = (z['R'] == RA.index(s)) & ~fxt & ~es_mec & (ve | np.isin(nomb[PZ], pieles)) if pelo else q0; q2 = q1 & ~np.isin(nomb[PZ], ('Corto', 'Marcas', 'Labio')) if pelo else q0; L = [solapa(saca(x), x, a, b) if pelo else saca(x) for x, a, b in ((q0, .045, .0045), (q1, .080, .006), (q2, .120, .008))]; ran = s.split('_')[0] if not pelo else s; nom = s.replace(ran, ran + '_monje', 1)
        for nivel in range(3):
            G_ = aligera(L[nivel], cta[nivel], nivel, corto, s in RANURAS, q == 'ella') if len(L[nivel]['T']) else None; X_ = baratos(s, nivel) if pelo else None
            if G_ is None and X_ is None: continue
            G_ = X_ if G_ is None else G_ if X_ is None else {k_: np.concatenate([G_[k_], X_[k_].astype(G_[k_].dtype)]) for k_ in G_}; pon(f'{nom}_{nivel}', G_)
        print('  %-24s %6d -> %s  (%.0f s)' % (nom, q0.sum(), [cuenta.get(f'{nom}_{v}', 0) for v in range(3)], time.time() - t0), flush=True)
    usa_fx = {h for nom, (TT, fps, P) in H.items() for p in P for h, o in p.items() if h.startswith(G.EFECTOS) and np.max(np.abs(o.get('s', es[hu.index(h)]))) > .03}; vivas = np.array([h.startswith(NO_LLEVA) for h in corto]); q0 = fxt & (z['R'] == RA.index('')) & ~vivas[PZ] & np.isin(nomb[PZ], [h for h in corto if h in usa_fx or h.startswith(('HojaM', 'FulgorM'))]); pon('efectos_monje_0', aligera(saca(q0), 9000, 0, corto))
    puesta_ = lambda v: sum(cuenta.get(f'{x}_{v}', 0) for s in RANURAS for x in (f'{s}_monje', f'con_{s}_monje')); print('la ropa y su pelo', [puesta_(v) for v in range(3)], 'efectos', cuenta['efectos_monje_0'])
    piel = dict(joints=list(range(nh)), inverseBindMatrices=g.dato(ib0.astype(np.float32), 'MAT4', 5126), skeleton=0)
    # ---- animaciones: las que el gato negro ya tiene llevan «_m»; a 60 por segundo van al doble de largo y con «_x2»
    ya = {a['name'].removesuffix('_x2').removesuffix('_loop') for a in g0['animations']}; anims, clips, otras = [], {}, {}; madres = {i for i, x in enumerate(nodos) if x.get('children')}; r00 = [np.array(nodos[i].get('translation', (0, 0, 0)), float) for i in range(nh)]; e00 = [float(nodos[i].get('scale', (1, 1, 1))[0]) for i in range(nh)]; suelto = ('Cola', 'Manto', 'Falda', 'Boca', 'Punta', 'PlumaC', 'Bufanda', 'Bolsa', 'Soga', 'Frasco', 'Aro', 'Bigotes', 'Ala', 'Gorro', 'Cresta')
    for nom, (TT, fps, P) in H.items():
        s = nom.replace('_loop', ''); mio = s + SUF if s in ya else s
        if mio != s: otras[s] = mio
        x2 = fps == 60; dur = TT*(2 if x2 else 1); nk = len(P); ts = np.linspace(0, dur, nk); it = g.dato(ts.astype(np.float32), 'SCALAR', 5126, mm=True); ti = {tuple(range(nk)): it}; ch, sa = [], []; clips[mio] = dict(t=round(TT, 4), x2=x2, bucle='_loop' in nom)
        for i in range(nh):
            h = nj[i]; L = [p.get(h) for p in P]; fx_ = h.startswith(G.EFECTOS)
            if all(o is None for o in L): continue
            r0 = r00[i]; Q = np.array([cuat(np.asarray(o['r'], float)) if o and 'r' in o else (0, 0, 0, 1.0) for o in L])
            for a in range(1, nk):
                if Q[a] @ Q[a - 1] < 0: Q[a] = -Q[a]
            X = np.array([r0 + (np.asarray(o['t'], float) if o and o.get('t') is not None else 0) for o in L]); S_ = np.array([np.asarray(o['s'], float)*np.ones(3) if o and 's' in o else np.ones(3)*e00[i] for o in L])
            if fx_:
                v = S_.max(1) > .012; v[:-1] |= v[1:].copy(); v[1:] |= v[:-1].copy(); de = np.nonzero(v)[0]
                if not len(de): continue
                j_ = [a if v[a] else de[min(np.searchsorted(de, a), len(de) - 1)] for a in range(nk)]; Q, X = Q[j_], X[j_]
            tol = (.020, .005, .020) if fx_ else (.014, .0020, .015) if h.startswith(suelto) else (.0045, .0006, .006) if i in madres else (.010, .0014, .012)
            for via, A_, rep, tp, e in (('rotation', Q, np.array([0, 0, 0, 1.0]), 'VEC4', tol[0]*.5), ('translation', X, r0, 'VEC3', tol[1]), ('scale', S_, np.ones(3)*e00[i], 'VEC3', tol[2])):
                if np.abs(A_ - rep).max() < e: continue
                if np.abs(A_ - A_[0]).max() < e: tt, A_ = g.dato(np.zeros(1, np.float32), 'SCALAR', 5126, mm=True), A_[:1]
                else:
                    u = _claves_utiles(A_, e)
                    if u not in ti: ti[u] = g.dato(ts[list(u)].astype(np.float32), 'SCALAR', 5126, mm=True)
                    tt, A_ = ti[u], A_[list(u)]
                sa.append(dict(input=tt, output=g.dato(A_.astype(np.float32), tp, 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path=via)))
        anims.append(dict(name=mio + ('_loop' if '_loop' in nom else '') + ('_x2' if x2 else ''), channels=ch, samplers=sa))
    carpeta = os.path.join(sal, raza); mb = g.guarda(carpeta + '/monje.glb', dict(asset=dict(version='2.0', generator='monje_juego.py'), scene=0, scenes=[dict(nodes=[0] + list(range(nh, len(nodos))))], nodes=nodos, meshes=mallas, skins=[piel], materials=[dict(name='Facetado', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.8))], animations=anims))
    import monje_sonidos as SO; pre = 'gna_' if q == 'ella' else 'gn_'; nombres = {x.replace('_loop', '') for x in H}
    d = dict(clips=clips, otras=otras, triangulos=[puesta_(v) for v in range(3)], palma=D['palma'], rarezas={a: {str(v): [list(x) for x in t] for v, t in b.items()} for a, b in RAREZAS[q].items()}, sale=json.load(open(f'{DATOS}/sale_{q}.json')), suena={a: [[pre + x[0], *x[1:]] for x in L] for a, L in SO.SUENA.items() if a in nombres},
             con_efectos=sorted({nom.replace('_loop', '') for nom, (TT, fps, P) in H.items() for p in P[::3] for h, o in p.items() if h.startswith(G.EFECTOS) and np.max(np.abs(o.get('s', 0))) > .03}))
    json.dump(d, open(carpeta + '/monje.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(q, 'monje.glb %.1f MB, %d animaciones (%.0f s)' % (mb, len(anims), time.time() - t0)); return carpeta
if __name__ == '__main__':
    a = next((x[4:] for x in sys.argv if x.startswith('--a=')), '/mnt/project-files/gato-negro-monje/juego'); q = [x for x in sys.argv[1:] if not x.startswith('--')][0]; import negro_vivo as G; G.quien(q); c = exporta(q, a)
    import monje_trucos as HE; m = HE.mallas(); m.escribir(c + '/efectos_monje.glb'); print('efectos_monje.glb', os.path.getsize(c + '/efectos_monje.glb')//1024, 'KB')

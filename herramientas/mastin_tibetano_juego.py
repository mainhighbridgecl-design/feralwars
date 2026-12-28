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
import al_juego as A, mastin_tibetano_vivo as G
import maine_coon_juego as EL
from maine_coon_juego import ROL, LUZ, color_final
from aligerar import caras_vistas

MC = G.MC; SAL = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_mastin_tibetano', 'modelo.glb')
# ranura -> triángulos de cada malla (cerca, media, lejos): vestido suma lo mismo que el Maine Coon; con tanto pelo, acá la mitad se va en la melena, que cambia con la armadura
CUENTA = {'': (14800, 6300, 1750), 'armadura': (10600, 4400, 1250), 'pantalones': (3500, 1350, 340), 'zapatos': (1650, 620, 190), 'casco': (1900, 780, 240), 'arma': (3500, 1250, 330),
          'sin_armadura': (12600, 5300, 1500), 'sin_pantalones': (3000, 1250, 340), 'sin_zapatos': (2900, 1050, 260), 'sin_casco': (1900, 780, 220),
          'armadura_epico': (288, 144, 72), 'casco_epico': (288, 144, 60), 'arma_epico': (360, 170, 80), 'armadura_legendario': (2700, 1050, 340), 'casco_legendario': (780, 360, 150), 'zapatos_legendario': (300, 130, 60)}
SUYO = ('Bandera', 'Bolsa', 'HuesoB', 'Llave', 'Farol')                                                                 # no se repinta con la rareza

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
    P.update({f'Aro{i}': 1.05 for i in range(10)}, Lengua2=1.1, Manta=2.9, Bandera=2.2, Puerta=1.35, Farol=1.7, Argolla=1.5, Mandoble=1.25, Llave=1.6, Bolsa=1.5, HuesoB=1.4, OrejaPD=1.35, OrejaPI=1.35, OrejaMD=1.35, OrejaMI=1.35, HombreraD=1.25, HombreraI=1.2, Casco=1.25, **{f'Pluma{i}': .95 for i in range(1, 9)})
    M = {**P, 'Manta': 2.0, 'Arrugas': .8, 'Bandera': 1.6, **{f'Cola{i}': 1.25 for i in range(9)}, **{f'Pluma{i}': 1.35 for i in range(1, 9)}, **{f'Nuca{a}{i}': 1.25 for a in 'AB' for i in range(5)}}
    L = {**P, 'Manta': 1.5, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'Lengua1': .7, 'Lengua2': .7, 'HuesoB': 0, 'Argolla': .6, 'Llave': .6, 'Bolsa': .6, 'Bandera': 1.5, 'OrejaPD': 1.7, 'OrejaPI': 1.7, 'OrejaD': 1.7, 'OrejaI': 1.7, **{f'Cola{i}': 1.3 for i in range(9)}, **{f'Pluma{i}': 1.5 for i in range(1, 9)},
         **{f'{n}{i}': 1.25 for n in ('Gola', 'Gorja') for i in range(8)}, **{f'Aro{i}': 1.4 for i in range(10)}, **{f'Nuca{a}{i}': 1.35 for a in 'AB' for i in range(5)}}
    for l in 'DI': L.update({n + l: 0 for n in ('Comisura', 'Colmillo', 'Feliz', 'Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB')})                     # los ojos de lejos van dibujados aparte
    return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes."""
    la = lambda *n: tuple(q + l for q in n for l in 'DI'); aro = tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + tuple(f'Aro{i}' for i in range(10)) + tuple(f'Nuca{a}{i}' for a in 'AB' for i in range(5)) + ('Lomo0', 'Lomo1', 'Lomo2', 'Copete')
    return {'': aro + tuple(f'Cola{i}' for i in range(9)) + tuple(f'Pluma{i}' for i in range(1, 9)) + la('Muslo', 'Canilla', 'Pie', 'Brazo', 'Antebrazo') + ('Torso', 'Pecho', 'Cadera'), 'armadura': aro + ('Pecho', 'Torso', 'Peto') + la('Brazo', 'Antebrazo'), 'pantalones': tuple(f'Faldon{i}' for i in range(6)) + ('FaldonM', 'Cinto', 'Cadera') + la('Rodillera', 'Muslo'),
            'zapatos': la('Pie', 'Canilla'), 'casco': aro, 'sin_casco': aro, 'sin_armadura': aro + ('Pecho', 'Torso') + la('Hombrera', 'Brazo', 'Antebrazo'), 'sin_pantalones': ('Cadera',) + la('Muslo', 'Canilla') + tuple(f'Faldon{i}' for i in range(6)), 'sin_zapatos': la('Pie', 'Canilla')}

def ejes(m):
    """Los ejes de la cara y el centro de cada palma. Si el modelo vino del horno, hay que armar la cabeza de nuevo para saberlos."""
    if not MC.EJE_OJO or not G.EJE_COM: q = G.Modelo(G.NOMBRE, 5); G.materiales_vivos(q); G.armar(q)
    G0, *_ = G._ejes_arma(); p = G0 - G.MUNECA*np.array([-1.0, 1, 1]); return dict(ojos={l: (c, n, np.array(s, float), u, R) for l, (c, n, s, u, R) in MC.EJE_OJO.items()}, palma={'I': p, 'D': p*np.array([-1.0, 1, 1])})

def a_la_vista(m, guarda, fxs, cache, fresco):
    """Qué caras se ven alguna vez: vestido por un lado, sin nada por el otro, y con la ropa pero sin las manos ocupadas."""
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
    """De lejos los ojos se perdían: van dibujados, el ámbar y la pupila."""
    T = []
    for l, (c0, n0, s0, u0, R0) in EJES.items():
        c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala
        for a_, b_, h_, k_, tono in ((.62, .48, 1.02, 8, (232, 146, 34, 255)), (.27, .34, 1.05, 6, (14, 9, 8, 255))):
            an = np.arange(k_)*2*np.pi/k_ + (np.pi/8 if k_ == 8 else 0); ce = c0 + n0*R0*h_ - u0*R0*.04; bo = ce + np.cos(an)[:, None]*s0*R0*a_ + np.sin(an)[:, None]*u0*R0*b_; ce = ce + n0*R0*.04; tr = np.array([(ce, bo[q], bo[(q + 1) % k_]) for q in range(k_)])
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
            P, N, C, J, R, I = (np.array(x) for x in B[s]); I = I.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(C*255).astype(np.uint8); al0 = c8[:, 3].copy(); c8[:, 3] = al0 - R*4                                                      # el rol, metido en el alfa (de a 4 no se confunde con otro material)
            cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, R)}; pe = {ix[n]: w for n, w in PL[nivel].items() if n in ix}
            if cuenta[nivel] < len(I): p, nr, co, jo, ind = m._aligerar(P, N, c8, J, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, {ix[n] for n in GR.get(s, ()) if n in ix} if nivel == 2 else ())
            else: p, nr, co, jo, ind = P, N, c8, J, I
            if nivel == 2 and s == '': p, nr, co, jo = (np.concatenate(q) for q in zip((p, nr, co, jo), *ojos_lejos(m, ix, e['ojos']))); ind = np.arange(len(p), dtype=np.uint32).reshape(-1, 3)
            uv = np.zeros((len(p), 2), np.float32); cerca = lambda a: cod.get(int(a), (min(cod, key=lambda q: abs(q - int(a))), 0)); al, ro = (np.array(q) for q in zip(*(cerca(a) for a in co[:, 3]))); co = co.copy(); co[:, 3] = al; lum = co[:, :3]/255.0 @ LUZ
            for r in med: k = ro == r; uv[k, 0] = r/8; uv[k, 1] = np.clip(lum[k]/med[r]/2.6, 0, 1)
            mallas.append((f"{s or 'cuerpo'}_{nivel}", p, nr, co, jo, ind, *((uv,) if s in G.RANURAS else ()))); cu.setdefault(s or 'cuerpo', []).append(len(ind))
    print(cu); print('vestido:', [sum(cu[s or 'cuerpo'][k] for s in ('', *G.RANURAS)) for k in range(3)], ' sin nada:', [sum(cu[s or 'cuerpo'][k] for s in ('', 'sin_armadura', 'sin_pantalones', 'sin_zapatos', 'sin_casco')) for k in range(3)])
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
    D_ = dict(escala=esc, hoja=dict(eje=vec(a_), filo=vec(f_), desde=.23*esc, punta=.86*esc), ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in e['ojos'].items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*esc) for l, v in e['palma'].items()},
              apoya=apoyos(), clips={n.replace('_loop', '').replace('_x2', ''): dict(t=round(T/(2 if n.endswith('_x2') else 1), 4), x2=n.endswith('_x2'), bucle='_loop' in n) for n, T, _, _ in m.clips})
    os.makedirs(os.path.dirname(SAL), exist_ok=True); json.dump(D_, open(os.path.join(os.path.dirname(SAL), 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    suelto = ('Cola', 'Pluma', 'Manta', 'Gola', 'Gorja', 'Nuca', 'Aro', 'Lomo', 'Bandera', 'Copete', 'Bolsa', 'HuesoB', 'Llave', 'Borla', 'Farol', 'Argolla', 'Faldon', 'OrejaP', 'Lengua2'); r = m.escribir_juego(SAL, fuera=fuera, fps=None, bajo=0, sueltas=fx, mallas=mallas, ralear=A.fino(m, fxs, suelto)); print(r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0))

if __name__ == '__main__': main()

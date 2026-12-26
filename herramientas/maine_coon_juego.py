"""El Maine Coon jugable, listo para el juego: arte3d/vivos/gato_maine_coon/modelo.glb.

    python3 herramientas/maine_coon_juego.py [--horno=/tmp/gato.pkl]        con --horno guarda lo animado y la próxima vez tarda segundos

Un solo esqueleto con todas las animaciones y una malla por cada cosa que se pone o se saca, así el juego lo viste con lo que el jugador lleva:
    cuerpo                                   siempre
    armadura pantalones zapatos casco arma   lo que está equipado, y sin_<ranura> = el pelo que se ve si no lo está
    <ranura>_epico, <ranura>_legendario      lo que se suma en esas rarezas (cristales, alas, sol)
    furia                                    la melena, la cola y el filo en llamas (Furia del bosque)
    efectos                                  corazones, gotas, zetas, el ovillo...
    var_...                                  lo que se elige al crearlo y cambia la forma: oreja mordida o sana, cicatriz, trenzas; «sin_armadura_cic» y «sin_armadura_lisa» son
                                             el costado con las garras viejas o con su pelo. Cuáles van con cada opción lo dice datos.json (maine_coon_tonos.py: MARCAS y MELENAS)
Cada una viene tres veces, de cerca a lejos: cuerpo_0, cuerpo_1, cuerpo_2. Lo que de lejos no se nota no trae las últimas.
El color de siempre es el de «superior» (acero azul y oro). En lo que se equipa, UV.x dice de qué está hecha cada cara (ROL) y UV.y qué tan clara es:
juego3d/materiales/personaje.gdshader la vuelve a pintar con los colores de cada rareza. En el pelo, los ojos y las almohadillas, UV2 dice de qué es cada
cara (maine_coon_tonos.py): así se pinta con lo que el jugador eligió al crear el personaje. Los colores para elegir van en datos.json.
"""
import colorsys, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, maine_coon_vivo as G, maine_coon_tonos as TN
from aligerar import caras_vistas
from prismas import color8

SAL = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'gato_maine_coon', 'modelo.glb')
ROL = {'acero': 1, 'oro': 2, 'tela': 3, 'cuero': 4, 'hoja': 5, 'filo': 6}
# ranura -> triángulos de cada malla (cerca, media, lejos)
CUENTA = {'': (17500, 7650, 2200), 'armadura': (7900, 3150, 820), 'pantalones': (4700, 1750, 400), 'zapatos': (1150, 460, 170), 'casco': (2250, 930, 260), 'arma': (1700, 620, 200), 'sin_armadura': (6800, 2900, 760), 'sin_pantalones': (5700, 2300, 600), 'sin_zapatos': (1300, 520, 170), 'sin_casco': (2300, 950, 280),
          'var_mordida': (110, 110, 0), 'var_sana': (110, 110, 0), 'var_cicatriz': (124, 0, 0), 'sin_armadura_cic': (220, 0, 0), 'sin_armadura_lisa': (760, 260, 0), 'var_trenzas': (2600, 1000, 280), 'var_trenza_atras': (2000, 800, 250),
          'armadura_epico': (432, 200, 110), 'casco_epico': (180, 90, 50), 'arma_epico': (108, 60, 36), 'armadura_legendario': (2300, 900, 330), 'casco_legendario': (900, 420, 180), 'zapatos_legendario': (252, 120, 60)}
srgb = lambda c: np.where(np.asarray(c, float) <= .0031308, np.asarray(c, float)*12.92, 1.055*np.maximum(np.asarray(c, float), 1e-9)**(1/2.4) - .055)
LUZ = np.array([.30, .59, .11])

def color_final(m, c, mt):
    """El color como queda en el juego (sRGB) y el alfa que dice de qué es: 1 pelo, .8 metal, menos de .55 brilla."""
    q = m.mats[mt]
    if q['emis'] is not None: return srgb(np.array(q['emis'])), min(.54, .4*q['fuerza'])
    return np.clip(np.asarray(color8([(*c, 1.0)])[0][:3], float)/255*srgb(np.array(q['base'])), 0, 1), .8 if q['met'] > .2 else 1.0
def rol(mt, col):
    b, s = (mt.split('|') + [''])[:2]; h, sa, v = colorsys.rgb_to_hsv(*col); h *= 360
    if not s or s.startswith('sin_') or s.endswith(('_epico', '_legendario')): return 0
    if b == 'Hoja': return ROL['hoja']
    if b == 'Filo': return ROL['filo']
    if b == 'Metal': return ROL['acero'] if 185 < h < 260 or sa < .12 else ROL['oro'] if 20 <= h <= 62 else 0
    if b == 'Pelo' and 200 < h < 285 and sa > .2: return ROL['tela']
    if b == 'Pelo' and 8 < h < 34 and v < .52 and sa > .3: return ROL['cuero']
    return 0

def pesos_cara():
    """Lo que hay que cuidar más: la cara manda; lo que se reconoce de lejos (orejas, cola, melena) también."""
    P = {}
    for l in 'DI':
        for n, w in (('Ojo', 2.2), ('Pupila', 2.4), ('PupilaG', 2.0), ('Parpado', 1.9), ('ParpadoB', 1.5), ('Ceja', 1.5), ('Feliz', 1.8), ('Hocico', 1.6), ('Comisura', 2.2), ('Colmillo', 1.6), ('Mejilla', 1.2), ('Rubor', 1.4), ('Bigotes', .75), ('Oreja', 1.35), ('Mano', 1.2), ('Dedos', 1.2), ('Puntas', 1.2), ('Pulgar', 1.2), ('Garra', 1.2)): P[n + l] = w
    return {**P, 'Nariz': 2.0, 'Cabeza': 1.35, 'Mandibula': 1.4, 'Lengua0': 1.1, 'Lengua1': 1.1, 'Dientes': 1.0, 'DientesB': 1.0, 'Arrugas': 1.2, 'Manta': 2.0, 'Trenza0': .8, 'Trenza1': .8, 'Trenza2': .8}
def medio(P):
    """La de en medio es también la del que juega en un celular viejo, que se mira la espalda todo el rato: que la cola y la melena sigan siendo de pelo."""
    Q = {**P, 'OrejaD': 1.9, 'OrejaI': 1.9, 'Manta': 1.9, 'Arrugas': .8}
    for i in range(9): Q[f'Cola{i}'] = 1.55
    for i in range(1, 9): Q[f'ColaE{i}'] = .5
    for a in 'AB':
        for i in range(5): Q[f'Nuca{a}{i}'] = 1.3
    return Q
def lejos(P):
    """De lejos no hay bigotes ni dientes, y se agrandan los que hacen la silueta."""
    Q = {**P, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'Lengua1': .6, 'BigotesD': 0, 'BigotesI': 0, 'RuborD': 0, 'RuborI': 0, 'Copete': 1.5, 'OrejaD': 1.8, 'OrejaI': 1.8, **{n: 0 for n in ('Trenza0', 'Trenza1', 'Trenza2', 'NudoA0', 'NudoA1', 'NudoA', 'NudoB0', 'NudoB1', 'NudoB', 'Cinta', 'Cascabel', 'Sardina', 'Ovillo', 'Bolsa', 'ParpadoD', 'ParpadoI', 'ParpadoBD', 'ParpadoBI', 'FelizD', 'FelizI')}, 'Cabeza': 1.6, 'PupilaD': 0, 'PupilaI': 0, 'PupilaGD': 0, 'PupilaGI': 0, 'HocicoD': 1.9, 'HocicoI': 1.9, 'PieD': 1.7, 'PieI': 1.7, 'GarraD': 1.3, 'GarraI': 1.3}
    for i in range(9): Q[f'Cola{i}'] = 1.45
    for i in range(1, 9): Q[f'ColaE{i}'] = .7
    for n in ('Gola', 'Gorja'):
        for i in range(8): Q[f'{n}{i}'] = 1.25
    for a in 'AB':
        for i in range(5): Q[f'Nuca{a}{i}'] = 1.3
    return Q

def K_esqueleto(m):
    """Los ejes de la cara y el centro de cada palma. Si el modelo vino del horno, hay que armar la cabeza de nuevo para saberlos."""
    if not G.MC.EJE_OJO: q = G.Modelo(G.MC.NOMBRE, 5); G.materiales_vivos(q); G.armar(q)
    L = {}
    for l, (c, n, s, u, R) in G.MC.EJE_OJO.items(): L[l] = (c, n, np.array(s, float), u, R)
    G0, *_ = G._ejes_arma(); W0 = G.MUNECA*np.array([-1.0, 1, 1]); p = G0 - W0; return dict(ojos=L, palma={'I': p, 'D': p*np.array([-1.0, 1, 1])})

def main():
    horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); t0 = time.time(); m = A.cargar(horno, 'maine_coon_vivo'); Z = TN.zonas(m); DZ = {id(f): (z, i) for n, z in Z.items() for i, f in enumerate(m.piezas[n]['caras'])}; fx = G.efectos_de(m); fxs = set(fx)
    fuego = {n for n, *_ in m.extra['fuego']}; van = A.fundir(m, menos=fxs | fuego); print('fundidas', van)
    usa = A.usados(m, fx); print('efectos sin usar', [n for n in fx if not usa[n]]); fuera = [n for n in fx if not usa[n]]; orden = [n for n in m.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}
    # qué caras se ven alguna vez: vestido por un lado y sin nada por el otro
    guarda = {n: m.piezas[n]['caras'] for n in m.orden}; ve = {n: [False]*len(guarda[n]) for n in m.orden}; cache = (horno or '/tmp/x') + '.ve.npy'
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(horno or cache): ve = np.load(cache, allow_pickle=True).item()
    else:
        for va in (lambda s: s == '' or s in G.RANURAS, lambda s: s == '' or (s.startswith('sin_') and s[4:] in G.RANURAS)):
            I_ = {n: [k for k, f in enumerate(guarda[n]) if va(G.ranura_de(f[3]))] for n in m.orden}
            for n in m.orden: m.piezas[n]['caras'] = [guarda[n][k] for k in I_[n]]
            v = caras_vistas(m, fuera=fxs, cada=1.1, n_lados=20)
            for n in m.orden:
                for k, x in zip(I_[n], v[n]): ve[n][k] = ve[n][k] or bool(x)
        for n in m.orden: m.piezas[n]['caras'] = guarda[n]
        np.save(cache, ve, allow_pickle=True)
    print('a la vista: %d de %d caras (%.0f s)' % (sum(sum(v) for v in ve.values()), sum(map(len, ve.values())), time.time() - t0), flush=True)
    # las mallas: por ranura; el alfa lleva el rol mientras se aligera, para no mezclar oro con acero
    B = {}; todo = []
    for n in orden:
        if n in fxs: continue
        for k, f in enumerate(guarda[n]):
            p, nor, c, mt = f; s = G.ranura_de(mt); zo = TN.de_cara(DZ.get(id(f)))
            if not ve[n][k] and not s.endswith(('_epico', '_legendario', '_cic', '_lisa')) and not s.startswith('var_'): continue
            # la mantita, las argollas y las cuentas no cambian de color con la rareza
            col, al = color_final(m, c, mt); r = 0 if n.startswith(('Manta', 'Nudo', 'Trenza', 'Oreja')) else rol(mt, col); p = np.asarray(p, float); ar = np.linalg.norm(np.cross(p[1] - p[0], p[-1] - p[0])); D = B.setdefault(s, [[] for _ in range(8)]); b = len(D[0]); todo.append((r, float(col @ LUZ), ar))
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n]); D[4].append(r); [D[5 + q].append(zo[q]) for q in range(3)]
            for a in range(1, len(p) - 1): B.setdefault(s + '#I', []).append((b, b + a, b + a + 1))
    med = {}
    for r in ROL.values(): q = sorted((l, a) for r_, l, a in todo if r_ == r); w = np.cumsum([a for _, a in q]); med[r] = q[int(np.searchsorted(w, w[-1]/2))][0]
    print('claridad media de cada rol', {k: round(med[r], 3) for k, r in ROL.items()}); P0 = pesos_cara(); PL = [P0, medio(P0), lejos(P0)]; mallas = []; cu = {}
    TOSCAS = {'': tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + tuple(f'Nuca{a}{i}' for a in 'AB' for i in range(5)) + ('PatillaD', 'PatillaI') + tuple(f'Cola{i}' for i in range(9)), 'zapatos': ('PieD', 'PieI', 'CanillaD', 'CanillaI'), 'armadura': ('Pecho', 'Torso', 'HombreraD', 'HombreraI', 'BrazoD', 'BrazoI', 'AntebrazoD'), 'pantalones': tuple(f'Faldon{i}' for i in range(6)) + ('Tabardo', 'Cinto', 'RodilleraD', 'RodilleraI', 'Cadera'), 'sin_armadura': ('Pecho', 'Torso', 'HombreraD', 'HombreraI', 'BrazoD', 'BrazoI', 'AntebrazoD'), 'sin_pantalones': ('Cadera', 'MusloD', 'MusloI', 'CanillaD', 'CanillaI'), 'sin_zapatos': ('PieD', 'PieI')}
    CUIDA = {'sin_armadura': {'Torso': (1.15, 1.2, 1.2)}, 'sin_casco': {'Copete': (1.1, 1.3, 1.6)}}                    # la pechera y el jopo, que es lo que se le ve de frente
    EJES = K_esqueleto(m)['ojos']
    for nivel in range(3):
        for s, cuenta in CUENTA.items():
            if not cuenta[nivel]: continue
            junta = ('', 'var_mordida') if nivel == 2 and s == '' else (s,)          # de lejos la oreja es una sola
            de = np.cumsum([0] + [len(B[q][0]) for q in junta]); indices = np.concatenate([np.array(B[q + '#I'], np.uint32) + k for q, k in zip(junta, de)])
            P, N, C, J, R, *mas = (np.concatenate([np.array(B[q][k]) for q in junta]) for k in range(8)); mas = tuple(mas) if mas[2][:, 0].any() else None; I = indices.astype(np.uint32); P, N = P.astype(np.float32), N.astype(np.float32); c8 = np.round(C*255).astype(np.uint8); esc = {1: 204, 0: 255}; al0 = c8[:, 3].copy(); c8[:, 3] = al0 - R*4                        # el rol, metido en el alfa (de a 4 no se confunde con otro material)
            cod = {(int(a) - int(r)*4): (int(a), int(r)) for a, r in zip(al0, R)}; pe = {ix[n]: w for n, w in {**PL[nivel], **{n: w[nivel] for n, w in CUIDA.get(s, {}).items()}}.items() if n in ix}
            if cuenta[nivel] < len(I): p, nr, co, jo, ind, *zo = m._aligerar(P, N, c8, J, I, cuenta[nivel], pe, (40, 46, 60)[nivel], nivel > 0, {ix[n] for n in TOSCAS.get(s, ()) if n in ix} if nivel == 2 else (), mas); zo = zo[0] if mas else None
            else: p, nr, co, jo, ind, zo = P, N, c8, J, I, mas and mas[1:]
            if nivel == 2 and s == '':                                              # de lejos los ojos se perdían: van dibujados con diez triángulos cada uno
                T = [(p, nr, co, jo, *zo)]
                for l, (c0, n0, s0, u0, R0) in EJES.items():
                    c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala
                    for a_, b_, h_, k_, tono in ((.60, .47, 1.02, 8, (255, 170, 42, 255)), (.17, .42, 1.05, 4, (14, 9, 8, 255))):
                        an = np.arange(k_)*2*np.pi/k_ + (np.pi/8 if k_ == 8 else 0); bo = c0 + n0*R0*h_ + np.cos(an)[:, None]*s0*R0*a_ + np.sin(an)[:, None]*u0*R0*b_; bo = bo - u0*R0*.06; ce = c0 + n0*R0*(h_ + .04) - u0*R0*.06; tr = np.array([(ce, bo[q], bo[(q + 1) % k_]) for q in range(k_)])
                        if np.cross(tr[0, 1] - tr[0, 0], tr[0, 2] - tr[0, 0]) @ n0 < 0: tr = tr[:, ::-1]
                        T.append((tr.reshape(-1, 3).astype(np.float32), np.repeat([n0], 3*k_, 0).astype(np.float32), np.repeat([tono], 3*k_, 0).astype(np.uint8), np.full(3*k_, ix['Cabeza']), *TN.ojo_lejos(3*k_, l, k_ == 8)))
                p, nr, co, jo, *zo = (np.concatenate(q) for q in zip(*T)); ind = np.arange(len(p), dtype=np.uint32).reshape(-1, 3)
            uv = np.zeros((len(p), 2), np.float32); al = np.array([cod.get(int(a), (min(cod, key=lambda q: abs(q - int(a))), 0))[0] for a in co[:, 3]]); ro = np.array([cod.get(int(a), (0, 0))[1] for a in co[:, 3]]); co = co.copy(); co[:, 3] = al; lum = co[:, :3]/255.0 @ LUZ
            for r in ROL.values(): k = ro == r; uv[k, 0] = r/8; uv[k, 1] = np.clip(lum[k]/med[r]/2.6, 0, 1)
            equipo = s in G.RANURAS; mallas.append((f"{s or 'cuerpo'}_{nivel}", p, nr, co, jo, ind, uv if equipo else None, TN.empacar(*zo) if zo else None)); cu.setdefault(s or 'cuerpo', []).append(len(ind))
    print(cu); print('vestido:', [sum(cu[s or 'cuerpo'][k] for s in ('', *G.RANURAS)) for k in range(3)], ' sin nada:', [sum(cu[s or 'cuerpo'][k] for s in ('', 'sin_armadura', 'sin_pantalones', 'sin_zapatos', 'sin_casco')) for k in range(3)])
    # los efectos
    D = [[], [], [], []]; I = []
    for n in orden:
        if n not in fxs: continue
        for p, nor, c, mt in guarda[n]:
            col, al = color_final(m, c, mt); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n])
            for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
    q = (np.array(D[0], np.float32), np.array(D[1], np.float32), np.round(np.array(D[2])*255).astype(np.uint8), np.array(D[3]), np.array(I, np.uint32)); mallas.append(('efectos_0', *m._aligerar(*q, 5200, {ix['OvilloG']: 1.0, **{ix[n]: 1.6 for n in orden if n.startswith(('Nota', 'Zeta', 'Corazon', 'Vena', 'Admira'))}}, 46)))
    # el fuego: UV = (altura en la llama, cuánto se aparta del medio), UV2 = (capa, momento)
    F = m.extra['fuego']; P = np.array([f[1] for f in F]).reshape(-1, 3); n_ = np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3]); n_ /= np.maximum(1e-9, np.linalg.norm(n_, axis=1))[:, None]; tono = np.array([(255, 74, 10, 255), (255, 158, 22, 255), (255, 232, 120, 255)], np.uint8)
    mallas.append(('furia_0', P.astype(np.float32), np.repeat(n_, 3, 0).astype(np.float32), np.repeat(tono[[f[3] for f in F]], 3, 0), np.repeat([ix[f[0]] for f in F], 3), np.arange(len(P), dtype=np.uint32).reshape(-1, 3), np.array([f[2] for f in F]).reshape(-1, 2).astype(np.float32), np.repeat([[f[3], f[4]] for f in F], 3, 0).astype(np.float32)))
    # Godot importa a 30 cuadros por segundo: lo que va horneado a 60 (los golpes) se guarda al doble de largo y el juego lo pasa al doble de velocidad
    m.clips = [(n + '_x2', T*2, (lambda t, p=p: p(t/2)), 30) if f == 60 else (n, T, p, f) for n, T, p, f in m.clips]
    # lo que el juego necesita saber del modelo (los huesos descansan sin girar: sus ejes son los del modelo)
    e = K_esqueleto(m); _, a_, f_, _ = G._ejes_arma(); vec = lambda v: [round(float(x), 5) for x in v]; D_ = dict(escala=m.escala, hoja=dict(eje=vec(a_), filo=vec(f_), desde=.42*m.escala, punta=1.80*m.escala), ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in e['ojos'].items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*m.escala) for l, v in e['palma'].items()},
              tonos=TN.para_el_juego(float(srgb(np.array(m.mats['Pelo']['base']))[0])),
              clips={n.replace('_loop', '').replace('_x2', ''): dict(t=round(T/(2 if n.endswith('_x2') else 1), 4), x2=n.endswith('_x2'), bucle='_loop' in n) for n, T, _, _ in m.clips})
    os.makedirs(os.path.dirname(SAL), exist_ok=True); json.dump(D_, open(os.path.join(os.path.dirname(SAL), 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    suelto = ('Cola', 'Manta', 'Gola', 'Gorja', 'Nuca', 'Patilla', 'Nudo', 'Trenza', 'Cinta', 'Cascabel', 'Copete', 'Ovillo', 'Bolsa', 'Sardina', 'Faldon', 'Tabardo'); r = m.escribir_juego(SAL, fuera=fuera, fps=None, bajo=0, sueltas=fx, mallas=mallas, ralear=A.fino(m, fxs, suelto)); print(r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0))

if __name__ == '__main__': main()

"""El Labrador jugable (corazón de luna), listo para el juego: arte3d/vivos/perro_labrador/.

    python3 herramientas/labrador_luna_juego.py [--horno=/tmp/lab.pkl]        con --horno guarda lo animado y la próxima vez tarda poco. Para rehacerlo, se borra ese archivo

    modelo.glb       su cuerpo, los ojos, la ropa y el báculo del Brujo (su clase de siempre) y las animaciones de todos: gestos, caminar, recibir golpes...
    chaman.glb       la máscara, el tambor, el taparrabo y el bastón de raíz, con sus animaciones. Mismo esqueleto: personaje_vivo.gd se lo suma cuando es de esa clase
    rastreador.glb   lo mismo del Rastreador, con sus tres armas: el trabuco, las bizcocheras y el largo
    datos.json       medidas, y los colores de cada clase en cada rareza («rampas»: las fases de la luna)

El camino es el del Golden (golden_retriever_juego.py, en una copia privada).
"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, labrador_luna_vivo as G, labrador_luna_ropa as RO, labrador_luna_adornos as AD, labrador_luna_clips as C
from labrador_luna_copias import copia, COPIAS
from prismas import color8
J = copia('golden_retriever_juego', golden_retriever_vivo=G, golden_retriever_ropa=RO, golden_retriever_adornos=AD, golden_retriever_copias=COPIAS)
EL = J.EL; CARPETA = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_labrador'); OJOS, RAREZAS, TONOS = J.OJOS, J.RAREZAS, 5; ARCHIVO = dict(brujo='modelo', chaman='chaman', rastreador='rastreador'); r_ = G.en_ranura
# clase -> familia: cuántos tonos trae, del más claro al más oscuro. El rol es su lugar, desde 1
FAMILIAS = {'brujo': dict(E=5, T=4, R=4, O=4, P=3, A=5, LU=4, M=5), 'chaman': dict(E=5, T=4, R=4, M=5, S=4, O=4, L=4, P=3), 'rastreador': dict(E=5, T=4, R=4, M=5, L=4, A=5, O=4, P=3)}
# ranura -> triángulos de cada malla (cerca, media, lejos)
def adornos_de(c): return {r_('armadura', c) + '_epico': (300, 150, 80), r_('casco', c) + '_epico': (200, 100, 50), r_('arma', c) + '_epico': (280, 140, 70), r_('armadura', c) + '_legendario': (1900, 760, 240), r_('zapatos', c) + '_legendario': (560, 220, 80), r_('arma', c) + '_legendario': (300, 130, 50)}
BASE = {'': (15400, 6400, 1800), OJOS: (2000, 860, 0), 'sin_armadura': (8000, 3300, 860), 'sin_pantalones': (3000, 1250, 340), 'sin_zapatos': (2300, 880, 200), 'sin_casco': (1100, 440, 130)}
CUENTA = {'brujo': {'armadura': (7400, 3000, 760), 'pantalones': (5200, 2100, 520), 'zapatos': (1900, 720, 170), 'casco': (3000, 1200, 320), 'arma': (3000, 1150, 320), **adornos_de('brujo')},
          'chaman': {'armadura_chaman': (10400, 4200, 1050), 'pantalones_chaman': (5600, 2200, 520), 'zapatos_chaman': (2700, 1000, 220), 'casco_chaman': (2600, 1040, 290), 'arma_chaman': (2500, 980, 290), **adornos_de('chaman')},
          'rastreador': {'armadura_rastreador': (10200, 4100, 1020), 'pantalones_rastreador': (4300, 1700, 420), 'zapatos_rastreador': (1600, 600, 140), 'casco_rastreador': (2100, 840, 230), 'arma_rastreador': (2700, 1040, 290), 'arma_rastreador_pistolas': (3200, 1200, 300), 'arma_rastreador_rifle': (2300, 880, 250),
                         **{f'arma_rastreador{k}_{q}': (240, 120, 50) for k in G.ARMAS_R[1:] for q in ('epico', 'legendario')}, **adornos_de('rastreador')}}
QUEDAN = ('Cadera', 'Torso', 'Cuello', 'Cabeza', 'Mandoble', 'ManoD', 'ManoI', 'Escopeta', 'PistolaD', 'PistolaI', 'MusloD', 'MusloI', 'Libro', 'Ollita', 'Casco', 'LunaH', 'MigasH', 'Mandibula')      # huesos que el juego busca por su nombre
SUELTO = ('Cola', 'Gola', 'Gorja', 'Falda', 'Manta', 'Copete', 'NucaP', 'Punta0', 'Punta1', 'Punta2', 'Libro', 'Ollita', 'Calabacin', 'Saquito', 'Farol', 'HuesoC', 'Dije', 'PanueloP', 'PanueloN', 'Plumas', 'Tambor', 'Hueso', 'OrejaP', 'OrejaM', 'Lengua2')
color_final = J.color_final
def suyo(c, k=''): return {r_(r, c) + (k if r == 'arma' else '') for r in G.RANURAS}

# ------------------------------------------------------------------------------ las rarezas
def rampas():
    """{clase: {rareza: los 40 colores: ocho familias de cinco tonos}}, como quedan en el juego."""
    L = {}; srgb = EL.srgb; fin = lambda T: [[round(float(x), 4) for x in np.asarray(color8([(*q, 1.0)])[0][:3], float)/255*srgb(np.array([.57]*3))] for q in T]
    for c in G.CLASES:
        for r in RAREZAS:
            RO.pal(r, c); q = []
            for f, n in FAMILIAS[c].items(): T = np.array([getattr(RO, f'{f}{i}') for i in range(n)], float); q += fin(np.stack([np.interp(np.linspace(0, n - 1, TONOS), np.arange(n), T[:, k]) for k in range(3)], 1))
            L.setdefault(c, {})[r] = q
    RO.pal(); return L
def marcas():
    """Armado con la paleta de marcas: cada color dice (qué tan oscuro, de qué familia, 1), a la mitad para que el tono al azar no lo sature. Las familias que no van quedan con su color."""
    pal = RO.pal
    def pinta(r='superior', clase='brujo'):
        pal(r, clase)
        for k, (f, n) in enumerate(FAMILIAS[clase].items()):
            for i in range(n):
                x = .5*np.array([i/(n - 1), (k + 1)/10, 1.0]); setattr(RO, f'{f}{i}', x)
                if f == 'E': setattr(RO.GR, f'E{i}', x)
    RO.pal = pinta
    try: q = G.construir(False, luz_=0)
    finally: RO.pal = pal; pal()
    return q
def roles(m):
    """{cara: (familia, tono)}. El pelo y el hueso que se parecen por casualidad a una marca (si armado con marcas salen del mismo color, no cambian con la rareza) quedan fijos."""
    q = marcas(); R = {}; mal = []; tot = {}; uno = lambda v: v/max(1e-6, float(np.linalg.norm(v)))
    for n in m.orden:
        a, b = m.piezas[n]['caras'], q.piezas[n]['caras']
        if len(a) != len(b): mal.append(n); continue
        for f, g in zip(a, b):
            r = G.ranura_de(f[3]); c, o = np.asarray(g[2], float), np.asarray(f[2], float)
            if not r or r.startswith(('sin_', 'var_')) or r.endswith(('_epico', '_legendario')): continue
            if c[2] < .04 or np.linalg.norm(uno(c) - uno(o)) < .030: tot['fijo'] = tot.get('fijo', 0) + 1; continue
            t, k = c[0]/c[2], c[1]/c[2]*10; ro = int(round(k))
            if abs(k - ro) > .14 or not 1 <= ro <= 8 or not -.03 <= t <= 1.03 or c[2] > .90: tot['mezcla'] = tot.get('mezcla', 0) + 1; continue
            R[id(f)] = (ro, float(np.clip(t, 0, 1))); tot[ro] = tot.get(ro, 0) + 1
    print('familias', tot, 'no calzan', mal); return R

# ------------------------------------------------------------------------------ qué se cuida
la = lambda w, *n: {q + l: w for q in n for l in 'DI'}
def pesos():
    """La cara y lo que hace su silueta (orejas, cuello, la cola de nutria), y lo que se reconoce de cada clase: el sombrero mordido, la luna de la capa, la máscara, el tambor, el hueso."""
    P = {k: v for k, v in EL.pesos_cara().items() if not k.startswith(('Trenza', 'Rubor', 'Mejilla'))}; cola = lambda w: {**{f'Cola{i}': w for i in range(9)}, 'ColaM': w}; aro = lambda w: {f'{n}{i}': w for n in ('Gola', 'Gorja') for i in range(8)}
    P.update({**la(1.5, 'OrejaM'), **la(1.8, 'Sueno'), **la(1.25, 'Hombrera', 'Bota'), **la(1.0, 'Rubor'), **la(1.4, 'Pie')}, RelameD=1.2, RelameI=1.2, Lengua2=1.2, Casco=1.5, ConoM=1.3, LunaCapa=1.9, RuedoLuna=1.6, Capa=1.3, Toga=1.2, Faldon=1.3, Esclavina=1.1, Solapas=1.2, Libro=1.3, Ollita=1.3, Tambor=1.7, Panos=1.6, Collar=1.5, Correa=1.1, Plumas=1.4, Calabacin=1.1, Saquito=1.1, SaquitoR=1.1, Camisa=1.3, Chaleco=1.2, Bolsillos=.8, Panuelo=1.8, Hueso=1.5, Farol=1.2, Mandoble=1.5, Escopeta=1.5, PistolaD=1.5, PistolaI=1.5, Cinto=1.0, HuesoC=1.2, **la(1.0, 'Dije', 'DijeC'))
    M = {**P, 'Arrugas': .8, **la(1.9, 'OrejaM'), **cola(1.35), 'Bolsillos': .6}
    L = {**P, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'RelameD': 0, 'RelameI': 0, 'Lengua1': .8, 'Lengua2': .9, 'BigotesD': 0, 'BigotesI': 0, 'Bolsillos': .4, 'Collar': 1.0, **la(1.9, 'OrejaM'), **la(0, 'Dije', 'DijeC', 'Rubor'), 'Cabeza': 1.7, 'Copete': 1.2, 'Nariz': 2.2, 'HocicoD': 1.8, 'HocicoI': 1.8, 'LunaCapa': 2.0, 'Casco': 1.7, **cola(1.4), **aro(1.2), **la(.9, 'Garra'), **la(0, 'Dedos', 'Puntas', 'Pulgar', 'Comisura', 'Colmillo', 'Feliz', 'Sueno', 'Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB')}
    return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes."""
    q = lambda *n: tuple(x + l for x in n for l in 'DI'); aro = tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + ('Copete', 'NucaP', 'Gorguera'); pi = ('Cadera',) + q('Muslo', 'Canilla')
    D = {'': aro + tuple(f'Cola{i}' for i in range(9)) + ('ColaM',) + q('Pie', 'OrejaM'), 'sin_armadura': aro + ('Pecho', 'Torso') + q('Hombrera', 'Brazo'), 'sin_pantalones': pi, 'sin_zapatos': q('Pie', 'Canilla', 'Garra'), 'sin_casco': aro}
    for c in G.CLASES: D.update({r_('armadura', c): aro + ('Pecho', 'Torso') + q('Hombrera', 'Brazo', 'Antebrazo'), r_('pantalones', c): pi + ('Cinto', 'Panos'), r_('zapatos', c): q('Pie', 'Canilla')})
    return D
def huesos(m):
    """El esqueleto de las animaciones, cuando el modelo viene del horno. Se mide con los pivotes sin agrandar."""
    if 'e' in C.E_: return
    for q in m.piezas.values(): q['pivote'] = np.asarray(q['pivote'], float)/m.escala
    C.preparar(m, G)
    for q in m.piezas.values(): q['pivote'] = q['pivote']*m.escala
def ejes(): G0, *_ = G._ejes_arma(); p = G0 - G.MUNECA*np.array([-1.0, 1, 1]); return dict(ojos={l: (c, n, np.array(s, float), u, R) for l, (c, n, s, u, R) in G.EJE_OJO.items()}, palma={'I': p, 'D': p*np.array([-1.0, 1, 1])})
def apoyos(L_, tol=.05):
    """Cuánto lleva cada mano apoyada en el báculo plantado, en los gestos: {clip: [[segundo, izquierda, derecha]...]}. Sin báculo, el juego cuelga ese brazo como en Libre (personaje_vivo.gd, _soltar_brazos)."""
    su = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1)); sal = {}
    def en_vara(p, h):
        q = np.asarray(p['espL'], float)
        if q[0] < .02: return 0.0
        a = q[4:7]/max(1e-6, np.linalg.norm(q[4:7])); v = np.asarray(h[:3], float) - q[1:4]; return float(np.clip(q[0], 0, 1)*su(1.35 - np.linalg.norm(v - a*(v @ a))/.17))
    for n, T, f, fx, fps, u in L_:
        n = n.replace('_loop', '')
        if n in ('Idle', 'Herido') or C.clase_de(n) != 'brujo': continue
        ts = np.arange(int(round(T*30)) + 1)/30; V_ = []
        for t in ts: p = f(min(float(t), T)); V_.append((t, en_vara(p, p['manoD']), en_vara(p, p['manoI'])))
        V_ = np.array(V_)
        if V_[:, 1:].max() < .03: continue
        def ralea(a, b):
            if b - a < 2: return [a]
            k = (V_[a:b + 1, 0] - V_[a, 0])/(V_[b, 0] - V_[a, 0]); e = np.abs(V_[a:b + 1, 1:] - (V_[a, 1:] + (V_[b, 1:] - V_[a, 1:])*k[:, None])).max(1); j = int(e.argmax()); return [a] if e[j] < tol else ralea(a, a + j) + ralea(a + j, b)
        sal[n] = [[round(float(x), 3) for x in V_[j]] for j in ralea(0, len(V_) - 1) + [len(V_) - 1]]
    return sal
def bocas(esc):
    """La boca de cada cañón: su hueso, y dónde está respecto de él."""
    a, up = np.asarray(G._ejes_arma()[1], float), np.asarray(G._mira_e(), float); r = lambda v: [round(float(x)*esc, 5) for x in v]; P = {'': ['Escopeta', r((a*.95 + up*.050)*G.K_TRABUCO)], 'rifle': ['Escopeta', r((a*1.23 + up*.052)*G.K_RIFLE)]}
    for l in 'DI': u, w = G.ejes_pistola(l); P[l] = ['Pistola' + l, r((np.asarray(u)*.35 + np.asarray(w)*.128)*G.K_PISTOLA)]
    return P

def main():
    horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); t0 = time.time(); m = A.cargar(horno, 'labrador_luna_vivo'); G.despierta(m); huesos(m); G.GV.EFECTOS = AD.EFECTOS; G.GV.LUCES_ = G.LUCES_; fx = G.efectos_de(m); fxs = set(fx); L_ = C.clips(C.E_['nuevo'], G); GR_ = {c: {q[0] for q in m.clips if C.clase_de(q[0]) == c} for c in ('chaman', 'rastreador')}; GR_[''] = {q[0] for q in m.clips} - GR_['chaman'] - GR_['rastreador']
    TR = roles(m); print('roles %.0f s' % (time.time() - t0), flush=True); mejor = horno or '/tmp/labrador'
    print('fundidas', A.fundir(m, menos=fxs | set(QUEDAN))); usa = A.usados(m, fx); fuera = [n for n in fx if not usa[n]]; print('efectos sin usar', fuera, '%.0f s' % (time.time() - t0), flush=True)
    orden = [n for n in m.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; guarda = {n: m.piezas[n]['caras'] for n in m.orden}
    ve = J.a_la_vista(m, guarda, fxs, GR_, mejor + '.ve.npy', os.path.getmtime(horno) if horno and os.path.exists(horno) else time.time()); print('a la vista: %d de %d caras (%.0f s)' % (sum(sum(v) for v in ve.values()), sum(map(len, ve.values())), time.time() - t0), flush=True)
    RAM = rampas(); B = {}                                                                                                # las mallas: por ranura; el alfa lleva la familia mientras se aligera, para no mezclar bronce con fierro
    for n in orden:
        if n in fxs: continue
        for k, f in enumerate(guarda[n]):
            p, nor, c, mt = f; s = G.ranura_de(mt)
            if not ve[n][k] and not s.endswith(('_epico', '_legendario')): continue
            col, al = color_final(m, c, mt); r, t = TR.get(id(f), (0, 0.0))
            if r and al < .55: q = np.array(RAM[next((x for x in G.CLASES if x in s), 'brujo')]['superior'][(r - 1)*TONOS:r*TONOS]); col = np.array([np.interp(t*(TONOS - 1), np.arange(TONOS), q[:, j]) for j in range(3)])*(1.12 if mt.split('|')[0] == 'Queso' else 1.0)      # la luna brilla con el color de su familia: con el del material quedaba gris
            p = np.asarray(p, float); D = B.setdefault(s, [[] for _ in range(7)]); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n]); D[4].append(r); D[6].append(t)
            for a in range(1, len(p) - 1): D[5].append((b, b + a, b + a + 1))
    print('caras a la vista por ranura', {s or 'cuerpo': len(D[5]) for s, D in B.items()}); PL = pesos(); GR = pelo_grueso(); MA = {c: [] for c in G.CLASES}; cu = {}; e = ejes(); ropa = {r_(r, c) for r in G.RANURAS for c in G.CLASES} | {'arma_rastreador' + k for k in G.ARMAS_R}
    from scipy.spatial import cKDTree
    for clase in G.CLASES:
        for nivel in range(3):
            for s, cuenta in {**(BASE if clase == 'brujo' else {}), **CUENTA[clase]}.items():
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
                if nivel == 2 and s == '': lj = [np.concatenate(q) for q in zip(*J.ojos_lejos(m, ix, e['ojos']))]; MA[clase].append(('ojos_siempre_2', *lj, np.arange(len(lj[0]), dtype=np.uint32).reshape(-1, 3)))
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
    for c in G.CLASES: print('vestido de', c, [sum(cu[s][k] for s in ('cuerpo', OJOS, *suyo(c)) if s in cu and k < len(cu[s])) for k in range(3)])
    D = [[], [], [], []]; I = []                                                                                         # los efectos: los de todos van en modelo.glb
    for n in orden:
        if n not in fxs: continue
        for p, nor, c, mt in guarda[n]:
            col, al = color_final(m, c, mt); b = len(D[0])
            for x in p: D[0].append(x); D[1].append(nor); D[2].append((*col, al)); D[3].append(ix[n])
            for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
    q = (np.array(D[0], np.float32), np.array(D[1], np.float32), np.round(np.array(D[2])*255).astype(np.uint8), np.array(D[3]), np.array(I, np.uint32)); print('efectos', len(I)); MA['brujo'].append(('efectos_0', *m._aligerar(*q, 9500, {ix[n]: 1.6 for n in orden if n.startswith(('Nota', 'Zeta', 'Corazon', 'Vena', 'Admira', 'PerritoF', 'OjoF', 'HuesoF', 'LunaG', 'LibroG', 'LupaG', 'Sombrita'))}, 46)))
    # Godot importa a 30 cuadros por segundo: lo que va horneado a 60 (los golpes) se guarda al doble de largo y el juego lo pasa al doble de velocidad
    invis = {}
    for c in ('chaman', 'rastreador'):                                                                                    # lo que esa clase no lleva puesto no se mueve en sus animaciones
        va = {'', OJOS} | {'sin_' + r for r in G.RANURAS} | set(CUENTA[c]); hay = {n for n in orden if n in fxs or n in QUEDAN or any(G.ranura_de(f[3]) in va for f in guarda[n])}
        for n in list(hay):
            while n: hay.add(n); n = m.piezas[n]['padre']
        for b, f_ in m.blandas.items():
            if b in ix and b in hay: hay |= set(f_(np.zeros((1, 3)) + np.asarray(m.piezas[b]['pivote'])/m.escala)[0])
        invis[c] = [n for n in orden if n not in hay]; print('sin mover en', c, len(invis[c]))
    def ajusta(q, sin=()):
        n, T, p, f = q; g = (lambda t: p(t/2)) if f == 60 else p; h = (lambda t: {k: v for k, v in g(t).items() if k not in sin}) if sin else g; return (n + '_x2', T*2, h, 30) if f == 60 else (n, T, h, f)
    por = {c: [ajusta(q, set(invis.get(c, ()))) for q in m.clips if C.clase_de(q[0]) == c] for c in G.CLASES}; a_ = G._ejes_arma(); vec = lambda v: [round(float(x), 5) for x in v]; esc = m.escala; hoja = lambda desde, punta: dict(eje=vec(a_[1]), filo=vec(a_[2]), desde=desde*esc, punta=punta*esc); p0 = [(n.replace('_loop', ''), f(0.0)) for n, T, f, fx_, fps, u in L_]
    D_ = dict(escala=esc, de_siempre='brujo', hoja=hoja(.60, 1.40), hojas=dict(chaman=hoja(.50, 1.06), rastreador=hoja(-.50, 1.05)), ojos={l: dict(n=vec(q[1]), lado=vec(q[2]), arriba=vec(q[3])) for l, q in e['ojos'].items()}, comisura={l: vec(v) for l, v in G.EJE_COM.items()}, palma={l: vec(v*esc) for l, v in e['palma'].items()}, rampas=rampas(), apoya=apoyos(L_), bocas=bocas(esc),
              clavado=[n for n, p in p0 if p['espL'][0] > .5], enfundado=[n for n, p in p0 if min(p['pis']) > .5], clips={q[0].replace('_loop', '').replace('_x2', ''): dict(t=round(q[1]/(2 if q[0].endswith('_x2') else 1), 4), x2=q[0].endswith('_x2'), bucle='_loop' in q[0]) for c in por for q in por[c]})
    os.makedirs(CARPETA, exist_ok=True); json.dump(D_, open(os.path.join(CARPETA, 'datos.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    for c in G.CLASES: m.clips = por[c]; r = m.escribir_juego(os.path.join(CARPETA, ARCHIVO[c] + '.glb'), fuera=fuera, fps=None, bajo=0, sueltas=fx, mallas=MA[c], ralear=A.fino(m, fxs, SUELTO)); print(c, r['huesos'], 'huesos', r['clips'], 'animaciones', r['kb'], 'KB', '%.0f s' % (time.time() - t0), flush=True)

if __name__ == '__main__': main(); import ojos_al_juego; ojos_al_juego.pasa('perro_labrador')      # sus ojos, y los otros cinco para elegir: ojos.glb y «tonos» en datos.json

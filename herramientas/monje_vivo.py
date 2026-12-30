"""El gato negro monje: la segunda clase del mismo gato. Se arma encima del ladrón ya armado (negro_vivo.py), con sus mismos huesos.

    import monje_vivo as MJ, negro_vivo as G; G.quien('ella'); m = G.construir(...)  →  MJ.agrega(m)     (o MJ.armar(m) desde cero)

Sus ranuras son las del ladrón con «_monje» al final (casco_monje, arma_monje, armadura_monje_epico...), y las piezas nuevas empiezan con «Mj». Nada del ladrón se toca.
"""
import sys, numpy as np
import negro_vivo as G, monje_ropa as Q, esfinge_vivo as EV, esfinge_cuerpo as C, esfinge_ropa as R, esfinge2_ropa as R2, negro_ropa as T, mau_pelo as MP
from scipy.spatial import cKDTree
from prismas import *
NOMBRE, S, RANURAS = G.NOMBRE, G.S, G.RANURAS
def rellena(m, E):
    v = G.viste
    with Q.tonos():
        v(m, 'zapatos_monje', Q.zapatos, m, E); v(m, 'pantalones_monje', Q.pantalones, m, E); v(m, 'armadura_monje', Q.armadura, m, E); v(m, 'casco_monje', Q.casco, m, E); v(m, 'arma_monje', Q.punos, m, E); Q.epico(m, E, v); Q.legendario(m, E, v); v(m, 'efectos_monje', Q.efectos, m)
def agrega(m):
    """Arma la ropa del monje en un modelo aparte que comparte huesos y la pasa a m con el nombre cambiado."""
    Q.materiales(m); k = m.escala; assert abs(k - 1) < 1e-9, 'antes de achicar'; E = C.Postura0(m); R2.colores(); R2._cin.clear(); viejas = dict(EV.MALLAS); m2 = Modelo(NOMBRE, 11); m2.mats = m.mats; fijas = {}
    for n in m.orden:
        q = m.piezas[n]; m2.piezas[n] = dict(q); fijas[n] = len(q['caras']); m2.orden.append(n)
        m2.piezas[n]['caras'] = list(q['caras'])
    # los nombres que el monje repite: su versión se arma en una pieza prestada
    usa = ('Manga', 'Venda', 'Collar', 'Petalos', 'Mono', 'Tunica', 'Faja', 'Cinta', 'Campana', 'Rollo', 'Aros', 'Brazal', 'Halo'); fuera = [n for n in m2.orden if m.piezas[n]['caras'] and n.startswith(usa) and not any(p['padre'] == n for p in m.piezas.values())]
    for n in fuera: del m2.piezas[n]; m2.orden.remove(n)
    m2.blandas = {n: f for n, f in m.blandas.items() if n not in fuera}; b0 = set(m2.blandas)
    rellena(m2, E); nuevas = []
    for n in m2.orden:
        q = m2.piezas[n]
        if n in fijas and n not in fuera:
            c = q['caras'][fijas[n]:]
            if c: raise SystemExit(f'el monje le dibujó encima a {n}')
            continue
        x = 'Mj' + n; m.piezas[x] = q; q['caras'] = q['caras']; m.orden.append(x); nuevas.append(x)
        if n in m2.blandas: m.blandas[x] = m2.blandas[n]
    for x in nuevas:
        p = m.piezas[x]['padre']
        if 'Mj' + str(p) in nuevas: m.piezas[x]['padre'] = 'Mj' + p
        if p is None: raise SystemExit('sin madre: ' + x)
    EV.MALLAS.update(viejas); return nuevas + pelo(m, nuevas)
def puntos(L, paso=.014):
    P = []
    for c in L:
        for a in range(1, len(c) - 1):
            t = c[[0, a, a + 1]]; k = max(1, int(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1]))/paso)); i, j = np.array([(i, j) for i in range(k + 1) for j in range(k + 1 - i)]).T; P.append(t[0] + (t[1] - t[0])*i[:, None]/k + (t[2] - t[0])*j[:, None]/k)
    return np.concatenate(P)
def pelo(m, nuevas, margen=.020):
    """El pelo y la piel que la ropa del ladrón tapaba y la del monje deja a la vista: «con_<ranura>_monje». El cuerpo del juego es el mismo, así que acá va solo la copia de esas caras."""
    ropa = {}; hechas = []
    for x in nuevas:
        for c in m.piezas[x]['caras']:
            r = G.ranura_de(c[3])
            if r in ('armadura_monje', 'pantalones_monje', 'zapatos_monje', 'casco_monje') and m.piezas[x]['escala'] > .5: ropa.setdefault(r[:-6], []).append(c[0])
    A = {r: cKDTree(puntos(L)) for r, L in ropa.items()}; T_ = {n: {} for n in m.orden}; toca = {}; quita = {r: [] for r in RANURAS}; deja = {r: [] for r in RANURAS}
    def copia(pz, caras, r):
        x = 'MjP' + pz
        if x not in m.piezas:
            q = m.piezas[pz]; m.pieza(x, q['pivote'].copy(), q['padre'] or NOMBRE)
            if pz in m.blandas: m.blandas[x] = m.blandas[pz]
            elif not (q['padre'] is None or m.piezas[pz]['caras'] is None): m.piezas[x]['padre'] = pz; hechas.append(x) if x not in hechas else None; 
            if x not in hechas: hechas.append(x)
        for c in caras: b = c[3].split('|')[0]; mt = f'{b}|con_{r}_monje'; m.mats.setdefault(mt, m.mats[b]); m.piezas[x]['caras'].append([c[0].copy(), c[1].copy(), c[2].copy(), mt])
    mech = {}
    for q in MP.REG:
        ds = {r: float(a.query(q['V'][4:])[0].min()) for r, a in A.items()}; k = min(ds, key=ds.get)
        if not q['r']:
            if ds[k] < margen: toca[(q['pz'], k)] = toca.get((q['pz'], k), 0) + 1
            continue
        if not q['r'].startswith('sin_'): continue
        r = q['r'][4:]; mech.setdefault(q['pz'], set()).update(range(q['n0'], q['n1']))
        if ds[k] < margen: quita[r].append(q['P'])
        else: deja[r].append(q['P']); copia(q['pz'], m.piezas[q['pz']]['caras'][q['n0']:q['n1']], r)
    for n in list(m.orden):
        if n.startswith('Mj'): continue
        for r in RANURAS:
            L = [c for i, c in enumerate(m.piezas[n]['caras']) if G.ranura_de(c[3]) == 'sin_' + r and i not in mech.get(n, ())]
            if L: copia(n, L, r)
    for r in RANURAS:                                                                                                     # donde el mechón cede, el pelo corto
        if not quita[r]: continue
        a, b = cKDTree(np.array(quita[r])), cKDTree(np.array(deja[r])) if deja[r] else None; L = m.piezas['Corto']['caras']
        for i in range(0, len(L), 6):
            c = L[i:i + 6]
            if G.ranura_de(c[0][3]) != 'con_' + r: continue
            p = c[0][0].mean(0)
            if a.query(p)[0] < .075 and (b is None or b.query(p)[0] > .030) and min(float(t.query(p)[0]) for t in A.values()) > .010: copia('Corto', c, r)
    print('pelo del monje: vuelven', {r: len(v) for r, v in deja.items() if v}, 'ceden', {r: len(v) for r, v in quita.items() if v}, 'de los fijos tocan', toca, flush=True); return hechas
def mapa(puesto): return {f'{r}_monje': q for r, q in puesto.items()}
def se_ven(puesto, forma=None): return {''} | (G.formas() if forma is None else set(forma)) | {'sin_' + r for r in RANURAS if r not in puesto} | {f'con_{r}_monje' for r in puesto} | {f'{r}_monje' for r in puesto} | {f'{r}_monje_{q}' for r, q in puesto.items()}

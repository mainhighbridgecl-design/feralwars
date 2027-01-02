"""El Beagle que uno ocupa: el rastreador, él y ella, con todo lo que se pone y listo para moverse.

    import beagle_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

El cuerpo es el de beagle_cuerpo.py. Los huesos de la ropa y del báculo son los del Esfinge (esfinge_vivo.py): se arma su ropa, se le sacan las caras y quedan los huesos;
encima va la del Beagle (beagle_ropa.py). Así sirven sus posturas con báculo, su falda y su capa con el tajo para la cola.
Ranuras: casco, armadura, pantalones, zapatos y arma (el báculo); «_epico» y «_legendario», «sin_<ranura>» y «var_*», como en las otras razas. Sin nada puesto no lleva NADA.
"""
import math, random, sys
import numpy as np
import beagle_cuerpo as AC, negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP, mau_vivo as MV, esfinge_vivo as EV, esfinge as G, esfinge_cuerpo as C, esfinge_ropa as R, esfinge2_ropa as R2, negro_ropa as T, beagle_ropa as Q
import bipedo, esfinge_huesos as EH
from bipedo import punta as _punta
from prismas import *
from raton_ladron import bola
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = EV.NOMBRE = MV.NOMBRE = G.NOMBRE = 'Beagle'; h_ = C.h_; W1 = V(1, 1, 1); O_ = V(0, 0, 0); t_ = T.t_
def _pu(m, P, n): return m.puntas[n] if n in getattr(m, 'puntas', {}) else _punta(m, P, n)
bipedo.punta = EH.punta = _pu                                                                                             # la punta de cada hueso, aunque ya no tenga caras
RANURAS = EV.RANURAS; ESCALA = .78
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
CADENAS, FALDA, CAPA, MANGA, Vista, cola_de, nueva_falda, nueva_capa, nueva_manga = EV.CADENAS, EV.FALDA, EV.CAPA, EV.MANGA, EV.Vista, EV.cola_de, EV.nueva_falda, EV.nueva_capa, EV.nueva_manga
viste, ranura_de, cuelga_de, blanda, cristal, _ejes_arma = EV.viste, EV.ranura_de, EV.cuelga_de, EV.blanda, EV.cristal, EV._ejes_arma
RASGOS, formas, VARIANTES = MV.RASGOS, MV.formas, MV.VARIANTES
choques_falda, choques_manga = EV.choques_falda, EV.choques_manga
def choques_capa(E, **k):
    """Las alas cuelgan por fuera de la falda, que en estos dos es ancha."""
    a, b, c = (.425, .44, .370) if not S['ella'] else (.450, .44, .400); return EV.choques_capa(E, **k) + [EV.elipsoide(E.mundo('Cadera', V(0, .420, -.005)), E.W['Cadera'], (a, b, c))]
def quien(q): EV.QUIEN = q; G.sexo(q); R2.colores()
def materiales(m): EV.materiales(m); T.materiales(m); Q.materiales(m); AC.materiales(m)
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Hoja', 'GalletaG', 'Migaja', 'Pista', 'PetaloG', 'BellotaG')
def efectos(m):
    """Lo que aparece en sus movimientos: las emociones de todos; las hojas de él y los pétalos de ella; las huellas encendidas del rastro; la galleta con forma de hueso y sus migas; la bellota y el pétalo que se les caen de la cabeza."""
    import beagle_formas as F; EV._emociones(m); ella = S['ella']; e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002)
    def petalo(k, i): c = F.petalo_cols(i); F.petalo_rosa(m, V(0, -.5*k, 0), Z, Y, k, k*.62, -26, 34, c, NU=6, NV=6, filo=.0034, g=.006)
    for i in range(8): e(f'Hoja{i}'); k = .150 + .022*(i % 3); petalo(k*.86, i) if ella else F.hoja(m, V(0, -k*.5, 0), Y, Z, k*1.15, k*.36, F.hoja_cols((i*2 + 1) % 6), .25, vena=.004)
    for i in range(5): e(f'Pista{i}'); F.huella(m, V(0, .004, 0), Y, Z, .115, 'LuzP' if i % 2 else 'LuzQ', .010)
    e('GalletaG'); Q.galleta(m, V(0, 0, 0), Z, Y, .105)
    for i in range(4): e(f'Migaja{i}'); bola(m, O_, .016 + .005*(i % 2), rgb('#d79a4e'), 'TelaS', n=5, jit=.02)
    if ella: e('PetaloG'); petalo(.150, 1)
    else: e('BellotaG'); F.bellota(m, V(0, .060, 0), -Y, .055)
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]
MV.efectos_de = efectos_de
SOBRAN = ('Punta', 'Farol', 'Papeles', 'Grimorio', 'Estuche', 'Embozo', 'Broche', 'Sello', 'Astro', 'Canillera', 'Sandalia', 'Aro0', 'Aro1', 'Aro2', 'Llama', 'Chispas', 'Cinto', 'Enagua', 'Pano', 'Faldon', 'Estola', 'Tunica', 'Pelerina', 'Venda', 'Capa', 'Capucha', 'Cogotera', 'Velo', 'Lazo', 'Libro', 'Tapa', 'Pagina', 'Runa', 'Chispita', 'Mota', 'Flor', 'Piso', 'Palma', 'Brillo', 'Cubo', 'FarolB', 'Campana', 'Aureola')
def poda(m):
    """Los huesos de la ropa del mago que se quedaron sin nada encima."""
    while True:
        ma = {q['padre'] for q in m.piezas.values()}; L = [n for n, q in m.piezas.items() if not q['caras'] and n not in ma and (n.startswith(SOBRAN) or n in ('MangaD', 'MangaI'))]
        if not L: return
        for n in L: m.piezas.pop(n); m.orden.remove(n); m.blandas.pop(n, None)

def _ropa(P, g):
    """La piel que queda adentro de la túnica se guarda con ella puesta. El pelo que cede lo dice mau_pelo.despeja."""
    P = np.asarray(P, float); r = np.full(len(P), '', dtype='U16'); g = np.asarray(g); r[(g == 'tronco') & (P[:, 1] > .960) & (P[:, 1] < 1.330)] = 'sin_armadura'
    for l, sg in (('D', 1), ('I', -1)): H_, Co, Mu = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA')); a = ((P - H_) @ (Co - H_))/((Co - H_) @ (Co - H_)); t = ((P - Co) @ (Mu - Co))/((Mu - Co) @ (Mu - Co)); r[(g == 'brazo' + l) & (a > .30) & (t < .34)] = 'sin_armadura'          # el codo, bajo la manga: al doblarlo mucho la atravesaba
    for l, sg in (('D', 1), ('I', -1)): I_, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('INGLE', 'RODILLA', 'TOBILLO')); a = ((P - I_) @ (R_ - I_))/((R_ - I_) @ (R_ - I_)); t = ((P - R_) @ (K_ - R_))/((K_ - R_) @ (K_ - R_)); r[(g == 'pierna' + l) & (a > .06) & (t < .50)] = 'sin_pantalones'          # bajo la falda larga no se ven: al levantar la rodilla la atravesaban
    return r
def huesos(m, h=.0135, hc=.0095, fino=1.0):
    """El cuerpo y los huesos de todo lo que se pone. Devuelve la postura de reposo."""
    E = C.Postura0(m); S.pop('en_hombros', None); EV.MALLAS.clear(); CADENAS.clear(); MANGA.clear(); C._ropa_encima = _ropa; S['_R'] = AC.cuerpo(m, h, hc, fino); E.cola = [np.asarray(q, float) for q in C.COLA]; R2.colores()
    for q in m.piezas.values(): q['caras'] = [list(c) for c in q['caras']]
    R2.pegada(m, ())
    for f in (EV.zapatos, EV.pantalones, EV.armadura, EV.casco): viste(m, 'mago', f, m, E)                                # los huesos de la ropa: las caras se van
    viste(m, 'mago', EV.baston, m); viste(m, 'mago', EV.legendario, m, E)
    P_ = {n: q['pivote'] for n, q in m.piezas.items()}; m.puntas = {n: _punta(m, P_, n) for n, q in m.piezas.items() if len(q['caras']) > 1 and ranura_de(q['caras'][0][3]).startswith('mago')}
    for q in m.piezas.values(): q['caras'] = [c for c in q['caras'] if not ranura_de(c[3]).startswith(('mago', 'armadura_', 'casco_', 'zapatos_'))]
    for n in [n for n in m.blandas if not m.piezas[n]['caras'] and n in ('Tunica', 'Pelerina', 'Capa', 'Capucha', 'Cogotera', 'Estola', 'Enagua')]: m.blandas.pop(n)
    return E
def ropa(m, E):
    with Q.tonos():
        R2._cin.clear(); m.mats.setdefault('Pelaje|sin_zapatos', m.mats['Pelaje'])
        for n in [a + l for a in ('Pie', 'Garra', 'PeloPie') for l in 'DI']:                                              # las babuchas son cerradas: el pie se guarda entero
            for c in m.piezas[n]['caras']:
                if '|' not in c[3]: b = c[3] + '|sin_zapatos'; m.mats.setdefault(b, m.mats[c[3]]); c[3] = b
        for r, f in (('zapatos', Q.zapatos), ('pantalones', Q.pantalones), ('armadura', Q.armadura), ('casco', Q.casco)): viste(m, r, f, m, E)
        Q.armas(m, E, viste)
        MP.despeja(m); AC.gola_vestida(m, E); Q.epico(m, E, viste); Q.legendario(m, E, viste)
        efectos(m)
    poda(m); [m.puntas.pop(n) for n in list(m.puntas) if n not in m.piezas or len(m.piezas[n]['caras']) > 1]          # lo que ya tiene lo suyo encima se mide de nuevo
    for n, q in m.piezas.items():
        if q['padre'] is None and n != NOMBRE: raise SystemExit(f'sin madre: {n}')
TRONCO = ('Cadera', 'Torso', 'Pecho', 'Cuello')
SOLO = (('TobilleraA', lambda n, l, b, y: b.endswith(l) and not b.startswith(('Mano', 'Muslo', 'Brazo'))), ('MangaA', lambda n, l, b, y: b.endswith(l) or (b in TRONCO and y > 1.05)), ('TunicaT', lambda n, l, b, y: b in TRONCO or b in ('HombroD', 'HombroI')), ('CorreaA', lambda n, l, b, y: b in TRONCO))
def pesos_firmes(m):
    """La ropa copia los pesos de la piel que tiene más cerca, y a veces la más cerca es la de la otra pierna o la del brazo: al moverse se estiraba. Cada pieza, solo con los huesos que le tocan; y la hoja que
    quedó entre los dos paños de la capa va entera con uno."""
    from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for n in [n for n in m.blandas if n.startswith(tuple(z[0] for z in SOLO))]:
        si = next(z[1] for z in SOLO if n.startswith(z[0]))
        def f(X_, viejo=m.blandas[n], si=si, n=n):
            X_ = np.asarray(X_, float); Bn, W = viejo(X_); W = np.array(W, float); ma = np.array([[si(n, n[-1], str(b), y) for b in Bn] for y in (0., 2.)]); al = ma[(X_[:, 1] > 1.05).astype(int)]; W2 = W*al; t = W2.sum(1); q = t < .05
            if q.any() and (~q).any(): W2[q] = W2[~q][cKDTree(X_[~q]).query(X_[q])[1]]; t = W2.sum(1)
            return Bn, W2/np.maximum(1e-9, t)[:, None]
        m.blandas[n] = f
    for n in [n for n in m.blandas if n.startswith('Capa') and m.piezas[n]['caras']]:
        C_ = m.piezas[n]['caras']; A = np.concatenate([np.asarray(c[0], float) for c in C_]); u, ix = np.unique(np.round(A, 5), axis=0, return_inverse=True); ix = ix.ravel(); k = np.cumsum([0] + [len(c[0]) for c in C_]); a = np.concatenate([np.full(k[i + 1] - k[i], ix[k[i]]) for i in range(len(C_))]); g = connected_components(coo_matrix((np.ones(len(a)), (a, ix)), (len(u), len(u))))[1]
        viejo = m.blandas[n]; Bn, W = viejo(u); W = np.asarray(W, float); P, V_ = [], []
        for j in range(g.max() + 1):
            q = np.nonzero(g == j)[0]
            if len(q) < 400 and np.ptp(u[q], axis=0).max() < .32 and np.ptp(W[q], axis=0).sum() > 1.2: c = q[((u[q] - u[q].mean(0))**2).sum(1).argmin()]; P.append(u[q]); V_.append(np.repeat(W[c][None], len(q), 0))
        if P:
            ar, V2 = cKDTree(np.concatenate(P)), np.concatenate(V_)
            def f(X_, viejo=viejo, ar=ar, V2=V2, Bn=list(Bn)):
                B2, W2 = viejo(X_); W2 = np.array(W2, float); d, i = ar.query(np.asarray(X_, float)); q = d < 2e-4; assert list(B2) == Bn; W2[q] = V2[i[q]]; return B2, W2
            m.blandas[n] = f
def armar(m, h=.0135, hc=.0095, fino=1.0): ropa(m, huesos(m, h, hc, fino)); pesos_firmes(m)
CLAROS = dict(PeloCola=.35, PielCola=.35, PeloCabeza=.35, Gola=.25, GolaV=.30, Pelaje=.22, OrejaD=.30, OrejaI=.30)                # el pelo oscuro no se apaga del todo en los rincones
def luz(m, dirs=60, minimo=.60, tinte=None):
    ca = {n: CLAROS.get(n, 0) for n in m.piezas}; an = {n: [np.array(c[2], float) for c in m.piezas[n]['caras']] for n, k in ca.items() if k}; MV.luz(m, dirs, minimo=minimo, tinte=tinte or ((.97, .93, 1.0) if not S['ella'] else (1.0, .93, .98)))
    for n, L in an.items():
        for c, v in zip(m.piezas[n]['caras'], L): c[2] = mz(np.asarray(c[2], float), v, ca[n])
achica, se_ven, SIN_LUZ = EV.achica, MV.se_ven, MV.SIN_LUZ
def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60, h=.0135, hc=.0095):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    if con_clips: import beagle_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    return achica(m, escala)

"""La Golden Retriever hembra jugable, lista para el juego: arte3d/vivos/perro_golden_retriever_hembra/.

    python3 herramientas/golden_retriever_hembra_juego.py [--horno=/tmp/golden_h.pkl]        con --horno guarda lo animado y la próxima vez tarda segundos. Para rehacerlo, se borra ese archivo

    modelo.glb      su cuerpo, los ojos, el vestido de copihue, el cayado y las animaciones de todos: gestos, caminar, recibir golpes...
    guardian.glb    la armadura de greda, el tutor y el girasol de la Guardiana, con sus propias animaciones
    rastreador.glb  el impermeable de la Rastreadora y sus tres armas: escopeta regadera, rociadores y rifle
    datos.json      medidas, y los colores de cada clase en cada rareza («rampas»)

El camino es el del macho (golden_retriever_juego.py, en una copia privada: a él no se le mueve nada); lo que cambia es ella. Sus tres clases no comparten colores, y el juego solo
sabe de siete familias y la gema por clase: aquí cada clase tiene las suyas (FAMILIAS).
"""
import json, os, sys, types
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, golden_retriever_hembra_vivo as G, golden_retriever_hembra_ropa as RO, golden_retriever_hembra_adornos as AD
import golden_retriever_hembra_clips as C, golden_retriever_hembra_guardian as GU, golden_retriever_hembra_rastreador as RA
from golden_retriever_hembra_copias import copia
from prismas import color8

J = copia('golden_retriever_juego', golden_retriever_vivo=G, golden_retriever_ropa=RO, golden_retriever_adornos=AD)
EL = J.EL; CARPETA = J.CARPETA = os.path.join(A.RAIZ, 'arte3d', 'vivos', 'perro_golden_retriever_hembra'); OJOS = J.OJOS; RAREZAS = J.RAREZAS; TONOS = 5
SUELTO = ('Enagua', 'Tunica', 'Petalos', 'Farol', 'Matas', 'Campana', 'Palita', 'HuesoC', 'Halo', 'Ala', 'Funda', 'Rollo', 'Chasquilla', 'Puntita')
J.A = types.SimpleNamespace(**{**vars(A), 'cargar': lambda ruta, _: A.cargar(ruta, 'golden_retriever_hembra_vivo'), 'fino': lambda m, fx, su=(): A.fino(m, fx, tuple(su) + SUELTO)})

def color_final(m, c, mt):
    """El pétalo, el rocío y las alas dejan pasar un poco de luz en el dibujo. En el juego no brillan solos: si se los toma por luces quedan del color de esa luz, casi negros."""
    b = mt.split('|')[0]
    if b not in ('Petalo', 'Rocio', 'Ala'): return J._color(m, c, mt)
    return np.clip(np.asarray(color8([(*c, 1.0)])[0][:3], float)/255*EL.srgb(np.array(m.mats[mt]['base'])*(1.12 if b == 'Petalo' else 1.3)), 0, 1), .8 if b == 'Rocio' else 1.0
J.color_final = color_final

# clase -> familia: cuántos tonos trae, del más claro al más oscuro. El rol es su lugar, desde 1; el 8 es la gema
FAMILIAS = {'chaman': dict(F=5, H=5, NV=2, CO=4, O=4, A=5), 'guardian': dict(Q=5, E=4, H=5, CO=4, GS=3, O=4, A=5), 'rastreador': dict(I=5, P=4, B=4, O=4, A=5, F=5, CO=4)}
r_ = lambda q, c: G.en_ranura(q, c)
def adornos_de(c): return {r_('armadura', c) + '_epico': (300, 150, 80), r_('casco', c) + '_epico': (320, 150, 60), r_('armadura', c) + '_legendario': (2700, 1050, 340) if c != 'rastreador' else (1500, 700, 260), r_('casco', c) + '_legendario': (760, 340, 150), r_('zapatos', c) + '_legendario': (300, 130, 60)}
J.BASE = {'': (15200, 6300, 1800), OJOS: (2000, 860, 0), 'sin_armadura': (7200, 3000, 820), 'sin_pantalones': (3000, 1250, 340), 'sin_zapatos': (1900, 720, 90), 'sin_casco': (900, 380, 110)}
# De Chamán va descalza: las patas enteras y lo que les trepa van en la ranura de los zapatos. Con pocos triángulos quedaban hechas tiras
J.CUENTA = {'chaman': {'armadura': (8500, 3450, 900), 'pantalones': (4200, 1680, 410), 'zapatos': (4200, 1500, 300), 'casco': (2900, 1150, 300), 'arma': (2500, 960, 300), 'arma_epico': (280, 140, 70), **adornos_de('chaman')},
            'guardian': {'armadura_guardian': (9800, 3900, 980), 'pantalones_guardian': (4000, 1600, 420), 'zapatos_guardian': (2600, 960, 170), 'casco_guardian': (2200, 900, 260), 'arma_guardian': (4600, 1800, 480), 'arma_guardian_epico': (340, 170, 80), **adornos_de('guardian')},
            'rastreador': {'armadura_rastreador': (7200, 2950, 800), 'pantalones_rastreador': (2300, 950, 280), 'zapatos_rastreador': (1500, 580, 130), 'casco_rastreador': (2500, 1000, 280), 'arma_rastreador': (2300, 900, 240), 'arma_rastreador_pistolas': (2900, 1100, 260), 'arma_rastreador_rifle': (2900, 1100, 270),
                           'arma_rastreador_epico': (200, 100, 48), 'arma_rastreador_pistolas_epico': (144, 80, 48), 'arma_rastreador_rifle_epico': (200, 100, 48), **adornos_de('rastreador')}}
J.QUEDAN = ('Cadera', 'Torso', 'Cuello', 'Cabeza', 'Mandoble', 'ManoD', 'ManoI', 'DedosD', 'DedosI', 'Escudo', 'Escopeta', 'PistolaD', 'PistolaI', 'Bolsa', 'MusloD', 'MusloI', 'Abejorro', 'AbejaE')      # huesos que el juego busca por su nombre

# ------------------------------------------------------------------------------ las rarezas
def rampas():
    """{clase: {rareza: los 40 colores: ocho familias de cinco tonos}}, como quedan en el juego."""
    L = {}; srgb = EL.srgb; fin = lambda T: [[round(float(x), 4) for x in np.asarray(color8([(*q, 1.0)])[0][:3], float)/255*srgb(np.array([.57]*3))] for q in T]
    for c in G.CLASES:
        for r in RAREZAS:
            RO.pal(r, c); q = []
            for f, n in FAMILIAS[c].items(): T = np.array([getattr(RO, f'{f}{i}') for i in range(n)], float); q += fin(np.stack([np.interp(np.linspace(0, n - 1, TONOS), np.arange(n), T[:, k]) for k in range(3)], 1))
            q += [[0.5, 0.5, 0.5]]*TONOS*(7 - len(FAMILIAS[c])); ge = dict(Gema=(.10, .92, .30), GemaE=(.62, .22, 1.0), Sol=(1.0, .70, .18))[RO.GEMA]; q += [[round(float(x), 4) for x in srgb(np.array(ge))]]*TONOS; L.setdefault(c, {})[r] = q
    RO.pal(); return L
def marcas():
    """Armada con la paleta de marcas: cada color dice (qué tan oscuro, de qué familia, 1), a la mitad para que el tono al azar no lo sature. Las familias que no son de esa clase quedan con su color."""
    pal = RO.pal
    def pinta(r='superior', clase='chaman'):
        pal(r, clase)
        for k, (f, n) in enumerate(FAMILIAS[clase].items()):
            for i in range(n): setattr(RO, f'{f}{i}', .5*np.array([i/(n - 1), (k + 1)/8, 1.0]))
    RO.pal = pinta
    try: q = G.construir(False, luz_=0)
    finally: RO.pal = pal; pal()
    return q
def roles(m):
    """La familia y el tono de cada cara, como en el del macho; aparte, las sombras del vestido, que en el dibujo mezclan el rosado con el del copihue: cuentan como rosado. Si no,
    en épico quedaban rojas adentro de una falda morada."""
    R = {}; q = None
    def copia_(*a, **k): nonlocal q; q = marcas(*a, **k); return q
    J.marcas = copia_
    try: R = _roles(m)
    finally: J.marcas = marcas
    for n in ('Petalos', 'Enagua'):
        for f, g in zip(m.piezas[n]['caras'], q.piezas[n]['caras']):
            c = np.asarray(g[2], float)
            if id(f) in R or not G.ranura_de(f[3]).startswith('pantalones') or c[2] < .04 or np.allclose(c, f[2], atol=.002): continue
            t, k = c[0]/c[2], c[1]/c[2]*8
            if .9 < k < 4.1: R[id(f)] = (1, float(np.clip(t, 0, 1)))
    return R
_roles = J.roles; J.roles = roles
J.rampas, J.marcas = rampas, marcas

# ------------------------------------------------------------------------------ qué se cuida
la = lambda w, *n: {q + l: w for q in n for l in 'DI'}
ABEJAS = {n: 1.7 for n in ('Abejorro', 'AbejorroAD', 'AbejorroAI', 'AbejaE', 'AbejaEAD', 'AbejaEAI')}
def pesos():
    """La cara y lo que hace su silueta (orejas, gorguera, el plumero de la cola), y lo que se reconoce de cada clase: la hoja de nalca, el copihue, el girasol, la regadera."""
    P = {k: v for k, v in EL.pesos_cara().items() if not k.startswith(('Trenza', 'Rubor'))}
    P.update({**la(1.45, 'OrejaM', 'OrejaP'), **la(1.8, 'Sueno'), **la(1.25, 'Hombrera', 'Dije', 'Manga', 'Farol'), **la(1.0, 'Patilla', 'Rubor'), **la(1.4, 'Pistola', 'Pie'), **la(1.1, 'Funda', 'Ala'), **la(1.2, 'Garra')}, **ABEJAS, Lengua2=1.1, Puntita=1.4, Casco=1.4, Colgante=1.5, Capa=1.6, Tunica=1.7, Enagua=1.6, Petalos=1.7, Vuelo=1.6, Peto=1.5, Reja=1.4, Matas=1.2, Panuelo=1.6,
             Mapa=1.2, Rollo=1.2, Pala=1.3, Bolsa=1.4, Palita=1.4, HuesoC=1.6, Campana=1.8, Mandoble=1.4, Escudo=1.5, Escopeta=1.5, Cinto=1.2, CintoR=1.2, FaldonM=1.4, Margarita=1.5, Chasquilla=1.3, **{f'Pluma{i}': .95 for i in range(9)}, **{f'Faldon{i}': 1.2 for i in range(6)})
    M = {**P, 'Arrugas': .8, 'Capa': 1.8, **la(1.8, 'OrejaM', 'OrejaP'), **{f'Cola{i}': 1.3 for i in range(9)}, **{f'Pluma{i}': 1.35 for i in range(9)}}
    L = {**P, 'Dientes': 0, 'DientesB': 0, 'Arrugas': 0, 'Lengua1': .8, 'Lengua2': .9, 'Puntita': 0, 'BigotesD': 0, 'BigotesI': 0, 'Colgante': .7, 'Bolsa': .8, 'Palita': .5, 'HuesoC': .8, **la(1.8, 'OrejaM', 'OrejaP'), **la(0, 'Dije', 'Rubor'), 'Cabeza': 1.6, 'Copete': 1.4, 'Chasquilla': 1.4, 'Nariz': 2.2, 'HocicoD': 1.8, 'HocicoI': 1.8, 'Capa': 1.5, 'Escudo': 1.8, 'Casco': 1.6,
         **{n: 1.2 for n in ('Abejorro', 'AbejaE')}, **{f'Cola{i}': 1.35 for i in range(9)}, **{f'Pluma{i}': 1.5 for i in range(9)}, **{f'{n}{i}': 1.2 for n in ('Gola', 'Gorja') for i in range(8)}, **la(.9, 'Garra'), **la(0, 'Dedos', 'Puntas', 'Pulgar', 'Comisura', 'Colmillo', 'Feliz', 'Sueno', 'Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB')}
    return [P, M, L]
def pelo_grueso():
    """Las piezas que de lejos se pueden juntar en masas grandes."""
    q = lambda *n: tuple(x + l for x in n for l in 'DI'); aro = tuple(f'{n}{i}' for n in ('Gola', 'Gorja') for i in range(8)) + ('Copete', 'Remolino', 'NucaP', 'Gorguera', 'Chasquilla') + q('Patilla'); pi = ('Cadera',) + q('Muslo', 'Canilla'); fa = tuple(f'Faldon{i}' for i in range(6))
    D = {'': aro + tuple(f'Cola{i}' for i in range(9)) + tuple(f'Pluma{i}' for i in range(9)) + q('Pie', 'OrejaM'), 'sin_armadura': aro + ('Pecho', 'Torso') + q('Hombrera'), 'sin_pantalones': pi, 'sin_zapatos': q('Pie', 'Canilla'), 'sin_casco': aro, 'armadura': aro + ('Petalos', 'Enagua'), 'pantalones': pi + ('Cinto', 'Enagua', 'Petalos'), 'casco': ('Casco',)}
    for c in ('guardian', 'rastreador'): D.update({f'armadura_{c}': aro + ('Matas',), f'pantalones_{c}': pi + fa + ('CintoR',), f'casco_{c}': ('Casco',)})
    return D
J.pesos, J.pelo_grueso = pesos, pelo_grueso

def ojos_lejos(m, ix, EJES):
    """De lejos los ojos se perdían: van dibujados. El botón oscuro con su solcito, y la pestaña de arriba, que es de ella."""
    T = []
    def abanico(ce, bo, n0, tono): k = len(bo); tr = np.array([(ce, bo[q], bo[(q + 1) % k]) for q in range(k)]); tr = tr[:, ::-1] if np.cross(tr[0, 1] - tr[0, 0], tr[0, 2] - tr[0, 0]) @ n0 < 0 else tr; T.append((tr.reshape(-1, 3).astype(np.float32), np.repeat([n0], 3*k, 0).astype(np.float32), np.repeat([tono], 3*k, 0).astype(np.uint8), np.full(3*k, ix['Cabeza'])))
    for l, (c0, n0, s0, u0, R0) in EJES.items():
        c0, n0, s0, u0 = np.asarray(c0)*m.escala, *(np.asarray(v, float) for v in (n0, s0, u0)); R0 = R0*m.escala; sg = 1 if l == 'D' else -1; q = lambda x, y, h: c0 + n0*R0*h + s0*R0*x + u0*R0*y
        for a_, b_, h_, k_, tono, x_, y_ in ((.67, .67, .97, 8, (120, 74, 42, 255), 0, 0), (.57, .57, 1.06, 8, (16, 10, 9, 255), 0, 0), (.25, .25, 1.13, 6, (255, 255, 255, 255), .13, .17)):
            an = np.arange(k_)*2*np.pi/k_ + (np.pi/8 if k_ == 8 else 0); abanico(q(x_, y_, h_ + .04), [q(x_ + a_*np.cos(t), y_ + b_*np.sin(t), h_) for t in an], n0, tono)
        for x, y, z, w in ((.60, .52, .98, .86), (.34, .70, .56, 1.08)): p, d = np.array([x, y]), np.array([z, w]); e = np.array([-(d - p)[1], (d - p)[0]]); e = e/np.linalg.norm(e)*.10; abanico(q(*(sg*np.array([1, 0])*((p + d)/2)[0] + np.array([0, 1])*((p + d)/2)[1]), 1.06), [q(sg*v[0], v[1], 1.05) for v in (p + e, p - e, d)], n0, (40, 22, 18, 255))
    return T
J.ojos_lejos = ojos_lejos

def bocas(esc):
    """La boca de cada cañón: su hueso, y dónde está respecto de él."""
    a = np.asarray(G._ejes_arma()[1], float); r = lambda v: [round(float(x)*esc, 5) for x in v]; P = {'': ['Escopeta', r(a*.98)], 'rifle': ['Escopeta', r(a*1.23)]}
    for l in 'DI': u, up = G.ejes_pistola(l); P[l] = ['Pistola' + l, r(np.asarray(u)*.36 + np.asarray(up)*.05)]
    return P
def huesos(m):
    """El esqueleto de las animaciones, cuando el modelo viene del horno. Se mide con los pivotes sin agrandar."""
    if 'e' in C.E_: return
    for q in m.piezas.values(): q['pivote'] = np.asarray(q['pivote'], float)/m.escala
    C.E_.update(e=C.CL.esqueleto(m, G), R=G, m=m)
    for q in m.piezas.values(): q['pivote'] = q['pivote']*m.escala
def grupos_de(m): n = lambda L: {q[0] for q in L}; g = {'guardian': n(GU.clips()), 'rastreador': n(RA.clips())}; g[''] = n(m.clips) - g['guardian'] - g['rastreador']; return g
J.bocas, J.huesos, J.grupos_de = bocas, huesos, grupos_de

def main():
    suyos = {'golden_retriever_clips': C, 'golden_retriever_guardian': GU, 'golden_retriever_rastreador': RA}; antes = {k: sys.modules.get(k) for k in suyos}; sys.modules.update(suyos)      # apoyos y plantados piden las animaciones por su nombre: que reciban las de ella
    try: J.main()
    finally:
        for k, v in antes.items(): sys.modules.pop(k) if v is None else sys.modules.__setitem__(k, v)
    f = os.path.join(CARPETA, 'datos.json'); D = json.load(open(f)); e = G.ESCALA; D['hoja'].update(desde=.50*e, punta=1.12*e); D['hojas']['guardian'].update(desde=.78*e, punta=1.36*e); json.dump(D, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))

if __name__ == '__main__':
    main(); import ojos_al_juego; ojos_al_juego.pasa('perro_golden_retriever_hembra')      # sus ojos, y los otros cinco para elegir: ojos.glb y «tonos» en datos.json

"""Lo que cada jugador elige al crear su Esfinge: piel, tinta, dibujo de la tinta, ojos y nariz. Lo mismo que maine_coon_tonos.py, para un gato sin pelo.

El modelo no cambia. De cada cara de la piel se sabe de qué es (PIEL, TINTA, ROSADO, BORLA, IRIS) y qué tan clara es respecto de las de su clase: con eso se la vuelve
a pintar, con la misma cuenta que usan las rarezas de la ropa (esfinge_juego.pinta). El primero de cada lista es el de siempre y ni pasa por ahí.
El servidor guarda el número de cada elección: lo nuevo va AL FINAL.

En el .glb: UV.x = clase/8, UV.y = claridad/2,6. UV2.x = 1 en la tinta (la que se enciende con la magia); UV2.y = zona/8 en la tinta (0 = las cejas, que no se borran), 1/8 en la nariz y 1 en el ojo izquierdo.
"""
import numpy as np
PIEL, TINTA, ROSADO, IRIS, BORLA = 5, 6, 7, 8, 9                 # del 1 al 4 son la ropa
CARA, TORSO, BRAZOS, PIERNAS, COLA = 1, 2, 3, 4, 5
LUZ = np.array([.30, .59, .11]); hexa = lambda h: tuple(round(int(h[i:i + 2], 16)/255, 4) for i in (1, 3, 5))
par = lambda a, b: (hexa(a), hexa(b))                            # el tono del medio y el de los cantos claros
# nombre, piel, y el rosado que le va a la nariz y a las orejas
PIELES = [('Rosada', None, None), ('Crema', par('#e3bf94', '#fff0d2'), par('#d99480', '#ffd0b8')), ('Canela', par('#b9784c', '#f0b684'), par('#b5604c', '#f0a288')), ('Chocolate', par('#70432f', '#b67c5a'), par('#8c4a42', '#d08a78')),
          ('Gris', par('#7d879d', '#c3cddd'), par('#a37886', '#e0b0ba')), ('Negra', par('#38333f', '#7a7288'), par('#6e4654', '#b88392')), ('Blanca', par('#c4c4d2', '#f2f1fa'), par('#e0a0a4', '#ffd6d4')),
          ('Lavanda', par('#a88fd0', '#e4d4ff'), par('#cf84b8', '#ffc4e6')), ('Azul', par('#5f86c6', '#b2d2fa'), par('#9a80c4', '#d8c0f4')), ('Menta', par('#6fb894', '#c8f4da'), par('#cf948c', '#ffd0c4'))]
TINTAS = [('La de siempre', None), ('Negra', par('#25222c', '#5c5668')), ('Azul', par('#2447a8', '#6a94f0')), ('Turquesa', par('#12808c', '#5ce0d8')), ('Verde', par('#256f38', '#78d070')), ('Dorada', par('#c08a1c', '#ffe07a')),
          ('Roja', par('#a02424', '#f07058')), ('Morada', par('#5a2c96', '#a878ee')), ('Rosada', par('#c2437e', '#ff9cc8')), ('Blanca', par('#cfd2e0', '#ffffff')), ('Café', par('#5c3420', '#a8714c'))]
#        qué zonas quedan pintadas; las demás toman el color de la piel y no se encienden
DIBUJOS = [('Completa', (CARA, TORSO, BRAZOS, PIERNAS, COLA)), ('Brazos, piernas y cola', (BRAZOS, PIERNAS, COLA)), ('Solo cara y cola', (CARA, COLA)), ('Solo la cola', (COLA,)), ('Sin tinta', ())]
#        borde, medio y luz del iris (luz propia). Dos juegos = un ojo de cada color
OJOS = [('Turquesa', None), ('Ámbar', ('#f0780c', '#ffb01c', '#ffe880')), ('Verde', ('#1c8a28', '#66dc3c', '#d0ff88')), ('Celeste', ('#1c62d8', '#58b8ff', '#c8f0ff')), ('Violeta', ('#6a2ad8', '#ac68ff', '#e8c4ff')),
        ('Rosado', ('#c81e78', '#ff62b0', '#ffc8e4')), ('Rojo', ('#a40c14', '#ff3a2a', '#ff9c84')), ('Plata', ('#8492ac', '#ccd8ea', '#ffffff')), ('Ámbar y celeste', ('#f0780c', '#ffb01c', '#ffe880'), ('#1c62d8', '#58b8ff', '#c8f0ff')), ('Verde y violeta', ('#1c8a28', '#66dc3c', '#d0ff88'), ('#6a2ad8', '#ac68ff', '#e8c4ff'))]
NARICES = [('La de siempre', None), ('Rosada', par('#d8747c', '#ffc0ba')), ('Negra', par('#2c2730', '#6a6070')), ('Café', par('#7a4a34', '#c08a6c')), ('Lila', par('#9478bc', '#d8c4f0'))]
LISTAS = dict(piel=PIELES, tinta=TINTAS, dibujo=DIBUJOS, ojo=OJOS, nariz=NARICES)
QUIETAS = ('Colmillo', 'Dientes', 'Bigotes', 'Lengua', 'Ojo', 'Pupila', 'Nube', 'Polvo', 'Rubor')
srgb = lambda c: np.where(np.asarray(c, float) <= .0031308, np.asarray(c, float)*12.92, 1.055*np.maximum(np.asarray(c, float), 1e-9)**(1/2.4) - .055)
lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float)/12.92, ((np.asarray(c, float) + .055)/1.055)**2.4)
def zona_de(nombres):
    """Qué parte del cuerpo mueve cada hueso."""
    e = lambda *a: np.array([x.startswith(a) for x in nombres]); zo = np.full(len(nombres), TORSO, np.int8); zo[e('Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Hombr', 'Codo')] = BRAZOS; zo[e('Muslo', 'Canilla', 'Pie', 'Rodilla')] = PIERNAS; zo[e('Cola', 'Pincel')] = COLA; zo[e('Cabeza', 'Ceja', 'Parpado', 'Hocico', 'Mandibula', 'Oreja', 'Cuello')] = CARA; return zo
def clases(z, ranuras):
    """De cada cara: su clase, qué tan clara es entre las suyas, su zona, y la claridad del medio de cada clase."""
    MN, RA, hu = ([str(x) for x in z[k]] for k in ('MN', 'RA', 'hu')); C = np.clip(srgb(z['C']), 0, 1); n = len(C); lu = C @ LUZ; r, zo, k = np.zeros(n, np.int8), np.zeros(n, np.int8), np.zeros(n, np.float32); mat = np.array(MN)[z['MT']]; pz = np.array(hu)[z['PZ']]
    libre = ~np.isin(z['R'], [i for i, x in enumerate(RA) if x.split('_')[0] in ranuras]); em = lambda *a: np.array([x.startswith(a) for x in hu])[z['PZ']]; mx, mi = C.max(1), C.min(1); sa = (mx - mi)/np.maximum(1e-6, mx); quieta = em(*QUIETAS)
    lila = C[:, 2] > C[:, 0]*1.08; oscura = lu < .17
    p = libre & np.isin(mat, ('Piel', 'PielLuz')) & ~quieta & ~oscura & ~lila & (sa > .08); r[p] = PIEL
    r[p & (em('Nariz') | ((mat == 'PielLuz') & em('Oreja')) | (em('Oreja') & (sa > .42)) | em('Labio'))] = ROSADO
    r[libre & (mat == 'Tinta')] = TINTA; r[libre & em('Ceja') & (sa > .25)] = TINTA; r[libre & em('Pincel')] = BORLA; r[np.isin(mat, ('Iris', 'IrisMedio', 'IrisLuz')) & em('Ojo')] = IRIS
    zo = zona_de(hu)[z['B'].reshape(n, 3, -1)[:, 0, 0]].copy(); zo[(r != TINTA) & (r != BORLA)] = 0
    zo[(r == IRIS) & (pz == 'OjoI')] = 8; T = z['T']; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); med = {}
    for v in (PIEL, TINTA, ROSADO, BORLA): q = np.nonzero(r == v)[0]; o = q[np.argsort(lu[q])]; w = np.cumsum(ar[o]); med[v] = float(lu[o[np.searchsorted(w, w[-1]/2)]]); k[q] = lu[q]/med[v]
    for i, m in enumerate(('Iris', 'IrisMedio', 'IrisLuz')): k[(mat == m) & (r == IRIS)] = i*1.3
    med[IRIS] = 1.0; return r, k, zo, med
def rampa(x, t): m, c = np.array(t[0]), np.array(t[1]); x = x[:, None]; return np.where(x < 1, m*x, m + (c - m)*np.clip((x - 1)/.55, 0, 1))
def colorea(z, cl, E, piel=0, tinta=0, dibujo=0, ojo=0, nariz=0):
    """(color lineal, luz propia, tinta que se enciende) con lo elegido: la misma cuenta que hará el sombreador."""
    r, k, zo, med = cl; C = z['C'].astype(np.float32).copy(); E = E.copy(); ti = z['TI'].astype(np.float32).copy(); P = PIELES[piel]; pon = lambda q, t: C.__setitem__(q, lin(np.clip(rampa(k[q], t), 0, 1)).astype(np.float32))
    if P[1]: pon(r == PIEL, P[1]); pon(r == ROSADO, P[2])
    if NARICES[nariz][1]: pon((r == ROSADO) & (z['nariz']), NARICES[nariz][1])
    if TINTAS[tinta][1]: pon(np.isin(r, (TINTA, BORLA)), TINTAS[tinta][1])
    fuera = np.isin(r, (TINTA, BORLA)) & ~np.isin(zo, DIBUJOS[dibujo][1])
    if fuera.any():                                                                                                     # lo que no va pintado, del color de la piel. La borla y las cejas son pelo: quedan
        fuera &= (r == TINTA) & ~z['ceja']; q = r == PIEL; m = np.median(C[q & (np.abs(k - 1) < .06)], 0); C[fuera] = m*np.clip(k[fuera], .88, 1.10)[:, None]; ti[fuera] = 0
    if OJOS[ojo][1]:
        for lado, t in ((0, OJOS[ojo][1]), (8, OJOS[ojo][-1])):
            for i in range(3): q = (r == 8) & (zo == lado) & (np.round(k/1.3) == i); E[q] = lin(hexa(t[i]))*1.05
    return C, E, ti
# lo de siempre, medido en el modelo: (medio, claro) de la piel, la tinta y lo rosado, para las muestras de la pantalla de personalizar
SIEMPRE = dict(el=(((.651, .463, .427), (.757, .671, .620)), ((.212, .129, .349), (.267, .165, .416)), ((.620, .369, .353), (.706, .494, .459))),
               ella=(((.690, .514, .494), (.753, .686, .659)), ((.392, .161, .361), (.482, .204, .435)), ((.592, .357, .341), (.694, .482, .443))))
SOL = .81                                                        # el sol del juego quema los colores muy claros: van un poco más oscuros, como el pelo de los demás
def para_el_juego(q='el'):
    """Las listas, como van en datos.json, con los nombres de los rasgos de personaje_vivo.gd (RASGOS): pelaje es la piel y raya la tinta. «medio» y «claro» son para el
    sombreador; «c» y «muestra», para dibujar cada opción en personalizar.gd (como en los Maine Coon: 0-5 la piel, 6-9 lo claro, 10-12 lo rosado)."""
    R = lambda t: [round(float(x), 4) for x in t]; so = lambda c: R(np.array(c)*SOL); mz = lambda a, b, t: np.array(a)*(1 - t) + np.array(b)*t
    def fila(n, t, base, tres=False):
        m, c = [np.array(x) for x in (base if t is None else (so(t[0]), so(t[1])))]; g = [mz(m, c, .8), m, m*.70]
        return dict(n=n, c=[R(x) for x in g] if tres else [R(mz(m, c, x)) for x in (1, .6, .15)] + [R(m*x) for x in (.86, .68, .5)] + [R(mz(m, c, x)) for x in (1, .8, .5, .2)], muestra=R(np.minimum(1, m/.774)), **({} if t is None else dict(medio=R(m), claro=R(c))))
    pi, ti, ro = SIEMPRE[q]; piel = []
    for n, a, b in PIELES:
        f = fila(n, a, pi); r = fila(n, b, ro, True); f['c'] += r['c']
        if b: f['rosado'] = dict(medio=r['medio'], claro=r['claro'])
        piel.append(f)
    ojo = [dict(n=x[0], c=[R(hexa(h)) for t in (x[1] or ('#1eb0ff', '#2cdaff', '#95fff8'), x[-1] or ('#1eb0ff', '#2cdaff', '#95fff8')) for h in t[::-1]]) for x in OJOS]
    nariz = [fila(n, a, ro, True) for n, a in NARICES]; nariz[0].pop('c')                                               # la de siempre es la que trae su piel
    return dict(pelaje=piel, raya=[fila(n, a, ti, True) for n, a in TINTAS], dibujo=[dict(n=n, z=list(z)) for n, z in DIBUJOS], ojo=ojo, nariz=nariz)

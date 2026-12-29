"""Águila valkiria para el juego: escribe arte3d/monstruos/aguila_cumbres/modelo.glb (el modelo con esqueleto, sus animaciones y tres tamaños de malla).

    python3 herramientas/valkiria_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

modelo.glb trae cuatro mallas con el mismo esqueleto: «Piel» (de cerca), «PielMedia» y «PielBaja» (cuando se ve chica en la pantalla) y «PielEfectos»
(rayos, runas, hilos, escudos y águilas de luz...), que solo se dibuja en los clips que la usan. Se diseña en valkiria.py y se anima en valkiria_clips.py y
valkiria_ataques.py; la mueve y le pone los ataques juego3d/combate/aguila_valkiria.gd; sus sonidos salen de valkiria_sonido.py --juego, con la misma tabla
RITMO que está acá. Se diseña de 1,6 de alto y se escribe ESCALA veces más grande: en el juego mide un gato y un cuarto hasta la punta del casco.
Las marcas rojas del piso no van en el modelo: las pinta el juego sobre el suelo de verdad (marca_piso.gd).
"""
import json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
try: import meshoptimizer
except ImportError: import murcielago_simplifica; sys.modules['meshoptimizer'] = murcielago_simplifica
import valkiria as L, valkiria_ataques as A, valkiria_clips as C
from valkiria_clips import *
from valkiria_clips import _funde, _par, _cierra
from valkiria_ataques import MANO_D, barrido, filo, lucha, media, su3

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/aguila_cumbres'); ESCALA = 1.60
# cuánto cuidar cada pieza en las mallas (2 = como si midiera el doble, 0 = no va): la cara, el casco con sus alitas, las trenzas, el escudo y Chisme son lo que la hace ella
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Ojo', 1.7), ('Globo', 1.5), ('Pupila', 2.2), ('Parpado', 1.5), ('Bajo', 1.1), ('Ceja', 1.5))}
CHISME = {n: 1.4 for n in ('Chisme', 'ChPieD', 'ChBrD', 'ChPieI', 'ChBrI', 'ChCab', 'ChAbre', 'ChCasco', 'ChCola0', 'ChCola1', 'ChCola2')}
ALAS = {f'{n}{l}{h}': 1.0 for l in 'DI' for n, h in (('Ala', 'h'), ('Ala', 'a'), ('Ala', 'm'))}
CASCO = {'Casco': 1.15, 'Cabeza': 1.3, 'Mandibula': 1.3, 'AlitaD': 1.2, 'AlitaI': 1.2, 'AlitaBD': 1.0, 'AlitaBI': 1.0, 'Lanza': 1.0, 'LuzLanza': .9, 'Escudo': 1.0, 'LuzPeto': 1.2, 'LuzCasco': 1.2}
LISTA = {'Perg': .8, 'Tinta': .8, 'LuzNombre': 1.0, **{f'PergH{i}': .8 for i in range(11)}}
ENTERA = {**OJOS, **CHISME, **ALAS, **CASCO, **LISTA}
MEDIA = {**OJOS, **{n: 1.3 for n in CHISME}, **ALAS, **CASCO, **{n: v*.6 for n, v in LISTA.items()}, 'LuzNombre': .9}
NADA_ = [f'{n}{l}' for n in ('Risa', 'Equis', 'Mareo') for l in 'DI'] + ['Lengua', 'ChBoca', 'ChCierra', 'ChRisa', 'ChLupa', 'Tinta', 'LuzNombre', 'Rollo', 'CintaA0', 'CintaA1', 'CintaB0', 'CintaB1', 'PuntasD', 'PuntasI', 'Jiron'] + [f'PergH{i}' for i in range(11)]
BAJA = {**{n: v*.8 for n, v in OJOS.items()}, **{n: 1.0 for n in CHISME}, **ALAS, **CASCO, 'Perg': .5, **{n: 0 for n in NADA_}}
N_ENTERA, N_MEDIA, N_BAJA = 46000, 15000, 5800
FX_PESO = {'FxNube': .5, 'FxOnda': .6, 'FxPolvo': .6, 'FxHilo': .8, 'FxEscu': 1.0, 'FxRayo': 1.1, 'FxDescarga': .9, 'FxSon': .6, 'FxRuna': 1.1, 'FxAguila': 1.1, 'FxPollo': 1.3, 'FxHuevo': 1.1, 'FxLanza': 1.1, 'FxMedia': 1.1, 'FxFilo': 1.1, 'FxGalli': 1.0, 'FxAlma': 1.0, 'FxPuente': 1.0, 'FxTrozo': .8, 'FxChispa': .8, 'FxPluma': .9, 'FxViento': .7}
N_FX = 21000
VELOS = {'FxHaz': .20, 'FxPuente': .46}          # el haz de la mira y el puente de aurora
MARCAS = ('FxMarca', 'FxLinea')          # lo rojo del piso


# ------------------------------------------------------------------------------ lo que solo usa el juego: sus golpes de siempre, la entrada y la siesta
T_EST, H_EST = 1.05, .44
def Estocada(t):
    """Un paso y la punta. El golpe de todos los días."""
    h = H_EST; k = K(t, (.03, 0), (.24, -1), (h, 1, 'a'), (h + .10, 1), (h + .44, 0)); at, ad = max(0, -k), max(0, k); av = K(t, (.22, 0), (h, .24, 'a'), (h + .16, .24), (T_EST - .14, 0))
    P = dict(D=su3(PG['D'], talon=18*ad), I=camino(t, (.20, PG['I']), (h, su3(PG['I'], z=.24)), (h + .16, su3(PG['I'], z=.24)), (T_EST - .12, PG['I']), alto=.06))
    return lucha(raiz=(0, 0, av*.62), pies=P, cad=(0, -.050 - .05*ad, .03*ad), cadg=(3 + 4*ad, -10 + 18*ad - 10*at, 0), pecho=(7 + 9*ad + 3*at, 4 + 17*ad - 22*at, 0), cab=(-5 - 10*ad, 6 - 29*ad + 18*at, 0), lanza=lz((.330 - .12*ad, .800 + .03*ad, .150 + .30*ad - .13*at), (-.13 + .04*ad, .04 + .24*ad, 1), (0, 1, -.1), 'pecho'), manos=dict(D=toma('Lanza', -.22*ad, codo=(1, -.35, -.9)), I=toma('Escudo')),
                 escudo=esc((-.250 - .07*ad, .775, .330 - .13*ad), (-.18 - .4*ad, .04, 1), e='pecho'), alas=ala(.40 + .34*ad, alza=16 + 10*ad, barre=6 + 14*ad, codo=6, muneca=-6), alitas=(10 + 12*ad, 8), boca=16*ad, viento=(0, 0, -1.0*ad), chisme=ch(t, T_EST, 'apunta'),
                 fx=junta(filo(t, h, lambda e: punta_(e), (-.05, 0, 1), 0, 1.1, .20), estrella(t, h, (.02, .76, 1.62), 1, .9, .18), puff(t, h, (-.03, .02, .45), 0, 3, .4, .18, .3)))
T_BAR, H_BAR = 1.10, .46
def Barrido(t):
    """La lanza acostada, de su derecha a su izquierda."""
    h = H_BAR; f, d = barrido(t, (.04, 8), (.26, 104, 's'), (.30, 106), (h, 6, 'a'), (h + .12, -66, 'd'), (.80, -40), (T_BAR - .10, 8)); w = pulso(t, .04, .24, .70, T_BAR - .10); gir = K(t, (.04, 0), (.28, 27), (h, -12, 'a'), (h + .14, -27, 'd'), (T_BAR - .12, 0)); v = campana(t, h, .14); p = V(.150 + .235*math.sin(rad(f)), .850 - .03*v, .120 + .315*max(-.15, math.cos(rad(f)))); H_ = lz(tuple(p + d*.34*w), tuple(d + V(0, .10*(1 - w) - .04*w, 0)), (0, 1, 0), 'mundo')
    return lucha(cad=(-.02*gir/30, -.055 - .025*w, .02*w), cadg=(4, -10*(1 - w) + gir*.55, 0), pecho=(8 + 3*v, 4*(1 - w) + gir*.9, -.12*gir), cab=(-7, 6*(1 - w) - gir*1.25, 0), lanza=[(1 - w, LG), (w, H_)], manos=dict(D=toma('Lanza', -.34*w, codo=(1, -.4, -.8)), I=toma('Escudo')), escudo=esc((-.250 - .08*w, .790, .330 - .14*w), (-.6*w - .18, .04, 1), e='pecho'),
                 alas=ala(.40 + .25*w, alza=16 + 6*w, barre=6 + .10*gir*w, codo=6), alitas=(10 + 12*v, 8), boca=16*v, viento=(-1.8*campana(t, h, .18), 0, -.3), chisme=ch(t, T_BAR, 'agarra'), fx=junta(media(t, h, (0, .82, .12), -10, 0, 1.40, .26), estrella(t, h, (.04, .78, 1.45), 2, 1.0, .20)))
T_ESC, H_ESC = 1.05, .45
def Escudazo(t):
    """Te lo planta en la cara y suena a campana."""
    h = H_ESC; k = K(t, (.03, 0), (.25, -1), (h, 1, 'a'), (h + .12, 1), (h + .44, 0)); at, ad = max(0, -k), max(0, k); av = K(t, (.22, 0), (h, .34, 'a'), (h + .16, .34), (T_ESC - .14, 0)); EB = esc((-.110 + .02*ad, .860, .330 + .30*ad), (.02, .06, 1), e='pecho'); w = lim((k + 1)/2) if t > .25 else 0.0; w = w if t < h + .12 else lim(ad*1.6)
    P = dict(D=camino(t, (.20, PG['D']), (h, su3(PG['D'], z=.36)), (h + .16, su3(PG['D'], z=.36)), (T_ESC - .10, PG['D']), alto=.07), I=su3(PG['I'], talon=16*ad))
    return lucha(raiz=(0, 0, av*.55), pies=P, cad=(0, -.050 - .04*ad - .03*at, .03*ad), cadg=(3 + 5*ad, -10 + 14*at - 26*ad, 0), pecho=(7 + 11*ad + 2*at, 4 + 24*at - 30*ad, 0), cab=(-5 - 12*ad, 6 - 32*at + 40*ad, 0), escudo=mv(t, EG, (.03, .25, esc((-.330, .800, .200), (-.42, .04, 1), e='pecho')), (h - .16, h, EB), (h + .14, T_ESC - .12, EG)), lanza=lz((.330 + .03*ad, .800, .150 - .16*ad), (-.02, .16 + .2*ad, 1), (0, 1, -.1), 'pecho'), manos=dict(D=MANO_D, I=toma('Escudo')),
                 alas=ala(.40 + .25*ad, alza=16 + 8*ad, barre=6 + 14*ad, codo=6), alitas=(10 + 16*ad, 8), boca=18*ad, viento=(0, 0, -.9*ad), chisme=ch(t, T_ESC, 'agarra'), fx=junta(estrella(t, h, (-.04, .86, 1.12), 3, 1.25, .22), onda(t, h, (-.04, .86, 1.10), .55, .28, .5, 2, (90, 0, 0)), puff(t, h, (.08, .02, .50), 3, 3, .45, .2, .3)))
T_APA, T_TOCA = 2.60, .90
def Aparecer(t):
    """Baja del cielo aleteando, un rayo le marca el lugar, y cae en guardia."""
    if t < T_TOCA:
        u = t/T_TOCA; y = 3.4*(1 - u)**1.5; V_ = vuela_((t - T_TOCA) % T_VOL, amp=36); p = dict(V_, raiz=(0, V_['raiz'][1] + y, 0), fx=lambda e: {})
    elif t < T_TOCA + 1.05:
        p = C.Aterrizar(t - T_TOCA); w = suave(lim((t - T_TOCA)/.14)); p['alas'] = mezcla(bate(TAU*(t - T_TOCA)/T_VOL, 36), _par(p['alas'])[0], w); TC = T_TOCA + .46
        p['fx'] = junta(p['fx'], rayo(t, TC, (-.85, 0, -.8), 0, .95, .34, tam=1.0), rayo(t, TC + .10, (.95, 0, -.7), 1, .95, .32, tam=.9), plumas(t, TC, (0, 1.0, 0), 6, 0, 1.1, .8, .4, .7)); p['luzl'] = 1.0 if t > TC else 0.0
    else: p = Guardia((t - T_APA) % 1.6)
    return p
Aparecer.previo = None; Aparecer.vuelve = REPO['Guardia']; Aparecer.T = T_APA
T_SIESTA = 5.4


# ------------------------------------------------------------------------------ el reloj del juego: algunos clips se apuran para que la pelea no espere
#   clip: [(segundo en el juego, segundo de la animación)...]. Lo leen también los sonidos. «¿Digno?» la deja colgada 1 segundo justo.
RITMO = dict(Digno=((0, 0), (1.0, 1.0), (1.2333, 1.30), (2.0, 2.40), (2.6333, 3.0667), (3.4333, 3.90)),
             Muerte=((0, 0), (1.10, 1.10), (1.50, 1.70), (2.40, 2.85), (2.60, 3.05), (3.40, 4.20), (3.60, 4.45), (4.60, 5.70), (6.40, 8.20)))
def orig(n, t):
    """Del segundo del juego al de la animación."""
    q = RITMO.get(n); return t if q is None else float(np.interp(t, [a for a, _ in q], [b for _, b in q]))
def al_juego(n, s):
    """Del segundo de la animación al del juego."""
    q = RITMO.get(n); return s if q is None else float(np.interp(s, [b for _, b in q], [a for a, _ in q]))

NO_VAN = ('Retrocede_loop', 'Derrotado_loop', 'Duerme_loop', 'Despegar', 'Aterrizar', 'Se_calma')          # el caído se borra
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Aturdida_loop='Aturdido_loop')          # como los busca criatura_comun.gd
def clips():
    o = {}
    for n, q in A.CLIPS.items():
        if n in NO_VAN: continue
        f, T, sale = q
        if n in RITMO:
            T = RITMO[n][-1][0]; g = lambda t, f=f, n=n: f(orig(n, t)); g.previo = getattr(f, 'previo', None); g.vuelve = getattr(f, 'vuelve', None); g.T = T; f = g
        o[NOMBRES.get(n, n)] = (f, T, sale)
    for n, f, T in (('Estocada', Estocada, T_EST), ('Barrido', Barrido, T_BAR), ('Escudazo', Escudazo, T_ESC)): o[n] = (accion(f, 'Guardia', 'Guardia', T, .06, .20), T, 'Guardia')
    o['Aparecer'] = (Aparecer, T_APA, 'Volar'); o['Siesta'] = (accion(lambda t: C.Duerme(t % 4.4), 'Idle', 'Idle', T_SIESTA, .60, .60), T_SIESTA, 'Idle'); return o


def preparar(solo=None, procesos=4):
    """El modelo y los clips del juego ya horneados."""
    m = L.construir(con_clips=False); m.clips.clear()
    for n in m.orden:                                          # lo que deja ver a través va en su propia malla, «PielVelos»
        al = next((v for k, v in VELOS.items() if n.startswith(k)), None)
        if al is None: continue
        for i, (p, no, c, mt) in enumerate(m.piezas[n]['caras']):
            q = f'Velo{al}{mt}'; q in m.mats or m.material(q, m.mats[mt]['base'], emis=m.mats[mt]['emis'] or m.mats[mt]['base'], fuerza=m.mats[mt]['fuerza'], rug=1.0, alfa=al); m.piezas[n]['caras'][i] = (p, no, c, q)
    A.CLIPS = clips(); A.animar(m, solo, procesos); return m, [n for n in m.orden if n.startswith('Fx')]


def agrandar(ruta, k):
    """Multiplica por k todo lo que mide el .glb: vértices, huesos, sus matrices y las pistas de lugar."""
    d = open(ruta, 'rb').read(); lj = struct.unpack('<I', d[12:16])[0]; g = json.loads(d[20:20 + lj]); b = bytearray(d[20 + lj + 8:]); hecho = set()
    def por(i, col=None):
        if i in hecho: return
        hecho.add(i); a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = {'VEC3': 3, 'MAT4': 16}[a['type']]; x = np.frombuffer(b, np.float32, a['count']*n, v['byteOffset']).reshape(-1, n).copy()
        if n == 16: x[:, 12:15] *= k
        else: x *= k
        b[v['byteOffset']:v['byteOffset'] + x.nbytes] = x.tobytes()
        for q in ('min', 'max'):
            if q in a: a[q] = [float(y)*k for y in a[q]]
    for q in g['meshes']: por(q['primitives'][0]['attributes']['POSITION'])
    por(g['skins'][0]['inverseBindMatrices'])
    for q in g['nodes']:
        if 'translation' in q: q['translation'] = [x*k for x in q['translation']]
    for q in g['animations']:
        for c in q['channels']:
            if c['target']['path'] == 'translation': por(q['samplers'][c['sampler']]['output'])
    js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4)
    with open(ruta, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(b)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(b), 0x004E4942) + bytes(b))


if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); m, fx = preparar(set(a[1].split(',')) if len(a) > 1 else None); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    usan, vistas = {}, set(); fxs = [n for n in fx if not n.startswith(MARCAS)]
    for n, T, f, fps in m.clips:
        v = {q for k in range(int(T*fps) + 1) for q in fxs if float(np.max(np.abs(np.asarray(f(k/fps).get(q, {}).get('s', 1.0), float)))) > .05}; vistas |= v; usan[n.replace('_loop', '')] = len(v)
    print('sin_efectos:', [n for n, v in usan.items() if not v], 'pocos:', {n: v for n, v in usan.items() if 0 < v < 6}); print('no se usan:', sorted(set(fxs) - vistas))
    if len(a) < 2: hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=5, vistas=16); print(f'caras que se ven: {quedan} de {hay}', flush=True)
    peso = {n: next((w for k, w in FX_PESO.items() if n.startswith(k)), 1.0) for n in vistas}
    print(m.escribir_juego(ruta, velos=True, fuera=[n for n in fx if n not in vistas], sueltas=sorted(vistas), entera=(N_ENTERA, ENTERA), niveles=[('PielMedia', N_MEDIA, MEDIA), ('PielBaja', N_BAJA, BAJA, 80)], ralear=lambda n: (.012, .0010, .010) if n.startswith(('Fx', 'Tr', 'CintaA', 'CintaB', 'ChCola')) or n in {r[0] for r in m.rem} else (.004, .0004, .004), efectos=(N_FX, peso, 60)))
    agrandar(ruta, ESCALA); print(os.path.getsize(ruta)//1024, 'KB')

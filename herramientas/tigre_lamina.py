"""La lámina de diseño del Tigre Muay Thai: el retrato bajo el ojo de la tormenta, sus vistas, sus armas, la tormenta con su cara, quién es, los detalles y las caras.

    python3 herramientas/tigre_lamina.py diseno [salida.jpg] [--rapido] [--solo=0,3,7]
    python3 herramientas/tigre_lamina.py retrato [salida.jpg]

Las fotos salen con pantera_luz.py. Cada cuadro queda guardado aparte: si se cambia uno, se rehace solo ese.
"""
import hashlib, math, os, pickle, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
import piloto_video, blando          # leer esqueletos
import pantera_luz as L, pantera_selva as S, tigre_templo as TM
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('TIGRE', '/tmp/tigre_poses.glb'); ANTES = os.environ.get('ANTES', '/home/claude/tigre_llegado/Tigre_Muay_Thai/juego/arte3d/monstruos/tigre_muay_thai/modelo.glb'); SAL = os.environ.get('SAL', '/tmp/tigre_muay_thai.jpg'); CACHE = os.environ.get('CUADROS', '/tmp/tigre_cuadros')
NIVEL, TITULO = 'Nv 46', 'TIGRE MUAY THAI'
RAPIDO = '--rapido' in sys.argv
_C = {}
def escena(ruta=None):
    ruta = ruta or GLB
    if ruta not in _C: _C[ruta] = Escena(ruta)
    return _C[ruta]
def lugar(frente=False):
    """El patio, ya convertido. frente: también los pilares del lado de la cámara."""
    if 'lugar' not in _C:
        f = '/tmp/tigre_templo_%s.pkl' % hashlib.md5(open(os.path.join(AQUI, 'tigre_templo.py'), 'rb').read() + open(os.path.join(AQUI, 'tigre_formas.py'), 'rb').read()).hexdigest()[:10]
        if os.path.exists(f): q, TM.LUGARES[:] = pickle.load(open(f, 'rb'))
        else:
            m = TM.templo(); ca = {n: m.piezas[n]['caras'] for n in m.orden}; q = {}
            for g in ('Frente', 'resto'):
                for n in m.orden: m.piezas[n]['caras'] = ca[n] if (n == g or g == 'resto' and n != 'Frente') else []
                q[g] = L.de_mundo(m)
            pickle.dump((q, list(TM.LUGARES)), open(f, 'wb'))
        _C['lugar'] = q
    q = _C['lugar']; return [q['resto']] + ([q['Frente']] if frente else [])
def sin_material(q, *no):
    """Las mismas cosas sin las caras de esos materiales: sin 'Raya', el tigre queda liso."""
    k = np.array([n not in no for n in q.nombres])[q.M]; return L.Cosas(q.T[k], q.C[k], q.E[k], q.M[k], q.nombres)
def nodo(e, clip, n): i = next(i for i, q in enumerate(e.nodos) if q['name'] == n); return e.pose(clip, 0)[i][:3, 3]
NIEBLA = [((x, .25 + .20*(i % 3), z), 1.5 + .4*(i % 2), '#5f8fc0', .20) for i, (x, z) in enumerate(((-4.6, -4.8), (-2.4, -5.6), (.2, -5.9), (2.6, -5.5), (4.8, -4.6), (-5.6, -2.6), (5.7, -2.4), (-1.0, -7.2), (1.6, -7.3)))]
def toma(w, h, clip, g, a, d, foco, fov=30, ojo=(1.0, 17.5, 12.5), muestras=48, sem=5, extra=(), pet=None, cerca=(), liso=False, frente=False, sello=0.0, luces=(), polvo=(), lente=.018, enfoque=None, haces=.12, expo=1.0, fondo=1.0, espejo=1.35, resplandor=1.0, vineta=.30, agua=1.0, moja=1.0, rayo=1.0, lejos=1.0, luzojo=1.0, niebla=1.0, gira=0.0, escena_=None, limpia=True, **luz):
    """Una foto en el patio de la tormenta. ojo: (corrido, altura, radio) en grados, desde hacia dónde mira la cámara. agua: cuánta lluvia; moja: cuánto salpica. liso: sin sus rayas (se las soltó). luz: clave, contra, relleno, fuego, lado, alto, aire."""
    e = escena(escena_); oj = (180 + g + ojo[0], ojo[1], ojo[2]); c = TM.cielo(oj, sem=sem, gira=gira, rayo=rayo, lejos=lejos, luz=luzojo); c = c if fondo == 1.0 else c.tenue(fondo); K = [L.de_modelo(e, e.pose(clip, 0))] + lugar(frente) + list(extra); K[0] = sin_material(K[0], 'Raya', 'OroMojado') if liso else K[0]
    if sello: K.append(TM.sello().tenue(sello))
    cm = camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=foco)
    if cerca: po, r_, u_, f_ = (np.asarray(q, float) for q in cm); en = lambda q: r_*q[0] + u_*q[1] + f_*q[2]; K.append(S.hojas_cerca([(po + en(b), en(di), l, an) for b, di, l, an in cerca]).tenue(.8))
    if pet: K.append(TM.restos(**pet))
    LU = [L.farol(p, col*f, r) for p, col, f, r in luces]; az = np.random.default_rng(12); N = [(p, r, co, al*niebla) for p, r, co, al in NIEBLA] if niebla else []
    for ce, r, n, tam, al, col in polvo:
        for i in range(n): t = az.uniform(0, 2*math.pi); q = az.uniform(.25, 1.1); N.append(((ce[0] + math.cos(t)*r*q, ce[1] + tam*az.uniform(.10, .75), ce[2] + math.sin(t)*r*q), tam*az.uniform(.8, 1.7), col, al*az.uniform(.45, 1.0)))
    lz, am = TM.tormenta(g, oj, extra=LU, **luz)
    return L.foto(w, h, K, cm, fov=fov, luces=lz, amb=am, muestras=muestras, enfoque=enfoque or d, lente=lente, cielo=c, desenfoque=1.4, luna=TM._dir(oj[0], oj[1]), haces=haces, exposicion=expo, espejo_cielo=espejo, resplandor=resplandor, vineta=vineta, extra=TM.juntos(L.nubes(N) if N else None, TM.lluvia(agua, cuerpo=(d*.55, d*1.35), moja=moja, libre=[(nodo(e, clip, 'Cabeza') + np.array([0, .22, .1]), .50)] if limpia else ()) if agua else None))

# ------------------------------------------------------------------------------ el taller azul de las demás láminas, con esta luz
def _taller():
    if 'taller' not in _C:
        r = 60.0; q = np.array([[-r, 0, -r], [r, 0, -r], [r, 0, r], [-r, 0, r]], float); c = np.tile(hx('56719c')*.66, (2, 1)); T, E = [], []; el = [-20, -6, 0] + list(np.linspace(.4, 1, 1)) + list(np.linspace(1, 40, 64)) + [60, 88]; dd = lambda a, e: np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)])*90
        for e0, e1 in zip(el[:-1], el[1:]):
            k = np.clip((e0 + e1)/2/30, 0, 1)**.8; co = hx('5b78a6')*.62*(1 - k) + hx('2c4056')*.92*k
            for j in range(48): A = [dd(math.radians(7.5*(j + a)), math.radians(e)) for a, e in ((0, e0), (1, e0), (1, e1), (0, e1))]; T += [[A[0], A[1], A[2]], [A[0], A[2], A[3]]]; E += [co, co]
        _C['taller'] = L.de_colores((np.array([[q[0], q[2], q[1]], [q[0], q[3], q[2]]]), c, c*0)), L.de_colores((np.array(T), np.zeros((len(T), 3)), np.array(E)))
    return _C['taller']
def cuarto(w, h, clip, g, d, foco, a=4, fov=26, ruta=None, muestras=48, clave=1.0, contra=1.0, lado=38, alto=44, expo=1.0, lente=0.0, ganancia=2.0, emision=1.0, resplandor=.6, t=0.0):
    e = escena(ruta); clip = clip if clip in e.anims else next(iter(e.anims), None); P = L.de_modelo(e, e.pose(clip, t), ganancia=ganancia, emision=emision); piso, dom = _taller(); foco = tuple(nodo(e, clip, foco[0]) + np.array(foco[1:])) if isinstance(foco[0], str) else foco
    lz = [L.sol(g + lado, alto, hx('ffeacb')*2.6*clave, 8), L.sol(g + 200, 32, hx('bcd4ff')*3.0*contra, 9), L.sol(g + 142, 20, hx('ffb482')*2.4*contra, 9), L.sol(g - 66, 14, hx('8aa6ff')*.55, 18)]; am = L.ambiente(hx('8ea6da')*.38, hx('86a0d0')*.40, hx('4a5474')*.24, (180 + g, 28), hx('ffd9b0')*.45, 3, hx('5b78a6')*.50, .10, d + 4.5)
    return L.foto(w, h, [P, piso], camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=foco), fov=fov, luces=lz, amb=am, muestras=muestras, enfoque=d, lente=lente, cielo=dom, vineta=.14, exposicion=expo, resplandor=resplandor, espejo_cielo=1.0)

# ------------------------------------------------------------------------------ la hoja
class Hoja:
    def __init__(s, H, bajada): s.L = Lamina(2400, H, NIVEL, TITULO, bajada); s.J = []
    def pon(s, x, y, w, h, tx, q='cuarto', borde=0, tam=30, **k): s.J.append((x, y, w, h, tx, borde, tam, q, k))
    def texto(s, x, y, tx, tam=38, col=LILA): ImageDraw.Draw(s.L.o).text((x, y), tx, font=letra(tam, 650), fill=col, anchor='lm')
    def dibuja(s, solo=None):
        os.makedirs(CACHE, exist_ok=True); fu = lambda *f: hashlib.md5(b''.join(open(os.path.join(AQUI, x), 'rb').read() for x in f)).hexdigest(); base = dict(claro=fu('pantera_luz.py', 'tigre_templo.py', 'tigre_formas.py'), cuarto=fu('pantera_luz.py')); gl = hashlib.md5(open(GLB, 'rb').read()).hexdigest()
        for i, (x, y, w, h, tx, b, tam, q, k) in enumerate(s.J):
            k = dict(k); k['muestras'] = max(6, k.get('muestras', 56)//(6 if RAPIDO else 1)); f = os.path.join(CACHE, hashlib.md5(repr((base[q], gl, w, h, q, sorted(k.items(), key=str), RAPIDO)).encode()).hexdigest()[:16] + '.png')
            if not os.path.exists(f) and (solo is None or i in solo): t = time.time(); e_ = 2 if RAPIDO else 1; im = dict(claro=toma, cuarto=cuarto)[q](w//e_, h//e_, **k); Image.fromarray(im).save(f); print(i, tx, round(time.time() - t, 1), 's', flush=True)
            if os.path.exists(f): s.L.panel(x, y, w, h, Image.open(f).convert('RGB'), tx, borde=b, tam=tam)

FUE, HIE = hx('ffa04a'), hx('9ad4ff')
RETRATO = dict(clip='Ram', g=-7, a=-11, d=3.85, foco=(.14, 1.20, 0), fov=40, ojo=(1.5, 19.5, 13.5), muestras=96, clave=1.12, contra=1.15, relleno=1.1, lente=.020, enfoque=3.45, haces=.16, sello=.40, pet=dict(n=110, sem=17, lo=(-3.2, .2, -3.0), hi=(3.2, 3.6, .9), libre=((0, 1.7, 0), .95)),
          luces=[((.95, 1.10, 1.50), FUE, .30, .10), ((-1.1, .25, 1.0), HIE, .22, .10), ((.0, 1.30, .85), hx('ffc870'), .16, .08)])          # plantado bajo el ojo de la tormenta, con un puño adelante
APAGADO = dict(g=100, a=1, d=5.4, foco=(-1.62, 1.26, 3.16), fov=29, ojo=(-7, 16, 11.5))
def retrato(salida, lado=1600):
    """El retrato solo, cuadrado."""
    im = toma(lado, lado, **{**RETRATO, **(dict(muestras=14) if RAPIDO else {})}); Image.fromarray(im).save(salida, quality=95); print(im.shape, salida)
def diseno(salida):
    H = Hoja(5370, 'siete veces lo tumbaron. Ocho se levantó'); AG = '#a9cbe6'
    # el retrato y las vistas
    H.pon(20, 140, 2360, 1500, None, 'claro', **{**RETRATO, 'foco': (.02, 1.20, 0)})
    H.pon(2052, 1312, 304, 304, None, ruta=ANTES, ganancia=1.3, emision=.22, clip='x', g=-14, a=5, d=8.5, foco=(0, 1.42, 0), fov=21, borde=7, muestras=32)
    w = 575; y = 1660
    for i, (c, g, a, d, fo, tx) in enumerate((('Reposo', 0, 3, 6.3, (-.02, 1.12, 0), 'de frente'), ('Reposo', -90, 3, 6.3, (0, 1.12, -.14), 'de perfil'), ('Reposo', 164, 6, 6.5, (.16, 1.10, 0), 'su espalda, entera de rayas'), ('Calma', -12, 1, 2.75, (.0, 1.78, .08), 'en la frente le falta una'))): H.pon(20 + 595*i, y, w, 660, tx, clip=c, g=g, a=a, d=d, foco=fo, tam=28, fov=24)
    # las armas: canilla, codo, rodilla y la que nadie espera
    y = 2400; FU = dict(fondo=.86, clave=1.10, contra=1.15, relleno=1.15, vineta=.36)
    H.pon(20, y, w, 720, 'la canilla parte la lluvia', 'claro', clip='Raya_alta', g=4, a=-2, d=7.3, foco=(.0, 1.30, 0), fov=26, ojo=(-3, 12, 10), pet=dict(n=22, sem=5, libre=((-.4, 1.9, 0), .45)), luces=[((1.10, 1.95, .55), HIE, .8, .12)], tam=28, **FU)
    H.pon(615, y, w, 720, 'el codo llama al rayo', 'claro', clip='Codo', g=2, a=-3, d=6.4, foco=(.12, 1.56, 0), fov=26, ojo=(-5, 14, 10), rayo=.45, pet=dict(n=22, sem=9, libre=((.0, 2.1, 0), .45)), luces=[((1.05, 1.62, .55), hx('ffe2a0'), .8, .12)], tam=28, **FU)
    H.pon(1210, y, w, 720, 'la rodilla se trae el agua del piso', 'claro', clip='Volador', g=-10, a=-3, d=7.0, foco=(-.05, 1.70, 0), fov=27, ojo=(4, 12, 10), pet=dict(n=22, sem=6, libre=((-.1, 2.4, 0), .45)), luces=[((.95, 1.75, .85), HIE, .8, .12)], tam=28, **FU)
    H.pon(1805, y, w, 720, 'y la novena arma: la cola', 'claro', clip='Cola', g=4, a=13, d=6.8, foco=(.46, .98, 0), fov=26, ojo=(3, 9, 9), pet=dict(n=22, sem=7, libre=((0, 1.8, 0), .45)), luces=[((1.25, .55, .95), HIE, .9, .12)], tam=28, **FU)
    # la tormenta
    y = 3140; FR = dict(clave=1.05, contra=1.2, relleno=1.2)
    H.pon(20, y, 1270, 640, 'a la octava se levanta con la tormenta detrás', 'claro', clip='Tormenta', g=0, a=-6, d=8.8, foco=(0, 2.42, 0), fov=33, ojo=(0, 24, 9), rayo=.0, luzojo=.20, fondo=.62, pet=dict(n=40, sem=8, libre=((0, 1.8, 0), .5)), luces=[((-1.3, 3.4, -.9), HIE, 2.4, .4), ((1.3, 3.4, -.9), HIE, 2.4, .4), ((0, 1.2, 1.2), hx('ffd070'), .35, .12)], sello=.9, **FR)
    H.pon(1310, y, 1070, 640, 'suelta sus siete rayas: ahora está sin defensa', 'claro', clip='Sueltas', liso=True, g=0, a=-3, d=7.6, foco=(0, 1.78, 0), fov=28.5, ojo=(0, 14.5, 8.6), rayo=.0, fondo=.80, pet=dict(n=34, sem=8, libre=((0, 1.8, 0), .45)), luces=[((0, 2.9, -.2), hx('ffd98a'), 1.2, .3), ((-1.3, 1.2, .1), hx('ffd98a'), .8, .2), ((1.3, 1.2, .1), hx('ffd98a'), .8, .2)], tam=28, **FR)
    # quién es
    w = 774; y = 3860; FD = dict(clave=1.10, contra=1.2, relleno=1.15)
    H.pon(20, y, w, 600, 'honra a su maestro antes de pelear', 'claro', clip='Wai', g=-10, a=3, d=5.3, foco=(.0, .84, 0), fov=27, ojo=(3, 12, 10), pet=dict(n=24, sem=4, libre=((0, 1.4, 0), .45)), **FD)
    H.pon(813, y, w, 600, 'siete lo tumbaron. Siempre se levantó', 'claro', clip='Levanta', g=-4, a=-3, d=5.3, foco=(-.02, .80, 0), fov=27, ojo=(-2, 14, 11), sello=.7, pet=dict(n=30, sem=11, libre=((0, 1.4, 0), .45)), luces=[((-.55, .22, .80), hx('ffe2a0'), .7, .10)], **FD)
    H.pon(1606, y, w, 600, 'el octavo brasero está apagado: es el tuyo', 'claro', clip='De_espaldas', frente=True, **{**APAGADO, **FD})
    # los detalles
    w = 456; y = 4480
    for i, (c, g, a, d, fo, tx) in enumerate((('Reposo', 34, 4, 1.75, ('HombroD', -.10, -.06, .06), 'cicatrices soldadas con oro'), ('Ram', 8, 2, 1.7, ('ManoD', -.02, .02, 0), 'soga de cáñamo, como antes'), ('Calma', -24, 0, 1.35, ('Cabeza', -.14, -.20, .20), 'un colmillo partido, y sigue'), ('Reposo', -34, 6, 1.6, ('Pincel', .02, -.02, 0), 'la cola pega como un puño'), ('Ram2', -8, 2, 2.5, ('CanillaD', -.02, -.02, 0), 'si brilla la rodilla, viene rodilla'))): H.pon(20 + i*(w + 20), y, w, 420, tx, clip=c, g=g, a=a, d=d, foco=fo, tam=27)
    # las caras
    w = 324; y = 4920
    for i, (c, g, fo, tx) in enumerate((('Calma', -12, ('Cabeza', 0, .16, .06), 'calma'), ('Mide', -8, ('Cabeza', 0, .15, .06), 'te mide'), ('Ruge', -10, ('Cabeza', 0, .10, .06), '¡furia!'), ('Golpeado', -6, ('Cabeza', .07, .15, .06), 'le pegaste. Ni se movió'), ('Al_limite', -12, ('Cabeza', 0, .13, .06), 'al límite'), ('Se_para', -10, ('Cabeza', 0, .13, .06), 'y se levanta'), ('Respeto', -8, ('Cabeza', 0, .11, .10), 'respeto'))): H.pon(20 + round(i*(w + 15.3)), y, w, 430, tx, clip=c, g=g, d=2.46, foco=fo, tam=26, a=2)
    solo = next((set(map(int, q[7:].split(','))) for q in sys.argv if q.startswith('--solo=')), None); H.dibuja(solo); H.L.pastilla(2066, 1324, 'como llegó', 26); H.texto(32, 2360, 'Muay Thai antiguo: puños, codos, rodillas y canillas. Antes de pegar, se encienden las rayas del arma que viene.'); H.texto(32, 3820, 'Cada raya es un rival que venció. Siete lo tumbaron antes de perder: esas van con oro. Se llama Ocho por la que falta.'); H.L.guardar(salida)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; {'diseno': diseno, 'retrato': retrato}[a[0] if a else 'diseno'](a[1] if len(a) > 1 else SAL)

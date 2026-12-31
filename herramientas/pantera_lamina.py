"""La lámina de diseño de la Pantera Muay Thai: el retrato en su claro de los mil faroles, sus vistas, sus ocho armas, los rugidos, su disciplina, los detalles y las caras.

python3 herramientas/pantera_lamina.py diseno [salida.jpg] [--rapido] [--solo=0,3,7]
    python3 herramientas/pantera_lamina.py retrato [salida.jpg]

Las fotos salen con pantera_luz.py (la luz rebota, el piso mojado refleja). Cada cuadro queda guardado aparte: si se cambia uno, se rehace solo ese.
"""
import hashlib, math, os, pickle, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
import piloto_video, blando          # leer esqueletos
import pantera_luz as L, pantera_selva as S
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('PANTERA', '/tmp/pantera_poses.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/pantera_selva/modelo.glb'); SAL = os.environ.get('SAL', '/tmp/pantera_muay_thai.jpg'); CACHE = os.environ.get('CUADROS', '/tmp/pantera_cuadros')
NIVEL, TITULO = 'Nv 34', 'PANTERA MUAY THAI'
RAPIDO = '--rapido' in sys.argv
_C = {}
def escena(ruta=None):
    ruta = ruta or GLB
    if ruta not in _C: _C[ruta] = Escena(ruta)
    return _C[ruta]
def ring():
    if 'ring' not in _C:
        f = '/tmp/pantera_ring_%d.pkl' % int(os.path.getmtime(os.path.join(AQUI, 'pantera_selva.py')))
        if os.path.exists(f): q, S.LUGARES[:], S.VELAS[:] = pickle.load(open(f, 'rb'))
        else: q = L.de_mundo(S.claro(False)); pickle.dump((q, S.LUGARES, S.VELAS), open(f, 'wb'))
        _C['ring'] = q
    return _C['ring']
def nodo(e, clip, n): i = next(i for i, q in enumerate(e.nodos) if q['name'] == n); return e.pose(clip, 0)[i][:3, 3]
def toma(w, h, clip, g, a, d, foco, fov=30, luna=(1.0, 17.5, 13), muestras=48, faroles=1.0, sem=5, guarda=None, extra=(), pet=None, sueltos=(), cerca=(), roto=None, sello=0.0, luces=(), polvo=(), lente=.018, enfoque=None, haces=.10, expo=1.0, fondo=1.0, espejo=1.25, resplandor=1.0, vineta=.30, **luz):
    """Una foto en el claro. luna: (corrida, altura, radio) en grados, contada desde hacia dónde mira la cámara. luz: clave, contra, relleno, faroles_, lado, alto, aire (ver pantera_selva.noche)."""
    e = escena(); lu = (180 + g + luna[0], luna[1], luna[2]); c = S.cielo(luna=lu, faroles=faroles, sem=sem, guarda=guarda); c = c if fondo == 1.0 else c.tenue(fondo); K = [L.de_modelo(e, e.pose(clip, 0)), ring()] + list(extra)
    if roto: p0, p1 = nodo(e, clip, 'CanillaD'), nodo(e, clip, 'PieD'); q = p0 + (p1 - p0)*roto.get('t', .62); u = (p1 - p0)*np.array([1, 0, 1]); u = u/np.linalg.norm(u); b = q + u*roto.get('mas', .10); K.append(S.pilar_roto((b[0], 0, b[2]), corte=float(q[1]) - .02, cae=roto.get('cae', (10, 0, -46)), vuela_=roto.get('vuela', (.34, .44, -.05))))          # el pilar, justo donde pega la canilla
    if sello: K.append(S.sello().tenue(sello))
    if sueltos: K.append(S.farolitos(sueltos))
    cm = camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=foco)
    if cerca: po, r_, u_, f_ = (np.asarray(q, float) for q in cm); en = lambda q: r_*q[0] + u_*q[1] + f_*q[2]; K.append(S.hojas_cerca([(po + en(b), en(di), l, an) for b, di, l, an in cerca]))          # hojas en primer plano: (lugar, hacia dónde) medidos desde la cámara (derecha, arriba, adelante)
    if pet: K.append(S.brasas(**pet))
    LU = [L.farol(p, col*f, r) for p, col, f, r in luces] + [L.farol(np.array(p) + np.array([0, .24*s, 0]), hx('ff9a45')*.62*s, .15*s) for p, s, _, _ in sueltos]; az = np.random.default_rng(12); N = []
    for ce, r, n, tam, al, col in polvo:
        for i in range(n): t = az.uniform(0, 2*math.pi); q = az.uniform(.25, 1.1); N.append(((ce[0] + math.cos(t)*r*q, ce[1] + tam*az.uniform(.10, .75), ce[2] + math.sin(t)*r*q), tam*az.uniform(.8, 1.7), col, al*az.uniform(.45, 1.0)))
    lz, am = S.noche(g, lu, extra=LU, **luz)
    return L.foto(w, h, K, cm, fov=fov, luces=lz, amb=am, muestras=muestras, enfoque=enfoque or d, lente=lente, cielo=c, desenfoque=1.6, luna=S._dir(lu[0], lu[1]), haces=haces, exposicion=expo, espejo_cielo=espejo, resplandor=resplandor, vineta=vineta, extra=L.nubes(N) if N else None)

# ------------------------------------------------------------------------------ el taller azul de las demás láminas, con esta luz
def _taller():
    if 'taller' not in _C:
        r = 60.0; q = np.array([[-r, 0, -r], [r, 0, -r], [r, 0, r], [-r, 0, r]], float); c = np.tile(hx('56719c')*.66, (2, 1)); T, E = [], []; el = [-20, -6, 0] + list(np.linspace(.4, 1, 1)) + list(np.linspace(1, 40, 64)) + [60, 88]; dd = lambda a, e: np.array([math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)])*90
        for e0, e1 in zip(el[:-1], el[1:]):
            k = np.clip((e0 + e1)/2/30, 0, 1)**.8; co = hx('5b78a6')*.62*(1 - k) + hx('2c4056')*.92*k
            for j in range(48): A = [dd(math.radians(7.5*(j + a)), math.radians(e)) for a, e in ((0, e0), (1, e0), (1, e1), (0, e1))]; T += [[A[0], A[1], A[2]], [A[0], A[2], A[3]]]; E += [co, co]
        _C['taller'] = L.de_colores((np.array([[q[0], q[2], q[1]], [q[0], q[3], q[2]]]), c, c*0)), L.de_colores((np.array(T), np.zeros((len(T), 3)), np.array(E)))
    return _C['taller']
def cuarto(w, h, clip, g, d, foco, a=4, fov=26, ruta=None, muestras=48, clave=1.0, contra=1.0, lado=38, alto=44, expo=1.0, lente=0.0, ganancia=2.0, emision=1.0, resplandor=.6):
    e = escena(ruta); clip = clip if clip in e.anims else next(iter(e.anims), None); P = L.de_modelo(e, e.pose(clip, 0), ganancia=ganancia, emision=emision); piso, dom = _taller(); foco = tuple(nodo(e, clip, foco[0]) + np.array(foco[1:])) if isinstance(foco[0], str) else foco
    lz = [L.sol(g + lado, alto, hx('ffeacb')*2.6*clave, 8), L.sol(g + 200, 32, hx('bcd4ff')*3.0*contra, 9), L.sol(g + 142, 20, hx('ffb482')*2.4*contra, 9), L.sol(g - 66, 14, hx('8aa6ff')*.55, 18)]; am = L.ambiente(hx('8ea6da')*.38, hx('86a0d0')*.40, hx('4a5474')*.24, (180 + g, 28), hx('ffd9b0')*.45, 3, hx('5b78a6')*.50, .10, d + 4.5)
    return L.foto(w, h, [P, piso], camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=foco), fov=fov, luces=lz, amb=am, muestras=muestras, enfoque=d, lente=lente, cielo=dom, vineta=.14, exposicion=expo, resplandor=resplandor, espejo_cielo=1.0)

# ------------------------------------------------------------------------------ la hoja
class Hoja:
    def __init__(s, H, bajada): s.L = Lamina(2400, H, NIVEL, TITULO, bajada); s.J = []
    def pon(s, x, y, w, h, tx, q='cuarto', borde=0, tam=30, **k): s.J.append((x, y, w, h, tx, borde, tam, q, k))
    def texto(s, x, y, tx, tam=38, col=LILA): ImageDraw.Draw(s.L.o).text((x, y), tx, font=letra(tam, 650), fill=col, anchor='lm')
    def dibuja(s, solo=None):
        os.makedirs(CACHE, exist_ok=True); fu = lambda *f: hashlib.md5(b''.join(open(os.path.join(AQUI, x), 'rb').read() for x in f)).hexdigest(); base = dict(claro=fu('pantera_luz.py', 'pantera_selva.py'), cuarto=fu('pantera_luz.py')); gl = hashlib.md5(open(GLB, 'rb').read()).hexdigest()
        for i, (x, y, w, h, tx, b, tam, q, k) in enumerate(s.J):
            k = dict(k); k['muestras'] = max(6, k.get('muestras', 56)//(6 if RAPIDO else 1)); f = os.path.join(CACHE, hashlib.md5(repr((base[q], gl, w, h, q, sorted(k.items(), key=str), RAPIDO)).encode()).hexdigest()[:16] + '.png')
            if not os.path.exists(f) and (solo is None or i in solo): t = time.time(); e_ = 2 if RAPIDO else 1; im = dict(claro=toma, cuarto=cuarto)[q](w//e_, h//e_, **k); Image.fromarray(im).save(f); print(i, tx, round(time.time() - t, 1), 's', flush=True)
            if os.path.exists(f): s.L.panel(x, y, w, h, Image.open(f).convert('RGB'), tx, borde=b, tam=tam)

AMBAR = hx('ffb14a')
FAR = [((-1.75, .01, -2.2), .86, .3, 0), ((-2.45, .01, -2.6), .95, 1.1, 0), ((1.70, .01, -2.45), .84, 1.7, 0), ((2.35, .01, -1.75), .78, .7, 0), ((-2.35, .55, -1.2), .74, 2.8, .10), ((1.55, 1.75, -1.9), .62, 1.4, -.1), ((-1.62, 1.95, -2.0), .58, .9, -.1), ((-2.55, 2.70, -2.6), .62, 2.2, .1), ((2.55, 2.85, -2.7), .60, .2, .12)]          # un farol por rival, con su huella
RETRATO = dict(clip='Ram', g=-12, a=-8, d=4.18, foco=(.05, 1.205, 0), fov=36, muestras=96, clave=1.25, contra=1.9, relleno=1.3, lente=.024, enfoque=3.82, haces=.16, pet=dict(n=120, sem=17, lo=(-3.2, .2, -3.0), hi=(3.2, 3.6, .7), libre=((0, 1.6, 0), .95)), sueltos=FAR, sello=.62,
          luces=[((-.02, 1.38, .60), AMBAR, .13, .08), ((.40, 1.30, .78), AMBAR, .16, .07), ((-.18, .55, .50), AMBAR, .12, .07), ((.55, .10, .75), AMBAR, .10, .06), ((-.75, .10, .55), AMBAR, .10, .06)])          # el rey del ring: rodilla arriba, los dos puños listos y su sello encendido abajo
def retrato(salida, lado=1600):
    """El retrato solo, cuadrado."""
    im = toma(lado, lado, **{**RETRATO, 'foco': (-.10, 1.205, 0), **(dict(muestras=16) if RAPIDO else {})}); Image.fromarray(im).save(salida, quality=95); print(im.shape, salida)
def diseno(salida):
    H = Hoja(5370, 'mil peleas, mil faroles. Nunca ha perdido'); ambar = AMBAR; TI = '#a8928a'
    # el retrato y las vistas
    H.pon(20, 140, 2360, 1500, None, 'claro', **RETRATO)
    H.pon(2052, 1312, 304, 304, None, ruta=ANTES, ganancia=1.3, emision=.22, clip='x', g=-34, a=12, d=6.4, foco=(0, .62, 0), fov=20, borde=7, muestras=32)
    w = 575; y = 1660
    for i, (c, g, a, d, fo, tx) in enumerate((('Reposo', 0, 3, 6.2, (-.10, 1.13, 0), 'de frente'), ('Reposo', -90, 3, 6.2, (0, 1.13, -.14), 'de perfil'), ('Reposo', 166, 6, 6.4, (-.14, 1.10, 0), 'su espalda: ningún rival la ha visto'), ('Calma', -14, 1, 2.75, (.0, 1.765, .08), 'cada cicatriz, una pelea ganada'))): H.pon(20 + 595*i, y, w, 660, tx, clip=c, g=g, a=a, d=d, foco=fo, tam=28, fov=24)
    # las ocho armas: canillas, codos, rodillas y puños
    y = 2400; FU = dict(fondo=.80, clave=1.2, contra=1.6, relleno=1.3)
    H.pon(20, y, w, 720, 'canilla contra piedra: pierde la piedra', 'claro', clip='Canillazo', g=4, a=-1.5, d=6.9, foco=(.20, 1.28, 0), fov=26, luna=(-4, 9, 10), roto=dict(t=.62), pet=dict(n=20, sem=5, libre=((-.4, 1.9, 0), .45)), luces=[((.70, 1.62, .55), ambar, .9, .10)], polvo=[((-.22, 0, .12), .34, 12, .34, .55, TI)], tam=28, **FU)
    H.pon(615, y, w, 720, 'el codo corta', 'claro', clip='Codazo', g=4, a=-4, d=5.7, foco=(.06, 1.28, 0), fov=26, luna=(2, 11, 10), pet=dict(n=20, sem=9, libre=((.1, 2.0, 0), .45)), luces=[((.80, 1.76, .70), ambar, .9, .10)], tam=28, **FU)
    H.pon(1210, y, w, 720, 'el rodillazo que llega volando', 'claro', clip='Volador', g=-10, a=-4, d=6.3, foco=(-.10, 1.90, 0), fov=26, luna=(3, 10, 10), pet=dict(n=20, sem=6, libre=((-.1, 2.5, 0), .45)), luces=[((.60, 1.95, .90), ambar, .9, .10)], tam=28, **FU)
    H.pon(1805, y, w, 720, 'el gancho que dibuja la luna', 'claro', clip='Gancho', g=2, a=-7, d=7.1, foco=(.18, 1.74, 0), fov=27, luna=(-2, 12, 10.6), pet=dict(n=20, sem=7, libre=((-.4, 2.4, 0), .45)), luces=[((.85, 2.0, .60), ambar, 1.2, .12)], polvo=[((.05, 0, 0), .55, 18, .42, .55, TI)], tam=28, **FU)
    y = 3140; FR = dict(fondo=.74, clave=1.1, contra=1.5, relleno=1.3)
    H.pon(20, y, 1270, 640, 'rugido alto: agáchate', 'claro', clip='Rugido', g=8, a=0, d=6.4, foco=(.62, 1.14, 0), fov=25, luna=(-5, 8.5, 9), pet=dict(n=26, sem=8, libre=((.24, 1.8, 0), .45)), luces=[((1.62, 1.22, 1.05), hx('ff8a2c'), 4.2, .26)], polvo=[((.1, 0, .2), .5, 14, .36, .5, TI)], **FR)
    H.pon(1310, y, 1070, 640, 'rugido bajo: salta', 'claro', clip='Rugido_bajo', g=8, a=2, d=6.2, foco=(.66, .88, 0), fov=25, luna=(-5, 8.5, 9), pet=dict(n=26, sem=8, libre=((.4, 1.3, 0), .45)), luces=[((1.62, .62, 1.05), hx('ff8a2c'), 4.2, .26)], polvo=[((1.75, 0, .7), .55, 18, .42, .55, TI)], **FR)
    # la disciplina
    w = 774; y = 3860; FD = dict(clave=1.2, contra=1.6, relleno=1.3)
    H.pon(20, y, w, 600, 'saluda antes de pegar. Siempre', 'claro', clip='Wai_khru', g=-4, a=2, d=4.8, foco=(.0, .98, 0), fov=27, luna=(3, 10, 10), pet=dict(n=24, sem=4, libre=((0, 1.4, 0), .45)), sueltos=[((-1.25, .01, -.9), .74, .4, 0), ((1.22, .01, -1.1), .80, 1.2, 0), ((.72, .01, -2.1), .72, 2.0, 0), ((-.80, .01, -2.3), .70, .9, 0)], **FD)
    H.pon(813, y, w, 600, 'no le pega al caído: espera a que te pares', 'claro', clip='Espera', g=2, a=-13, d=4.7, foco=(0, 1.24, 0), fov=31, luna=(0, 19, 12), pet=dict(n=30, sem=11, libre=((0, 2.0, 0), .45)), tam=29, **FD)
    H.pon(1606, y, w, 600, 'y si no te paras, suelta tu farol', 'claro', clip='Suelta', g=-8, a=-8, d=5.8, foco=(.0, 1.72, 0), fov=29.5, luna=(-3, 14, 10), pet=dict(n=24, sem=12, libre=((0, 2.0, 0), .45)), sueltos=[((-.08, 2.62, .30), .86, 1.3, .06)], **FD)
    # los detalles
    w = 456; y = 4480
    for i, (c, g, a, d, fo, tx) in enumerate((('Jab', -4, 3, 2.05, ('ManoD', -.06, .06, 0), 'manos de soga, nudo a nudo'), ('Espera', 38, 6, 2.0, ('Trofeos', -.05, -.08, 0), 'brazaletes de los que perdieron'), ('Espera', -42, 5, 2.0, ('FarolB', .06, -.05, 0), 'el farol en blanco: el tuyo'), ('Aviso', -26, 3, 2.35, ('RodillaD', -.06, -.03, 0), 'si brilla la rodilla, viene rodilla'), ('Teep', 47, 5, 2.3, ('PuntaD', -.02, .04, 0), 'lo último que ves'))): H.pon(20 + i*(w + 20), y, w, 420, tx, clip=c, g=g, a=a, d=d, foco=fo, tam=27)
    # las caras
    w = 324; y = 4920
    for i, (c, g, d, fo, tx) in enumerate((('Calma', -12, 2.5, ('Cabeza', 0, .16, .06), 'calma'), ('Mide', -8, 2.5, ('Cabeza', 0, .15, .06), 'te mide'), ('Furia', -12, 2.5, ('Cabeza', 0, .13, .06), '¡furia!'), ('Le_gusto', -16, 2.5, ('Cabeza', .02, .15, .06), 'le pegaste. Le gustó'), ('Ni_pestanea', -6, 2.5, ('Cabeza', .07, .15, .06), 'ni pestañea'), ('Al_limite', -12, 2.5, ('Cabeza', 0, .13, .06), 'al límite: sigue'), ('Respeto', -8, 2.5, ('Cabeza', 0, .12, .10), 'respeto'))): H.pon(20 + round(i*(w + 15.3)), y, w, 430, tx, clip=c, g=g, d=2.42, foco=fo, tam=26, a=2)
    solo = next((set(map(int, q[7:].split(','))) for q in sys.argv if q.startswith('--solo=')), None); H.dibuja(solo); H.L.pastilla(2066, 1324, 'antes', 28); H.texto(32, 2360, 'Ocho armas: puños, codos, rodillas y canillas. Primero se enciende la que te va a pegar.'); H.texto(32, 3820, 'Por cada rival que cae suelta un farol, con su huella. Ya van mil. No habla: saluda, mide y pega.'); H.L.guardar(salida)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; {'diseno': diseno, 'retrato': retrato}[a[0] if a else 'diseno'](a[1] if len(a) > 1 else SAL)

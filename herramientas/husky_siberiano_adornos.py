"""Lo que se le suma al Husky siberiano jugable: los adornos de la ropa épica y de la legendaria, y las piezas escondidas que cada animación prende donde le sirven.

  épica       el frío del norte cristalizó en amatista: carámbanos en el hombro, en la capucha y en el arma
  legendaria  la noche se le quedó en la ropa: estrellas en la tela, un hilo de aurora en los bordes y una cinta de aurora que flota detrás de él

Las piezas sueltas (copos, sapos, secretos, pulgas, hielo) se modelan en el origen mirando hacia adelante. husky_siberiano_efectos.py usa estas mismas formas para lo que el juego suelta en
el mundo: el sapo que aprieta en la mano es el mismo que después cae al suelo.
"""
import math, random, types
import numpy as np
import husky_siberiano as H
from husky_siberiano import *
import husky_siberiano_ropa as RO, husky_siberiano_vivo as VI
from husky_siberiano_copias import GV
W1 = V(1, 1, 1); AM = RO.AM; viste = VI.viste
EFECTOS = tuple(q for q in GV.EFECTOS if q not in ('OvilloG', 'Hebra')) + ('Copito', 'CopoF', 'SapoG', 'Burbuja', 'Anillo', 'KunaiG', 'Soga', 'Esquirla', 'Nieve', 'Secreto', 'PulgaG', 'HuesoF', 'LoboF', 'Luna', 'Humito', 'OjoF', 'TinteF', 'Hoyo')

# ------------------------------------------------------------------------------ las formas
def copito(m, r=.040, mat='Nieve', c=(0, 0, 0)):
    c = np.asarray(c, float)
    for k in range(3): a = math.pi*k/3 + math.pi/6; d = V(math.cos(a), math.sin(a), 0); m.gema(c, d, r*.17, r, W1, mat, n=4, h2=r); [m.gema(c + d*r*.62*z + cruz(Z, d)*r*.13*w, uni(d*z*.7 + cruz(Z, d)*w), r*.10, r*.24, W1, mat, n=4) for z in (1, -1) for w in (1, -1)]
def copo_volador(m, r=.172): RO.copo_acero(m, V(0, 0, 0), Z, r, Y)
def sapo(m, k=1.0, mat='Metal'):
    """El sapo del frasco, ya fuera de él: gordo, con los ojos saltados y muy tranquilo. El corcho le quedó en la mano al ninja."""
    v0, v1, v2, v3 = c_('#dcf78c', '#92d44e', '#4e9c3d', '#2a5f30'); o1, ng = c_('#ffd05a', '#1b1524'); li = lambda u, kk, c, n: mz(v3, v1, RO.sube(n, .42, .5, .15)); cl = lambda u, kk, c, n: mz(v1, v0, RO.sube(n)); K = lambda *p: V(*p)*k
    m.loft([ovalo(K(0, y, dz), X, Z, w*k, t*k, n=16, p=2.25, fase=.5) for y, w, t, dz in ((-.105, .060, .055, .0), (-.095, .118, .104, .0), (-.055, .146, .126, .006), (-.005, .138, .120, .008), (.040, .110, .100, .012), (.070, .070, .066, .018), (.082, .020, .020, .022))], li, mat, jit=.04)
    m.loft([ovalo(K(0, -.030 + y, .070 + z), X, Y*.96 + Z*.2, w*k, h*k, n=14, p=2.2, fase=.5) for y, z, w, h in ((0, -.010, .100, .066), (0, .040, .094, .060), (0, .058, .064, .040), (0, .066, .010, .008))], cl, mat, (False, True), jit=.03)
    for z in (1, -1):
        e = K(z*.062, .076, .058); bola(m, e, (.040*k, .038*k, .038*k), li, mat, n=11); n_ = uni(V(z*.42, .12, 1)); m.gema(e + n_*.029*k, n_, .028*k, .013*k, o1, mat, n=11); m.trazo([(e + n_*.0425*k + X*x*k, n_) for x in (-.018, 0, .018)], .0075*k, .003, ng, 'Piel', lambda w: 1)
        bola(m, K(z*.120, -.070, -.010), (.046*k, .050*k, .060*k), li, mat, n=9); bola(m, K(z*.085, -.100, .085), (.040*k, .014*k, .036*k), li, mat, n=8); [m.gema(K(z*(.068 + .022*i), -.102, .118 - .008*abs(i - 1)), V(z*.2*(i - 1), 0, 1), .011*k, .020*k, v1, mat, n=6) for i in range(3)]
    m.trazo([(K(x*.082, .016 - .022*(1 - x*x), .122 - .032*x*x), uni(V(x*.4, .1, 1))) for x in np.linspace(-1, 1, 9)], .0080*k, .004, v3, 'Piel', lambda w: 1); [m.gema(K(x, y, z), uni(V(x, y + .05, z)), .014*k, .006*k, v0, mat, n=7) for x, y, z in ((-.100, .030, .040), (.108, .020, .030), (.060, .066, -.040), (-.050, .070, -.050), (.0, .060, -.070), (-.110, -.010, -.050))]
def burbuja(m, r=.045):
    m.gema(V(0, 0, 0), Y, r, r, W1, 'Veneno', n=8); bola(m, V(0, 0, 0), (r, r*.98, r), W1, 'Veneno', n=9, jit=0); m.gema(V(-.35*r, .45*r, .80*r), uni(V(-.4, .5, .8)), r*.24, r*.10, W1, 'Brillo', n=6)
def anillo(m, r=.16, w=.0055, mat='Escarcha', n=40): m.tubo([V(math.sin(t)*r, math.cos(t)*r, 0) for t in np.linspace(0, 2*math.pi, n + 1)], [w]*(n + 1), W1, mat, n=4, jit=0, tapas=(False, False))
def kunai(m, k=1.0):
    """Hecho con un clavo del trineo: hoja de rombo, mango envuelto en cuerda y la argolla."""
    A0, A1, A2, A3, A4 = c_('#f2f9ff', '#b9c9df', '#8193b2', '#525f7e', '#2c344a'); R1_, R2_ = c_('#ee4b42', '#c12b36'); P = lambda *q: V(*q)*k
    for z in (1, -1): m.loft([np.array([P(-w, 0, y), P(0, z*g, y), P(w, 0, y), P(0, 0, y)]) for y, w, g in ((.030, .012, .012), (.075, .050, .017), (.235, .003, .003))], lambda u, kk, c, n, z=z: A0 if n[0]*z > 0 else A2, 'Metal', jit=.02)
    m.tubo([P(0, 0, .035), P(0, 0, -.085)], [.0150*k, .0140*k], lambda u, kk, c, n: (R1_, R2_)[int(u*9) % 2], 'Tela', n=8); aro(m, P(0, 0, -.115), X, .030*k, .0080*k, A2, n=14, n2=5)
def esquirla(m, i, k=1.0):
    az = random.Random(60 + i); c0, c1, c2 = c_('#eafaff', '#9fdcff', '#4fa3e0'); L, w = az.uniform(.050, .110)*k, az.uniform(.016, .030)*k; m.loft([np.array([V(math.cos(t)*w*q, y, math.sin(t)*w*q*.7) for t in (2*math.pi*(j + .3*(i % 2))/5 for j in range(5))]) for y, q in ((-L*.6, .15), (-L*.2, 1), (L*.35, .75), (L, .02))], lambda u, kk, c, n: (c0, c1, c2, c1, c0)[kk % 5], 'Cristal', jit=.06)
def pelota_nieve(m, i, k=1.0): az = random.Random(80 + i); s = az.uniform(.026, .060)*k; m.gema(V(0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), s, s*.8, mz(c_('#c9d8ee')[0], c_('#ffffff')[0], az.random()), 'Pelo', n=7, h2=s*.7)
def secreto(m, mat, k=1.0, cara=0):
    """Un secreto que se le escapó del frasco: una gota de aurora con carita. Todos tienen cara de no haber dicho nada. cara: 0 = se tapa la boca, 1 = ¡oh!, 2 = se ríe callado."""
    ng = c_('#0d1230')[0]; P = lambda *q: V(*q)*k; m.loft([ovalo(P(x, y, z), X, Z, r*k, r*.92*k, n=12, p=2, fase=.5) for y, r, x, z in ((-.066, .012, 0, 0), (-.056, .036, 0, 0), (-.026, .056, 0, 0), (.010, .054, .002, 0), (.044, .040, .008, -.004), (.078, .025, .018, -.010), (.112, .014, .034, -.014), (.142, .003, .054, -.012))], W1, mat, jit=0, jit_p=0)
    for z in (1, -1): m.gema(P(z*.021, .006, .0515), uni(V(z*.35, .05, 1)), .0105*k, .005*k, ng, 'Pelo', n=9, aplana=1.45); m.gema(P(z*.021 + .003, .012, .0565), V(0, 0, 1), .0036*k, .002*k, W1, 'Brillo', n=6)
    if cara == 1: m.gema(P(0, -.021, .0530), uni(V(0, -.2, 1)), .0085*k, .004*k, ng, 'Pelo', n=9, aplana=1.3)
    elif cara == 2: m.trazo([(P(x*.016, -.018 - .008*(1 - x*x), .0550 - .002*x*x), uni(V(x*.3, -.2, 1))) for x in np.linspace(-1, 1, 7)], .0052*k, .002, ng, 'Pelo', lambda w: 1)
    else: [bola(m, P(z*.012, -.022, .0560), (.013*k, .010*k, .008*k), W1, mat, n=7, jit=0) for z in (1, -1)]
def pulga(m, k=1.0, luz=None):
    """Una pulga con las patas de atrás demasiado largas y cara de estar en una fiesta."""
    b0, b1, b2 = c_('#7a4a86', '#4f2a5e', '#2c1638'); col = lambda u, kk, c, n: mz(b2, b0, RO.sube(n)); P = lambda *q: V(*q)*k; m.loft([ovalo(P(0, .050 + y, z), X, Y, w*k, h*k, n=10, p=2.1, fase=.5) for z, y, w, h in ((-.062, -.010, .010, .012), (-.045, .000, .030, .036), (-.010, .008, .040, .048), (.024, .004, .034, .040), (.046, .000, .024, .028), (.052, 0, .004, .005))], col, 'Piel', jit=.05)
    bola(m, P(0, .056, .064), (.028*k, .028*k, .026*k), col, 'Piel', n=9)
    for z in (1, -1): m.gema(P(z*.014, .062, .087), uni(V(z*.4, .15, 1)), .0115*k, .005*k, W1, 'Pelo', n=8); m.gema(P(z*.014, .061, .0925), uni(V(z*.4, .1, 1)), .0052*k, .003*k, b2, 'Pelo', n=7); m.tubo([P(z*.010, .080, .070), P(z*.022, .108, .086)], [.0040*k, .0022*k], b2, 'Piel', n=4); m.tubo([P(z*.030, .046, -.020), P(z*.058, .096, -.040), P(z*.064, .004, -.066), P(z*.066, .002, -.040)], [.0105*k, .0085*k, .0055*k, .0045*k], b1, 'Piel', n=5); [m.tubo([P(z*.026, .036, q), P(z*.050, .030, q + .010), P(z*.054, .002, q + .018)], [.0062*k, .0055*k, .0038*k], b1, 'Piel', n=4) for q in (.010, .036)]
    if luz: m.gema(P(0, .094, -.012), Y, .012*k, .010*k, W1, luz, n=6)
def hueso_f(m, k=1.0, mat='Aurora1'):
    a, b = V(-.15, 0, 0)*k, V(.15, 0, 0)*k; m.tubo([a, a*.4, b*.4, b], [.040*k, .030*k, .030*k, .040*k], W1, mat, n=8, jit=0); [bola(m, c + V(z*.024, s*.034, 0)*k, (.042*k, .040*k, .036*k), W1, mat, n=9, jit=0) for c, z in ((a, -1), (b, 1)) for s in (1, -1)]
    for z in (1, -1): m.gema(V(z*.030, .012, .030)*k, Z, .0095*k, .005*k, c_('#0d1230')[0], 'Pelo', n=8, aplana=1.4)
def lobo(m, k=1.0, mat='Aurora1', mat2='Aurora2', cuerpo=True):
    """Un lobo hecho de aurora, el primero de una manada que solo él ve: cabeza de lobo, orejas en punta y el cuerpo que se deshace en el aire como humo."""
    P = lambda *q: V(*q)*k; ng = c_('#0d1230')[0]
    m.loft([ovalo(P(0, y, z), X, uni(V(0, 1, -.15)), w*k, h*k, n=12, p=2.3, fase=.5) for z, y, w, h in ((-.150, .000, .060, .070), (-.105, .010, .118, .118), (-.030, .012, .128, .122), (.040, .000, .098, .096), (.095, -.022, .058, .056), (.175, -.036, .044, .040), (.215, -.036, .024, .024))], W1, mat, jit=0, jit_p=0)
    m.gema(P(0, -.018, .218), Z, .020*k, .012*k, ng, 'Pelo', n=8, aplana=.75)
    for s in (1, -1):
        m.loft([np.array([P(s*(.070 + x*w + .020*t), .095 + .155*t, -.050 + z*w*.5 - .03*t) for x, z in ((-1, 0), (0, 1), (1, 0), (0, -1))]) for t, w in ((0, .046), (.45, .032), (1, .002))], W1, mat2, jit=0, jit_p=0); n_ = uni(V(s*.55, .25, 1)); m.gema(P(s*.056, .034, .066), n_, .0150*k, .006*k, W1, 'Brillo', n=7, aplana=.65)
        for i, (g, y, L) in enumerate(((35, -.02, .10), (70, .02, .12), (105, -.03, .13), (60, -.08, .10))): d = V(s*math.sin(math.radians(g)), -.35, -math.cos(math.radians(g))*.9); m.mechon(P(s*.095, y, -.04 - .02*i), d, L*k, .040*k, .014*k, W1, W1, arriba=V(s, .4, 0), quilla=.6, mat=(mat, mat2)[i % 2], jit=0, jit_p=0)
    if not cuerpo: return
    for i in range(5):                                                                                                  # el cuerpo: cintas que ondean hacia atrás y se afinan
        x = (i - 2)*.055; m.tubo([P(x*(1 + .9*t), -.03 - .10*abs(i - 2)*.5*t + .06*math.sin(t*5 + i), -.10 - .70*t) for t in np.linspace(0, 1, 9)], [k*(.075 - .012*abs(i - 2))*(1 - t)**.8 + .001 for t in np.linspace(0, 1, 9)], W1, (mat, mat2, mat, mat2, mat)[i], n=6, jit=0)
def luna(m, r=.50, gr=.155, abre=205, mat='Tajo'):
    """El tajo que queda en el aire: una luna creciente con filo por fuera, parada en el plano XY. El medio del arco mira hacia +X."""
    a = math.radians(abre/2); L = []
    for t in np.linspace(-a, a, 27): w = gr*max(.02, math.cos(t/a*math.pi/2))**.8; e = V(math.cos(t), math.sin(t), 0); L.append(np.array([e*r, e*(r - w*.45) + Z*.014*w/gr, e*(r - w), e*(r - w*.45) - Z*.014*w/gr]))
    m.loft(L, W1, mat, jit=0, jit_p=0)
def humito(m, i, k=1.0, c=('#26293c', '#7d86a8')): az = random.Random(120 + i); a, b = c_(*c); [bola(m, V(az.uniform(-.06, .06), az.uniform(-.03, .06), az.uniform(-.06, .06))*k, az.uniform(.050, .085)*k, lambda u, kk, cc, n: mz(a, b, .5 + .5*n[1]), 'Pelo', n=8, jit=.03) for _ in range(3)]
def ojo_f(m, k=1.0, mat='Aurora4'):
    """El mal de ojo: un ojo de aurora que se abre de lado, con la pupila de perro."""
    ng = c_('#0d1230')[0]; al = [V(math.cos(t)*.20, math.sin(t)*.085*(1 if math.sin(t) > 0 else .8), 0)*k for t in np.linspace(0, 2*math.pi, 29)]; m.tubo(al, [.0130*k]*29, W1, mat, n=5, jit=0, tapas=(False, False)); m.gema(V(0, 0, 0), Z, .066*k, .022*k, W1, 'Aurora1', n=14); m.gema(V(0, 0, .015*k), Z, .030*k, .012*k, ng, 'Pelo', n=10); m.gema(V(-.018, .024, .026)*k, Z, .012*k, .005*k, W1, 'Brillo', n=7); [m.mechon(V(math.cos(t)*.20, math.sin(t)*.09, 0)*k, V(math.cos(t), math.sin(t)*1.6, 0), .060*k, .012*k, .008*k, W1, W1, arriba=Z, quilla=1, mat=mat, jit=0, jit_p=0) for t in np.linspace(.35, math.pi - .35, 5)]
def hoyo(m, k=1.0):
    """La huella que queda en la nieve al caer fuerte."""
    c0, c1, c2 = c_('#ffffff', '#cfdcef', '#93abd0'); az = random.Random(3); K_ = [1 + az.uniform(-.10, .10) for _ in range(16)]; an = lambda q, h: np.array([V(math.cos(t)*q*K_[i], h, math.sin(t)*q*K_[i])*k for i, t in enumerate(2*math.pi*j/16 for j in range(16))]); m.loft([an(.30, -.01), an(.25, .045), an(.20, .040), an(.15, .010), an(.01, .006)], lambda u, kk, c, n: mz(c1, c0, RO.sube(n)) if u < .55 else mz(c2, c1, .5*(kk % 2)), 'Pelo', jit=.06)

def efectos(m):
    """Piezas escondidas que cada animación prende donde le sirven. Los corazones, las notas y demás son los del Maine Coon."""
    GV.MC = types.SimpleNamespace(NOMBRE=NOMBRE, ovillo_suelto=lambda m, p, r: m.pieza('OvilloG', (0, 0, 0), None)); GV.efectos(m)
    for n in [n for n in m.orden if n.startswith(('Hebra', 'OvilloG'))]: del m.piezas[n]; m.orden.remove(n)
    e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002)
    for i in range(12): e(f'Copito{i}'); copito(m, (.034, .044, .054)[i % 3])
    for i in range(5): e(f'CopoF{i}'); copo_volador(m, .150)
    e('SapoG'); sapo(m)
    for i in range(8): e(f'Burbuja{i}'); burbuja(m, (.030, .044, .058)[i % 3])
    for i in range(3): e(f'Anillo{i}'); anillo(m)
    e('KunaiG'); kunai(m, 1.15)
    for i in range(12): e(f'Soga{i}'); RO.cuerda(m, [V(0, 0, z) for z in np.linspace(-.052, .052, 4)], .0135, c_('#ee4b42')[0], c_('#c12b36')[0], n=6)
    for i in range(8): e(f'Esquirla{i}'); esquirla(m, i)
    for i in range(12): e(f'Nieve{i}'); pelota_nieve(m, i)
    for i in range(8): e(f'Secreto{i}'); secreto(m, AM[i % 4], 1.0, (0, 1, 2)[i % 3])
    for i in range(6): e(f'PulgaG{i}'); pulga(m, 1.0, AM[i % 4])
    e('HuesoF'); hueso_f(m)
    for i in range(2): e(f'LoboF{i}'); lobo(m, 1.0, *((AM[0], AM[1]), (AM[2], AM[3]))[i])
    for i in range(3): e(f'Luna{i}'); luna(m)
    for i in range(8): e(f'Humito{i}'); humito(m, i)
    e('OjoF'); ojo_f(m)
    e('Hoyo'); hoyo(m)

# ------------------------------------------------------------------------------ la épica: carámbanos de amatista
def cristal(m, p, d, L, r, az, tono=0):
    d = uni(d); S, N = marco(d, Z if abs(d[2]) < .8 else X); a0 = az.uniform(0, 1); AMA = c_('#fbf0ff', '#e2bcff', '#b07af2', '#7042c6'); q = lambda t, k: np.array([p + d*L*t + (S*math.cos(a) + N*math.sin(a))*r*k for a in (2*math.pi*(i + a0)/6 for i in range(6))]); m.loft([q(-.10, .62), q(.20, 1.0), q(.58, .72), q(1.0, .03)], lambda u, k, c, n: AMA[(k*2 + tono + (u > .6)) % 4] if u < .6 else AMA[k % 2], 'Cristal', (False, False), jit=.05)
def racimo(m, p, d, r, az, n=5):
    """Hielo de amatista: una punta grande y las demás abriéndose alrededor."""
    d = uni(d); S, N = marco(d, Y if abs(d[1]) < .9 else Z); p = np.asarray(p, float); cristal(m, p, d, r*1.25, r*.26, az); [cristal(m, p + (S*math.cos(a) + N*math.sin(a))*r*.20, d*(1.1 if i % 2 else .7) + (S*math.cos(a) + N*math.sin(a))*.75, r*(.80 if i % 2 else .58), r*.18, az, i) for i, a in enumerate(2*math.pi*(j + .3)/n for j in range(n))]
def pega(m, en, p, hacia):
    q = m.pegar(en, [p], [uni(np.asarray(hacia, float) - np.asarray(p, float))])[0]; return q if q is not None else None
def epico(m):
    az = random.Random(31); G_, a, f, n = VI._ejes_arma(); s = np.cross(a, f); HD, HI = HOMBRO, HOMBRO*V(-1, 1, 1)
    def en_hombros(L):
        for l, (dx, dy, dz), d, r in L: m.en('Hombrera' + l); sg = 1 if l == 'D' else -1; H_ = HD if l == 'D' else HI; q = pega(m, ['Hombrera' + l], H_ + V(sg*dx, dy, dz)*3, H_); racimo(m, q[0] - q[1]*.012 if q else H_ + V(sg*dx, dy, dz), V(sg*d[0], d[1], d[2]), r, az)
    def en_casco(L):
        m.en('Casco')
        for g, y, r, k in L:
            t = math.radians(g); p = h_(math.sin(t)*1.0, y, math.cos(t)*1.0 - .02); q = pega(m, ['Casco'], p, h_(0, y - .05, -.02))
            if q: racimo(m, q[0] - q[1]*.014, uni(q[1] + Y*k), r, az, 4)
    def espada(): m.en('Mandoble'); racimo(m, G_ + a*(.115*VI.K_ESPADA) - f*.050, -f + a*.55, .110, az, 4); racimo(m, G_ + a*(.115*VI.K_ESPADA) + f*.052, f*.9 + a*.35, .078, az, 4)
    def copo_():
        m.en('Shuriken'); g, a2, f2, n2 = VI._ejes_otra(); c = g + f2*VI.LUGAR_SHU; [cristal(m, c + n2*z*.008, n2*z + a2*.2, .040, .013, az) for z in (1, -1)]
    def baculo(): m.en('Mandoble'); [racimo(m, G_ + a*y + n*x, n*x*14 + a*.7, r, az, 4) for y, x, r in ((.80, .036, .110), (.64, -.036, .090), (-.26, .032, .078))]
    def hachas():
        for nom, (g, a_, f_, n_) in (('Mandoble', VI._ejes_arma()), ('Hacha2', VI._ejes_otra())): m.en(nom); [racimo(m, g + a_*(.36*VI.K_HACHA) - f_*.050 + n_*z*.010, -f_ + a_*.45 + n_*z*.25, .108, az, 4) for z in (1, -1)]
    viste(m, 'armadura_epico', en_hombros, (('D', (.10, .10, .02), (.8, 1, .1), .175), ('I', (.10, .11, .0), (.7, 1, -.1), .150))); viste(m, 'armadura_brujo_epico', en_hombros, (('D', (.11, .09, .0), (.8, 1, .1), .165), ('I', (.11, .09, .0), (.8, 1, .1), .165))); viste(m, 'armadura_berserker_epico', en_hombros, (('I', (.10, .13, .04), (.7, 1, .3), .185),))
    viste(m, 'casco_epico', en_casco, ((-52, .125, .105, .9), (52, .125, .105, .9), (-78, .085, .085, .7), (78, .085, .085, .7))); viste(m, 'casco_brujo_epico', en_casco, ((-62, .24, .115, .8), (62, .24, .115, .8))); viste(m, 'casco_berserker_epico', en_casco, ((-78, .22, .100, .9), (78, .22, .100, .9)))
    viste(m, 'arma_epico', espada); viste(m, 'arma_epico', copo_); viste(m, 'arma_brujo_epico', baculo); viste(m, 'arma_berserker_epico', hachas)

# ------------------------------------------------------------------------------ la legendaria: la noche con su aurora
def nu_mats(m, ranura): return [(f'{b}|{ranura}_legendario', m.mats[b]) for b in ('Tela', 'Aurora1', 'Aurora2')]
def segunda(m, piezas, ranura, col, alza=.0035, mat='Tela', si=None):
    """Una segunda piel de aurora sobre lo que ya lleva puesto: las mismas caras, apenas más afuera, cada una con el color de su lugar."""
    for n in piezas:
        q = m.piezas[n]['caras']; nu = []
        for f in q:
            b, _, r = f[3].partition('|')
            if r != ranura or (si is not None and not si(f)): continue
            no = np.asarray(f[1], float); no = no if no.ndim == 1 else no.mean(0); P = f[0] + uni(no)*alza; c = col(P.mean(0)); nu.append([P, f[1], c if np.ndim(f[2]) == 1 else np.tile(c, (len(P), 1)), f'{mat}|{ranura}_legendario'])
        q += nu
    for q in nu_mats(m, ranura): m.mats.setdefault(*q)
def au(u, claro=.0): c = RO.aurora(u); return mz(c, W1, claro)
def rojiza(f): c = np.asarray(f[2], float); c = c if c.ndim == 1 else c.mean(0); return c[0] > c[2]*1.35 and c[0] > c[1]*1.6                                                        # lo que era rojo: cuerda, bufanda y ribetes
def legendario(m):
    def estrellas(t):
        if 'Estrellitas' + t in m.piezas: return
        f = RO.torso_en(VI.Quieto(m)); az = random.Random(77); m.pieza('Estrellitas' + t, (0, 0, 0), 'Torso'); m.blandas['Estrellitas' + t] = VI.pesos_torso
        for i in range(40): g = az.uniform(-150, 150); y = az.uniform(.95, 1.28); p, n = superficie(lambda a, b: f(a, b, .050 if t == '' else .055), lambda a, b: f(a, b, -.2))(g, y); r = az.choice((.0050, .0065, .0095)); m.gema(p, n, r, .004, W1, 'Brillo', n=4)
    def cinta(sube=.06):
        with VI.taller(m, {'CintaAurora': (V(0, 1.72, -.62), 'Torso')}): RO.cinta_aurora(m, None, sube)
    if 'CintaAurora' not in m.piezas: m.pieza('CintaAurora', V(0, 1.72, -.62), 'Torso')
    alto = lambda y0, y1: (lambda p: au((p[1] - y0)/(y1 - y0)))
    for t in VI.CLASES:
        r = lambda q: VI.en_ranura(q, t)
        viste(m, r('armadura') + '_legendario', lambda m=m, t=t: cinta(.26 if t == 'berserker' else .06))
        if t != 'berserker': viste(m, r('armadura') + '_legendario', lambda m=m, t=t: estrellas('' if t == 'ninja' else 'B'))
    segunda(m, ['BufAM', 'BufBM'], 'armadura', alto(ya(.72), ya(1.50)), si=rojiza); segunda(m, ['Bufanda'], 'armadura', lambda p: au(.5 + .5*math.sin(math.atan2(p[0], p[2])*2 + p[1]*9)), si=rojiza)
    viste(m, 'zapatos_legendario', RO.hilo_ninja, m)

"""Los cinco pollitos hoplitas: la tropa del Gallo Espartano. Un mismo cuerpo y cinco soldados distintos.

  Chispa    el valiente: un fósforo de lanza y una chapita de botella de escudo
  Nuez      el gordito: media nuez de escudo y un mondadientes con un maíz pinchado
  Casquete  el del casco grande, que le tapa los ojos: un botón y un clavo
  Bandera   el abanderado: lleva el estandarte dibujado con crayón
  Pulga     el más chiquito, siempre con sueño: un lápiz larguísimo y una galleta mordida

Cada uno es un .glb con los mismos huesos y las mismas animaciones; juego/visor/video los mueven con un solo guion (la tropa).

  python3 herramientas/pollito_hoplita.py [carpeta de salida] [--quieto] [--solo=Clip,...]

Se modelan de 1 de alto y se achican al escribir. Miran hacia +Z; D es +X, como en todos los modelos.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import superficie, linea, franja, region, placa, ribete, bisel
from raton_ladron import bola, aro, disco, costura, estrella
from gallo_espartano import PATA, numero, gau, llama

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
ESCALA = .62
A0, A1, A2, A3, A4 = (rgb(c) for c in ('#fff2a2', '#ffdb4f', '#f8ba2c', '#d98c1b', '#9c5a12'))                        # amarillo pollito
N0, N1, N2 = (rgb(c) for c in ('#ffb452', '#f68a22', '#c05a12'))                                                      # patas y pico
H0, H1, H2, H3 = (rgb(c) for c in ('#fffaf0', '#f4e8d0', '#d9c5a0', '#a98f68'))                                       # cáscara
R0, R1, R2, R3 = (rgb(c) for c in ('#ff7a63', '#e6333c', '#ae1b2d', '#6b0e1e'))                                       # capa y cimera
NE, CA, W0 = rgb('#1d1418'), rgb('#ff9d8a'), rgb('#fffdf6')
M0, M1, M2 = (rgb(c) for c in ('#e0a763', '#b87838', '#7a4a20'))                                                      # madera, nuez, galleta
G0, G1, G2 = (rgb(c) for c in ('#eef3f8', '#aab8c6', '#5f6d7b'))                                                      # clavo y chapita
O0, O1, O2 = (rgb(c) for c in ('#ffe98a', '#ffc93e', '#c98422'))
LUCES = ('Brillo', 'Fuego', 'Chispa', 'Sol', 'Humo', 'Lagrima')
TIPOS = ('Chispa', 'Nuez', 'Casquete', 'Bandera', 'Pulga')
#            escala  ancho del cuerpo, casco (tamaño, cuánto baja, ladeo)
FORMA = dict(Chispa=(1.0, 1.00, 1.00, 0, 0), Nuez=(1.02, 1.20, 1.03, .010, -5), Casquete=(.96, .98, 1.24, -.092, 5), Bandera=(1.06, .94, 1.0, .010, 6), Pulga=(.80, 1.02, 1.06, .006, -13))

def materiales(m):
    m.material('Pelo', (0.60, 0.60, 0.60), rug=0.9); m.material('Piel', (0.60, 0.60, 0.60), rug=0.55); m.material('Metal', (0.62, 0.62, 0.62), met=0.42, rug=0.30)
    m.material('Brillo', (0.10, 0.10, 0.10), emis=(1.0, 1.0, 1.0), fuerza=1.2, rug=0.4); m.material('Fuego', (0.12, 0.05, 0.01), emis=(1.0, 0.075, 0.006), fuerza=1.30, rug=0.6); m.material('Chispa', (0.10, 0.07, 0.01), emis=(1.0, 0.34, 0.025), fuerza=1.30, rug=0.6); m.material('Sol', (0.12, 0.09, 0.02), emis=(1.0, 0.76, 0.22), fuerza=1.35, rug=0.6)
    m.material('Humo', (0.42, 0.42, 0.42), emis=(0.26, 0.23, 0.20), fuerza=1.0, rug=0.9); m.material('Lagrima', (0.08, 0.12, 0.16), emis=(0.30, 0.66, 1.0), fuerza=1.05, rug=0.3)

CU, CAB = V(0, .340, 0), V(0, .665, .010)
def pelusa(m, c, r, n, az, L=.075, w=.030, libre=None, tonos=(A1, A2), cae=.35):
    """Plumón: mechoncitos cortos que salen de la bola."""
    g = math.pi*(3 - math.sqrt(5))
    for i in range(n):
        y = 1 - 2*(i + .5)/n; h = math.sqrt(1 - y*y); a = g*i + az.uniform(-.2, .2); d = V(h*math.cos(a), y, h*math.sin(a))
        if libre and libre(d): continue
        p = c + d*np.asarray(r)*.93; nn = uni(d/np.asarray(r)); t = uni(-Y - nn*np.dot(-Y, nn)) if abs(nn[1]) < .97 else uni(V(.2, 0, -1)); m.mechon(p, uni(nn*(1 - cae) + t*cae + V(az.uniform(-.2, .2), 0, az.uniform(-.2, .2))), L*az.uniform(.75, 1.2), w*az.uniform(.85, 1.15), w*.55, tonos[1], tonos[0] if az.random() < .7 else A0, arriba=nn, dobla=-nn*.25, quilla=.5, perfil=((0, .8), (.35, 1), (.75, .62), (1, 0)))

def cuerpo(m, tipo, az):
    e, an, *_ = FORMA[tipo]; r = V(.240*an, .222, .232*an); m.pieza('Cuerpo', V(0, .170, 0), 'Pollito'); bola(m, CU, r, lambda u, k, c, n: mz(mz(A2, A1, .5 + .5*n[1]), A0, .75*suave((n[2] - .35)/.4)*suave((.45 - c[1])/.08)), n=16, jit=.03, filas=(-.96, -.78, -.48, -.12, .26, .62, .86, .97)); pelusa(m, CU, r, 64 if tipo != 'Nuez' else 78, az, libre=lambda d: d[1] > .86 or d[2] < -.30 and d[1] > -.35)
    m.pieza('Colita', V(0, .235, -.175*an), 'Cuerpo')
    for i in range(5): a = (i - 2)*.42; m.mechon(V(math.sin(a)*.03, .225, -.170*an), uni(V(math.sin(a), .10, -1.0)), .165 - .022*abs(i - 2), .034, .020, A2, A0 if i % 2 else A1, arriba=uni(V(0, 1, .6)), dobla=Y*.35)
    # cinturón: un cordel con un broche de miga de pan... o casi: un grano de maíz
    q = lambda y, k: ovalo(V(0, y, 0), X, Z, r[0]*k, r[2]*k, n=16, p=2.05, fase=.5); m.loft([q(.262, .985), q(.268, 1.035), q(.292, 1.045), q(.298, 1.0)], lambda u, k, c, n: mz(M1, M2, .5*(k % 2)), jit=.05); m.gema(V(0, .281, r[2]*1.055), Z, .026, .016, O1, 'Piel', n=6, aplana=1.25)
    for l, sg in (('D', 1), ('I', -1)): pata(m, l, sg, an)

def pata(m, l, sg, an):
    H = V(sg*.088*an, .185, .005); m.pieza('Pata' + l, H, 'Pollito'); K = V(H[0]*1.02, .040, .012); m.tubo([H, mz(H, K, .5) + V(0, 0, -.010), K], [.024, .019, .021], [N1, N0], 'Piel', n=7, jit=.03); bola(m, H, (.044, .044, .044), A2, n=8, jit=.05)
    for t in (.45, .70): c = mz(H, K, t); m.loft([ovalo(c + V(0, z, -.008), X, Z, .0225, .0225, n=7) for z in (-.006, .006)], N2, 'Piel', (False, False), jit=.02)
    m.pieza('Pie' + l, K, 'Pata' + l); bola(m, K + V(0, -.008, .004), (.027, .022, .030), N1, 'Piel', n=8, jit=.03)
    for a, L in ((-32, .090), (0, .108), (32, .090)):
        d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); p = V(K[0], .020, K[2]); m.tubo([p, p + d*L*.5 + Y*.004, p + d*L*.92 - Y*.004, p + d*L - Y*.008], [.017, .0165, .0125, .003], [N1, N0], 'Piel', n=6, jit=.03)
    m.tubo([V(K[0], .020, K[2]), V(K[0], .018, K[2] - .048)], [.015, .006], N1, 'Piel', n=6)

def cabeza(m, tipo, az):
    m.pieza('Cabeza', V(0, .520, 0), 'Cuerpo'); r = V(.232, .212, .224); bola(m, CAB, r, lambda u, k, c, n: mz(A2, A1, .55 + .45*n[1]), n=16, jit=.03)
    pelusa(m, CAB, r, 60, az, L=.062, w=.026, libre=lambda d: d[2] > .52 and -.55 < d[1] < .72 or d[1] < -.80 or d[1] > .50)
    for sg in (1, -1):                                                                                                 # mejillas
        d = uni(V(sg*.68, -.30, .70)); p = CAB + d*r*.985; m.loft([np.array([p + (S*math.cos(a)*1.25 + U*math.sin(a))*.034*f + d*h for a in (2*math.pi*k/10 for k in range(10))]) for S, U in (marco(d, Y),) for f, h in ((1.0, .000), (.8, .007), (.4, .010))], CA, 'Pelo', (False, True), jit=.02)
    for l, sg in (('D', 1), ('I', -1)): ojo(m, l, sg, r)
    # pico chiquito: arriba fijo, abajo se abre
    P = CAB + V(0, -.050, .205); m.mechon(P + V(0, .010, -.010), V(0, -.10, 1), .088, .040, .030, N0, N1, arriba=Y, dobla=-Y*.16, mat='Piel', quilla=.35, perfil=((0, 1), (.4, .86), (.8, .42), (1, .05)), jit=.02)
    m.pieza('PicoB', P + V(0, -.006, -.020), 'Cabeza'); m.mechon(P + V(0, -.010, -.010), V(0, -.16, 1), .064, .032, .014, N1, N1, arriba=-Y, dobla=Y*.10, mat='Piel', quilla=.6, perfil=((0, 1), (.4, .85), (.8, .4), (1, .05)), jit=.02)
    m.en('Cabeza'); casco(m, tipo, az)
    m.pieza('LagrimaP', CAB + V(.13, -.04, .20), 'Cabeza', .002); m.loft([ovalo(CAB + V(.13, -.04 + y, .20), X, Z, a, a, n=8) for y, a in ((-.024, .004), (-.016, .015), (.000, .018), (.016, .010), (.032, .001))], V(1, 1, 1), 'Lagrima', jit=0)

def ojo(m, l, sg, r):
    d = uni(V(sg*.440, .035, .90)); c = CAB + d*r*.985; S, U = marco(d, Y); S = -S if np.dot(S, X) < 0 else S; q = lambda f, h, a=.040, b=.055, ox=0, oy=0, n=16: np.array([c + S*(ox + math.cos(t)*a*f) + U*(oy + math.sin(t)*b*f) + d*h for t in (2*math.pi*(k + .5)/n for k in range(n))])
    m.pieza('Ojo' + l, c, 'Cabeza'); m.loft([q(1.0, -.004), q(.98, .008), q(.70, .017), q(.30, .021)], NE, 'Piel', (False, True), jit=.0); m.loft([q(1, .0165, .0135, .0165, -.011, .020, 8), q(.5, .0215, .0135, .0165, -.011, .020, 8)], W0, 'Brillo', (False, True), jit=0); m.loft([q(1, .0175, .0065, .0075, .013, -.018, 6), q(.5, .0215, .0065, .0075, .013, -.018, 6)], W0, 'Brillo', (False, True), jit=0)
    for nom, L_ in (('Cierra', [(-.044, .006), (-.024, -.010), (0, -.015), (.024, -.010), (.044, .006)]), ('Feliz', [(-.044, -.014), (-.024, .010), (0, .018), (.024, .010), (.044, -.014)]), ('Susto', None)):          # cerrado, risa y susto (escondidos)
        m.pieza(nom + l, c, 'Cabeza', .002)
        if L_: m.tubo([c + S*a + U*b + d*(.006 + .006*(1 - (a/.05)**2)) for a, b in L_], [.004, .0085, .0095, .0085, .004], NE, 'Piel', n=5, jit=0)
        else: m.loft([q(1.0, -.004, .058, .066), q(.98, .006, .058, .066), q(.6, .013, .058, .066)], W0, 'Piel', (False, True), jit=0); m.loft([q(1, .013, .017, .020), q(.5, .018, .017, .020)], NE, 'Piel', (False, True), jit=0)

def casco(m, tipo, az):
    """Media cáscara de huevo con corte de casco corintio: nariz, carrilleras y el ruedo quebrado. La cimera es de hilos rojos."""
    _, _, k, baja, lad = FORMA[tipo]; C = CAB + V(0, .012 + baja, -.012); Rg = giro(z=lad); R_ = .246*k; f = superficie(lambda a, v: C + Rg @ V(math.sin(math.radians(v))*R_*1.02, math.cos(math.radians(v))*math.sin(math.radians(a))*R_*(1.0 + .13*max(0, math.sin(math.radians(a)))), math.cos(math.radians(v))*math.cos(math.radians(a))*R_), lambda a, v: C, .05, .05)
    m.pieza('Casco', C, 'Cabeza'); z = lambda L: [(a + (5.0 if i % 2 else -2.5)*(1 if abs(b) < 78 else 0), b) for i, (a, b) in enumerate(L)]
    fr = [(4, 0), (6, 5.5), (24, 9), (30, 16), (29, 24), (24, 33), (13, 41), (-2, 45), (-16, 42), (-34, 38), (-44, 42), (-52, 50), (-60, 60), (-90, 68), (-90, 89.6)]; bo = [(270, 89.6), (270, 66), (250, 56), (232, 46), (216, 34), (209, 22), (205, 11), (208, 0)]
    if tipo == 'Casquete': fr = [(a - 27*max(0, 1 - b/44), b) for a, b in fr]                                           # le queda grande: le tapa los ojos
    L = z(fr) + z(bo); T = L + [(a, -b) for a, b in L[::-1][1:-1]]
    pin = [(az.uniform(20, 200), az.uniform(-70, 70), az.uniform(5, 11)) for _ in range(16)]; es = (R_*math.pi/180, R_*math.pi/180)
    def col(a, v, p, n, d):
        c = mz(H1, H0, .55 + .45*n[1]); c = H2 if d < .010 else c
        return mz(c, rgb('#dba87c'), .75) if any((a - x)**2*math.cos(math.radians(v))**2 + (v - y)**2 < q*q for x, y, q in pin) else c
    placa(m, f, T, du=11, dv=11, grosor=.012, col=col, mat='Piel', dentro=H3, canto=H2, esc=es, jit=.02)
    ribete(m, f, linea([(72, -40), (84, -30), (78, -20), (92, -12), (86, -2)], n=2), .0035, H3, 'Pelo', alza=-.0005, aplana=.5, esc=es)                                                                    # rajadura
    if tipo in ('Chispa', 'Pulga', 'Nuez'): crayon(m, f, (46, 0), .062, es)
    m.pieza('Cimera', C + Rg @ V(0, R_*1.12, 0), 'Casco')
    for i in range(9):
        a = 52 + 13.5*i; p, n = f(a, 0); t = Rg @ V(0, math.cos(math.radians(a)), -math.sin(math.radians(a))); m.mechon(p - n*.008, uni(n + t*.30), .098 + .030*math.sin(math.pi*(i + .5)/9), .024, .026, R2, R1 if i % 2 else R0, arriba=uni(np.cross(t, n)), dobla=t*.18, quilla=1.0, perfil=((0, .7), (.4, 1), (.8, .8), (1, .25)), jit_p=.05)
def crayon(m, f, o, r, es, col=R1):
    """La lambda pintada con crayón, medio chueca."""
    for L in ([(-.62, -.95), (.05, .95)], [(.70, -.90), (-.02, .90)]): ribete(m, f, linea([(o[0] + b*r/es[0]*1.0, o[1] + a*r/es[1]) for a, b in L], n=4), r*.15, col, 'Pelo', alza=.0015, aplana=.35, n=5, jit=.03)

def alas(m, tipo, az):
    an = FORMA[tipo][1]
    for l, sg in (('D', 1), ('I', -1)):
        A = V(sg*.200*an, .430, .020); d = uni(V(sg*.62, -.70, .30)); s = uni(np.cross(d, V(sg, .55, 0))); n = uni(np.cross(s, d)); n = n if np.dot(n, V(sg, .5, 0)) > 0 else -n; m.pieza('Ala' + l, A, 'Cuerpo'); EJES[tipo, l] = (d, n, np.cross(n, d), A)
        m.loft([ovalo(A + d*t, s, n, a, b, n=9, p=2.1, fase=.5) for t, a, b in ((-.030, .028, .020), (.010, .058, .034), (.070, .070, .036), (.120, .056, .030), (.150, .030, .018))], lambda u, k, c, q: mz(A2, A1, .5 + .5*np.dot(q, n)), jit=.04)
        for i in range(3): m.mechon(A + d*.100 + s*(i - 1)*.034, uni(d + s*(i - 1)*.28), .085, .026, .016, A2, A1, arriba=n, dobla=-n*.10, quilla=.5)
        for i in range(5): m.mechon(A + d*(.0 + .028*(i % 3)) + s*(-.036 + .036*(i % 3)) + n*.020, uni(d + n*.25), .060, .026, .014, A1, A0, arriba=n, quilla=.4)
EJES = {}

def capa_(m, tipo):
    """Un retazo de la capa del general, atado al cuello."""
    an = FORMA[tipo][1]; m.pieza('Capa0', V(0, .515, -.150), 'Cuerpo'); f = superficie(lambda u, v: V(math.sin(u*(1.15 + .15*v))*(.205*an + .085*v), .520 - .315*v*(1 - .10*abs(u)), -math.cos(u*(1.15 + .15*v))*(.200*an + .110*v) - .010 + .016*v*math.cos(u*7)), lambda u, v: V(0, .4, .1)); L = [(-1, 0), (-1, .93), (-.72, .99), (-.55, .90), (-.30, 1.0), (.02, .94), (.30, 1.0), (.52, .92), (.60, .98), (1, .95), (1, 0)]
    placa(m, f, L, du=.20, dv=.20, grosor=.010, col=lambda u, v, p, n, d: mz(R2, R1, .5 + .5*math.cos(u*7)), mat='Pelo', dentro=R3, canto=R2, jit=.04); ribete(m, f, [(u, .84) for u in np.linspace(-.98, .98, 11)], .0050, O1, 'Metal', alza=.003, n=4)
    m.pieza('Capa1', V(0, .365, -.215*an), 'Capa0')
    def pesos(P): y = np.clip((.520 - P[:, 1])/.315, 0, 1); w = np.clip((y - .30)/.45, 0, 1); return ['Capa0', 'Capa1'], np.stack([1 - w, w], 1)
    m.blandas['Capa0'] = pesos; m.en('Cuerpo')
    for sg in (1, -1): m.tubo([V(sg*.165*an, .505, -.080), V(sg*.150*an, .500, .080), V(sg*.045, .478, .178*an)], [.013, .012, .010], R1, n=5, jit=.03)
    m.gema(V(0, .474, .190*an), Z, .026, .014, O1, 'Metal', n=8); m.mechon(V(.012, .468, .188*an), V(.45, -1, .15), .070, .016, .008, R1, R2, arriba=Z); m.mechon(V(-.012, .468, .188*an), V(-.35, -1, .15), .058, .016, .008, R1, R2, arriba=Z)

def escudo(m, tipo):
    """Va por fuera del ala izquierda (+X)."""
    d, n, s, A = EJES[tipo, 'D']; C = A + d*.085 + n*.052; n = uni(n*.8 + V(.35, 0, .45)); m.pieza('Escudo', C, 'AlaD'); S, U = marco(n, Y); pt = lambda x, y, h=0.0: C + S*x + U*y + n*h; ci = lambda r, h, k=16, f=0.0: np.array([pt(r*math.cos(a), r*math.sin(a), h) for a in (2*math.pi*(q + f)/k for q in range(k))]); g = superficie(lambda x, y: pt(x, y, .022*(1 - (x*x + y*y)/.0225)), lambda x, y: C - n)
    if tipo == 'Chispa':                                                                                             # chapita de botella
        K = 22; z = lambda r, h, o: np.array([pt((r + (o if q % 2 else 0))*math.cos(a), (r + (o if q % 2 else 0))*math.sin(a), h) for q, a in ((q, 2*math.pi*q/K) for q in range(K))]); m.loft([z(.142, -.034, .012), z(.140, -.004, .010), z(.128, .012, 0), z(.110, .016, 0)], lambda u, k, c, q: O1 if k % 2 else O2, 'Metal', (False, False), jit=.03); m.loft([z(.118, .014, 0), z(.115, .016, 0)], R1, 'Metal', (True, True), jit=.02); m.loft([z(.130, -.030, 0), z(.128, .004, 0)], O2, 'Metal', (False, True), jit=.02, hueco=True)
        g = superficie(lambda x, y: pt(x, y, .017), lambda x, y: C - n)
        for L_ in PATA: placa(m, g, [(x*.40, y*.40 - .004) for x, y in L_], du=.3, dv=.3, grosor=.004, alza=.003, col=O0, mat='Metal', cara_interior=False)
    elif tipo == 'Nuez':                                                                                             # media nuez
        m.loft([np.array([pt(math.cos(a)*r*(1 + .03*math.cos(7*a)), math.sin(a)*r*1.18*(1 + .03*math.cos(5*a)), h) for a in (2*math.pi*k/18 for k in range(18))]) for r, h in ((.120, -.040), (.138, -.028), (.142, .000), (.128, .036), (.092, .064), (.040, .080))], lambda u, k, c, q: (M0, M1, M1)[k % 3], jit=.06); m.loft([np.array([pt(math.cos(a)*r, math.sin(a)*r*1.18, h) for a in (2*math.pi*k/18 for k in range(18))]) for r, h in ((.122, -.040), (.100, -.020), (.050, -.005))], M2, 'Pelo', (False, True), hueco=True, jit=.05)
        ribete(m, superficie(lambda x, y: pt(x, y, .078*(1 - (abs(y)/.165)**2.6)), lambda x, y: C - n), [(0, y) for y in np.linspace(-.155, .155, 11)], .011, M1, 'Pelo', aplana=.6, jit=.04)
        for sg in (1, -1):
            for a, b, c_ in ((.040, -.10, .02), (.075, -.05, .06), (.052, .03, .12)): ribete(m, superficie(lambda x, y: pt(x, y, .079*(1 - (math.hypot(x/.145, y/.170))**2.4)), lambda x, y: C - n), linea([(sg*a, b), (sg*(a + .018), (b + c_)/2), (sg*a*.9, c_)], n=4), .0058, M2, 'Pelo', aplana=.5, r2=.002)
    elif tipo == 'Casquete':                                                                                        # botón de cuatro agujeros
        az_ = [rgb(c) for c in ('#8fd0ff', '#3f8fe0', '#1f5aa8')]; m.loft([ci(.128, -.014), ci(.140, -.004), ci(.140, .010), ci(.126, .020), ci(.112, .020), ci(.100, .010)], lambda u, k, c, q: az_[0] if q @ n > .7 else az_[1], 'Piel', (True, False), jit=.02); m.loft([ci(.101, .010), ci(.098, .011)], az_[1], 'Piel', (False, True), jit=.02)
        for x, y in ((.032, .032), (-.032, .032), (.032, -.032), (-.032, -.032)): m.loft([np.array([pt(x + r*math.cos(a), y + r*math.sin(a), h) for a in (2*math.pi*k/8 for k in range(8))]) for r, h in ((.019, .012), (.017, .0165), (.012, .0165), (.011, .006))], az_[2], 'Piel', (False, True), jit=.02)
        for a, b in (((.032, .032), (-.032, -.032)), ((-.032, .032), (.032, -.032))): m.tubo([pt(*a, .012), pt(a[0]*.5, a[1]*.5, .026), pt(b[0]*.5, b[1]*.5, .026), pt(*b, .012)], [.0075]*4, R1, n=5)
    elif tipo == 'Bandera':                                                                                          # tapita de leche, a la espalda no: también es escudo
        m.loft([ci(.120, -.020, 24), ci(.126, .000, 24), ci(.120, .012, 24), ci(.104, .014, 24)], lambda u, k, c, q: rgb('#59c36a') if k % 2 else rgb('#3e9e54'), 'Piel', (True, True), jit=.02); g = superficie(lambda x, y: pt(x, y, .0145), lambda x, y: C - n)
        for L_ in PATA: placa(m, g, [(x*.36, y*.36 - .004) for x, y in L_], du=.3, dv=.3, grosor=.004, alza=.002, col=W0, mat='Pelo', cara_interior=False)
    else:                                                                                                           # galleta con chispas y un mordisco
        T = []
        for k in range(26): a = 2*math.pi*k/26; r = .132*(1 + .02*math.sin(5*a)) - (.050*max(0, math.sin((a - .35)/1.1*math.pi)) if .35 < a < 1.45 else 0)*(1 - .25*(k % 2)); T.append((r*math.cos(a), r*math.sin(a)))
        g = superficie(lambda x, y: pt(x, y, .016 + .010*(1 - (x*x + y*y)/.0174)), lambda x, y: C - n); placa(m, g, T, du=.055, dv=.055, grosor=.040, col=lambda x, y, p, q, d: mz(M0, M1, .8*(d < .012)), mat='Pelo', dentro=M1, canto=M1, jit=.05)
        for x, y in ((.05, -.03), (-.04, .05), (-.06, -.05), (.0, .0), (.02, -.09), (-.09, .01), (.01, .09)): p, q = g(x, y); m.gema(p, q, .016, .012, M2, 'Piel', n=6)

def arma(m, tipo):
    """Va en la punta del ala derecha (-X), parada."""
    d, n, s, A = EJES[tipo, 'I']; G = A + d*.125 + V(-.020, 0, .035); m.pieza('Arma', G, 'AlaI'); EJES[tipo, 'arma'] = G; pa = lambda y0, y1, r, col, k=4, f=.5, mat='Pelo': m.loft([np.array([G + V(r*math.cos(a), y, r*math.sin(a)) for a in (2*math.pi*(q + f)/k for q in range(k))]) for y in (y0, y1)], col, mat, jit=.04)
    if tipo == 'Chispa':
        pa(-.330, .430, .0155, M0); m.loft([ovalo(G + V(0, y, 0), X, Z, r, r, n=8, p=2.1) for y, r in ((.415, .016), (.430, .027), (.465, .034), (.505, .030), (.530, .012))], lambda u, k, c, q: R1 if q[1] > -.3 else R2, 'Piel', jit=.03)
        m.pieza('Fuego', G + V(0, .470, 0), 'Arma', .002)
        for x, dx, h, w, fa in ((0, 0, .27, .062, 0), (.026, .3, .17, .040, 2), (-.026, -.3, .15, .038, 4)): llama(m, G + V(x, .425, 0), V(dx, 1, 0), h, w, fase=fa)
    elif tipo == 'Nuez':
        m.loft([ovalo(G + V(0, y, 0), X, Z, r, r, n=7, p=2.1) for y, r in ((-.330, .002), (-.280, .0115), (.340, .0125), (.455, .002))], M0, jit=.03); o = G + V(0, .330, 0); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r*.8, n=8, p=2.2) for y, r in ((-.050, .014), (-.030, .038), (.010, .050), (.040, .040), (.054, .012))], lambda u, k, c, q: O1 if u < .75 else O0, 'Piel', jit=.03)
    elif tipo == 'Casquete':
        m.loft([ovalo(G + V(0, y, 0), X, Z, r, r, n=8, p=2.1) for y, r in ((-.300, .044), (-.286, .044), (-.284, .018), (.330, .018), (.350, .016), (.440, .001))], lambda u, k, c, q: G1 if k % 3 else G0, 'Metal', jit=.03)
    elif tipo == 'Bandera':
        pa(-.330, .720, .0150, M1, 6); m.gema(G + V(0, .745, 0), Y, .030, .034, O1, 'Metal', n=6); m.tubo([G + V(-.150, .650, 0), G + V(.150, .656, 0)], [.011, .011], M1, n=6); w = .150; bf = superficie(lambda x, y: G + V(x, .650 + y, .016 + .014*math.sin(x*18 + y*9)*(-y/.3)), lambda x, y: G - Z); m.pieza('Tela', G + V(0, .650, .012), 'Arma')
        placa(m, bf, [(-w, 0), (w, 0), (w*.98, -.255), (w*.5, -.235), (0, -.275), (-w*.5, -.240), (-w, -.262)], du=.05, dv=.06, grosor=.008, col=lambda x, y, p, q, d: R1 if d < .016 else mz(H0, H1, .3), mat='Pelo', jit=.025); fb = superficie(lambda x, y: bf(x, y)[0], lambda x, y: G - Z)
        for L in ([(-.080, -.200), (-.005, -.050)], [(.085, -.195), (.004, -.052)]): ribete(m, fb, linea([L[0], ((L[0][0] + L[1][0])/2 + .006, (L[0][1] + L[1][1])/2), L[1]], n=4), .0095, R1, 'Pelo', alza=.002, aplana=.4, n=5)
        for x, y in ((-.105, -.070), (.108, -.080)): placa(m, fb, [(x + .015*math.cos(a), y + .015*math.sin(a)) for a in (2*math.pi*k/8 for k in range(8))], du=.2, dv=.2, grosor=.003, alza=.0045, col=O1, mat='Pelo', cara_interior=False)
    else:
        am = [rgb(c) for c in ('#ffd84a', '#e8a51e')]; m.loft([np.array([G + V(.026*math.cos(a), y, .026*math.sin(a)) for a in (2*math.pi*(q + .5)/6 for q in range(6))]) for y in (-.330, .560)], lambda u, k, c, q: am[k % 2], 'Piel', jit=.02); m.loft([ovalo(G + V(0, y, 0), X, Z, r, r, n=6, p=2.05, fase=.5) for y, r in ((.558, .026), (.622, .010))], M0, jit=.03); m.loft([ovalo(G + V(0, y, 0), X, Z, r, r, n=6, p=2.05, fase=.5) for y, r in ((.620, .0105), (.648, .001))], NE, jit=.03)
        m.loft([ovalo(G + V(0, y, 0), X, Z, r, r, n=8, p=2.05, fase=.5) for y, r in ((-.352, .028), (-.330, .029))], G1, 'Metal', jit=.03); m.loft([ovalo(G + V(0, y, 0), X, Z, r, r, n=8, p=2.05, fase=.5) for y, r in ((-.385, .018), (-.378, .026), (-.350, .026))], rgb('#ff8fa3'), 'Piel', jit=.03)

def detalles(m, tipo):
    m.en('Cabeza')
    if tipo == 'Bandera':                                                                                            # curita en la mejilla
        d = uni(V(-.80, -.10, .58)); p = CAB + d*V(.232, .212, .224)*1.0; S, U = marco(d, V(.5, 1, 0)); m.caja(p + d*.004, S, d, U, (.014, .005, .044), rgb('#ffcf9e'), b=.5, jit=.02); m.caja(p + d*.007, S, d, U, (.0145, .005, .014), rgb('#f3b27a'), b=.4, jit=.02)
    if tipo == 'Pulga':                                                                                              # el chupete colgado al cuello
        m.en('Cuerpo'); c = V(.030, .395, .222); aro(m, c + V(0, -.030, .012), Z, .022, .006, rgb('#7ec8ff'), 'Piel', n=12, n2=5); m.loft([ovalo(c + Z*z, X, Y, r, r*.8, n=9) for z, r in ((-.004, .030), (.006, .030))], rgb('#ffffff'), 'Piel', jit=.02); bola(m, c + V(0, 0, -.014), (.014, .014, .014), rgb('#ffb7a0'), 'Piel', n=7)
def efectos(m):
    az = random.Random(5)
    for i in range(4): n = f'Polvo{i}'; m.pieza(n, V(0, .05, 0), 'Pollito', .002); bola(m, V(0, .05, 0), (.060, .055, .060), V(.95, .86, .70), 'Humo', n=7, jit=.05)
    for i in range(3): m.pieza(f'Zeta{i}', V(0, 1.0, 0), 'Pollito', .002); [m.tubo([V(*a), V(*b)], [.010, .010], V(1, 1, 1), 'Brillo', n=4, jit=0) for a, b in (((-.035, 1.045, 0), (.035, 1.045, 0)), ((.035, 1.045, 0), (-.035, .955, 0)), ((-.035, .955, 0), (.035, .955, 0)))]

def armar(m, tipo):
    az = random.Random(TIPOS.index(tipo)*11 + 3); m.pieza('Pollito', (0, 0, 0)); cuerpo(m, tipo, az); cabeza(m, tipo, az); alas(m, tipo, az); capa_(m, tipo); escudo(m, tipo); arma(m, tipo); detalles(m, tipo); efectos(m)
def tamano(m, k):
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*k
        for f in q['caras']: f[0] = f[0]*k
    m.escala = m.escala*k

def construir(tipo, con_clips=True, solo=None):
    m = Modelo('Pollito', 9); materiales(m); armar(m, tipo); m.hornear_luz(sin_mats=LUCES, sin_piezas=[n for n in m.orden if m.piezas[n]['escala'] < .5], dirs=60, dist=.35)
    if con_clips: import pollito_hoplita_clips as C; C.animar(m, {l: EJES[tipo, l] for l in 'DI'}, tipo, solo); k = ESCALA*FORMA[tipo][0]; m.clips = [(n, T, (lambda t, f=f: {a: {**q, **({'t': np.asarray(q['t'], float)*k} if 't' in q else {})} for a, q in f(t).items()}), fps) for n, T, f, fps in m.clips]
    tamano(m, ESCALA*FORMA[tipo][0]); return m
def sueltas(m): return [n for n in m.orden if m.piezas[n]['escala'] < .5]

if __name__ == '__main__':
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(RAIZ, 'arte3d/pruebas/gallo')); so = next((a[7:].split(',') for a in sys.argv if a.startswith('--solo=')), None)
    for t in TIPOS: m = construir(t, '--quieto' not in sys.argv, so); print(t, m.escribir(os.path.join(sal, f'Pollito_{t}.glb'), piel=True, sueltas=sueltas(m)))

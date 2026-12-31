"""Las piezas sueltas de las habilidades del Rottweiler: arte3d/vivos/perro_rottweiler/efectos.glb (las usa juego3d/habilidades/recetas_yunta.gd).

    python3 herramientas/rottweiler_efectos.py

Todo sale de su fragua y de él: el piso que se pone al rojo donde golpea, la herradura de su pata, la huella de su emblema, las planchas que forjó y la escoria que salta.
El fuego que se mueve no está acá: es de juego3d/combate/luces_suaves.gd, el mismo del Cangrejo boxeador. Medidas en bloques; lo que va acostado mira para arriba (+Y) y lo demás, hacia +Z.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rottweiler as H, rottweiler_ropa as RO, rottweiler_vivo as VI
from rottweiler import *
from rottweiler_adornos import placa
from maine_coon_efectos import escribir

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'perro_rottweiler', 'efectos.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); U = V(1, 1, 1)
R0, R1, R2, R3 = c_('#8c8078', '#5d534e', '#3a3331', '#211c1c')                                                        # la piedra del suelo, tiznada

def laja(m, i, az):
    """Un pedazo de piso que se levanta con el golpe: un diente de roca tiznada, y por las grietas se le ve el fuego que hay debajo."""
    m.pieza(f'Laja{i}', (0, 0, 0)); K = 7; A_ = [2*math.pi*(k + az.uniform(-.28, .28))/K for k in range(K)]; r = [az.uniform(.38, .54)*(1 if k % 2 else .84) for k in range(K)]; P = [V(math.cos(a)*q, 0, math.sin(a)*q*.74) for a, q in zip(A_, r)]; g = az.uniform(.30, .38); co = V(az.uniform(-.10, .10), 0, az.uniform(-.08, .08))
    s = lambda k, y, o=0.: np.array([p*k + co*o + Y*(y + .016*math.sin(3*j + i)) for j, p in enumerate(P)]); roca = lambda a, b, luz: lambda u, k, c, n: mz(a, b, min(1, max(0, .15 + luz*n[1] + .45*az.random())))
    m.loft([s(.10, -g*1.20, 1.6), s(.46, -g*.96, 1.0), s(.80, -g*.52, .4)], roca(R3, R2, 0), 'Polvo2', (True, False), jit=.14); m.loft([s(.80, -g*.52, .4), s(1.02, -.10), s(.98, .010)], roca(R3, R1, .2), 'Polvo2', (False, False), jit=.14)
    m.loft([s(.98, .010), s(.90, .050), s(.55, .060), s(.05, .052)], roca(R1, R0, .55), 'Polvo2', (False, True), jit=.10)
    for v in range(4):                                                                                                  # las grietas encendidas: bajan por el canto y se juntan en la punta
        k = (2*v + i) % K; a, b = P[k], P[(k + 1) % K]; e = a*.5 + b*.5; e2 = a*.72 + b*.28; q = [e*.30 + Y*.060, e2*.62 + Y*.066, e*.93 + Y*.048, e*1.05 - Y*.045, e2*.96 - Y*(g*.30) + co*.2, e*.74 - Y*(g*.62) + co*.5, e*.42 - Y*(g*1.02) + co*1.1]
        m.tubo(q, [.004, .014, .017, .021, .024, .022, .010], U, f'Brasa{4 + (v + i) % 2}', n=4, jit=0)
def escoria(m, i, az):
    """Lo que salta: piedra negra, partida, con el corazón todavía al rojo."""
    m.pieza(f'Escoria{i}', (0, 0, 0)); d = lambda: uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); m.gema((0, 0, 0), d(), .40, .36, lambda u, k, c, n: mz(R3, R1, az.random()), 'Polvo2', n=6, jit=.12, jit_p=.30)
    for q in (4, 5, 4): n = d(); m.gema(n*.24, n, .13, .13, U, f'Brasa{q}', n=5, jit=0, jit_p=.25)
def tizon(m, i, az):
    """Un carbón encendido: negro por fuera, y por las grietas se le ve el fuego."""
    m.pieza(f'Tizon{i}', (0, 0, 0)); m.gema((0, 0, 0), uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), .42, .34, U, f'Brasa{4 + i}', n=7, jit=0, jit_p=.12)
    for _ in range(7): n = uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); m.gema(n*.24, n, .20, .16, mz(N6, N4, az.random()), 'Polvo2', n=5, jit=.10, jit_p=.20)
def herradura(m):
    """La de su pata, al rojo, marcada en el piso. De radio 1, con la abertura para atrás (-Z)."""
    m.pieza('Herradura', (0, 0, 0)); f = superficie(lambda x, y: V(x, 0, y), lambda x, y: V(x, -1, y)); A_ = np.radians(np.linspace(-90 + 34, 270 - 34, 23)); P = [V(math.cos(a)*.80, 0, math.sin(a)*.98) for a in A_]; S = []
    for k, p in enumerate(P): d = uni(P[min(22, k + 1)] - P[max(0, k - 1)]); s = np.cross(Y, d); w = .165*(1.0 + .32*math.sin(math.pi*k/22)); S.append((p, s, w))
    m.loft([np.array([p + s*w, p + s*w*.80 + Y*.050, p - s*w*.80 + Y*.050, p - s*w]) for p, s, w in S], U, 'Brasa3', jit=0); m.loft([np.array([p + s*w*.62 + Y*.046, p + s*w*.40 + Y*.075, p - s*w*.40 + Y*.075, p - s*w*.62 + Y*.046]) for p, s, w in S], U, 'Brasa5', jit=0)
    for k in (3, 6, 9, 13, 16, 19): m.gema(S[k][0] + Y*.070, Y, .050, .030, U, 'Brasa6', n=6, jit=0, jit_p=0)
def huella(m):
    """Su emblema, encendido: la huella con los cuatro dedos hechos llama. Parada, mira hacia +Z, de medio bloque."""
    m.pieza('Huella', (0, 0, 0)); f = RO.plano(V(0, 0, 0), Z); RO.huella_fuego(m, f, 0, 0, .46, U, mat='Brasa4', alto=.060, mat2=('Brasa5', 'Brasa6', 'Brasa6')); F = m.piezas['Huella']['caras']; m.piezas['Huella']['caras'] = F + [[x[0]*V(-1, 1, -1), x[1]*V(-1, 1, -1), x[2], x[3]] for x in F]
def plancha(m, i, az):
    """Una plancha de su yunque: fierro martillado, con el canto recién cortado al rojo y cuatro remaches. Mira hacia +Z."""
    m.pieza(f'Placa{i}', (0, 0, 0)); a, b, c_1 = .26, .38, .09; Q = [(-a + c_1, -b), (a - c_1, -b), (a, -b + c_1), (a, b - c_1), (a - c_1, b), (-a + c_1, b), (-a, b - c_1), (-a, -b + c_1)]
    bo = lambda k, z, cu: np.array([V(x*k, y*k, z - cu*(x*k)**2) for x, y in Q]); m.loft([bo(1.0, .004, .9), bo(1.03, .022, .9)], U, 'Brasa4', (False, False), jit=0)
    m.loft([bo(.02, -.012, .9), bo(.50, -.010, .9), bo(.88, -.002, .9), bo(1.0, .004, .9)], lambda u, k, c, n: mz(RO.K3, RO.A3, az.random()*.6), 'Metal', (True, False), jit=.10)
    m.loft([bo(1.03, .022, .9), bo(.94, .058, .9), bo(.45, .070, .9), bo(.02, .075, .9)], lambda u, k, c, n: mz(RO.A3, RO.A1, min(1, max(0, .30 + .5*n[1] + .25*n[2]*az.uniform(.4, 1)))), 'Metal', (False, True), jit=.10)
    for x in (-.17, .17):
        for y in (-.28, .28): m.gema(V(x, y, .055 - .9*x*x), Z, .030, .022, RO.O1, 'Metal', n=7, jit=.03)
    RO.huella_fuego(m, RO.plano(V(0, .0, .072), Z), 0, 0, .10, RO.O1, alto=.014)
def construir():
    RO.pal(); H.FUEGO_DE[0] = 'superior'; m = Modelo('RottweilerEfectos', 5); VI.materiales_vivos(m); m.material('Polvo2', (.57, .57, .57), rug=.95); az = random.Random(19)
    for i in range(3): laja(m, i, az)
    for i in range(3): escoria(m, i, az)
    for i in range(2): tizon(m, i, az)
    herradura(m); huella(m)
    for i in range(2): plancha(m, i, az)
    return m
if __name__ == '__main__': escribir(construir(), os.path.abspath(SAL))

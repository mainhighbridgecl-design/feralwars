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
    """Un pedazo de piso que se levanta con el golpe: arriba, piedra tiznada; en los cantos y por debajo, al rojo."""
    m.pieza(f'Laja{i}', (0, 0, 0)); K = 7; A_ = [2*math.pi*(k + az.uniform(-.28, .28))/K for k in range(K)]; r = [az.uniform(.36, .52)*(1 if k % 2 else .86) for k in range(K)]; P = [V(math.cos(a)*q, 0, math.sin(a)*q*.78) for a, q in zip(A_, r)]; g = az.uniform(.24, .32)
    s = lambda k, y: np.array([p*k + Y*(y + .012*math.sin(3*j + i)) for j, p in enumerate(P)])
    m.loft([s(.12, -g), s(.58, -g*.82), s(.90, -g*.40)], lambda u, k, c, n: mz(R3, R1, az.random()*.5) if k % 3 == 1 else U*np.array([1.0, .24, .03])*1.6, 'Polvo2', jit=.10); m.loft([s(.90, -g*.40), s(1.0, -.02)], lambda u, k, c, n: U, f'Brasa{4 + i % 2}', (False, False), jit=0)
    m.loft([s(1.0, -.02), s(.95, .040), s(.62, .058), s(.05, .050)], lambda u, k, c, n: mz(R2, R0, min(1, max(0, .10 + .75*n[1]*az.uniform(.55, 1)))), 'Polvo2', (False, True), jit=.10)
    for _ in range(3):                                                                                                  # grietas encendidas por arriba
        a = az.uniform(0, 2*math.pi); d = V(math.cos(a), 0, math.sin(a)); e = V(-d[2], 0, d[0]); q = [d*.06 + Y*.052, d*.17 + e*az.uniform(-.05, .05) + Y*.050, d*.30 + e*az.uniform(-.06, .06) + Y*.040]; m.tubo(q, [.013, .011, .003], U, 'Brasa5', n=4, jit=0)
def escoria(m, i, az):
    """Lo que salta: piedra negra con el corazón todavía al rojo."""
    m.pieza(f'Escoria{i}', (0, 0, 0)); d = lambda: uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))); m.gema((0, 0, 0), d(), .40, .36, lambda u, k, c, n: mz(R3, R1, az.random()) if k % 3 else U*.9*np.array([1.0, .20, .03]), 'Polvo2', n=6, jit=.12, jit_p=.30)
    for _ in range(3): n = d(); m.gema(n*.25, n, .085, .12, U, f'Brasa{az.choice((3, 4, 5))}', n=5, jit=0, jit_p=.2)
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

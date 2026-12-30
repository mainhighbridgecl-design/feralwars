"""Armadillo Caballero para el juego: escribe arte3d/monstruos/armadillo_caballero/modelo.glb, juego/datos/ataques_armadillo_caballero.json y sus sonidos.

    python3 herramientas/armadillo_juego.py [modelo] [tabla] [sonido]          (sin nada: los tres)

Ocupa el lugar del «armadillo_acorazado» de cajas (minijefe de las fortalezas, Nv 20): conserva su id, sus lugares, lo que suelta y su carta. Daño, estados y esperas son los de
armadillo_tabla.py; los segundos y los tamaños, los de armadillo_ataques.py. TODOS LOS NÚMEROS SON UNA PROPUESTA: el equilibrio lo decide wAr. Miga, su escudera, va en el mismo modelo.
"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [AQUI, os.path.join(AQUI, 'audio')]
import simplifica; simplifica.usar()
import diseno_al_juego as D
from diseno_al_juego import de_tabla, estados, en
from ataques_monstruos import g
import armadillo_tabla as TB
QUIEN = 'armadillo_caballero'; E = 1.2; Q = TB.DE
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte'); FUERA = ('Duerme_loop',)
MUDAS = ('FxMarca*', 'FxLleno*', 'FxFranja', 'FxCuna*', 'FxVa*', 'FxDebil', 'FxLento', 'FxPaf', 'FxPum', 'FxZas', 'FxReto', 'FxZeta*')          # los avisos los dibuja el juego; lo que le pasaba al rival, también
GESTOS = dict(Reverencia=2.5, La_lengua=1.5, Pule=2.5, Aceite=2, Susto=1.5, Nombra_a_Miga=1.5, Ensalada=2)

def ataques():
    A = {}; s = lambda c: estados(Q[c]); solo = lambda c, n: [q for q in s(c) if q[0] == n]
    A['lanzazo'] = de_tabla(Q['Lanzazo'], [g(.90, .8, forma='franja', largo=3.4*E, ancho=.45*E)], z=2.6, de=0, hasta=3.8, peso=5, corta=1.6, grupo='basico', entra=.8)
    A['escudazo'] = de_tabla(Q['Escudazo'], [g(1.02, .9, *s('Escudazo'), forma='propio', r=2.0*E, cono=92)], z=1.6, de=0, hasta=2.3, peso=3, corta=2.1, entra=.1)
    A['colazo'] = de_tabla(Q['Colazo'], [g(1.15, 1.0, *s('Colazo'), forma='propio', r=2.2*E, cono=92)], z=1.8, de=0, hasta=2.5, peso=2.5, corta=2.3, entra=.1)
    A['justa'] = de_tabla(Q['Justa'], [g(2.05, 1.3, *s('Justa'), forma='franja', largo=6.1*E, ancho=.6*E)], z=3.62, de=2.6, hasta=6.2, peso=3, corta=3.8, entra=1.7)
    A['rodada'] = de_tabla(Q['Rodada'], [g(1.66, .7, forma='franja', largo=5.3*E, ancho=.7*E), g(2.62, .7, *s('Rodada'), forma='franja', largo=5.3*E, ancho=.7*E)], z=2.75, de=1.6, hasta=5.0, peso=2.5, corta=4.2, entra=1.5)
    A['topo'] = de_tabla(Q['Topo'], [g(2.42, 1.1, *s('Topo'), r=1.0*E)], z=2.75, de=1.8, hasta=5.6, peso=2.5, corta=3.7, entra=2.2, viaja=(1.1, 2.2), oculto=[1.1, 2.36])
    A['catapulta'] = de_tabla(Q['Catapulta'], [g(2.36, 1.2, *s('Catapulta'), r=1.3*E)], z=3.45, de=2.4, hasta=6.4, peso=2, corta=4.1, entra=2.1, viaja=(1.4, 2.2))
    A['molinete'] = de_tabla(Q['Molinete'], [g(1.52, .35, forma='propio', r=2.8*E), g(1.97, .35, forma='propio', r=2.8*E), g(2.42, .35, *s('Molinete'), forma='propio', r=2.8*E)], z=1.6, de=0, hasta=2.8, peso=2, corta=3.6, entra=.1)
    A['guantazo'] = de_tabla(Q['Guantazo'], [g(1.42, .3, *s('Guantazo'), forma='franja', largo=4.3*E, ancho=.45*E)], z=3.6, de=1.8, hasta=5.0, peso=2, corta=2.6, entra=.8)
    A['titulos'] = de_tabla(Q['Titulos'], [g(2.02, .2, *s('Titulos'), r=1.3*E)], z=3.1, de=1.6, hasta=5.0, peso=1.5, corta=4.5, entra=1.4)
    A['lenguazo'] = de_tabla(Q['Lenguazo'], [g(1.30, .5, *solo('Lenguazo', 'frenado'), forma='franja', largo=4.35*E, ancho=.45*E), g(1.98, 0, *solo('Lenguazo', 'atraido'), si=0)], z=3.9, de=2.2, hasta=5.1, peso=2, corta=3.0, entra=.6, trae=1.6)
    A['colonia'] = de_tabla(Q['Colonia'], [g(1.62, .5, r=1.1*E), g(2.86, 0, *s('Colonia'), si=0)], z=4.1, de=2.6, hasta=6.2, peso=1.5, corta=3.7, entra=1.4, trae=1.7)
    L = ((1.55, 0, 3.0), (1.77, -.78, 3.5), (1.99, .62, 3.62), (2.21, .10, 2.62), (2.43, -.72, 2.55)); A['lanzas'] = de_tabla(Q['Lluvia'], [g(t, .3, r=.62*E, en=en(x, z, 3.0, E)) for t, x, z in L], z=3.0, de=1.8, hasta=5.4, peso=2, corta=3.3, entra=1.8)
    A['estandarte'] = de_tabla(Q['Estandarte'], [g(1.52, .2, *s('Estandarte'), r=2.0*E)], z=1.3, de=0, hasta=3.0, peso=1.5, corta=3.2, entra=.8, charco=dict(golpe=0, r=round(2.0*E, 2), s=5, color='#e8b43c', estados=[dict(tipo='frenado', s=.8, valor=45)]))
    A['muralla'] = de_tabla(Q['Muralla'], [g(1.98, .7, *s('Muralla'), forma='propio', r=3.1*E, huecos=[-60, 60, 180], hueco=18)], z=2.0, de=0, hasta=3.4, peso=1.5, corta=2.9, entra=.1, escudo=[.5, 1.98, .5])
    A['caballo'] = de_tabla(Q['Caballo'], [g(4.22, 2.0, *s('Caballo'), forma='franja', largo=9.2*E, ancho=.95*E)], z=3.2, de=1.2, hasta=6.4, peso=3, corta=8.3, entra=.1, abierto=[5.4, 7.9])
    A['montura'] = de_tabla(Q['Montura'], [g(2.56, .9, *s('Montura'), forma='franja', largo=5.5*E, ancho=.7*E)], z=3.2, de=1.6, hasta=5.2, peso=2, corta=5.6, entra=1.2)
    for a in A.values():
        for q in a['golpes']:
            for k in ('largo', 'ancho'):
                if k in q: q[k] = round(q[k], 2)
    return A

ARMADILLO = dict(id=QUIEN, nombre='Armadillo Caballero', modelo='armadillo/Armadillo_caballero.glb', rival=None, escala=E, raiz='Armadillo_caballero', camina=.78, corre=2.6, corre_desde=1.6, ficha=dict(nivel=20, rango='minijefe', velocidad=2.4, alto=2.4, radio=.7, alcance=1.9),
    respiro=(.7, 1.3), gestos=GESTOS, sorpresa=('Te_vio', 1.2, 3.1), gana=('Victoria', 1.0, 4.8), quieto=('Guardia', 1.0), aparte={})

def tabla(): D.tabla(dict(ARMADILLO, ataques=ataques()), NOMBRES, FUERA)

def modelo():
    d = D.Diseno('armadillo/Armadillo_caballero.glb'); P = {'Cabeza': 1.5, 'Mandibula': 1.4, 'Ojo*': 2.2, 'Parpado*': 1.6, 'Pupila*': 2.2, 'Ceja*': 1.5, 'Yelmo': 1.4, 'Visera': 1.4, 'Lanza': 1.3, 'Escudo': 1.4, 'Mi*': 1.2, 'Oreja*': 1.2, 'FxHor*': .8}
    print(d.escribir(f'arte3d/monstruos/{QUIEN}/modelo.glb', clips=NOMBRES, quita=FUERA, fuera=MUDAS, entera=(44000, P, 26), niveles=[('PielMedia', 14500, P, 45, .02), ('PielBaja', 5200, P, 70, .09)], efectos=(20000, P, 40), flojos={'Penacho*': .010, 'Pendon*': .012, 'Faldon*': .010, 'FxHor*': .02, 'MiPata*': .010, 'MiAntena*': .012, 'MiMuslo*': .010}))

def sonido():
    import armadillo_sonido as S
    from ardilla_sonido import SR
    nada = np.zeros(int(.05*SR))
    for n in ('miau', 'maulla', 'aire_gato', 'tos', 'caida', 'pasos_g'):          # lo que hacía el rival no va
        if hasattr(S, n): setattr(S, n, (lambda *a, **k: []) if n == 'pasos_g' else (lambda *a, **k: nada))
    d = D.Diseno('armadillo/Armadillo_caballero.glb'); T = {c: d.dura(c) for c in d.clips}
    D.sonidos(QUIEN, S.efectos, T, GESTOS, dict(alerta=(S.quien_va()*.8, -10), herido1=(S.ay_()*.8, -10), herido2=(S.uf_()*.8, -10), pega=(S.pico(S.mix(S.porrazo(1.1), S.lata(520, .3)*.4))*.85, -9), golpazo=(S.pico(S.mix(S.porrazo(.9), S.clang_(.8, .7)*.6))*.85, -6)),
        corta=dict(Lanzazo=.90, Escudazo=1.02, Colazo=1.14, Guantazo=1.41, Lenguazo=99), otros=dict(te_vio=('Te_vio', 3.1, -11), victoria=('Victoria', 4.8, -11), muere=('Muerte', 4.0, -9)))

if __name__ == '__main__':
    for q in (sys.argv[1:] or ['modelo', 'tabla', 'sonido']): dict(modelo=modelo, tabla=tabla, sonido=sonido)[q]()

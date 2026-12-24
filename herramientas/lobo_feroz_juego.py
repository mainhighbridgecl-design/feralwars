"""Lobo feroz para el juego: escribe arte3d/monstruos/lobo_alfa/modelo.glb (esqueleto, sus animaciones y cinco mallas). Reemplaza al Lobo alfa de cajas:
el id sigue siendo lobo_alfa, así la gente no pierde cartas ni misiones.

    python3 herramientas/lobo_feroz_juego.py [salida.glb] [--horno=/tmp/lobo.pkl]      hornea todo (minuto y medio) o lo toma ya horneado

El modelo se diseña en lobo_feroz.py y los archivos que él llama, se anima en lobo_feroz_clips.py y lobo_feroz_pelea.py, y sus sonidos salen de
lobo_feroz_sonidos.py --juego. Lo mueve y le pone los ataques juego3d/combate/lobo_feroz.gd; lo pintan facetado.gdshader y velo_elite.gdshader.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, lobo_feroz as G
from aligerar import caras_vistas

SIN_CLIPS = ('Derrotado',)                                              # el juego no la usa: el caído se va en una nube
HUMO = tuple(f'HumoC{i}' for i in range(5))                             # el humo de su chimenea sale siempre: va con el cuerpo y no con los efectos
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): lo que se mira es la cara, la caperuza y el hacha
OJOS = {f'{p}{q}': 2.2 for p in ('Ojo', 'Pupila') for q in 'DI'}
CARA = {'Cabeza': 1.5, 'Nariz': 1.5, 'Mandibula': 1.4, **OJOS, 'ParpadoD': 1.8, 'ParpadoI': 1.8, 'CejaD': 1.4, 'CejaI': 1.4, 'LabioD': 1.2, 'LabioI': 1.2, 'OrejaD': 1.1, 'OrejaI': 1.1}
OVEJA = {'OvCabeza': 1.3, 'OvCuerpo': .8, **{f'OvPata{i}': .6 for i in range(4)}, 'OvCola': .5, 'OvOjoD': 2.0, 'OvOjoI': 2.0, 'OvOrejaD': 1.0, 'OvOrejaI': 1.0}
ENTERA = {**{n: 1.6 for n in CARA}, **OVEJA, 'OvCabeza': 1.6, 'CasaI': .85, 'PajaD': .8, 'PalosD': .9, 'Capa': .8, 'CapaI': .7, 'Canasta': .8, 'Careta': .8, **{n: .6 for n in HUMO}}
MEDIA = {**CARA, **OVEJA, 'CasaI': 1.0, 'PajaD': .8, 'Capucha': 1.1, 'Hacha': 1.3, 'Capa': .9, 'CapaI': .6, 'Canasta': .8, 'Careta': .7, 'Letrero': .7, **{n: .5 for n in HUMO}}
NO_BAJA = ('Letrero', 'Aldaba', 'Tirita0', 'Tirita1', 'Argolla', 'Cencerro', 'CadenaL', 'LentesC', 'OvPata0', 'OvPata1', 'OvPata2', 'OvPata3', 'OvCola', 'OvArete', 'PulgarD', 'PulgarI', 'PuntasD', 'PuntasI', 'Cinta0a',
           'Cinta0b', 'Cinta1a', 'Cinta1b', 'Trapo0', 'Trapo1', 'CapaI', 'PostigoA', 'PostigoB', 'Harina', 'ParpadoD', 'ParpadoI', 'Lengua1') + HUMO
BAJA = {**CARA, 'Cabeza': 1.3, 'CasaI': .9, 'Capucha': 1.1, 'Hacha': 1.4, 'Pecho': .8, 'Cadera': .7, 'Careta': .6, 'Canasta': .6, 'OvCuerpo': .5, 'OvCabeza': .8, **{f'{p}{q}': 1.3 for p in ('Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie', 'Garra') for q in 'DI'}, **{n: 0 for n in NO_BAJA}}
N_ENTERA, N_MEDIA, N_BAJA, N_EFECTOS = 46000, 14000, 5200, 17000
# en los efectos se cuida lo que se mira de cerca (la cabeza de lobo de nieve, la manada, los colmillos de hielo); las bolitas de polvo y los copos, no
PESO_FX = (('Estela', 6.0), ('Rafaga', 3.0), ('Soplo', 3.0), ('Aro', 2.6), ('Grieta', 2.4), ('Onda', 1.6), ('CabezaV', 1.5), ('QuijadaV', 1.5), ('Manada', 1.0), ('Colm', 1.2), ('Fauce', 1.4), ('Esquirla', 3.0), ('Choque', 2.6),
           ('Destello', 3.0), ('Copo', .9), ('Polvo', .55), ('OndaP', .55), ('Aura', 2.4), ('Escarcha', .8), ('Zeta', 2.0), ('Admira', 2.0), ('Vellon', .7), ('Careta', 1.0))


def peso_fx(n): return next((w for p, w in PESO_FX if n.startswith(p)), 1.0)


def preparar(m):
    """Saca lo que el juego no usa: animaciones, piezas que no aparecen en ninguna, las marcas rojas del piso (el juego las pinta siguiendo los escalones:
    marca_piso.gd), las que nunca se mueven solas y las caras que no se ven nunca."""
    A.saca_clips(m, SIN_CLIPS); fx = [n for n in G.efectos_de(m) if n not in HUMO]; usa = A.usados(m, fx); no_van = [n for n in fx if not usa[n] or n.startswith('Marca')]; van = [n for n in fx if n not in no_van]
    print('efectos que no van:', no_van); print('sin efectos:', sorted({c[0].replace('_loop', '') for c in m.clips} - set().union(*usa.values())))
    print('con velos:', sorted(set().union(*[usa[n] for n in van if any(m.mats[f[3]]['alfa'] < 1 for f in m.piezas[n]['caras'])])))
    for n in no_van: del m.piezas[n]
    m.orden[:] = [n for n in m.orden if n in m.piezas]; print('fundidas:', A.fundir(m, menos=fx))
    blandas = [n for n in m.orden if n in m.blandas]; return van, caras_vistas(m, fuera=van + blandas, cada=.45, n_lados=22)


def escribir(m, ruta, fx, ve):
    return m.escribir_juego(ruta, sueltas=fx, entera=(N_ENTERA, ENTERA, 30), niveles=[('PielMedia', N_MEDIA, MEDIA, 40), ('PielBaja', N_BAJA, BAJA, 80)], efectos=(N_EFECTOS, {n: peso_fx(n) for n in fx}, 40), ralear=A.fino(m, fx, ('Melena', 'Capa', 'Falda', 'Cinta', 'Manga', 'Trapo', 'HumoC')), ve=ve, velos=True)


if __name__ == '__main__':
    ruta = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(A.RAIZ, 'arte3d/monstruos/lobo_alfa/modelo.glb')); horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None)
    m = A.cargar(horno, 'lobo_feroz'); print(escribir(m, ruta, *preparar(m)))

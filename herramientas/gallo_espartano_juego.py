"""Gallo espartano para el juego: escribe arte3d/monstruos/gallo_bravo/modelo.glb (esqueleto, sus animaciones y cinco mallas) y su tropa,
arte3d/monstruos/gallo_bravo/pollito_*.glb (una malla cada uno). Reemplaza al Gallo bravo de cajas: el id sigue siendo gallo_bravo, así la gente no
pierde cartas ni crestas para su montura.

    python3 herramientas/gallo_espartano_juego.py [--horno=/tmp/gallo.pkl] [--solo-tropa | --sin-tropa] [salida.glb]

El modelo se diseña en gallo_espartano.py y se anima en gallo_espartano_clips.py y _pelea.py; los pollitos, en pollito_hoplita.py y _clips.py; sus
sonidos salen de gallo_espartano_sonidos.py --juego. Lo mueve y le pone los ataques juego3d/combate/gallo_espartano.gd, y a la tropa, tropa_pollitos.gd.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import al_juego as A, gallo_espartano as G
from aligerar import caras_vistas

CARPETA = os.path.join(A.RAIZ, 'arte3d/monstruos/gallo_bravo')
SIN_CLIPS = ('Derrotado',)                                              # el juego no la usa: el caído se va en una nube
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): lo que se mira es la cara, el casco y el escudo
CARA = {'Cabeza': 1.4, 'Mandibula': 1.5, 'Casco': 1.35, 'Nasal': 1.4, 'CarrilleraD': 1.35, 'CarrilleraI': 1.35, 'OjosH': 2.2, **{f'{p}{q}': 2.2 for p in ('Ojo', 'Pupila') for q in 'DI'}, 'ParpadoD': 1.8, 'ParpadoI': 1.8, 'CejaD': 1.4, 'CejaI': 1.4, **{f'Cresta{i}': 1.4 for i in range(7)}, **{f'Penacho{i}': 1.1 for i in range(13)}, 'Barba0D': 1.2, 'Barba0I': 1.2, 'Barba1D': 1.2, 'Barba1I': 1.2}
ALAS = {f'{p}{q}{i}{k}': 1.1 for p in ('Pri', 'Sec', 'Ter') for q in 'DI' for i in range(9) for k in ('', 'a', 'b')}
GOLA = {f'Gola{i}_{j}': .9 for i in range(3) for j in range(18)}
COLA = {**{f'{p}{q}{i}': 1.9 for p in ('Hoz', 'Cai') for q in 'DI' for i in range(5)}, **{f'Men{q}{i}{j}': 1.9 for q in 'DI' for i in range(4) for j in range(4)}}
FALDA = [f'Falda{i}' for i in range(14)]
ENTERA = {**CARA, **ALAS, 'Escudo': 1.7, 'Lanza': 1.2, 'Pecho': .95, 'Capa': .8, 'CapaI': .7, **{n: .8 for n in FALDA}}
MEDIA = {**CARA, **ALAS, **GOLA, **COLA, 'Escudo': 2.4, 'Lanza': 1.6, 'Capa': .9, 'CapaI': .6, 'Pecho': .8, **{n: .7 for n in FALDA}, **{f'Penacho{i}': 1.8 for i in range(13)}}
NO_BAJA = ('CapaI', 'Bolsa', 'Vaina', 'Espada', 'Porpax', 'CintaLD', 'CintaLI', 'PulgarD', 'PulgarI', 'PuntasD', 'PuntasI', 'ParpadoD', 'ParpadoI', 'Huevo', 'TapaH', 'Cuna', *(f'Zorro{i}' for i in range(3)), *(f'Tim{q}{i}' for q in 'DI' for i in range(4)))
TOSCAS = ('Pecho', 'Nasal', 'HombroD', 'HombroI', 'Casco', 'CarrilleraD', 'CarrilleraI', 'CanillaD', 'CanillaI', 'AntebrazoD', 'AntebrazoI', 'MusloD', 'MusloI', *FALDA)      # las de chapas y correas sueltas: de lejos, por volumen
BAJA = {**CARA, **ALAS, **{n: 1.0 for n in GOLA}, **{n: 9.0 for n in COLA}, 'Cola': 2.0, 'Cabeza': 1.8, 'Cuello': 1.5, 'Cadera': 1.3, 'Escudo': 1.1, 'OjosH': 6.0, 'Lanza': 6.0, 'Capa': 1.1, 'Pecho': 1.2, 'Casco': 1.6, 'CarrilleraD': 1.5, 'CarrilleraI': 1.5, 'Nasal': 1.4, 'HombroD': 1.2, 'HombroI': 1.2, **{n: .9 for n in FALDA},
        **{f'{p}{q}': 1.7 for p in ('Muslo', 'Canilla', 'Pie', 'Garra', 'Brazo', 'Antebrazo', 'Mano') for q in 'DI'}, **{f'Cresta{i}': 4.0 for i in range(7)}, **{f'Penacho{i}': 8.0 for i in range(13)}, **{n: 0 for n in NO_BAJA}}
N_ENTERA, N_MEDIA, N_BAJA, N_EFECTOS = 48000, 16000, 6600, 18000
PLUMAS = ('Gola', 'Men', 'Pri', 'Sec', 'Ter', 'Cob', 'Penacho', 'Cai', 'Tim')           # son trescientas: sus claves de animación se cuidan menos
PESO_FX = (('Estela', 6.0), ('Rayo', 3.0), ('Punzada', 3.0), ('Esquirla', 3.0), ('Destello', 3.0), ('Choque', 2.6), ('Grito', 2.4), ('Onda', 1.6), ('OndaP', .6), ('Grieta', 2.0), ('Jab', 1.6), ('Vuelta', 2.0), ('CrestaF', 1.3), ('Brasita', 2.0), ('Plumon', 1.6), ('Zeta', 2.0), ('Admira', 2.0), ('Egida', 1.0), ('Domo', 1.0), ('Polvo', .5), ('Flama', .8), ('Huevo', 1.0), ('Lagrima', 2.0), ('Maiz', 2.0), ('Trozo', 2.0))
# la tropa: una malla por pollito, con lo que se mira más cuidado; sin el polvo (los que corren son cinco: se ve igual)
TROPA = ('Chispa', 'Nuez', 'Casquete', 'Bandera', 'Pulga'); N_POLLITO = 2600
PESO_P = {'Cabeza': 1.2, **{f'{p}{q}': 2.0 for p in ('Ojo', 'Cierra', 'Feliz', 'Susto') for q in 'DI'}, 'PicoA': 1.4, 'PicoB': 1.4, 'Escudo': 1.2, 'Arma': 1.3, 'Fuego': 1.2, **{f'Zeta{i}': 2.0 for i in range(3)}}
CLIPS_P = ('Firme', 'Descanso', 'Marcha', 'Carrera', 'Guardia', 'Estocada', 'Lanzar', 'Au', 'Festejo', 'Susto', 'Dormido', 'Saludo', 'Bola', 'Mareado', 'Techo', 'Salto', 'Lloro', 'Empuja')      # las que ordena la tropa en el juego


def peso_fx(n): return next((w for p, w in PESO_FX if n.startswith(p)), 1.0)


def preparar(m):
    """Saca lo que el juego no usa: animaciones, piezas que no aparecen en ninguna, las marcas rojas del piso (el juego las pinta siguiendo los escalones:
    marca_piso.gd), las que nunca se mueven solas y las caras que no se ven nunca."""
    A.saca_clips(m, SIN_CLIPS); fx = G.efectos_de(m); usa = A.usados(m, fx); no_van = [n for n in fx if not usa[n] or n.startswith('Marca')]; van = [n for n in fx if n not in no_van]
    print('efectos que no van:', no_van); print('sin efectos:', sorted({c[0].replace('_loop', '') for c in m.clips} - set().union(*usa.values())))
    print('con velos:', sorted(set().union(*[usa[n] for n in van if any(m.mats[f[3]]['alfa'] < 1 for f in m.piezas[n]['caras'])])))
    for n in no_van: del m.piezas[n]
    m.orden[:] = [n for n in m.orden if n in m.piezas]; print('fundidas:', A.fundir(m, menos=fx))
    blandas = [n for n in m.orden if n in m.blandas]; return van, caras_vistas(m, fuera=van + blandas, cada=.45, n_lados=22)


def escribir(m, ruta, fx, ve):
    fino = A.fino(m, fx, ('Hoz', 'Capa', 'Falda'))
    return m.escribir_juego(ruta, sueltas=fx, entera=(N_ENTERA, ENTERA, 34), niveles=[('PielMedia', N_MEDIA, MEDIA, 60, True), ('PielBaja', N_BAJA, BAJA, 110, True, TOSCAS)], efectos=(N_EFECTOS, {n: peso_fx(n) for n in fx}, 40), ralear=lambda n: (.024, .003, .02) if n.startswith(PLUMAS) else fino(n), ve=ve, velos=True)


def pollito(tipo, ruta):
    import pollito_hoplita as P
    m = P.construir(tipo); m.clips = [c for c in m.clips if c[0].replace('_loop', '') in CLIPS_P]; fuera = [n for n in m.orden if n.startswith('Polvo')]
    for n in fuera: del m.piezas[n]
    m.orden[:] = [n for n in m.orden if n in m.piezas]; ve = caras_vistas(m, fuera=[n for n in m.orden if m.piezas[n]['escala'] < .5], cada=.6, n_lados=18)
    return m.escribir_juego(ruta, entera=(N_POLLITO, PESO_P, 60), niveles=[], ralear=(.012, .0012, .012), ve=ve)


if __name__ == '__main__':
    ruta = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(CARPETA, 'modelo.glb')); horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None); os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if '--solo-tropa' not in sys.argv: m = A.cargar(horno, 'gallo_espartano'); print(escribir(m, ruta, *preparar(m)), flush=True)
    if '--sin-tropa' not in sys.argv:
        for t in TROPA: print(t, pollito(t, os.path.join(os.path.dirname(ruta), f'pollito_{t.lower()}.glb')), flush=True)

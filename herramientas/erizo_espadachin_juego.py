"""Erizo espadachín (107) para el juego: escribe arte3d/monstruos/erizo/modelo.glb (esqueleto, sus animaciones y cuatro mallas).

    python3 herramientas/erizo_espadachin_juego.py [salida.glb] [--horno=/tmp/erizo.pkl]      hornea todo o lo toma ya horneado (al_juego.py)

El modelo se diseña en erizo_espadachin.py, se anima en erizo_espadachin_clips.py y sus sonidos salen de erizo_espadachin_sonidos.py --juego. Lo mueve
y le pone los ataques juego3d/combate/erizo_espadachin.gd; lo pinta juego3d/materiales/facetado.gdshader.

Es un monstruo común: puede haber veinte a la vez. Por eso lleva la piel de cerca, dos más livianas para cuando se ve chico en la pantalla y, aparte, los
efectos (polvo, púas, estelas y la bola en que se convierte), que solo se dibujan mientras se usan.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, erizo_espadachin as G, erizo_espadachin_clips as C
from aligerar import caras_vistas

SIN_CLIPS = ('Derrotado',)                                              # el juego no la usa: el caído se va en una nube
C.LARGO_ALFILER = 9.0                                                   # en el juego los alfileres llegan a casi cuatro bloques (en el video, el rival está al lado)
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): lo que se mira es la cara, el casco de dedal y la aguja
CARA = {'Cabeza': 1.5, 'Nariz': 1.6, 'Mandibula': 1.3, 'Dedal': 1.1, **{f'{p}{q}': 2.2 for p in ('Ojo', 'Pupila') for q in 'DI'}, 'ParpadoD': 1.8, 'ParpadoI': 1.8, 'CejaD': 1.5, 'CejaI': 1.5, 'BigoteD': 1.5, 'BigoteI': 1.5}
PUAS = {**{f'Puas{k}': 1.2 for k in 'FINDB'}, **{f'Lomo{i}{k}': 1.2 for i in range(4) for k in 'DCI'}}
ENTERA = {**CARA, **PUAS, 'Pecho': 1.0, 'Aguja': 1.3, 'Escudo': 1.2, 'EquisD': 1.5, 'EquisI': 1.5, 'FelizD': 1.5, 'FelizI': 1.5}
MEDIA = {**CARA, **PUAS, 'Aguja': 1.6, 'Escudo': 1.2, 'Capa': 1.0, 'Carrete': .7, 'Alfiletero': .8, 'EquisD': 1.4, 'EquisI': 1.4, 'FelizD': 1.4, 'FelizI': 1.4, **{f'Pluma{i}': 1.2 for i in range(6)}}
NO_BAJA = ('ParpadoD', 'ParpadoI', 'EquisD', 'EquisI', 'FelizD', 'FelizI', 'PulgarD', 'PulgarI', 'PuntasD', 'PuntasI', 'Hebra0', 'Hebra1', 'Hebra2', 'Mandibula')
BAJA = {**CARA, **{n: 1.3 for n in PUAS}, 'Cabeza': 1.3, 'Dedal': .9, 'Pecho': .8, 'Gola': .8, 'Aguja': 2.2, 'Escudo': 1.1, 'Capa': 1.1, 'Carrete': .6, 'Alfiletero': .6, **{f'Pluma{i}': 1.6 for i in range(6)},
        **{f'{p}{q}': 1.6 for p in ('Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Muslo', 'Canilla', 'Pie', 'Garra') for q in 'DI'}, **{n: 0 for n in NO_BAJA}}
N_ENTERA, N_MEDIA, N_BAJA, N_EFECTOS = 30000, 7500, 3000, 9000
PESO_FX = (('Estela', 6.0), ('Vuelta', 6.0), ('Firma', 3.0), ('Destello', 3.0), ('Choque', 2.6), ('Estrella', 3.0), ('Exclama', 2.0), ('Alfiler', 2.0), ('Pua', 2.0), ('Punza', 3.0), ('Bola', 1.6), ('Onda', 1.0), ('Polvo', .6), ('Barba', 2.0), ('Gota', 1.5))


def peso_fx(n): return next((w for p, w in PESO_FX if n.startswith(p)), 1.0)


def preparar(m):
    """Saca lo que el juego no usa: animaciones, piezas que no aparecen en ninguna, las que nunca se mueven solas y las caras que no se ven nunca."""
    A.saca_clips(m, SIN_CLIPS); fx = [*G.efectos_de(m), 'Bola']; usa = A.usados(m, fx); no_van = [n for n in fx if not usa[n]]; van = [n for n in fx if usa[n]]
    print('efectos que no van:', no_van); print('sin efectos:', sorted({c[0].replace('_loop', '') for c in m.clips} - set().union(*usa.values())))
    for n in no_van: del m.piezas[n]
    m.orden[:] = [n for n in m.orden if n in m.piezas]; print('fundidas:', A.fundir(m, menos=van))
    blandas = [n for n in m.orden if n in m.blandas]; return van, caras_vistas(m, fuera=van + blandas, cada=.35, n_lados=22)


def escribir(m, ruta, fx, ve):
    fino = A.fino(m, fx, ('Capa', 'Pluma', 'Hebra', 'Lomo', 'Puas'))
    return m.escribir_juego(ruta, sueltas=fx, entera=(N_ENTERA, ENTERA, 26), niveles=[('PielMedia', N_MEDIA, MEDIA, 46), ('PielBaja', N_BAJA, BAJA, 90)], efectos=(N_EFECTOS, {n: peso_fx(n) for n in fx}, 40), ralear=lambda n: tuple(x*.8 for x in fino(n)), ve=ve)


if __name__ == '__main__':
    ruta = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(A.RAIZ, 'arte3d/monstruos/erizo/modelo.glb')); horno = next((a[8:] for a in sys.argv if a.startswith('--horno=')), None)
    m = A.cargar(horno, 'erizo_espadachin'); print(escribir(m, ruta, *preparar(m)))

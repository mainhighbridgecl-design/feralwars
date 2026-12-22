"""Ratón ladrón (105) para el juego: escribe arte3d/monstruos/raton_ladron/modelo.glb (esqueleto, 23 animaciones y cuatro mallas).

    python3 herramientas/raton_ladron_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

El modelo se diseña en raton_ladron.py, se anima en raton_ladron_clips.py y sus sonidos salen de raton_ladron_sonidos.py --juego. Lo mueve y
le pone los ataques juego3d/combate/raton_ladron.gd; lo pinta juego3d/materiales/facetado.gdshader.

Es un monstruo común: puede haber veinte a la vez. Por eso lleva la piel entera (de cerca), dos más livianas para cuando se ve chico en la
pantalla y, aparte, los efectos de los ataques (humo, monedas, estelas), que solo se dibujan mientras se usan.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import raton_ladron as R

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIN_CLIPS = ('Acechar', 'Derrotado')                                    # el juego no las usa: no camina agachado y el caído se borra
NO_VAN = ('Destello2', 'Destello3')                                     # no se mueven en ninguna animación
EFECTOS = ('Humo', 'Polvo', 'Moneda', 'Estrella', 'Destello', 'Choque', 'Exclama', 'Bomba', 'Fx', 'Estela', 'Vuelta')
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): lo que se mira es la cara
CARA = {'Cabeza': 1.5, 'Nariz': 1.6, 'CejaD': 1.4, 'CejaI': 1.4, **{f'{p}{q}': 2.2 for p in ('Ojo', 'Pupila') for q in 'DI'}, 'ParpadoD': 1.8, 'ParpadoI': 1.8}
MEDIA = {**CARA, 'OrejaD': .8, 'OrejaI': .8}
MIEMBROS = [f'{p}{q}' for p in ('Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Canilla', 'Pie', 'Garra') for q in 'DI'] + [f'Cola{i}' for i in range(13)]
BAJA = {**CARA, 'Cabeza': 1.2, 'Saco': .7, 'SacoFondo': .7, 'SacoBoca': .7, 'Pecho': .9, **{n: 1.7 for n in MIEMBROS},
        **{n: 0 for n in ('ParpadoD', 'ParpadoI', 'EquisD', 'EquisI', 'FelizD', 'FelizI', 'AlaLuzD', 'AlaLuzI', 'Boton', 'BigoteD', 'BigoteI', 'Aro', 'PulgarD', 'PulgarI', 'PuntasD', 'PuntasI', 'Hueso', 'Queso', 'Trampa')}}
N_MEDIA, N_BAJA = 7500, 3000

if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(RAIZ, 'arte3d/monstruos/raton_ladron/modelo.glb')
    m = R.construir(); m.clips = [c for c in m.clips if c[0].replace('_loop', '') not in SIN_CLIPS]; fx = [n for n in m.orden if n.startswith(EFECTOS)]
    hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=8, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    if len(a) > 1: m.clips = [c for c in m.clips if c[0].replace('_loop', '') in a[1].split(',')]
    print(m.escribir_juego(ruta, fuera=NO_VAN, sueltas=fx, niveles=[('PielMedia', N_MEDIA, MEDIA), ('PielBaja', N_BAJA, BAJA, 90)], ralear=(.004, .0004, .004)))

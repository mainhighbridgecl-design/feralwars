"""Cabra montañista (Nv 17) para el juego: escribe arte3d/monstruos/cabra_montes/modelo.glb (esqueleto, 18 animaciones y cuatro mallas).

    python3 herramientas/cabra_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

El modelo se diseña en cabra.py y se anima en cabra_clips.py (con PARA_JUEGO: la marca roja del salto y la estrella de los golpes normales las
pone el juego). Sus sonidos salen de cabra_sonido.py --juego. La mueve y le pone los ataques juego3d/combate/cabra_montanista.gd; la pinta
juego3d/materiales/facetado.gdshader.

Es un monstruo común: en los Picos del Aullido hay varias a la vez. Por eso lleva la piel entera (de cerca), dos más livianas para cuando se ve
chica en la pantalla y, aparte, los efectos (cuerda y garfio, nieve, piedras, notas), que solo se dibujan en los clips que los usan.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cabra as K, cabra_clips as A

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# los nombres que usa juego3d/combate/criatura_comun.gd; las que no están aquí ni en VAN no se usan en el juego
NOMBRES = {'Aturdida_loop': 'Aturdido_loop', 'Golpe': 'Impacto', 'Golpe_fuerte': 'Impacto_fuerte'}
SIN_CLIPS = ('Duerme_loop', 'Retrocede_loop', 'Derrotada_loop')        # no duerme, no camina para atrás, y la caída se borra
NO_VAN = ('FxMarca',)                                                   # la marca roja del salto la pone el juego
CARA = {'Cabeza': 1.5, 'Mandibula': 1.3, 'Gafas': 1.4, 'CejaD': 1.4, 'CejaI': 1.4, **{f'{p}{q}': 2.2 for p in ('Ojo', 'Globo', 'Pupila') for q in 'DI'},
        'ParpadoD': 1.8, 'ParpadoI': 1.8, 'BajoD': 1.4, 'BajoI': 1.4}
MEDIA = {**CARA, 'OrejaD': .8, 'OrejaI': .8, 'Pika': 1.3}
MIEMBROS = [f'{p}{q}' for p in ('Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Pantorrilla', 'Pie') for q in 'DI'] + ['Cola']
BAJA = {**CARA, 'Cabeza': 1.2, 'Mochila': .7, 'Pecho': .9, **{n: 1.7 for n in MIEMBROS},
        **{n: 0 for n in ('MareoD', 'MareoI', 'RisaD', 'RisaI', 'EquisD', 'EquisI', 'Lengua', 'PikaCierra', 'PikaMano', 'Brujula', 'Catalejo', 'Tela', 'Perilla')}}
N_MEDIA, N_BAJA = 7500, 3000

if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(RAIZ, 'arte3d/monstruos/cabra_montes/modelo.glb'); A.PARA_JUEGO = True
    m = K.construir(True, None if len(a) < 2 else set(a[1].split(',')))
    m.clips = [(NOMBRES.get(n, n), d, p, f) for n, d, p, f in m.clips if n not in SIN_CLIPS]
    fx = [n for n in m.orden if n.startswith('Fx') and n not in NO_VAN]
    hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=8, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    print(m.escribir_juego(ruta, fuera=NO_VAN, sueltas=fx, niveles=[('PielMedia', N_MEDIA, MEDIA), ('PielBaja', N_BAJA, BAJA, 90)], ralear=(.004, .0004, .004)))

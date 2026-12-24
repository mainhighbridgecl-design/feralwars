"""Gaviota chillona (Puerto Sardina, Nv 15) para el juego: escribe arte3d/monstruos/gaviota/modelo.glb (esqueleto, 19 animaciones y cuatro mallas).

    python3 herramientas/gaviota_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

El modelo se diseña en gaviota.py, se anima en gaviota_clips.py y sus sonidos salen de gaviota_sonido.py juego. La mueve y le pone los ataques
juego3d/combate/gaviota_chillona.gd (sobre criatura_comun.gd); la pinta juego3d/materiales/facetado.gdshader.

Las animaciones son las mismas de la vista previa, con los nombres que espera criatura_comun.gd (Impacto, Impacto_fuerte, Aturdido). Las de
la vista previa que el juego no usa (dormir, retroceder, volar, guardia, el saludo del caído) no van: en plena pelea espera con Idle, más
rápido, porque sus ataques salen de esa postura y vuelven a ella.
Es un monstruo común: lleva la piel entera (de cerca), dos más livianas para cuando se ve chica en la pantalla y, aparte, los efectos (ondas del
grito, la bandada, la marca, estrellas, plumas), que solo se dibujan mientras se usan.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gaviota as G
import gaviota_clips as C

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# nombre en el juego <- clip de gaviota_clips.py
NOMBRES = {'Idle_loop': 'Idle_loop', 'Caminar_loop': 'Caminar_loop', 'Correr_loop': 'Correr_loop',
           'Anuncia': 'Anuncia', 'Acicala': 'Acicala', 'Pisotea': 'Pisotea', 'Ladea': 'Ladea', 'Rie': 'Rie', 'Te_vio': 'Te_vio',
           'Picotazo': 'Picotazo', 'Aletazo': 'Aletazo', 'Grito': 'Grito', 'Bandada': 'Bandada', 'Picada': 'Picada',
           'Impacto': 'Golpe', 'Impacto_fuerte': 'Golpe_fuerte', 'Aturdido_loop': 'Aturdida_loop', 'Baila': 'Baila', 'Muerte': 'Muerte'}
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): lo que se mira es la cara y el cucurucho
OJOS = {f'{p}{q}': 2.2 for p in ('Ojo', 'Globo', 'Pupila') for q in 'DI'}
CARA = {'Cabeza': 1.6, 'Pico': 1.8, 'Mandibula': 1.8, 'CejaD': 1.4, 'CejaI': 1.4, 'ParpadoD': 1.8, 'ParpadoI': 1.8, **OJOS}
MEDIA = {**CARA, 'Megafono': 1.3, 'Gorro': 1.1, 'Cangrejo': 1.2}
MIEMBROS = [f'{p}{q}' for p in ('Brazo', 'Antebrazo', 'Mano', 'Remeras', 'Muslo', 'Pantorrilla', 'Pie') for q in 'DI']
BAJA = {**CARA, 'Cabeza': 1.3, 'Megafono': 1.0, **{n: 1.6 for n in MIEMBROS},
        **{n: 0 for n in ('ParpadoD', 'ParpadoI', 'EquisD', 'EquisI', 'RisaD', 'RisaI', 'MareoD', 'MareoI', 'Lengua', 'Pito', 'Cabo', 'OjitoD', 'OjitoI', 'Orejeras')}}
N_MEDIA, N_BAJA = 8000, 3200


def clips_del_juego():
    tabla = {n: (T, f) for n, T, f in C.CLIPS_JUEGO}
    return [(juego, *tabla[viejo]) for juego, viejo in NOMBRES.items()]


if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(RAIZ, 'arte3d/monstruos/gaviota/modelo.glb'); os.makedirs(os.path.dirname(ruta), exist_ok=True)
    m = G.construir(False); m.clips = []; m.nombre = 'Gaviota_chillona'
    lista = clips_del_juego()
    if len(a) > 1: lista = [c for c in lista if c[0].replace('_loop', '') in a[1].split(',')]
    C.animar(m, None, lista)
    fx = [n for n in m.orden if n.startswith('Fx')]
    hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=8, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    print(m.escribir_juego(ruta, sueltas=fx, niveles=[('PielMedia', N_MEDIA, MEDIA), ('PielBaja', N_BAJA, BAJA, 90)], ralear=(.004, .0004, .004)))

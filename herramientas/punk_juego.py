"""Hiena Punk para el juego: escribe arte3d/monstruos/hiena_punk/modelo.glb (una malla con esqueleto y sus clips) y juego/datos/ataques_hiena_punk.json.

    python3 herramientas/punk_juego.py               las dos cosas (unos 6 minutos; con meshoptimizer instalado)
    python3 herramientas/punk_juego.py tabla         solo la tabla, con los modelos que quedaron en /tmp/punk_juego de la última vez

Es el mismo modelo de punk.py en su versión para jugar (PUNK_JUEGO): sin los avisos del piso ni los estados del rival, que los pone el juego cuando le
consta que pegó; lo escrito mira al jugador; el Paseo dura seis bloques, las tres latas caen donde apunta y el globo de chicle no sale volando en el clip,
porque lo suelta juego3d/combate/hiena_punk.gd y persigue solo. Los ataques parten en el segundo en que empieza su aviso (`partes`).
"""
import os, sys
os.environ['PUNK_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro
import punk_tecnicas as PT

NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Camina_loop='Caminar_loop', Patina_loop='Correr_loop')          # como los busca criatura_comun.gd
FUERA = {'Saludo', 'Derrotado_loop', 'Bloqueo', 'Duerme_loop'}          # del video de personalidad: el juego no los usa
CORTA = dict(Muerte=5.4)          # segundos: después ya desapareció
# de lejos se la reconoce por la cresta, los ojos y Pelusa: esas piezas conservan más detalle; la cadena y los dedos se aligeran
PESO = {f'{n}{l}': v for l in 'DI' for n, v in (('Globo', 1.6), ('Pupila', 2.0), ('Ojo', 1.8), ('Parpado', 1.4), ('Bajo', 1.2), ('Ceja', 1.6), ('Oreja', 1.2), ('Patilla', .8), ('PeOjo', 1.6), ('PeAla', .8), ('PeMano', .7))}
PESO.update(Cabeza=1.4, Mandibula=1.2, Tabla=1.1, Pelusa=1.0, PeCabeza=1.3, PePico=1.4, Tacho=.4, Tapa=.4, Cartel=.8, Candado=1.0, **{f'Cresta{i}': 1.5 for i in range(4)}, **{f'Eslabon{i}': .45 for i in range(40)}, **{f'Dedo{l}{i}{t}': .7 for l in 'DI' for i in range(8) for t in ('', 'a', 'b')})
# lo pintado en el piso son trazos finos: si se aligeran como el resto, desaparecen
PINTURA = dict(FxCharco=5, FxLinea=6, FxQuema=5, FxHoyo0=3, FxHoyo1=3, FxMuOjos=14, FxMuCejas=14, FxMuBoca=14, FxMuNariz=14, FxMuCresta=14, FxPared=.5, **{f'FxMural{i}': 14 for i in range(24)}, **{f'FxFirma{i}': 10 for i in range(3)}, **{f'FxPegote{i}': 3 for i in range(3)})
CARPETA = '/tmp/punk_juego'
CARA = os.path.join(CARPETA, 'Hiena_punk.glb'); RIVAL = os.path.join(CARPETA, 'Recluta_del_punk.glb')

def recorta(clips, partes):
    """Cada ataque desde su aviso: lo de antes es un compás de guardia, para que en el video caiga a ritmo."""
    S = []
    for n, T, f, *mas in clips:
        if n in FUERA: continue
        p = partes.get(n, 0.0); T = min(T, CORTA.get(n, T)); S.append((NOMBRES.get(n, n), round(T - p, 4), (lambda t, f=f, p=p: f(t + p)) if p else f, *mas))
    return S

def modelo(ruta):
    import punk
    from shinobi import aliviar
    m = punk.construir(True); partes = PT.partes(); os.makedirs(CARPETA, exist_ok=True); m.clips = recorta(m.clips, partes); m.rival.clips = recorta(m.rival.clips, partes); print('sin uso:', punk.poda(m))
    m.escribir(CARA); m.rival.escribir(RIVAL); print('enteros en', CARPETA)          # de estos lee punk_tecnicas.py dónde va el cuerpo del jugador
    fx = [n for n in m.orden if n.startswith('Fx')]; hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=4, vistas=14); print(f'caras que se ven: {quedan} de {hay}')
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    print(m.escribir_juego(ruta, sueltas=fx, niveles=[('PielMedia', 14000, PESO), ('PielBaja', 5000, PESO)], entera=(40000, dict(PESO, **{f'Eslabon{i}': .8 for i in range(40)}), 26), efectos=(30000, PINTURA), ralear=(.004, .0004, .004)), round(os.path.getsize(ruta)/1e6, 1), 'MB')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] != ['tabla']: modelo(a[0] if a else os.path.join(RAIZ, 'arte3d/monstruos/hiena_punk/modelo.glb'))
    PT.escribe(CARA, RIVAL)

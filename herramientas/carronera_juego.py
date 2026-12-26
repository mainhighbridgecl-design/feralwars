"""Hiena Carroñera para el juego: escribe arte3d/monstruos/hiena_carronera/modelo.glb (una malla con esqueleto y sus clips), las cosas suyas que quedan
sueltas en el mundo (cosas/: sus tres soldados, el estandarte y el balde) y juego/datos/ataques_hiena_carronera.json.

    python3 herramientas/carronera_juego.py               todo (unos 7 minutos; con meshoptimizer instalado)
    python3 herramientas/carronera_juego.py tabla         solo la tabla, con los modelos que quedaron en /tmp/carronera_juego de la última vez
    python3 herramientas/carronera_juego.py cosas         solo las cosas sueltas

Es el mismo modelo de carronera.py en su versión para jugar (CARRONERA_JUEGO): sin los avisos del piso, el charco ni los estados del rival, que los pone el
juego cuando le consta que pegó; las palabras miran al jugador; el Ariete corre cinco bloques y no choca contra una roca, sino que clava el tronco en la
tierra; la cuchilla cae a siete; y el estandarte que planta es otro, que se puede romper. Los ataques parten en el segundo en que empieza su aviso (`partes`).
"""
import copy, os, sys
os.environ['CARRONERA_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro
import carronera_tecnicas as CT

NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Camina_loop='Caminar_loop', Corre_loop='Correr_loop')          # como los busca criatura_comun.gd
FUERA = {'Saludo', 'Derrotado_loop', 'Bloqueo', 'Duerme_loop'}          # del video de personalidad: el juego no los usa
CORTA = dict(Muerte=9.0)          # segundos: después ya desapareció
SIEMPRE = ('Cuchilla', 'Tambor', 'Estandarte', 'Tizon')          # lo que lleva puesto; lo demás sale solo en algunos clips y va en la malla de los efectos
TROPA = ('Balde', 'Colador', 'Escoba')
# de lejos se la reconoce por la olla, los colmillos y los ojos: esas piezas conservan más detalle; los dedos y lo que cuelga se aligeran
PESO = {f'{n}{l}': v for l in 'DI' for n, v in (('Globo', 1.6), ('Pupila', 2.0), ('Ojo', 1.8), ('Parpado', 1.4), ('Bajo', 1.2), ('Ceja', 1.6), ('Oreja', 1.1), ('TiOjo', 1.6), ('TiAla', .9), ('Mareo', .4), ('Corazon', .5), ('Equis', .6))}
PESO.update(Cabeza=1.4, Mandibula=1.5, Olla=1.3, Cuchilla=1.1, Collar=.7, TiCuerpo=1.0, TiCabeza=1.2, Argolla=.6, Colgajos=.6, Bolsa=.6, **{f'Dedo{l}{i}{t}': .7 for l in 'DI' for i in range(4) for t in 'ab'})
# lo delgado (palabras, sombras con cara) conserva más; los pedazos de tierra y de fierro, menos
FINO = dict(FxHorda=2, FxGrieta=2, FxCorte=2, FxQuema=2, RedAbierta=1.4, BaldeK=1.4, ColadorK=1.4, EscobaK=1.4, **{f'FxSombra{i}': 1.5 for i in range(4)}, **{f'FxTerron{i}': .7 for i in range(9)}, **{f'FxSalpica{i}': .7 for i in range(10)})
CARPETA = '/tmp/carronera_juego'
CARA = os.path.join(CARPETA, 'Hiena_carronera.glb'); RIVAL = os.path.join(CARPETA, 'Recluta_de_la_carronera.glb')
DESTINO = os.path.join(RAIZ, 'arte3d/monstruos/hiena_carronera')
COSAS = dict(balde=('Balde', 2600), colador=('Colador', 2600), escoba=('Escoba', 2600), estandarte=('Estandarte', 2200), cubo=('Cubo', 700))          # archivo -> (pieza, triángulos de cerca)

def dueña(m, n):
    """La pieza de la que cuelga todo ese objeto (Balde, Olla...)."""
    while m.piezas[n]['padre'] not in (None, 'Hiena'): n = m.piezas[n]['padre']
    return n
def sueltas(m): return [n for n in m.orden if n.startswith('Fx') or (n != 'Hiena' and dueña(m, n) not in ('Cadera',) + SIEMPRE)]
def recorta(clips, partes):
    """Cada ataque desde su aviso: lo de antes es un compás de guardia, para que en el video caiga a ritmo."""
    S = []
    for n, T, f, *mas in clips:
        if n in FUERA: continue
        p = partes.get(n, 0.0); T = min(T, CORTA.get(n, T)); S.append((NOMBRES.get(n, n), round(T - p, 4), (lambda t, f=f, p=p: f(t + p)) if p else f, *mas))
    return S
def salen(m, piezas):
    """En qué clips se ve alguna de esas piezas (manda la de más arriba: lo que cuelga de algo guardado no se ve)."""
    S = []; piezas = [p for p in piezas if m.piezas[p]['padre'] == 'Hiena']
    for n, T, f, fps in m.clips:
        if any(float(np.max(np.abs(np.asarray(q[p]['s'], float)))) > .05 for q in (f(k/10) for k in range(int(T*10) + 1)) for p in piezas if p in q and 's' in q[p]): S.append(n.replace('_loop', ''))
    return S
def cosas(m):
    """Cada cosa suelta en su archivo, parada en el origen y sin clips: la mueve el juego."""
    for arch, (pieza, tris) in COSAS.items():
        s = copy.copy(m); s.orden = [n for n in m.orden if n == pieza or (n != 'Hiena' and not n.startswith('Fx') and dueña(m, n) == pieza)]; s.piezas = {n: dict(m.piezas[n]) for n in s.orden}; s.piezas[pieza].update(padre=None, escala=1.0); s.clips = []; s.blandas = type(m.blandas)()
        r = os.path.join(DESTINO, 'cosas', arch + '.glb'); os.makedirs(os.path.dirname(r), exist_ok=True); print(arch, s.escribir_juego(r, niveles=[('PielMedia', max(300, tris//3), {})], entera=(tris, {}, 26)))
def modelo(ruta):
    import carronera
    m = carronera.construir(True); partes = CT.partes(); os.makedirs(CARPETA, exist_ok=True); m.clips = recorta(m.clips, partes); m.rival.clips = recorta(m.rival.clips, partes); print('sin uso:', carronera.poda(m))
    m.escribir(CARA); m.rival.escribir(RIVAL); print('enteros en', CARPETA)          # de estos lee carronera_tecnicas.py dónde va cada cosa
    fx = sueltas(m); hay, quedan = m.sacar_escondidas(fuera=[n for n in fx if n.startswith('Fx')], por_clip=4, vistas=14); print(f'caras que se ven: {quedan} de {hay}')
    cosas(m); T = salen(m, TROPA); V = salen(m, fx); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    print(m.escribir_juego(ruta, sueltas=fx, niveles=[('PielMedia', 14000, PESO), ('PielBaja', 5000, PESO)], entera=(42000, PESO, 26), efectos=(42000, FINO), ralear=(.004, .0004, .004)), round(os.path.getsize(ruta)/1e6, 1), 'MB')
    open(os.path.join(CARPETA, 'salen.txt'), 'w').write(' '.join(T) + '\n' + ' '.join(V))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['cosas']:
        import carronera; m = carronera.construir(False); carronera.hornear_luz(m); cosas(m); sys.exit()
    if a[:1] != ['tabla']: modelo(a[0] if a else os.path.join(DESTINO, 'modelo.glb'))
    T, V = (q.split() for q in open(os.path.join(CARPETA, 'salen.txt')).read().split('\n')); CT.escribe(CARA, RIVAL, T, V)

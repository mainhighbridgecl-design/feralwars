"""Jabalí Rockero para el juego: escribe arte3d/monstruos/jabali_rockero/modelo.glb (una malla con esqueleto y sus clips), parlante.glb (el amplificador que
planta en el piso) y juego/datos/ataques_jabali_rockero.json.

    python3 herramientas/rockero_juego.py               todo (unos 6 minutos; con meshoptimizer instalado)
    python3 herramientas/rockero_juego.py tabla         solo la tabla, con los modelos que quedaron en /tmp/rockero_juego de la última vez

Es el mismo modelo de rockero.py en su versión para jugar (ROCKERO_JUEGO): sin los avisos del piso ni los estados del rival, que los pone el juego cuando le
consta que pegó; lo escrito mira al jugador y las ondas llegan justo hasta donde pegan. El Mosh, el Salto y el Derrape corren en su lugar, porque al monstruo
lo mueve el juego. Los ataques parten en el segundo en que empieza su aviso (`partes`).
"""
import os, sys
os.environ['ROCKERO_JUEGO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro
import rockero_tecnicas as RT

NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte')          # como los busca criatura_comun.gd
FUERA = {'Saludo', 'Derrotado_loop', 'Bloqueo', 'Duerme_loop'}          # del video de personalidad: el juego no los usa
CORTA = dict(Muerte=5.4)          # segundos: después ya desapareció
CARPETA = '/tmp/rockero_juego'; CARA = os.path.join(CARPETA, 'Jabali_rockero.glb'); RIVAL = os.path.join(CARPETA, 'Recluta_del_rockero.glb'); SAL = os.path.join(RAIZ, 'arte3d/monstruos/jabali_rockero')
AMPLI = ('Ampli', 'Cono0', 'Cono1', 'Perilla')

def pesos(m):
    """Qué conserva más detalle: de lejos se lo reconoce por la cresta, la cara, la guitarra y Fusa; los dedos y el cable se aligeran."""
    P = {}
    for n in m.orden:
        for k, v in (('Cresta', 1.5), ('Pupila', 2.0), ('Globo', 1.6), ('Ojo', 1.8), ('Parpado', 1.4), ('Bajo', 1.2), ('Ceja', 1.6), ('Oreja', 1.2), ('Cabeza', 1.4), ('Mandibula', 1.2), ('Arma', 1.3), ('Fu', .9), ('Cable', .4), ('Dedo', .7), ('Cadena', .5), ('Ampli', .8)):
            if n.startswith(k): P[n] = v
    return P

def en_su_lugar(clips):
    """Los que corren o saltan: se les descuenta lo que avanza la cadera hasta que pegan (eso lo mueve el juego) y parte de lo que resbalan después."""
    S = []
    for n, T, f, *mas in clips:
        if n in RT.VIAJA:
            t0, h, queda = RT.VIAJA[n]; z = lambda t, f=f: float(np.asarray(f(t).get('Cadera', {}).get('t', (0, 0, 0)))[2]); z0, z1, tf = z(t0), z(h), h + .9
            def g(t, f=f, z=z, t0=t0, h=h, queda=queda, z0=z0, z1=z1, tf=tf):
                o = dict(f(t)); d = 0.0 if t <= t0 else z(t) - z0 if t <= h else z1 - z0 + (1 - queda)*(z(min(t, tf)) - z1); o['Jabali'] = dict(o.get('Jabali', {}), t=np.array([0.0, 0.0, -d])); return o
            f = g
        S.append((n, T, f, *mas))
    return S
def recorta(clips, partes):
    """Cada ataque desde su aviso: lo de antes es un compás de guardia, para que en el video caiga a ritmo."""
    S = []
    for n, T, f, *mas in clips:
        if n in FUERA: continue
        p = partes.get(n, 0.0); T = min(T, CORTA.get(n, T)); S.append((NOMBRES.get(n, n), round(T - p, 4), (lambda t, f=f, p=p: f(t + p)) if p else f, *mas))
    return S
def poda(m):
    """Saca las piezas de efecto que ningún clip muestra: pesan y no se ven nunca."""
    vi = set()
    for _, T, pose, fps in m.clips:
        for i in range(int(round(T*fps)) + 1):
            for n, q in pose(i/fps).items():
                if n not in vi and n.startswith('Fx') and 's' in q and float(np.max(np.abs(q['s']))) > .02: vi.add(n)
    fu = [n for n in m.orden if n.startswith('Fx') and n not in vi and not any(m.piezas[h]['padre'] == n for h in m.orden)]
    for n in fu: m.orden.remove(n); del m.piezas[n]
    return len(fu)
def parlante():
    """El amplificador solo, para dejarlo en el piso: los conos laten con cada golpe."""
    import math, rockero
    m = rockero.construir(); rockero.hornear_luz(m); q = m.piezas['Ampli']['pivote'].copy()
    for n in list(m.orden):
        if n not in AMPLI: m.orden.remove(n); del m.piezas[n]
    m.piezas['Ampli']['padre'] = None; late = lambda t: math.exp(-9*t)*abs(math.sin(t*38))
    m.clip('Idle_loop', .8, lambda t: {}); m.clip('Late', .8, lambda t: dict(Cono0=dict(t=(0, 0, .030*late(t))), Cono1=dict(t=(0, 0, .030*late(t))), Ampli=dict(s=(1 + .06*late(t), 1 - .05*late(t), 1 + .06*late(t)))))
    print('parlante', m.escribir_juego(os.path.join(SAL, 'parlante.glb'), bajo=0, entera=(2600, {}, 26)), 'pivote', q)
def modelo(ruta):
    import rockero
    m = rockero.construir(True); partes = RT.partes(); os.makedirs(CARPETA, exist_ok=True); m.clips = recorta(en_su_lugar(m.clips), partes); m.rival.clips = recorta(m.rival.clips, partes); print('sin uso:', poda(m))
    m.escribir(CARA); m.rival.escribir(RIVAL); print('enteros en', CARPETA)          # de estos salen las cuentas de la tabla
    fx = [n for n in m.orden if n.startswith('Fx')]; hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=4, vistas=14); print(f'caras que se ven: {quedan} de {hay}')
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True); PE = pesos(m)
    print(m.escribir_juego(ruta, sueltas=fx, niveles=[('PielMedia', 14000, PE), ('PielBaja', 5000, PE)], entera=(40000, PE, 26), efectos=(22000, {}), ralear=(.004, .0004, .004)), round(os.path.getsize(ruta)/1e6, 1), 'MB')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['parlante']: parlante(); sys.exit()
    if a[:1] != ['tabla']: modelo(os.path.join(SAL, 'modelo.glb')); parlante()
    RT.escribe(CARA, RIVAL)

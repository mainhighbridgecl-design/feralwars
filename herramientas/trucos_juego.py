"""Pasa al juego una criatura de los videos: escribe arte3d/monstruos/<kit>/modelo.glb (una malla con esqueleto y sus clips) y juego/datos/ataques_<kit>.json.

    python3 herramientas/trucos_juego.py salamandra_malabarista            las dos cosas (unos 5 minutos)
    python3 herramientas/trucos_juego.py salamandra_malabarista tabla      solo la tabla
    python3 herramientas/trucos_juego.py salamandra_malabarista modelo /tmp/x.glb Bola_caliente,Idle_loop      para probar con pocos clips

Es el mismo modelo de los videos en su versión para jugar. Lo que dependía del video se calla solo, sin tocar los archivos de cada criatura:
  · los avisos del piso y los estados del rival: los pone el juego, a él le consta si pegó
  · el humo y el fuego hechos con piezas: en el juego son partículas (los suelta su script)
  · las palabras (PUM, CLAP) miran al que la tiene de frente
  · cada ataque parte en el segundo en que empieza su aviso («parte»); lo de antes era guardia, para que en el video cayera a ritmo
Cada una pelea con su script (juego3d/combate/<kit>.gd).
"""
import importlib, inspect, json, math, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro

NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Camina_loop='Caminar_loop', Corre_loop='Correr_loop')          # como los busca criatura_comun.gd
AVISOS = ('marca', 'franja', 'cuna', 'zona', 'linea', 'carriles', 'sombra', 'elevado', 'empujado')          # se callan siempre; los demás estados, solo si van sobre el rival
CARTEL = r'Fx(Clap|Nota|Zzz|Duda|Corazon|Cura|EstV|Golpe|Estrella|Alerta|Epa|Num|Furia|Mas|Grito|Anillo)'          # además de las palabras: lo que se lee de frente
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Globo', 1.6), ('Pupila', 2.0), ('Ojo', 1.8), ('Iris', 1.8), ('Parpado', 1.4), ('Bajo', 1.2), ('Ceja', 1.5))}
DEDOS = {f'Dedo{l}{i}{t}': .7 for l in 'DI' for i in range(8) for t in ('', 'a', 'b')}

# modulo: el archivo de su modelo · raiz: su primera pieza · fuera: piezas que no van · clips: los que el juego no usa · mats: materiales que en el juego
# van de otra forma (ahí todo lo que tiene emisión es luz pareja) · peso: qué conserva más detalle de lejos · entera, media, baja, efectos: triángulos
CRIATURAS = dict(
    salamandra_malabarista=dict(modulo='malabarista', clips={'Pose_equilibrio_loop', 'Pose_alto_loop', 'Pose_gorra_loop', 'Pose_se_cayo_loop', 'Duerme_loop', 'Bloqueo', 'Llueve'}, corta=dict(Muerte=7.6),
        fuera=r'Fx(Fuego|Soplo|Humo|Quema|CebraLuz|Seguro|Sombra|Marca|Lleno|Focos|Franja|Cuna|Caracol|Baja|Sube|Blanco)',
        mats=dict(Garganta=dict(emis=None), Pinta=dict(emis=None, base=(.62, .62, .62)), Papel=dict(emis=None), Humo=dict(emis=None), Ojo=dict(emis=(.44, .43, .41))),
        peso=dict(OJOS, **DEDOS, Cabeza=1.4, Mandibula=1.2, Bombin=1.3, Pelota=.8, Poste=.8, FoCuerpo=1.2), entera=(40000, 26), media=14000, baja=5000, efectos=22000),
)

def callar(FX):
    """Apaga los avisos y lo que se dibuja sobre el rival (en='o:...') antes de que los clips tomen esas funciones."""
    for n in AVISOS:
        if inspect.isfunction(getattr(FX, n, None)): setattr(FX, n, lambda *a, **k: {})
    for n, f in list(vars(FX).items()):
        if not inspect.isfunction(f) or not f.__module__.endswith('_fx') or n.startswith('_') or 'en' not in inspect.signature(f).parameters: continue          # solo efectos: las manos y los pies (marcial.py) también se agarran del otro
        def solo_suyo(*a, _f=f, _s=inspect.signature(f), **k):
            q = _s.bind(*a, **k); q.apply_defaults(); return {} if str(q.arguments.get('en') or '').startswith('o:') else _f(*a, **k)
        setattr(FX, n, solo_suyo)

def _ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def al_frente(q):
    """Le quita el giro de lado: queda mirando hacia donde mira ella, que es donde está el jugador."""
    if 'r' not in q: return q
    r = np.asarray(q['r'], float); return dict(q, r=_ry(-math.atan2(r[0, 2], r[2, 2])) @ r)
def limpia(f, p, fuera, lee):
    def g(t): return {n: (al_frente(q) if lee(n) else q) for n, q in f(t + p).items() if not fuera(n)}
    return g

def partes(kit):
    """clip -> en qué segundo empieza su aviso (de ahí parte en el juego)."""
    J = tabla(kit); return {a['clip']: float(a.get('parte') or 0.0) for a in J['ataques'].values()}
def construye(kit, solo=None):
    c = CRIATURAS[kit]; FX = importlib.import_module(c['modulo'] + '_fx'); callar(FX); M = importlib.import_module(c['modulo']); m = M.construir(True, solo); D = partes(kit)
    for n, q in c.get('mats', {}).items(): m.mats[n].update(q)
    fu, pal = re.compile(c['fuera']).match, set(getattr(FX, 'PALABRAS', {})); lee = lambda n: n in pal or bool(re.match(CARTEL, n)); S = []
    for n, T, f, *mas in m.clips:
        if n in c['clips']: continue
        p = D.get(n, 0.0); T = min(T, c.get('corta', {}).get(n, T)); S.append((c.get('nombres', {}).get(n, NOMBRES.get(n, n)), round(T - p, 4), limpia(f, p, fu, lee), *mas))
    m.clips = S; vi = set()
    for _, T, f, *_x in m.clips:          # se sacan las piezas de efecto que ningún clip muestra: pesan y no se ven nunca
        for i in range(int(round(T*30)) + 1): vi |= {n for n, q in f(i/30).items() if n.startswith('Fx') and 's' in q and float(np.max(np.abs(q['s']))) > .02}
    sobra = [n for n in m.orden if n.startswith('Fx') and n not in vi and not any(m.piezas[h]['padre'] == n for h in m.orden)]
    for n in sobra: m.orden.remove(n); del m.piezas[n]
    print('piezas de efecto sin uso:', len(sobra), '· quedan', len(m.orden)); return m
def modelo(kit, ruta, solo=None):
    c = CRIATURAS[kit]; m = construye(kit, solo); fx = [n for n in m.orden if n.startswith('Fx')]
    if solo is None: hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=4, vistas=14); print(f'caras que se ven: {quedan} de {hay}')
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    print(m.escribir_juego(ruta, sueltas=fx, niveles=[('PielMedia', c['media'], c['peso']), ('PielBaja', c['baja'], c['peso'])], entera=(c['entera'][0], c['peso'], c['entera'][1]), efectos=(c['efectos'], c.get('peso_fx', {})), ralear=(.004, .0004, .004)), round(os.path.getsize(ruta)/1e6, 1), 'MB')

_T = {}
def tabla(kit):
    """La tabla de su archivo de técnicas, con su ficha y los clips con el nombre que tienen en el juego."""
    if kit not in _T:
        c = CRIATURAS[kit]; T = importlib.import_module(c['modulo'] + '_tecnicas'); J = T.arma(); f = c.get('ficha')
        if f: J['ficha'] = dict(J.get('ficha') or {}, **f)
        J['ficha'].update(kit=kit, id=kit); _T[kit] = J
        J['con_efectos'] = [n for n in J['con_efectos'] if not {n, n + '_loop'} & c['clips']]
        for a in J['ataques'].values(): a.setdefault('fijas', []); a.setdefault('ritmos', [[0.0, 1.0]])          # los que no pegan de la forma normal
    return _T[kit]
def escribe(kit):
    J = tabla(kit); r = os.path.join(RAIZ, f'juego/datos/ataques_{kit}.json'); json.dump({kit: J}, open(r, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(r, len(J['ataques']), 'ataques', J['ficha'])

if __name__ == '__main__':
    a = sys.argv[1:]; kit = a[0]; que = a[1] if len(a) > 1 else ''
    if que != 'tabla': modelo(kit, a[2] if len(a) > 2 else os.path.join(RAIZ, 'arte3d/monstruos', kit, 'modelo.glb'), set(a[3].split(',')) if len(a) > 3 else None)
    if que != 'modelo': escribe(kit)

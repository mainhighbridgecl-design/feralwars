"""Escorpión pistolero para el juego: escribe arte3d/monstruos/escorpion_desierto/modelo.glb (el modelo con esqueleto, sus animaciones y tres tamaños de malla).

    python3 herramientas/pistolero_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido
    HORNO=/tmp/x.pkl python3 ...                                            guarda ahí los movimientos ya calculados (o los usa, si están): lo demás tarda un minuto

modelo.glb trae cuatro mallas con el mismo esqueleto: «Piel» (de cerca), «PielMedia» y «PielBaja» (cuando se ve chico en la pantalla) y
«PielEfectos» (balas, fogonazos, espejismos, cactus, remolino...), que solo se dibuja en los clips que la usan. Se diseña en pistolero.py y se anima en
pistolero_clips.py y pistolero_ataques.py; lo mueve y le pone los ataques juego3d/combate/escorpion_pistolero.gd; sus sonidos salen de
pistolero_sonido.py --juego. Las marcas y las líneas rojas del piso no van en el modelo: las pone el juego. Lo que cae lejos (las balas, la dinamita, los
cactus, Rulo cuando la trae de vuelta) también lo corre el juego, hueso por hueso, hasta donde está el jugador.
"""
import os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro
import pistolero as L, pistolero_ataques as A
from pistolero_ataques import *

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/escorpion_desierto')
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): el sombrero, el bigote, el poncho, la cola y Rulo son lo que lo hace él
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Ojo', 1.7), ('Globo', 1.5), ('Pupila', 2.0), ('Parpado', 1.5), ('Bajo', 1.2), ('Ceja', 1.6))}
def pesos(m, baja):
    w = {}
    for n in m.orden:
        if n.startswith('Fx'): continue
        if n.startswith('Rulo'): v = .95 if not baja else .80
        elif n.startswith('Sombrero'): v = 1.0 if n == 'Sombrero' else (.9 if not baja else 0)
        elif n.startswith('Bigote'): v = 1.5 if not baja else 1.6
        elif n.startswith(('Pon', 'Cola', 'Aguijon')): v = 1.0 if not baja else 1.1
        elif n.startswith(('Arma', 'Tambor', 'Martillo')): v = 1.1 if not baja else 1.0
        elif n.startswith(('Bala', 'Cart')) and not n.startswith('Cartel'): v = .7 if not baja else 0
        elif n.startswith('Pantu'): v = .80 if not baja else .70
        elif n.startswith('Esp'): v = .9 if not baja else .5
        elif n.startswith('Luz'): v = .7 if not baja else 0
        elif n.startswith(('Reloj', 'Aguja', 'Cartel', 'Cero', 'Armonica')): v = .9 if not baja else .5
        elif n.startswith(('Risa', 'Equis', 'Mareo')): v = 1.0 if not baja else 0
        elif n.startswith(('Paja', 'Punta', 'Quel')): v = .8 if not baja else .5
        else: v = 1.0
        if n in OJOS: v = OJOS[n]*(1.0 if not baja else .8)
        if baja and n in ('RuloRisa', 'RuloCierra', 'RuloLengua', 'RuloBoca', 'BocaO', 'BocaM'): v = 0
        w[n] = v
    w['Cabeza'] = 1.25 if not baja else 1.1; return w
N_ENTERA, N_MEDIA, N_BAJA, N_FX = 36000, 10500, 4200, 19000
FX_PESO = {'FxEspejo': 1.3, 'FxCactus': 1.1, 'FxTolva': 1.1, 'FxLlama': .9, 'FxBoom': 1.1, 'FxReloj': 1.2, 'FxRayoG': 1.2, 'FxNum': 1.3, 'FxLazo': 1.1, 'FxSoga': .8, 'FxRueda': 1.1, 'FxMoneda': 1.1, 'FxDina': 1.2, 'FxBala': .9, 'FxPolvo': .7, 'FxHumo': .7, 'FxOnda': .75, 'FxTrozo': .8, 'FxPunto': .8, 'FxImpacto': .9, 'FxFogon': 1.0}
LAS_PONE_EL_JUEGO = ('FxMarca', 'FxLinea')


# ------------------------------------------------------------------------------ lo que solo usa el juego: sus golpes de todos los días
@clip('Disparo', 1.0, 'Guardia', a=.05, b=.22)
def Disparo(t):
    """Un tiro desde la cadera, sin mirar mucho."""
    h = .42; P = (0, .66, 1.52); k = patada(t, h); ap = mira_a((.300, .820, .520), P, k, codo=(1.1, -.7, -.5)); e = pulso(t, .10, .26, .60, .82)
    return g_(cad=(0, -.06 - .02*e, -.03*k), pecho=(7 + 3*e - 7*k, 6 + 5*e, 0), cab=(-3 - 3*k, -6 - 3*e, 0), sombrero=(-1 - 5*k, 0, 0), parp=(.36 + .12*e, .34), manos=dict(D=mv(t, MG['D'], (.03, .26, ap), (.68, .94, MG['D'])), I=MG['I']), martillo=ama(t, h, .12), tambor=60*sube(t, h - .10, h), balas=6 if t < h or t > .90 else 5, bigote=(-4 + 8*k, -6 + 12*k), rulo=can(t, 1.0, 'alerta'),
              fx=dispara(t, h, 0, P, tam=.85))
@clip('Culata', 1.0, 'Guardia', a=.05, b=.22)
def Culata(t):
    """Da vuelta la pistola y te da con el mango."""
    h = .40; w = K(t, (.02, 0), (.24, -1), (h, .55, 'a'), (h + .10, 1, 'd'), (.84, 0)); u, v = max(0, w), max(0, -w); ex = K(t, (h - .14, 0), (h, 1, 'a'), (h + .14, 1), (h + .46, 0))
    hD = garra((.460 - .36*u, .930 + .18*v - .04*u, .380 + .30*u), (-.55*u + .25*v, .65*v + .10, 1), (-.5 + .3*w, 1, 0), codo=(1.2, -.1, -.4))
    return g_(cad=(0, -.06 - .02*ex, .24*ex - .05*v), cadg=(2 + 5*ex, 0, 0), pecho=(9 + 10*ex, 24*v - 26*u, 0), cab=(-6 - 6*ex, -16*v + 18*u, 0), boca=('A', .8) if h - .06 < t < h + .16 else ('M', 1), ceno=(14, 14), manos=dict(D=mv(t, MG['D'], (.02, .20, hD), (.60, .90, MG['D'])), I=MG['I']), bigote=(6*u, 10*u), rulo=can(t, 1.0, 'alerta'),
              cola=rc(t, (0, C_G), (.24, rabo((.10, 1.88, -.34), (0, -.2, 1))), (h, rabo((.14, 1.84, -.10), (0, -.4, 1)), 'a'), (.94, C_G)), fx=junta(estrella(t, h, (.02, .84, 1.36), 0, 1.0, .20), chispas(t, h, (.02, .82, 1.36), 4, 0, 1.5, .35, .7)))
@clip('Tenazazo', 1.0, 'Guardia', a=.05, b=.22)
def Tenazazo(t):
    """La pinza grande: clac."""
    h = .40; ex = K(t, (h - .12, 0), (h, 1, 'a'), (h + .12, 1), (h + .44, 0)); ca = pulso(t, .02, .22, h - .12, h)
    at = garra((-.600, .980, .140), (-.30, .45, .80), (0, .8, -.6), codo=(1.3, -.1, -.7)); pe = garra((-.060, .800, .840), (.14, -.06, 1), (0, 1, 0), codo=(1.1, .0, -.5))
    return g_(cad=(0, -.06 - .02*ex, .24*ex - .05*ca), cadg=(2 + 4*ex, 0, 0), pecho=(9 + 9*ex - 4*ca, 6 - 26*ca + 26*ex, 0), cab=(-6 - 6*ex, 18*ca - 19*ex, 0), boca=('A', .7) if h - .06 < t < h + .16 else ('M', 1), ceno=(14, 14), manos=dict(D=MG['D'], I=mv(t, MG['I'], (.02, .22, at), (h - .11, h, pe), (h + .12, h + .46, MG['I']))), pinza=(.02, K(t, (.02, .5), (.22, 1.0), (h - .02, 1.0), (h, .0, 'a'), (h + .16, .0), (h + .40, .5))), rulo=can(t, 1.0, 'alerta'),
              cola=rc(t, (0, C_G), (.22, rabo((-.10, 1.88, -.34), (0, -.2, 1))), (h, rabo((-.06, 1.84, -.08), (0, -.4, 1)), 'a'), (.94, C_G)), fx=junta(estrella(t, h, (-.02, .82, 1.38), 0, 1.1, .20), chispas(t, h, (-.02, .80, 1.38), 5, 0, 1.6, .35, .7)))
@clip('Espolazo', 1.05, 'Guardia', a=.05, b=.24)
def Espolazo(t):
    """Se echa atrás y patea con las dos botas de adelante: ¡tin, tin!"""
    h = .42; em = K(t, (.04, 0), (.26, .9), (h, .75, 'a'), (h + .12, .45), (.88, 0)); pat = K(t, (.08, 0), (.28, -.4), (h, 1, 'a'), (h + .10, .95), (.82, 0)); P = dict(PG)
    for l in 'DI':
        n = l + '0'; b = PG[n]; q = max(0.0, em); y = .10*q + .50*max(0, pat)*(1 if l == 'D' else .86) + .28*em
        if q > .02: P[n] = paso(b['x']*(1 - .45*q), b['z'] + .34*max(0, pat) - .10*max(0, -pat), b['giro']*(1 - .8*q), y, -52*max(0, pat) + 24*max(0, -pat))
    ex = max(0, pat)
    return g_(pies=P, cad=(0, -.06 + .09*em, .14*ex - .05*em), cadg=(2 - 18*em, 0, 0), pecho=(9 - 7*em, 0, 0), cab=(-6 + 12*em, 0, 0), boca=('A', .8) if h - .06 < t < h + .18 else ('M', 1), ceno=(14, 14), pinza=(.02, .3), bigote=(8*ex, 12*ex), rulo=can(t, 1.05, 'fiesta'),
              cola=rc(t, (0, C_G), (.26, rabo((0, 1.92, -.62), (0, .1, 1))), (h, rabo((0, 1.82, -.22), (0, -.4, 1)), 'a'), (.98, C_G)), fx=junta(estrella(t, h, (0, .60, 1.36), 0, 1.2, .22), chispas(t, h, (0, .60, 1.36), 6, 0, 1.8, .4, .8)))
from pistolero_clips import Duerme
@clip('Siesta', 5.6, 'Idle', a=.55, b=.60)
def Siesta(t): return Duerme(t % 4.0)

NO_VAN = ('Acecha_loop', 'Retrocede_loop', 'Derrotado_loop', 'Duerme_loop')          # la caída se borra; para acercarse, corre
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Mareado_loop='Aturdido_loop')          # como los busca criatura_comun.gd

# Dos van a otro ritmo que en el video. (segundo del juego, segundo de la animación.) El lazo suelta al segundo justo de haberlo pescado, y su despedida,
# que es larga, va más rápido donde no dice nada
RITMOS = dict(El_lazo=[(0, 0), (1.40, 1.40), (1.62, 1.80), (2.40, 2.80), (3.35, 3.80)], Muerte=[(0, 0), (1.33, 2.0), (2.18, 3.1), (2.76, 4.25), (3.44, 5.1), (3.84, 5.6), (4.94, 8.0), (5.72, 8.9), (6.40, 9.8)])
def en_video(n, t): r = RITMOS.get(n); return t if r is None else float(np.interp(t, *zip(*r)))
def en_juego(n, t): r = RITMOS.get(n); return t if r is None else (float(np.interp(t, [q[1] for q in r], [q[0] for q in r])) if t <= r[-1][1] else None)


def preparar(solo=None, procesos=4):
    """El modelo con los clips del juego ya horneados."""
    m = L.construir(con_clips=False); m.clips.clear(); fx = [n for n in m.orden if n.startswith('Fx') and not n.startswith(LAS_PONE_EL_JUEGO)]
    van = {n for n in CLIPS if n not in NO_VAN and (solo is None or n in solo)}; horno = os.environ.get('HORNO', ''); listo = pickle.load(open(horno, 'rb')) if horno and os.path.exists(horno) else {}
    A.animar(m, van - set(listo), procesos) if van - set(listo) else None
    if horno: listo.update({n: (T, fps, [f(i/fps) for i in range(int(round(T*fps)) + 1)]) for n, T, f, fps in m.clips}); pickle.dump(listo, open(horno, 'wb'), protocol=4); m.clips = [(n, listo[n][0], (lambda t, o=listo[n][2], T=listo[n][0]: o[min(len(o) - 1, int(round(t/T*(len(o) - 1))))]), listo[n][1]) for n in CLIPS if n in van]
    m.clips = [(NOMBRES.get(n, n), RITMOS[n][-1][0] if n in RITMOS else T, (lambda t, f=f, n=n: f(en_video(n, t))) if n in RITMOS else f, fps) for n, T, f, fps in m.clips]; return m, fx


if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); m, fx = preparar(set(a[1].split(',')) if len(a) > 1 else None); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True); sin = [n for n in m.orden if n.startswith(LAS_PONE_EL_JUEGO)]
    usan, vistas = [], set()          # qué clips muestran piezas de «PielEfectos» (los demás van en SIN_EFECTOS de escorpion_pistolero.gd), y cuáles
    for n, T, f, fps in m.clips:
        v = {q for k in range(int(T*fps) + 1) for q in fx if float(np.max(np.abs(np.asarray(f(k/fps).get(q, {}).get('s', 1.0), float)))) > .05}; vistas |= v
        if v: usan.append(n.replace('_loop', ''))
    vistas |= {n for n in fx if n.startswith('FxSoga')}          # la soga la tiende el juego, de la pinza al jugador: van todos los tramos
    print('con_efectos:', usan); print('no se usan:', sorted(set(fx) - vistas))
    if len(a) < 2: hay, quedan = m.sacar_escondidas(fuera=fx + sin, por_clip=5, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    peso = {n: next((w for k, w in FX_PESO.items() if n.startswith(k)), 1.0) for n in vistas}
    print(m.escribir_juego(ruta, fuera=sin + [n for n in fx if n not in vistas], sueltas=sorted(vistas), niveles=[('PielMedia', N_MEDIA, pesos(m, False)), ('PielBaja', N_BAJA, pesos(m, True), 80)], ralear=(.004, .0004, .004), efectos=(N_FX, peso, 60), entera=(N_ENTERA, {**pesos(m, False), **{n: 1.0 for n in m.orden if n[0] == 'L'}})))

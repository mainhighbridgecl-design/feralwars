"""Escorpiona sobreprotectora para el juego: escribe arte3d/monstruos/escorpion/modelo.glb (el modelo con esqueleto, sus animaciones y tres tamaños de malla).

    python3 herramientas/escorpiona_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

modelo.glb trae cuatro mallas con el mismo esqueleto: «Piel» (de cerca), «PielMedia» y «PielBaja» (cuando se ve chica en la pantalla) y
«PielEfectos» (charcos, puntadas, ovillo, estrellas, polvo...), que solo se dibuja en los clips que la usan. Se diseña en escorpiona.py y se anima en
escorpiona_clips.py y escorpiona_ataques.py; la mueve y le pone los ataques juego3d/combate/escorpiona_sobreprotectora.gd; sus sonidos salen de
escorpiona_sonido.py --juego. Las marcas rojas del piso no van en el modelo: las pone el juego. Lo que cae lejos (los charcos, las puntadas, el
aguijón gigante, Siete volando) también lo corre el juego, hueso por hueso, hasta donde está el jugador.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro
import escorpiona as L, escorpiona_ataques as A
from escorpiona_ataques import *

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/escorpion')
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): su cara, el pañuelo, la cola y los niños son lo que la hace ella
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Ojo', 1.7), ('Globo', 1.5), ('Pupila', 2.0), ('Parpado', 1.5), ('Bajo', 1.2), ('Ceja', 1.5))}
def pesos(m, baja):
    w = {}
    for n in m.orden:
        if n.startswith('Fx'): continue
        if n.startswith('C') and n[1:2].isdigit(): v = 1.05 if not baja else .72          # cada niño mide un palmo: los siete se tienen que contar de lejos
        elif n.startswith('Cola') or n == 'Aguijon': v = .95 if not baja else 1.1
        elif n.startswith('Pantu'): v = .85 if not baja else .80
        elif n.startswith('Luz'): v = .7 if not baja else 0
        elif n.startswith('Mov'): v = .8 if not baja else .5
        elif n.startswith(('Risa', 'Equis', 'Mareo')): v = 1.0 if not baja else 0
        else: v = 1.0
        if n in OJOS: v = OJOS[n]*(1.0 if not baja else .8)
        if baja and n.startswith('C') and n.endswith(('Risa', 'Boca', 'Cierra', 'Chup', 'Buf')): v = 0
        w[n] = v
    w['Cabeza'] = 1.25 if not baja else 1.1; return w
N_ENTERA, N_MEDIA, N_BAJA, N_FX = 36000, 10500, 4200, 17000
FX_PESO = {'FxAguijonG': 1.2, 'FxOvillo': 1.0, 'FxChancla': 1.3, 'FxMovilG': 1.1, 'FxLunaG': 1.1, 'FxNum': 1.3, 'FxAguja': 1.0, 'FxCruz': 1.0, 'FxDomo': 1.2, 'FxManta': .9, 'FxChaleco': .9, 'FxPolvo': .7, 'FxVapor': .6, 'FxOnda': .75, 'FxTrozo': .8, 'FxHuella': .8, 'FxSurco': .7, 'FxMonton': .9, 'FxCharco': .9, 'FxGota': .8}
LAS_PONE_EL_JUEGO = ('FxMarca', 'FxLinea')


# ------------------------------------------------------------------------------ lo que solo usa el juego: sus golpes de todos los días
atr_ = lambda s: garra((s*.60, .98, .14), (s*.30, .45, .80), (0, .8, -.6), 'cuerpo', codo=(1.3, -.1, -.7)); pega_ = lambda s: garra((s*.05, .86, 1.10), (-s*.16, -.10, 1), (s*.2, 1, 0), 'cuerpo', codo=(1.1, -.3, -.3))
def _pinza(t, l, h=.40):
    s = 1 if l == 'D' else -1; ex = K(t, (h - .12, 0), (h, 1, 'a'), (h + .12, 1), (h + .42, 0)); ca = pulso(t, .02, .22, h - .12, h)
    return g_(cad=(0, -.055 - .03*ex, .16*ex - .05*ca), cadg=(2 + 4*ex, 0, 0), pecho=(9 + 9*ex - 4*ca, s*(24*ca - 26*ex), 0), cab=(-9 - 7*ex, -s*(18*ca - 19*ex), 0), manos={l: mv(t, MG[l], (.02, .22, atr_(s)), (h - .11, h, pega_(s)), (h + .12, h + .46, MG[l])), 'I' if l == 'D' else 'D': MG['I' if l == 'D' else 'D']},
              pinza=(lambda q: (q, .7) if l == 'D' else (.8, q))(K(t, (.02, .8), (.22, 1.0), (h - .02, 1.0), (h, .0, 'a'), (h + .14, .0), (h + .34, .8))), boca=('A', .7) if h - .06 < t < h + .16 else ('M', 1), brinca=1.1, crias=ng(t, 1.0),
              cola=rc(t, (0, C_G), (.22, rabo((-s*.16, 1.74, -.20), (s*.1, -.2, 1))), (h, rabo((-s*.10, 1.70, -.06), (s*.1, -.4, 1)), 'a'), (.94, C_G)), fx=junta(estrella(t, h, (s*.04, .88, 1.36), 0, 1.0, .20), chispas(t, h, (s*.04, .86, 1.36), 4, 0, 1.5, .35, .7)))
@clip('Pinza', 1.0, 'Guardia', a=.05, b=.22)
def Pinza(t): return _pinza(t, 'D')
@clip('Zurda', 1.0, 'Guardia', a=.05, b=.22)
def Zurda(t): return _pinza(t, 'I')
@clip('Picada', 1.1, 'Guardia', a=.05, b=.24)
def Picada(t):
    """El aguijón por encima de la cabeza; Siete se agacha."""
    h = .42; P = (0, .72, 1.27); d = uni(V(0, -.62, .78)); g = V(*P) - d*.285; tip = rabo(tuple(g), tuple(d), (0, 1, .25), 'mundo', q=.9); carga = rabo((.08, 1.74, -.42), (0, .30, 1), (0, .10, -1), 'cuerpo', q=1.1); ag = pulso(t, h - .12, h - .02, h + .10, h + .26); ni = ng(t, 1.1)
    ni[6] = {**ni[6], 'aplasta': 1 - .42*ag, 'ojos': 'cierra' if ag > .3 else 'abre', 'cab': (30*ag, 0, 0), 'pin': ((-20*ag, 80*ag + 30), (-20*ag, 80*ag + 30))}
    return g_(cad=(0, -.055 - .05*ag, .10*ag), cadg=(2 + 8*ag, 0, 0), lomo=(-4*ag, 0, 0), pecho=(9 + 34*ag, 0, 0), cab=(-9 - 28*ag, 0, 0), manos=manos_(t, MG, (.04, .28, par((.46, .84, .52), (.12, .30, .92), (.3, .9, -.2), codo=(1.2, -.3, -.5))), (.62, .92, MG)), pinza=(.5, .5), cola=rc(t, (0, C_G), (.26, carga), (h - .10, carga), (h, tip, 'a'), (h + .08, tip), (h + .30, rabo((.12, 1.72, -.24), (0, -.2, 1)), 'd'), (1.0, C_G)), colaf=.97 if .10 < t < h + .2 else .5, boca=('A', .6) if ag > .4 else ('M', 1), crias=ni,
              fx=junta(estrella(t, h, P, 0, 1.0, .20), gotas(t, h, P, 4, 0, tam=.45)))
@clip('Tenaza', 1.1, 'Guardia', a=.05, b=.24)
def Tenaza(t):
    """Las dos pinzas a la vez: clac."""
    h = .42; ex = K(t, (h - .12, 0), (h, 1, 'a'), (h + .14, 1), (h + .44, 0)); ca = pulso(t, .02, .24, h - .12, h); ab = lambda s: garra((s*.80, 1.04, .30), (s*.42, .34, .80), (0, .8, -.5), 'cuerpo', codo=(1.2, -.1, -.7)); ci = lambda s: garra((s*.12, .86, 1.06), (-s*.45, -.05, .9), (0, 1, 0), 'cuerpo', codo=(1.4, -.1, -.3)); q = K(t, (.02, .8), (.24, 1.0), (h - .02, 1.0), (h, .0, 'a'), (h + .16, .0), (h + .36, .8))
    return g_(cad=(0, -.055 + .03*ca - .05*ex, .15*ex - .04*ca), cadg=(2 - 4*ca + 6*ex, 0, 0), pecho=(9 - 14*ca + 12*ex, 0, 0), cab=(-9 + 10*ca - 9*ex, 0, 0), manos={l: mv(t, MG[l], (.02, .24, ab(s)), (h - .11, h, ci(s)), (h + .14, h + .50, MG[l])) for l, s in (('D', 1), ('I', -1))}, pinza=(q, q), boca=('A', .9) if h - .08 < t < h + .2 else ('M', 1), brinca=1.2, crias=ng(t, 1.1),
              cola=rc(t, (0, C_G), (.24, rabo((0, 1.80, -.36), (0, .1, 1))), (h, rabo((0, 1.68, -.02), (0, -.5, 1)), 'a'), (1.0, C_G)), fx=junta(estrella(t, h, (0, .88, 1.36), 0, 1.3, .22), chispas(t, h, (0, .86, 1.36), 6, 0, 1.8, .4, .8)))
from escorpiona_clips import Duerme
@clip('Siesta', 5.6, 'Idle', a=.55, b=.60)
def Siesta(t): return Duerme(t % 4.0)

NO_VAN = ('Acecha_loop', 'Retrocede_loop', 'Derrotado_loop', 'Duerme_loop')          # la caída se borra; para acercarse, corre
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Mareado_loop='Aturdido_loop')          # como los busca criatura_comun.gd


def preparar(solo=None, procesos=4):
    """El modelo con los clips del juego ya horneados."""
    m = L.construir(con_clips=False); m.clips.clear(); fx = [n for n in m.orden if n.startswith('Fx') and not n.startswith(LAS_PONE_EL_JUEGO)]
    A.animar(m, {n for n in CLIPS if n not in NO_VAN and (solo is None or n in solo)}, procesos)
    m.clips = [(NOMBRES.get(n, n), T, f, fps) for n, T, f, fps in m.clips]; return m, fx


if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); m, fx = preparar(set(a[1].split(',')) if len(a) > 1 else None); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True); sin = [n for n in m.orden if n.startswith(LAS_PONE_EL_JUEGO)]
    usan, vistas = [], set()          # qué clips muestran piezas de «PielEfectos» (los demás van en SIN_EFECTOS de escorpiona_sobreprotectora.gd), y cuáles
    for n, T, f, fps in m.clips:
        v = {q for k in range(int(T*fps) + 1) for q in fx if float(np.max(np.abs(np.asarray(f(k/fps).get(q, {}).get('s', 1.0), float)))) > .05}; vistas |= v
        if v: usan.append(n.replace('_loop', ''))
    print('con_efectos:', usan); print('no se usan:', sorted(set(fx) - vistas))
    if len(a) < 2: hay, quedan = m.sacar_escondidas(fuera=fx + sin, por_clip=5, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    peso = {n: next((w for k, w in FX_PESO.items() if n.startswith(k)), 1.0) for n in vistas}
    print(m.escribir_juego(ruta, fuera=sin + [n for n in fx if n not in vistas], sueltas=sorted(vistas), niveles=[('PielMedia', N_MEDIA, pesos(m, False)), ('PielBaja', N_BAJA, pesos(m, True), 80)], ralear=(.004, .0004, .004), efectos=(N_FX, peso, 60), entera=(N_ENTERA, {**pesos(m, False), **{n: 1.0 for n in m.orden if n[0] == 'L'}})))

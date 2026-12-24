"""Oso forzudo para el juego: escribe arte3d/monstruos/oso_nieves/modelo.glb (el modelo con esqueleto, sus animaciones y tres tamaños de malla).

    python3 herramientas/oso_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

modelo.glb trae cuatro mallas con el mismo esqueleto: «Piel» (de cerca), «PielMedia» y «PielBaja» (cuando se ve chico en la pantalla) y
«PielEfectos» (púas, bolas de nieve, manos, polvo...), que solo se dibuja en los clips que la usan. Se diseña en oso.py y se anima en oso_clips.py
y oso_ataques.py; lo mueve y le pone los ataques juego3d/combate/oso_forzudo.gd; sus sonidos salen de oso_sonido.py --juego.
Los efectos cuelgan del hueso «Suelo»: el juego lo corre para que la roca, la sal, las manos y la zarpa caigan donde está el jugador.
Las marcas rojas del piso no van en el modelo: las pone el juego.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import oso as L, oso_ataques as A, oso_clips as C
from prismas import *
from oso_ataques import *
from oso_clips import *
from oso_clips import _mz

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/oso_nieves')
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): la cara, Gramo y la montaña son lo que lo hace él
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Ojo', 1.7), ('Globo', 1.5), ('Pupila', 2.2), ('Parpado', 1.5), ('Bajo', 1.2), ('Ceja', 1.5))}
CHICO = {n: 1.5 for n in ('Gramo', 'GCab', 'GPieD', 'GPieI', 'GBrazoD', 'GBrazoI', 'GVincha', 'GPaleta', 'GAbre')}
CARA = ('Risa', 'Equis', 'Mareo')
MEDIA = {**OJOS, **CHICO, 'Cabeza': 1.25, 'Soga': .55, 'Tirantes': .55, 'Delantal': .8, 'Pintura': 1.3, 'PinturaLuz': .8, 'Montana': .8, 'Pino': .6, 'Nube': .6}
BAJA = {**{n: v*.8 for n, v in OJOS.items()}, **{n: 1.1 for n in CHICO}, 'Cabeza': 1.1, 'Soga': .45, 'Tirantes': .35, 'Delantal': .6, 'Pintura': 1.1, 'Montana': .7, 'Pino': .5, 'Nube': .5, **{n + l: 0 for n in CARA for l in 'DI'}, 'Lengua': 0, 'PinturaLuz': 0, 'GCierra': 0, 'GRisa': 0, 'GPiedra': 0, 'PuntasD': 0, 'PuntasI': 0}
N_MEDIA, N_BAJA = 9500, 3600
FX_PESO = {'FxVentisca': .45, 'FxBrazo': .9, 'FxPua': .8, 'FxPolvo': .7, 'FxVapor': .6, 'FxOnda': .7, 'FxPalma': .8, 'FxCopo': .8, 'FxRoca': 1.2, 'FxZarpa': 1.2, 'FxManoN': 1.0}
N_FX = 17000


# ------------------------------------------------------------------------------ lo que solo usa el juego: su golpe de siempre y una entrada más corta
T_PAL1, H_PAL1 = .95, .40
def p_palmada(t, l='D'):
    """Un empujón con una mano, la otra guarda: el golpe de todos los días."""
    h = H_PAL1; s = sg[l]; o = 'I' if l == 'D' else 'D'; ca = pulso(t, .02, .20, h - .13, h); ex = K(t, (h - .13, 0), (h, 1, 'a'), (h + .10, 1), (h + .36, 0)); pe_ = 9 - 4*ca + 8*ex
    return g_(raiz=(0, -.075 - .03*ca - .02*ex, .010 - .03*ca + .09*ex), cadg=(9, -s*(8*ex - 5*ca), 0), pecho=(pe_, -s*(24*ex - 16*ca), 0), cab=(cara(9, pe_), 8 + s*(20*ex - 12*ca), 0), hombros=((0, 0, .10*ex if l == 'D' else 0), (0, 0, .10*ex if l == 'I' else 0)),
              manos={l: _mz(_mz([(1.0, FRENTE[l])], EMP(l, .32, .94, .32), ca*(1 - ex)), EMP(l, .06, 1.10, .80), ex), o: FRENTE[o]}, puno=(.06, .06), boca=14*ex, ceno=(18, 18), gramo=dict(brazos=((10, 118 + 40*ex), (40, 10 + 60*ex)), giro=(10*ex, 0, 0), boca=1.0*(ex > .5)),
              fx=junta(palmas(t, h, (s*.05, .86, 1.00), .95, 0), estrella(t, h + .02, V(s*.05, .90, 1.25), 0, .9, .18)))
def p_zurda(t): return p_palmada(t, 'I')
T_EMP, H_EMP = 1.05, .46
def p_empujon(t):
    """Con las dos manos y todo el cuerpo."""
    h = H_EMP; ca = pulso(t, .02, .24, h - .12, h); fi = K(t, (h - .12, 0), (h, 1, 'a'), (h + .12, 1), (h + .42, 0)); pe_ = 9 - 14*ca + 12*fi; M = lambda l: _mz(_mz([(1.0, FRENTE[l])], EMP(l, .30, .92, .34), ca*(1 - fi)), EMP(l, .15, 1.16, .78), fi)
    return g_(raiz=(0, -.075 - .05*ca - .02*fi, .010 - .05*ca + .11*fi), pecho=(pe_, 0, 0), cab=(cara(9, pe_), 8*(1 - max(ca, fi)), 0), manos=dict(D=M('D'), I=M('I')), puno=(.06, .06), boca=22*fi, ceno=(18, 18), gramo=dict(brazos=((10, 118 + 40*fi), (40, 130*fi)), boca=1.0*(fi > .5)),
              fx=junta(palmas(t, h, (0, .90, 1.02), 1.5, 0, .28, .55), estrella(t, h + .02, V(0, .90, 1.30), 0, 1.3, .22), puff(t, h, (0, .02, .45), 0, 6, .7, .4)))
T_BAR, H_BAR = 1.05, .43
def p_barrigazo(t):
    """Saca panza y te rebota."""
    h = H_BAR; ca = pulso(t, .02, .22, h - .12, h); fi = K(t, (h - .12, 0), (h, 1, 'a'), (h + .10, .9), (h + .42, 0)); A_ = lambda l: palma_en(sg[l], (sg[l]*.62, .96, .02), (sg[l]*.6, .6, 0), (0, 0, 1), codo=(1, 0, -.6))
    return g_(raiz=(0, -.075 - .04*ca + .02*fi, .010 - .08*ca + .22*fi), cadg=(9 + 8*ca - 17*fi, 0, 0), pecho=(9 + 8*ca - 24*fi, 0, 0), cab=(cara(9 + 8*ca - 17*fi, 9 + 8*ca - 24*fi) - 4*fi, 8, 0), panza=-.10*ca + .13*fi, manos={l: _mz([(1.0, FRENTE[l])], A_(l), max(ca, fi)) for l in 'DI'}, puno=(.10, .10), pies=dict(D=pie(x=.110, z=.060 + .10*fi, giro_=26), I=pie(x=-.110, z=-.050, giro_=-30, talon=18*fi)),
              boca=16*fi, ceno=(16, 16), gramo=dict(brazos=((60*fi + 10, 118), (40 + 60*fi, 10)), giro=(-12*fi, 0, 0), boca=1.0*(fi > .5)), fx=junta(estrella(t, h, V(0, .72, .88), 0, 1.3, .22), onda(t, h, (0, 0, .5), .7, .35, .6), puff(t, h, (0, .02, .45), 0, 5, .7, .4)))
# «Te vio» en el juego: se saltea el cuello y la segunda mirada, que en plena pelea serían cinco segundos parado
VIO = ((0, 0), (.30, .50), (.42, 1.18), (1.30, 2.06), (1.70, 2.66), (1.86, 4.10), (2.40, 4.62), (2.70, 5.0)); T_VIO_J = 2.70
def p_te_vio_j(t): return p_te_vio(float(np.interp(t, [q[0] for q in VIO], [q[1] for q in VIO])))
T_MUERTE = 8.75          # hasta que Gramo levanta al oso entero; el paseo con él a cuestas queda para el video
T_SIESTA = 5.2
def p_siesta(t): return p_duerme(t % T_DOR)

NO_VAN = ('Acecha_loop', 'Retrocede_loop', 'Derrotado_loop', 'Duerme_loop', 'Te_vio')          # el caído se borra; para acercarse, corre
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Mareado_loop='Aturdido_loop')          # como los busca criatura_comun.gd
def clips():
    g = lambda n, T, f, e=.05, s=.22: (n, T, desde(f, p_guardia, e, s, T))
    return [(NOMBRES.get(n, n), T_MUERTE if n == 'Muerte' else T, f) for n, T, f in A.TODOS if n not in NO_VAN] + [g('Palmada', T_PAL1, p_palmada), g('Zurda', T_PAL1, p_zurda), g('Empujon', T_EMP, p_empujon), g('Barrigazo', T_BAR, p_barrigazo),
            ('Te_vio', T_VIO_J, desde(p_te_vio_j, p_idle, .06, .22, T_VIO_J, p_guardia)), ('Siesta', T_SIESTA, desde(p_siesta, p_idle, .55, .55, T_SIESTA))]


def preparar(solo=None):
    """El modelo con el hueso «Suelo» y los clips del juego ya horneados."""
    A.PARA_JUEGO = True; m = L.construir(con_clips=False); m.clips.clear(); fx = [n for n in m.orden if n.startswith('Fx')]
    C.animar(m, solo, clips()); m.pieza('Suelo', (0, 0, 0), L.RAIZ_P)
    m.orden.remove('Suelo'); m.orden.insert(m.orden.index(L.RAIZ_P) + 1, 'Suelo')          # la madre va antes que sus hijas
    for n in fx:
        if not n.startswith(('FxCanasto', 'FxTaza')): m.piezas[n]['padre'] = 'Suelo'          # lo que lleva en la mano se queda en su mano
    return m, fx


if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); m, fx = preparar(set(a[1].split(',')) if len(a) > 1 else None); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    usan, vistas = [], set()          # qué clips muestran piezas de «PielEfectos» (la lista con_efectos de oso_forzudo.gd), y cuáles
    for n, T, f, fps in m.clips:
        v = {q for k in range(int(T*fps) + 1) for q in fx if float(np.max(np.abs(np.asarray(f(k/fps).get(q, {}).get('s', 1.0), float)))) > .05}; vistas |= v
        if v: usan.append(n.replace('_loop', ''))
    print('con_efectos:', usan); print('no se usan:', sorted(set(fx) - vistas))
    if len(a) < 2: hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=5, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    peso = {n: next((w for k, w in FX_PESO.items() if n.startswith(k)), 1.0) for n in vistas}
    print(m.escribir_juego(ruta, fuera=[n for n in fx if n not in vistas], sin_malla=['Suelo'], sueltas=sorted(vistas), niveles=[('PielMedia', N_MEDIA, MEDIA), ('PielBaja', N_BAJA, BAJA, 80)], ralear=(.004, .0004, .004), efectos=(N_FX, peso, 60)))

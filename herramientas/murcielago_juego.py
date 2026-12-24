"""Murciélago dramático para el juego: escribe arte3d/monstruos/murcielago/modelo.glb (el modelo con esqueleto, sus animaciones y tres tamaños de malla).

    python3 herramientas/murcielago_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

modelo.glb trae cuatro mallas con el mismo esqueleto: «Piel» (de cerca), «PielMedia» y «PielBaja» (cuando se ve chico en la pantalla) y
«PielEfectos» (murciélagos, ataúd, órgano, lámpara, ola...), que solo se dibuja en los clips que la usan. Se diseña en murcielago.py y se anima en
murcielago_clips.py y murcielago_ataques.py; lo mueve y le pone los ataques juego3d/combate/murcielago_dramatico.gd; sus sonidos salen de
murcielago_sonido.py --juego, con la misma tabla RITMO que está acá.
Los efectos cuelgan del hueso «Suelo»: el juego lo corre para que la lámpara, la ola, la sombra y los murciélagos caigan donde está el jugador.
Las marcas rojas del piso y la luz de la luna no van en el modelo: las pone el juego.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
try: import meshoptimizer
except ImportError: import murcielago_simplifica; sys.modules['meshoptimizer'] = murcielago_simplifica
import murcielago as L, murcielago_ataques as A, murcielago_clips as C
from prismas import *
from murcielago_ataques import *
from murcielago_clips import *

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/murcielago')
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): la cara, las orejas, la capa y la araña son lo que lo hace él
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Ojo', 1.7), ('Globo', 1.5), ('Pupila', 2.2), ('Parpado', 1.5), ('Bajo', 1.1), ('Ceja', 1.6))}
ARANA = {'Arana': 1.4, 'AranaCab': 1.3, 'Violin': 1.0, 'Arco': 1.0, 'Hilo': 1.2, 'Ataja': 1.0, **{f'Pata{l}{i}': 1.3 for l in 'DI' for i in range(4)}}
NUM = [f'Num{n}' for n in (0, 2, 3, 5, 6, 8, 9, 10)]
ALA_ = {f'{n}{l}': 1.0 for l in 'DI' for n in ('Membrana', 'Forro', 'Varilla5', 'Varilla6', 'Varilla7')}
MEDIA = {**OJOS, **ARANA, 'Cabeza': 1.3, 'OrejaD': 1.1, 'OrejaI': 1.1, 'Espada': 1.0, 'Copa': .9, 'Chorrera': .8, 'Reloj': .6, 'Cartel': 1.2, **{n: 1.0 for n in NUM}}
BAJA = {**{n: v*.8 for n, v in OJOS.items()}, **{n: v*.8 for n, v in ARANA.items()}, 'Cabeza': 1.1, 'OrejaD': 1.0, 'OrejaI': 1.0, 'Espada': .9, 'Copa': .7, 'Chorrera': .6, 'Reloj': 0, 'Cartel': 1.0, **{n: .8 for n in NUM}, **{n + l: 0 for n in ('Risa', 'Equis', 'Mareo') for l in 'DI'}, 'Lengua': 0, 'Vaina': 0, 'Violin': 0, 'Arco': 0}
N_MEDIA, N_BAJA = 9500, 3800
FX_PESO = {'FxMurci': .9, 'FxConsola': 1.0, 'FxTubos': 1.0, 'FxLampara': 1.1, 'FxDoble': 1.0, 'FxPolvo': .7, 'FxHumo': .6, 'FxOnda': .7, 'FxPenta': .7, 'FxLuna': .8, 'FxGota': .8, 'FxLagrima': .8, 'FxAtaud': 1.1, 'FxPeluche': 1.0}
N_FX = 17000


# ------------------------------------------------------------------------------ lo que solo usa el juego: su golpe de siempre y una burla
def tajo_a(psi, R, x=.13): return mu(tuple(V(*R) + V(x, .30 + .40*psi, .36 - .06*psi)), hoja(8, -34 + 92*psi, 0))
T_TAJ, H_TAJ = .95, .40
def p_tajo(t):
    """Un tajo de abajo hacia arriba, con la muñeca. El golpe de todos los días."""
    h = H_TAJ; ca = pulso(t, .02, .18, h - .12, h); go = K(t, (h - .12, 0), (h, 1, 'a'), (h + .12, 1.35, 'd'), (h + .30, 1.35)); w = pulso(t, h - .12, h, h + .20, T_TAJ - .10); R = V(0, -.028 - .03*ca, -.03*ca + .13*w)
    return g_(raiz=tuple(R), girar=(4*w - 4*ca, -24 + 10*w - 10*ca, 0), cab=(-4*w, 14 - 8*w + 8*ca, 0), espada=mv(t, ESP_G, (.02, .20, tajo_a(-.05, R)), (h - .12, h - .06, tajo_a(go, R)), (h + .28, T_TAJ - .12, ESP_G)), manos=dict(D=T_ESP, I=mano((-.262 - .05*w, .640 + .05*w, -.050 - .06*w), codo=(1, -.1, -1))), pies=dict(D=pie(x=-.006, y=.04*campana(t, h - .07, .08), z=.105 + .15*w, giro_=6), I=pie(x=-.020, z=-.105, talon=20*w, giro_=-56)),
              boca=4 + 16*w, ceno=(15, 15), cuello=.35 + .3*w, alas=dict(D=ala(cierra=.10), I=ala(cierra=.08, vuelo=1 + .25*w)), viento=(.1, 0, -.3 - w), arana=dict(mira=(10, 0), brazos=((34 + 40*w, 14),)*2, patas=t), fx=junta(tajov(t, h - .07, h + .24, (.10, .46, .20), .82, 6, 8, 0), estrella(t, h, V(.04, .60, 1.05), 0, .85, .20)))
T_REV, H_REV = .95, .40
def p_reves(t):
    """De revés, de un lado al otro, con todo el cuerpo."""
    h = H_REV; ca = pulso(t, .02, .20, h - .12, h); go = K(t, (h - .12, 0), (h + .06, 1, 'a'), (h + .16, 1.15, 'd'), (h + .32, 1.15)); w = pulso(t, h - .12, h, h + .22, T_REV - .10); R = V(0, -.04 - .02*w, .10*w - .03*ca)
    E = esp(R, (-.18 + .40*go, .56 + .04*go, .28 - .06*abs(go - .5)), -78 + 140*go, 8, 40)
    return g_(raiz=tuple(R), girar=(3*w, -24 - 22*ca*(1 - go) + 34*lim(go), 0), pecho=(2, -12*ca + 14*lim(go), 0), cab=(-3, 14 + 22*ca*(1 - go) - 34*lim(go) + 4, 3*w), espada=mv(t, ESP_G, (.02, .22, E), (h + .30, T_REV - .10, ESP_G)), manos=dict(D=T_ESP, I=mano((-.262 - .07*w, .600, -.050 - .10*w), codo=(1, -.1, -1))), pies=dict(D=pie(x=-.006, y=.04*campana(t, h - .06, .08), z=.105 + .12*w, giro_=6 + 10*w), I=pie(x=-.020, z=-.105, talon=22*w, giro_=-52)),
              boca=4 + 18*w, ceno=(15, 15), cuello=.4 + .3*w, alas=dict(D=ala(cierra=.10, vuelo=1 + .3*w), I=ala(cierra=.08, vuelo=1 + .3*w)), viento=(.1 - .8*w, 0, -.3), arana=dict(mira=(10, 0), brazos=((34 + 40*w, 14),)*2, patas=t), fx=junta(tajo(t, h - .08, h + .22, -8, .80, .56, .10, True, 8, 1), estrella(t, h, V(.02, .60, 1.02), 1, .85, .20)))
T_PUN, H_PUN = .95, .40
def p_puntazo(t):
    """Un paso y la punta: la primera de las estocadas, sola."""
    h = H_PUN; ca = pulso(t, .02, .20, h - .10, h); w = K(t, (h - .11, 0), (h, 1, 'a'), (h + .14, 1), (T_PUN - .18, 0)); z = -.05*ca + .24*w; R = V(0, -.028 - .03*w, z); E = esp(R, (.16 - .065*w, .54, .20 - .06*ca + .21*w), 6 - 10*w, 4, 0)
    return g_(raiz=tuple(R), girar=(3*w, -24 - 14*w, 0), cab=(-4, 14 + 14*w, 0), espada=mv(t, ESP_G, (.02, .20, E), (h + .22, T_PUN - .08, ESP_G)), manos=dict(D=T_ESP, I=mano((-.262 - .05*w, .640 + .05*w, -.050 - .08*w), codo=(1, -.1, -1))), pies=dict(D=pie(x=-.006, y=.05*campana(t, h - .06, .08), z=.105 + 1.15*z, talon=-12*campana(t, h - .06, .08), giro_=6), I=pie(x=-.020, z=-.105, talon=18*w, giro_=-58)),
              boca=4 + 18*w, ceno=(15, 15), cuello=.35 + .3*w, orejas=((12*w, 0),)*2, alas=dict(D=ala(cierra=.10), I=ala(cierra=.06, vuelo=1 + .3*w)), viento=(.1, 0, -.3 - 1.4*w), arana=dict(mira=(10, 0), brazos=((40 + 40*w, 14),)*2, patas=t),
              fx=junta({'FxEstoque0': dict(p=V(.09, .54, .74), g=hoja(-4, 3) @ rx(rad(-90)), s=.95*lim((t - h + .035)*30)*lim((h + .20 - t)*9))} if h - .03 < t < h + .20 else {}, estrella(t, h, V(.05, .56, 1.12), 2, .85, .20)))
T_CPZ, H_CPZ = 1.0, .43
def p_capazo(t):
    """Con la izquierda te da con la capa, por el lado rojo."""
    h = H_CPZ; ca = pulso(t, .02, .24, h - .12, h); w = K(t, (h - .13, 0), (h, 1, 'a'), (h + .16, 1), (T_CPZ - .16, 0)); ab = pulso(t, .06, .26, h + .20, T_CPZ - .12); R = V(0, -.028 - .02*ca, -.03*ca + .12*w)
    return g_(raiz=tuple(R), girar=(-3*ca + 8*w, -24 - 20*ca + 46*w, 0), pecho=(4*w, -8*ca + 12*w, 0), cab=(-3 - 4*w, 14 + 18*ca - 44*w, 0), manos=dict(D=T_ESP, I=mv(t, I_ALTA, (.04, .24, mano((-.40, .70, -.06), codo=(1, .1, -.8))), (h - .13, h, mano((.02, .62, .42), codo=(1.2, .3, .0))), (h + .16, T_CPZ - .16, I_ALTA))), pies=dict(D=pie(x=-.006, z=.105, giro_=8), I=pie(x=-.020, y=.05*campana(t, h - .06, .09), z=-.105 + .20*w, talon=-8*w, giro_=-40 + 24*w)),
              alas=dict(D=ala(cierra=.12), I=ala(cierra=.0, abre=.75*ab, grande=1.0 + .18*w, fan=14*w, vuelo=1 + .5*w)), boca=4 + 20*w, ceno=(13, 13), cuello=.4 + .4*w, viento=(.1, 0, -.2), arana=dict(mira=(10, 0), brazos=((30 + 50*w, 14),)*2, patas=t), fx=junta(estrella(t, h, V(0, .66, 1.0), 3, 1.0, .22), puff(t, h, (0, .10, .75), 0, 4, .6, .3)))
T_BUR = 2.6
def p_burla(t):
    """Se tapa, asoma los ojos, abre la capa y se ríe como corresponde: «¡Muajajá!»."""
    ta = pulso(t, .05, .30, .85, 1.02); ab = pulso(t, .92, 1.14, 2.05, 2.35); ja = abs(math.sin(TAU*2.7*(t - 1.1)))*pulso(t, 1.10, 1.2, 2.0, 2.15); lad = K(t, (.30, 0), (.44, 1), (.60, 1), (.74, -1), (.88, 0))
    ALT = lambda s: mano((s*.345, .74, .02), codo=(1, .1, -.8), g=palma(s, (s*.45, .9, .2), (0, .1, 1)))
    return g_(raiz=(0, -.028*(1 - ab) + .02*ja, 0), girar=(-9*ab, -24*(1 - ab), 0), pecho=(-6*ab, 0, 0), cab=(-3 + 6*ta - 16*ab + 6*ja, 14*(1 - ab) + 12*lad*ta, 2*ab), espada=mv(t, ESP_G, (0, .10, ENV_()), (2.20, 2.45, ESP_G)), manos=dict(D=mv(t, T_ESP, (.04, .28, D_TAPA), (.92, 1.12, ALT(1)), (2.05, 2.28, T_ESP)), I=mv(t, I_ALTA, (.92, 1.12, ALT(-1)), (2.05, 2.35, I_ALTA))),
              alas=dict(D=ala(cierra=.12 + .7*ta, abre=ab*.9, grande=1 + .16*ab), I=ala(cierra=.12, abre=ab*.9, grande=1 + .16*ab)), parp=(.17 + .1*ta,)*2, feliz=(.95*pulso(t, 1.12, 1.22, 2.0, 2.12),)*2, mira=(24*lad*ta, 0), boca=(18 + 14*ja)*ab, cejas=((.02 + .02*ta, -4 + 14*ta), (.03 + .02*ta, -6 + 14*ta)), ceno=(10*(1 - ab), 10*(1 - ab)), cuello=.4 + .5*max(ta, ab), arana=dict(violin=lim(3*pulso(t, .25, .35, .95, 1.05)), arco=5*t, brazos=((14 + 50*ab, 10), (20 + 50*ab, 14)), mira=(0, 0), patas=t), viento=(0, 0, -.2 - .8*ab), fx=junta(notas(t, .35, 3, VIO, cada=.16, tam=.6), brillos(t, 1.14, (0, .95, .3), 3, 0, .5, .5, .08, .9)))


# ------------------------------------------------------------------------------ el reloj del juego: algunos clips se apuran para que la pelea no espere
#   clip: [(segundo en el juego, segundo de la animación)...]. Lo leen también los sonidos. Encerrado se está 1 s (Abrazo, Luna) o 1,5 s (Caja).
RITMO = dict(Abrazo=((0, 0), (.80, .80), (1.80, 2.02), (3.60, 3.90)), Caja_espadas=((0, 0), (.7333, .7333), (1.10, 1.20), (1.40, 1.4667), (1.70, 1.7333), (1.80, 2.0), (2.12, 2.62), (2.2333, 2.8667), (3.75, 4.60)),
             Luna_roja=((0, 0), (1.60, 1.60), (2.60, 3.2667), (4.10, 5.0)), Muerte=((0, 0), (3.30, 3.30), (3.80, 4.22), (4.10, 4.85), (4.60, 5.62), (4.85, 6.05), (5.50, 7.30), (5.80, 8.0), (6.15, 8.55), (6.95, 9.50), (7.50, 10.2)))
def orig(n, t):
    """Del segundo del juego al de la animación."""
    q = RITMO.get(n); return t if q is None else float(np.interp(t, [a for a, _ in q], [b for _, b in q]))
def al_juego(n, s):
    """Del segundo de la animación al del juego."""
    q = RITMO.get(n); return s if q is None else float(np.interp(s, [b for _, b in q], [a for a, _ in q]))
T_SIESTA = 4.8
def p_siesta(t): return p_duerme(t % T_DOR)

NO_VAN = ('Retrocede_loop', 'Derrotado_loop', 'Duerme_loop')          # el caído se borra
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte', Mareado_loop='Aturdido_loop')          # como los busca criatura_comun.gd
CRUDOS = dict(Abrazo=(p_abrazo, .06, .25), Caja_espadas=(p_caja, .06, .25), Luna_roja=(p_luna, .06, .25))
def clips():
    g = lambda n, T, f, e=.05, s=.20: (n, T, desde(f, p_guardia, e, s, T)); o = []
    for n, T, f in A.TODOS:
        if n in NO_VAN: continue
        if n in RITMO:
            T = RITMO[n][-1][0]
            if n == 'Muerte': f = desde(lambda t: p_muerte(orig('Muerte', t)), p_guardia, .05)
            else: q, e, s = CRUDOS[n]; f = desde(lambda t, q=q, n=n: q(orig(n, t)), p_guardia, e, s, T)
        o.append((NOMBRES.get(n, n), T, f))
    return o + [g('Tajo', T_TAJ, p_tajo), g('Reves', T_REV, p_reves), g('Puntazo', T_PUN, p_puntazo), g('Capazo', T_CPZ, p_capazo), g('Burla', T_BUR, p_burla, .08, .25), ('Siesta', T_SIESTA, desde(p_siesta, p_idle, .45, .45, T_SIESTA))]


PEGADOS = ('FxPeluche',)          # se quedan con él aunque se corra lo que cae
def preparar(solo=None, procesos=4):
    """El modelo con el hueso «Suelo» y los clips del juego ya horneados."""
    A.PARA_JUEGO = True; m = L.construir(con_clips=False); m.clips.clear(); fx = [n for n in m.orden if n.startswith('Fx')]
    C.animar(m, solo, clips(), procesos); m.pieza('Suelo', (0, 0, 0), L.RAIZ_P)
    m.orden.remove('Suelo'); m.orden.insert(m.orden.index(L.RAIZ_P) + 1, 'Suelo')          # la madre va antes que sus hijas
    for n in fx:
        if n not in PEGADOS: m.piezas[n]['padre'] = 'Suelo'
    return m, fx


if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); m, fx = preparar(set(a[1].split(',')) if len(a) > 1 else None); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    usan, vistas = [], set()          # qué clips muestran piezas de «PielEfectos»
    for n, T, f, fps in m.clips:
        v = {q for k in range(int(T*fps) + 1) for q in fx if float(np.max(np.abs(np.asarray(f(k/fps).get(q, {}).get('s', 1.0), float)))) > .05}; vistas |= v
        if v: usan.append(n.replace('_loop', ''))
    print('con_efectos:', usan); print('no se usan:', sorted(set(fx) - vistas))
    if len(a) < 2: hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=5, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    peso = {n: next((w for k, w in FX_PESO.items() if n.startswith(k)), 1.0) for n in vistas}
    print(m.escribir_juego(ruta, fuera=[n for n in fx if n not in vistas], sin_malla=['Suelo'], sueltas=sorted(vistas), niveles=[('PielMedia', N_MEDIA, MEDIA), ('PielBaja', N_BAJA, BAJA, 80)], ralear=lambda n: (.012, .0010, .010) if n.startswith(("Ala", "Fx")) else (.004, .0004, .004), efectos=(N_FX, peso, 60)))

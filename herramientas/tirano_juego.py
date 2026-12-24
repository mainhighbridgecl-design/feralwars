"""Cocodrilo tirano (jefe del Pantano Pulga) para el juego: escribe arte3d/monstruos/cocodrilo/modelo.glb.

    python3 herramientas/tirano_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido

modelo.glb trae cuatro mallas con el mismo esqueleto: «Piel» (de cerca), «PielMedia» y «PielBaja» (cuando se ve chico) y «PielEfectos» (barro,
luciérnagas, la ola, las fauces, los sapos que llueven), que solo se dibuja en los clips que la usan. Se diseña en tirano.py y se anima en
tirano_clips.py y tirano_ataques.py; lo mueve y le pone los ataques juego3d/combate/cocodrilo_tirano.gd; sus sonidos salen de
tirano_juego_sonido.py. Las marcas del suelo, las ondas, el haz de oro y la piel de la burbuja las dibuja el juego (son transparentes).

El cocodrilo de cajas de antes sigue en arte3d/monstruos/cocodrilo_antiguo/: lo usa el Caimán de la selva.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import tirano as L, tirano_clips as TC, tirano_ataques as C
from aligerar import caras_vistas

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CARPETA = os.path.join(RAIZ, 'arte3d/monstruos/cocodrilo')
# lo que en el juego se dibuja con luz o transparencia (luces_suaves.gd): no va en el modelo
DEL_JUEGO = ('FxMarca', 'FxAviso', 'FxOnda', 'FxPompa', 'FxHaz', 'FxSombra', *(f'FxMira{i}' for i in range(7)))
NO_VAN = ('Derrotado_loop', 'Duerme_loop', 'Retrocede_loop')                          # el caído se borra; dormir va con principio y final
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte')                          # como los busca criatura_comun.gd
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): lo que se mira es la cara, la corona y los sapos
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Ojo', 1.7), ('Globo', 1.7), ('Pupila', 2.2), ('Parpado', 1.6), ('Bajo', 1.2), ('Ceja', 1.5))}
MEDIA = {**OJOS, 'Cabeza': 1.35, 'Mandibula': 1.35, 'Corona': 1.4, 'Cetro': 1.2, 'Jaula': .8, 'Medalla': 1.1, 'PajeACab': 1.3, 'PajeBCab': 1.3}
ESCONDIDOS = [f'{n}{l}' for l in 'DI' for n in ('Mareo', 'Risa', 'Equis', 'Bajo', 'Yema')] + ['Llave', 'Anzuelo', 'Bichos', 'Lengua', 'HojaA', 'HojaB']
BAJA = {**{n: v*.8 for n, v in MEDIA.items()}, **{n: 0 for n in ESCONDIDOS}}
N_MEDIA, N_BAJA, N_EFECTOS = 13500, 5000, 14000
T_DUE = TC.T_DOR + 1.0
def p_duerme(t): return TC.p_duerme(min(TC.T_DOR, max(0.0, t - .5)) % TC.T_DOR)


def clips():
    return [(NOMBRES.get(n, n), T, f) for n, T, f in C.CLIPS if n not in NO_VAN] + [('Duerme', T_DUE, TC.desde(p_duerme, TC.p_idle, .5, .5, T_DUE))]


def fino(m, fx):
    """Cuánto se puede apartar cada pieza al borrar claves (giro, lugar, escala): fino lo que lleva otras encima, suelto lo que vuela."""
    madres = {q['padre'] for q in m.piezas.values()}
    return lambda n: (.020, .004, .020) if n in fx else (.0045, .0006, .006) if n in madres else (.010, .0012, .010)


if __name__ == '__main__':
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); os.makedirs(os.path.dirname(ruta), exist_ok=True); solo = set(a[1].split(',')) if len(a) > 1 else None
    m = L.construir(False); C.animar(m, solo, clips()); fx = [n for n in m.orden if n.startswith('Fx')]; usan, vistas = {}, set()
    for n, T, f, fps in m.clips:
        v = {q for k in range(int(round(T*fps)) + 1) for q in fx if q not in DEL_JUEGO and float(np.max(np.abs(np.asarray(f(k/fps).get(q, {}).get('s', 0.0), float)))) > .05}; vistas |= v
        if v: usan[n.replace('_loop', '')] = sorted(v)
    print('con_efectos:', list(usan)); print('nunca:', [n for n in fx if n not in vistas and n not in DEL_JUEGO])
    ve = caras_vistas(m, fuera=fx, cada=.40, n_lados=22) if not solo else None
    if ve: print('caras que se ven:', sum(sum(ve[n]) for n in m.orden if n not in fx), 'de', sum(len(m.piezas[n]['caras']) for n in m.orden if n not in fx))
    peso = {n: 3.0 if n.startswith(('FxTajo', 'FxEstrella', 'FxFlor', 'FxLuz', 'FxCola', 'FxNota', 'FxZeta')) else .7 if n.startswith(('FxPolvo', 'FxVapor')) else 1.2 for n in fx}
    print(m.escribir_juego(ruta, fuera=[n for n in fx if n not in vistas], sueltas=sorted(vistas), niveles=[('PielMedia', N_MEDIA, MEDIA, 42), ('PielBaja', N_BAJA, BAJA, 80)], efectos=(N_EFECTOS, peso, 40), ralear=fino(m, fx), ve=ve))

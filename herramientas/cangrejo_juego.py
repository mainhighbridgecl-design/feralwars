"""Cangrejo boxeador para el juego: escribe arte3d/monstruos/cangrejo/ (el modelo con esqueleto y las piezas que tira).

    python3 herramientas/cangrejo_juego.py [salida.glb] [Clip1,Clip2]      con clips: solo esos, para probar rápido
    python3 herramientas/cangrejo_juego.py --sueltas                       solo el arpón, la perla, el remolino y la estrella

modelo.glb trae cuatro mallas con el mismo esqueleto: «Piel» (de cerca), «PielMedia» y «PielBaja» (cuando se ve chico en la pantalla) y
«PielEfectos» (la soga, el banquito, el cinturón, las estelas de los golpes), que solo se dibuja en los clips que la usan.
Se diseña en cangrejo.py y se anima en cangrejo_clips.py; lo mueve y le pone los ataques juego3d/combate/cangrejo_boxeador.gd; sus sonidos
salen de cangrejo_boxeador_sonido.py. El arpón, la perla y el remolino van sueltos: los mueve el juego.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cangrejo as L, cangrejo_clips as C
from cangrejo_actor import mezcla, con
from ardilla_juego import suelta
from actor import pulso

CARPETA = os.path.join(L.RAIZ, 'arte3d/monstruos/cangrejo')
SUELTAS = dict(FxArpon='arpon', FxPerla='perla', FxRemolino='remolino', FxEstrella0='estrella')
# cuánto cuidar cada pieza en las mallas livianas (2 = como si midiera el doble, 0 = no va): lo que se mira es la cara y los guantes
OJOS = {f'{n}{l}': v for l in 'DI' for n, v in (('Ojo', 1.8), ('Globo', 1.6), ('Pupila', 2.2), ('Parpado', 1.6), ('Bajo', 1.2), ('Ceja', 1.5))}
MEDIA = {**OJOS, 'Carne': 1.2, 'GuanteD': 1.15, 'GuanteI': 1.15}
BAJA = {**{n: v*.8 for n, v in OJOS.items()}, 'Carne': 1.1, 'GuanteD': 1.2, 'GuanteI': 1.2, **{f'{n}{l}': 0 for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Lazo', 'Borla', 'Bajo')}, 'Lengua': 0, 'Protector': 0}
N_MEDIA, N_BAJA = 8500, 3200


# ------------------------------------------------------------------------------ los clips que solo usa el juego
def _con_salida(p, t, T, entra=.28, sale=.30):
    """Un bucle con principio y final: sale de la guardia, lo hace un rato y vuelve. Lo que usa crece y se achica con él."""
    w = pulso(t, 0, entra, T - sale, T); k = pulso(t, entra*.45, entra, T - sale, T - sale*.45); fx = p.get('fx'); q = mezcla(con(None, **C.G), con(None, **p), w)
    def f(e): F = fx(e) if callable(fx) else (fx or {}); return {n: dict(v, s=np.asarray(v.get('s', 1.0), float)*k) for n, v in F.items()} if k > .01 else {}
    return con(q, fx=f)
T_CUERDA_J, T_DESCANSA = 3.75, 4.60
def p_cuerda(t): return _con_salida(C.p_cuerda((t - .275) % C.T_CUERDA), t, T_CUERDA_J)
def p_descansa(t): return _con_salida(C.p_esquina((t - .30) % C.T_ESQUINA), t, T_DESCANSA, .34, .34)

NO_VAN = ('Nocaut_loop', 'Esquivas', 'Cuerda_loop', 'Esquina_loop', 'Cuenta')          # la soga y el banquito van con principio y final; el caído se borra
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte')          # como los busca criatura_comun.gd
def clips(): return [(NOMBRES.get(n, n), T, f) for n, T, f in C.CLIPS if n not in NO_VAN] + [('Cuerda', T_CUERDA_J, p_cuerda), ('Descansa', T_DESCANSA, p_descansa)]


def sueltas(m):
    """Las piezas que vuelan. La perla va encendida y a tres tonos, según a dónde mira cada cara: en el juego no hay luz que la modele."""
    for n, c in dict(PerlaAlta=(.74, .94, 1.), PerlaMedia=(.38, .76, 1.), PerlaBaja=(.16, .46, .94), FxNacar=(.92, .68, .96)).items(): m.material(n, (.02, .02, .03), emis=c, fuerza=1.0)
    for q in m.piezas['FxPerla']['caras']:
        if q[3] == 'FxPerla': q[3] = 'PerlaAlta' if q[1][1] > .35 else 'PerlaMedia' if q[1][1] > -.35 else 'PerlaBaja'
    for pieza, nombre in SUELTAS.items(): print(nombre, suelta(m, pieza, os.path.join(CARPETA, nombre + '.glb')))


if __name__ == '__main__':
    if '--sueltas' in sys.argv: sueltas(L.construir()); sys.exit()
    a = sys.argv[1:]; ruta = a[0] if a else os.path.join(CARPETA, 'modelo.glb'); C.PARA_JUEGO = True; C.CLIPS[:] = clips(); os.makedirs(os.path.dirname(ruta), exist_ok=True)
    m = L.construir(); m.hornear_luz(); C.animar(m, set(a[1].split(',')) if len(a) > 1 else None); fx = [n for n in m.orden if n.startswith('Fx')]
    usan = []          # qué clips muestran piezas de «PielEfectos» (la lista con_efectos de cangrejo_boxeador.gd)
    for n, T, f, fps in m.clips:
        if any(float(np.max(np.abs(np.asarray(f(k/fps).get(q, {}).get('s', 1.0), float)))) > .05 for k in range(int(T*fps) + 1) for q in fx if q not in SUELTAS or q == 'FxEstrella0'): usan.append(n.replace('_loop', ''))
    print('con_efectos:', usan)
    if len(a) < 2: hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=7, vistas=16); print(f'caras que se ven: {quedan} de {hay}')
    print(m.escribir_juego(ruta, fuera=[n for n in SUELTAS if n != 'FxEstrella0'], sueltas=[n for n in fx if n not in SUELTAS or n == 'FxEstrella0'], niveles=[('PielMedia', N_MEDIA, MEDIA), ('PielBaja', N_BAJA, BAJA, 80)], ralear=(.004, .0004, .004)))
    if not a: sueltas(m)

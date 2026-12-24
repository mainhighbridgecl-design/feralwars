"""Sapo Ninja, Lince Comando y Halcón Piloto para el juego: escribe arte3d/monstruos/<id>/modelo.glb (una malla con esqueleto y sus clips).

    python3 herramientas/tecnicas_juego.py sapo_ninja|lince_comando|halcon_piloto [salida.glb] [Clip1,Clip2]

Trae las mallas «Piel» (de cerca), «PielMedia» y «PielBaja» (lejos o en celulares viejos) y «PielEfectos» (humo, tajos, clones), que el juego
muestra solo en los clips que la usan. Los diseñan shinobi.py, comando.py y piloto.py; los mueve juego3d/combate/criatura_tecnica.gd con la
tabla juego/datos/ataques_monstruos.json, y los pinta juego3d/materiales/facetado.gdshader.
"""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import simplifica; simplifica.usar()          # si no está meshoptimizer, aligera con el nuestro

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULO = dict(sapo_ninja='shinobi', lince_comando='comando', halcon_piloto='piloto')
NOMBRES = dict(Golpe='Impacto', Golpe_fuerte='Impacto_fuerte')          # como los busca criatura_comun.gd
# lo que se mira de lejos es la cara: esas piezas conservan más detalle
CARA = {f'{n}{l}': v for l in 'DI' for n, v in (('Globo', 1.6), ('Pupila', 2.0), ('Ojo', 1.8), ('Iris', 1.8), ('Parpado', 1.4), ('Ceja', 1.5))}
# triángulos de la malla de cerca (None = todos) y de la de efectos: los clones del sapo son cuerpos enteros
# (el halcón gasta casi todo en plumas: se le quitan a ellas para que el casco, la mirada del visor y las patas aguanten de lejos)
HALCON = dict(CARA, Casco=2.2, Visera=2.6, Cabeza=2.0, Torax=.55, Cadera=.7, Paracaidas=.35, Mapa=.4, PolCuerpo=.5, PolCasco=.6, PolCabeza=.6, Mascarilla=1.6)
HALCON.update({f'{n}{l}': v for l in 'DI' for n, v in (('Hud', 3.0), ('Parpado', 1.6), ('Pie', 1.8), ('Cana', 1.5), ('Pierna', .75), ('Mareo', .4))})
HALCON.update({f'{n}{l}{k}': .6 for l in 'DI' for n in ('Pri', 'Sec', 'Ter', 'Mang') for k in range(12)}); HALCON.update({f'Dedo{l}{k}{t}': 1.4 for l in 'DI' for k in range(6) for t in 'ab'})
LIVIANO = dict(sapo_ninja=(None, 24000), lince_comando=(None, 12000), halcon_piloto=(46000, 12000))
CARA.update(Cabeza=1.3, Boina=1.2, Casco=1.2, Mascara=1.2)

if __name__ == '__main__':
    a = sys.argv[1:]; ident = a[0]; L = importlib.import_module(MODULO[ident]); prueba = len(a) > 2
    ruta = a[1] if len(a) > 1 else os.path.join(RAIZ, 'arte3d/monstruos', ident, 'modelo.glb'); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    m = L.construir(True, set(a[2].split(',')) if prueba else None); fx = [n for n in m.orden if n.startswith('Fx')]
    m.clips = [(NOMBRES.get(c[0], c[0]), *c[1:]) for c in m.clips]
    usan = []
    for n, T, f, fps in m.clips:          # en qué clips hay que mostrar «PielEfectos»
        if any(float(np.max(np.abs(np.asarray(f(k/15).get(q, {}).get('s', 0.0), float)))) > .05 for k in range(int(T*15) + 1) for q in fx): usan.append(n.replace('_loop', ''))
    print('con_efectos:', usan)
    if not prueba: hay, quedan = m.sacar_escondidas(fuera=fx, por_clip=4, vistas=14); print(f'caras que se ven: {quedan} de {hay}')
    entera, fxs = LIVIANO[ident]; peso, media, baja = (HALCON, 15500, 6500) if ident == 'halcon_piloto' else (CARA, 13000, 4500); niveles = [('PielMedia', media, peso), ('PielBaja', baja, peso)]
    print(m.escribir_juego(ruta, sueltas=fx, niveles=niveles, entera=entera and (entera, CARA, 26), efectos=(fxs, {}), ralear=(.004, .0004, .004)), round(os.path.getsize(ruta)/1e6, 1), 'MB')

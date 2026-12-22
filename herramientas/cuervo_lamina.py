"""Láminas del Cuervo Cartero: el diseño (con detalles y expresiones) y sus acciones. Usa las de la ardilla con sus propios textos.

Uso: python3 herramientas/mapache_lamina.py diseno|acciones [salida.jpg] [mapache.glb]
"""
import inspect, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ardilla_lamina as L
RAIZ = L.RAIZ; L.GLB = os.path.join(RAIZ, 'arte3d/pruebas/cuervo/Cuervo_cartero.glb'); L.ANTES = os.path.join(RAIZ, 'arte3d/monstruos/cuervo/modelo.glb')
TITULO = [("'Nv 3', 'ARDILLA BELLOTERA'", "'Nv 5', 'CUERVO CARTERO'")]
CAMBIOS = {
    'posar': [('import ardilla, ardilla_clips as A', 'import cuervo as ardilla, ardilla_clips as A'), ("'ardilla_lamina.glb'", "'cuervo_lamina.glb'")],
    'diseno': TITULO + [("'su bellota favorita'", "'su carta urgente: nunca la entrega'"), ("'un gusanito de inquilino'", "'un gusanito de inquilino'"), ("(.045, .885, .10), 'mariquita de copiloto'", "(.030, .870, .08), 'una polilla vive en la gorra'"),
               ("'el ladrón que anda buscando'", "'él pega estos carteles por el pueblo'"), ("(212, 10, 1.05, (-.09, .78, -.40), 'la cola es su despensa'", "(212, 10, 1.20, (-.06, .62, -.50), 'cola de plumas, de bodega'"),
               ("'bolso de cáscara de nuez'", "'saco de cartas (y las lee todas)'"), ("'resortera de rama'", "'honda para los perros que muerden'"), ("'contenta', 'sospecha de ti', 'enojada', '¡susto!', 'mareada'", "'contento', 'sospecha de ti', 'enojado', '¡susto!', 'mareado'")],
    'acciones': TITULO,
}
TEXTOS = {'Roe y la favorita mira': 'Picotea un sobre y la carta mira', 'Le da un beso a su bellota': 'Le da un beso a su carta', 'La entierra y silba': 'La esconde y silba',
          'Una mariquita en la nariz': 'Una polilla en el pico', 'Saca una bellota de la cola': 'Saca cartas de la cola', 'Duerme tapada con la cola': 'Duerme tapado con la cola',
          'Corre con ella en la boca': 'Corre con la carta en el pico', 'Bellotazo': 'Colazo de plumas', 'Resorterazo': 'Hondazo', 'Se llena los cachetes...': 'Se llena el buche...', '...y los dispara': '...y escupe cartas',
          'Rueda como bellota': 'Rueda hecho bola', 'Lluvia de bellotas': 'Lluvia de cartas'}
L.ACCIONES = [a[:-1] + (TEXTOS.get(a[-1], a[-1]),) for a in L.ACCIONES]
for n, cs in CAMBIOS.items():
    s = inspect.getsource(getattr(L, n))
    for a, b in cs: assert a in s, (n, a); s = s.replace(a, b)
    exec(compile(s, L.__file__, 'exec'), L.__dict__)

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'
    if que == 'acciones': L.acciones(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/cuervo_cartero_acciones.jpg'), a[2] if len(a) > 2 else L.GLB)
    else: L.diseno(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/cuervo_cartero.jpg'))

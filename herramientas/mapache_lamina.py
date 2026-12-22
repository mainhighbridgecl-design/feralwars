"""Láminas del Mapache Chatarrero: el diseño (con detalles y expresiones) y sus acciones. Usa las de la ardilla con sus propios textos.

Uso: python3 herramientas/mapache_lamina.py diseno|acciones [salida.jpg] [mapache.glb]
"""
import inspect, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ardilla_lamina as L
RAIZ = L.RAIZ; L.GLB = os.path.join(RAIZ, 'arte3d/pruebas/mapache/Mapache_chatarrero.glb'); L.ANTES = os.path.join(RAIZ, 'arte3d/monstruos/mapache/modelo.glb')
TITULO = [("'Nv 3', 'ARDILLA BELLOTERA'", "'Nv 12', 'MAPACHE CHATARRERO'")]
CAMBIOS = {
    'posar': [('import ardilla, ardilla_clips as A', 'import mapache as ardilla, ardilla_clips as A'), ("'ardilla_lamina.glb'", "'mapache_lamina.glb'")],
    'diseno': TITULO + [("'su bellota favorita'", "'su tesoro: una chapita con carita'"), ("'un gusanito de inquilino'", "'un gusanito de inquilino'"), ("(.045, .885, .10), 'mariquita de copiloto'", "(.030, .870, .08), 'una mosca vive en la lata'"),
               ("'el ladrón que anda buscando'", "'su rival: el único que le roba a él'"), ("(212, 10, 1.05, (-.09, .78, -.40), 'la cola es su despensa'", "(212, 10, 1.15, (-.06, .66, -.46), 'cola anillada de bodega'"),
               ("'bolso de cáscara de nuez'", "'bolso lleno de chapitas'"), ("'resortera de rama'", "'su honda de siempre'"), ("'contenta', 'sospecha de ti', 'enojada', '¡susto!', 'mareada'", "'contento', 'sospecha de ti', 'enojado', '¡susto!', 'mareado'")],
    'acciones': TITULO,
}
TEXTOS = {'Roe y la favorita mira': 'Muerde la chapita y ella mira', 'Le da un beso a su bellota': 'Le da un beso a su tesoro', 'La entierra y silba': 'La entierra y silba',
          'Una mariquita en la nariz': 'Una mosca en la nariz', 'Saca una bellota de la cola': 'Saca cachureos de la cola', 'Duerme tapada con la cola': 'Duerme tapado con la cola',
          'Corre con ella en la boca': 'Corre con la chapita en la boca', 'Bellotazo': 'Chapazo', 'Resorterazo': 'Hondazo', 'Rueda como bellota': 'Rueda como chapa', 'Lluvia de bellotas': 'Lluvia de chapitas'}
L.ACCIONES = [a[:-1] + (TEXTOS.get(a[-1], a[-1]),) for a in L.ACCIONES]
for n, cs in CAMBIOS.items():
    s = inspect.getsource(getattr(L, n))
    for a, b in cs: assert a in s, (n, a); s = s.replace(a, b)
    exec(compile(s, L.__file__, 'exec'), L.__dict__)

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'
    if que == 'acciones': L.acciones(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/mapache_chatarrero_acciones.jpg'), a[2] if len(a) > 2 else L.GLB)
    else: L.diseno(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/mapache_chatarrero.jpg'))

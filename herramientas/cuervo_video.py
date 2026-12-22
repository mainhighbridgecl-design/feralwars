"""Video del Cuervo Cartero: sus 29 acciones con la cámara, el sonido y el muñeco del video de la ardilla, con sus propios letreros.

Uso: igual que ardilla_video.py (prueba, mirar, rodar, junta). Graba en /tmp/cuervo_video.
"""
import inspect, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.path.join(RAIZ, 'arte3d/pruebas/cuervo/Cuervo_cartero.glb')); os.environ.setdefault('SALIDA', '/tmp/cuervo_video')
import ardilla_video as V
TEXTOS = ['Quieto', 'Vigila su carta', 'Picotea un sobre... y la carta mira', 'Le da un beso a su carta', 'Esconde su carta', 'Una polilla en el pico', 'Saca cartas de la cola',
          'Se ríe de ti', 'Duerme tapado con la cola', 'Camina a saltitos', 'Corre con la carta en el pico', 'Retrocede apuntando', '¡Te vio!', 'Colazo de plumas', 'Hondazo',
          'Ráfaga de cartas', 'Coletazo', 'Rueda hecho bola', 'Paraguas de plumas', 'Lluvia de cartas', 'Se esconde... casi', '...y sale', 'Voltereta', 'Le pegan', 'Le pegan fuerte',
          'Ve estrellitas', 'Baila cuando gana', 'Muere y desparrama el correo', 'Bandera blanca']
assert len(TEXTOS) == len(V.ESCENAS)
for e, t in zip(V.ESCENAS, TEXTOS): e['texto'] = t
s = inspect.getsource(V.Rodaje).replace("'Nv 3'", "'Nv 5'").replace("'ARDILLA BELLOTERA'", "'CUERVO CARTERO'"); exec(compile(s, V.__file__, 'exec'), V.__dict__)
sys.modules['ardilla_video'] = V

if __name__ == '__main__':
    sys.argv = [V.__file__] + sys.argv[1:]; a = sys.argv[1:]
    if a[0] == 'rodar': [V.rodar(int(i)) for i in (a[1:] or range(len(V.ESCENAS)))]
    elif a[0] == 'junta': import ardilla_sonido as S; S.junta(a[1])
    elif a[0] == 'prueba':
        from PIL import Image; r = V.Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t))) for t in a[2].split(',')]; o = Image.new('RGB', (V.W*len(ims), V.H))
        for k, q in enumerate(ims): o.paste(q, (k*V.W, 0))
        o.save(a[3], quality=88)

"""laminas.py carpeta [escala] [solo,...]: las láminas del modelo, con la misma cámara, plaza y luz de la película."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import pelicula as P; from pelicula import *; from rodaje import _A; from PIL import Image, ImageDraw, ImageFont; from monta import letra, CB
import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
E_ = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; W = 1440; TI, TX, FO = (255, 226, 150), (240, 236, 255), (18, 12, 40)
def coon2(q, ropa):
    k = f'mc2{q}{ropa}'
    if ('m', k) not in _A: n = 'gato_maine_coon' + ('' if q == 'el' else '_hembra'); r = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma'); _A['m', k] = Mob(RAIZ + f'arte3d/vivos/{n}/modelo.glb', malla=tuple(x + '_0' for x in (('cuerpo', 'var_mordida', 'var_cicatriz') + (r if ropa else tuple('sin_' + x for x in r) + (('sin_armadura_cic',) if q == 'el' else ())))))
    return k
_CEL = []
def uno(i):
    f, w, h = _CEL[i]; return Image.fromarray(cuadro(f(), int(w*E_), int(h*E_), 2)[..., :3])
def pinta(cel):
    _CEL[:] = cel
    with ProcessPoolExecutor(int(os.environ.get('PROC', '4')), mp_context=mp.get_context('fork')) as ex: return list(ex.map(uno, range(len(cel))))
def solo(q, c, t, ropa='superior', g=20, d=6.6, my=1.02, al=7, x=0, extra=()): return lambda: dict(quien=[dict(q=q, p=actor(q).pose(c, t), ropa=ropa)], cam=cam(g, al, d, (x, my, 0), 24), centro=(0, 1, 0), radio=2.3)
def hoja(titulo, sub, H): im = Image.new('RGB', (int(W*E_), int(H*E_)), FO); d = ImageDraw.Draw(im); d.text((int(W*E_/2), int(62*E_)), titulo, font=letra(int(76*E_), f=CB), anchor='mm', fill=TI); d.text((int(W*E_/2), int(128*E_)), sub, font=letra(int(30*E_), 'SemiBold'), anchor='mm', fill=TX); return im, d
def pon(im, d, foto, x, y, w, h, texto, t=27):
    im.paste(foto, (int(x*E_), int(y*E_))); 
    if texto: f = letra(int(t*E_), 'ExtraBold'); a = d.textlength(texto, font=f); u, v = int((x + 12)*E_), int((y + h - 14)*E_); d.rounded_rectangle((u, v - int((t + 16)*E_), u + a + int(24*E_), v), int(9*E_), fill=FO); d.text((u + int(12*E_), v - int((t/2 + 8)*E_)), texto, font=f, anchor='lm', fill=TI)
def rejilla(nombre, titulo, sub, C, col, w, h, arr=170, sep=8, t=27):
    F_ = pinta([(f, w, h) for f, _ in C]); fil = -(-len(C)//col); im, d = hoja(titulo, sub, arr + fil*(h + sep) + 12); x0 = (W - col*w - (col - 1)*sep)/2
    for i, (fo, (_, tx)) in enumerate(zip(F_, C)): pon(im, d, fo, x0 + (i % col)*(w + sep), arr + (i//col)*(h + sep), w, h, tx, t)
    im.save(f'{sys.argv[1]}/{nombre}.jpg', quality=90); print(nombre, im.size, flush=True)
def cuerpo():
    C = [(solo(q, 'Idle' if r else 'Libre', 0, r, g, 6.3 if r else 6.0, 1.06 if r else 1.0), t) for r, n in (('superior', 'Con armadura'), ('', 'Sin armadura')) for q, g, t in (('el', 22, n), ('el', 200, ''), ('ella', 18, ''), ('ella', 200, ''))]
    rejilla('Esfinge_modelo_1_Cuerpo', 'Esfinge', 'Él y ella, de frente y de espaldas', C, 4, 350, 560)
def cara():
    L = [('el', 'Saludo', .8, 'Saludo', ''), ('ella', 'Risa', .8, 'Risa', ''), ('el', 'Enojo', 1.3, 'Enojo', 'superior'), ('ella', 'Sorpresa', .5, 'Sorpresa', 'superior'), ('el', 'Tristeza', 2.45, 'Tristeza', 'superior'), ('ella', 'Carino', 1.4, 'Cariño', 'superior'), ('ella', 'Orgullo', 1.9, 'Orgullo', ''), ('el', 'Baile', .55, 'Baile', ''), ('el', 'Estudia', 1.5, 'Estudia', 'superior'), ('ella', 'Loto', 1.5, 'Hace nacer un loto', 'superior'), ('el', 'Chispita', 2.6, 'Caza una chispa', ''), ('ella', 'Dormido', 1.2, 'Duerme flotando', 'superior')]
    rejilla('Esfinge_modelo_2_Emociones', 'Lo que siente', 'Ocho emociones y sus gracias cuando está solo', [(solo(q, c, t, r, 12 if q == 'el' else -8, 5.6, 1.16 if c != 'Dormido' else .95, 6), n) for q, c, t, n, r in L], 3, 460, 460)
CUANDO = dict(Dardo_de_fuego=.62, Bola_de_fuego=1.30, Muro_de_llamas=1.8, Columna_de_fuego=2.2, Meteoro=2.95, Fragmentos_de_hielo=.88, Lanza_de_hielo=1.05, Nova_helada=.95, Prision_de_hielo=1.6, Ventisca=2.9, Chispa=.62, Teletransporte=.77, Descarga=1.24, Campo_estatico=1.77, Tormenta_electrica=1.80)
def magia():
    N = [e[0] for e in ESC]; C = []
    for c, t in CUANDO.items():
        e = ESC[N.index(c)]; C.append(((lambda f=e[2], t=t: f(t)), e[3](t)[1]))
    rejilla('Esfinge_modelo_3_Hechizos', 'Sus 15 hechizos', 'Fuego, hielo y rayo, con las medidas y los tiempos del juego', C, 3, 466, 330, t=25)
def rareza():
    rejilla('Esfinge_modelo_4_Rarezas', 'Las cuatro rarezas', 'Los colores cambian con la rareza del equipo', [(solo(q, 'Idle', .2, r, 18 if q == 'el' else -10, 6.3, 1.06), n if q == 'el' else '') for q in ('el', 'ella') for r, n in RR], 4, 350, 520)
def juego2(q, ropa):
    """El Esfinge tal como queda en su archivo para el juego (aligerado), para compararlo en igualdad."""
    k = f'ej2{q}{ropa}'
    if ('m', k) not in _A: n = 'gato_esfinge' + ('' if q == 'el' else '_hembra'); r = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma'); _A['m', k] = Mob(f'/mnt/project-files/esfinge-mago-modelo/juego/{n}/modelo.glb', malla=tuple(x + '_0' for x in ('cuerpo',) + (r if ropa else tuple('sin_' + x for x in r))))
    return k
def comparada():
    def fila(ropa, g):
        def f():
            x = lambda k: [('Idle' if ropa else ('Libre' if 'Libre' in _A['m', k].an else 'Idle'), .3, 1)]; s_ = 1 if g < 90 else -1
            return dict(mobs=[dict(m=k(q, ropa), L=x(k(q, ropa)), x=(s_*p, 0, 0), esc=e) for k, q, p, e in ((juego2, 'el', -1.80, 2.0/(2.43*.78)), (coon2, 'el', -.60, 1.22), (coon2, 'ella', .62, 1.134), (juego2, 'ella', 1.80, 1.9/(2.4714*.78)))], cam=cam(g, 5, 8.5, (0, 1.10, 0), 24), centro=(0, 1, 0), radio=3.4)
        return f
    [k(q, r) for k in (coon2, juego2) for q in ('el', 'ella') for r in ('superior', '')]
    rejilla('Esfinge_modelo_5_Junto_al_Maine_Coon', 'Junto a los Maine Coon', 'Los cuatro como van en el juego, con la misma luz. Porte propuesto: él 2,0 bloques y ella 1,9', [(fila('superior', 0), 'Con armadura'), (fila('', 0), 'Sin armadura'), (fila('', 180), 'Sin armadura, de espaldas')], 1, 1424, 660)
def colores():
    import esfinge_tonos as TO
    E = [('el', 'Rosada', 0, 0, 0, 0, 0), ('ella', 'Crema', 1, 1, 0, 1, 0), ('el', 'Canela', 2, 2, 0, 2, 2), ('ella', 'Chocolate', 3, 3, 0, 3, 0), ('el', 'Gris', 4, 7, 1, 1, 0), ('ella', 'Negra', 5, 5, 0, 5, 0), ('el', 'Blanca', 6, 6, 2, 6, 1), ('ella', 'Lavanda', 7, 7, 0, 9, 4), ('el', 'Azul', 8, 9, 0, 8, 0), ('ella', 'Menta', 9, 8, 3, 4, 0)]
    for q in ('el', 'ella'): actor(q).elegido(dict(piel=1))
    d = lambda q, *v: lambda: dict(quien=[dict(q=q, p=actor(q).pose('Libre', 0), ropa='', tono=dict(zip(('piel', 'tinta', 'dibujo', 'ojo', 'nariz'), v)))], cam=cam(18 if q == 'el' else -14, 7, 6.5, (0, .90, 0), 24), centro=(0, 1, 0), radio=2.3)
    rejilla('Esfinge_modelo_6_Colores', 'Colores para elegir', '10 pieles, 11 tintas, 5 dibujos, 10 ojos y 5 narices, que se combinan', [(d(q, *v), n) for q, n, *v in E], 5, 280, 430, t=24)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); carga(); T = dict(cuerpo=cuerpo, cara=cara, magia=magia, rareza=rareza, comparada=comparada, colores=colores)
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else T): T[n]()

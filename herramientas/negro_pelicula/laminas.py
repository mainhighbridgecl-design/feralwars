"""laminas.py carpeta [escala] [solo,...]: las láminas del modelo, con la misma cámara, plaza y luz de la película."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import estudio, pelicula as P; from pelicula import *; from rodaje import _A; from PIL import Image, ImageDraw, ImageFont; from monta import letra, CB
import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
E_ = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; W = 1440; TI, TX, FO = (255, 226, 150), (240, 236, 255), (22, 16, 44)
def coon2(q, ropa):
    k = f'mc2{q}{ropa}'
    if ('m', k) not in _A: n = 'gato_maine_coon' + ('' if q == 'el' else '_hembra'); r = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma'); _A['m', k] = Mob(RAIZ + f'arte3d/vivos/{n}/modelo.glb', malla=tuple(x + '_0' for x in (('cuerpo', 'var_mordida', 'var_cicatriz') + (r if ropa else tuple('sin_' + x for x in r) + (('sin_armadura_cic',) if q == 'el' else ()))))); estudio.con_ojos(_A['m', k], RAIZ + f'arte3d/vivos/{n}')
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
    C = [(solo(q, 'Idle' if r else 'Libre', 0, r, g, 6.3 if r else 6.0, 1.04 if r else .98), t) for r, n in (('superior', 'Con armadura'), ('', 'Sin armadura')) for q, g, t in (('el', 22, n), ('el', 200, ''), ('ella', 18, ''), ('ella', 200, ''))]
    rejilla('Negro_modelo_1_Cuerpo', 'Gato negro', 'Él y ella, de frente y de espaldas', C, 4, 350, 560)
def cara():
    L = [('el', 'Saludo', .6, 'Saludo', 'superior'), ('ella', 'Risa', 1.2, 'Risa', ''), ('el', 'Enojo', 1.4, 'Enojo', 'superior'), ('ella', 'Sorpresa', .5, 'Sorpresa', 'superior'), ('el', 'Tristeza', 2.0, 'Tristeza', 'superior'), ('ella', 'Carino', 1.5, 'Cariño', 'superior'), ('ella', 'Orgullo', 2.0, 'Orgullo', 'superior'), ('el', 'Baile', .55, 'Baile', ''), ('el', 'Malabar', 1.62, 'Hace malabares', 'superior'), ('ella', 'Cascabel', 1.25, 'Juega con su cascabel', 'superior'), ('ella', 'Moneda', 1.0, 'El truco de la moneda', 'superior'), ('ella', 'Se_lame', 1.1, 'Se lava', ''), ('el', 'Sentado', 1.0, 'Se sienta', 'superior'), ('ella', 'Se_estira', 1.4, 'Se estira', ''), ('el', 'Dormido', 1.0, 'Duerme', '')]
    rejilla('Negro_modelo_2_Emociones', 'Lo que siente', 'Ocho emociones y lo que hace si lo dejas solo', [(solo(q, c, t, r, 12 if q == 'el' else -8, 3.6 if c == 'Moneda' else 6.2 if c in ('Tristeza', 'Malabar') else 5.4, 1.36 if c == 'Moneda' else 1.24 if c in ('Tristeza', 'Malabar') else 1.10 if c not in ('Dormido', 'Sentado') else .72, 6), n) for q, c, t, n, r in L], 3, 460, 460)
CUANDO = dict(Doble_punalada=.62, Abanico_de_dagas=.62, Corte_bajo=.50, Tormenta_de_acero=.75, Danza_de_cuchillas=1.92, Paso_sombrio=.52, Invisible=1.9, Garra_sombria=.52, Emboscada=.50, Mil_sombras=2.52, Dagas_envenenadas=1.5, Bomba_de_humo=2.4, Saco_de_pimienta=.78, Cascabel_trampa=2.28, Golpe_de_suerte=.64)
def magia():
    N = [e[0] for e in ESC]; C = []
    for c, t in CUANDO.items(): e = ESC[N.index(c)]; C.append(((lambda f=e[2], t=t: f(t)), e[3](t)[1]))
    rejilla('Negro_modelo_3_Habilidades', 'Sus 15 habilidades', 'Dagas, sombras y trucos, con las medidas y los tiempos del juego', C, 3, 466, 330, t=25)
def rareza():
    rejilla('Negro_modelo_4_Rarezas', 'Las cuatro rarezas', 'Los colores cambian con la rareza del equipo', [(solo(q, 'Idle', .2, r, 18 if q == 'el' else -10, 6.3, 1.06), n if q == 'el' else '') for q in ('el', 'ella') for r, n in RR], 4, 350, 520)
def juego2(q, ropa):
    """El gato negro tal como queda en su archivo para el juego (aligerado), para compararlo en igualdad."""
    k = f'ej2{q}{ropa}'
    if ('m', k) not in _A: n = 'gato_gato_negro' + ('' if q == 'el' else '_hembra'); r = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma'); _A['m', k] = Mob(f'/mnt/project-files/gato-negro-modelo/juego/{n}/modelo.glb', malla=tuple(x + '_0' for x in ('cuerpo', 'var_entera') + (r + tuple('con_' + x for x in r) if ropa else tuple('sin_' + x for x in r))))
    return k
def comparada():
    def fila(ropa, g):
        def f():
            x = lambda k: [('Idle' if ropa else ('Libre' if 'Libre' in _A['m', k].an else 'Idle'), .3, 1)]; s_ = 1 if g < 90 else -1
            return dict(mobs=[dict(m=k(q, ropa), L=x(k(q, ropa)), x=(s_*p, 0, 0), esc=e) for k, q, p, e in ((juego2, 'el', -1.80, actor('el').esc), (coon2, 'el', -.60, 1.22), (coon2, 'ella', .62, 1.134), (juego2, 'ella', 1.80, actor('ella').esc))], cam=cam(g, 5, 8.5, (0, 1.10, 0), 24), centro=(0, 1, 0), radio=3.4)
        return f
    [k(q, r) for k in (coon2, juego2) for q in ('el', 'ella') for r in ('superior', '')]
    rejilla('Negro_modelo_5_Junto_al_Maine_Coon', 'Junto a los Maine Coon', 'Los cuatro como van en el juego. Porte propuesto: él 1,90 bloques y ella 1,80', [(fila('superior', 0), 'Con armadura'), (fila('', 0), 'Sin armadura'), (fila('', 180), 'Sin armadura, de espaldas')], 1, 1424, 660)
def pelo():
    """La prueba del pelo: los cuatro sin nada puesto, de frente y de espaldas, con la misma luz."""
    [coon2(q, '') for q in ('el', 'ella')]
    def fila(g):
        def f():
            s_ = 1 if g < 90 else -1
            return dict(quien=[dict(q=q, p=actor(q).pose('Libre', 0), ropa='', x=(s_*p, 0, 0)) for q, p in (('el', -1.66), ('ella', 1.66))], mobs=[dict(m=coon2(q, ''), L=[('Idle', .3, 1)], x=(s_*p, 0, 0), esc=e) for q, p, e in (('el', -.55, 1.22), ('ella', .58, 1.134))], cam=cam(g, 5, 8.5, (0, 1.10, 0), 22), centro=(0, 1, 0), radio=3.2)
        return f
    rejilla('Negro_modelo_7_Pelo', 'El pelo, sin nada puesto', 'Los dos gatos negros a los lados, con mechones como los del Maine Coon', [(fila(0), 'De frente'), (fila(180), 'De espaldas')], 1, 1424, 760)
def colores():
    E = [('el', 'Carbón', 1, 2, 0, 1, 0, 'cicatriz', 'patillas'), ('ella', 'Café negro', 2, 3, 0, 2, 0, 'nada', 'jopo'), ('el', 'Humo', 3, 1, 0, 3, 0, 'oreja', 'jopo'), ('ella', 'Azul', 4, 4, 0, 8, 2, 'nada', 'patillas'), ('el', 'Violeta', 5, 5, 0, 4, 0, 'cicatriz', 'liso'), ('ella', 'Rojo', 6, 6, 0, 5, 0, 'oreja', 'liso'), ('el', 'Verde', 7, 7, 1, 9, 0, 'nada', 'patillas'), ('ella', 'Plata', 8, 1, 2, 6, 1, 'nada', 'los_dos'), ('el', 'Blanco luna', 9, 5, 0, 7, 1, 'las_dos', 'los_dos'), ('ella', 'Rayas doradas', 0, 8, 0, 0, 0, 'cicatriz', 'patillas')]
    for q in ('el', 'ella'): actor(q).elegido(dict(piel=1))
    d = lambda q, *v: lambda: dict(quien=[dict(q=q, p=actor(q).pose('Libre', 0), ropa='', tono={**dict(zip(('piel', 'tinta', 'dibujo', 'ojo', 'nariz'), v[:5])), 'formas': MV.formas(*v[5:])})], cam=cam(18 if q == 'el' else -14, 7, 6.5, (0, .90, 0), 24), centro=(0, 1, 0), radio=2.3)
    rejilla('Negro_modelo_6_Colores', 'A gusto de cada uno', '10 pelos, 9 rayas, 5 dibujos, 10 ojos, 5 narices, oreja mordida, cicatriz y mechones', [(d(q, *v), n) for q, n, *v in E], 5, 280, 430, t=22)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); carga(); T = dict(cuerpo=cuerpo, cara=cara, magia=magia, rareza=rareza, comparada=comparada, pelo=pelo, colores=colores)
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else T): T[n]()

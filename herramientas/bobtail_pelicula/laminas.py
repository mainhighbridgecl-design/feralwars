"""laminas.py carpeta [escala] [solo,...]: las láminas del modelo, con la misma cámara, plaza y luz de la película."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import estudio, pelicula as P; from pelicula import *; from rodaje import _A; from PIL import Image, ImageDraw, ImageFont; from monta import letra, CB
import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
E_ = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; W = 1440; TI, TX, FO = (255, 236, 200), (255, 244, 240), (58, 14, 20)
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
    rejilla('Bobtail_modelo_1_Cuerpo', 'Bobtail japonés', 'El samurái, él y ella, de frente y de espaldas', C, 4, 350, 560)
def cara():
    L = [('el', 'Saludo', .6, 'Saludo', 'superior'), ('ella', 'Risa', 1.2, 'Risa', ''), ('el', 'Enojo', 1.4, 'Enojo', 'superior'), ('ella', 'Sorpresa', .5, 'Sorpresa', 'superior'), ('el', 'Tristeza', 2.0, 'Tristeza', 'superior'), ('ella', 'Carino', 1.5, 'Cariño', 'superior'), ('ella', 'Orgullo', 2.0, 'Orgullo', 'superior'), ('el', 'Baile', .55, 'Baile', ''), ('el', 'Petalo', 3.02, 'Corta un pétalo', 'superior'), ('ella', 'Te', 1.3, 'Toma té', 'superior'), ('ella', 'Moneda', 2.6, 'La moneda de la suerte', 'superior'), ('ella', 'Se_lame', 1.1, 'Se lava', ''), ('el', 'Sentado', 1.0, 'Medita', 'superior'), ('el', 'Pule', 1.2, 'Pule su katana', 'superior'), ('el', 'Dormido', 1.0, 'Duerme', '')]
    rejilla('Bobtail_modelo_2_Emociones', 'Lo que siente', 'Ocho emociones y lo que hace si lo dejas solo', [(solo(q, c, t, r, 12 if q == 'el' else -8, 3.6 if c == 'Moneda' else 6.2 if c in ('Tristeza', 'Petalo') else 5.4, 1.36 if c == 'Moneda' else 1.24 if c in ('Tristeza', 'Petalo') else 1.10 if c not in ('Dormido', 'Sentado') else .72, 6), n) for q, c, t, n, r in L], 3, 460, 460)
CUANDO = dict(Tajo_del_cerezo=.52, Corte_en_cruz=.98, Corte_ascendente=.58, Hoja_de_luna=.62, Tormenta_de_cerezos=1.75, Guardia_de_acero=1.48, Kiai=.62, Contragolpe=.50, Postura_de_la_grulla=1.35, Voluntad_inquebrantable=1.0, Paso_fugaz=.52, Onda_de_filo=.92, Filo_de_viento=.54, Mil_filos=1.0, Duelo_de_honor=1.6)
def magia():
    N = [e[0] for e in ESC]; C = []
    for c, t in CUANDO.items(): e = ESC[N.index(c)]; C.append(((lambda f=e[2], t=t: f(t)), e[3](t)[1]))
    rejilla('Bobtail_modelo_3_Habilidades', 'Sus 15 habilidades', 'Katana, guardia y ki, con las medidas y los tiempos del juego', C, 3, 466, 330, t=25)
def rareza():
    rejilla('Bobtail_modelo_4_Rarezas', 'Las cuatro rarezas', 'Los colores cambian con la rareza del equipo', [(solo(q, 'Idle', .2, r, 18 if q == 'el' else -10, 6.3, 1.06), n if q == 'el' else '') for q in ('el', 'ella') for r, n in RR], 4, 350, 520)
def juego2(q, ropa):
    """El Bobtail tal como queda en su archivo para el juego (aligerado), para compararlo en igualdad."""
    k = f'ej2{q}{ropa}'
    if ('m', k) not in _A: n = 'gato_gato_rubio' + ('' if q == 'el' else '_hembra'); r = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma'); _A['m', k] = Mob(f'/mnt/project-files/bobtail-samurai/juego/{n}/modelo.glb', malla=tuple(x + '_0' for x in ('cuerpo', 'var_entera') + (r + tuple('con_' + x for x in r) if ropa else tuple('sin_' + x for x in r))))
    return k
def comparada():
    def fila(ropa, g):
        def f():
            x = lambda k: [('Idle' if ropa else ('Libre' if 'Libre' in _A['m', k].an else 'Idle'), .3, 1)]; s_ = 1 if g < 90 else -1
            return dict(mobs=[dict(m=k(q, ropa), L=x(k(q, ropa)), x=(s_*p, 0, 0), esc=e) for k, q, p, e in ((juego2, 'el', -1.80, actor('el').esc), (coon2, 'el', -.60, 1.22), (coon2, 'ella', .62, 1.134), (juego2, 'ella', 1.80, actor('ella').esc))], cam=cam(g, 5, 8.5, (0, 1.10, 0), 24), centro=(0, 1, 0), radio=3.4)
        return f
    [k(q, r) for k in (coon2, juego2) for q in ('el', 'ella') for r in ('superior', '')]
    rejilla('Bobtail_modelo_5_Junto_al_Maine_Coon', 'Junto a los Maine Coon', 'Los cuatro como van en el juego. Porte propuesto: él 1,95 bloques y ella 1,85', [(fila('superior', 0), 'Con armadura'), (fila('', 0), 'Sin armadura'), (fila('', 180), 'Sin armadura, de espaldas')], 1, 1424, 660)
def pelo():
    """La prueba del pelo: los cuatro sin nada puesto, de frente y de espaldas, con la misma luz."""
    [coon2(q, '') for q in ('el', 'ella')]
    def fila(g):
        def f():
            s_ = 1 if g < 90 else -1
            return dict(quien=[dict(q=q, p=actor(q).pose('Libre', 0), ropa='', x=(s_*p, 0, 0)) for q, p in (('el', -1.66), ('ella', 1.66))], mobs=[dict(m=coon2(q, ''), L=[('Idle', .3, 1)], x=(s_*p, 0, 0), esc=e) for q, p, e in (('el', -.55, 1.22), ('ella', .58, 1.134))], cam=cam(g, 5, 8.5, (0, 1.10, 0), 22), centro=(0, 1, 0), radio=3.2)
        return f
    rejilla('Bobtail_modelo_7_Pelo', 'El pelo, sin nada puesto', 'Los dos Bobtail a los lados, con mechones como los del Maine Coon', [(fila(0), 'De frente'), (fila(180), 'De espaldas')], 1, 1424, 760)
def colores():
    E = [('el', 'Blanco y rojo', 1, 3, 0, 1, 0, 'cicatriz', 'patillas'), ('ella', 'Crema y café', 2, 4, 0, 1, 1, 'nada', 'jopo'), ('el', 'Miel', 3, 4, 0, 3, 0, 'oreja', 'jopo'), ('ella', 'Azul', 7, 5, 0, 7, 0, 'nada', 'patillas'), ('el', 'Negro y dorado', 6, 1, 0, 1, 2, 'cicatriz', 'liso'), ('ella', 'Rosado', 8, 9, 0, 5, 0, 'oreja', 'liso'), ('el', 'Gris', 5, 6, 0, 8, 0, 'nada', 'patillas'), ('ella', 'Solo la cola', 1, 2, 3, 4, 1, 'nada', 'los_dos'), ('el', 'Jade', 9, 7, 0, 7, 1, 'las_dos', 'los_dos'), ('ella', 'Manchas moradas', 0, 8, 0, 4, 0, 'cicatriz', 'patillas')]
    for q in ('el', 'ella'): actor(q).elegido(dict(piel=1))
    d = lambda q, *v: lambda: dict(quien=[dict(q=q, p=actor(q).pose('Libre', 0), ropa='', tono={**dict(zip(('piel', 'tinta', 'dibujo', 'ojo', 'nariz'), v[:5])), 'formas': MV.formas(*v[5:])})], cam=cam(18 if q == 'el' else -14, 7, 6.5, (0, .90, 0), 24), centro=(0, 1, 0), radio=2.3)
    rejilla('Bobtail_modelo_6_Colores', 'A gusto de cada uno', '10 pelos, 10 manchas, 5 dibujos, 10 ojos, 5 narices, oreja mordida, cicatriz y mechones', [(d(q, *v), n) for q, n, *v in E], 5, 280, 430, t=22)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); carga(); T = dict(cuerpo=cuerpo, cara=cara, magia=magia, rareza=rareza, comparada=comparada, pelo=pelo, colores=colores)
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else T): T[n]()

"""laminas.py carpeta [escala] [solo,...]: las láminas del modelo, con la misma cámara, plaza y luz de la película."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import estudio, pelicula as P; from pelicula import *; from rodaje import _A; from PIL import Image, ImageDraw, ImageFont; from monta import letra, CB
import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
E_ = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; W = 1440; TI, TX, FO = (255, 226, 150), (240, 236, 255), (10, 30, 24)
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
    C = [(solo(q, 'Idle' if r else 'Libre', 0, r, g, 6.3 if r else 6.0, 1.04 if r else .98), t) for r, n in (('superior', 'Con armadura'), ('', 'Sin armadura')) for q, g, t in (('el', 22, n), ('el', 200, ''), ('ella', 18, ''), ('ella', 200, ''))]
    rejilla('Mau_modelo_1_Cuerpo', 'Mau egipcio', 'Él y ella, de frente y de espaldas', C, 4, 350, 560)
def cara():
    L = [('el', 'Saludo', .6, 'Saludo', ''), ('ella', 'Risa', 1.2, 'Risa', ''), ('el', 'Enojo', 1.4, 'Enojo', 'superior'), ('ella', 'Sorpresa', .5, 'Sorpresa', 'superior'), ('el', 'Tristeza', 2.0, 'Tristeza', 'superior'), ('ella', 'Carino', 1.5, 'Cariño', 'superior'), ('ella', 'Orgullo', 2.3, 'Orgullo', 'superior'), ('el', 'Baile', .55, 'Baile', ''), ('el', 'Pluma', 1.55, 'Juega con una pluma', 'superior'), ('ella', 'Escarabajo', 1.3, 'Se le posa un escarabajo', 'superior'), ('el', 'Afina', 2.5, 'Afina el arco', 'superior'), ('ella', 'Se_lame', 1.2, 'Se lava', ''), ('el', 'Sentado', 1.0, 'Se sienta como estatua', 'superior'), ('ella', 'Se_estira', 1.4, 'Se estira', ''), ('el', 'Dormido', 1.0, 'Duerme', '')]
    rejilla('Mau_modelo_2_Emociones', 'Lo que siente', 'Ocho emociones y lo que hace si lo dejas solo', [(solo(q, c, t, r, -48 if c == 'Afina' else 12 if q == 'el' else -8, 3.5 if c == 'Escarabajo' else 6.4 if c == 'Tristeza' else 5.6, 1.42 if c == 'Escarabajo' else 1.24 if c == 'Tristeza' else 1.12 if c not in ('Dormido', 'Sentado') else .75, 6), n) for q, c, t, n, r in L], 3, 460, 460)
CUANDO = dict(Tiro_rapido=.62, Flecha_perforante=.78, Disparo_cargado=1.95, Flecha_explosiva=.98, Ojo_del_halcon=1.35, Flecha_multiple=.72, Disparo_de_retirada=.60, Salto_atras=.62, Tormenta_de_flechas=1.30, Lluvia_de_flechas=3.0, Flecha_de_enredadera=1.3, Trampa_de_espinas=2.1, Flecha_de_savia=1.45, Enjambre=2.4, Halcon_companero=2.2)
def magia():
    N = [e[0] for e in ESC]; C = []
    for c, t in CUANDO.items(): e = ESC[N.index(c)]; C.append(((lambda f=e[2], t=t: f(t)), e[3](t)[1]))
    rejilla('Mau_modelo_3_Habilidades', 'Sus 15 habilidades', 'Puntería, lluvia y naturaleza, con las medidas y los tiempos del juego', C, 3, 466, 330, t=25)
def rareza():
    rejilla('Mau_modelo_4_Rarezas', 'Las cuatro rarezas', 'Los colores cambian con la rareza del equipo', [(solo(q, 'Idle', .2, r, 18 if q == 'el' else -10, 6.3, 1.06), n if q == 'el' else '') for q in ('el', 'ella') for r, n in RR], 4, 350, 520)
def juego2(q, ropa):
    """El Mau tal como queda en su archivo para el juego (aligerado), para compararlo en igualdad."""
    k = f'ej2{q}{ropa}'
    if ('m', k) not in _A: n = 'gato_mau_egipcio' + ('' if q == 'el' else '_hembra'); r = ('casco', 'armadura', 'pantalones', 'zapatos', 'arma'); _A['m', k] = Mob(f'/mnt/project-files/mau-arquero-modelo/juego/{n}/modelo.glb', malla=tuple(x + '_0' for x in ('cuerpo', 'var_entera') + (r + tuple('con_' + x for x in r) if ropa else tuple('sin_' + x for x in r))))
    return k
def comparada():
    def fila(ropa, g):
        def f():
            x = lambda k: [('Idle' if ropa else ('Libre' if 'Libre' in _A['m', k].an else 'Idle'), .3, 1)]; s_ = 1 if g < 90 else -1
            return dict(mobs=[dict(m=k(q, ropa), L=x(k(q, ropa)), x=(s_*p, 0, 0), esc=e) for k, q, p, e in ((juego2, 'el', -1.80, estudio.Actor.ALTO['el']), (coon2, 'el', -.60, 1.22), (coon2, 'ella', .62, 1.134), (juego2, 'ella', 1.80, estudio.Actor.ALTO['ella']))], cam=cam(g, 5, 8.5, (0, 1.10, 0), 24), centro=(0, 1, 0), radio=3.4)
        return f
    [k(q, r) for k in (coon2, juego2) for q in ('el', 'ella') for r in ('superior', '')]
    rejilla('Mau_modelo_5_Junto_al_Maine_Coon', 'Junto a los Maine Coon', 'Los cuatro como van en el juego. Porte propuesto: él 1,95 bloques y ella 1,85', [(fila('superior', 0), 'Con armadura'), (fila('', 0), 'Sin armadura'), (fila('', 180), 'Sin armadura, de espaldas')], 1, 1424, 660)
def pelo():
    """La prueba del pelo: los cuatro sin nada puesto, de frente y de espaldas, con la misma luz."""
    [coon2(q, '') for q in ('el', 'ella')]
    def fila(g):
        def f():
            s_ = 1 if g < 90 else -1; AL = estudio.Actor.ALTO
            return dict(quien=[dict(q=q, p=actor(q).pose('Libre', 0), ropa='', x=(s_*p, 0, 0)) for q, p in (('el', -1.66), ('ella', 1.66))], mobs=[dict(m=coon2(q, ''), L=[('Idle', .3, 1)], x=(s_*p, 0, 0), esc=e) for q, p, e in (('el', -.55, 1.22), ('ella', .58, 1.134))], cam=cam(g, 5, 8.5, (0, 1.10, 0), 22), centro=(0, 1, 0), radio=3.2)
        return f
    rejilla('Mau_pelo_nuevo', 'El pelo nuevo', 'Los dos Mau a los lados, con mechones como los del Maine Coon', [(fila(0), 'De frente'), (fila(180), 'De espaldas')], 1, 1424, 760)
def colores():
    E = [('el', 'Plata', 1, 1, 0, 0, 0, 'nada', 'liso'), ('ella', 'Bronce', 2, 2, 0, 1, 0, 'nada', 'jopo'), ('el', 'Humo', 3, 1, 0, 1, 0, 'oreja', 'jopo'), ('ella', 'Negro', 4, 1, 0, 2, 2, 'nada', 'patillas'), ('el', 'Azul', 5, 5, 0, 3, 0, 'cicatriz', 'liso'), ('ella', 'Caramelo', 6, 2, 0, 5, 0, 'oreja', 'liso'), ('el', 'Crema', 7, 3, 1, 8, 1, 'nada', 'patillas'), ('ella', 'Blanco', 8, 4, 2, 4, 0, 'nada', 'los_dos'), ('el', 'Rojizo', 9, 6, 0, 2, 0, 'las_dos', 'los_dos'), ('ella', 'Blanco con rojizo', 8, 6, 0, 9, 0, 'cicatriz', 'patillas')]
    for q in ('el', 'ella'): actor(q).elegido(dict(piel=1))
    d = lambda q, *v: lambda: dict(quien=[dict(q=q, p=actor(q).pose('Libre', 0), ropa='', tono={**dict(zip(('piel', 'tinta', 'dibujo', 'ojo', 'nariz'), v[:5])), 'formas': MV.formas(*v[5:])})], cam=cam(18 if q == 'el' else -14, 7, 6.5, (0, .90, 0), 24), centro=(0, 1, 0), radio=2.3)
    rejilla('Mau_modelo_6_Colores', 'A gusto de cada uno', '10 pelos, 9 manchas, 5 dibujos, 10 ojos, 5 narices, oreja mordida, cicatriz y mechones', [(d(q, *v), n) for q, n, *v in E], 5, 280, 430, t=22)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); carga(); T = dict(cuerpo=cuerpo, cara=cara, magia=magia, rareza=rareza, comparada=comparada, pelo=pelo, colores=colores)
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else T): T[n]()

"""laminas.py carpeta [escala] [solo,...]: las láminas del modelo, con la misma cámara, plaza y luz de la película."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import estudio, pelicula as P; from pelicula import *; from PIL import Image, ImageDraw, ImageFont; from monta import letra, CB
import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
E_ = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; W = 1440; TI, TX, FO = (255, 226, 150), (240, 236, 255), (18, 26, 52)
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
    C = [(solo(q, 'Idle' if r else 'Libre', 0, r, g, 6.5 if r else 6.0, 1.06 if r else .98), t) for r, n in (('superior', 'Con armadura'), ('', 'Sin armadura')) for q, g, t in (('el', 22, n), ('el', 200, ''), ('ella', 18, ''), ('ella', 200, ''))]
    rejilla('Angora_clerigo_1_Cuerpo', 'El Angora clérigo', 'Él y ella, de frente y de espaldas', C, 4, 350, 560)
def cara():
    L = [('el', 'Saludo', .75, 'Saludo'), ('ella', 'Risa', 1.2, 'Risa'), ('el', 'Enojo', .8, 'Enojo'), ('ella', 'Sorpresa', .5, 'Sorpresa'), ('el', 'Tristeza', 2.0, 'Tristeza'), ('ella', 'Carino', 1.5, 'Cariño'), ('el', 'Orgullo', 1.4, 'Orgullo'), ('ella', 'Baile', .75, 'Baile'), ('el', 'Polilla', 2.7, 'La polilla de su lámpara'), ('ella', 'Vueltas', 1.1, 'Da vueltas'), ('ella', 'Victoria', 1.05, 'Victoria'), ('el', 'Se_peina', 1.4, 'Se peina la cola'), ('el', 'Sentado', 1.0, 'Se sienta'), ('ella', 'Se_estira', 1.4, 'Se estira'), ('el', 'Dormido', 1.0, 'Duerme')]
    rejilla('Angora_clerigo_2_Emociones', 'Lo que siente', 'Sus emociones y lo que hace si lo dejas solo', [(solo(q, c, t, 'superior', 12 if q == 'el' else -8, 7.6 if c in ('Orgullo', 'Victoria', 'Se_estira', 'Sorpresa', 'Vueltas') else 6.4 if c == 'Tristeza' else 5.6, 1.30 if c in ('Tristeza', 'Victoria') else 1.14 if c not in ('Dormido', 'Sentado') else .76, 6), n) for q, c, t, n in L], 3, 460, 460)
CUANDO = dict(Luz_curativa=1.45, Circulo_de_luz=1.6, Bendicion=1.5, Oracion=2.2, Renacer=1.0, Escudo_de_luz=1.2, Purificar=1.0, Luz_cegadora=.62, Barrera_sagrada=1.3, Santuario=1.05, Rayo_sagrado=.66, Martillo_de_luz=.95, Chispas_santas=.75, Estrella_fugaz=1.15, Juicio=1.25)
def magia():
    N = [e[0] for e in ESC]; C = []
    for c, t in CUANDO.items(): e = ESC[N.index(c)]; C.append(((lambda f=e[2], t=t: f(t)), e[3](t)[1]))
    rejilla('Angora_clerigo_3_Habilidades', 'Sus 15 habilidades', 'Sanación, protección y luz sagrada, con las medidas y los tiempos del juego', C, 3, 466, 330, t=25)
def rareza():
    rejilla('Angora_clerigo_4_Rarezas', 'Las cuatro rarezas', 'Los colores cambian con la rareza del equipo', [(solo(q, 'Idle', .2, r, 18 if q == 'el' else -10, 6.9, 1.14), n if q == 'el' else '') for q in ('el', 'ella') for r, n in RR], 4, 350, 540)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); carga(); T = dict(cuerpo=cuerpo, cara=cara, magia=magia, rareza=rareza)
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else T): T[n]()

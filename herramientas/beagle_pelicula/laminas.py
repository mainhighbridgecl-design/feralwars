"""laminas.py carpeta [escala] [solo,...]: las láminas del modelo, con la misma cámara, plaza y luz de la película."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import estudio, pelicula as P; from pelicula import *; from PIL import Image, ImageDraw, ImageFont; from monta import letra, CB
import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
E_ = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; W = 1440; TI, TX, FO = (255, 240, 206), (244, 214, 176), (44, 24, 16)
_CEL = []
def uno(i):
    f, w, h = _CEL[i]; return Image.fromarray(cuadro(f(), int(w*E_), int(h*E_), 2)[..., :3])
def pinta(cel):
    _CEL[:] = cel
    with ProcessPoolExecutor(int(os.environ.get('PROC', '4')), mp_context=mp.get_context('fork')) as ex: return list(ex.map(uno, range(len(cel))))
def solo(q, c, t, ropa='superior', g=20, d=6.6, my=1.02, al=7, x=0, extra=()): return lambda: dict(verde=.22 if 90 < g < 270 else 1.0, quien=[dict(q=q, p=actor(q).pose(c, t), ropa=ropa)], cam=cam(g, al, d, (x, my, 0), 24), centro=(0, 1, 0), radio=2.3)
def hoja(titulo, sub, H): im = Image.new('RGB', (int(W*E_), int(H*E_)), FO); d = ImageDraw.Draw(im); d.text((int(W*E_/2), int(62*E_)), titulo, font=letra(int(76*E_), f=CB), anchor='mm', fill=TI); d.text((int(W*E_/2), int(128*E_)), sub, font=letra(int(30*E_), 'SemiBold'), anchor='mm', fill=TX); return im, d
def pon(im, d, foto, x, y, w, h, texto, t=27):
    im.paste(foto, (int(x*E_), int(y*E_))); 
    if texto: f = letra(int(t*E_), 'ExtraBold'); a = d.textlength(texto, font=f); u, v = int((x + 12)*E_), int((y + h - 14)*E_); d.rounded_rectangle((u, v - int((t + 16)*E_), u + a + int(24*E_), v), int(9*E_), fill=FO); d.text((u + int(12*E_), v - int((t/2 + 8)*E_)), texto, font=f, anchor='lm', fill=TI)
def rejilla(nombre, titulo, sub, C, col, w, h, arr=170, sep=8, t=27):
    F_ = pinta([(f, w, h) for f, _ in C]); fil = -(-len(C)//col); im, d = hoja(titulo, sub, arr + fil*(h + sep) + 12); x0 = (W - col*w - (col - 1)*sep)/2
    for i, (fo, (_, tx)) in enumerate(zip(F_, C)): pon(im, d, fo, x0 + (i % col)*(w + sep), arr + (i//col)*(h + sep), w, h, tx, t)
    im.save(f'{sys.argv[1]}/{nombre}.jpg', quality=90); print(nombre, im.size, flush=True)
def cuerpo():
    C = [(solo(q, 'Idle' if r else 'Libre', 0, r, g, 7.2 if r else 5.7, 1.14 if r else .92), t) for r, n in (('superior', 'Con armadura'), ('', 'Sin armadura')) for q, g, t in (('el', 22, n), ('el', 200, ''), ('ella', 18, ''), ('ella', 200, ''))]
    rejilla('Beagle_rastreador_1_Cuerpo', 'El Beagle rastreador', 'Él y ella, de frente y de espaldas', C, 4, 350, 560)
def cara():
    L = [('el', 'Saludo', .75, 'Saludo'), ('ella', 'Risa', 1.0, 'Risa'), ('el', 'Enojo', 1.05, 'Enojo'), ('ella', 'Sorpresa', .4, 'Sorpresa'), ('el', 'Tristeza', 2.3, 'Tristeza'), ('ella', 'Carino', 1.2, 'Cariño'), ('el', 'Orgullo', 1.35, 'Orgullo'), ('ella', 'Baile', .75, 'Baile'), ('el', 'Galleta', 2.6, 'Le rebota la galleta'), ('ella', 'Petalo', 2.7, 'Se le posa un pétalo'), ('ella', 'Victoria', .38, 'Victoria'), ('el', 'Rastrea', 1.9, 'Sigue un rastro'), ('el', 'Se_rasca', 1.8, 'Se rasca'), ('ella', 'Se_estira', 1.3, 'Se estira'), ('ella', 'Dormido', 1.0, 'Duerme de antifaz')]
    rejilla('Beagle_rastreador_2_Emociones', 'Lo que siente', 'Sus emociones y lo que hace si lo dejas solo', [(solo(q, c, t, 'superior', 12 if q == 'el' else -8, 7.2 if c in ('Orgullo', 'Victoria', 'Se_estira', 'Sorpresa', 'Rastrea') else 6.0 if c == 'Tristeza' else 5.3, 1.22 if c in ('Tristeza', 'Victoria', 'Galleta') else 1.08 if c not in ('Dormido', 'Sentado', 'Rastrea', 'Se_estira') else .72, 6), n) for q, c, t, n in L], 3, 460, 460)
CUANDO = dict(Escopetazo=.53, Rafaga=1.07, Doble=.50, Perforante=.66, Aliento=1.05, Rodilla=1.0, Plomo=1.28, Eagle=1.06, Cegadora=.90, Danza=1.55, Mira=.92, Supresion=.62, Culatazo=.50, Alto_calibre=.60, Tiro_cabeza=1.68)
def magia():
    N = [e[0] for e in ESC]; C = []
    for c, t in CUANDO.items(): e = ESC[N.index(c)]; C.append(((lambda f=e[2], t=t: f(t)), e[3](t)[1]))
    rejilla('Beagle_rastreador_3_Habilidades', 'Sus 15 habilidades', 'Escopeta, pistolas y rifle, con las medidas y los tiempos del juego', C, 3, 466, 330, t=25)
def rareza():
    rejilla('Beagle_rastreador_4_Rarezas', 'Las cuatro rarezas', 'Los colores cambian con la rareza del equipo', [(solo(q, 'Idle', .2, r, 18 if q == 'el' else -10, 6.8, 1.12), n if q == 'el' else '') for q in ('el', 'ella') for r, n in RR], 4, 350, 540)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); carga(); T = dict(cuerpo=cuerpo, cara=cara, magia=magia, rareza=rareza)
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else T): T[n]()

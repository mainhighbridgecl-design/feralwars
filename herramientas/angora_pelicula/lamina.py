"""Las láminas del Angora adentro del juego, con cuadros de lo filmado (los .avi quedan en /tmp/peli/v).
    python3 lamina.py habilidades salida.jpg      las cuarenta y cinco, una fila por rama
    python3 lamina.py vida salida.jpg             lo que siente, lo que hace solo y lo que lleva puesto"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); V = '/tmp/peli/v'; W0, H0, F = 1280, 720, 30
FONDO, TX, OR, MARCO = (24, 19, 50), (240, 238, 252), (255, 214, 126), (198, 156, 92)
def mo(t, w=600): f = ImageFont.truetype(RAIZ + '/juego/fuentes/Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
def ca(t): return ImageFont.truetype(RAIZ + '/juego/fuentes/Cardo-Bold.ttf', t)
_C = {}
def cuadros(n, S):
    """Los cuadros de esos segundos, contados desde el cuadro magenta que marca el comienzo."""
    p = subprocess.Popen(['ffmpeg', '-v', 'fatal', '-i', f'{V}/{n}.avi', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10**8); q = {}; vio = False; k = 0; o = {}; [q.setdefault(int(round(s*F)), []).append(s) for s in S]
    while len(o) < len(S):
        b = p.stdout.read(W0*H0*3)
        if len(b) < W0*H0*3: break
        c = np.frombuffer(b, np.uint8).reshape(H0, W0, 3); m = c[::60, ::60].reshape(-1, 3).mean(0)
        if m[0] > 215 and m[1] < 45 and m[2] > 215: vio = True; continue
        if vio:
            for s in q.get(k, ()): o[s] = Image.fromarray(c.copy())
            k += 1
    p.stdout.close(); p.terminate(); p.wait(); assert len(o) == len(set(S)), (n, sorted(set(S) - set(o))); return o
D = {r['id']: r for r in json.load(open(RAIZ + '/juego/datos/habilidades.json'))['razas']}
def nombre(casa, h): return next(q['nombre'] for r in D[casa]['ramas'] for q in r['habilidades'] if q['id'].endswith('__' + h))
def parte(n, h): return next(c[0] for c in json.load(open(f'/tmp/peli/e/{n}.json'))['cosas'] if c[1] in ('hab', 'tensa') and c[2] == h)
# (qué, segundos desde que se lanza, (centro x, centro y, qué parte del ancho se ve), qué hace)
HAB = [('CLÉRIGO', 'angora', [
        ('a_sana', [('luz_curativa', 0.60, (.60, .55, .74), 'Una llamita en la zarpa, y cura'), ('circulo_de_luz', 1.60, (.52, .60, .80), 'Seis velas: cura hasta la última'), ('bendicion', 0.60, (.46, .44, .86), 'Un puñado de plumas que curan'), ('oracion', 0.30, (.54, .50, .92), 'Cierra los ojos, y el cielo contesta'), ('renacer', 0.30, (.46, .48, .86), 'Unas alas levantan al caído')]),
        ('a_protege', [('escudo_de_luz', 0.90, (.54, .52, .62), 'Una burbuja recibe los golpes por él'), ('purificar', 0.60, (.58, .60, .76), 'Agua bendita: le lava lo malo'), ('luz_cegadora', 0.30, (.48, .50, .90), '¡Flash! Quedan viendo estrellas'), ('barrera_sagrada', 0.90, (.54, .52, .62), 'Seis runas: una por cada segundo'), ('santuario', 0.90, (.50, .60, .78), 'Nadie cae mientras esté adentro')]),
        ('a_castiga', [('rayo_sagrado', 0.30, (.55, .55, .92), 'Derechito desde la estrella del cayado'), ('martillo_de_luz', 0.30, (.46, .48, .84), 'Más grande que él, y aturde'), ('chispas_santas', 0.60, (.60, .62, .84), 'Salta entre tres enemigos'), ('estrella_fugaz', 0.90, (.62, .52, .90), 'Cae y se parte en estrellitas'), ('juicio', 1.20, (.55, .52, .90), 'Baja la palma, y baja el cielo entero')])]),
       ('MAGO', 'esfinge', [
        ('a_fuego', [('bola_de_fuego', 0.60, (.55, .60, .92), 'El fuego, con la izquierda'), ('muro_de_llamas', 0.60, (.50, .62, .84), 'Lo escribe con la pluma, y se prende'), ('dardo_de_fuego', 0.30, (.50, .58, .80), 'Rápido, y los deja quemándose'), ('columna_de_fuego', 1.20, (.58, .52, .92), 'Sale del suelo, debajo de ellos'), ('meteoro', 0.90, (.52, .56, .80), 'Seis, uno detrás de otro')]),
        ('a_hielo', [('lanza_de_hielo', 0.30, (.55, .55, .90), 'Con la derecha, y atraviesa a todos'), ('nova_helada', 0.90, (.52, .56, .80), 'Los que están cerca, congelados'), ('fragmentos_de_hielo', 0.30, (.52, .56, .78), 'Un abanico de esquirlas'), ('prision_de_hielo', 0.90, (.62, .58, .84), 'Lo encierra en un bloque de hielo'), ('ventisca', 1.60, (.60, .58, .86), 'Un torbellino que los congela')]),
        ('a_rayo', [('chispa', 0.40, (.55, .55, .88), 'Salta de uno a otro'), ('teletransporte', 0.40, (.42, .50, .64), 'Se deshace aquí y se arma allá'), ('descarga', 0.50, (.55, .55, .88), 'Una bola de rayos que no lo suelta'), ('campo_estatico', 0.90, (.56, .54, .92), 'Cuatro oleadas de rayos'), ('tormenta_electrica', 0.20, (.52, .60, .74), 'Ocho rayos que caen de sus nubes')])]),
       ('ARQUERO', 'mau_egipcio', [
        ('a_punteria', [('disparo_cargado', 1.90, (.52, .52, .82), 'Mientras más tensa, más fuerte'), ('flecha_perforante', 0.40, (.55, .55, .92), 'Atraviesa a toda la fila'), ('tiro_rapido', 0.40, (.52, .55, .86), 'Rápida y sin cargar'), ('flecha_explosiva', 0.60, (.58, .55, .90), 'Revienta donde cae'), ('ojo_del_halcon', 0.60, (.50, .48, .70), 'Ve como su halcón, ocho segundos')]),
        ('a_lluvia', [('flecha_multiple', 0.40, (.56, .58, .90), 'Cinco de una vez'), ('salto_atras', 0.20, (.50, .50, .84), 'Se va, y deja la flecha'), ('disparo_de_retirada', 0.40, (.50, .58, .80), 'Un abanico que los frena'), ('tormenta_de_flechas', 0.95, (.54, .55, .84), 'Cinco oleadas seguidas'), ('lluvia_de_flechas', 1.50, (.52, .58, .84), 'Llueven flechas cinco segundos')]),
        ('a_bosque', [('flecha_de_enredadera', 0.95, (.58, .58, .84), 'Lo amarra al suelo'), ('trampa_de_espinas', 1.20, (.50, .60, .72), 'La planta, y espera a que la pisen'), ('flecha_de_savia', 0.90, (.52, .55, .76), 'Esta no pega: cura a un amigo'), ('enjambre_de_escarabajos', 1.20, (.54, .60, .86), 'Pican y envenenan'), ('halcon_companero', 1.90, (.48, .56, .72), 'El dueño de la pluma, a su lado')])])]
VIDA = [('LO QUE SIENTE', [('a_emo1', 1.10, 'Se ríe'), ('a_emo1', 3.50, 'Se enoja'), ('a_emo1', 7.40, 'Triste'), ('a_emo1', 9.20, '¡Un susto!'), ('a_emo2', 2.23, 'Ronronea'), ('a_emo2', 4.80, 'Orgulloso'), ('a_emo2', 9.60, 'Baila'), ('a_corre', 1.33, 'Salta')]),
        ('CUANDO NADIE LO APURA', [('a_pluma', 4.20, 'Una pluma en la nariz'), ('a_reza', .80, 'Reza'), ('a_pez', 2.80, 'Dibuja un pez de luz'), ('a_halcon', 3.37, 'Su halcón'), ('a_lame', .85, 'Se lame'), ('a_lame', 5.30, 'Se estira'), ('a_duerme', 1.93, 'Se sienta'), ('a_duerme', 7.20, 'Y se duerme')])]
ROPA = [('CLÉRIGO', 'a_ropa'), ('MAGO', 'a_ropa_m'), ('ARQUERO', 'a_ropa_a')]; PUESTO = ('Sin nada', 'Normal', 'Superior', 'Épico', 'Legendario')
class Hoja:
    def __init__(s, tit, sub):
        s.W, s.M, s.S = 2400, 44, 16; s.o = Image.new('RGB', (s.W, 9000), FONDO); s.d = ImageDraw.Draw(s.o); s.d.text((s.W//2, s.M + 52), tit, font=ca(112), fill=OR, anchor='mm', stroke_width=5, stroke_fill=(10, 6, 30)); s.d.text((s.W//2, s.M + 136), sub, font=mo(34, 600), fill=TX, anchor='mm'); s.y = s.M + 190
    def cinta(s, t): f = ca(58); l = s.d.textlength(t, font=f); s.d.line((s.M, s.y + 36, s.W//2 - l/2 - 36, s.y + 36), fill=MARCO, width=3); s.d.line((s.W//2 + l/2 + 36, s.y + 36, s.W - s.M, s.y + 36), fill=MARCO, width=3); s.d.text((s.W//2, s.y + 36), t, font=f, fill=OR, anchor='mm'); s.y += 84
    def fila(s, L, prop=.60, tn=28, tx=20, encima=False):
        """L: [(imagen, (cx, cy, ancho), nombre, explicación)]. El texto va debajo, para no tapar nada; encima: sobre la foto."""
        n = len(L); ww = (s.W - 2*s.M - (n - 1)*s.S)//n; hh = round(ww*prop); ab = 0 if encima else 84
        for k, (im, (cx, cy, pa), nom, que) in enumerate(L):
            a = W0*pa; b = a*hh/ww
            if b > H0: b = H0; a = b*ww/hh
            l = min(max(0, cx*W0 - a/2), W0 - a); t = min(max(0, cy*H0 - b/2), H0 - b); q = im.crop((round(l), round(t), round(l + a), round(t + b))).resize((ww, hh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2)); al_ = tn + (tx + 16 if que else 0) + 74; g = np.array(q).astype(np.float32); al = np.clip((np.arange(hh) - hh + al_)/70, 0, 1)[:, None, None]**1.1*.90
            q = Image.fromarray((g*(1 - al) + np.array((20, 14, 46))*al).astype(np.uint8)) if encima else q; x0 = s.M + k*(ww + s.S); f = Image.new('RGB', (ww, hh + ab), (38, 30, 74)); f.paste(q, (0, 0)); ma = Image.new('L', f.size, 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, ww - 1, hh + ab - 1), 16, fill=255); s.o.paste(f, (x0, s.y), ma); s.d.rounded_rectangle((x0, s.y, x0 + ww - 1, s.y + hh + ab - 1), 16, outline=MARCO, width=2); y = s.y + hh + ab
            s.d.text((x0 + 16, y - (tx + 38 if que else 26)), nom, font=mo(tn, 800), fill=OR, anchor='lm')
            if que: s.d.text((x0 + 16, y - 23), que, font=mo(tx, 600), fill=TX, anchor='lm')
        s.y += hh + ab + s.S
    def guarda(s, r): o = s.o.crop((0, 0, s.W, s.y + s.M - s.S)); o.save(r, quality=88); print(o.size, os.path.getsize(r)//1024, 'KB')
def habilidades(r):
    h = Hoja('ANGORA: SUS 45 HABILIDADES', 'Quince de cada clase, filmadas adentro del juego')
    for cl, casa, R in HAB:
        h.cinta(cl)
        for n, L in R: t = [parte(n, q[0]) + q[1] for q in L]; I = cuadros(n, t); h.fila([(I[a], q[2], nombre(casa, q[0]), q[3]) for a, q in zip(t, L)])
    h.guarda(r)
def vida(r):
    h = Hoja('ANGORA: CÓMO ES', 'Lo que siente, lo que hace solo y lo que lleva puesto'); I = {}
    for _, L in VIDA:
        for n in {q[0] for q in L}: I.setdefault(n, {}).update(cuadros(n, [q[1] for q in L if q[0] == n]))
    for t, L in VIDA: h.cinta(t); h.fila([(I[n][s], (.5, .5, .74), q, '') for n, s, q in L[:4]], .60, 34, encima=True); h.fila([(I[n][s], (.5, .5, .74), q, '') for n, s, q in L[4:]], .60, 34, encima=True)
    h.cinta('LO QUE LLEVA PUESTO')
    for cl, n in ROPA: S_ = [.60 + 1.1*i for i in range(5)]; q = cuadros(n, S_); h.fila([(q[s], (.5, .5, .50), p, cl.capitalize()) for s, p in zip(S_, PUESTO)], .92, encima=True)
    h.guarda(r)
if __name__ == '__main__': dict(habilidades=habilidades, vida=vida)[sys.argv[1]](sys.argv[2])

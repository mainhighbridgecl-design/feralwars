"""La lámina de ataques del Tigre (fuego) y de la Pantera (electricidad): la ulti en grande, los otros quince con su aviso, la rabieta y cómo leerlo.

    python3 herramientas/muay_thai_lamina.py tigre|pantera [salida.jpg] [--emociones | --retrato | --desafio] [--rapido] [--solo=Clip,Clip]
Los números y los textos salen de tigre_tabla.py y pantera_tabla.py: si cambia uno ahí, la lámina se saca de nuevo y queda al día.
"""
import hashlib, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
from PIL import Image, ImageDraw
import muay_thai_pelea as MP
from lamina_personaje import letra, ORO, CLARO
from caracol_lamina import rgb_
from pantera_lamina2 import ficha
RAPIDO = '--rapido' in sys.argv; CACHE = os.environ.get('LAMINAS', '/tmp/muay_thai_laminas'); LILA = (176, 184, 220)
#            clip            avisa pega  dónde              cámara: giro, altura, distancia, foco, abertura     del aviso: lo que cambia
T_ = dict(Volado=(.50, 1.57, (-1.15, -.3, 90), 24, 0, 5.5, (0, 1.34, .80), 30), Tres_canillas=(1.25, 2.58, (-1.05, -.3, 90), 20, -1, 5.7, (0, 1.26, .50), 30), Paso_del_tigre=(.62, 1.42, (2.8, -.3, -90), -18, -1, 6.2, (0, 1.30, 2.7), 32, dict(foco=(0, .80, 1.9), d=6.9)),
          Codo_en_picada=(.92, 1.82, (-1.1, -.3, 90), 34, -3, 5.8, (0, 1.58, .95), 31, dict(foco=(0, 1.0, .8))), La_novena=(1.05, 1.80, (-.9, -.35, 90), 14, 3, 6.4, (0, 1.10, .80), 32), Clinch=(.80, 3.40, (-1.0, -.3, 90), 18, 1, 5.7, (.1, 1.10, .80), 32), Codos_que_suben=(.85, 1.72, (-.6, -.3, 90), 22, -4, 6.8, (0, 1.6, .42), 33, dict(foco=(0, .70, .3), a=10, d=6.0)),
          Puno_meteoro=(1.34, 1.97, (-2.2, -.4, 90), 20, 3, 7.2, (0, 1.5, 2.75), 34, dict(foco=(0, 2.4, 1.7), a=0, d=9.6)), Dos_llamaradas=(1.02, 2.54, (-1.9, -.3, 90), 24, 2, 6.8, (0, 1.42, 2.05), 33, dict(foco=(0, .95, 2.05))), Zarpazo_de_fuego=(1.45, 1.87, (-1.7, -.6, 90), 28, 6, 7.6, (.2, 1.25, 1.75), 35, dict(foco=(0, 1.35, 1.2), d=8.0)), Siete_punos=(1.38, 3.62, (-2.1, -.5, 90), 22, 9, 7.4, (0, 1.10, 2.0), 35, dict(a=15)),
          Molino_de_fuego=(1.30, 2.40, (-1.6, -.5, 90), 20, 5, 7.0, (0, 1.15, 1.5), 34), Juramento=(2.40, 3.66, (-.9, -.3, 90), 26, 1, 5.8, (0, 1.35, .55), 33), Cola_que_corta=(.95, 2.36, (-2.2, -.3, 90), 18, 2, 7.4, (0, 1.35, 2.35), 34, dict(foco=(0, 1.2, 1.6))), Dos_palmas=(1.0, 2.38, (-2.4, -.4, 90), 16, 9, 7.9, (0, 1.36, 2.75), 35, dict(a=15, foco=(0, .85, 2.3))), La_octava=(6.95, 7.84, (0, -2.3, 0), -70, 2, 7.2, (0, 1.5, 1.5), 34, dict(g=-24, a=9, d=8.6, foco=(.2, 1.5, 1.6))))
P_ = dict(Uno_dos=(.35, 1.24, (-.95, -.2, 90), 16, 2, 4.9, (0, 1.16, .80), 30), Canillazo=(.50, .97, (-.95, -.2, 90), 22, 0, 5.0, (0, 1.16, .82), 30), Teep=(.50, .84, (-1.25, -.2, 90), 12, 1, 5.6, (0, 1.12, .98), 31), Rodillazo_volador=(.52, 1.20, (-2.9, -.2, 90), 20, -1, 5.6, (0, 1.32, 3.1), 32, dict(foco=(0, .9, 1.8), d=6.8)),
          Codo_giratorio=(.62, 1.0, (-.95, -.2, 90), 14, 3, 4.9, (0, 1.12, .85), 30), Clinch=(.70, 1.99, (-.75, -.2, 90), 18, 2, 4.7, (0, 1.10, .70), 30), Barrida=(.80, 1.17, (-.80, -.2, 90), 14, 6, 5.6, (0, .95, .55), 30), Contragolpe=(.90, 1.44, (-.85, -.2, 90), 20, 1, 4.7, (0, 1.18, .72), 30), Rayo_alto=(.78, 1.24, (-2.3, -.2, 90), 24, 3, 7.0, (0, 1.12, 2.3), 32, dict(foco=(0, 1.0, 1.7))),
          Rayo_bajo=(.84, 1.36, (-2.3, -.2, 90), 22, 6, 7.4, (0, 1.25, 2.3), 32, dict(foco=(0, .9, 1.8))), Gancho_de_trueno=(.62, 1.0, (-1.0, -.2, 90), 16, -1, 6.6, (0, 1.75, .95), 33, dict(foco=(0, 1.0, .8), d=5.2, a=6)), Ocho_armas=(.55, 1.80, (0, 0, 90), 22, 13, 6.8, (0, .85, .5), 33), Cien_patadas=(1.12, 1.90, (-1.0, -.2, 90), 16, 1, 5.0, (0, 1.15, .85), 31), Paso_del_rayo=(.92, 1.64, (-1.9, -.3, 90), 24, 9, 7.2, (0, 1.2, 2.3), 33),
          Wai_khru=(2.20, 2.78, (-.8, -.2, 90), 20, 4, 5.6, (0, 1.15, .50), 32), Por_fin=(1.22, 4.26, (-1.55, -.2, 90), 22, 1, 5.8, (0, 1.35, 1.70), 33, dict(foco=(0, 1.25, .3), d=5.0)))
#          la ulti: (segundo, dónde, giro, altura, distancia, foco, abertura)
ULTI = dict(tigre=('Dragon_de_fuego', (0, -3.0, 0), 0, -1, [(4.10, -37, 3.5, 10.6, (.05, 1.85, 4.9), 38), (3.22, 32, -4, 4.6, (0, 1.36, .22), 34), (5.05, -56, -9, 13.6, (0, 5.4, 8.6), 38), (5.76, -43, 2, 13.0, (0, 2.2, 4.8), 38)]),
            pantera=('Dragon_de_rayo', (-2.15, -2.45, 45), 45, 1, [(4.08, 35, 3.0, 10.6, (-.05, 1.85, 4.8), 38), (3.22, -32, -3, 4.6, (0, 1.32, .22), 34), (5.05, 56, -9, 13.6, (0, 5.4, 8.6), 38), (5.74, 43, 2, 13.0, (0, 2.2, 4.8), 38)]))
IZQ = dict(tigre=('Paso_del_tigre', 'Zarpazo_de_fuego'), pantera=('Rayo_bajo', 'Ocho_armas'))          # en cuáles el recuadro del aviso va a la izquierda
QUIEN = dict(tigre=('Nv 46', 'Tigre Muay Thai', 'pelea con fuego', 'Ocho ataques a golpes, ocho de fuego y la rabieta. Los números son propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa.'),
             pantera=('Nv 34', 'Pantera Muay Thai', 'pelea con electricidad', 'Ocho ataques a golpes, ocho de electricidad y la rabieta. Los números son propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa.'))
_P = {}
def pelea(q):
    if q not in _P: _P[q] = MP.Pelea(q)
    return _P[q]
def foto(q, w, h, clip, t, W, g, a, d, fo, fv, ms, **k):
    e_ = 2 if RAPIDO else 1; ms = 6 if RAPIDO else ms; os.makedirs(CACHE, exist_ok=True); fu = hashlib.md5(b''.join(open(os.path.join(AQUI, x), 'rb').read() for x in ('pantera_luz.py', 'muay_thai_fx.py', 'muay_thai_efectos.py', 'muay_thai_ulti.py', 'muay_thai_dragon.py', 'muay_thai_pelea.py'))).hexdigest(); P = pelea(q); r = os.path.join(CACHE, hashlib.md5(repr((q, clip, t, W, g, a, d, fo, fv, w, h, ms, e_, sorted(k.items()), fu, P.guion(clip), os.path.getsize(P.ruta))).encode()).hexdigest()[:18] + '.png')
    if not os.path.exists(r): t0 = time.time(); Image.fromarray(P.foto(w//e_, h//e_, clip, t, W, g, a, d, fo, fv, muestras=ms, **k)).save(r); print(q, clip, t, round(time.time() - t0, 1), 's', flush=True)
    return Image.open(r).convert('RGB').resize((w, h), Image.LANCZOS)
def redondo(L_, x, y, w, h, im=None, r=26, color=(32, 36, 62), borde=0):
    k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), r*k, fill=255); ma = ma.resize((w, h), Image.LANCZOS)
    if borde: redondo(L_, x - borde, y - borde, w + 2*borde, h + 2*borde, None, r + borde, (236, 232, 248))
    L_.paste(color if im is None else im, (x, y), ma)
def pastilla(L_, x, y, tx, tam=21):
    f = letra(tam, 700); w = int(ImageDraw.Draw(L_).textlength(tx, font=f)) + tam + 8; h = int(tam*1.62); redondo(L_, x, y, w, h, None, h//2, (24, 27, 40)); ImageDraw.Draw(L_).text((x + w/2, y + h/2), tx, font=f, fill=CLARO, anchor='mm')
class _O:          # lo que ficha() espera
    def __init__(s, o): s.o = o
def datos(L_, TB, clip, i, x, y, w, grande=False):
    """Nombre, daño, estados, cómo se esquiva y lo demás, debajo de la foto."""
    q = TB.DE[clip]; d = ImageDraw.Draw(L_); d.text((x + 24, y + 32), f'{i}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i}', font=letra(34, 850)); tn = 34
    da = 'no pega' if not q['danio'] else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + ' × ATQ'
    while d.textlength(q['nombre'], font=letra(tn, 800)) + n + 60 + d.textlength(da, font=letra(30, 750)) > w - 40: tn -= 1
    d.text((x + 24 + n + 14, y + 32), q['nombre'], font=letra(tn, 800), fill=CLARO, anchor='lm'); d.text((x + w - 24, y + 32), da, font=letra(30, 750), fill=(255, 214, 150), anchor='rm'); F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or ([('Si termina: 25 % más rápido, 8 s', '#ffd45e')] if clip == 'Juramento' else [('Solo daño', '#cfc8dc')]); tam = 25; xx = x + 22
    if clip == 'Molino_de_fuego': F += [('Mareado: recibe 30 % más', '#ffd45e')]
    if clip == 'Wai_khru': F += [('Si termina: 20 % más rápido, 8 s', '#ffd45e')]
    while sum(d.textlength(t, font=letra(tam, 750)) + tam*1.7 + 8 for t, _ in F) > w - 44: tam -= 1
    for t, c in F: xx = ficha(_O(L_), xx, y + 64 + (25 - tam), t, c, tam) + 8
    d = ImageDraw.Draw(L_); esq = ('Córtalo: ' if clip in ('Juramento', 'Wai_khru') else 'Esquiva: ') + q['esquiva']; tam = 25
    while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
    d.text((x + 24, y + 128), esq, font=letra(tam, 550), fill=(222, 226, 244), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"el piso queda {TB.num(q['zona'])} s"] if q['zona'] else []) + ([f"queda abierto {TB.num(q['abre'])} s"] if q['abre'] else []) + ([f"con {int(q['vida']*100)} % de vida"] if q['vida'] < 1 else []); tp = 21
    while d.textlength('  ·  '.join(pie), font=letra(tp, 550)) > w - 48: tp -= 1
    d.text((x + 24, y + 160), '  ·  '.join(pie), font=letra(tp, 550), fill=LILA, anchor='lm')
def ataques(q, salida, solo=None):
    TB = __import__(q + '_tabla'); tig = q == 'tigre'; C, w, h, b = 3, 778, 438, 182; hu = 1040; filas = 5; H = 196 + hu + b + 24 + (filas + 1)*(h + b + 24) + 6; L_ = Image.new('RGB', (2400, H), (19, 22, 40)); d = ImageDraw.Draw(L_); nv, nom, sub, lin = QUIEN[q]
    d.text((32, 78), nv, font=letra(78, 900), fill=ORO, anchor='lm'); x = 32 + d.textlength(nv, font=letra(78, 900)) + 30; d.text((x, 78), nom, font=letra(78, 900), fill=CLARO, anchor='lm'); d.text((2368, 84), sub, font=letra(46, 700), fill=(255, 150, 60) if tig else (120, 200, 255), anchor='rm'); d.text((32, 158), lin, font=letra(30, 500), fill=LILA, anchor='lm')
    clip, W, gi, _, F = ULTI[q]; orden = [a['clip'] for a in TB.ATAQUES]; y = 196; redondo(L_, 20, y, 2360, hu + b)
    if not solo or clip in solo:
        t, g, a, di, fo, fv = F[0]; redondo(L_, 20, y, 2360, hu, foto(q, 2360, hu, clip, t, W, g + gi, a, di, fo, fv, 40)); iw, ih = 560, 315
        for k, ((t, g, a, di, fo, fv), tx) in enumerate(zip(F[1:], ('junta sus ocho armas', 'sube y ruge', 'y cae donde estabas'))): xi, yi = (44 if tig else 2400 - 20 - 24 - iw), y + 24 + k*(ih + 16); redondo(L_, xi, yi, iw, ih, foto(q, iw, ih, clip, t, W, g + gi, a, di, fo, fv, 40, rival=k > 0), 18, borde=4); pastilla(L_, xi + 8, yi + ih - 46, tx, 24)
        pastilla(L_, 2110 if tig else 48, y + 28, 'LA ULTI', 44); datos(L_, TB, clip, orden.index(clip) + 1, 20, y + hu, 2360)
    y0 = y + hu + b + 24; D = T_ if tig else P_; rab = 'La_octava' if tig else 'Por_fin'; otros = [c for c in orden if c not in (clip, rab)]
    for i, c in enumerate(otros + [rab]):
        ult = c == rab; x, y = 20 + (i % C)*(w + 13), y0 + (i//C)*(h + b + 24); ww = 2*w + 13 if ult else w; redondo(L_, x, y, ww, h + b)
        if solo and c not in solo: continue
        ta, tp, W, g, a, di, fo, fv, *av = D[c]; im = foto(q, ww, h, c, tp, W, g, a, di, fo, fv, 36); k = {**dict(g=g, a=a + 9, d=di*1.04, foco=(fo[0], fo[1] - .26, fo[2])), **(av[0] if av else {})}; iw, ih = 238, 134; ia = foto(q, iw*2, ih*2, c, ta, W, k['g'], k['a'], k['d'], k['foco'], fv, 36).resize((iw, ih), Image.LANCZOS)
        redondo(L_, x, y, ww, h, im); xi, yi = (x + 14 if c in IZQ[q] else x + ww - iw - 14), y + 14; redondo(L_, xi, yi, iw, ih, ia, 16, borde=4); r = TB.DE[c]; pastilla(L_, xi + 5, yi + ih - 39, 'pégale: se corta' if c in ('Juramento', 'Wai_khru') else f"avisa {TB.num(r['aviso'])} s"); datos(L_, TB, c, orden.index(c) + 1, x, y + h, ww)
        if ult: pastilla(L_, x + 16, y + 16, 'LA RABIETA', 30)
    x, y = 20 + 2*(w + 13), y0 + filas*(h + b + 24); redondo(L_, x, y, w, h + b); _leyenda(ImageDraw.Draw(L_), x, y, tig); L_.save(salida, quality=93); print(salida, L_.size, os.path.getsize(salida)//1024, 'KB')
def _leyenda(d, x, y, tig):
    d.text((x + 40, y + 54), 'Cómo leerlo', font=letra(44, 850), fill=ORO, anchor='lm'); yy = y + 124
    for c, a, t in ((('#ff9a2e', 'Lo que arde = el arma que viene', 'puño, codo, rodilla, canilla o cola') if tig else ('#5cc4ff', 'Lo que echa chispas = el arma que viene', 'puño, codo, rodilla o canilla')), ('#ff5a45', 'Rojo en el piso = por ahí pega', 'cuando se llena, cae el golpe'), ('#ffd45e', 'Aro de oro = se puede cortar', 'pégale tres veces antes de que termine'), (('#ff7a2e', 'Fuego = te deja quemado', 'te sigue quitando vida unos segundos') if tig else ('#8fd0ff', 'Corriente = te frena', 'andas más lento unos segundos')), ('#e2c48c', 'El muñeco es de prueba', 'en el juego, ahí estás tú')):
        d.ellipse((x + 40, yy - 17, x + 74, yy + 17), fill=rgb_(c)); d.text((x + 94, yy - 14), a, font=letra(28, 750), fill=CLARO, anchor='lm'); d.text((x + 94, yy + 20), t, font=letra(24, 500), fill=(206, 212, 236), anchor='lm'); yy += 80
    for t in ('Después de un golpe grande queda abierto:', 'esa es tu oportunidad.'): d.text((x + 40, yy + 2), t, font=letra(26, 550), fill=LILA, anchor='lm'); yy += 34
# ------------------------------------------------------------------ las emociones: (clip, segundo, giro, altura, distancia, foco, abertura, rótulo)
E_ = dict(pantera=[('Idle_loop', 1.70, -12, 1, 3.0, (0, 1.72, .05), 30, 'Calma. Hoy tampoco pierde'), ('Se_venda', 1.55, -18, 1, 3.1, (0, 1.56, .10), 30, 'Se venda con los dientes'), ('Cruje', 1.10, 14, 0, 3.3, (0, 1.58, .05), 30, 'Se acomoda el cuello'), ('Prueba_la_chispa', 1.80, -14, 2, 3.6, (0, 1.36, .20), 31, 'Prueba la chispa'), ('Medita', 2.20, -10, 3, 4.0, (0, 1.02, .10), 31, 'Medita, y la corriente lo rodea'),
    ('Te_vio', .62, -8, 0, 2.6, (0, 1.72, .08), 30, 'Te vio'), ('Te_vio', 2.78, 12, -4, 4.4, (0, 1.50, .05), 33, 'Y se enciende entero'), ('Saluda', 1.55, -12, 2, 3.3, (0, 1.50, .10), 30, 'Respeto: saluda siempre'), ('Te_invita', 1.20, -26, 0, 3.4, (.02, 1.50, .25), 30, 'Ven'), ('Espera', 1.60, 14, 1, 3.4, (0, 1.50, .10), 30, 'Párate. Al caído no le pega'),
    ('Sombra', 1.63, -34, -2, 4.3, (0, 1.30, .20), 32, 'Entrena solo, todas las noches'), ('Contragolpe', .95, -14, 1, 3.0, (0, 1.62, .05), 30, 'Demasiado tranquilo: es trampa'), ('Golpe', .10, -14, 1, 2.9, (0, 1.62, .08), 30, 'Le pegaste. Ni se queja'), ('Golpe_fuerte', .17, -20, 0, 3.6, (0, 1.62, .02), 30, '¡Ese sí le dolió!'), ('Golpe_fuerte', 1.28, -12, 0, 2.6, (.02, 1.64, -.34), 30, 'Se limpia... y le gustó'),
    ('Mareado_loop', .54, -14, 2, 3.1, (.02, 1.55, .08), 30, 'Mareado, pero de pie'), ('Por_fin', 1.42, -24, -3, 2.7, (0, 1.60, .10), 30, '¡Por fin! Su primera sonrisa'), ('Victoria', 2.30, -16, -8, 5.4, (0, 2.05, .10), 34, 'Ganó: el cielo le contesta'), ('Muerte', 2.86, -12, -1, 2.6, (0, 1.22, .08), 30, 'Perdió... y sonríe'), ('Muerte', 8.90, -10, 0, 3.8, (0, 1.30, .12), 33, 'Suelta su última chispa')],
  tigre=[('Idle_loop', 1.70, 14, 1, 3.8, (.10, 1.66, .05), 30, 'Espera, y no te suelta la vista'), ('Cuenta_rayas', 2.20, 12, 3, 3.9, (.04, 1.38, .15), 30, 'Siete rayas: siete caídas'), ('Cuenta_rayas', 4.10, -8, 0, 3.5, (.08, 1.80, .10), 30, 'Y ahí falta una'), ('Aprieta_soga', 1.02, 22, 0, 3.6, (.06, 1.62, .20), 30, 'Se amarra bien la soga'), ('Respira_brasas', 3.05, 34, 0, 4.0, (.04, 1.60, .45), 31, 'Respira hondo, y salen brasas'),
    ('Wai_khru', 1.36, 48, 3, 4.2, (0, 1.02, .20), 30, 'Honra a su maestro'), ('Sombra', 2.12, -14, 0, 5.0, (.10, 1.30, .20), 32, 'Entrena solo, todas las noches'), ('Te_vio', 1.24, 8, -3, 3.6, (.04, 1.58, .10), 31, 'Te escuchó llegar'), ('Te_vio', 1.98, 12, -5, 6.0, (.10, 1.70, .10), 33, 'Y se le prende el puño'), ('Saludo', 1.45, -42, 2, 3.8, (0, 1.45, .25), 30, 'Primero, el respeto'),
    ('Pega_tu', 1.18, 12, 0, 3.8, (.04, 1.52, .10), 30, 'Pega tú primero'), ('Parate', 1.42, 16, 1, 4.0, (.10, 1.42, -.10), 30, 'Párate. Al caído no le pega'), ('Impacto', .10, 8, 1, 3.5, (.06, 1.58, .05), 30, 'Lo tocaste'), ('Impacto_fuerte', .96, 10, 0, 3.6, (.02, 1.50, -.45), 30, 'Ahora te mira distinto'), ('Aturdido_loop', .54, 14, 3, 3.7, (0, .98, .25), 30, 'No está vencido: está contando'),
    ('Se_levanta', .80, 16, 0, 4.4, (0, 1.02, .20), 31, 'Siempre se levanta'), ('La_octava', 3.30, -8, -6, 6.4, (0, 1.70, .10), 34, 'A la octava, se prende entero'), ('Victoria', 3.02, 10, -5, 6.0, (.10, 1.75, .10), 33, 'Ganó otra vez'), ('Muerte', 7.72, 0, 38, 2.75, (0, 1.42, .10), 30, 'Se le llenó la que faltaba'), ('Muerte', 10.60, 0, 75, 3.5, (0, .26, -.50), 30, 'Y por primera vez, descansa')])
SIENTE = dict(pantera='lo que siente el que nunca perdió', tigre='lo que siente el que siempre se levanta')
def emociones(q, salida, solo=None):
    nv, nom, *_ = QUIEN[q]; w, h = 465, 454; L_ = Image.new('RGB', (2400, 150 + 4*(h + 13) + 7), (19, 22, 40)); d = ImageDraw.Draw(L_); d.text((32, 78), nv, font=letra(78, 900), fill=ORO, anchor='lm'); x = 32 + d.textlength(nv, font=letra(78, 900)) + 30; d.text((x, 78), nom, font=letra(78, 900), fill=CLARO, anchor='lm'); d.text((2368, 84), SIENTE[q], font=letra(44, 600), fill=LILA, anchor='rm')
    for i, (clip, t, g, a, di, fo, fv, tx) in enumerate(E_[q]):
        if solo and clip not in solo: continue
        x, y = 20 + (i % 5)*(w + 9), 150 + (i//5)*(h + 13); tam = 25; redondo(L_, x, y, w, h, foto(q, w, h, clip, t, (0, 0, 0), g, a, di, fo, fv, 44, rival=False, marcas=False))
        while ImageDraw.Draw(L_).textlength(tx, font=letra(tam, 700)) > w - 70: tam -= 1
        pastilla(L_, x + 14, y + h - 56, tx, tam)
    L_.save(salida, quality=93); print(salida, L_.size, os.path.getsize(salida)//1024, 'KB')
# ------------------------------------------------------------------ los retratos y el desafío
RETRATO = dict(tigre=('Dragon_de_fuego', 3.05, 14, -6, 3.9, (.04, 1.50, .10), 32), pantera=('Dragon_de_rayo', 2.90, -14, -6, 3.45, (0, 1.48, .10), 32))
def retrato(q, salida, solo=None): clip, t, *c = RETRATO[q]; foto(q, 1600, 1600, clip, t, (0, 0, 0), *c, 56, rival=False, marcas=False).save(salida, quality=94); print(salida)
def _dos(i, t, w, h, ms):
    """Un cuadro del video del desafío (muay_thai_video.py), sin letreros y al tamaño que haga falta."""
    e_ = 2 if RAPIDO else 1; r = os.path.join(CACHE, f'dos_{i}_{t}_{w}_{h}_{ms}_{e_}.png'); os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(r):
        import muay_thai_video as VI
        R = VI.Rodaje(i); tv = min(np.arange(0, R.largo(), 1/120), key=lambda x: abs(R.reloj(x) - t)); t0 = time.time(); Image.fromarray(VI._chico(R, tv, w//e_, h//e_, 6 if RAPIDO else ms)).save(r); print('desafío', i, t, round(time.time() - t0, 1), 's', flush=True)
    return Image.open(r).convert('RGB').resize((w, h), Image.LANCZOS)
def desafio(q, salida, solo=None):
    w, h = 778, 438; L_ = Image.new('RGB', (2400, 150 + 1240 + 14 + h + 24), (19, 22, 40)); d = ImageDraw.Draw(L_); d.text((32, 78), 'Pantera contra Tigre', font=letra(78, 900), fill=CLARO, anchor='lm'); d.text((2368, 84), 'rayo contra fuego', font=letra(46, 750), fill=(255, 196, 120), anchor='rm')
    redondo(L_, 20, 150, 2360, 1240, _dos(38, 1.60, 2360, 1240, 48)); pastilla(L_, 48, 150 + 1240 - 84, 'Si se ven, se desafían', 40)
    for k, (i, t, tx) in enumerate(((38, 4.42, 'Cada uno enciende su puño'), (38, 6.78, 'Chocan las canillas'), (40, 1.80, 'Si te metes, van los dos contra ti'))): x, y = 20 + k*(w + 13), 150 + 1240 + 14; redondo(L_, x, y, w, h, _dos(i, t, w, h, 40)); pastilla(L_, x + 16, y + h - 62, tx, 28)
    L_.save(salida, quality=93); print(salida, L_.size, os.path.getsize(salida)//1024, 'KB')
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; solo = next((q[7:].split(',') for q in sys.argv if q.startswith('--solo=')), None); que = next((k for k in ('emociones', 'retrato', 'desafio') if '--' + k in sys.argv), 'ataques')
    dict(ataques=ataques, emociones=emociones, retrato=retrato, desafio=desafio)[que](a[0], a[1] if len(a) > 1 else f'/tmp/{a[0]}_muay_thai_{que}.jpg', solo)

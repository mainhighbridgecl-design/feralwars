"""Videos de la Salamandra Malabarista, grabados DENTRO del juego (el claro frente a la Ciudadela del León, cerca de donde vive): uno con sus ataques y otro con
su personalidad. Todo va en seis por ocho a 45 compases por minuto: cada escena dura compases enteros (4/3 de segundo) y cada golpe cae en una corchea, así la
música del organillo calza sola. En el de ataques, cada letrero dice el daño, el estado que pone con su color y cuánto dura, y cómo se esquiva (malabarista_tabla.py).

Este archivo escribe el guion (.json) y los letreros; lo filma pruebas/pelicula_criatura.gd con el Godot de verdad.

    python3 herramientas/malabarista_video.py guion                                  escribe los guiones, los letreros y las texturas en SALIDA
    python3 herramientas/malabarista_video.py fotos <ataques|vida> "0@1.2,3@2.0" hoja.jpg [columnas]      cuadros sueltos, para revisar
    python3 herramientas/malabarista_video.py tira <ataques|vida> 6 hoja.jpg [escenas]                   seis cuadros de cada escena
    python3 herramientas/malabarista_video.py rueda <ataques|vida> [escenas]         filma (un archivo por escena)
    python3 herramientas/malabarista_video.py junta <ataques|vida> salida.mp4        une las escenas y les pone la música y los efectos
"""
import json, math, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import malabarista_tabla as TB
GLB = os.environ.get('MALABARISTA', os.path.join(RAIZ, 'arte3d/pruebas/malabarista/Salamandra_malabarista.glb')); REC = os.path.join(os.path.dirname(GLB), 'Recluta_de_la_malabarista.glb'); OUT = os.environ.get('SALIDA', '/tmp/malabarista_video')
C8 = TB.TIEMPO; CP = 6*C8; MONT = os.path.join(RAIZ, 'juego/fuentes/Montserrat.ttf'); W, H = 1280, 720
AT, VI = [-9, 24, 200], [-13, 21, 137]          # dónde se para (desde el punto del campamento) y hacia dónde mira
DIA, NOCHE = .22, .56

# ------------------------------------------------------------------------------ texturas de las partículas
def ruido_(g, n, oct_=4):
    o = np.zeros((n, n)); a = 1.0
    for k in range(oct_): m = 4*2**k; q = Image.fromarray((g.random((m, m))*255).astype(np.uint8)).resize((n, n), Image.BICUBIC); o += a*np.asarray(q, float)/255; a *= .55
    o -= o.min(); return o/o.max()
def atlas(ruta, n=128):
    g = np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n]; x = (x + .5)/n*2 - 1; y = (y + .5)/n*2 - 1; r = np.hypot(x, y); A = np.zeros((4*n, 4*n)); pon = lambda k, m: A.__setitem__((slice(k//4*n, (k//4 + 1)*n), slice(k % 4*n, (k % 4 + 1)*n)), np.clip(m, 0, 1)*(r < .97))
    borde = np.clip((1 - r)/.35, 0, 1)**1.2
    pon(0, np.exp(-(r/.38)**2)*np.clip(1 - r, 0, 1)**.5); pon(1, np.maximum(np.exp(-(r/.16)**2), np.maximum(np.exp(-(np.abs(x)/.028)**1.2)*np.clip(1 - np.abs(y), 0, 1)**2, np.exp(-(np.abs(y)/.028)**1.2)*np.clip(1 - np.abs(x), 0, 1)**2))); pon(2, np.clip((.78 - r)/.30, 0, 1)); pon(3, np.exp(-(y/.34)**2)*np.clip((1 - np.abs(x))/.5, 0, 1))
    for k in range(4): f = ruido_(g, n); pon(4 + k, np.clip((borde*(.35 + 1.0*f) - .30)*1.9, 0, 1)); f = ruido_(g, n, 5); pon(8 + k, np.clip((borde*(.45 + .75*f) - .22)*1.35, 0, 1))
    pon(12, np.exp(-((r - .82)/.07)**2)); Image.fromarray((A*255).astype(np.uint8)).convert('RGB').save(ruta)

# ------------------------------------------------------------------------------ letreros
FO, ORO, CLARO = (36, 24, 44), (255, 186, 64), (250, 246, 238)
def letra(t, peso): f = ImageFont.truetype(MONT, int(t)); f.set_variation_by_axes([peso]); return f
def _guarda(I, k, ruta): I.resize((I.width//k, I.height//k), Image.LANCZOS).save(ruta); return ruta
def rotulo(ruta, num, texto=None, tb=None):
    """Número y nombre; si es un ataque, su daño, una ficha por estado con su color y cómo se esquiva."""
    k = 3; p, pn = letra(27*k, 650), letra(24*k, 800); d0 = ImageDraw.Draw(Image.new('L', (4, 4))); L = lambda t, f: d0.textlength(t, font=f)
    if not tb:
        w, h = int(L(num, pn) + L(texto, p) + (62 if num else 44)*k), 48*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h//2, fill=232); I.putalpha(m); d = ImageDraw.Draw(I); d.text((22*k, h/2), num, font=pn, fill=(*ORO, 255), anchor='lm'); d.text((22*k + (L(num, pn) + 16*k if num else 0), h/2), texto, font=p, fill=(*CLARO, 255), anchor='lm'); return _guarda(I, k, ruta)
    pf, pq, pd = letra(21*k, 750), letra(20*k, 600), letra(21*k, 700); da = '' if not tb['danio'] else (f"{tb['golpes']} de " if tb['golpes'] > 1 else '') + TB.num(tb['danio']) + (f" + {TB.num(tb['extra'])}" if tb.get('extra') and tb['golpes'] == 1 else '') + ' × ATQ'; F = [(TB.texto_estado(q), TB.color(q)) for q in tb['estados']] or [('Solo daño', '#d8ccd6')]; esq = ('Córtalo: ' if tb['clip'] == 'Aplausos' else 'Esquiva: ') + tb['esquiva']
    w1 = L(num, pn) + 16*k + L(tb['nombre'], p) + (L(da, pd) + 26*k if da else 0); w2 = sum(L(t, pf) + 40*k for t, _ in F) + 9*k*(len(F) - 1); w3 = L(esq, pq); w, h = int(max(w1, w2, w3) + 46*k), 124*k; I = Image.new('RGBA', (w, h), (*FO, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22*k, fill=234); I.putalpha(m); d = ImageDraw.Draw(I); x = 22*k
    d.text((x, 25*k), num, font=pn, fill=(*ORO, 255), anchor='lm'); x += L(num, pn) + 16*k; d.text((x, 25*k), tb['nombre'], font=p, fill=(*CLARO, 255), anchor='lm'); x += L(tb['nombre'], p) + 26*k; da and d.text((x, 25*k), da, font=pd, fill=(255, 190, 150, 255), anchor='lm'); x = 20*k
    for t, c in F: c = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)); a = L(t, pf) + 40*k; d.rounded_rectangle((x, 45*k, x + a, 78*k), 16*k, fill=(*c, 255)); d.ellipse((x + 11*k, 57*k, x + 20*k, 66*k), fill=(*FO, 255)); d.text((x + 28*k, 61.5*k), t, font=pf, fill=(36, 18, 34, 255), anchor='lm'); x += a + 9*k
    d.text((22*k, 101*k), esq, font=pq, fill=(238, 230, 238, 255), anchor='lm'); return _guarda(I, k, ruta)
def titulo_(ruta, t='SALAMANDRA MALABARISTA'):
    I = Image.new('RGBA', (980, 80), (0, 0, 0, 0)); f = letra(50, 900); d = ImageDraw.Draw(I)
    for dx, dy, c in ((3, 4, (30, 14, 34, 200)), (0, 0, (*CLARO, 255))): d.text((4 + dx, 6 + dy), t, font=f, fill=c)
    I.save(ruta); return ruta

# ------------------------------------------------------------------------------ guiones. C(segundo, giro, altura, distancia, x, y, z, campo): giro 0 = de frente a ella
def C(t, g, a, d, x, y, z, fov=30, corte=0): return [round(t, 3), g, a, d, x, y, z, fov, 0, corte]
def golpes(): import malabarista_clips; return malabarista_clips.estados()
def guiones():
    G = golpes(); h = lambda c, i=0: G[c][i]; EST = [k for k in TB.ESTADOS] + ['danio']
    def A(clip, comp, *cam, **k): return dict(clip=clip, dura=round(comp*CP, 4), cam=[C(*q) for q in cam], tabla=TB.DE[clip], tiembla=k.pop('tiembla', [[t, k.pop('a', .02)] for t in G[clip][:6]]), lugar=k.pop('lugar', AT), **k)
    def E(texto, clip, comp, *cam, **k): return dict(clip=clip, dura=round(comp*CP, 4), cam=[C(*q) for q in cam], texto=texto, lugar=k.pop('lugar', VI), **k)
    ataques = [
        E('Hoy, función', 'Te_vio', 3, (0, -8, 5, 6.2, -.1, 1.35, 0), (1.9, -16, 5, 4.6, -.05, 1.50, 0), (2.1, -18, 5, 5.0, -.05, 1.55, 0), (4, -34, 6, 7.4, 0, 1.40, .6), lugar=AT, titulo=True, abre=.45, tiembla=[[h('Te_vio', 2), .02]]),
        A('Bola_caliente', 2, (0, -46, 7, 9.4, 0, 1.25, 1.7), (2.67, -58, 7, 8.8, 0, 1.15, 2.1)),
        A('Clavazo', 3, (0, -40, 6, 7.0, 0, 1.25, .6), (1.3, -52, 7, 6.0, 0, 1.05, .8), (4, -44, 7, 7.4, 0, 1.25, .6)),
        A('Cinco_al_hilo', 3, (0, -42, 7, 9.6, 0, 1.3, 1.6), (1.3, -54, 8, 9.2, 0, 1.2, 2.0), (4, -46, 7, 9.0, 0, 1.2, 1.7), a=.010),
        A('Lluvia_de_bolas', 4, (0, -40, 5, 9.6, 0, 1.6, 1.6), (1.4, -44, 4, 10.6, 0, 1.9, 1.9), (2.6, -50, 11, 10.4, 0, 1.4, 2.1), (5.33, -56, 12, 9.4, 0, 1.0, 2.1), a=.016),
        A('Clavas_que_vuelven', 3, (0, -48, 7, 8.8, 0, 1.25, 1.7), (4, -60, 8, 9.4, 0, 1.2, 1.8), a=.014),
        A('Luz_roja', 4, (0, -30, 6, 8.6, 0, 1.35, 1.4), (2.6, -44, 6, 7.6, 0, 1.35, 1.4), (3.5, -50, 6, 7.0, 0, 1.3, 1.5), (5.33, -56, 7, 8.6, 0, 1.2, 2.0), tiembla=[[h('Luz_roja'), .02], [h('Luz_roja', 1), .02]]),
        A('Malabar_con_publico', 4, (0, -46, 6, 7.4, 0, 1.3, .7), (1.3, -52, 5, 6.6, 0, 1.2, .8), (2.0, -54, 3, 8.2, 0, 1.75, .6), (3.7, -50, 4, 8.4, .1, 1.7, .5), (4.05, -48, 8, 7.0, .15, 1.0, .5), (5.33, -44, 8, 6.6, .15, 1.0, .5), tiembla=[[h('Malabar_con_publico'), .01], [h('Malabar_con_publico', 3), .035]]),
        A('Salto_por_el_aro', 3, (0, -56, 7, 9.4, 0, 1.2, 1.5), (1.5, -66, 7, 9.0, 0, 1.2, 1.9), (2.4, -72, 7, 7.8, 0, 1.15, 2.6), (4, -62, 7, 9.6, 0, 1.25, 1.6)),
        A('Aro_apretado', 3, (0, -50, 7, 8.8, 0, 1.3, 1.6), (1.3, -58, 7, 8.6, 0, 1.2, 2.0), (2.2, -60, 7, 7.4, 0, 1.0, 2.5), (4, -50, 7, 8.8, 0, 1.2, 1.7), a=.010),
        A('Ula_ula', 3, (0, -34, 14, 9.8, 0, 1.0, 0), (1.9, -44, 17, 9.4, 0, .95, 0), (4, -56, 15, 9.8, 0, .95, 0), a=.014),
        A('Trago_de_fuego', 4, (0, -30, 5, 6.6, 0, 1.45, .5), (1.2, -38, 5, 5.6, 0, 1.55, .5), (1.95, -52, 6, 7.4, 0, 1.3, 1.1), (3.0, -58, 7, 7.6, 0, 1.2, 1.3), (3.5, -44, 6, 6.6, 0, 1.4, .9), (5.33, -36, 6, 6.8, 0, 1.4, .8), a=.03),
        A('Pelotazo', 4, (0, -58, 9, 10.6, 0, 1.1, 2.0), (1.2, -64, 9, 10.4, 0, 1.1, 2.4), (1.9, -72, 11, 9.6, 0, .9, 3.6), (2.9, -66, 13, 8.6, -.1, .7, 3.2), (4.2, -58, 10, 9.4, -.4, .9, 2.0), (5.33, -52, 9, 9.6, -.2, 1.1, 1.6), a=.030),
        A('Rebote', 4, (0, -52, 8, 9.6, 0, 1.4, 1.5), (1.7, -56, 8, 9.8, 0, 1.45, 1.6), (3.2, -62, 10, 8.4, 0, 1.0, 2.4), (4.0, -58, 8, 10.0, 0, 1.7, 1.8), (5.33, -52, 8, 9.4, 0, 1.3, 1.5), a=.026),
        A('Foquitazo', 3, (0, -34, 6, 6.6, 0, 1.4, .8), (1.0, -42, 6, 6.4, 0, 1.4, 1.0), (1.7, -54, 6, 7.4, 0, 1.2, 1.4), (4, -48, 7, 7.0, 0, 1.2, 1.4), a=.02),
        A('Sombrero_prestado', 3, (0, -44, 6, 7.8, 0, 1.35, 1.2), (1.5, -54, 6, 9.0, 0, 1.5, 1.8), (2.0, -58, 7, 7.6, 0, 1.0, 2.2), (4, -50, 7, 8.4, 0, 1.2, 1.6), a=.018),
        A('Semaforazo', 3, (0, -42, 5, 7.8, 0, 1.7, .5), (1.4, -50, 4, 9.2, 0, 2.1, .7), (2.15, -56, 6, 7.4, 0, 1.4, 1.1), (4, -46, 7, 7.0, 0, 1.2, 1.0), a=.04),
        A('Aplausos', 3, (0, -28, 5, 6.6, 0, 1.4, .8), (1.3, -36, 6, 6.6, 0, 1.4, 1.1), (4, -46, 6, 7.0, 0, 1.4, 1.2), tiembla=[]),
        A('Gran_final', 8, (0, -14, 6, 7.4, 0, 1.6, 0), (2.6, -22, 7, 8.6, 0, 1.75, .2), (4.0, -30, 13, 12.0, 0, 1.5, .7), (5.6, -38, 19, 14.0, 0, 1.3, .9), (6.55, -42, 17, 13.4, 0, 1.3, .9), (7.4, -40, 12, 11.0, 0, 1.3, .9), (8.3, -28, 8, 7.6, 0, 1.5, .2), (9.2, -20, 6, 4.6, .12, 1.62, .1), (10.67, -14, 6, 4.4, .14, 1.62, .1), hora=NOCHE, claridad=.45, cierra=.6, tiembla=[[h('Gran_final'), .05]])]
    g = [3.2, 0, 200]          # el gato que la mira
    vida = [
        E('La reina del semáforo: donde lo planta, hay función', 'Idle_loop', 3, (0, 24, 5, 6.4, -.2, 1.45, 0), (2.0, 14, 5, 5.0, -.12, 1.45, 0), (4, 4, 4, 4.0, -.05, 1.60, 0), titulo=True, abre=.45, bucle=True),
        E('Sale de paseo en su pelota y le lleva el semáforo la cola', 'Camina_loop', 3, (0, 44, 6, 6.6, -.1, 1.35, 0), (4, 62, 6, 6.0, -.1, 1.35, 0), bucle=True, avanza=1.178),
        E('Con apuro, las bolas la siguen en fila', 'Corre_loop', 2, (0, 52, 6, 7.2, 0, 1.25, -.4), (2.67, 74, 7, 6.8, 0, 1.25, -.5), bucle=True, avanza=2.945),
        E('Cuando ve público, no lo puede creer', 'Te_vio', 3, (0, -34, 6, 7.6, .2, 1.35, .9), (1.2, -16, 5, 5.0, 0, 1.60, .1), (2.0, -10, 4, 4.2, 0, 1.70, 0), (2.5, -14, 5, 5.6, 0, 1.70, .1), (4, -24, 6, 6.6, .1, 1.5, .5), gato=[.35, 2.9, 188], tiembla=[[h('Te_vio', 2), .02]]),
        E('Jura que nunca se le ha caído una bola', 'Se_le_cae', 5, (0, 6, 7, 5.6, -.10, 1.35, 0), (1.0, -4, 9, 5.4, -.18, 1.15, 0), (2.4, -10, 7, 4.2, -.08, 1.50, .1), (3.8, -14, 9, 5.4, -.20, 1.10, 0), (5.0, -8, 7, 5.4, -.10, 1.35, 0), (6.67, 6, 5, 4.8, 0, 1.5, 0)),
        E('Su mejor truco termina siempre igual', 'Torre_de_bolas', 5, (0, 20, 4, 5.4, 0, 1.65, 0), (2.2, 14, 3, 5.4, 0, 2.0, 0), (3.4, 6, 2, 5.0, 0, 2.05, 0), (3.9, 4, 2, 6.8, 0, 2.2, 0), (4.8, 2, 3, 5.4, 0, 1.8, 0), (6.67, -6, 4, 4.4, 0, 1.6, 0), tiembla=[[h('Torre_de_bolas', 6), .035]]),
        E('Le da hipo... y el hipo le sale con llamas', 'Hipo_de_fuego', 5, (0, 26, 5, 4.8, 0, 1.60, .1), (2.9, 14, 5, 4.4, 0, 1.62, .15), (3.7, 6, 5, 5.2, 0, 1.75, .1), (4.4, 4, 5, 4.6, 0, 1.65, .1), (6.67, -6, 5, 4.4, 0, 1.6, 0), tiembla=[[t, .010 + .004*i] for i, t in enumerate(G['Hipo_de_fuego'][:5])]),
        E('A Foquito se le apaga la luz. Ella le presta una chispa', 'Foquito_se_apaga', 7, (0, 18, 6, 4.8, .05, 1.62, .1), (1.6, 14, 10, 3.7, -.02, 1.48, .2), (3.4, 8, 12, 3.0, -.06, 1.42, .25), (5.3, 4, 12, 2.9, -.06, 1.42, .25), (6.2, 8, 7, 4.8, 0, 1.6, .1), (7.4, 10, 5, 3.7, 0, 1.68, .1), (9.33, 14, 5, 4.0, 0, 1.62, .1)),
        E('Hace la función completa aunque el público sea de piedra', 'Publico_de_piedras', 6, (0, 36, 12, 7.8, 0, 1.0, .7), (2.2, 58, 12, 6.8, 0, .85, .8), (3.4, 116, 13, 6.0, .1, .75, .8), (5.4, 128, 13, 5.6, .1, .72, .8), (6.1, 128, 12, 5.6, .1, .75, .8), (6.12, 10, 9, 5.0, 0, 1.05, .4, 30, 1), (8.0, 4, 8, 4.8, 0, 1.1, .3), tiembla=[[t, .008] for t in G['Publico_de_piedras'][3:6]]),
        E('Pasa el sombrero. Nadie le da nada... casi nadie', 'Pasa_el_sombrero', 7, (0, 24, 7, 6.0, .1, 1.2, .1), (1.6, 18, 8, 4.8, .05, 1.0, .3), (3.6, 10, 9, 3.6, .02, 1.05, .35), (4.4, 14, 8, 3.5, .10, 1.10, .35), (6.6, 6, 7, 3.0, .02, 1.18, .3), (7.6, 10, 6, 4.8, 0, 1.3, .1), (9.33, 14, 5, 5.0, 0, 1.45, 0)),
        E('Le tiene terror a la lluvia', 'Llueve', 6, (0, 10, 5, 4.6, 0, 1.70, .05), (1.5, 6, 5, 4.4, 0, 1.75, .05), (2.6, 4, 5, 6.0, 0, 1.70, 0), (3.6, 0, 6, 4.8, 0, 1.55, .1), (5.6, -8, 6, 4.8, 0, 1.55, .1), (6.4, -10, 5, 5.6, 0, 1.6, 0), (8, -6, 5, 5.0, 0, 1.55, 0), lluvia=[1.6, 5.4]),
        E('Baila cueca, que también va en seis por ocho', 'Baila_loop', 4, (0, 26, 7, 5.6, 0, 1.05, 0), (2.7, 8, 7, 4.6, 0, 1.05, 0), (5.33, -14, 7, 5.2, 0, 1.05, 0), bucle=True),
        E('Antes de salir, se retoca la estrella', 'Se_pinta', 4, (.0, -20, 5, 4.4, 0, 1.6, .05), (2.4, -12, 5, 3.5, 0, 1.68, .1), (3.8, -10, 5, 3.5, 0, 1.68, .1), (4.4, -8, 4, 4.4, 0, 1.70, 0), (5.33, -4, 4, 4.4, 0, 1.68, 0)),
        E('Cuando no pasa nadie', 'Aburrida', 5, (0, 32, 7, 5.0, 0, 1.2, 0), (2.0, 22, 7, 4.0, 0, 1.10, .1), (3.4, 14, 5, 4.0, 0, 1.25, .15), (4.8, 10, 5, 4.4, 0, 1.35, .15), (6.67, 6, 5, 4.8, 0, 1.45, 0)),
        E('Que nadie diga que se le cayó una', 'Rabieta', 4, (0, 10, 5, 5.0, 0, 1.45, 0), (1.6, 6, 6, 4.4, 0, 1.45, 0), (3.2, 0, 5, 4.2, 0, 1.55, 0), (5.33, -8, 5, 4.4, 0, 1.55, 0), tiembla=[[t, .012] for t in G['Rabieta'][1:6]]),
        E('Se cubre con lo que tiene más a mano', 'Bloqueo', 2, (0, 30, 6, 5.4, 0, 1.25, .1), (1.1, 24, 6, 4.8, 0, 1.0, .2), (2.67, 16, 6, 5.0, 0, 1.3, .1), tiembla=[[h('Bloqueo', 1), .025]]),
        E('Si la bajan, le caen todas encima. De a una', 'Golpe_fuerte', 5, (0, 24, 6, 5.6, 0, 1.3, -.1), (.8, 20, 9, 4.6, 0, .75, -.45), (3.0, 12, 8, 4.0, 0, .80, -.50), (4.3, 10, 8, 4.6, 0, .95, -.3), (5.2, 8, 6, 5.0, 0, 1.4, 0), (6.67, 4, 5, 5.0, 0, 1.45, 0), tiembla=[[.15, .02], [h('Golpe_fuerte', 1), .03]]),
        E('Duerme abrazada a su pelota, con velador', 'Duerme_loop', 4, (0, 34, 13, 4.6, .05, .62, .1), (5.33, 14, 12, 3.6, .02, .58, .12), bucle=True, hora=NOCHE, claridad=.4),
        E('Cuando gana, tira la casa por el sombrero', 'Victoria', 6, (0, 16, 5, 5.4, 0, 1.55, 0), (1.9, 10, 5, 4.4, 0, 1.55, .1), (2.8, 6, 4, 6.6, 0, 1.95, 0), (4.8, -4, 4, 6.0, 0, 1.85, 0), (5.6, -8, 5, 4.6, 0, 1.45, 0), (8, -12, 5, 4.6, 0, 1.55, 0), tiembla=[[h('Victoria', 5), .03]]),
        E('Y se muere como en el teatro... por si cae una moneda', 'Muerte', 6, (0, 14, 6, 5.6, .1, 1.35, 0), (1.0, 12, 9, 5.8, .30, 1.0, .1), (2.4, 8, 15, 5.6, .40, .55, .2), (4.6, 6, 15, 4.6, .62, .42, .2), (5.5, 6, 15, 3.6, .90, .34, .2), (8, 4, 14, 3.2, .98, .32, .2), cierra=.6, tiembla=[[.1, .015], [h('Muerte', 1), .035]])]
    return dict(ataques=ataques, vida=vida)

def escribe():
    os.makedirs(OUT, exist_ok=True); atlas(f'{OUT}/atlas.png'); from malabarista_fx import PALABRAS, EST, COL
    car = list(PALABRAS) + [f'FxClap{i}' for i in range(8)] + [f'{p}{i}' for p, n in (('FxDuda', 3), ('FxGiro', 5), ('FxBaja', 3), ('FxCura', 5), ('FxCorazon', 5), ('FxNota', 6), ('FxZzz', 3), ('FxEstV', 12), ('FxGolpe', 6), ('FxEstrella', 6)) for i in range(n)] + ['FxBlanco']
    col = dict({f'FxEstV{i}': COL[e] for i, e in enumerate(EST)}, **{f'FxGolpe{i}': c for i, c in enumerate(('#ffc04a', '#ff8a30', '#fff0d8', '#ffc04a', '#ff4a30', '#ff8a30'))}); G = guiones(); num = 0
    for v, L in G.items():
        for i, e in enumerate(L):
            e['t0'] = e.get('t0', 0); e['hora'] = e.get('hora', DIA); tb = e.pop('tabla', None); tx = e.pop('texto', None); e['nombre'] = tb['nombre'] if tb else tx
            if tb: e['rotulo'] = rotulo(f'{OUT}/r_{v}_{i:02d}.png', f"{[q['clip'] for q in TB.ATAQUES].index(tb['clip']) + 1:02d}", tb=tb)
            elif v == 'vida': e['rotulo'] = rotulo(f'{OUT}/r_{v}_{i:02d}.png', f'{i + 1:02d}', tx)
            if e.get('titulo'): e['titulo'] = titulo_(f'{OUT}/titulo.png')
        json.dump(dict(atlas=f'{OUT}/atlas.png', rivales=3 if v == 'ataques' else 0, carteles=car, colores=col, escenas=L), open(f'{OUT}/{v}.json', 'w'), ensure_ascii=False); print(v, len(L), 'escenas', round(sum(e['dura'] for e in L), 1), 's')
VAR = lambda v: ['MUNDO=1', 'QUIEN=salamandra_lava', 'LUGAR=3', f'MODELO={GLB}', f'RIVAL={REC}', f'GUION={OUT}/{v}.json']
def godot(*a): r = subprocess.run([sys.executable, os.path.join(AQUI, 'graba_godot.py'), *a], capture_output=True, text=True); t = (r.stdout + r.stderr).strip(); return t
def hoja(v, cuales, sal, col=4, an=640):
    d = f'{OUT}/fotos'; os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; t = godot('fotos', 'pruebas/pelicula_criatura.tscn', f'{W}x{H}', *VAR(v), f'FOTOS={d}', 'CUADROS=' + ','.join(cuales)); t and print(t[-1800:]); F = sorted(os.listdir(d)); al = an*H//W; o = Image.new('RGB', (an*min(col, len(F)), al*-(-len(F)//col)))
    for i, f in enumerate(F): o.paste(Image.open(os.path.join(d, f)).convert('RGB').resize((an, al), Image.LANCZOS), (i % col*an, i//col*al)); ImageDraw.Draw(o).text((i % col*an + 8, i//col*al + 6), cuales[i], fill=(255, 255, 0))
    o.save(sal, quality=88); print(o.size)
def rueda(v, cuales=None):
    """Una escena por archivo: si algo cambia, se vuelve a filmar solo esa."""
    J = json.load(open(f'{OUT}/{v}.json')); L = cuales or range(len(J['escenas']))
    for i in L:
        avi, mp4 = f'{OUT}/{v}_{i:02d}.avi', f'{OUT}/{v}_{i:02d}.mp4'; t = godot('video', 'pruebas/pelicula_criatura.tscn', avi, f'{W}x{H}', *VAR(v), f'ESCENAS={i}'); n = round(J['escenas'][i]['dura']*30)
        q = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', avi], capture_output=True, text=True).stdout.strip().strip(','); ini = max(0, int(q) - n) if q.isdigit() else 0
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', avi, '-vf', f'select=gte(n\\,{ini}),setpts=N/30/TB', '-frames:v', str(n), '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', f'{OUT}/_{v}_{i:02d}.mp4'], check=True); os.replace(f'{OUT}/_{v}_{i:02d}.mp4', mp4); os.remove(avi); print(i, J['escenas'][i]['clip'], q, n, t[-300:], flush=True)
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == 'guion': escribe()
    elif a[0] == 'fotos': hoja(a[1], a[2].split(','), a[3], int(a[4]) if len(a) > 4 else 4)
    elif a[0] == 'tira': J = json.load(open(f'{OUT}/{a[1]}.json')); n = int(a[2]); S = [int(x) for x in a[4].split(',')] if len(a) > 4 else range(len(J['escenas'])); hoja(a[1], [f"{i}@{J['escenas'][i]['dura']*(k + .5)/n:.2f}" for i in S for k in range(n)], a[3], n, 400)
    elif a[0] == 'rueda': rueda(a[1], [int(x) for x in a[2:]] or None)
    elif a[0] == 'junta': import malabarista_sonido; malabarista_sonido.junta(a[1], a[2])

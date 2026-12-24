"""Láminas de la Salamandra Malabarista.

    python3 herramientas/malabarista_lamina.py juego              saca las fotos adentro del juego (pruebas/estatua.tscn) a /tmp/malabarista
    python3 herramientas/malabarista_lamina.py diseno [salida]    la lámina del diseño: fotos del juego y detalles de cerca
    python3 herramientas/malabarista_lamina.py ataques [salida]   los 18 ataques: cómo avisa, cómo pega, qué estado pone y cómo se esquiva (malabarista_tabla.py)
    python3 herramientas/malabarista_lamina.py emociones [salida] lo que siente
Las de ataques y emociones son fotos sacadas adentro del juego, sin letreros (antes: malabarista_video.py guion). CUALES=3,7 rehace solo esas fotos.
Por defecto en referencias/monstruos/malabarista*.jpg. MALABARISTA=/ruta.glb usa otro modelo.
"""
import json, multiprocessing as mp, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('MALABARISTA', os.path.join(RAIZ, 'arte3d/pruebas/malabarista/Salamandra_malabarista.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); JUE = '/tmp/malabarista'
LUGAR = ['MUNDO=1', 'QUIEN=salamandra_lava', 'LUGAR=3', 'SACA=-13/21', 'GIRO=137', f'MODELO={GLB}']          # un claro frente a la Ciudadela del León, cerca de donde vive
TOMAS = dict(principal=('1860x1620', ['153:5:5.3:1.25:40:0.26:0.24:Guardia_loop@0.35:1.20/0.90/235']),
             poses=('866x1080', ['155:3:5.35:1.58:40:0.0:0.0:Pose_equilibrio_loop@0:0', '146:4:4.2:1.26:40:0.05:0.05:Pose_alto_loop@0:0', '150:9:3.6:0.92:40:0.17:0.16:Pose_gorra_loop@0:0', '152:6:3.7:0.92:40:0.14:0.13:Pose_se_cayo_loop@0:0']))
def juego():
    for n, (tam, T) in TOMAS.items(): os.makedirs(f'{JUE}/{n}', exist_ok=True); subprocess.run([sys.executable, os.path.join(AQUI, 'graba_godot.py'), 'fotos', 'pruebas/estatua.tscn', tam, *LUGAR, f'FOTOS={JUE}/{n}', 'TOMAS=' + ','.join(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); print(n, len(os.listdir(f'{JUE}/{n}')))
def _foto(a): w, h, clip, t, g, al, d, f, k = a; return Foto(GLB, LUZ_JUEGO, radio=k.pop('radio', 2.0))(w, h, clip, t, g, al, d, f, **k)
def diseno(salida):
    W, H = 2400, 2560; L = Lamina(W, H, '', 'SALAMANDRA MALABARISTA', ''); d = ImageDraw.Draw(L.o); d.rectangle((0, 0, W, 134), fill=NOCHE); d.text((28, 18), 'SALAMANDRA MALABARISTA', font=letra(80, 900), fill=CLARO); d.text((2372, 66), 'la reina del semáforo · diseño nuevo, hecho desde cero', font=letra(32, 600), fill=LILA, anchor='rm')
    ju = lambda n, k: Image.open(f'{JUE}/{n}/f_{k:03d}.png').convert('RGB'); L.panel(20, 140, 1240, 1080, ju('principal', 0), 'así se ve en el juego, al lado del Maine Coon')
    q, t = 'Guardia_loop', .35; N = [n['name'] for n in Escena(GLB).nodos]; S = tuple(n for n in N if n.startswith(('Semaforo', 'Cartel', 'Luz'))); J = tuple(n for n in N if n.startswith(('Bola', 'Fuego'))); P = []
    for i, (g, al, f, tx) in enumerate(((8, 4, (.10, 1.22, 0), 'de frente'), (-90, 4, (0, 1.22, -.16), 'de perfil'), (196, 9, (.10, 1.18, 0), 'por atrás'))): P.append((1280 + i*370, 140, 360, 530, (q, t, g, al, 7.0, f, dict(sin=S)), tx))
    P += [(1280, 690, 545, 530, (q, .35, -4, 5, 1.72, (0, 1.605, .10), dict(sin=S + J)), 'se pinta antes de cada función'), (1835, 690, 545, 530, (q, .35, 14, 4, .92, (-.262, 1.335, .20), dict(sin=S, clave=30)), 'Foquito: una luciérnaga que se cree fuego')]
    for i, (g, al, di, f, tx, o, kl) in enumerate(((-10, 12, .86, (-.02, 1.765, .10), 'la única moneda que le han dado', S + J, 30), (206, 16, 1.75, (.06, 1.46, -.14), 'tres clavas encendidas en la espalda', S + J, 206 - 170), (52, 14, 2.35, (.46, 1.02, -.32), 'los aros giran en su cola', S + J, 30), (10, 2, 2.0, (-.68, 1.36, -.16), 'el semáforo avisa lo que viene', J, 35), (12, 8, 1.85, (0, .46, .05), 'camina arriba de la pelota', S, 30))): P.append((20 + i*476, 2130, 456, 410, (q, t, g, al, di, f, dict(sin=o, clave=kl)), tx))
    with mp.get_context('fork').Pool(2) as p: I = p.map(_foto, [(w, h, *a) for x, y, w, h, a, tx in P], 1)
    for im, (x, y, w, h, a, tx) in zip(I, P): L.panel(x, y, w, h, im, tx, tam=28 if w > 400 else 26)
    for i, tx in enumerate(('equilibra el semáforo en la nariz', '¡luz roja!: el que se mueve se quema', 'después de la función, pasa el sombrero', '«¿qué bola? yo no boté nada»')): L.panel(20 + i*595, 1240, 575, 717 + 153, ju('poses', i).crop((79, 0, 787, 1071)), tx, tam=28)
    L.guardar(salida)

# ------------------------------------------------------------------------------ ataques y emociones: fotos del juego
rgb = lambda c: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
def titulo(L, bajada): d = ImageDraw.Draw(L.o); d.rectangle((0, 0, L.o.width, 134), fill=NOCHE); d.text((28, 18), 'SALAMANDRA MALABARISTA', font=letra(80, 900), fill=CLARO); d.text((2372, 66), bajada, font=letra(32, 600), fill=LILA, anchor='rm'); return d
def ficha(L, x, y, tx, color, tam=25, tinta=(40, 18, 36)):
    """Pastilla de color de un estado. Devuelve dónde termina."""
    f = letra(tam, 750); w = int(ImageDraw.Draw(L.o).textlength(tx, font=f) + tam*1.7); h = int(tam*1.6); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=255); L.o.paste(rgb(color), (x, y), ma.resize((w, h), Image.LANCZOS)); ImageDraw.Draw(L.o).text((x + w/2, y + h/2 - 1), tx, font=f, fill=tinta, anchor='mm'); return x + w
def fotos(nombre, base, escenas, cuadros, tam):
    """Saca las fotos con la misma cámara de cine de los videos (pruebas/pelicula_criatura.gd), sin letreros."""
    import malabarista_video as V
    d = f'{JUE}/{nombre}'; os.makedirs(d, exist_ok=True); J = json.load(open(f'{V.OUT}/{base}.json')); J['escenas'] = [{k: v for k, v in e.items() if k not in ('rotulo', 'titulo', 'abre', 'cierra')} for e in escenas(J['escenas'])]; json.dump(J, open(f'{V.OUT}/{nombre}.json', 'w'), ensure_ascii=False); C = [int(x) for x in os.environ.get('CUALES', '').split(',') if x] or [i for i in range(len(cuadros)) if not os.path.exists(f'{d}/{i:03d}.png') or 'REHACE' in os.environ]
    if C:
        t = f'{d}/_'; os.makedirs(t, exist_ok=True); [os.remove(f'{t}/{x}') for x in os.listdir(t)]; V.godot('fotos', 'pruebas/pelicula_criatura.tscn', tam, *V.VAR(nombre), f'FOTOS={t}', 'CUADROS=' + ','.join(cuadros[i] for i in C)); [os.replace(f'{t}/{x}', f'{d}/{i:03d}.png') for i, x in zip(C, sorted(os.listdir(t)))]
    return [Image.open(f'{d}/{i:03d}.png').convert('RGB') for i in range(len(cuadros))]
# (clip, segundo en que avisa, segundo en que pega o ya puso su estado)
ATAQUES = [('Bola_caliente', .95, 1.40), ('Clavazo', 1.10, 1.80), ('Cinco_al_hilo', 1.05, 2.02), ('Lluvia_de_bolas', 1.90, 3.18), ('Clavas_que_vuelven', 1.00, 2.24), ('Luz_roja', 2.80, 3.72), ('Malabar_con_publico', .95, 2.45), ('Salto_por_el_aro', 1.55, 2.06), ('Aro_apretado', 1.05, 1.95),
           ('Ula_ula', 1.55, 2.34), ('Trago_de_fuego', 1.42, 2.45), ('Pelotazo', 1.20, 2.35), ('Rebote', 1.50, 2.52), ('Foquitazo', 1.50, 1.86), ('Sombrero_prestado', 1.40, 2.50), ('Semaforazo', 1.75, 2.32), ('Aplausos', 1.10, 2.25), ('Gran_final', 5.90, 6.90)]
# qué parte de la foto se muestra: (izquierda, arriba, ancho), en fracciones. Así la pelea se ve más de cerca que en el video
RECORTE = dict(Bola_caliente=(.12, .20, .80), Clavazo=(.10, .14, .80), Cinco_al_hilo=(.13, .18, .80), Lluvia_de_bolas=(.13, .18, .80), Clavas_que_vuelven=(.12, .19, .80), Luz_roja=(.05, .06, .84), Malabar_con_publico=(.12, .12, .80), Salto_por_el_aro=(.06, .17, .82), Aro_apretado=(.08, .16, .80),
               Ula_ula=(.10, .16, .82), Trago_de_fuego=(.08, .08, .84), Pelotazo=(.20, .16, .80), Rebote=(.14, .16, .78), Foquitazo=(.06, .08, .84), Sombrero_prestado=(.10, .16, .80), Semaforazo=(.07, .08, .84), Aplausos=(.08, .03, .86), Gran_final=(.12, .10, .82))
AVISO = dict(Pelotazo=(.12, .16, .84), Gran_final=(.08, .10, .86), Trago_de_fuego=(.14, .04, .80), Malabar_con_publico=(.17, .16, .74), Lluvia_de_bolas=(.14, .10, .80), Semaforazo=(.10, .02, .80), Foquitazo=(.14, .10, .80), Aplausos=(.14, .08, .80), Luz_roja=(.14, .06, .80))
def recorta(im, x, y, a): W, H = im.size; return im.crop((int(x*W), int(y*H), int(x*W) + int(a*W), int(y*H) + int(a*H)))
def ataques(salida):
    import malabarista_tabla as TB, malabarista_video as V
    N = [e['clip'] for e in V.guiones()['ataques']]; I = fotos('lam_ataques', 'ataques', lambda E: E, [f'{N.index(c)}@{t}' for c, a, s in ATAQUES for t in (a, s)], '1280x720'); C, w, h, b = 3, 778, 438, 182; f = (len(ATAQUES) + C - 1)//C; L = Lamina(2400, 210 + f*(h + b + 24) + 6, '', 'SALAMANDRA MALABARISTA', ''); d = titulo(L, '18 ataques · mira el semáforo: amarillo avisa, rojo pega')
    d.text((32, 164), 'Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa cada uno y cuánto tiempo te da. Cada color es un estado.', font=letra(30, 500), fill=LILA, anchor='lm')
    for i, (clip, *_r) in enumerate(ATAQUES):
        q = TB.DE[clip]; x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); av, im = I[2*i], I[2*i + 1]; k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L.o.paste((52, 36, 60), (x, y), ma.resize((w, h + b), Image.LANCZOS))
        L.panel(x, y, w, h, recorta(im, *RECORTE[clip])); iw, ih = 244, 137; L.panel(x + 14, y + h - ih - 14, iw, ih, recorta(av, *AVISO.get(clip, (.14, .13, .80))), r=16, borde=4); L.pastilla(x + 14 + 5, y + h - 14 - 39, f"avisa {TB.num(round(q['aviso'], 1))} s", 21)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(34, 800), fill=CLARO, anchor='lm')
        da = '' if not q['danio'] else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + (f" + {TB.num(q['extra'])}" if q.get('extra') and q['golpes'] == 1 else '') + ' × ATQ'; d.text((x + w - 24, y + h + 32), da, font=letra(28, 700), fill=(255, 190, 150), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [('Solo daño', '#cfc8dc')]; xx = x + 22
        for t, c in F: xx = ficha(L, xx, y + h + 64, t, c) + 8
        esq = 'Esquiva: ' + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(240, 222, 232), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"deja fuego {TB.num(q['zona'])} s"] if q.get('zona') else []); d.text((x + 24, y + h + 160), ' · '.join(pie), font=letra(22, 500), fill=LILA, anchor='lm')
    L.guardar(salida)
# (clip, segundo, texto, cámara: giro, altura, distancia, x, y, z; None = la del video en ese segundo)
EMOCIONES = [('Idle_loop', 1.1, 'Orgullosa: la reina del semáforo', (12, 5, 4.2, -.08, 1.50, 0)), ('Te_vio', .95, '¿Público? ¿De verdad?', (-6, 4, 3.3, 0, 1.66, .1)), ('Te_vio', 2.45, '¡FUNCIÓN!', (-8, 4, 5.2, 0, 1.75, 0)), ('Saludo', 1.15, 'Coqueta con el público', (4, 5, 4.2, 0, 1.55, 0)), ('Se_pinta', 3.95, 'Presumida: quedó divina', (-10, 5, 3.3, 0, 1.68, .1)),
             ('Se_le_cae', 1.12, '¡Se le cayó una!', (-8, 8, 4.7, -.28, 1.12, 0)), ('Se_le_cae', 3.30, 'Disimula: ¿qué bola?', (-10, 6, 3.4, -.05, 1.60, .1)), ('Torre_de_bolas', 3.62, 'Le pica la nariz...', (6, 2, 4.0, 0, 1.95, 0)), ('Torre_de_bolas', 3.92, '¡ACHÍS!', (4, 2, 6.2, 0, 2.05, 0)), ('Hipo_de_fuego', 1.60, 'Hipo con llamas', (14, 5, 3.6, 0, 1.66, .15)),
             ('Hipo_de_fuego', 3.62, 'Aguanta la respiración', (8, 5, 3.2, 0, 1.68, .15)), ('Hipo_de_fuego', 3.95, 'El susto que se lo quita', (4, 5, 4.4, 0, 1.80, .1)), ('Foquito_se_apaga', 2.70, 'Foquito se quedó sin luz', (10, 12, 3.0, -.04, 1.44, .22)), ('Foquito_se_apaga', 4.72, 'Le presta una chispa', (6, 12, 2.8, -.06, 1.44, .25)), ('Foquito_se_apaga', 8.10, 'Ternura: un beso', (10, 5, 3.2, 0, 1.74, .1)),
             ('Publico_de_piedras', 3.45, 'Espera el aplauso', (8, 7, 4.2, 0, 1.20, .1)), ('Pasa_el_sombrero', 3.55, 'Pena: nadie le da nada', (12, 8, 3.6, .02, 1.10, .3)), ('Pasa_el_sombrero', 5.42, 'Un beso a su moneda', (8, 6, 2.9, .02, 1.20, .3)), ('Pasa_el_sombrero', 6.80, 'La guarda para siempre', (6, 7, 3.3, .02, 1.18, .3)), ('Llueve', 1.95, 'Una gota le apagó una bola', (4, 5, 4.4, 0, 1.78, .05)),
             ('Llueve', 3.60, 'Terror a la lluvia', (2, 6, 4.4, 0, 1.55, .1)), ('Baila_loop', 1.35, 'Alegría: cueca', (10, 7, 4.4, 0, 1.05, 0)), ('Aburrida', 3.40, 'Aburrida: no pasa nadie', (14, 5, 3.4, 0, 1.15, .15)), ('Rabieta', 1.62, '¡Que no se me cayó!', (4, 5, 3.8, 0, 1.55, 0)), ('Trago_de_fuego', 1.50, 'El ají estaba bravo', (-34, 5, 4.2, 0, 1.84, .3)),
             ('Golpe_fuerte', 2.70, 'Le cayeron todas encima', (12, 8, 3.8, 0, .80, -.50)), ('Aturdido_loop', .70, 'Mareada', (8, 5, 3.8, 0, 1.50, 0)), ('Victoria', 2.95, '¡TACHÁN!', (6, 4, 5.8, 0, 1.95, 0)), ('Duerme_loop', 1.20, 'Duerme abrazada a su pelota', (20, 12, 3.4, .02, .60, .12)), ('Muerte', 6.30, 'Muerta... ¿cayó una moneda?', (6, 15, 3.5, 1.12, .34, .2))]
def emociones(salida):
    import malabarista_video as V
    def escenas(E):
        o = []
        for c, t, tx, cam in EMOCIONES:
            b = next((e for e in E if e['clip'] == c), None) or dict(next(e for e in E if e['clip'] == 'Idle_loop'), clip=c, dura=6*C8_()); o.append(dict(b, clip=c, cam=[V.C(0, *cam)], tiembla=[], gato=None)); o[-1].pop('gato')
        return o
    I = fotos('lam_emociones', 'vida', escenas, [f'{i}@{t}' for i, (c, t, *_r) in enumerate(EMOCIONES)], '720x720'); n = (len(EMOCIONES) + 4)//5; L = Lamina(2400, 140 + n*477 + 10, '', 'SALAMANDRA MALABARISTA', ''); titulo(L, 'lo que siente la reina del semáforo')
    for i, im in enumerate(I): w = 468 if i % 5 == 4 else 456; L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im, EMOCIONES[i][2], tam=26)
    L.guardar(salida)
def C8_(): import malabarista_tabla as TB; return TB.TIEMPO

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']
    if a[0] == 'juego': juego()
    elif a[0] in ('ataques', 'emociones'): globals()[a[0]](a[1] if len(a) > 1 else os.path.join(SAL, f'malabarista_{a[0]}.jpg'))
    else: diseno(a[1] if len(a) > 1 else os.path.join(SAL, 'malabarista.jpg'))

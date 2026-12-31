"""Las otras dos láminas del Tigre Muay Thai: los ataques contra el retador (con su aviso, lo que hacen y cómo se esquivan) y lo que siente.

    python3 herramientas/tigre_lamina2.py ataques|emociones [salida.jpg] [--rapido] [--solo=Clip,Clip]
Los números salen de tigre_tabla.py: si cambia uno ahí, la lámina se saca de nuevo y queda al día.
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
VIVO = os.environ.get('OCHO', '/tmp/tigre_vivo.glb'); os.environ.setdefault('TIGRE', VIVO)
import tigre_lamina as P
from tigre_lamina import *
import tigre_pelea as Q, tigre_tabla as TB, tigre_ataques as AT, tigre_clips as VI, tigre_rival as RV
from caracol_lamina import rgb_
from pantera_lamina2 import ficha
_R = {}
def _una(k, f):
    """Se arma una sola vez."""
    if k not in _R: _R[k] = f()
    return _R[k]
def _reta(): return _una('g', RV.Retador)
def foto(w, h, clip, t, W, g, a, d, foco, fov=30, ojo=(1.0, 17.5, 12.5), muestras=40, rival=True, chispa=1.0, expo=1.0, sem=5, eventos=None, haces=.10, local=True, lente=0.0, luces=(), marcas=True, frente=False, resplandor=1.0, agua=.42, moja=1.0, rayo=1.0, lejos=1.0, luzojo=1.0, calma=0.0, **luz):
    """Una foto de la pelea en el patio. W: (x, z, hacia dónde mira Ocho). g, a, d: la cámara, mirando a foco (en el lugar de Ocho). ojo: (corrido, altura, radio) del ojo de la tormenta, detrás."""
    e = escena(VIVO); w_ = Q.donde(*W); K, MA, LU, N, M = Q.arma(e, _reta(), clip, t, w_, rival=rival, chispa=chispa, eventos=eventos); fo = tuple(Q.lleva(w_, foco)) if local else foco; cm = camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=fo); oj = (180 + g + ojo[0], ojo[1], ojo[2])
    lz, am = TM.tormenta(g, oj, extra=LU + [L.farol(Q.lleva(w_, p), hx(co)*f, r) for p, co, f, r in luces], **{**dict(clave=1.08, contra=1.05), **luz}); c = _una(('cielo', oj, sem, rayo, lejos, luzojo), lambda: TM.cielo(oj, sem=sem, rayo=rayo, lejos=lejos, luz=luzojo)); ca = M[next(i for i, q in enumerate(e.nodos) if q['name'] == 'Cabeza')][:3, 3]
    return L.foto(w, h, K + lugar(frente), cm, fov=fov, luces=lz, amb=am, muestras=muestras, enfoque=d, lente=lente, cielo=c, desenfoque=1.4, luna=TM._dir(oj[0], oj[1]), haces=haces, exposicion=expo, espejo_cielo=1.35, resplandor=resplandor, vineta=.28, extra=TM.juntos(L.nubes(N + [(p, r, co, al*.8) for p, r, co, al in NIEBLA]), TM.lluvia(agua, sem=sem + int(t*30), cuerpo=(d*.55, d*1.4), moja=moja, libre=[(ca + np.array([0, .22, 0]), .42)]) if agua else None), marcas=MA if marcas else ())
#            clip                cuándo avisa y cuándo pega   dónde             cámara: giro, altura, distancia, foco, abertura
ATAQUES = [('Volado', .55, 1.55, (-1.15, -.3, 90), 24, 0, 5.5, (0, 1.34, .80), 30), ('Tres_canillas', .55, 2.58, (-1.05, -.3, 90), 20, -1, 5.7, (0, 1.26, .50), 30), ('Paso_del_tigre', .60, 1.38, (2.8, -.3, -90), -18, -3, 6.0, (0, 1.40, 2.95), 31),
           ('Codo_en_picada', .62, 1.70, (-1.1, -.3, 90), 34, -3, 5.8, (0, 1.58, .95), 31), ('La_novena', .95, 1.80, (-.9, -.35, 90), 14, 3, 6.4, (0, 1.10, .80), 32), ('Clinch', .80, 1.64, (-1.0, -.3, 90), 24, -1, 5.0, (.1, 1.18, .60), 31),
           ('Codos_que_suben', .75, 1.50, (-.6, -.3, 90), 22, -4, 6.4, (0, 1.58, .42), 32), ('Caida_del_rayo', 1.30, 1.98, (-2.2, -.4, 90), 20, 3, 6.4, (0, 1.22, 2.75), 33), ('Dos_olas', .70, 1.34, (-1.9, -.3, 90), 24, 1, 5.5, (0, 1.25, 1.75), 32),
           ('Garra_de_tormenta', 1.45, 1.87, (-1.7, -.6, 90), 28, 6, 7.2, (.2, 1.20, 1.75), 34), ('Siete_truenos', 1.10, 2.62, (-2.1, -.5, 90), 22, 9, 7.2, (0, 1.10, 2.0), 34), ('Rayas_sueltas', .95, 1.32, (-.75, -1.0, 34), 0, 0, 6.2, (.15, 1.52, 1.0), 33),
           ('Juramento', 1.10, 3.68, (-.9, -.3, 90), 26, 1, 5.4, (0, 1.30, .75), 32), ('Las_ocho', 2.10, 2.94, (-1.1, -.4, 90), 26, 16, 7.6, (0, .85, 1.35), 34), ('Cola_que_corta', 1.16, 2.42, (-2.2, -.3, 90), 18, 1, 6.8, (0, 1.42, 2.15), 33),
           ('Tigres_gemelos', .85, 1.72, (-2.4, -.4, 90), 16, 7, 6.8, (0, 1.02, 2.10), 34), ('La_octava', 2.10, 6.90, (0, -2.3, 0), -24, -4, 8.2, (.2, 2.25, 1.0), 35)]
AV = dict(Volado=dict(a=9), Paso_del_tigre=dict(foco=(0, .80, 1.9), d=6.9, a=9), Codo_en_picada=dict(a=9, foco=(0, 1.0, .8)), Caida_del_rayo=dict(foco=(0, 2.1, 1.8), d=9.6, a=4), Garra_de_tormenta=dict(foco=(0, 1.75, 1.0), a=5, d=8.6), Cola_que_corta=dict(foco=(0, 1.0, 1.6), a=8, d=7.2), Tigres_gemelos=dict(foco=(0, .8, 1.7), a=15, d=8.2), Siete_truenos=dict(a=17), Las_ocho=dict(a=21), Codos_que_suben=dict(foco=(0, .70, .3), a=11, d=6.0), La_novena=dict(a=11), Clinch=dict(a=8, foco=(0, 1.05, .7)), La_octava=dict(g=-24, a=7, d=5.6, foco=(0, .80, .6), fov=34), Juramento=dict(a=6), Rayas_sueltas=dict(a=7, foco=(.1, 1.35, 1.0)))
IZQ = ('Paso_del_tigre', 'Garra_de_tormenta', 'Las_ocho', 'Tigres_gemelos')          # en cuáles el recuadro del aviso va a la izquierda
def _guarda(clave, f):
    os.makedirs(CACHE, exist_ok=True); fu = lambda *n: hashlib.md5(b''.join(open(os.path.join(AQUI, x), 'rb').read() for x in n)).hexdigest(); gl = hashlib.md5(open(VIVO, 'rb').read()).hexdigest(); r = os.path.join(CACHE, 'x' + hashlib.md5(repr((clave, gl, fu('pantera_luz.py', 'tigre_templo.py', 'tigre_rival.py', 'tigre_pelea.py'), RAPIDO)).encode()).hexdigest()[:16] + '.png')
    if not os.path.exists(r): t = time.time(); Image.fromarray(f()).save(r); print(clave[0], clave[1:3], round(time.time() - t, 1), 's', flush=True)
    return Image.open(r).convert('RGB')
def ataques(salida, solo=None):
    C, w, h, b = 3, 778, 438, 182; e_ = 2 if RAPIDO else 1; ms = 8 if RAPIDO else 44; L_ = Lamina(2400, 210 + 6*(h + b + 24) + 6, NIVEL, TITULO, '17 ataques, y cómo esquivarlos'); d = ImageDraw.Draw(L_.o)
    d.text((32, 158), 'Ocho cuerpo a cuerpo, ocho de tormenta y una rabieta. Los números son propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa.', font=letra(30, 500), fill=LILA, anchor='lm')
    for i in range(18):
        x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L_.o.paste((32, 36, 62), (x, y), ma.resize((w, h + b), Image.LANCZOS)); d = ImageDraw.Draw(L_.o)
        if i == 17: _leyenda(d, x, y); continue
        clip, ta, tp, W, g, a, di, fo, fv = ATAQUES[i]; q = TB.DE[clip]
        if solo and clip not in solo: continue
        im = _guarda((clip, tp, W, g, a, di, fo, fv, w//e_, h//e_, ms), lambda: foto(w//e_, h//e_, clip, tp, W, g, a, di, fo, fv, muestras=ms)); c = dict(g=g, a=a + 9, d=di*1.04, foco=(fo[0], fo[1] - .26, fo[2]), fov=fv); c.update(AV.get(clip, {})); iw, ih = 238, 134; av = _guarda((clip, ta, W, sorted(c.items(), key=str), ms), lambda: foto(iw*2//e_, ih*2//e_, clip, ta, W, muestras=ms, agua=.35, **c)); L_.panel(x, y, w, h, im); xi, yi = (x + 14 if clip in IZQ else x + w - iw - 14), y + 14
        L_.panel(xi, yi, iw, ih, av, r=16, borde=4); L_.pastilla(xi + 5, yi + ih - 39, 'pégale: se corta' if clip == 'Juramento' else f"avisa {TB.num(q['aviso'])} s", 21); d = ImageDraw.Draw(L_.o)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); tn = 34
        da = 'no pega' if not q['danio'] else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + ' × ATQ'
        while d.textlength(q['nombre'], font=letra(tn, 800)) + n + 60 + d.textlength(da, font=letra(30, 750)) > w - 40: tn -= 1
        d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(tn, 800), fill=CLARO, anchor='lm'); d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 214, 150), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or ([('Si termina: 25 % más rápido, 8 s', '#ffd45e')] if clip == 'Juramento' else [('Solo daño', '#cfc8dc')]); tam = 25; xx = x + 22
        if clip == 'Rayas_sueltas': F += [('Él, sin rayas: recibe 30 % más', '#ffd45e')]
        while sum(d.textlength(t, font=letra(tam, 750)) + tam*1.7 + 8 for t, _ in F) > w - 44: tam -= 1
        for t, c in F: xx = ficha(L_, xx, y + h + 64 + (25 - tam), t, c, tam) + 8
        d = ImageDraw.Draw(L_.o); esq = ('Córtalo: ' if clip == 'Juramento' else 'Esquiva: ') + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(222, 226, 244), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"zona {TB.num(q['zona'])} s"] if q['zona'] else []) + ([f"queda abierto {TB.num(q['abre'])} s"] if q['abre'] else []) + ([f"con {int(q['vida']*100)} % de vida"] if q['vida'] < 1 else []); tp_ = 21
        while d.textlength('  ·  '.join(pie), font=letra(tp_, 550)) > w - 48: tp_ -= 1
        d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(tp_, 550), fill=LILA, anchor='lm')
    L_.guardar(salida)
def _leyenda(d, x, y):
    d.text((x + 40, y + 58), 'Cómo leerlo', font=letra(44, 850), fill=ORO, anchor='lm'); yy = y + 130
    for c, a, t in (('#ffc93c', 'Rayas encendidas = el arma que viene', 'brazo, codo, rodilla, canilla o cola'), ('#ff5a45', 'Rojo en el piso = aviso', 'cuando lo de adentro toca el borde, pega'), ('#ffb14a', 'Aro de oro = se puede cortar', 'está ocupado con la soga: pégale'), ('#6fc4ff', 'Agua = te deja mojado', 'y mojado, el rayo te duele más'), ('#e2c48c', 'El muñeco es de prueba', 'en el juego, ahí estás tú')):
        d.ellipse((x + 40, yy - 17, x + 74, yy + 17), fill=rgb_(c)); d.text((x + 94, yy - 14), a, font=letra(28, 750), fill=CLARO, anchor='lm'); d.text((x + 94, yy + 20), t, font=letra(24, 500), fill=(206, 212, 236), anchor='lm'); yy += 82
    for t in ('Después de un golpe grande queda abierto:', 'esa es tu oportunidad.'): d.text((x + 40, yy + 2), t, font=letra(26, 550), fill=LILA, anchor='lm'); yy += 34
# ------------------------------------------------------------------------------ lo que siente
F0 = (0, -.3, 0); SO = dict(rival=False, eventos=())
#             clip            segundo  dónde  cámara                                        qué siente
EMOCIONES = [('Idle_loop', 1.70, F0, 14, 1, 3.8, (.10, 1.66, .05), 30, 'Espera, y no te suelta la vista', {}), ('Bajo_la_lluvia', 1.60, F0, -16, -4, 3.7, (.04, 1.66, .05), 31, 'La lluvia lo calma', {}), ('Cuenta_rayas', 2.20, F0, 12, 3, 3.9, (.04, 1.38, .15), 30, 'Siete rayas: siete caídas', {}), ('Cuenta_rayas', 4.10, F0, -8, 0, 3.5, (.08, 1.80, .10), 30, 'Y ahí falta una', {}), ('Aprieta_soga', 1.02, F0, 22, 0, 3.6, (.06, 1.62, .20), 30, 'Se amarra bien la soga', {}),
             ('Wai_khru', 1.36, F0, 18, 3, 4.0, (.0, 1.02, .15), 30, 'Honra a su maestro', {}), ('Sombra', 2.12, F0, -14, 0, 5.0, (.10, 1.30, .20), 32, 'Entrena contra la lluvia', {}), ('Te_vio', 1.24, F0, 8, -3, 3.6, (.04, 1.58, .10), 31, 'Te escuchó llegar', {}), ('Te_vio', 1.80, F0, 12, -7, 5.6, (.10, 1.95, .10), 33, 'Y te contesta la tormenta', {}), ('Saludo', 1.45, F0, 10, 1, 3.8, (.0, 1.50, .15), 30, 'Primero, el respeto', {}),
             ('Pega_tu', 1.18, F0, 12, 0, 3.8, (.04, 1.52, .10), 30, 'Pega tú primero', {}), ('Parate', 1.42, F0, 16, 1, 4.0, (.10, 1.42, -.10), 30, 'Párate. Al caído no le pega', {}), ('Impacto', .10, F0, 8, 1, 3.5, (.06, 1.58, .05), 30, 'Lo tocaste', {}), ('Impacto_fuerte', .96, F0, 10, 0, 3.6, (.02, 1.50, -.45), 30, 'Ahora te mira distinto', {}), ('Aturdido_loop', .54, F0, 14, 3, 3.7, (.0, .98, .25), 30, 'No está vencido: está contando', {}),
             ('Se_levanta', .74, F0, 16, 0, 4.4, (.0, 1.02, .20), 31, 'Siempre se levanta', {}), ('Rayas_sueltas', 2.60, F0, 8, 0, 4.0, (.0, 1.46, .10), 31, 'Sin rayas y sin miedo', SO), ('La_octava', 3.16, F0, -8, -8, 6.6, (.0, 2.15, .10), 34, 'A la octava, la tormenta', SO), ('Muerte', 7.72, F0, 0, 38, 2.75, (.0, 1.42, .10), 30, 'Se le llenó la que faltaba', dict(agua=.25)), ('Muerte', 10.60, F0, 0, 75, 3.5, (.0, .26, -.50), 30, 'Y por primera vez, descansa', dict(agua=0))]
def emociones(salida, solo=None):
    e_ = 2 if RAPIDO else 1; ms = 8 if RAPIDO else 52; L_ = Lamina(2400, 140 + 4*477 + 10, NIVEL, TITULO, 'lo que siente el que siempre se levanta')
    for i, (clip, t, W, g, a, d, fo, fv, tx, k) in enumerate(EMOCIONES):
        if solo and clip not in solo: continue
        k = {**dict(rival=False, agua=.40), **k}; w = 468 if i % 5 == 4 else 456; im = _guarda((clip, t, W, g, a, d, fo, fv, sorted(k.items(), key=str), ms), lambda: foto(468, 457, clip, t, W, g, a, d, fo, fv, muestras=ms, **k)); im = im.resize((468, 457), Image.LANCZOS); L_.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im.crop((0, 0, w, 457)), tx, tam=26)
    L_.guardar(salida)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')] or ['ataques']; solo = next((q[7:].split(',') for q in sys.argv if q.startswith('--solo=')), None); F = dict(ataques=ataques, emociones=emociones); f = a[0]; F[f](a[1] if len(a) > 1 else f'/tmp/tigre_muay_thai_{f}.jpg', solo)

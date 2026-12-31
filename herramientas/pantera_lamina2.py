"""Las otras dos láminas de la Pantera Muay Thai: los ataques contra el retador (con su aviso, lo que hacen y cómo se esquivan) y lo que siente.

    python3 herramientas/pantera_lamina2.py ataques|emociones [salida.jpg] [--rapido] [--solo=Clip,Clip]
Los números salen de pantera_tabla.py: si cambia uno ahí, la lámina se saca de nuevo y queda al día.
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
VIVO = os.environ.get('NIN', '/tmp/nin_vivo.glb'); os.environ.setdefault('PANTERA', VIVO)
import pantera_lamina as P
from pantera_lamina import *
import pantera_pelea as Q, pantera_tabla as TB, pantera_ataques as AT, pantera_rival as RV
from caracol_lamina import rgb_
_R = {}
def _una(k, f):
    """Se arma una sola vez."""
    if k not in _R: _R[k] = f()
    return _R[k]
def _reta(): return _una('g', RV.Retador)
def foto(w, h, clip, t, W, g, a, d, foco, fov=30, corr=3, lunar=(11, 10.5), muestras=40, rival=True, fondo=.80, clave=1.25, contra=1.6, relleno=1.35, chispa=1.0, expo=1.0, sem=5, eventos=None, corona=True, pet=None, faroles=1.0, haces=.10, sueltos=(), local=True, lente=0.0, luces=(), marcas=True, abre=None, **luz):
    """Una foto de la pelea. W: (x, z, hacia dónde mira Nin). g, a, d: la cámara, mirando a foco (en el lugar de Nin)."""
    e = escena(VIVO); w_ = Q.donde(*W); K, MA, LU, N, RI = Q.arma(e, _reta(), clip, t, w_, rival=rival, chispa=chispa, eventos=eventos); lu = (180 + g + corr, *lunar); la = (1 if g > 0 else -1) if abre is None else abre; K += [_una(('ring', la), lambda: Q.abre_ring(ring(), la)), Q.pavesas(t + 3.0, ojo=camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=tuple(Q.lleva(w_, foco)) if local else foco)[0])]
    if corona: K.append(_una('co', lambda: Q.corona_en_poste(e, 'Te_vio')))
    if sueltos: K.append(S.farolitos(sueltos)); LU += [L.farol(np.array(p) + np.array([0, .24*s, 0]), hx('ff9a45')*.62*s, .15*s) for p, s, _, _ in sueltos]
    c = S.cielo(luna=lu, faroles=faroles, sem=sem).tenue(fondo); lz, am = S.noche(g, lu, clave=clave, contra=contra, relleno=relleno, extra=LU + [L.farol(Q.lleva(w_, p), hx(co)*f, r) for p, co, f, r in luces], **luz); fo = tuple(Q.lleva(w_, foco)) if local else foco
    return L.foto(w, h, K, camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=fo), fov=fov, luces=lz, amb=am, muestras=muestras, enfoque=d, lente=lente, cielo=c, desenfoque=1.6, luna=S._dir(lu[0], lu[1]), haces=haces, exposicion=expo, vineta=.26, extra=L.nubes(N) if N else None, marcas=MA if marcas else ())
D90 = (-1.25, -.25, 90)
#            clip                cuándo avisa y cuándo pega   dónde             cámara: giro, altura, distancia, foco, abertura
ATAQUES = [('Uno_dos', .50, 1.25, (-.95, -.2, 90), 16, 2, 4.9, (0, 1.16, .80), 30), ('Canillazo', .60, .99, (-.95, -.2, 90), 22, 0, 5.0, (0, 1.16, .82), 30), ('Teep', .62, .88, (-1.25, -.2, 90), 12, 1, 5.4, (0, 1.12, .78), 30),
           ('Rodillazo_volador', .50, 1.20, (-2.9, -.2, 90), 20, -1, 5.4, (0, 1.32, 3.30), 30), ('Codo_giratorio', .66, 1.02, (-.95, -.2, 90), 14, 3, 4.9, (0, 1.12, .85), 30), ('Clinch', .60, 2.00, (-.75, -.2, 90), 18, 2, 4.7, (0, 1.10, .70), 30),
           ('Barrida', .80, 1.19, (-.80, -.2, 90), 14, 6, 5.3, (0, 1.02, .55), 30), ('Contragolpe', .85, 1.44, (-.85, -.2, 90), 20, 1, 4.7, (0, 1.18, .72), 30), ('Rugido_alto', .70, 1.17, (-2.2, -.2, 90), 24, 3, 6.6, (0, 1.12, 2.45), 30),
           ('Rugido_bajo', .75, 1.44, (-2.2, -.2, 90), 22, 6, 6.9, (0, 1.20, 2.35), 30), ('Gancho_de_luna', .60, 1.16, (-1.0, -.2, 90), 16, -1, 6.3, (0, 1.62, .95), 32), ('Ocho_armas', .55, 1.80, (0, 0, 90), 22, 15, 6.6, (0, .92, .85), 30),
           ('Lluvia_de_faroles', 1.10, 2.62, (-1.7, -.3, 90), 24, 9, 6.7, (0, 1.32, 1.65), 32), ('Cinco_maestros', .72, 1.36, (-1.7, -.3, 90), 26, 9, 6.6, (0, 1.12, 1.85), 32), ('Wai_khru', .30, 1.44, (-.8, -.2, 90), 20, 4, 4.7, (0, .92, .70), 30),
           ('Ultimo_rugido', 2.52, 3.09, (-2.1, -.2, 90), 28, 5, 7.6, (0, 1.42, 2.30), 34), ('Por_fin', 1.36, 3.25, (-1.55, -.2, 90), 22, 1, 5.2, (0, 1.20, 1.70), 31)]
AV = dict(Ultimo_rugido=dict(g=26, a=18, d=7.6), Por_fin=dict(foco=(0, 1.50, .25), d=2.7, g=48, a=0), Rodillazo_volador=dict(foco=(0, .85, 1.9), d=6.9), Ocho_armas=dict(a=24, foco=(0, .55, .7)), Lluvia_de_faroles=dict(a=16), Wai_khru=dict(a=8), Contragolpe=dict(a=12))
def _guarda(clave, f):
    os.makedirs(CACHE, exist_ok=True); fu = lambda *n: hashlib.md5(b''.join(open(os.path.join(AQUI, x), 'rb').read() for x in n)).hexdigest(); gl = hashlib.md5(open(VIVO, 'rb').read()).hexdigest(); r = os.path.join(CACHE, 'x' + hashlib.md5(repr((clave, gl, fu('pantera_luz.py', 'pantera_selva.py', 'pantera_rival.py', 'pantera_pelea.py'), RAPIDO)).encode()).hexdigest()[:16] + '.png')
    if not os.path.exists(r): t = time.time(); Image.fromarray(f()).save(r); print(clave[0], clave[1:3], round(time.time() - t, 1), 's', flush=True)
    return Image.open(r).convert('RGB')
def ficha(L_, x, y, tx, color, tam=26, tinta=(30, 22, 46)):
    """Pastilla de color de un estado. Devuelve dónde termina."""
    f = letra(tam, 750); w = int(ImageDraw.Draw(L_.o).textlength(tx, font=f) + tam*1.7); h = int(tam*1.6); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=255); L_.o.paste(rgb_(color), (x, y), ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(L_.o); r = tam*.17; d.ellipse((x + tam*.62 - r, y + h/2 - r, x + tam*.62 + r, y + h/2 + r), fill=tinta); d.text((x + tam*1.08, y + h/2), tx, font=f, fill=tinta, anchor='lm'); return x + w
def ataques(salida, solo=None):
    C, w, h, b = 3, 778, 438, 182; e_ = 2 if RAPIDO else 1; ms = 8 if RAPIDO else 44; L_ = Lamina(2400, 210 + 6*(h + b + 24) + 6, NIVEL, TITULO, '17 ataques, y cómo esquivarlos'); d = ImageDraw.Draw(L_.o)
    d.text((32, 158), 'Ocho a golpes, ocho de magia y una rabieta. Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa y cuánto tiempo te da.', font=letra(30, 500), fill=LILA, anchor='lm')
    for i in range(18):
        x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L_.o.paste((40, 34, 64), (x, y), ma.resize((w, h + b), Image.LANCZOS)); d = ImageDraw.Draw(L_.o)
        if i == 17: _leyenda(d, x, y); continue
        clip, ta, tp, W, g, a, di, fo, fv = ATAQUES[i]; q = TB.DE[clip]
        if solo and clip not in solo: continue
        im = _guarda((clip, tp, W, g, a, di, fo, fv, w//e_, h//e_, ms), lambda: foto(w//e_, h//e_, clip, tp, W, g, a, di, fo, fv, muestras=ms)); c = dict(g=g, a=a + 9, d=di*1.04, foco=(fo[0], fo[1] - .26, fo[2]), fov=fv); c.update(AV.get(clip, {})); iw, ih = 238, 134; av = _guarda((clip, ta, W, sorted(c.items()), ms), lambda: foto(iw*2//e_, ih*2//e_, clip, ta, W, muestras=ms, **c)); L_.panel(x, y, w, h, im); xi, yi = (x + w - iw - 14 if clip in ('Rugido_alto', 'Lluvia_de_faroles') else x + 14), y + 14
        L_.panel(xi, yi, iw, ih, av, r=16, borde=4); L_.pastilla(xi + 5, yi + ih - 39, 'reza: medio daño' if clip == 'Wai_khru' else 'trampa' if clip == 'Contragolpe' else f"avisa {TB.num(q['aviso'])} s", 21); d = ImageDraw.Draw(L_.o)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); tn = 34
        da = (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + ' × ATQ'
        while d.textlength(q['nombre'], font=letra(tn, 800)) + n + 60 + d.textlength(da, font=letra(30, 750)) > w - 40: tn -= 1
        d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(tn, 800), fill=CLARO, anchor='lm'); d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 214, 150), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [('Solo daño', '#cfc8dc')]; tam = 25; xx = x + 22
        if clip == 'Wai_khru': F = [('Escudo: medio daño', '#ffd45e')] + F
        while sum(d.textlength(t, font=letra(tam, 750)) + tam*1.7 + 8 for t, _ in F) > w - 44: tam -= 1
        for t, c in F: xx = ficha(L_, xx, y + h + 64 + (25 - tam), t, c, tam) + 8
        d = ImageDraw.Draw(L_.o); esq = ('Córtalo: ' if clip == 'Wai_khru' else 'Esquiva: ') + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(226, 218, 240), anchor='lm'); pie = [f"llega a {TB.num(q['alcance'])} bloques", f"cada {TB.num(q['espera'])} s"] + ([f"zona {TB.num(q['zona'])} s"] if q['zona'] else []) + ([f"queda abierto {TB.num(q['abre'])} s"] if q['abre'] else []) + ([f"con {int(q['vida']*100)} % de vida"] if q['vida'] < 1 else []); tp_ = 21
        while d.textlength('  ·  '.join(pie), font=letra(tp_, 550)) > w - 48: tp_ -= 1
        d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(tp_, 550), fill=LILA, anchor='lm')
    L_.guardar(salida)
def _leyenda(d, x, y):
    d.text((x + 40, y + 58), 'Cómo leerlo', font=letra(44, 850), fill=ORO, anchor='lm'); yy = y + 130
    for c, a, t in (('#ffc93c', 'Oro en su cuerpo = el arma que viene', 'se enciende la parte que te va a pegar'), ('#ff5a45', 'Rojo en el piso = aviso', 'cuando lo de adentro toca el borde, pega'), ('#ffb14a', 'Aro de oro = no le pegues', 'está esperando que lo hagas'), ('#ff7a2a', 'Fuego = su rugido y sus faroles', 'queda ardiendo en el piso'), ('#e2c48c', 'El muñeco es de prueba', 'en el juego, ahí estás tú')):
        d.ellipse((x + 40, yy - 17, x + 74, yy + 17), fill=rgb_(c)); d.text((x + 94, yy - 14), a, font=letra(28, 750), fill=CLARO, anchor='lm'); d.text((x + 94, yy + 20), t, font=letra(24, 500), fill=(214, 206, 232), anchor='lm'); yy += 82
    for t in ('No le pega al caído ni persigue al que huye.', 'Mide, avisa y recién ahí pega.'): d.text((x + 40, yy + 2), t, font=letra(26, 550), fill=LILA, anchor='lm'); yy += 34
# ------------------------------------------------------------------------------ lo que siente
F0 = (0, 0, 0)
#             clip            segundo  dónde  cámara                                        qué siente
EMOCIONES = [('Idle_loop', 1.70, F0, -12, 1, 3.0, (0, 1.72, .05), 30, 'Calma. Hoy tampoco pierde', {}), ('Cuenta_faroles', 1.30, F0, -30, -6, 3.9, (.05, 1.70, .0), 30, 'Cuenta sus faroles: van mil', {}), ('Cuenta_faroles', 3.05, F0, -14, 3, 3.7, (0, 1.30, .05), 30, 'Y te mira: falta uno', {}), ('Medita', 1.63, F0, -10, 2, 2.9, (0, 1.05, .10), 30, 'Medita, aunque lo molesten', {}), ('Medita', 4.75, F0, -10, 2, 3.1, (.05, 1.12, .10), 30, 'La atrapó sin mirar. La suelta', {}),
             ('Se_venda', 1.55, F0, -18, 1, 3.1, (.0, 1.56, .10), 30, 'Se venda con los dientes', {}), ('Te_vio', .62, F0, -8, 0, 2.6, (0, 1.72, .08), 30, 'Te vio', {}), ('Te_vio', 2.24, F0, 10, 0, 4.3, (.42, 1.86, -.2), 32, 'Tira la corona sin mirar', dict(corona=False, abre=0)), ('Saluda', 1.55, F0, -12, 2, 3.3, (0, 1.50, .10), 30, 'Respeto: saluda siempre', {}), ('Te_invita', 1.20, F0, -26, 0, 3.4, (.02, 1.50, .25), 30, 'Ven', {}),
             ('Contragolpe', .95, F0, -14, 1, 3.0, (0, 1.62, .05), 30, 'Demasiado tranquilo: es trampa', dict(rival=False, eventos=())), ('Golpe', .10, F0, -14, 1, 2.9, (0, 1.62, .08), 30, 'Le pegaste. Ni se queja', dict(corona=True)), ('Golpe_fuerte', .17, F0, -20, 0, 3.6, (0, 1.62, .02), 30, '¡Ese sí le dolió!', {}), ('Golpe_fuerte', 1.28, F0, -12, 0, 2.6, (.02, 1.64, -.34), 30, 'Se limpia... y le gustó', {}), ('Mareado_loop', .54, F0, -14, 2, 3.1, (.02, 1.55, .08), 30, 'Mareado, pero de pie', {}),
             ('Por_fin', 1.42, F0, -24, -3, 2.7, (0, 1.60, .10), 30, '¡Por fin! Su primera sonrisa', dict(rival=False, eventos=())), ('Ultimo_rugido', 3.72, F0, -62, -3, 3.0, (0, 1.42, .40), 30, 'Cuando lo da todo', dict(rival=False, eventos=())), ('Victoria', 3.05, F0, -16, -4, 3.9, (0, 1.78, .15), 31, 'Ganó: suelta tu farol', {}), ('Muerte', 2.86, F0, -12, -1, 2.6, (0, 1.22, .08), 30, 'Perdió... y sonríe', {}), ('Muerte', 10.35, F0, -10, 0, 3.3, (0, .98, .12), 31, 'Ni vencido se cae', {})]
def emociones(salida, solo=None):
    e_ = 2 if RAPIDO else 1; ms = 8 if RAPIDO else 52; L_ = Lamina(2400, 140 + 4*477 + 10, NIVEL, TITULO, 'lo que siente el que nunca perdió')
    for i, (clip, t, W, g, a, d, fo, fv, tx, k) in enumerate(EMOCIONES):
        if solo and clip not in solo: continue
        k = {**dict(rival=False, corr=(4 if i % 2 else -5), lunar=(13, 10)), **k}; w = 468 if i % 5 == 4 else 456; im = _guarda((clip, t, W, g, a, d, fo, fv, sorted(k.items()), ms), lambda: foto(468//e_*(1 if RAPIDO else 1), 457//e_, clip, t, W, g, a, d, fo, fv, muestras=ms, **k)); im = im.resize((468, 457), Image.LANCZOS); L_.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im.crop((0, 0, w, 457)), tx, tam=26)
    L_.guardar(salida)
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')] or ['ataques']; solo = next((q[7:].split(',') for q in sys.argv if q.startswith('--solo=')), None); F = dict(ataques=ataques, emociones=emociones); f = a[0]; F[f](a[1] if len(a) > 1 else f'/tmp/pantera_muay_thai_{f}.jpg', solo)

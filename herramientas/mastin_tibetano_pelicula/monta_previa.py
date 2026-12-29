"""Une el video que explica cómo se jugaría el Chamán nuevo: las escenas de escenas_previa.py, con los botones que toca, la suma de elementos y el tótem que se va encendiendo.

    python3 monta_previa.py salida.mp4 [crf] [--foto=escena:segundo salida.jpg: un cuadro suelto, para mirar los textos]
Antes: escenas_previa.py, filmar, e iconos_previa.py."""
import json, math, os, subprocess, sys, wave
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); W, H, F = 1280, 720, 30; V, ICO, MUS = '/tmp/peli/v', '/tmp/peli/ico', RAIZ + '/juego/audio/musica/'
ORO, BLANCO, CREMA, NOCHE = (255, 206, 92), (255, 255, 255), (255, 240, 214), (22, 26, 48)
COL = dict(agua=(56, 160, 255), rayo=(255, 208, 40), fuego=(255, 112, 32), tierra=(196, 126, 58), sombra=(214, 70, 190)); NOM = dict(agua='AGUA', rayo='RAYO', fuego='FUEGO', tierra='TIERRA')
def letra(t, w=800): f = ImageFont.truetype(RAIZ + '/juego/fuentes/Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
def e(n): return json.load(open(f'/tmp/peli/e/{n}.json'))

# ------------------------------------------------------------------ dibujos (todos en RGBA, al doble y reducidos)
def lienzo(w, h): im = Image.new('RGBA', (w*2, h*2)); return im, ImageDraw.Draw(im)
def chico(im): return im.resize((im.width//2, im.height//2), Image.LANCZOS)
def con_sombra(im, r=5, a=.75):
    o = Image.new('RGBA', im.size); s = Image.new('RGBA', im.size, (14, 10, 24, 255)); s.putalpha(im.split()[3].filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v*1.5)*a))); o.alpha_composite(s); o.alpha_composite(im); return o
def simbolo(q, L=92):
    """El signo de cada elemento, en su redondel."""
    im, d = lienzo(L, L); s = L*2; c = COL[q]; d.ellipse((4, 4, s - 5, s - 5), fill=(*[int(x*.30 + 12) for x in c], 245), outline=(*c, 255), width=9); k = lambda P: [(s*x, s*y) for x, y in P]
    if q == 'agua': d.ellipse(k([(.30, .40), (.70, .80)]) and (s*.29, s*.38, s*.71, s*.80), fill=(*c, 255)); d.polygon(k([(.50, .15), (.685, .50), (.315, .50)]), fill=(*c, 255)); d.ellipse((s*.38, s*.54, s*.48, s*.68), fill=(220, 244, 255, 255))
    if q == 'rayo': d.polygon(k([(.58, .13), (.27, .55), (.47, .55), (.40, .87), (.74, .42), (.53, .42)]), fill=(*c, 255))
    if q == 'fuego':
        d.polygon(k([(.52, .12), (.60, .30), (.70, .38), (.76, .56), (.70, .74), (.56, .85), (.42, .85), (.29, .74), (.24, .56), (.31, .40), (.38, .50), (.42, .30)]), fill=(*c, 255)); d.polygon(k([(.51, .46), (.60, .62), (.58, .76), (.50, .81), (.41, .76), (.39, .64)]), fill=(255, 224, 120, 255))
    if q == 'tierra': d.polygon(k([(.14, .76), (.40, .26), (.52, .46), (.62, .34), (.87, .76)]), fill=(*c, 255)); d.polygon(k([(.40, .26), (.49, .42), (.42, .48), (.34, .43), (.31, .43)]), fill=(255, 240, 214, 255))
    return chico(im)
def icono(n, L): return Image.fromarray(cv2.cvtColor(cv2.imread(f'{ICO}/{n}.png', -1), cv2.COLOR_BGRA2RGBA)).resize((L, L), Image.LANCZOS)
R_B = 54
def boton(ic, el, prendido):
    L = R_B*2 + 28; im, d = lienzo(L, L); c = COL[el]; s = L*2; m = 26; d.ellipse((m, m, s - m, s - m), fill=(*([int(x*.45 + 20) for x in c] if prendido else NOCHE), 235), outline=(*(c if not prendido else (255, 255, 255)), 255), width=11); im = chico(im); q = 74 if not ic.startswith('totem') else 84; im.alpha_composite(icono(ic, q), ((L - q)//2, (L - q)//2))
    if ic == 'totem': im.alpha_composite(simbolo(el, 40), (L - 50, L - 52))
    return con_sombra(im, 6, .6)
def mano():
    im, d = lienzo(96, 120); B, O = (255, 255, 255, 255), (30, 26, 48, 255)
    for g, c in ((7, O), (0, B)):
        d.rounded_rectangle((66 - g, 10 - g, 102 + g, 150 + g), 20 + g, fill=c); d.rounded_rectangle((46 - g, 104 - g, 158 + g, 214 + g), 34 + g, fill=c)
        for i in range(3): d.rounded_rectangle((98 + 21*i - g, 92 + 5*i - g, 126 + 21*i + g, 150 + g), 15 + g, fill=c)
        d.rounded_rectangle((18 - g, 116 - g, 74 + g, 152 + g), 18 + g, fill=c)
    for i in range(3): d.line((98 + 21*i, 112, 98 + 21*i, 148), fill=(170, 170, 190, 255), width=4)
    return con_sombra(chico(im).rotate(-18, Image.BICUBIC, expand=True), 4, .5)
def texto(t, tam, col=BLANCO, w=800, sep=0, borde=3):
    f = letra(tam, w); an = int(sum(f.getlength(c) + sep for c in t) if sep else f.getlength(t)) + 28; im = Image.new('RGBA', (an, int(tam*1.5) + 16)); d = ImageDraw.Draw(im); x = 14
    for c in (t if sep else [t]): d.text((x, 8), c, font=f, fill=(*col, 255), stroke_width=borde, stroke_fill=(26, 18, 40, 255)); x += f.getlength(c) + sep
    return con_sombra(im, 5, .8)
def suma(a, b, nombre, que):
    """AGUA + RAYO = CORRIENTE, y qué hace."""
    A, B = simbolo(a, 104), simbolo(b, 104); N = texto(nombre, 62, ORO, 900); Q = texto(que, 30, CREMA, 700); mas, ig = texto('+', 62, BLANCO, 900), texto('=', 62, BLANCO, 900); la, lb = texto(NOM[a], 21, BLANCO, 800), texto(NOM[b], 21, BLANCO, 800); an = 104 + mas.width + 104 + ig.width + N.width; w = max(an, Q.width) + 24; im = Image.new('RGBA', (w, 210)); x = (w - an)//2
    im.alpha_composite(A, (x, 4)); im.alpha_composite(la, (x + 52 - la.width//2, 104)); x += 104; im.alpha_composite(mas, (x, 6)); x += mas.width; im.alpha_composite(B, (x, 4)); im.alpha_composite(lb, (x + 52 - lb.width//2, 104)); x += 104; im.alpha_composite(ig, (x, 6)); x += ig.width; im.alpha_composite(N, (x, 4)); im.alpha_composite(Q, ((w - Q.width)//2, 148)); return im
def cartel(num, t, sub=''):
    T = texto(t, 40, BLANCO, 900); S = texto(sub, 27, CREMA, 700) if sub else None; x0 = 66 if num else 0; im = Image.new('RGBA', (x0 + max(T.width, S.width if S else 0) + 10, 128))
    if num: c, d = lienzo(62, 62); d.ellipse((4, 4, 119, 119), fill=(*ORO, 255), outline=(26, 18, 40, 255), width=7); d.text((62, 60), num, font=letra(68, 900), fill=(40, 26, 20, 255), anchor='mm'); im.alpha_composite(con_sombra(chico(c), 4, .6), (0, 4))
    im.alpha_composite(T, (x0 - 6, 0))
    if S: im.alpha_composite(S, (x0 - 6, 58))
    return im
def totems():
    """El tótem con 0, 1, 2 y 3 caras encendidas, de abajo hacia arriba: el oso, la lechuza y el yak."""
    a = cv2.cvtColor(cv2.imread(f'{ICO}/totem_entero.png', -1), cv2.COLOR_BGRA2RGBA)[78:625, 270:630]; O = []; tope = [547, 548 - 137, 548 - 260, 0]
    for k in range(4):
        b = a.astype(np.float32).copy(); g = b[..., :3].mean(2, keepdims=True); osc = g*.34 + np.array([16, 18, 40]); y = tope[k]; b[:y, :, :3] = osc[:y]; b[y:, :, :3] = np.clip(b[y:, :, :3]*1.18 + 12, 0, 255); im = Image.fromarray(b.astype(np.uint8)).resize((158, 240), Image.LANCZOS); lz = Image.new('RGBA', (218, 300)); lz.alpha_composite(im, (30, 30))
        if k: al = np.array(lz.split()[3]).astype(np.float32); al[:30 + int(y*240/547)] = 0; br = Image.fromarray(np.clip(cv2.GaussianBlur(al, (0, 0), 11)*1.5, 0, 255).astype(np.uint8)); fo = Image.new('RGBA', lz.size, (255, 196, 60, 255)); fo.putalpha(br); fo.alpha_composite(lz); lz = fo
        O.append(con_sombra(lz, 5, .5))
    return O

# ------------------------------------------------------------------ el guion de los textos
AG, FU, TI, AT = ('totem', 'agua', 'Tótem de agua'), ('totem', 'fuego', 'Tótem de fuego'), ('totem', 'tierra', 'Tótem de tierra'), ('aguila', 'rayo', 'Águila')
YK, ZO, ES, HI = ('yak', 'tierra', 'Yak'), ('zorro', 'fuego', 'Zorro'), ('ballena', 'sombra', 'Estampida'), ('hilo', 'sombra', 'Hilo maldito')
# escena: desde, hasta, botones, carteles (desde, hasta, número, título, abajo), sumas (desde, hasta, …), caras encendidas (segundo, cuántas)
G = {'p_uno': (.27, 9.2, [AG, AT], [(.35, 4.35, '1', 'Planta su tótem', 'El de agua moja a los que quedan adentro'), (4.5, 5.72, '2', 'Le manda un animal', 'El águila trae el rayo')], [(5.75, 9.1, 'agua', 'rayo', 'CORRIENTE', 'el agua lleva el rayo a todos')], [(0, 0), (5.8, 1)]),
     'p_dos': (.27, 6.0, [FU, AT], [(.35, 3.5, '', 'Si cambia el tótem…', '…la misma águila hace otra cosa')], [(3.55, 5.95, 'fuego', 'rayo', 'ESTALLIDO', 'salen volando')], [(0, 1), (3.6, 2)]),
     'p_tres': (.27, 6.0, [TI, AT], [(.35, 3.5, '', 'Otro tótem, otra mezcla', '')], [(3.55, 5.95, 'tierra', 'rayo', 'IMÁN', 'los junta a todos en el medio')], [(0, 2), (3.6, 3)]),
     'p_def': (.42, 5.2, [TI, AT, ES], [(.35, 2.55, '3', 'Con tres mezclas, la definitiva', 'No espera tiempo: se gana mezclando'), (2.65, 5.1, '3', 'Estampida', 'Pasan los cuatro animales juntos')], [], [(0, 3), (1.35, 0)]),
     'p_barro': (.42, 3.6, [AG, YK], [(.5, 3.6, '', 'Hay seis mezclas', '')], [(1.45, 3.6, 'agua', 'tierra', 'BARRO', 'quedan pegados al suelo')], None),
     'p_lava': (.42, 3.6, [FU, YK], [(.1, 3.6, '', 'Hay seis mezclas', '')], [(1.45, 3.6, 'fuego', 'tierra', 'LAVA', 'el suelo los quema')], None),
     'p_vapor': (.42, 3.7, [AG, ZO], [(.1, 3.7, '', 'Hay seis mezclas', '')], [(1.35, 3.7, 'agua', 'fuego', 'VAPOR', 'no le aciertan a nadie')], None),
     'p_vuelve': (.42, 4.45, [TI, AT], [(.35, 4.4, '4', 'Toca el tótem otra vez, y vuelve', 'Se trae a los que encuentra en el camino')], [], None),
     'p_hilo': (.42, 6.9, [HI, AT], [(.35, 3.1, '5', 'También tiene maldiciones', 'El Hilo maldito ata a cuatro enemigos'), (3.2, 6.85, '5', 'Solo uno está mojado…', '…pero el rayo les pega a los cuatro')], [], None),
     'p_pelea': (.27, 12.1, [AG, AT, TI, ES], [(.35, 12.0, '', 'Todo junto', '')], [(2.95, 4.15, 'agua', 'rayo', 'CORRIENTE', ''), (6.25, 7.4, 'tierra', 'rayo', 'IMÁN', '')], [(0, 1), (3.0, 2), (6.3, 3), (9.25, 0)])}
ORDEN = ['p_uno', 'p_dos', 'p_tres', 'p_def', 'p_barro', 'p_lava', 'p_vapor', 'p_vuelve', 'p_hilo', 'p_pelea']; MUSICA = [('bosque.ogg', ''), ('jefe.ogg', 'p_pelea')]; CRUZ = 6

MEZCLAS = [('agua', 'rayo', 'CORRIENTE', 'el rayo les pega a todos'), ('fuego', 'rayo', 'ESTALLIDO', 'salen volando'), ('tierra', 'rayo', 'IMÁN', 'los junta en el medio'), ('agua', 'tierra', 'BARRO', 'quedan pegados al suelo'), ('fuego', 'tierra', 'LAVA', 'el suelo los quema'), ('agua', 'fuego', 'VAPOR', 'no le aciertan a nadie')]
def titulo():
    a, b = texto('Así se jugaría el Chamán', 74, ORO, 900, borde=4), texto('Junta dos elementos y mira lo que pasa', 34, BLANCO, 700); im = Image.new('RGBA', (max(a.width, b.width), 210)); im.alpha_composite(a, ((im.width - a.width)//2, 0)); im.alpha_composite(b, ((im.width - b.width)//2, 132)); return np4(im)
def resumen():
    """La última pantalla: las seis mezclas de un vistazo."""
    im = Image.new('RGBA', (W, H), (*NOCHE, 255)); d = ImageDraw.Draw(im)
    for y in range(H): d.line((0, y, W, y), fill=(int(20 + 22*y/H), int(26 + 20*y/H), int(52 + 30*y/H), 255))
    T = texto('Las seis mezclas', 50, ORO, 900); im.alpha_composite(T, ((W - T.width)//2, 26))
    for i, (a, b, n, q) in enumerate(MEZCLAS):
        x, y = 60 + 600*(i//3), 138 + 168*(i % 3); lz, dd = lienzo(560, 146); dd.rounded_rectangle((0, 0, 1119, 291), 44, fill=(255, 255, 255, 20), outline=(255, 255, 255, 46), width=3); im.alpha_composite(chico(lz), (x, y)); im.alpha_composite(simbolo(a, 88), (x + 20, y + 29)); m = texto('+', 44, BLANCO, 900); im.alpha_composite(m, (x + 108 + (32 - m.width)//2, y + 34)); im.alpha_composite(simbolo(b, 88), (x + 140, y + 29)); im.alpha_composite(texto(n, 36, ORO, 900), (x + 234, y + 20)); im.alpha_composite(texto(q, 22, CREMA, 700), (x + 234, y + 78))
    Q = texto('Con tres mezclas, la definitiva está lista', 28, BLANCO, 700); im.alpha_composite(Q, ((W - Q.width)//2, 646)); return np.array(im.convert('RGB'))
N_TIT, N_RES = 66, 150                                                                    # cuadros del título y de la última pantalla
def np4(im): return np.array(im).astype(np.float32)
def poner(cu, im, x, y, a=1.0, k=1.0):
    """Pega un dibujo con su centro en (x, y)."""
    if a <= .01: return
    if abs(k - 1) > .01: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    h, w = im.shape[:2]; x0, y0 = int(round(x - w/2)), int(round(y - h/2)); ax, ay = max(0, -x0), max(0, -y0); bx, by = min(w, W - x0), min(h, H - y0)
    if bx <= ax or by <= ay: return
    q = im[ay:by, ax:bx]; z = cu[y0 + ay:y0 + by, x0 + ax:x0 + bx]; al = q[..., 3:]*(a/255); z[:] = (z*(1 - al) + q[..., :3]*al + .5).astype(np.uint8)
def suave(u): u = min(1, max(0, u)); return u*u*(3 - 2*u)
def hilo_ico():
    im, d = lienzo(120, 120); P = [(120, 40), (196, 104), (160, 194), (78, 194), (42, 104)]
    for i in range(5): d.line((*P[i], *P[(i + 1) % 5]), fill=(255, 150, 240, 255), width=9)
    for p in P: d.ellipse((p[0] - 21, p[1] - 21, p[0] + 21, p[1] + 21), fill=(255, 255, 255, 255), outline=(150, 30, 130, 255), width=6)
    return chico(im)
class Capa:
    def __init__(s, n):
        ic = f'{ICO}/hilo.png'
        if not os.path.exists(ic): cv2.imwrite(ic, cv2.cvtColor(np.array(hilo_ico().resize((240, 240))), cv2.COLOR_RGBA2BGRA))
        s.desde, s.hasta, B, C, S, s.caras = G[n]; s.toques = e(n)['botones']; s.B = [(np4(boton(i, c, False)), np4(boton(i, c, True)), np4(texto(t, 21, BLANCO, 800))) for i, c, t in B]; s.C = [(a, b, np4(cartel(*q))) for a, b, *q in C]; s.S = [(a, b, np4(suma(*q))) for a, b, *q in S]; s.col = [COL[c] for _, c, _ in B]
        if not hasattr(Capa, 'mano'): Capa.mano = np4(mano()); Capa.tot = [np4(x) for x in totems()]; Capa.def_ = [np4(texto(f'{k} de 3 mezclas', 19, CREMA, 800)) for k in range(3)] + [np4(texto('¡DEFINITIVA LISTA!', 21, ORO, 900))]
    def pinta(s, cu, t):
        # abajo, un velo para que se lean los botones
        nb = len(s.B); X = [W/2 + 40 + (i - (nb - 1)/2)*172 for i in range(nb)]; Y = H - 74
        for i, (ap, pr, tx) in enumerate(s.B):
            k = 1.0; hun = 0.0
            for tt, q in s.toques:
                if q == i and -.02 <= t - tt < .55: hun = 1 - (t - tt)/.55; k = 1 - .12*math.exp(-(t - tt)*14) + .10*suave((t - tt)/.12)*(1 - suave((t - tt - .12)/.4))
            poner(cu, ap, X[i], Y, 1, k); poner(cu, pr, X[i], Y, min(1, hun*1.6), k)
            for tt, q in s.toques:
                if q == i and 0 <= t - tt < .45: u = (t - tt)/.45; cv2.circle(cu, (int(X[i]), int(Y)), int(R_B + 34*suave(u)), tuple(int(c) for c in s.col[i]), max(1, int(7*(1 - u))), cv2.LINE_AA)
            poner(cu, tx, X[i], Y - 74, .98)
        for tt, q in s.toques:                                                       # la mano que toca
            d = t - tt
            if -.55 < d < .55: u = suave((d + .55)/.45) if d < 0 else 1 - suave((d - .12)/.40); poner(cu, Capa.mano, X[q] + 26 + 46*(1 - u), Y + 42 + 60*(1 - u) - (7 if -.03 < d < .10 else 0), min(1, u*1.5))
        for a, b, im in s.C:
            if a <= t <= b: u = suave((t - a)/.22)*suave((b - t)/.15); poner(cu, im, 34 + im.shape[1]/2 - 24*(1 - suave((t - a)/.22)), 26 + im.shape[0]/2, u)
        for a, b, im in s.S:
            if a <= t <= b: u = min(1, (t - a)/.10)*suave((b - t)/.15); poner(cu, im, 800, 114, u, 1 + .32*math.exp(-(t - a)*13))
        if s.caras is not None:
            k = [c for tt, c in s.caras if tt <= t][-1]; t0 = [tt for tt, c in s.caras if tt <= t][-1]; p = 1 + (.22*math.exp(-(t - t0)*8) if t0 > 0 and k else 0) + (.03*math.sin(t*9) if k == 3 else 0); poner(cu, Capa.tot[k], 128, H - 168, 1, p); poner(cu, Capa.def_[k], 128, H - 28, 1 if k < 3 else .75 + .25*math.sin(t*9))
        return cu
def leer(n, desde, hasta):
    """El cuadro donde empieza la escena (después del magenta) y sus cuadros."""
    p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', f'{V}/{n}.avi', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10**8); k = 0; ini = None; vio = False
    while True:
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3: break
        c = np.frombuffer(b, np.uint8).reshape(H, W, 3); m = c[::60, ::60].reshape(-1, 3).mean(0)
        if m[0] > 215 and m[1] < 45 and m[2] > 215: vio = True
        elif vio:
            if ini is None: ini = k
            t = (k - ini)/F
            if t > hasta: break
            if t >= desde: yield ini, t, c.copy()
        k += 1
    p.stdout.close(); p.terminate(); p.wait()
def main(sal, crf):
    tmp = '/tmp/peli/previa_muda.mp4'; enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(F), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE); SR = 48000; total = 0; donde = {}; pistas = []; cola = []
    for ie, n in enumerate(ORDEN):
        capa = Capa(n); donde[n] = total; nueva = []; i = 0
        for ini, t, cu in leer(n, capa.desde, capa.hasta):
            if not total and not nueva:                                                   # el título, sobre el primer cuadro desenfocado
                bo = cv2.GaussianBlur(cu, (0, 0), 9).astype(np.float32)*.42; ti = titulo()
                for f in range(N_TIT): k = suave((f - N_TIT + 14)/14); c = (bo*(1 - k) + cu*k).astype(np.uint8); poner(c, ti, W/2, H/2 - 10, min(suave((f + 4)/12), 1 - suave((f - N_TIT + 16)/12)), 1 + .0006*f); enc.stdin.write(c.tobytes()); total += 1
                donde[n] = total
            cu = capa.pinta(cu, t)
            if i < len(cola): k = (i + 1)/(len(cola) + 1); cu = cv2.addWeighted(cola[i], 1 - k, cu, k, 0)
            nueva.append(cu); i += 1
            if len(nueva) > CRUZ: enc.stdin.write(nueva.pop(0).tobytes()); total += 1
        cola = nueva
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f'{V}/{n}.avi', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float32)/32768; d0 = ini/F + capa.desde; a = a[int(d0*SR):int((d0 + i/F)*SR)].copy(); r = int(.03*SR); a[:r] *= np.linspace(0, 1, r)[:, None]; r = int(CRUZ/F*SR); a[-r:] *= np.linspace(1, 0, r)[:, None]; pistas.append((donde[n], a)); print(n, i, 'cuadros, desde', round(donde[n]/F, 2), flush=True)
    re = resumen(); donde['fin'] = total
    for f in range(N_RES):
        c = re if f >= len(cola) else cv2.addWeighted(cola[f], 1 - (f + 1)/(len(cola) + 1), re, (f + 1)/(len(cola) + 1), 0); k = min(1, (N_RES - f)/18); enc.stdin.write((c*k).astype(np.uint8).tobytes() if k < 1 else c.tobytes()); total += 1
    enc.stdin.close(); enc.wait(); L = int(total/F*SR); fx = np.zeros((L + SR, 2), np.float32)
    for f0, a in pistas: k = int(f0/F*SR); m = min(len(a), len(fx) - k); fx[k:k + m] += a[:m]
    for n in ORDEN:                                                                       # un toquecito en cada botón, y una campanita en cada cara
        for t, _ in e(n)['botones']:
            k = int((donde[n]/F + t - G[n][0])*SR); x = np.arange(int(.05*SR))/SR; s = np.sin(2*np.pi*1500*x)*np.exp(-x*110)*.20; fx[k:k + len(s)] += s[:len(fx) - k, None]
        for t, c in (G[n][5] or [])[1:]:
            if c: k = int((donde[n]/F + t - G[n][0])*SR); x = np.arange(int(.7*SR))/SR; s = sum(np.sin(2*np.pi*f*x)*np.exp(-x*6) for f in (784*2**(c/6), 1175*2**(c/6)))*.10; fx[k:k + len(s)] += s[:len(fx) - k, None]
    mu = np.zeros((L + SR, 2), np.float32)
    for i, (arch, n) in enumerate(MUSICA):
        a = int(donde.get(n, 0)/F*SR); b = int(donde[MUSICA[i + 1][1]]/F*SR) if i + 1 < len(MUSICA) else L; q = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-stream_loop', '2', '-i', MUS + arch, '-t', str((b - a)/SR + .8), '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float32)/32768; k = int(.5*SR); en = np.ones(len(q), np.float32); en[:k//2] = np.linspace(0, 1, k//2); en[-k:] = np.linspace(1, 0, k); m = min(len(q), len(mu) - a); mu[a:a + m] += q[:m]*en[:m, None]*(10**(-22/20)/np.sqrt((q**2).mean()))
    blo = SR//50; en = np.sqrt(np.add.reduceat((fx**2).mean(1), np.arange(0, len(fx), blo))/blo); g = 1/(1 + (en/.05)**1.1*.9); s = np.zeros_like(g); x = 1.0
    for i, v in enumerate(g): x += (v - x)*(.5 if v < x else .05); s[i] = x
    mix = (fx*1.2 + mu*np.interp(np.arange(len(fx)), np.arange(len(s))*blo, s)[:, None])[:L]; k = int(.9*SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
    with wave.open('/tmp/peli/previa.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix*.6, -1, 1)*32767).astype(np.int16).tobytes())
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', '/tmp/peli/previa.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):]); ln = f"loudnorm=I=-14:TP=-1.5:LRA=14:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=false"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', '/tmp/peli/previa.wav', '-c:v', 'copy', '-af', ln, '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', sal], check=True); print(sal, round(total/F, 1), 's', os.path.getsize(sal)//1024, 'KB')
def fotos(lista, sal):
    """Cuadros sueltos con los textos puestos, para mirar antes de unir: p_uno:6.2,p_dos:4 (el que todavía no se filma sale con el fondo liso)."""
    I = []
    for q in lista.split(','):
        n, t = q.split(':'); t = float(t); c = next((cu for _, x, cu in leer(n, t, t + 1)), None) if os.path.exists(f'{V}/{n}.avi') else None; c = np.full((H, W, 3), (120, 140, 90), np.uint8) if c is None else c; I.append(cv2.resize(Capa(n).pinta(c, t), (960, 540), interpolation=cv2.INTER_AREA))
    while len(I) % 2: I.append(np.zeros_like(I[0]))
    cv2.imwrite(sal, cv2.cvtColor(np.vstack([np.hstack(I[i:i + 2]) for i in range(0, len(I), 2)]), cv2.COLOR_RGB2BGR), [1, 88])
if __name__ == '__main__':
    if '--resumen' in sys.argv: c = np.full((H, W, 3), (70, 90, 60), np.uint8); poner(c, titulo(), W/2, H/2 - 10); cv2.imwrite('/tmp/peli/resumen.jpg', cv2.cvtColor(np.vstack([c, resumen()]), cv2.COLOR_RGB2BGR)); sys.exit()
    fo = [a[7:] for a in sys.argv if a.startswith('--foto=')]; ar = [a for a in sys.argv[1:] if not a.startswith('--')]
    if fo: fotos(fo[0], ar[0])
    else: main(ar[0], ar[1] if len(ar) > 1 else '22')

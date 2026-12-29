"""vuelta.py salida.mp4 escena [A B C D] | une | escena:cuadro,escena:cuadro…: el boceto con vida, sin esqueleto todavía: respira, mira, pestañea, mueve la cola, saluda y ladra. Primero una vuelta
sin armadura, después otra vestido. «escena» dibuja todas o las que se nombren, «une» solo las junta y les pone el sonido, y con una lista dibuja esos cuadros, para probar. Necesita: arma.py 90 firme firme+m firme+c sentado sentado+c ladrido quieto quieto+m quieto+c"""
import os, subprocess, sys; os.environ['OMP_NUM_THREADS'] = '1'
from tomas import *
import cv2; from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1); W, H, FPS = 960, 1200, 30; HOGAR = os.path.dirname(F.HERR); FU = os.path.join(HOGAR, 'juego', 'fuentes', ''); AU = os.path.join(HOGAR, 'juego', 'audio', '')
def _bl(a, s):                                                   # el mismo desenfoque de foto.py, hecho por OpenCV en chico
    k = max(1, int(s/2.5)); h, w = a.shape[:2]; q = cv2.resize(a, (max(1, w//k), max(1, h//k)), interpolation=cv2.INTER_AREA) if k > 1 else a; q = cv2.GaussianBlur(q, (0, 0), s/k, borderType=cv2.BORDER_REPLICATE); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR) if k > 1 else q; return q.reshape(a.shape)
F._bl = lambda a, s: _bl(np.ascontiguousarray(a, np.float32), s)
S = lambda x, a, b: (lambda u: u*u*(3 - 2*u))(np.clip((np.asarray(x, np.float32) - a)/(b - a), 0, 1)); TAU = 2*math.pi
ESC = (('A', 5.0), ('B', 2.6), ('C', 2.0), ('D', 5.0)); INI = {}; _t = 0
for _n, _s in ESC: INI[_n] = _t; _t += round(_s*FPS)
TOTAL = _t; LADRA = (.34, .73, 1.42)                             # los segundos de cada ladrido, dentro de la escena C: guau, guau… ¡guau!
PEST = dict(A=(1.05, 3.55), B=(.70,), D=(.80, 3.30))
def pulso(t, t0, sube=.05, baja=.30): d = t - t0; return 0.0 if d < -sube else 1 + d/sube if d < 0 else math.exp(-d/baja*2.2)
def nieve(t, n=300):
    """Los copos caen y se los lleva el viento; al salir por un lado entran por el otro."""
    az = np.random.default_rng(3); a, b = np.array([-3.6, .05, -3.2]), np.array([3.6, 4.4, 2.0]); p = a + (np.array(az.random((n, 3)))*(b - a) + np.array([-.75, -.62, -.18])*t*az.uniform(.8, 1.25, (n, 1))) % (b - a); r = az.uniform(.006, .015, n); v = np.array([-.75, -.62, -.18])/1.0; v /= np.linalg.norm(v); s = np.cross(v, [0, 0, 1.0]); s /= np.linalg.norm(s); u = np.cross(s, v); T = []
    for q, k in zip(p, r):
        for i in range(4): x0, x1 = (s, u, -s, -u)[i], (s, u, -s, -u)[(i + 1) % 4]; T += [(q + v*k*1.9, q + x0*k, q + x1*k), (q - v*k*1.9, q + x1*k, q + x0*k)]
    T = np.array(T, np.float32); return T, np.full((len(T), 3), .30, np.float32), np.full((len(T), 3), .70, np.float32), np.zeros(len(T), np.float32)
_m = {}
def modelo(n):
    if n not in _m: z = np.load(F.TMP + f'/M/{n}_piezas.npz'); i = np.r_[0, np.cumsum(z['c'])]; _m[n] = (F.abre(F.TMP + f'/M/{n}.npz'), {str(k): (slice(i[j], i[j + 1]), z['pos'][j], z['W'][j]) for j, k in enumerate(z['n'])}, np.load(F.TMP + f'/M/{n}_luz.npz')['luz'])
    return _m[n]
def eje(d, a): d = np.asarray(d, float); d = d/np.linalg.norm(d); K_ = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]]); return np.eye(3) + math.sin(a)*K_ + (1 - math.cos(a))*K_ @ K_
def gira_en(P, c, d, a, w=None):
    """Gira los puntos a radianes alrededor del eje d que pasa por c; w es cuánto le toca a cada punto (0 a 1)."""
    c = np.asarray(c, np.float32); q = P - c
    if w is None: return c + q @ eje(d, a).T.astype(np.float32)
    d = np.asarray(d, np.float32); d = d/np.linalg.norm(d); th = (w*a)[:, None]; co, si = np.cos(th), np.sin(th); return c + q*co + np.cross(d, q)*si + d*(q @ d)[:, None]*(1 - co)
def vivo(n, t, esc):
    """El modelo n en el segundo t de la escena: devuelve la capa lista para la foto y dónde quedó la luz."""
    (T, C, E, M), PZ, lu = modelo(n); P = T.reshape(-1, 3).copy(); y = P[:, 1]; ve = lambda k: slice(PZ[k][0].start*3, PZ[k][0].stop*3); sue = esc in 'AD'
    if 'Cola' in PZ:                                                                                                     # la cola, desde la raíz
        s = ve('Cola'); q = P[s]
        if sue: P[s] = gira_en(q, (0, .85, -.30), (.15, 1, .1), math.radians(7.5)*math.sin(TAU*1.25*t) + .02, S(-q[:, 2], .30, .62))
        elif esc == 'B': P[s] = gira_en(q, (-.20, .24, -.36), (.25, 0, 1), -math.radians(9)*(.5 + .5*math.sin(TAU*2.1*t)), S(-q[:, 0], .20, .75))
        else: P[s] = gira_en(q, (0, .75, -.28), (1, .1, 0), math.radians(5)*sum(pulso(t, x) for x in LADRA), S(-q[:, 2], .30, .62))
    if 'Bandera' in PZ: s = ve('Bandera'); q = P[s]; c = q[np.argmin(q[:, 1])]; w = np.linalg.norm((q - c)[:, [0, 2]], axis=1); P[s] = q + np.stack([0*w, .012*np.sin(TAU*1.6*t - w*22)*S(w, .06, .16), .030*np.sin(TAU*1.6*t - w*22)*S(w, .05, .20)], 1).astype(np.float32)
    if esc == 'B':                                                                                                       # saluda con la mano entera, desde el codo
        _, c, _ = PZ['AntebrazoD']; a = math.radians(17)*math.sin(TAU*1.9*t)*S(t, .10, .45)*(1 - S(t, 2.2, 2.6))
        for k in ('AntebrazoD', 'ManoD', 'DedosD', 'PuntasD', 'PulgarD'): s = ve(k); q = P[s]; P[s] = gira_en(q, c, (.05, .1, 1), -a, S(np.linalg.norm(q - c, axis=1), .02, .20) if k == 'AntebrazoD' else None)
    if esc == 'C':                                                                                                       # el ladrido: cierra el hocico, toma aire y suelta; la melena se infla y tiembla
        b = sum(pulso(t, x, .06, .22) for x in LADRA); aire = sum(pulso(t, x - .13, .16, .06) for x in LADRA); cie = 1 - min(1, max(b*1.6, .10)); _, c, R = PZ['Mandibula']; s = ve('Mandibula'); P[s] = gira_en(P[s], c, R[:, 0], -math.radians(36)*cie)
        if 'Lengua' in PZ: s = ve('Lengua'); P[s] = gira_en(P[s], c, R[:, 0], -math.radians(36)*cie)
        s = ve('Melena'); q = P[s]; c = np.array([0, 1.55, .05], np.float32); d = q - c; r = np.linalg.norm(d, axis=1); P[s] = q + d/r[:, None]*((.050*b - .022*aire)*S(r, .30, .75) + .010*b*np.sin(TAU*13*t + q[:, 0]*19 + q[:, 1]*23)*S(r, .4, .8))[:, None].astype(np.float32); y = P[:, 1]; P = gira_en(P, (0, .72, 0), (1, 0, 0), math.radians(3.6)*b - math.radians(4.2)*aire, S(y, .55, 1.15)); y = P[:, 1]; P = gira_en(P, (0, 1.42, .05), (1, 0, 0), math.radians(5)*aire - math.radians(4)*b, S(y, 1.30, 1.60))
    fr = TAU/2.5; re = math.sin(fr*t); y = P[:, 1]; b0 = .62 if esc == 'B' else 1.16; P[:, 1] += (.0085*re*S(y, b0 - .40, b0 + .22)).astype(np.float32)
    if esc != 'D': k = 1 + .012*re*np.exp(-((P[:, 1] - b0)/.26)**2); P[:, 0] *= k; P[:, 2] *= k
    if esc != 'C':                                                                                                       # la cabeza mira para los lados; la melena la sigue de a poco
        cu = .86 if esc == 'B' else 1.42; ya = math.radians(9)*math.sin(TAU*t/5.0 + .4) if sue else math.radians(4)*math.sin(TAU*t/2.6); ro = 0 if sue else math.radians(5.5)*math.sin(TAU*t/1.3); y = P[:, 1]; w = S(y, cu, cu + .24); P = gira_en(P, (0, cu + .10, .04), (0, 1, 0), ya, w); P = gira_en(P, (0, cu + .10, .04), (0, 0, 1), ro, w) if ro else P
    return (P.reshape(-1, 3, 3), C, E, M), lu
def toma_de(i):
    for n, s in ESC:
        if i < INI[n] + round(s*FPS): return n, (i - INI[n])/FPS, s
def cuadro(i):
    if 'f' not in _m: _m['f'] = K.fondo(False, casa=None, pies=True); _m['c'] = K.cielo(False); _m['L'] = K.luces(False, clave=-36, el=40); _m['r'] = {k: rotulo(k) for k in ('Sin armadura', 'Con armadura')}
    e, t, s = toma_de(i); u = t/s; base = dict(A='firme', B='sentado', C='ladrido', D='quieto')[e]; ce = min([abs(t - x) for x in PEST.get(e, ())] or [9]); n = base + ('+c' if ce < .055 else '+m' if ce < .095 and e != 'B' else ''); (T, C, E, M), lu = vivo(n, t, e); g, cam, tem = 0, None, (0, 0)
    if e in 'AD': g = (-22 if e == 'A' else 12) + 360*(u - .035*math.sin(4*math.pi*u)); cam = dict(giro=0, alt=5, dist=7.3 if e == 'A' else 8.2, mira=(0, 1.14 if e == 'A' else 1.30, 0), fov=25)
    elif e == 'B': g = -10 + 4*u; cam = dict(giro=0, alt=5, dist=7.1 - .3*u, mira=(.09, .87, .10), fov=21)
    else: b = sum(pulso(t, x, .05, .16) for x in LADRA); tem = (.020*b*math.sin(TAU*17*t), .016*b*math.cos(TAU*21*t)); g = -26; cam = dict(giro=0, alt=2, dist=7.2 - .45*u, mira=(.02 + tem[0], 1.06 + tem[1], .1), fov=23)
    P = [(gira(lu, g), 'ffa54a', 1.5, .95, True)] if lu[1] > -9 else []; im = F.foto([(_m['f'], 0), (nieve(i/FPS), 0), (F.pon((T, C, E, M), g), 1)], cam, W, H, _m['L'], ss=2, fondo=_m['c'], abre=2.0, centro=(0, 1.2, 0), radio=3.2, S=2200, niebla=('bfdcf5', 9.0, 40.0, .50), glow=.55, satura=1.08, contraste=1.06, puntos=P)
    r = _m['r']['Con armadura' if e == 'D' else 'Sin armadura']; im.paste(r[0], (0, 0), r[1]); a = np.asarray(im); bl = max(0, 1 - (ESC[2][1] - t)/.14) if e == 'C' else max(0, 1 - t/.30) if e == 'D' else 0
    if bl > 0: a = cv2.addWeighted(a, 1 - bl, np.full_like(a, 250), bl, 0)                                               # la nieve que levanta el último ladrido, y al despejarse ya está vestido
    return a.tobytes()
def rotulo(txt):
    f = ImageFont.truetype(FU + 'Montserrat.ttf', 40); f.set_variation_by_axes([800]); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.text((44, H - 58), txt, font=f, fill=255, anchor='lm', stroke_width=6); o = Image.new('RGB', (W, H), (18, 24, 46)); ImageDraw.Draw(o).text((44, H - 58), txt, font=f, fill=(255, 212, 122), anchor='lm'); return o, m
def sonido(sal):
    """La música de la montaña bajita, el viento y los dos ladridos, con el eco que les devuelve el valle."""
    seg = TOTAL/FPS; c = INI['C']/FPS; r0, r1 = .62, .54; L = [round((c + LADRA[0] - .035/r0)*1000), round((c + LADRA[2] - .035/r1)*1000)]; ec = 'aecho=.9:.55:330|690|1080:.34|.20|.11'      # ladrido.ogg trae dos: a los .035 y a los .28 s
    fc = f"[0:a]atrim=0:{seg},volume=.40,afade=t=in:d=0.5,afade=t=out:st={seg - 1.1}:d=1.1[m];[1:a]aloop=3:200000,atrim=0:{seg},volume=.18,afade=t=in:d=0.6,afade=t=out:st={seg - .9}:d=0.9[v];[2:a]aresample=44100,asplit[p][q];[p]asetrate={round(44100*r0)},aresample=44100,volume=1.5,adelay={L[0]}|{L[0]},apad=whole_dur={seg},{ec}[a];[q]atrim=0:0.22,afade=t=out:st=0.15:d=0.07,asetrate={round(44100*r1)},aresample=44100,volume=1.9,adelay={L[1]}|{L[1]},apad=whole_dur={seg},{ec}[b];[m][v][a][b]amix=4:normalize=0,alimiter=limit=0.80:level=0,atrim=0:{seg}[o]"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', AU + 'musica/montana.ogg', '-i', AU + 'efectos/oso_ventisca.ogg', '-i', AU + 'efectos/ladrido.ogg', '-filter_complex', fc, '-map', '[o]', '-ar', '44100', '-ac', '2', sal], check=True)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] not in ('escena', 'une'):
        import time; t = time.time(); F.tira([Image.frombytes('RGB', (W, H), cuadro(INI[q.split(':')[0]] + int(q.split(':')[1]))).resize((W//2, H//2)) for q in sys.argv[2].split(',')], 6).save(sys.argv[1], quality=90); print(round(time.time() - t, 1)); sys.exit()
    D_ = os.path.join(F.TMP, 'V'); os.makedirs(D_, exist_ok=True); N = [] if 'une' in sys.argv else sys.argv[3:] or [n for n, _ in ESC]
    for n in N:                                                                                                          # un archivo por escena: si se corta, se sigue desde ahí
        s = dict(ESC)[n]; fin = f'{D_}/{n}.mp4'; t = f'{D_}/{n}.tmp.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', t], stdin=subprocess.PIPE)
        with ProcessPoolExecutor(2) as ex: [p.stdin.write(b) for b in ex.map(cuadro, range(INI[n], INI[n] + round(s*FPS)), chunksize=4)]
        p.stdin.close(); assert p.wait() == 0; os.replace(t, fin); print(n, 'lista', flush=True)
    if all(os.path.exists(f'{D_}/{n}.mp4') for n, _ in ESC):
        open(f'{D_}/l.txt', 'w').write(''.join(f"file '{D_}/{n}.mp4'\n" for n, _ in ESC)); sonido(f'{D_}/s.wav'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{D_}/l.txt', '-i', f'{D_}/s.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', sys.argv[1]], check=True); print('listo')

"""armar.py salida.mp4 [--solo-audio] : títulos + sonidos + música + ffmpeg, a partir de /tmp/lobo/ev/g_%04d.jpg"""
import sys, os, subprocess, wave, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path[:0] = ['/tmp/lobo', '/home/claude/gatos-vs-perros/herramientas', '/home/claude/gatos-vs-perros/herramientas/audio']
import guion; G, cuadros, TOTAL, BUC = guion.G, guion.cuadros, guion.TOTAL, guion.BUC
SAL = sys.argv[1]; W, H = 1280, 720; MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'; CIN = '/tmp/lobo/fuentes/cinzel-latin-900-normal.ttf'
ORO = (255, 206, 92, 255); CLA = (240, 246, 255, 255); FON = (13, 20, 50); ROJ = (222, 40, 46, 255); SUB = 'Minijefe de la Montaña  ·  Nivel 19  ·  dos gatos de alto'
def fu(t, w): f = ImageFont.truetype(MONT, t); f.set_variation_by_axes([w]); return f
def capa(im): q = np.array(im); return cv2.merge([q[..., 3]]*3).astype(np.float32)/255, q[..., 2::-1].astype(np.float32)
def titulo(num, tit):
    im = Image.new('RGBA', (W, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f1, f2 = fu(24, 800), fu(29, 800); w = d.textlength(tit, font=f2); d.rounded_rectangle((30, 20, 30 + 84 + w + 24, 76), 14, fill=(*FON, 215)); d.rectangle((30, 20, 36, 76), fill=ROJ); d.text((54, 48), num, font=f1, fill=ORO, anchor='lm'); d.text((98, 48), tit, font=f2, fill=CLA, anchor='lm'); return capa(im)
def cartel(sub=SUB):
    im = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(CIN, 98); t = 'LOBO FEROZ'
    for r in range(10, 0, -1): d.text((W/2, 74), t, font=f, fill=(8, 10, 30, 26), anchor='mm', stroke_width=r, stroke_fill=(8, 10, 30, 26))
    d.text((W/2, 74), t, font=f, fill=(255, 246, 236, 255), anchor='mm', stroke_width=4, stroke_fill=(168, 20, 30, 255)); g = fu(25, 700); w = d.textlength(sub, font=g); d.rounded_rectangle((W/2 - w/2 - 26, 134, W/2 + w/2 + 26, 180), 12, fill=(*FON, 210)); d.text((W/2, 157), sub, font=g, fill=CLA, anchor='mm'); return capa(im)
SOLO = '--solo-audio' in sys.argv
if '--cartel' in sys.argv:                                                                                             # para mirar los letreros sin armar nada
    fr = cv2.imread(sys.argv[sys.argv.index('--cartel') + 1]); fr = cv2.resize(fr, (W, H)); mz_ = lambda fr, y, c: fr.__setitem__(slice(y, y + c[0].shape[0]), (fr[y:y + c[0].shape[0]]*(1 - c[0]) + c[1]*c[0]).astype(np.uint8)); mz_(fr, H - 224, cartel()); a = fr.copy(); fr = cv2.resize(cv2.imread(sys.argv[sys.argv.index('--cartel') + 2]), (W, H)); mz_(fr, H - 104, titulo('05', G[4]['tit'])); cv2.imwrite(SAL, np.concatenate([a, fr], 1), [cv2.IMWRITE_JPEG_QUALITY, 90]); sys.exit()
sale = None if SOLO else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', os.environ.get('CRF', '25'), '-pix_fmt', 'yuv420p', '/tmp/lobo/mudo.mp4'], stdin=subprocess.PIPE)
def mezcla(fr, y, c, f): a, q = c; z = fr[y:y + a.shape[0]].astype(np.float32); fr[y:y + a.shape[0]] = (z*(1 - a*f) + q*a*f).astype(np.uint8)
car = cartel(); son = []; ex = []; t = 0.0; k = 0; num = 0; ya = ''; ini = []
for i, g in enumerate(G):
    n = cuadros(g['t0'], g['t1'], g.get('vel', 1)); L = BUC.get(g['anim']); nuevo = g['tit'] != ya; ini.append((t, g))
    if nuevo: num += 1; ya = g['tit']; c = titulo('%02d' % num, g['tit'])
    if L:
        s = g['t0']
        while s < g['t1'] - 1e-4: a0 = s % L; a0 = 0.0 if L - a0 < 1e-4 else a0; dur = min(L - a0, g['t1'] - s); son.append((t + s - g['t0'], g['anim'], a0, dur)); s += dur
    else:
        sig = G[i + 1] if i + 1 < len(G) else {}; sigue = sig.get('anim') == g['anim'] and abs(sig['t0'] - g['t1']) < 1e-6; corta = (sig.get('anim') == 'Impacto_fuerte'); son.append((t, g['anim'], g['t0'], g['t1'] - g['t0'] + (0 if sigue or corta else 1.4)))
    for q in g.get('golpes', []):
        if g['t0'] <= q[0] < g['t1'] and g.get('lena'): ex.append((t + q[0] - g['t0'], 'paja', min(1.0, abs(q[1])/6)))
    for q in g.get('molino', []):
        if q[0] >= g['t0'] - .2 and q[0] < g['t1']: ex.append((t + max(0, q[0] - g['t0']), 'gira', .7))
    if g['anim'] == 'Impacto_fuerte': ex.append((t, 'topa', 1.0))
    for nom, q in (g.get('casas') or {}).items():
        if q is None: continue
        for z in range(3, len(q) - 1, 2):
            tc = t + float(q[z + 1]) - g['t0']
            if q[z] == 'Vuela': ex.append((tc, 'vuela_' + nom, 1.0))
            if q[z] == 'Tiembla': ex.append((tc, 'tiembla', 1.0))
            if q[z] == 'Cae': ex.append((tc, 'cae', 1.0))
    for j in range(0 if SOLO else n):
        fr = cv2.imread('/tmp/lobo/ev/g_%04d.jpg' % k); seg = t + j/30; f0 = min(1, (j + 1)/5) if nuevo else 1.0; mezcla(fr, H - 104, c, f0) if i != 1 else None
        if i == 1: f = min(1, j/14)*min(1, max(0, (n - j)/12)); mezcla(fr, H - 224, car, f)
        fin = TOTAL - k
        if fin < 24: fr = cv2.addWeighted(fr, fin/24, fr, 0, 0)
        if k < 10: fr = cv2.addWeighted(fr, (k + 1)/10, fr, 0, 0)
        sale.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes()); k += 1
    k += n if SOLO else 0; t += n/30
if not SOLO: sale.stdin.close(); sale.wait()
assert k == TOTAL, (k, TOTAL)
import efectos as ef, tema_lobo as musica, lobo_feroz_sonidos as S, lobo_feroz_pelea as K
from raton_ladron_sonidos import zum, env, N_
from sinte import ruido, paso_banda, paso_bajo, marimba
from buho_hechicero_sonidos import suma, estallido as bum
from voces import habla
DE = dict(paja='Golpe_paja', vuela_paja='Casa_paja', vuela_palos='Casa_palos', tiembla='Casa_tiembla', cae='Casa_cae')
def extra(q, v, s):
    if q in DE: return S.casa(DE[q], s)*((.4 + .6*v) if q == 'paja' else v)
    if q == 'gira': return zum(.7, 300, 1500, .7, .9, .5, s)*v
    if q == 'topa': return ef.mix(ef.golpe_seco(620, 260, .07, 1.2, 5200)*.6, S.palos(3, .10, .7, s))*v                                                                                                                              # el hacha de palo del leñador
    raise ValueError(q)
sr = 44100; n = int((t + 6)*sr); pista = np.zeros(n); r = np.random.default_rng(4); w1 = np.interp(np.arange(n)/sr, np.arange(0, t + 8, 1.7), r.uniform(.35, 1, len(np.arange(0, t + 8, 1.7)))); pista += paso_banda(ruido(n, 77), 180, 620)*w1**2*.020 + paso_banda(ruido(n, 78), 900, 2200)*w1**3*.0045      # el viento entre los pinos
def buho(v, s): return suma((0, habla(.34, [(0, 330), (.4, 372), (1, 340)], [(0, 'u'), (1, 'u')], ((0, 0), (.2, 1), (.7, .8), (1, 0)), aire=.5, v=v, talla=1.35, sem=s), 1), (.52, habla(.16, [(0, 340), (1, 335)], [(0, 'u'), (1, 'u')], ((0, 0), (.3, .7), (1, 0)), aire=.5, v=v, talla=1.35, sem=s + 1), 1), (.76, habla(.62, [(0, 338), (.3, 366), (1, 318)], [(0, 'u'), (1, 'u')], ((0, 0), (.15, 1), (.7, .7), (1, 0)), aire=.5, v=v, talla=1.35, sem=s + 2), 1))
for s, a, i0, dur in son:
    w = wave.open('/tmp/lobo/audio/s/%s.wav' % a); assert w.getframerate() == sr; x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float); x = x.reshape(-1, w.getnchannels()).mean(1)[int(i0*sr):int((i0 + dur)*sr)].copy()/32768; m = min(len(x)//4, int(.008*sr)); x[:m] *= np.linspace(0, 1, m); m2 = min(len(x)//3, int((.05 if a in BUC or dur < 1 else .30)*sr)); x[-m2:] *= np.linspace(1, 0, m2); j = int(s*sr); x = x[:n - j]; pista[j:j + len(x)] += x
for z, (s, q, v) in enumerate(ex): x = extra(q, v, z)*(.62 if q in ('paja', 'gira', 'topa') else .50); j = max(0, int(s*sr)); x = x[:n - j]; pista[j:j + len(x)] += x
P = {}
for s, g in ini: P.setdefault(g['tit'], s)
aqui = lambda x: next(v for k_, v in P.items() if x in k_); en = lambda a, u: next(s + u - g['t0'] for s, g in ini if g['anim'] == a and g['t0'] <= u < g['t1'] + 1e-6)
for s, v in ((aqui('siesta') + 1.0, .05), (en('Muerte', 5.2), .05)): x = buho(v, 5); j = int(s*sr); pista[j:j + len(x)] += x                                                                                                              # un búho, lejos
cue, sie, ata, atu, fur, man, cor, vic, col = (aqui(x) for x in ('propio cuento', 'siesta', '¡Un leñador!', 'Tres chanchitos', 'Furia', 'manada', 'cuatro patas', 'Victoria', 'Colorín')); rug = en('Alerta', K.G_ALE); h1, h2, h3, h4, h5 = en('Soplare', .10), en('Soplare', 1.96), en('Soplare', 3.80), en('Soplare', K.SOPLOS[2][0]), en('Soplare', 6.55); cas = en('Soplare', 7.35); cae = en('Muerte', K.CAE)
V = dict(misterio=6.0, portada=1.55, paseo=2.30, sueno=3.0, pelea=1.25, mareo=2.5, furia=1.25, manada=1.45, galope=1.20, soplido=1.0, plin=2.2, derrumbe=1.35, victoria=2.2, nana=2.8)
TEMAS = [('misterio', 0, K.G_APA, V['misterio']), ('portada', K.G_APA, aqui('caballero') - .02, V['portada']), ('paseo', aqui('caballero'), sie - .02, V['paseo']), ('sueno', sie, ata - .55, V['sueno']), ('pelea', rug, atu - .30, V['pelea']), ('mareo', atu + .02, fur - .05, V['mareo']), ('galope', fur + K.G_FUR, man - .05, V['furia']), ('manada', man, cor, V['manada']), ('galope', cor, h1 - .02, V['galope']),
         ('soplido', h1, h5, V['soplido'], dict(hitos=[h1, h2, h3, h4, h5])), ('plin', en('Soplare', 6.98), cas, V['plin']), ('derrumbe', cas + .95, vic, V['derrumbe']), ('paseo', vic + .10, col - .06, V['victoria'], dict(mayor=True, T=.50)), ('nana', cae + .75, t, V['nana'], dict(T=.62))]
mu = musica.componer(TEMAS, t + 6)[:n]
if os.environ.get('TEMA'): z_ = mu/np.abs(mu).max()*.89; o = wave.open(os.environ['TEMA'], 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(44100); o.writeframes((z_*32767).astype(np.int16).tobytes()); o.close()      # la música sola, para guardarla
mu = mu; mu = np.pad(mu, ((0, n - len(mu)), (0, 0))); e = np.abs(pista); b = N_(.05); e = np.convolve(e, np.ones(b)/b, 'same'); duck = 1/(1 + 3.2*np.clip(e, 0, .5)); y = np.stack([pista, pista], 1)*.94 + mu*duck[:, None]*float(os.environ.get('MUS', '.62'))
y = y[:int(t*sr)]
b = N_(.5); niv = np.sqrt(np.convolve((y**2).mean(1), np.ones(b)/b, 'same') + 1e-10); L_ = 20*np.log10(niv); g_ = np.clip(.42*(-17 - L_), 0, 7.5) - np.clip(.42*(L_ + 14.6), 0, 6); b = N_(.35); g_ = np.convolve(g_, np.ones(b)/b, 'same'); y = y*(10**(g_/20))[:, None]      # lo bajito sube un poco, para que en el teléfono se oiga todo
y = np.tanh(y*float(os.environ.get('GAN', '1.24')))*.86; f = int(1.0*sr); y[-f:] *= np.linspace(1, 0, f)[:, None]; o = wave.open('/tmp/lobo/pista.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1)*32767).astype(np.int16).tobytes()); o.close()
if '--niveles' in sys.argv:
    r_ = lambda x: 20*np.log10(np.sqrt((x**2).mean()) + 1e-9); mm = (mu*duck[:, None]*float(os.environ.get('MUS', '.62')))[:len(y)].mean(1); pp = pista[:len(y)]*.94
    for i, (s, g) in enumerate(ini): b_ = ini[i + 1][0] if i + 1 < len(ini) else t; q = slice(int(s*sr), int(b_*sr)); print('%5.1f %-15s total %6.1f  efectos %6.1f  música %6.1f' % (s, g['anim'], r_(y[q].mean(1)), r_(pp[q]), r_(mm[q])))
if not SOLO: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/lobo/mudo.mp4', '-i', '/tmp/lobo/pista.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SAL], check=True); print('video %.1f s  %d KB  cuadros %d' % (t, os.path.getsize(SAL)//1024, k))
else: print('solo pista', t)

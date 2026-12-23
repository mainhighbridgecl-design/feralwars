"""armar.py salida.mp4 [--solo-audio] : títulos + sonidos + música + ffmpeg, a partir de /tmp/ev/g_%04d.jpg"""
import sys, os, subprocess, wave, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path[:0] = ['/tmp/gallo', '/home/claude/gatos-vs-perros/herramientas', '/home/claude/gatos-vs-perros/herramientas/audio']
import guion; G, cuadros, TOTAL, BUC = guion.G, guion.cuadros, guion.TOTAL, guion.BUC
SAL = sys.argv[1]; W, H = 1280, 720; MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'; import glob
CIN = next(iter(glob.glob('/tmp/gallo/fuentes/*inzel*ecorative*lack*.ttf') + glob.glob('/tmp/gallo/fuentes/*inzel*.ttf') + glob.glob('/tmp/gallo/fuentes/**/*.ttf', recursive=True))); ORO = (255, 201, 74, 255); CLA = (255, 246, 230, 255); FON = (52, 14, 18)
def fu(t, w): f = ImageFont.truetype(MONT, t); f.set_variation_by_axes([w]); return f
def capa(im): q = np.array(im); return cv2.merge([q[..., 3]]*3).astype(np.float32)/255, q[..., 2::-1].astype(np.float32)
def titulo(num, tit):
    im = Image.new('RGBA', (W, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f1, f2 = fu(24, 800), fu(29, 800); w = d.textlength(tit, font=f2); d.rounded_rectangle((30, 20, 30 + 84 + w + 24, 76), 14, fill=(*FON, 205)); d.rectangle((30, 20, 36, 76), fill=ORO); d.text((54, 48), num, font=f1, fill=ORO, anchor='lm'); d.text((98, 48), tit, font=f2, fill=CLA, anchor='lm'); return capa(im)
def cartel(sub='Minijefe del Pueblo  ·  Nivel 15  ·  dos gatos de alto'):
    im = Image.new('RGBA', (W, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(CIN, 78); t = 'GALLO ESPARTANO'
    for r in range(9, 0, -1): d.text((W/2, 70), t, font=f, fill=(30, 6, 8, 26), anchor='mm', stroke_width=r, stroke_fill=(30, 6, 8, 26))
    d.text((W/2, 70), t, font=f, fill=ORO, anchor='mm', stroke_width=2, stroke_fill=(92, 22, 18, 255)); g = fu(25, 700); w = d.textlength(sub, font=g); d.rounded_rectangle((W/2 - w/2 - 26, 122, W/2 + w/2 + 26, 168), 12, fill=(*FON, 200)); d.text((W/2, 145), sub, font=g, fill=CLA, anchor='mm'); return capa(im)
SOLO = '--solo-audio' in sys.argv
sale = None if SOLO else subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', os.environ.get('CRF', '25'), '-pix_fmt', 'yuv420p', '/tmp/gallo/mudo.mp4'], stdin=subprocess.PIPE)
def mezcla(fr, y, c, f): a, q = c; z = fr[y:y + a.shape[0]].astype(np.float32); fr[y:y + a.shape[0]] = (z*(1 - a*f) + q*a*f).astype(np.uint8)
car = cartel(); son = []; ex = []; t = 0.0; k = 0; num = 0; ya = ''; ini = []
for i, g in enumerate(G):
    n = cuadros(g['t0'], g['t1'], g.get('vel', 1)); L = BUC.get(g['anim']); nuevo = g['tit'] != ya; ini.append((t, g))
    if nuevo: num += 1; ya = g['tit']; c = titulo('%02d' % num, g['tit'])
    if L:
        s = g['t0']
        while s < g['t1'] - 1e-4: a0 = s % L; a0 = 0.0 if L - a0 < 1e-4 else a0; dur = min(L - a0, g['t1'] - s); son.append((t + s - g['t0'], g['anim'], a0, dur)); s += dur
    else: sig = G[i + 1] if i + 1 < len(G) else {}; son.append((t, g['anim'], g['t0'], g['t1'] - g['t0'] + (0 if sig.get('anim') == g['anim'] and abs(sig['t0'] - g['t1']) < 1e-6 else .8)))
    for q in g.get('golpes', []):
        if g['t0'] <= q[0] < g['t1']: ex.append((t + q[0] - g['t0'], 'paja', min(1.0, abs(q[1])/6)))
    for q in g.get('molino', []):
        if q[0] >= g['t0'] - .2 and q[0] < g['t1']: ex.append((t + max(0, q[0] - g['t0']), 'gira', .7))
    if g['anim'] == 'Derrotado' and g.get('mece'): ex += [(t + .34*z, 'pasitos', .5) for z in range(int((g['t1'] - g['t0'])/.34))]
    if g['anim'] == 'Caminar': ex += [(t + .32*z + .1, 'pasitos', .5) for z in range(int((g['t1'] - g['t0'])/.32))]
    if g['anim'] == 'Correr': ex += [(t + .14*z + .05, 'pasitos', .55) for z in range(int((g['t1'] - g['t0'])/.14))]
    if g['anim'] == 'Escudo_volador': ex += [(t + .98, 'yuju', .9)]
    if g['anim'] == 'Testudo': ex += [(t + 2.76, 'yuju', .8)]
    if g['anim'] == 'Muerte': ex += [(t + 3.62, 'lloran', .8)]
    if g['anim'] == 'Impacto_fuerte': ex += [(t + 1.95, 'empujan', .8)]
    for j in range(0 if SOLO else n):
        fr = cv2.imread('/tmp/ev/g_%04d.jpg' % k); seg = t + j/30; f0 = min(1, (j + 1)/5) if nuevo else 1.0; mezcla(fr, H - 104, c, f0) if i != 1 else None
        if i == 1: f = min(1, j/14)*min(1, max(0, (n - j)/12)); mezcla(fr, H - 214, car, f)
        fin = TOTAL - k
        if fin < 24: fr = cv2.addWeighted(fr, fin/24, fr, 0, 0)
        if k < 10: fr = cv2.addWeighted(fr, (k + 1)/10, fr, 0, 0)
        sale.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes()); k += 1
    k += n if SOLO else 0; t += n/30
if not SOLO: sale.stdin.close(); sale.wait()
assert k == TOTAL, (k, TOTAL)
import efectos as ef, tema_gallo as musica
from raton_ladron_sonidos import zum, tela, env, N_
from gallo_espartano_sonidos import pios, pio, aus
from voces import habla
from sinte import ruido, paso_banda, paso_bajo
def extra(q, v, s):
    if q == 'paja': return ef.mix(ef.golpe_seco(150 + 14*(s % 3), 58, .16, 1.0, 1700)*.55, paso_banda(ruido(N_(.24), s), 1300, 6200)*env(N_(.24), .004, .20)*.30, ef.golpe_seco(330, 180, .05, .8, 2600)*.25)*(.4 + .6*v)          # el muñeco: saco, paja y palo
    if q == 'gira': return zum(.7, 300, 1500, .7, .9, .5, s)*v
    if q == 'pasitos': return ef.golpe_seco(520 + 40*(s % 4), 260, .028, .7, 4200)*.13*v
    if q == 'yuju': return habla(.62, [(0, 700), (.35, 760), (.45, 1150), (.8, 1220), (1, 900)], [(0, 'i'), (.3, 'u'), (.45, 'u'), (1, 'u')], [(0, 0), (.06, 1), (.8, .8), (1, 0)], vib=.03, vib_hz=9, talla=1.95, v=.55*v, sem=s)
    if q == 'empujan': return ef.mix(*[np.pad(habla(.34, [(0, 520 + 60*i), (.5, 640 + 60*i), (1, 560 + 50*i)], [(0, 'n'), (.4, 'u'), (1, 'u')], [(0, 0), (.3, .8), (.9, 1), (1, 0)], talla=1.95, ronco=.3, v=.22*v, sem=s + i), (N_(.03*i), 0)) for i in range(4)])
    return ef.mix(*[np.pad(habla(.42, [(0, 760 + 70*i), (.3, 900 + 70*i), (1, 560 + 40*i)], [(0, 'u'), (1, 'i')], [(0, 0), (.1, 1), (.6, .6), (1, 0)], vib=.05, vib_hz=8, talla=1.95, v=.16*v, sem=s + i), (N_(.10 + .37*i), 0)) for i in range(5)])
sr = 44100; n = int((t + 6)*sr); pista = np.zeros(n); r = np.random.default_rng(4); am = paso_bajo(ruido(n, 77), 420)*(.6 + .4*np.sin(2*np.pi*.06*np.arange(n)/sr))*.014; pista += am      # el viento en el trigal
for q in range(int(t*.35)): p = r.uniform(0, t); z = pios(int(r.integers(2, 4)), .4, .05, int(r.integers(1, 90)), 3300); j = int(p*sr); pista[j:j + len(z)] += z                         # pajaritos lejos
for s, a, i0, dur in son:
    w = wave.open('/tmp/gallo/audio/%s.wav' % a); assert w.getframerate() == sr; x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)[int(i0*sr):int((i0 + dur)*sr)].copy()/32768; m = min(len(x)//4, int(.008*sr)); x[:m] *= np.linspace(0, 1, m); m2 = min(len(x)//3, int(.05*sr)); x[-m2:] *= np.linspace(1, 0, m2); j = int(s*sr); x = x[:n - j]; pista[j:j + len(x)] += x
for z, (s, q, v) in enumerate(ex): x = extra(q, v, z)*.62; j = max(0, int(s*sr)); x = x[:n - j]; pista[j:j + len(x)] += x
P = {}
for s, g in ini: P.setdefault(g['tit'], s)
aqui = lambda x: next(v for k_, v in P.items() if x in k_)
c1 = next(s for s, g in ini if g['anim'] == 'Canto'); c2 = c1 + 3.80
TEMAS = [('calma', 1.55, aqui('Pasa revista') - .05, 2.9), ('calma', aqui('Pasa revista') - .05 + .0, aqui('zorro') - .1, 1.9), ('pelea', aqui('zorro') + .35, aqui('muñeco'), .80), ('calma', aqui('pollitos') - .2, aqui('Furia') - .1, 1.2), ('pelea', aqui('Furia') + 1.34, c1 - .05, .86), ('subida', c1 + .1, c2, .66), ('alba', c2, aqui('Victoria') + .15, .74), ('calma', aqui('Victoria') + .25, aqui('Con el escudo') - .1, 2.0), ('adios', next(s for s, g in ini if g['anim'] == 'Muerte') + 3.9, t, 4.6)]
mu = musica.componer(TEMAS, t + 6)[:n]; mu = np.pad(mu, ((0, n - len(mu)), (0, 0))); e = np.abs(pista); b = N_(.05); e = np.convolve(e, np.ones(b)/b, 'same'); duck = 1/(1 + 3.2*np.clip(e, 0, .5)); y = np.stack([pista, pista], 1)*.94 + mu*duck[:, None]*float(os.environ.get('MUS', '.62'))
y = y[:int(t*sr)]
b = N_(.5); niv = np.sqrt(np.convolve((y**2).mean(1), np.ones(b)/b, 'same') + 1e-10); g_ = np.clip(.42*(-17 - 20*np.log10(niv)), 0, 7.5); b = N_(.35); g_ = np.convolve(g_, np.ones(b)/b, 'same'); y = y*(10**(g_/20))[:, None]      # lo bajito sube un poco, para que en el teléfono se oiga todo
y = np.tanh(y*float(os.environ.get('GAN', '1.12')))*.93; f = int(1.0*sr); y[-f:] *= np.linspace(1, 0, f)[:, None]; o = wave.open('/tmp/gallo/pista.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1)*32767).astype(np.int16).tobytes()); o.close()
if not SOLO: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/gallo/mudo.mp4', '-i', '/tmp/gallo/pista.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SAL], check=True); print('video %.1f s  %d KB  cuadros %d' % (t, os.path.getsize(SAL)//1024, k))
else: print('solo pista', t)

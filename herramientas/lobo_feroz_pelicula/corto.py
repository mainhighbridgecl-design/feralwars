"""corto.py salida.mp4 : solo los ataques que cambiaron (¡Soplaré! y los colmillos de hielo), con su título y el sonido de la película"""
import sys, subprocess, wave, os
import numpy as np, cv2
sys.path.insert(0, '/tmp/lobo'); import guion as Q
from PIL import Image, ImageDraw, ImageFont
SAL = sys.argv[1]; W, H = 1280, 720; MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def fu(t, w): f = ImageFont.truetype(MONT, t); f.set_variation_by_axes([w]); return f
def titulo(tit):
    im = Image.new('RGBA', (W, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = fu(29, 800); w = d.textlength(tit, font=f); d.rounded_rectangle((30, 20, 30 + 26 + w + 26, 76), 14, fill=(13, 20, 50, 215)); d.rectangle((30, 20, 36, 76), fill=(222, 40, 46, 255)); d.text((56, 48), tit, font=f, fill=(240, 246, 255, 255), anchor='lm'); q = np.array(im); return cv2.merge([q[..., 3]]*3).astype(np.float32)/255, q[..., 2::-1].astype(np.float32)
P = {}; a = 0
for g in Q.G: n = Q.cuadros(g['t0'], g['t1'], g.get('vel', 1)); P.setdefault(g['anim'], [a, a]); P[g['anim']][1] = a + n; a += n
PA = [(*P['Soplare'], titulo('«¡Soplaré… y volar te haré!»')), (*P['Colmillos'], titulo('Colmillos de hielo'))]; w = wave.open('/tmp/lobo/pista.wav'); sr = w.getframerate(); X = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32); au = []
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', os.environ.get('CRF', '23'), '-pix_fmt', 'yuv420p', '/tmp/lobo/corto_mudo.mp4'], stdin=subprocess.PIPE); N = 0
for i, (x, y, (al, co)) in enumerate(PA):
    for k in range(x, y):
        fr = cv2.imread('/tmp/lobo/ev/g_%04d.jpg' % k); z = fr[H - 104:H - 8].astype(np.float32); f = min(1, (k - x + 1)/6); fr[H - 104:H - 8] = (z*(1 - al*f) + co*al*f).astype(np.uint8); v = min(1, (k - x + 1)/5, (y - k)/(16 if i else 6)); fr = cv2.addWeighted(fr, v, fr, 0, 0) if v < 1 else fr; p.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes()); N += 1
    s = X[int(x/30*sr):int(y/30*sr)].copy(); m, m2 = int(.03*sr), int((.55 if i else .30)*sr); s[:m] *= np.linspace(0, 1, m)[:, None]; s[-m2:] *= np.linspace(1, 0, m2)[:, None]; au.append(s)
p.stdin.close(); p.wait(); o = wave.open('/tmp/lobo/corto.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes(np.concatenate(au).astype(np.int16).tobytes()); o.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/lobo/corto_mudo.mp4', '-i', '/tmp/lobo/corto.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', SAL], check=True); print(N, N/30, os.path.getsize(SAL)//1024, 'KB', [q[:2] for q in PA])

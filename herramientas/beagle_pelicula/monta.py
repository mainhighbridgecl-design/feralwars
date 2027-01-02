"""monta.py carpeta_de_cuadros salida.mp4 [solo_sonido]: une los cuadros de pelicula.py con los rótulos, los sonidos del Beagle rastreador y la música."""
import os, subprocess, sys, json, random
_A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_A, os.path.dirname(_A)]
import estudio
import numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
import pelicula as P, musica as MU
# PR: los sonidos del Beagle · PRN: los del juego
SR = MU.SR; EF = P.RAIZ + 'juego/audio/efectos/'; PR = os.environ.get('BEAGLE_SONIDOS', '/mnt/project-files/beagle-rastreador/sonidos/'); PRN = P.RAIZ + 'juego/audio/efectos/'; FU = P.RAIZ + 'juego/fuentes/Montserrat.ttf'; CB = P.RAIZ + 'juego/fuentes/Cardo-Bold.ttf'
def letra(t, peso='Bold', f=FU):
    x = ImageFont.truetype(f, t)
    if f == FU: x.set_variation_by_name(peso)
    return x
_R = {}
def rotulo(r):
    """La capa transparente de ese rótulo, 1280x720."""
    if r in _R: return _R[r]
    im = Image.new('RGBA', (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im); W = lambda s, f: d.textlength(s, font=f)
    if r[0] == 'titulo':
        a, b = letra(104, f=CB), letra(30, 'SemiBold'); g = np.zeros((720, 1280, 4), np.uint8); y = np.linspace(0, 1, 720)[:, None]; g[..., 3] = np.clip((y - .60)/.40, 0, 1)*205; g[..., :3] = (44, 24, 16); im = Image.fromarray(g); d = ImageDraw.Draw(im); d.text((640, 578), r[1], font=a, anchor='mm', fill=(255, 240, 206), stroke_width=2, stroke_fill=(120, 54, 20)); d.text((640, 662), r[2], font=b, anchor='mm', fill=(244, 214, 176))
    elif r[0] == 'pie':
        a, b = letra(42, 'ExtraBold'), letra(25, 'SemiBold'); w = max(W(r[1], a), W(r[2], b)) + 56; d.rounded_rectangle((36, 586, 36 + w, 690), 18, fill=(44, 24, 16, 212)); d.rounded_rectangle((36, 586, 44, 690), 4, fill=(255, 150, 50, 255)); d.text((64, 618), r[1], font=a, anchor='lm', fill=(255, 240, 206)); d.text((64, 664), r[2], font=b, anchor='lm', fill=(244, 214, 176))
    else:
        a = letra(34, 'ExtraBold')
        for x, s in ((340, r[1]), (940, r[2])): w = W(s, a) + 48; d.rounded_rectangle((x - w/2, 632, x + w/2, 690), 18, fill=(44, 24, 16, 212)); d.text((x, 661), s, font=a, anchor='mm', fill=(255, 240, 206))
    z = np.asarray(im).astype(np.float32); al = z[..., 3:]/255; _R[r] = (z[..., 2::-1]*al, 1 - al); return _R[r]
def lee(f):
    if f not in _R: _R[f] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
    return _R[f]
def tono(y, k): return y if abs(k - 1) < .01 else np.interp(np.arange(0, len(y) - 1, k), np.arange(len(y)), y).astype(np.float32)
def sonido():
    from beagle_sonidos import suena_de; SUENA = {'el': suena_de(False), 'ella': suena_de(True)}; T = sum(P.DURA)/P.FPS; X = np.zeros((int(T*SR) + SR*6, 2), np.float32); db = json.load(open(PR + 'indice.json'))['volumen_db']; de = json.load(open(EF + 'indice.json'))['volumen_db']; az = random.Random(5); t0 = 0; IN = {}
    def pon(t, y, v, pan=0.0, hasta=None):
        if t < 0: y = y[int(-t*SR):]; t = 0
        i = int(t*SR); y = y[:len(X) - i]
        if hasta is not None and t + len(y)/SR > hasta: n = max(1, int((hasta - t)*SR)); y = y[:n].copy(); q = min(len(y), int(.25*SR)); y[-q:] *= np.linspace(1, 0, q)
        X[i:i + len(y), 0] += y*v*np.cos((pan + 1)*np.pi/4)*1.3; X[i:i + len(y), 1] += y*v*np.sin((pan + 1)*np.pi/4)*1.3
    for (n, D, f, r, so), k in zip(P.ESC, P.DURA):
        IN[n] = t0; D = k/P.FPS; dos = len({s[0] for s in so} & {'el', 'ella'}) == 2
        for s in so:
            if s[0] in ('el', 'ella'):
                for x in SUENA[s[0]].get(s[1], []):
                    q = x[0]; t = s[2] + x[1]
                    C_ = PR if os.path.exists(PR + q + '.ogg') else PRN
                    if os.path.exists(C_ + q + '.ogg') and (t > -.3): pon(t0 + t, lee(C_ + q + '.ogg'), 10**({**de, **db}.get(q, -12)/20)*1.9, (-.35 if s[0] == 'el' else .35) if dos else 0, t0 + D + .25)
            elif s[0] == 'an': pon(t0 + s[2], lee(PR + 'bea_' + s[1] + '.ogg'), 10**(db.get('bea_' + s[1], -8)/20)*s[3]*1.35, 0, t0 + D + .35)          # lo que suena en sus tiros
            elif s[0] == 'ef': pon(t0 + s[2], tono(lee(EF + s[1] + '.ogg'), s[4]), 10**(de.get(s[1], -8)/20)*s[3]*1.3, 0, t0 + D + .35)
            elif s[0] == 'pasos':
                t = s[2] + .1
                while t < s[3]: pon(t0 + t, tono(lee(EF + f'paso_piedra_{az.randint(1, 3)}.ogg'), az.uniform(.95, 1.15)), .55, az.uniform(-.3, .3)); t += s[1]
        t0 += D
    n = int(T*SR); X = X[:n]; m = MU.tema((IN['se_viste'], IN['andar'], IN['basico'], IN['siente1'], IN['cierre']), T); m = m[:n]
    e = np.abs(X).max(1); b = int(.05*SR); e = e[:len(e)//b*b].reshape(-1, b).max(1); s = np.zeros(len(e)); a = 0
    for i, v in enumerate(e): a = max(v, a*.86); s[i] = a
    s = np.interp(np.arange(n)/b, np.arange(len(s)) + .5, s); m = m/np.abs(m).max()*.62; Y = X + m*(1 - .55*np.clip(s/.35, 0, 1))[:, None]; q = np.ones(n); z = int(1.3*SR); q[-z:] = np.linspace(1, 0, z); return (Y*q[:, None]).astype(np.float32)
if __name__ == '__main__':
    D, sal = sys.argv[1:3]; W = estudio.CI.DATOS + '/sonido_beagle.wav'; Y = sonido(); Y = Y/np.abs(Y).max()*.95; import wave; w = wave.open(W, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y*32767).astype(np.int16).tobytes()); w.close()
    print('sonido', len(Y)/SR, flush=True)
    if len(sys.argv) > 3: sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1280x720', '-r', str(P.FPS), '-i', '-', '-i', W, '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-crf', os.environ.get('CRF', '25'), '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', sal], stdin=subprocess.PIPE)
    tot = sum(P.DURA); g = 0
    for (n, T, f, r, so), k in zip(P.ESC, P.DURA):
        ant = None; t1 = 0
        for i in range(k):
            im = cv2.imread(f'{D}/{n}_{i:04d}.jpg').astype(np.float32); q = r(i/P.FPS)
            if q != ant: t1 = i if (ant is None or q is None or q[1] != ant[1]) else t1 - 99; ant = q
            if q: c, a = rotulo(q); u = min(1, (i - t1 + 1)/5); im = im*(1 - (1 - a)*u) + c*u
            u = min(1, (g + 1)/10, (tot - g)/20); g += 1; ff.stdin.write((im*u).clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); print('listo', ff.wait(), os.path.getsize(sal)/1e6, 'MB')

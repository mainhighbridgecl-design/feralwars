"""Antes y ahora, uno al lado del otro.  python3 monta_ab.py salida.mp4 [crf]   lee /tmp/peli/ab.json (escenas, rótulos y pausas con círculo)"""
import json, math, os, subprocess, sys, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/tmp/peli'); from lado import leer
W, H, F = 1280, 720, 30; R_ = '/home/claude/gatos-vs-perros'; LETRA = R_ + '/juego/fuentes/Montserrat.ttf'; MUS = R_ + '/juego/audio/musica/'
def fuente(t, n): f = ImageFont.truetype(LETRA, t); f.set_variation_by_name(n); return f
ORO, BLANCO, CREMA = (255, 206, 92), (255, 255, 255), (255, 240, 214)
def recorta(im): z = np.array(im); ys, xs = np.where(z[..., 3] > 0); return z[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint16), int(ys.min()), int(xs.min())
def rotulo(grande, chico='', tam=40):
    B, C = fuente(tam, 'Black'), fuente(24, 'Bold'); im = Image.new('RGBA', (W, H)); so = Image.new('RGBA', (W, H)); d, s = ImageDraw.Draw(im), ImageDraw.Draw(so); y = H - 34 - tam*1.12 - (32 if chico else 0)
    for tx, f, col in ((grande, B, BLANCO), (chico, C, CREMA)):
        if not tx: continue
        x = (W - f.getlength(tx))/2; s.text((x, y + 2), tx, font=f, fill=(18, 10, 24, 255), stroke_width=7, stroke_fill=(18, 10, 24, 255)); d.text((x, y), tx, font=f, fill=(*col, 255), stroke_width=2, stroke_fill=(38, 22, 40, 255)); y += tam*1.16
    so = so.filter(ImageFilter.GaussianBlur(5)); a = np.array(so)[..., 3]*.74; o = Image.merge('RGBA', (*[Image.new('L', (W, H), v) for v in (18, 10, 24)], Image.fromarray(a.astype(np.uint8)))); o.alpha_composite(im); return recorta(o)
def placa(tx, x, col):
    f = fuente(26, 'Black'); an = f.getlength(tx); im = Image.new('RGBA', (W*2, H*2)); d = ImageDraw.Draw(im); g = fuente(52, 'Black'); an = g.getlength(tx); d.rounded_rectangle((x*2 - an/2 - 32, 34, x*2 + an/2 + 32, 122), 44, fill=(*col, 235)); d.text((x*2 - an/2, 44), tx, font=g, fill=(255, 255, 255, 255)); return recorta(im.resize((W, H), Image.LANCZOS))
def poner(cu, R, a):
    z, y0, x0 = R; h, w = z.shape[:2]; q = cu[y0:y0 + h, x0:x0 + w]; al = (z[..., 3:].astype(np.uint32)*int(a*256) >> 8); q[:] = ((z[..., :3]*al + q.astype(np.uint32)*(255 - al) + 127)//255).astype(np.uint8)
def aro(cu, x, y, r, col, u):
    r = r*(1 + .7*(1 - min(1, u/.18))**2); a = min(1, u/.12)
    if a <= 0: return
    c = cu.copy(); p = (int(x*16), int(y*16)); cv2.circle(c, p, int(r*16), (20, 12, 26), 11, cv2.LINE_AA, 4); cv2.circle(c, p, int(r*16), col, 6, cv2.LINE_AA, 4); cv2.addWeighted(c, a, cu, 1 - a, 0, cu)
def main():
    G = json.load(open('/tmp/peli/ab.json')); sal = sys.argv[1]; crf = sys.argv[2] if len(sys.argv) > 2 else '21'; tmp = '/tmp/peli/ab_mudo.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(F), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    PA, PN = placa('ANTES', 320, (168, 52, 60)), placa('AHORA', 960, (34, 128, 92)); total = 0; cola = []; CRUZ = 6; donde = {}; gol = []
    def saca(c): nonlocal total; enc.stdin.write(c.tobytes()); total += 1
    for ie, e in enumerate(G['escenas']):
        n = e['n']; ROT = [(r[0], r[1], rotulo(*r[2:])) for r in e['rotulos']]; pau = {int(round(p['t']*json.load(open(f'/tmp/peli/e/c_{n}_a.json')).get('fps', 30))): p for p in e.get('pausas', [])}; nueva = []; donde[n] = total; i = 0; i0, i1 = e.get('de', 0), e.get('a', 1e9); ult = None
        def arma(a, b): c = np.hstack([a, b]); c[:, 637:643] = (24, 14, 30); c[:, 639:641] = ORO; return np.ascontiguousarray(c)
        for k, ((ta, a), (tb, b)) in enumerate(zip(leer(f'c_{n}_a'), leer(f'c_{n}_n'))):
            if not i0 <= ta <= i1: continue
            base = arma(a, b); veces = 1 + (int(round(pau[k].get('dura', 1.2)*F)) if k in pau else 0)
            for v in range(veces):
                c = base if veces == 1 else base.copy()
                if v:
                    p = pau[k]; u = v/F
                    for x, y, r in p['mal']: aro(c, x, y, r, (255, 74, 74), u)
                    for x, y, r in p['bien']: aro(c, x + 640, y, r, (104, 232, 150), u - .25)
                    if v == 6: gol.append(total + len(nueva))
                poner(c, PA, 1); poner(c, PN, 1)
                for t0, t1, q in ROT:
                    if t0 - .01 <= ta <= t1: poner(c, q, 1)
                if i < len(cola): z = (i + 1)/(len(cola) + 1); c = cv2.addWeighted(cola[i], 1 - z, c, z, 0)
                nueva.append(c); i += 1
                if len(nueva) > CRUZ: saca(nueva.pop(0))
        if ie == len(G['escenas']) - 1:
            for j, c in enumerate(nueva): saca(c)
            cola = []
        else: cola = nueva
        print(n, 'cuadros', i, 'desde', round(donde[n]/F, 2), flush=True)
    enc.stdin.close(); enc.wait(); SR = 48000; L = int(total/F*SR)
    q = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-stream_loop', '3', '-i', MUS + G.get('musica', 'pueblo.ogg'), '-t', str(total/F), '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float32)/32768; mix = np.zeros((L, 2), np.float32); mix[:len(q[:L])] = q[:L]*(10**(-20/20)/max(1e-6, np.sqrt((q**2).mean())))
    for g in gol:                                             # una nota corta cuando aparece cada círculo
        t = np.arange(int(.5*SR))/SR; s = sum(np.sin(2*np.pi*f*t)*np.exp(-t*d)*w for f, d, w in ((1318.5, 9, .5), (1975.5, 11, .3), (2637, 16, .15))).astype(np.float32)*.16; k = int(g/F*SR); m = min(len(s), L - k)
        if m > 0: mix[k:k + m] += s[:m, None]
    k = int(1.2*SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]; k = int(.3*SR); mix[:k] *= np.linspace(0, 1, k)[:, None]
    with wave.open('/tmp/peli/ab.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1)*32767).astype(np.int16).tobytes())
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', '/tmp/peli/ab.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):])
    ln = f"loudnorm=I=-14:TP=-1.5:LRA=14:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', '/tmp/peli/ab.wav', '-c:v', 'copy', '-af', ln, '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', sal], check=True); print(sal, round(total/F, 1), 's', os.path.getsize(sal)//1024, 'KB')
if __name__ == '__main__': main()

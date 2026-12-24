"""Une las escenas filmadas: rótulos, fundidos y sonido.  python3 monta.py salida.mp4 [escenas,...] [crf]"""
import json, os, subprocess, sys, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, F = 1280, 720, 30; V = '/tmp/peli/v'; LETRA = '/home/claude/gatos-vs-perros/juego/fuentes/Montserrat.ttf'; MUS = '/home/claude/gatos-vs-perros/juego/audio/musica/'
def fuente(t, n):
    f = ImageFont.truetype(LETRA, t); f.set_variation_by_name(n); return f
ORO, BLANCO, CREMA = (255, 206, 92), (255, 255, 255), (255, 240, 214)
def rotulo(grande, chico='', seccion='', donde='izq', tam=54):
    """Una placa transparente: sección en oro, nombre en grande y cuándo pasa."""
    A = fuente(24, 'ExtraBold'); B = fuente(tam, 'Black'); C = fuente(27, 'Bold'); im = Image.new('RGBA', (W, H)); so = Image.new('RGBA', (W, H)); d, s = ImageDraw.Draw(im), ImageDraw.Draw(so)
    al = (30 if seccion else 0) + tam*1.08 + (36 if chico else 0); y = H - 44 - al
    if donde == 'centro': y = H*.70
    def pon(tx, f, col, y, sep=0):
        an = sum(f.getlength(c) + sep for c in tx) - sep if sep else f.getlength(tx); x = 54 if donde == 'izq' else (W - an)/2 if donde == 'centro' else donde - an/2
        for q, dx in ((s, 0), (d, 0)):
            xx = x
            for c in (tx if sep else [tx]):
                if q is s: q.text((xx, y + 2), c, font=f, fill=(18, 10, 24, 255), stroke_width=7, stroke_fill=(18, 10, 24, 255))
                else: q.text((xx, y), c, font=f, fill=(*col, 255), stroke_width=2, stroke_fill=(38, 22, 40, 255))
                xx += f.getlength(c) + sep
    if seccion: pon(seccion, A, ORO, y, 4); y += 30
    pon(grande, B, BLANCO, y); y += tam*1.16
    if chico: pon(chico, C, CREMA, y)
    so = so.filter(ImageFilter.GaussianBlur(5)); a = np.array(so)[..., 3:]*.72; o = Image.merge('RGBA', (*[Image.new('L', (W, H), v) for v in (18, 10, 24)], Image.fromarray(a[..., 0].astype(np.uint8)))); o.alpha_composite(im)
    z = np.array(o); ys, xs = np.where(z[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return z[y0:y1, x0:x1].astype(np.uint16), y0, x0
def poner(cu, R, a, dx=0):
    z, y0, x0 = R; x0 = x0 + dx; h, w = z.shape[:2]; c0 = max(0, -x0); w = min(w, W - x0); q = cu[y0:y0 + h, x0 + c0:x0 + w]; al = (z[:, c0:w, 3:].astype(np.uint32)*int(a*256) >> 8); q[:] = ((z[:, c0:w, :3]*al + q.astype(np.uint32)*(255 - al) + 127)//255).astype(np.uint8)
def e(n): return json.load(open(f'/tmp/peli/e/{n}.json'))
def habs(n, sec, NOM):
    d = e(n); h = [(c[0] - .18, c[2]) for c in d['cosas'] if c[1] == 'hab']; return [(max(0, t + .02), (h[i + 1][0] if i + 1 < len(h) else d['dura']) - .04, NOM[k], '', sec) for i, (t, k) in enumerate(h)]
N = {'tajo_giratorio': 'Tajo giratorio', 'embestida': 'Embestida', 'estocada_del_leon': 'Estocada del león', 'golpe_partidor': 'Golpe partidor', 'corte_del_rey': 'Corte del rey', 'grito_de_guerra': 'Grito de guerra', 'muro_de_acero': 'Muro de acero', 'golpe_de_pomo': 'Golpe de pomo', 'segundo_aliento': 'Segundo aliento', 'fortaleza': 'Fortaleza', 'rugido': 'Rugido', 'salto_aplastante': 'Salto aplastante', 'tajo_doble': 'Tajo doble', 'torbellino_de_acero': 'Torbellino de acero', 'furia_del_bosque': 'Furia del bosque'}
S = 'LO QUE SIENTE'; O = 'CUANDO NADIE LO APURA'
T = {'titulo': [(.5, 4.3, 'MAINE COON', 'Corazón de león, dentro del juego', '', 'centro', 78)],
     'antes': [(.35, 4.4, 'AHORA', '', '', 380, 46), (.35, 4.4, 'ANTES', '', '', 860, 46)],
     'corre': [(.2, 5.1, 'Corre, salta y frena', 'la cola, la capa y la melena van detrás', '')],
     'pelea': [(.2, 7.3, 'Jugando', 'con la cámara del juego', '', 'izq', 44)],
     'hab_mandoble': habs('hab_mandoble', 'MANDOBLE', N), 'hab_defensa': habs('hab_defensa', 'DEFENSA', N), 'hab_furia': habs('hab_furia', 'FURIA', N),
     'ropa': [(.1, 1.36, 'Normal', '', 'LO QUE LLEVA PUESTO'), (1.44, 2.76, 'Superior', '', 'LO QUE LLEVA PUESTO'), (2.84, 4.16, 'Épico', '', 'LO QUE LLEVA PUESTO'), (4.24, 5.8, 'Legendario', '', 'LO QUE LLEVA PUESTO')],
     'monta': [(.2, 3.4, 'Montado', '', '')],
     'emo1': [(.45, 2.05, 'Se asusta', 'si le pegan cuando está tranquilo', S), (2.2, 4.45, 'Se enoja', 'si la pelea lo dejó mal parado', S), (4.6, 6.95, 'Se ríe', 'a veces, cuando gana', S), (7.1, 9.9, 'Posa orgulloso', 'cuando derrota a un jefe', S), (10.05, 12.85, 'Y lo baila', 'después de posar', S), (13.0, 15.5, 'Celebra', 'cuando sube de nivel', S)],
     'emo2': [(.15, 2.95, 'Cae', 'cuando lo derrotan', S), (3.1, 6.5, 'Se pone triste', 'cuando lo reviven', S), (6.65, 8.35, 'Aguanta herido', 'con poca vida', S), (8.5, 10.0, 'Ve estrellas', 'si lo aturden', S)],
     'emo3': [(.9, 4.2, 'Saluda', 'al amigo que llega', S), (4.4, 7.4, 'Ronronea', 'si se quedan juntos un rato', S)],
     'ocio1': [(.15, 3.15, 'Se lame', '', O), (3.3, 5.85, 'Se peina la melena', '', O), (6.0, 10.6, 'Juega con su ovillo', 'mira que nadie lo vea', O), (10.8, 13.3, 'Se estira', '', O)],
     'ocio2': [(.15, 2.3, 'Se sienta', '', O), (2.5, 6.1, 'Y se duerme', '', O)]}
ORDEN = ['titulo', 'antes', 'corre', 'pelea', 'hab_mandoble', 'hab_defensa', 'hab_furia', 'ropa', 'monta', 'emo1', 'emo2', 'emo3', 'ocio1', 'ocio2']
MUSICA = [('titulo.ogg', 'titulo', 0), ('jefe.ogg', 'pelea', 0), ('puerto.ogg', 'ropa', 0), ('pueblo.ogg', 'emo1', 0)]
GAN = {'titulo': 1.7, 'corre': 1.15, 'pelea': .62, 'hab_mandoble': .95, 'hab_defensa': .74, 'hab_furia': .88, 'ropa': 1.3, 'monta': 1.3, 'emo1': 1.05, 'emo2': 1.0, 'emo3': 1.7, 'ocio1': 1.9, 'ocio2': 1.7}   # lo que suena en cada escena, parejo
CRUZ = 7                                                     # cuadros de fundido entre escenas
def leer(n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{V}/{n}.avi', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10**8); k = 0; vio = False; largo = int(round(e(n)['dura']*F))
    ini = None; hechos = 0
    while True:
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3: break
        c = np.frombuffer(b, np.uint8).reshape(H, W, 3); m = c[::60, ::60].reshape(-1, 3).mean(0); mag = m[0] > 215 and m[1] < 45 and m[2] > 215
        if mag: vio = True
        elif vio:
            if ini is None: ini = k; yield ini
            if hechos < largo: yield c.copy(); hechos += 1
            else: break
        k += 1
    p.stdout.close(); p.terminate(); p.wait()
def main():
    sal = sys.argv[1]; orden = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else ORDEN; crf = sys.argv[3] if len(sys.argv) > 3 else '24'
    tmp = '/tmp/peli/mudo.mp4'; enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(F), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-crf', crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    SR = 48000; total = 0; donde = {}; pistas = []; cola = []
    for ie, n in enumerate(orden):
        R = [(t0, t1, rotulo(g, c, s, *(r or ('izq', 54)))) for t0, t1, g, c, s, *r in T[n]]; it = leer(n); ini = next(it); i = 0; donde[n] = total; nueva = []
        for cu in it:
            t = i/F
            for t0, t1, q in R:
                if t0 - .01 <= t <= t1:
                    a = min(1, (t - t0)/.2, (t1 - t)/.14); a = max(0, a); poner(cu, q, a, int(-26*(1 - min(1, (t - t0)/.24))**3))
            if ie == len(orden) - 1 and t > e(n)['dura'] - .8: cu = (cu*max(0, (e(n)['dura'] - t)/.8)).astype(np.uint8)
            if ie == 0 and i < 10: cu = (cu*(i/10)).astype(np.uint8)
            if i < len(cola): k = (i + 1)/(len(cola) + 1); cu = cv2.addWeighted(cola[i], 1 - k, cu, k, 0)
            nueva.append(cu)
            if len(nueva) > CRUZ or ie == len(orden) - 1: enc.stdin.write(nueva.pop(0).tobytes()); total += 1
            i += 1
        for c in nueva if ie == len(orden) - 1 else []: enc.stdin.write(c.tobytes()); total += 1
        cola = [] if ie == len(orden) - 1 else nueva
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{V}/{n}.avi', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float32)/32768
        a = a[int(ini/F*SR):int((ini + i)/F*SR)].copy(); r = int(.03*SR); a[:r] *= np.linspace(0, 1, r)[:, None]; r = min(len(a), int(CRUZ/F*SR)); a[-r:] *= np.linspace(1, 0, r)[:, None]; a *= GAN.get(n, 1); pistas.append((donde[n], a)); print(n, 'cuadros', i, 'desde', round(donde[n]/F, 2), flush=True)
    enc.stdin.close(); enc.wait(); L = int(total/F*SR); fx = np.zeros((L + SR, 2), np.float32)
    for f0, a in pistas: k = int(f0/F*SR); m = min(len(a), len(fx) - k); fx[k:k + m] += a[:m]
    mu = np.zeros((L + SR, 2), np.float32); M = [m for m in MUSICA if m[1] in donde]
    for i, (arch, n, dv) in enumerate(M):
        a = int(donde[n]/F*SR); b = int(donde[M[i + 1][1]]/F*SR) if i + 1 < len(M) else L; q = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-stream_loop', '2', '-i', MUS + arch, '-t', str((b - a)/SR + .8), '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16).reshape(-1, 2).astype(np.float32)/32768
        k = int(.5*SR); en = np.ones(len(q), np.float32); en[:k//2] = np.linspace(0, 1, k//2); en[-k:] = np.linspace(1, 0, k); m = min(len(q), len(mu) - a); rms = np.sqrt((q**2).mean()); mu[a:a + m] += q[:m]*en[:m, None]*(10**((-21.5 + dv)/20)/rms)
    # la música se agacha cuando suena algo
    blo = SR//50; e_ = np.sqrt(np.add.reduceat((fx**2).mean(1), np.arange(0, len(fx), blo))/blo); g = 1/(1 + (e_/.05)**1.1*.9); s = np.zeros_like(g); x = 1.0
    for i, v in enumerate(g): x += (v - x)*(.5 if v < x else .05); s[i] = x
    s = np.interp(np.arange(len(fx)), np.arange(len(s))*blo, s); mix = (fx*1.25 + mu*s[:, None])[:L]; k = int(.9*SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
    with wave.open('/tmp/peli/mezcla.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix*.6, -1, 1)*32767).astype(np.int16).tobytes())
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', '/tmp/peli/mezcla.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):]); print({k: j[k] for k in ('input_i', 'input_tp', 'input_lra')})
    ln = f"loudnorm=I=-14:TP=-1.5:LRA=14:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=false"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', '/tmp/peli/mezcla.wav', '-c:v', 'copy', '-af', ln, '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', sal], check=True)
    print(sal, round(total/F, 1), 's', os.path.getsize(sal)//1024, 'KB')
main()

"""Video: el Espectro de la Marea se mueve mientras ataca.
- Burbuja abisal: mientras la carga se mueve más lento (la mitad de su velocidad).
- Cañón de marea: mientras carga y dispara se mueve a su velocidad normal; el chorro sigue al objetivo y lo empuja.
El espectro rodea al objetivo de frente (así el objetivo queda donde lo esperan los clips: 2,26 m adelante)."""
import sys, os, math, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2, vfx, marea
from PIL import Image, ImageDraw, ImageFont
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')
FC = '/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
W, H, FPS = 1280, 720, 30
V_NORMAL = 0.7            # velocidad normal del espectro en la demostración (m/s)
LENTO = 0.5               # mientras carga la burbuja abisal se mueve a la mitad
DIST = 2.26

def F(p, s, w=600):
    f = ImageFont.truetype(p, s)
    if 'Montserrat' in p:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f

def matriz(pos, yaw, ladeo=0.0):
    c, s = math.cos(yaw), math.sin(yaw)
    Ry = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    cl, sl = math.cos(ladeo), math.sin(ladeo)
    Rz = np.array([[cl, -sl, 0], [sl, cl, 0], [0, 0, 1]])
    M = np.eye(4); M[:3, :3] = Ry @ Rz; M[:3, 3] = pos
    return M

class Colocada:
    """La escena del espectro puesta en el mundo con una ubicación que cambia en el tiempo."""
    def __init__(self, esc, ubicar, congelar=(), t_cong=None):
        self.esc = esc; self.ubicar = ubicar; self.nodos = esc.nodos; self.anims = esc.anims
        self.cong = {i for i, n in enumerate(esc.nodos) if n['name'] in congelar}; self.t_cong = t_cong
    def pose(self, anim, t):
        m = self.esc.pose(anim, t); P = self.ubicar(t)
        Pc = self.ubicar(self.t_cong) if self.t_cong is not None and t > self.t_cong else P
        return {i: (Pc if i in self.cong else P) @ m[i] for i in m}

def plan_orbe(dur=3.5, th0=0.32):
    """Rodea al objetivo a 2,26 m: velocidad normal, a la mitad mientras carga, normal después de lanzar."""
    dt = 1/240; ts = np.arange(0, dur + dt, dt); th = [th0]
    def v(t):
        f = marea.suave((t - 0.3)/0.2)*(1 - marea.suave((t - marea.T_SUELTA)/0.25))
        return V_NORMAL*(1 - (1 - LENTO)*f)
    for t in ts[1:]: th.append(th[-1] - v(t)*dt/DIST)
    th = np.array(th)
    def ubicar(t):
        a = float(np.interp(t, ts, th)); u = np.array([math.sin(a), 0, math.cos(a)])
        return matriz(-DIST*u, a, math.radians(7)*v(t)/V_NORMAL)
    return ubicar, v

def plan_rayo(dur=5.8, th0=-0.25):
    """Se mueve a velocidad normal (primero a un lado y después al otro) mientras el chorro empuja al objetivo."""
    dt = 1/240; ts = np.arange(0, dur + dt, dt)
    def v(t): return V_NORMAL*(1 - 2*marea.suave((t - 2.5)/0.5))     # cambia de lado a los 2,5 s
    C = np.zeros(3); th = th0; Cs = [C.copy()]; ths = [th]; dz_prev = 0.0
    for t in ts[1:]:
        dz, _, _ = marea.empuje(t)
        r = DIST + dz; u = np.array([math.sin(th), 0, math.cos(th)])
        C = C + u*(dz - dz_prev); dz_prev = dz
        th = th - v(t)*dt/r
        Cs.append(C.copy()); ths.append(th)
    Cs = np.array(Cs); ths = np.array(ths)
    def ubicar(t):
        a = float(np.interp(t, ts, ths)); c = np.array([np.interp(t, ts, Cs[:, k]) for k in range(3)])
        dz, _, _ = marea.empuje(t); u = np.array([math.sin(a), 0, math.cos(a)])
        return matriz(c - (DIST + dz)*u, a, math.radians(7)*v(t)/V_NORMAL)
    return ubicar, v

def piso():
    """Baldosas de 1 m (en losas de 4 m) para que se note cuánto se mueve."""
    out = []; y = 0.002
    for i in range(-3, 3):
        for k in range(-3, 3):
            x0, z0 = i*4.0, k*4.0
            esq = [np.array([x0, y, z0]), np.array([x0 + 4, y, z0]), np.array([x0 + 4, y, z0 + 4]), np.array([x0, y, z0 + 4])]
            out.append((esq, vfx.TEX['cuadricula'], [0.7, 0.82, 1.0, 0.16], False))
    return out

ESCENAS = [dict(clip='Burbuja_abisal', t0=0.0, t1=3.5, plan=plan_orbe, congelar=('Orbe', 'Choque'), t_cong=marea.T_SUELTA,
                cam=camara(giro=0.0, altura=0.42, distancia=5.6, foco=(0, 0.7, -1.2)),
                etq='BURBUJA ABISAL  ·  mientras la carga se mueve más lento', sub='a la mitad de su velocidad; al lanzarla vuelve a la normal'),
           dict(clip='Canon_de_marea', t0=0.0, t1=5.8, plan=plan_rayo, congelar=(), t_cong=None,
                cam=camara(giro=0.55, altura=0.5, distancia=6.8, foco=(0, 0.6, -0.6)),
                etq='CAÑÓN DE MAREA  ·  se mueve a su velocidad normal mientras carga y dispara',
                sub='el chorro sigue al objetivo, lo empuja y al final lo tira')]

def cuadro(esc_b, sim, col, e, t, w=W, h=H):
    mundo = col.pose(e['clip'], t)
    P, planos = sim.particulas(t)
    return render(esc_b, mundo, W=w, H=h, cam=e['cam'], particulas=P, planos=piso() + planos, luces=sim.luces(t))

def preparar(e):
    CTX = E2.Ctx(f'{BASE}/src/Godot/Demo.glb'); A = vfx.anclas_cuerpo(CTX)
    esc_b = Escena(f'{BASE}/v5/Demo_Agua.glb')
    ubicar, _ = e['plan']()
    col = Colocada(esc_b, ubicar, e['congelar'], e['t_cong'])
    sim = vfx.Simulador(col, vfx.efectos_de('Agua', A, version=5), fps=FPS); sim.fijar(e['clip'])
    return esc_b, col, sim

def escena(i, salida):
    e = ESCENAS[i]; esc_b, col, sim = preparar(e)
    tmp = salida.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    f1 = F(FC, 34); f2 = F(FM, 17); f3 = F(FM, 20, 700); f4 = F(FM, 16, 500)
    n = int(round((e['t1'] - e['t0'])*FPS))
    for k in range(n):
        t = e['t0'] + k/FPS
        im = Image.fromarray(cuadro(esc_b, sim, col, e, t)); d = ImageDraw.Draw(im)
        d.text((40, 34), 'Espectro de la Marea', font=f1, fill=(240, 243, 250))
        d.text((42, 80), 'AGUA', font=f2, fill=(47, 224, 208))
        d.text((40, H - 76), e['etq'], font=f3, fill=(245, 247, 252))
        d.text((41, H - 46), e['sub'], font=f4, fill=(170, 225, 245))
        p.stdin.write(im.tobytes())
    p.stdin.close(); r = p.wait()
    if r == 0: os.replace(tmp, salida)
    return r

def audio(salida):
    trozos = []
    for e in ESCENAS:
        with wave.open(f'{BASE}/salida/audio_Marea/{e["clip"]}.wav') as wv:
            tasa = wv.getframerate(); x = np.frombuffer(wv.readframes(wv.getnframes()), np.int16)
        n = int(round((e['t1'] - e['t0'])*FPS))*tasa//FPS; a = int(round(e['t0']*tasa))
        seg = x[a:a + n]
        if len(seg) < n: seg = np.concatenate([seg, np.zeros(n - len(seg), np.int16)])
        f = np.ones(n); m = int(0.01*tasa); f[:m] = np.linspace(0, 1, m); f[-m:] = np.linspace(1, 0, m)
        trozos.append((seg*f).astype(np.int16))
    with wave.open(salida, 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(tasa); wv.writeframes(np.concatenate(trozos).tobytes())

if __name__ == '__main__':
    out = f'{BASE}/video_mover'; os.makedirs(out, exist_ok=True)
    if sys.argv[1] == 'prueba':
        i = int(sys.argv[2]); e = ESCENAS[i]; esc_b, col, sim = preparar(e)
        ts = [float(x) for x in sys.argv[3].split(',')]
        ims = [Image.fromarray(cuadro(esc_b, sim, col, e, t, 640, 360)) for t in ts]
        o = Image.new('RGB', (640*3, 360*((len(ims) + 2)//3)))
        for k, im in enumerate(ims):
            ImageDraw.Draw(im).text((6, 6), f'{e["clip"]} {ts[k]}', fill=(255, 255, 255)); o.paste(im, ((k % 3)*640, (k//3)*360))
        o.save(f'{out}/prueba_{i}.jpg', quality=88)
    elif sys.argv[1] == 'audio':
        audio(f'{out}/sonido.wav')
    else:
        for a in sys.argv[1:]: print('escena', a, escena(int(a), f'{out}/seg_{a}.mp4'), flush=True)

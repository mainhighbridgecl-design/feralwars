"""Video corto de las habilidades nuevas del Espectro de la Marea (v5), con sonido."""
import sys, os, math, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2, vfx
from PIL import Image, ImageDraw, ImageFont
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')
FC = '/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def F(p, s, w=600):
    f = ImageFont.truetype(p, s)
    if 'Montserrat' in p:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
W, H, FPS = 1280, 720, 30
CAM_TOQUE = camara(giro=-1.18, altura=0.31, distancia=3.15, foco=(0, 0.9, 0.5))
CAM_LADO = camara(giro=-1.42, altura=0.16, distancia=4.3, foco=(0, 0.84, 1.2))
CAM_RAYO = camara(giro=-1.42, altura=0.18, distancia=5.4, foco=(0, 0.8, 2.0))
MOJADO = '«Mojado»: recibe más daño eléctrico y menos daño de fuego'
CAM_LANZAS = camara(giro=-1.25, altura=0.22, distancia=4.6, foco=(0, 0.7, 1.0))
SEGMENTOS = [('Lanzas_de_marea', 0.3, 3.05, CAM_LANZAS, 'LANZAS DE MAREA  ·  clava la mano y brotan púas de agua bajo el oponente',
              'lo levantan en el aire; antes el suelo burbujea donde van a salir, así se puede esquivar')]

def piso():
    """Baldosas de 1 m (en losas de 4 m), igual que en video_mover2."""
    out = []; y = 0.002
    for i in range(-3, 3):
        for k in range(-3, 3):
            x0, z0 = i*4.0, k*4.0
            esq = [np.array([x0, y, z0]), np.array([x0 + 4, y, z0]), np.array([x0 + 4, y, z0 + 4]), np.array([x0, y, z0 + 4])]
            out.append((esq, vfx.TEX['cuadricula'], [0.7, 0.82, 1.0, 0.16], False))
    return out

def escena(salida, cuales=None):
    CTX = E2.Ctx(f'{BASE}/src/Godot/Demo.glb'); A = vfx.anclas_cuerpo(CTX)
    esc = Escena(f'{BASE}/v5/Demo_Agua.glb')
    sim = vfx.Simulador(esc, vfx.efectos_de('Agua', A, version=5), fps=FPS)
    tmp = salida.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    f1 = F(FC, 34); f2 = F(FM, 17); f3 = F(FM, 20, 700); f4 = F(FM, 16, 500)
    for i_, (an, t0, t1, cam, etq, sub) in enumerate(SEGMENTOS):
        if cuales is not None and i_ not in cuales: continue
        sim.fijar(an); sim.cache = {}
        n = int(round((t1 - t0)*FPS))
        for k in range(n):
            t = t0 + k/FPS
            P, planos = sim.particulas(t)
            im = Image.fromarray(render(esc, esc.pose(an, t), W=W, H=H, cam=cam, particulas=P, planos=piso() + planos, luces=sim.luces(t)))
            d = ImageDraw.Draw(im)
            d.text((40, 34), 'Espectro de la Marea', font=f1, fill=(240, 243, 250))
            d.text((42, 80), 'AGUA', font=f2, fill=(47, 224, 208))
            d.text((40, H - 76), etq, font=f3, fill=(245, 247, 252))
            d.text((41, H - 46), sub, font=f4, fill=(170, 225, 245))
            p.stdin.write(im.tobytes())
    p.stdin.close(); r = p.wait()
    if r == 0: os.replace(tmp, salida)
    return r

def audio(salida):
    trozos = []
    for an, t0, t1, _, _, _ in SEGMENTOS:
        with wave.open(f'{BASE}/salida/audio_Marea/{an}.wav') as wv:
            tasa = wv.getframerate(); x = np.frombuffer(wv.readframes(wv.getnframes()), np.int16)
        n = int(round((t1 - t0)*FPS))*tasa//FPS; a = int(round(t0*tasa))
        seg = x[a:a + n]
        if len(seg) < n: seg = np.concatenate([seg, np.zeros(n - len(seg), np.int16)])
        f = np.ones(n); m = int(0.01*tasa); f[:m] = np.linspace(0, 1, m); f[-m:] = np.linspace(1, 0, m)
        trozos.append((seg*f).astype(np.int16))
    with wave.open(salida, 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(tasa); wv.writeframes(np.concatenate(trozos).tobytes())

if __name__ == '__main__':
    out = f'{BASE}/video_marea'; os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ['audio']:
        audio(f'{out}/sonido.wav')
    else:
        for a in sys.argv[1:]:
            print('escena', a, escena(f'{out}/seg_{a}.mp4', [int(a)]), flush=True)

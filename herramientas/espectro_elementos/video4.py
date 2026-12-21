import os
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')   # carpeta con src/Godot (original), v4/ (modelos), salida/audio_*
"""Video corto de habilidades de los espectros v4: toque con carga, impacto, prisión que gira y estalla; orbe y drenaje nuevos.
Toque (con prisión), orbe y drenaje de cada elemento, con su sonido."""
import sys, os, math, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2, vfx
from PIL import Image, ImageDraw, ImageFont
FC = '/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def F(p, s, w=600):
    f = ImageFont.truetype(p, s)
    if 'Montserrat' in p:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
W, H, FPS = 1280, 720, 30
MODELOS = BASE + '/v4'
SALIDA = BASE + '/video4'
CAM_TOQUE = camara(giro=-1.18, altura=0.31, distancia=3.15, foco=(0, 0.84, 0.45))
CAM_LADO = camara(giro=-1.42, altura=0.16, distancia=4.15, foco=(0, 0.84, 1.13))
ELEMS = ['Fuego', 'Agua', 'Hielo', 'Naturaleza', 'Luz', 'Oscuridad', 'Sin_elemento']
CTX = E2.Ctx(BASE + '/src/Godot/Demo.glb')
ANCLAS = vfx.anclas_cuerpo(CTX)

def segmentos(e):
    c = E2.ELEMENTOS2[e]
    return [('Toque_de_la_muerte', 0.6, 2.95, CAM_TOQUE, 'TOQUE DE LA MUERTE  ·  deja «%s»' % c['estado']),
            ('Orbe_de_tormenta', 0.4, 2.8, CAM_LADO, c['orbe'].upper()),
            ('Drenaje_vital', 0.8, 3.4, CAM_LADO, 'DRENAJE VITAL')]
def tono(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def parpadeo(esc, base, t):
    """Las llamas y brasas laten (en Godot lo hace el script con la energía de emisión)."""
    for i, m in enumerate(esc.j['materials']):
        if i in base:
            m['extensions']['KHR_materials_emissive_strength']['emissiveStrength'] = base[i]*(0.82 + 0.18*math.sin(t*17 + i) + 0.1*math.sin(t*31 + 2*i))

def cuadro(esc, sim, an, t, cam, w=W, h=H):
    mundo = esc.pose(an, t)
    P, planos = sim.particulas(t)
    return render(esc, mundo, W=w, H=h, cam=cam, particulas=P, planos=planos, luces=sim.luces(t))

def escena(e, salida):
    c = E2.ELEMENTOS2[e]
    esc = Escena(f'{MODELOS}/Demo_{e}.glb')
    sim = vfx.Simulador(esc, vfx.efectos_de(e, ANCLAS), fps=FPS)
    base = {i: m['extensions']['KHR_materials_emissive_strength']['emissiveStrength'] for i, m in enumerate(esc.j['materials'])
            if m['name'].startswith(('Llama', 'Lava', 'Grieta', 'Polen', 'Destello'))}
    tmp = salida.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    f1 = F(FC, 34); f2 = F(FM, 17); f3 = F(FM, 20, 700)
    for an, t0, t1, cam, etq in segmentos(e):
        sim.fijar(an); sim.cache = {}
        n = int(round((t1 - t0)*FPS))
        for k in range(n):
            t = t0 + k/FPS
            parpadeo(esc, base, t)
            im = Image.fromarray(cuadro(esc, sim, an, t, cam))
            d = ImageDraw.Draw(im)
            d.text((40, 34), c['nombre'], font=f1, fill=(240, 243, 250))
            d.text((42, 80), e.replace('_', ' ').upper(), font=f2, fill=tono(c['luz']))
            d.text((40, H - 58), etq, font=f3, fill=(245, 247, 252))
            p.stdin.write(im.tobytes())
    p.stdin.close(); r = p.wait()
    if r == 0: os.replace(tmp, salida)
    return r

def audio(salida):
    """Sonido de cada tramo, recortado igual que la imagen."""
    trozos = []; tasa = None
    for e in ELEMS:
        for an, t0, t1, _, _ in segmentos(e):
            with wave.open(f'{BASE}/salida/audio_{e}/{an}.wav') as wv:
                tasa = wv.getframerate()
                x = np.frombuffer(wv.readframes(wv.getnframes()), np.int16)
            n = int(round((t1 - t0)*FPS))*tasa//FPS
            a = int(round(t0*tasa))
            seg = x[a:a + n]
            if len(seg) < n: seg = np.concatenate([seg, np.zeros(n - len(seg), np.int16)])
            f = np.ones(n); m = int(0.01*tasa); f[:m] = np.linspace(0, 1, m); f[-m:] = np.linspace(1, 0, m)
            trozos.append((seg*f).astype(np.int16))
    with wave.open(salida, 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(tasa); wv.writeframes(np.concatenate(trozos).tobytes())

if __name__ == '__main__':
    os.makedirs(SALIDA, exist_ok=True)
    if sys.argv[1] == 'prueba':
        import time
        e = sys.argv[2]
        esc = Escena(f'{MODELOS}/Demo_{e}.glb'); sim = vfx.Simulador(esc, vfx.efectos_de(e, ANCLAS), fps=FPS)
        for an, t, cam in [('Toque_de_la_muerte', 1.75, CAM_TOQUE), ('Drenaje_vital', 2.2, CAM_LADO)]:
            sim.fijar(an); t0 = time.time()
            Image.fromarray(cuadro(esc, sim, an, t, cam)).save(f'{SALIDA}/prueba_{e}_{an}.jpg', quality=90)
            print(an, round(time.time() - t0, 2), 's')
    elif sys.argv[1] == 'audio':
        audio(f'{SALIDA}/sonido.wav')
    else:
        for e in sys.argv[1:]:
            print(e, escena(e, f'{SALIDA}/seg_{e}.mp4'), flush=True)

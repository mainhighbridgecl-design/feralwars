"""Video del kit nuevo del Espectro de la Marea:
- Garrazo (ataque básico): un zarpazo con la mano derecha y otro con la izquierda a un gato que se le acerca.
- Reflujo: dos gatos se le tiran encima; se deshace en agua y se vuelve a formar desde otro charco, lejos.
- Cúpula de marea: tres gatos lo rodean y le pegan; la cúpula lo protege y al final revienta y los empuja.
Pone las poses en el mundo como lo hará el juego: la espera antes y después del clip, el salto del reflujo y los gatos
(los clips no traen desplazamiento)."""
import sys, os, math, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2, vfx, marea
import sonidos_marea as SN
from video_mover import F, FC, FM, piso
from video_mover2 import rot_y, rot_x, m4
from PIL import Image, ImageDraw
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')
W, H, FPS = 1280, 720, 30
GATOS = ['Blanco', 'Blanco1', 'Blanco2']
suave, sale = marea.suave, marea.sale


class Sim(vfx.Simulador):
    """Igual que el del juego, pero deja ver lo que pasa antes del clip (la espera)."""
    suelo = -0.01                     # el piso del juego tapa lo que cae bajo el suelo

    def mundo(self, t):
        k = int(round(t*self.fps*2)); clave = (self.anim, k)
        if clave not in self.cache:
            self.cache[clave] = self.esc.pose(self.anim, k/(self.fps*2))
        return self.cache[clave]


class Mundo:
    """La pose del clip puesta en el mundo: dónde está el espectro, hacia dónde mira y los gatos."""
    def __init__(self, esc, clip, espectro, gatos):
        self.esc = esc; self.nodos = esc.nodos; self.anims = esc.anims; self.clip = clip
        self.dur = esc.duracion(clip); self.espectro = espectro; self.gatos = gatos
        self.idx = {n['name']: i for i, n in enumerate(esc.nodos)}

    def pose(self, anim, t):
        m = self.esc.pose(anim, t) if 0.0 <= t <= self.dur else self.esc.pose('Idle_loop', t % 4.0)
        S, a = self.espectro(t)
        P = m4(rot_y(a), S)
        out = {i: P @ m[i] for i in m}
        for nb in GATOS:
            ib = self.idx[nb]
            if nb in self.gatos:
                pos, giro, incl, sq = self.gatos[nb](t)
                out[ib] = m4(rot_y(giro) @ rot_x(incl) @ np.diag([1 + 0.6*sq, 1 - sq, 1 + 0.6*sq]), pos)
            else:
                out[ib] = m4(np.eye(3)*0.002, np.array([0.0, -5.0, 0.0]))
        return out


def mira(desde, hacia):
    d = np.asarray(hacia, float) - np.asarray(desde, float); return math.atan2(d[0], d[2])

def bote(t, t0, t1, f=2.4):
    """Saltito de los pasos mientras camina entre t0 y t1."""
    return 0.025*abs(math.sin(2*math.pi*f*t))*suave((t - t0)/0.15)*(1 - suave((t - t1)/0.15))

def flinch(u):
    """Golpe que recibe un gato: (retrocede, se echa atrás, se aplasta)."""
    if u < 0: return 0.0, 0.0, 0.0
    atras = 0.13*sale(u/0.1)*(1 - suave((u - 0.25)/0.45))
    incl = math.radians(16)*sale(u/0.06)*math.exp(-max(0.0, u - 0.06)*6)
    sq = 0.07*math.sin(math.pi*u/0.16) if u < 0.16 else 0.0
    return atras, incl, sq


# ------------------------------------------------------------------ escenas
def escena_garrazo(lado):
    clip = marea.NOMBRE_GARRA[lado]
    sg = 1.0 if lado == 'D' else -1.0
    t0, t1 = (-0.4, 1.0) if lado == 'D' else (0.0, 1.3)
    def gato(t):
        d = 1.3 + (0.55*(1 - suave((t + 0.4)/0.45)) if lado == 'D' else 0.0)
        atras, incl, sq = flinch(t - marea.T_GOLPE_GARRA)
        u = t - marea.T_GOLPE_GARRA
        giro = sg*math.radians(14)*sale(u/0.07)*math.exp(-max(0.0, u - 0.07)*5) if u > 0 else 0.0
        y = bote(t, -0.45, 0.05) if lado == 'D' else 0.0
        return np.array([0.0, y, d + atras]), giro, incl, sq
    return dict(clip=clip, t0=t0, t1=t1, espectro=lambda t: (np.zeros(3), 0.0), gatos={'Blanco': gato},
                cam=camara(giro=-0.78, altura=0.26, distancia=3.7, foco=(0.0, 0.72, 0.62)),
                etq='GARRAZO  ·  ataque básico: un zarpazo con cada mano',
                sub='cuerpo a cuerpo, solo cuando se le acercan; alterna derecha e izquierda')

def escena_reflujo():
    A_ = np.zeros(3); B_ = np.array([-3.3, 0.0, -0.7])
    llegan = [np.array([1.25, 0.0, 0.38]), np.array([1.32, 0.0, -0.48])]
    salen = [np.array([3.6, 0.0, 0.7]), np.array([3.4, 0.0, -0.9])]
    def espectro(t):
        S = A_ if t < marea.T_SALTO else B_
        c = (gato_pos(0, t) + gato_pos(1, t))/2
        return S, mira(S, c)
    def gato_pos(k, t):
        u = suave((t + 0.9)/0.95)
        p = salen[k] + (llegan[k] - salen[k])*u
        if t > 1.45:                     # corren hacia donde salió
            v = min(1.0, (t - 1.45)/1.2)
            p = p + (B_ - p)*0.45*v*v
        return p
    def gato(k):
        def f(t):
            p = gato_pos(k, t); S, _ = espectro(t)
            base = mira(p, A_)
            if t < 0.5: g = base
            elif t < 1.15: g = base + math.radians(28)*math.sin(2*math.pi*(1.6 + 0.3*k)*(t - 0.5))*suave((t - 0.5)/0.15)
            else: g = base + (mira(p, B_) - base)*suave((t - 1.15)/0.3)
            y = bote(t, -0.95, 0.05) + bote(t, 1.45, 3.0)
            incl = -math.radians(8)*suave((t + 0.9)/0.2)*(1 - suave((t - 0.0)/0.2))      # se lanzan hacia adelante
            return p + np.array([0.0, y, 0.0]), g, incl, 0.0
        return f
    return dict(clip=marea.NOMBRE_REFLUJO, t0=-0.9, t1=2.4, espectro=espectro, gatos={'Blanco': gato(0), 'Blanco1': gato(1)},
                cam=camara(giro=0.08, altura=0.34, distancia=6.0, foco=(-0.85, 0.55, -0.1)),
                etq='REFLUJO  ·  cuando está en peligro se deshace en agua',
                sub='y se vuelve a formar desde otro charco, lejos de los que lo atacan')

def escena_cupula():
    golpes = {k: [tg for kk, tg in marea.GOLPES_CUPULA if kk == k] for k in range(3)}
    tr, tv = marea.T_REVIENTA_C, marea.T_VUELO_C
    def gato(k):
        a = math.radians(marea.ASEDIO[k]); u_ = np.array([math.sin(a), 0.0, math.cos(a)])
        def f(t):
            d = 3.1 + (marea.DIST_ASEDIO - 3.1)*suave((t + 0.8)/0.9)
            y = bote(t, -0.85, 0.1, 2.2 + 0.2*k); incl = 0.0; sq = 0.0
            for tg in golpes[k]:                       # se lanza contra la cúpula y rebota
                v = t - tg
                if -0.12 <= v < 0: w = sale((v + 0.12)/0.12)
                elif 0 <= v < 0.3: w = 1 - suave(v/0.3)
                else: continue
                d -= (marea.DIST_ASEDIO - marea.DIST_CONTACTO)*w; incl -= math.radians(12)*w; y += 0.04*math.sin(math.pi*min(1.0, (v + 0.12)/0.42))
                if 0 <= v < 0.12: sq += 0.05*math.sin(math.pi*v/0.12)
            if t >= tr:                                # la cúpula revienta: sale volando hacia atrás, cae y se levanta
                v = t - tr
                if v < tv:
                    w = v/tv; d = marea.DIST_ASEDIO + marea.EMPUJE_CUPULA*sale(w)
                    y = 0.45*math.sin(math.pi*w); incl = math.radians(55)*math.sin(math.pi*min(1.0, w*0.9))
                else:
                    v2 = v - tv
                    d = marea.DIST_ASEDIO + marea.EMPUJE_CUPULA + 0.15*sale(v2/0.3); y = 0.0
                    incl = math.radians(30)*(1 - suave((v2 - 0.15)/0.5))
                    if v2 < 0.18: sq = 0.12*math.sin(math.pi*v2/0.18)
            return u_*d + np.array([0.0, y, 0.0]), a, incl, sq
        return f
    return dict(clip=marea.NOMBRE_CUPULA, t0=-0.8, t1=6.1, espectro=lambda t: (np.zeros(3), 0.0),
                gatos={nb: gato(k) for k, nb in enumerate(GATOS)},
                cam=camara(giro=-0.26, altura=0.62, distancia=7.6, foco=(0.0, 0.5, 0.0)),
                etq='CÚPULA DE MAREA  ·  cuando lo rodean varios enemigos',
                sub='lo protege del daño unos 4 s; al final revienta y los empuja hacia atrás')

ESCENAS = [lambda: escena_garrazo('D'), lambda: escena_garrazo('I'), escena_reflujo, escena_cupula]


def preparar(e):
    CTX = E2.Ctx(f'{BASE}/src/Godot/Demo.glb'); A = vfx.anclas_cuerpo(CTX)
    esc_b = Escena(f'{BASE}/v6/Demo_Agua.glb')
    col = Mundo(esc_b, e['clip'], e['espectro'], e['gatos'])
    sim = Sim(col, vfx.efectos_de('Agua', A, version=5), fps=FPS); sim.fijar(e['clip'])
    return esc_b, col, sim

def cuadro(esc_b, sim, col, e, t, w=W, h=H):
    mundo = col.pose(e['clip'], t)
    P, planos = sim.particulas(t)
    return render(esc_b, mundo, W=w, H=h, cam=e['cam'], particulas=P, planos=piso() + planos, luces=sim.luces(t))

def escena(i, salida):
    e = ESCENAS[i](); esc_b, col, sim = preparar(e)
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


# ------------------------------------------------------------------ sonido
def leer_wav(nombre):
    with wave.open(f'{BASE}/salida/audio_Marea/{nombre}.wav') as wv:
        return np.frombuffer(wv.readframes(wv.getnframes()), np.int16).astype(np.float64)/32768

def audio(salida):
    x = np.concatenate([audio_escena(fe()) for fe in ESCENAS])
    with wave.open(salida, 'wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SN.SR); wv.writeframes((x*32767).astype(np.int16).tobytes())

def audio_escena(e):
    """Sonido de una escena (el del clip, más los golpes de los gatos en la cúpula), del largo exacto del video."""
    SR = SN.SR
    if True:
        n = int(round((e['t1'] - e['t0'])*FPS))*SR//FPS
        y = np.zeros(n)
        SN.poner(y, leer_wav(e['clip']), -e['t0'], 1.0)
        if e['clip'] == marea.NOMBRE_CUPULA:
            g = leer_wav('Cupula_golpe')
            for k, tg in marea.GOLPES_CUPULA:            # cada gato se lanza (zarpazo) y pega en la cúpula
                SN.poner(y, SN.soplo(0.12, 700, 2400)*0.9, tg - 0.13 - e['t0'], 0.35)
                SN.poner(y, g, tg - e['t0'], 0.9)
            tc = marea.T_REVIENTA_C + marea.T_VUELO_C - e['t0']
            m = int(0.22*SR)
            for k in range(3):                             # caen los tres
                SN.poner(y, np.sin(2*np.pi*(80 + 6*k)*np.arange(m)/SR)*SN.env(m, 0.002, 0.06), tc + 0.01*k, 0.55)
                SN.poner(y, SN.chapoteo(0.3, 3000, False), tc + 0.01*k, 0.3)
        f = np.ones(n); m = int(0.01*SR); f[:m] = np.linspace(0, 1, m); f[-m:] = np.linspace(1, 0, m)
        return np.clip(y*f, -1, 1)


if __name__ == '__main__':
    out = f'{BASE}/video_kit2'; os.makedirs(out, exist_ok=True)
    if sys.argv[1] == 'prueba':
        i = int(sys.argv[2]); e = ESCENAS[i](); esc_b, col, sim = preparar(e)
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

"""Video: el Espectro de la Marea carga y ataca mirando al oponente mientras se mueve hacia atrás, adelante o a los lados.
- Burbuja abisal: el oponente se acerca y el espectro retrocede cargando (a la mitad de su velocidad); la lanza al oponente.
- Cañón de marea: retrocede mientras carga y, disparando, se mueve a los lados y hacia adelante a velocidad normal;
  el chorro sigue al oponente, lo empuja y al final lo tira.
Hace lo que hará el código del juego: mueve al espectro, lo gira hacia el oponente, suelta la burbuja hacia donde está
el oponente y apunta y alarga el chorro hasta él (los clips no traen desplazamiento)."""
import sys, os, math, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vista import *
import espectro2 as E2, vfx, marea
from video_mover import F, FC, FM, piso
from PIL import Image, ImageDraw
BASE = os.environ.get('ESPECTRO', '/tmp/espectro')
W, H, FPS = 1280, 720, 30
V_NORMAL = 0.7            # velocidad normal del espectro en la demostración (m/s)
V_GATO = 0.9
DT = 1/240

def suave(u): return marea.suave(u)

def rot_y(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rot_x(a):
    c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rot_z(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def m4(R, p):
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def q2r(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def mezcla(t, tramos):
    """Velocidad del espectro: tramos (desde, hasta, dirección, rapidez) con bordes suaves."""
    out = []
    for t0, t1, dirf, rap in tramos:
        f = suave((t - t0)/0.25)*(1 - suave((t - t1)/0.25))
        if f > 0: out.append((dirf, rap*f))
    return out

def simular(dur, S0, C0, tramos_esp, gato_camina, empuja):
    """Integra las posiciones del espectro (S) y del oponente (C)."""
    ts = np.arange(0, dur + DT, DT); S = np.array(S0, float); C = np.array(C0, float)
    Ss, Cs = [S.copy()], [C.copy()]; dz_prev = 0.0
    for t in ts[1:]:
        d = C - S; d[1] = 0; dist = np.linalg.norm(d); u = d/dist; perp = np.array([u[2], 0, -u[0]])
        v = np.zeros(3)
        for dirf, rap in mezcla(t, tramos_esp): v += dirf(u, perp)*rap
        S = S + v*DT
        t0, t1 = gato_camina
        fc = suave((t - t0)/0.2)*(1 - suave((t - t1)/0.2))
        C = C - u*V_GATO*fc*DT
        if empuja:
            dz, _, _ = marea.empuje(t)
            C = C + u*(dz - dz_prev); dz_prev = dz
        Ss.append(S.copy()); Cs.append(C.copy())
    return ts, np.array(Ss), np.array(Cs)

ATRAS = lambda u, p: -u
ADELANTE = lambda u, p: u
DERECHA = lambda u, p: p
IZQUIERDA = lambda u, p: -p
ATRAS_LADO = lambda u, p: (-u + 0.35*p)/np.linalg.norm(-u + 0.35*p)

class Juego:
    """La pose del clip puesta en el mundo como lo hará el juego."""
    def __init__(self, esc, clip, ts, Ss, Cs, gato_camina):
        self.esc = esc; self.nodos = esc.nodos; self.anims = esc.anims; self.clip = clip
        self.ts, self.Ss, self.Cs = ts, Ss, Cs; self.gato_camina = gato_camina
        self.idx = {n['name']: i for i, n in enumerate(esc.nodos)}

    def S(self, t): return np.array([np.interp(t, self.ts, self.Ss[:, k]) for k in range(3)])
    def C(self, t): return np.array([np.interp(t, self.ts, self.Cs[:, k]) for k in range(3)])
    def yaw(self, t):
        d = self.C(t) - self.S(t); return math.atan2(d[0], d[2])
    def colocar(self, t):
        S = self.S(t); a = self.yaw(t)
        v = (self.S(t + 0.02) - self.S(t - 0.02))/0.04
        vl = rot_y(-a) @ v
        R = rot_y(a) @ rot_x(0.12*vl[2]) @ rot_z(-0.12*vl[0])     # se ladea un poco hacia donde va
        return m4(R, S)

    def pose(self, anim, t):
        m = self.esc.pose(anim, t); P = self.colocar(t)
        out = {i: P @ m[i] for i in m}
        # el oponente: en su lugar del mundo, mirando al espectro, con la pose del clip (inclinarse, encogerse, saltar)
        ib = self.idx['Blanco']; ml = m[ib]
        C = self.C(t); a = self.yaw(t)
        t0, t1 = self.gato_camina
        bote = 0.025*abs(math.sin(2*math.pi*2.3*t))*suave((t - t0)/0.2)*(1 - suave((t - t1)/0.2))
        out[ib] = m4(rot_y(a) @ ml[:3, :3], C + np.array([0, ml[1, 3] + bote, 0]))
        if anim == marea.NOMBRE_ORBE: self._burbuja(m, out, t)
        if anim == marea.NOMBRE_RAYO: self._chorro(m, out, t)
        return out

    def _burbuja(self, m, out, t):
        """Al soltarla, la burbuja sigue sola en el mundo hacia donde está el oponente."""
        io = self.idx['Orbe']; ic = self.idx['Choque']
        ts_, tl = marea.T_SUELTA, marea.T_LLEGA
        r0 = (self.colocar(ts_) @ self.esc.pose(self.clip, ts_)[io])[:3, 3]
        C = self.C(tl); d = C - r0; d[1] = 0; d /= np.linalg.norm(d)
        hit = C + np.array([0, 0.55, 0]) - d*0.3
        if t > ts_:
            u = min(1.0, (t - ts_)/(tl - ts_))
            pos = r0 + (hit - r0)*u**1.4
            fdir = hit - r0; fdir /= np.linalg.norm(fdir)
            a = math.atan2(fdir[0], fdir[2]); b = -math.asin(max(-1.0, min(1.0, fdir[1])))
            out[io] = m4(rot_y(a) @ rot_x(b) @ m[io][:3, :3], pos)
        out[ic] = m4(m[ic][:3, :3], hit)
        ib = self.idx['Burbuja']
        out[ib] = m4(rot_y(self.yaw(t)) @ m[ib][:3, :3], self.C(t) + np.array([0, m[ib][1, 3], 0]))

    def _chorro(self, m, out, t):
        """El chorro sale de las manos, apunta al pecho del oponente y llega justo hasta él."""
        ich, ima, ipu = self.idx['Chorro'], self.idx['ChorroMalla'], self.idx['ChorroPunta']
        O = out[ich][:3, 3]
        C = self.C(t); A = C + np.array([0, marea.ALTO_PECHO, 0])
        d = A - O; dist = np.linalg.norm(d); d /= dist
        R = q2r(marea.q_de_y_a(d))
        s_ch = float(np.linalg.norm(m[ich][:3, 0]))
        Mch = m4(R*s_ch, O)
        th = float(np.linalg.norm(m[ima][:3, 0]))
        L = max(0.002, (dist - 0.05 - marea.FRENTE)*marea.sale((t - marea.T_DISPARA)/0.12))
        out[ich] = Mch
        out[ima] = Mch @ np.diag([th, L, th, 1.0])
        out[ipu] = Mch @ m4(np.eye(3), np.array([0, L, 0]))

def escena_orbe():
    ts, Ss, Cs = simular(5.9, (0, 0, 0), (0.35, 0, 3.3),
                         [(0.3, 2.42, ATRAS_LADO, V_NORMAL*0.5), (2.6, 3.4, DERECHA, V_NORMAL*0.6)], (0.25, 1.95), False)
    return dict(clip=marea.NOMBRE_ORBE, t0=0.0, t1=5.9, sim=(ts, Ss, Cs, (0.25, 1.95)),
                cam=camara(giro=-0.95, altura=0.42, distancia=5.6, foco=(0.35, 0.75, 1.3)),
                etq='BURBUJA ABISAL  ·  la carga, la lanza y te encierra',
                sub='aturdido 2,5 s dentro de la burbuja  ·  deja «Mojado»: más daño eléctrico, menos de fuego')

def escena_rayo():
    ts, Ss, Cs = simular(5.8, (0, 0, 0), (-0.25, 0, 3.6),
                         [(0.1, 0.95, ATRAS, V_NORMAL), (0.95, 2.3, DERECHA, V_NORMAL), (2.3, 3.5, ADELANTE, V_NORMAL),
                          (3.5, 4.75, IZQUIERDA, V_NORMAL)], (0.0, 0.95), True)
    return dict(clip=marea.NOMBRE_RAYO, t0=0.0, t1=5.8, sim=(ts, Ss, Cs, (0.0, 0.95)),
                cam=camara(giro=-1.0, altura=0.55, distancia=7.0, foco=(0.35, 0.5, 1.8)),
                etq='CAÑÓN DE MAREA  ·  chorro de agua gordo que empuja hacia atrás',
                sub='no atraviesa al oponente: lo empuja; se mueve a velocidad normal mientras dispara, mirándolo')

ESCENAS = [escena_orbe, escena_rayo]

def preparar(e):
    CTX = E2.Ctx(f'{BASE}/src/Godot/Demo.glb'); A = vfx.anclas_cuerpo(CTX)
    esc_b = Escena(f'{BASE}/v6/Demo_Agua.glb')
    ts, Ss, Cs, gc = e['sim']
    col = Juego(esc_b, e['clip'], ts, Ss, Cs, gc)
    sim = vfx.Simulador(col, vfx.efectos_de('Agua', A, version=5), fps=FPS); sim.fijar(e['clip'])
    sim.suelo = -0.01                 # el piso del juego tapa lo que cae bajo el suelo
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

def audio(salida):
    trozos = []
    for fe in ESCENAS:
        e = fe()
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
    out = f'{BASE}/video_mover2'; os.makedirs(out, exist_ok=True)
    if sys.argv[1] == 'prueba':
        i = int(sys.argv[2]); e = ESCENAS[i](); esc_b, col, sim = preparar(e)
        ts = [float(x) for x in sys.argv[3].split(',')]
        ims = [Image.fromarray(cuadro(esc_b, sim, col, e, t, 640, 360)) for t in ts]
        o = Image.new('RGB', (640*3, 360*((len(ims) + 2)//3)))
        for k, im in enumerate(ims):
            ImageDraw.Draw(im).text((6, 6), f'{e["clip"]} {ts[k]}', fill=(255, 255, 255)); o.paste(im, ((k % 3)*640, (k//3)*360))
        o.save(f'{out}/prueba_{i}.jpg', quality=88)
        sS, sC = e['sim'][1], e['sim'][2]
        print('espectro', sS.min(0).round(2), sS.max(0).round(2), 'oponente', sC.min(0).round(2), sC.max(0).round(2))
    elif sys.argv[1] == 'audio':
        audio(f'{out}/sonido.wav')
    else:
        for a in sys.argv[1:]: print('escena', a, escena(int(a), f'{out}/seg_{a}.mp4'), flush=True)

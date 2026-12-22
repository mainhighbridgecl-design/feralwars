"""Sonido de los tres ataques especiales del Cangrejo boxeador: el gancho que se carga y sale como lanza, la perla de agua y el uppercut de fuego.

Cada pieza es una función que sirve para el video (cangrejo_especiales_video.py junta) y para el juego (cangrejo_boxeador_sonido.py).
"""
import math, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'audio'))
from cangrejo_sonido import *
from ardilla_sonido import pico, env
from efectos import burbujas, crepitar, metalico, soplido

def _curva(t, *K): return np.interp(t, [k[0] for k in K], [k[1] for k in K])
def _temblor(n, hz, prof, semilla=1): r = np.random.default_rng(semilla); m = max(4, int(n/SR*hz)); return 1 - prof*np.interp(np.arange(n), np.linspace(0, n, m), r.random(m))

# ------------------------------------------------------------------------------ gancho arpón
def carga_oro(seg=.95, latidos=(.16, .40, .62)):
    """La fuerza se junta: un tono que sube, el aire que se va hacia el guante y tres latidos cada vez más fuertes."""
    n, t = T(seg); u = t/seg; f = 82*2**(1.55*u**1.5); fi = 2*np.pi*np.cumsum(f)/SR; trem = 1 - .45*(.5 + .5*np.sin(2*np.pi*np.cumsum(9 + 26*u)/SR))
    y = (np.sin(fi) + .6*np.sin(2*fi + .4) + .35*np.sin(3.01*fi) + .22*np.sin(5.02*fi))*trem*(.18 + .82*u**1.3)*.42; r = ruido(n); y = y + (paso_banda(r, 500, 1800)*(1 - u) + paso_banda(r, 1500, 6000)*u)*u**1.6*.40 + .10*np.sin(2*np.pi*np.cumsum(1400*2**(1.1*u))/SR)*u**3
    for k, a in enumerate(latidos): q = mix(pum(120 + 26*k, 50, .24)*(.55 + .15*k), tin(880*2**(k*4/12), .40)*(.16 + .05*k)); i = int(a*SR); m = min(len(q), n - i); y[i:i + m] += q[:m]
    return pico(y*np.minimum(1, t/.05)*np.minimum(1, (seg - t)/.012))
def sale_arpon():
    """Se suelta: el chasquido del cuero, la cuerda del arpón, el estampido y el silbido que se va."""
    n, t = T(1.10); y = np.zeros(n); f = 210*(1 + .9*np.exp(-t/.018)); y += sum(np.sin(2*np.pi*np.cumsum(k*f)/SR + k)*np.exp(-t/(.16/k**.5))/k for k in range(1, 9))*.35; y += paso_banda(ruido(n), 900, 7000)*np.exp(-t/.030)*.9 + paso_banda(ruido(n), 250, 1500)*np.exp(-t/.16)*.7; g = pum(190, 34, .75); y[:len(g)] += g[:n]*1.15
    s = 2600*np.exp(-t/.5) + 500; y += paso_banda(ruido(n), 1200, 5200)*np.sin(2*np.pi*np.cumsum(s)/SR)*np.exp(-t/.28)*.55; return pico(y)
def vuela_arpon(seg=.7):
    """El arpón cortando el aire (en cámara lenta): grave, con el giro que se oye pasar."""
    n, t = T(seg); u = t/seg; gi = .55 + .45*np.sin(2*np.pi*np.cumsum(13 - 4*u)/SR); y = paso_banda(ruido(n), 160, 900)*gi*1.0 + paso_banda(ruido(n), 1100, 4200)*gi**2*.40 + .25*np.sin(2*np.pi*np.cumsum(185*(1 - .30*u))/SR)*gi; return pico(y*np.minimum(1, t/.05)*np.minimum(1, (seg - t)/.10))
def pega_arpon(k=0):
    """Atraviesa: golpe seco, metal que canta y chispas."""
    return pico(mix(guante(1.5)*.9, pum(178 - 14*k, 32, .70)*1.05, golpe_seco(240, 90, .20, .8, 3600)*.7, tin(1318*2**(k*3/12), .9)*.22, tin(1976*2**(k*3/12), .7)*.13, np.concatenate([np.zeros(int(.03*SR)), crepitar(.55, 90, .8, 5 + k)*.32])))
def sopla_guante(seg=.26): n, t = T(seg); return pico(paso_banda(ruido(n), 700, 3600)*np.sin(np.pi*t/seg)**.8*(.8 + .2*np.sin(2*np.pi*31*t)) + .22*sen(barrido(seg, 900, 640))*np.sin(np.pi*t/seg))

# ------------------------------------------------------------------------------ perla de marea
def agua_(seg, lo, hi, hz=9.0, semilla=4):
    """Agua que corre: ruido con burbujeo adentro."""
    n, t = T(seg); r = np.random.default_rng(semilla); m = max(6, int(seg*hz*3)); w = np.interp(np.arange(n), np.linspace(0, n, m), r.uniform(.35, 1.0, m)); f0 = np.interp(np.arange(n), np.linspace(0, n, m), r.uniform(280, 900, m)); return paso_banda(ruido(n), lo, hi)*w + .30*np.sin(2*np.pi*np.cumsum(f0)/SR)*w**3
def carga_agua(seg=.95):
    """El agua gira y se junta: remolino cada vez más rápido, burbujas que suben y un tono redondo."""
    n, t = T(seg); u = t/seg; gi = .5 + .5*np.sin(2*np.pi*np.cumsum(3 + 11*u)/SR); y = agua_(seg, 350, 2600)*(.35 + .65*gi)*(.25 + .75*u)*.85; f = 130*2**(1.25*u); y += (np.sin(2*np.pi*np.cumsum(f)/SR) + .4*np.sin(2*np.pi*np.cumsum(2.01*f)/SR))*u**1.4*(.75 + .25*gi)*.42; b = burbujas(seg, 26, 420, 1700, 3); y[:len(b)] += b[:n]*.55
    y += .12*np.sin(2*np.pi*np.cumsum(1046*2**(.6*u))/SR)*u**3*(.6 + .4*gi); return pico(y*np.minimum(1, t/.05)*np.minimum(1, (seg - t)/.012))
def sale_perla(): return pico(mix(pum(150, 38, .60)*1.0, guante(.8)*.40, paso_banda(ruido(int(.55*SR)), 500, 5200)*np.exp(-np.arange(int(.55*SR))/SR/.13)*.8, fuu(.45, 1800, 420, .2)*.5, np.concatenate([np.zeros(int(.02*SR)), burbujas(.45, 14, 500, 1900, 6)*.4])))
def vuela_perla(seg=.64): n, t = T(seg); u = t/seg; gi = .6 + .4*np.sin(2*np.pi*16*t); return pico((agua_(seg, 260, 3000, 14, 9)*gi + .45*np.sin(2*np.pi*np.cumsum(96 + 30*u)/SR)*gi + .5*paso_bajo(ruido(n), 260))*np.minimum(1, t/.04)*np.minimum(1, (seg - t)/.06))
def revienta_perla():
    """Revienta: el golpe de agua, la columna que sube y las gotas que vuelven a caer."""
    n, t = T(1.90); y = paso_banda(ruido(n), 220, 6500)*np.exp(-t/.16)*1.0 + paso_banda(ruido(n), 700, 7500)*np.minimum(1, t/.10)*np.exp(-t/.42)*.55; g = pum(140, 30, .95); y[:len(g)] += g*1.25; g = pum(82, 34, .7, 600); y[:len(g)] += g*.6; r = np.random.default_rng(12)
    for k in range(54): a = .16 + 1.55*r.random()**.8; q = pop(r.uniform(700, 2600), .035)*r.uniform(.05, .20)*(1.15 - a/1.9); i = int(a*SR); m = min(len(q), n - i); y[i:i + m] += q[:m]
    return pico(y*np.minimum(1, (1.9 - t)/.25))

# ------------------------------------------------------------------------------ uppercut de fuego
def raspa_fosforo(seg=.28):
    """El guante contra la lona, como un fósforo gigante."""
    n, t = T(seg); u = t/seg; return pico(paso_banda(ruido(n), 1500, 8500)*_temblor(n, 260, .85, 3)*(.45 + .55*u) + paso_banda(ruido(n), 260, 1200)*_temblor(n, 90, .6, 5)*.5 + crepitar(seg, 260, .8, 7)[:n]*.5*u)*np.minimum(1, t/.012)*np.minimum(1, (seg - t)/.02)
def llamas(seg, lo=130, hi=1300, semilla=2, viva=1.0):
    """Fuego que ruge: aire grave que ondea y chasquidos."""
    n, t = T(seg); r = np.random.default_rng(semilla); m = max(5, int(seg*17)); w = np.interp(np.arange(n), np.linspace(0, n, m), r.uniform(.45, 1.0, m)); return pico(paso_banda(ruido(n), lo, hi)*w + .30*paso_banda(ruido(n), hi, hi*3.4)*w**2 + .5*paso_bajo(ruido(n), 150)*w + crepitar(seg, 60, .8, semilla)[:n]*.5*viva)
def prende(seg=.45): n, t = T(seg); return pico(llamas(seg, 180, 1700, 6)*np.minimum(1, t/.10)*np.exp(-np.maximum(0, t - .14)/.20) + pum(110, 52, seg, 700)[:n]*.5)
def columna_fuego(seg=1.35):
    """La subida: estampido, el rugido de la columna y las vueltas que da."""
    n, t = T(seg); u = t/seg; gi = .55 + .45*np.sin(2*np.pi*np.cumsum(np.interp(u, [0, .45, 1], [9, 4.5, 2]))/SR); sube_ = _curva(t, (0, .55), (.06, 1), (.55, .85), (seg, 0)); y = llamas(seg, 120, 1500, 11)*gi*sube_*1.0 + soplido(seg, 500, 3200, .8, .35)[:n]*.45*gi*sube_; g = pum(165, 30, .90); y[:len(g)] += g[:n]*1.05; return pico(y*np.minimum(1, (seg - t)/.15))
def gancho_fuego(): return pico(mix(guante(1.5)*1.0, pum(185, 34, .60)*.95, golpe_seco(260, 90, .18, .8, 3200)*.7, prende(.40)*.55))
def brasas_(seg=1.1): n, t = T(seg); return pico(crepitar(seg, 34, .9, 21)[:n]*np.exp(-t/.7) + paso_banda(ruido(n), 1800, 5200)*np.exp(-t/.5)*.10)

# ------------------------------------------------------------------------------ el video
def suena(Z, i, t0, e):
    """Lo que suena en cada toma. a(s): el segundo de la película en que se ve el segundo s del ataque."""
    fil = np.linspace(0, e['dur'], 4000); esc = np.interp(fil, [q[0] for q in e['reloj']], [q[1] for q in e['reloj']]); T0 = .20
    def a(s, desde=0.0): k = np.nonzero((esc >= s) & (fil >= desde))[0]; return float(fil[k[0]]) if len(k) else e['dur']
    p = lambda x, t, v=.5, pan=0.0, rev=.16: Z.poner(x, t0 + max(0.0, t), v, pan, rev)
    if i == 0:
        p(aire(.20, 1500), .24, .30, -.2); p(lona(0), .34, .34); p(chirrido(1500), .30, .06); p(gruñido(.22, 150), .42, .20); p(carga_oro(), .50, .46, -.25, .22); p(gruñido(.20, 120), 1.24, .26); p(aire(.20, 4200), 1.27, .62, 0); p(sale_arpon(), 1.44, 1.45, -.25, .30); p(tss(.2), 1.40, .34); q0, q1, q2 = a(T0 + 1.24), 2.16, 2.62
        p(vuela_arpon(q1 - q0 + .10), q0 + .10, .46, -.05, .22); p(pega_arpon(0), q1, 1.40, .15, .32); p(vuela_arpon(q2 - q1), q1 + .10, .34, .15, .22); p(pega_arpon(1), q2, 1.50, .35, .32); p(chillido(520, 900, .24), q1 + .10, .20, .3, .3); p(voz(760, 420, .45, 'iau', vib=.05), q2 + .06, .32, .45, .3); p(publico(1.2, .12, .8, 8), q2 + .06, .28, 0, .35); p(aire(.55, 1300), q2 + .16, .28, .6); p(tin(3136, .9), 3.16, .12, .8, .5)
        for s in (2.04, 2.36): p(sopla_guante(), a(T0 + s - .06, 3.44), .50, 0, .10)
        p(lona(1), 4.18, .24)
    if i == 1:
        p(aire(.18, 1500), .22, .26); p(lona(1), .40, .30); p(chirrido(1400), .34, .05); p(carga_agua(1.0), .44, .48, -.15, .24); p(gruñido(.18, 140), 1.18, .24); p(aire(.18, 3000), 1.26, .45); q0, q1 = a(T0 + 1.22), 2.02; p(sale_perla(), q0, 1.25, -.25, .28); p(tss(.18), q0 - .03, .30); p(vuela_perla(q1 - q0 + .02), q0 + .06, .48, 0, .22); p(revienta_perla(), q1, 1.60, .25, .34); p(guante(.9), q1, .4, .2); p(chillido(560, 420, .30), q1 + .12, .20, .3, .3); p(voz(700, 420, .40, 'iau', vib=.05), q1 + .22, .24, .5, .3); p(publico(1.1, .12, .8, 9), q1 + .06, .26, 0, .35); p(aire(.6, 1200), q1 + .20, .24, .6); p(burbujas(1.0, 16, 500, 1500, 14), q1 + .75, .16, .2, .3); p(lona(0), a(T0 + 1.98), .22, -.4)
    if i == 2:
        tP, tL = a(T0 + .74), a(T0 + 1.80); p(aire(.22, 2700), .42, .46, .25); p(aire(.20, 900), .26, .20, -.2); p(lona(0), .40, .34, -.2); p(raspa_fosforo(.30), a(T0 + .24), .80, -.15, .18); p(prende(.45), a(T0 + .46), .62, -.2, .2); p(gruñido(.22, 130), a(T0 + .52), .28); p(aire(.18, 3600), tP - .10, .50); p(columna_fuego(1.35), tP, .95, 0, .28); p(gancho_fuego(), tP + .05, 1.15, .1, .32); p(gruñido(.45, 175), tP + .05, .34, 0, .25); p(voz(820, 460, .50, 'iau', vib=.06), tP + .16, .32, .4, .3); p(publico(1.5, .14, .7, 10), tP + .10, .30, 0, .38)
        for k in range(4): p(aire(.16 + .03*k, 3000 - 300*k), tP + .14 + .11*k, .26 - .03*k, .4*(-1)**k)
        p(brasas_(1.2), tP + .85, .34, 0, .25); p(tin(1568, .7), 1.62, .10, 0, .4); p(aire(.34, 1100), tL - .26, .34); p(pum(118, 44, .34), tL, .70); p(lona(0), tL, .62); p(brasas_(.9), tL + .1, .18); [p(aire(.07, 1700), a(T0 + s), .16, .3*(-1)**k) for k, s in enumerate((2.14, 2.22, 2.30, 2.38))]; p(sopla_guante(.2), a(T0 + 2.42), .16)

def pista(E, FPS):
    d = [round(e['dur']*FPS)/FPS for e in E]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i, e in enumerate(E): suena(S, i, float(t0[i]), e)
    gimnasio(M, 0, float(t0[0]) + 1.42, 'tension', .62); gimnasio(M, 2.70, float(t0[1]) + .42, 'pelea', .62); gimnasio(M, float(t0[1]) + .42, float(t0[1]) + 2.0, 'tension', .55, 2); gimnasio(M, float(t0[1]) + 2.12, float(t0[2]) + .42, 'pelea', .62, 2); gimnasio(M, float(t0[2]) + 1.10, total - .05, 'pelea', .60, 4)
    ir = respuesta_sala(1.4, .5, 9); out = []
    for Z in (S, M): moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.6); x = sfx*.95 + mus*du*.80; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.6).clip(0, 1); return dominar(paso_alto(x, 34), -15.5, .88)

def junta(salida):
    import cangrejo_especiales_video as A
    E = [f() for f in A.TOMAS]; f = f'{A.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{A.OUT}/toma_{i}.mp4'\n" for i in range(len(E))); x = pista(E, A.FPS); w = f'{A.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')
if __name__ == '__main__':
    if sys.argv[1:2] == ['pista']: import cangrejo_especiales_video as A; guardar(pista([f() for f in A.TOMAS], A.FPS), sys.argv[2])

"""Sonido del video corto del Sapo barquero: croacs, lengüetazos, chapuzones de pantano, burbujas, la mosca que zumba y una música traviesa.
Usa los sonidos de ardilla_sonido.py. Lo usa rata_video.py junta.
"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ardilla_sonido as A
from ardilla_sonido import *

def croac(f=150, seg=.32, v=1.0): return pico(mix(voz(f, f*.78, seg, 'oa', ronco=.85), golpe_seco(f*.7, f*.4, seg*.6, .3, 900)*.4))*v
def croa2(f=150): return pico(np.concatenate([croac(f, .26), np.zeros(int(.10*SR)), croac(f*.92, .32)]))
def lengua(): return pico(mix(boing(900, 260, .14), cachetada()*.6))
def chapuzon(v=1.0): return pico(mix(soplido(.45, 300, 2600, .7, .4), pum(110, 45, .35)*.8, pop()*.5))*v
def burbujas(n=6): return pico(np.concatenate([np.concatenate([pop(), np.zeros(int(.07*SR))]) for _ in range(n)]))
def chupa(seg=.8): return pico(fuu(seg, 200, 900))
def moneda(): return pico(mix(tin(3200, .25), tin(4100, .18)*.6))
def zumbido_(seg=1.0): return pico(zumbido(seg))

def efectos(Z, i, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.16: Z.poner(x, t0 + t, v, pan, rev)
    golpe = lambda t, v=.6: (p(golpe_seco(200, 80, .2, .6, 2200), t, v), p(madera(500, .12), t, .3))
    if i == 0: p(zumbido_(2.6), .2, .08); p(chupa(.5), .8, .25); p(croac(170, .18), 2.2, .25)
    elif i == 1: p(zumbido_(3.4), .1, .12); p(lengua(), 1.18, .55); p(fuu(.15, 2600, 900), 1.32, .2); p(croac(130, .2), 1.8, .35); p(croac(120, .2), 2.2, .3)
    elif i == 2: p(fuu(.3, 300, 1600), .5, .35); p(croac(160, .15), .6, .3); golpe(.82, .7); p(chapuzon(), .82, .55)
    elif i == 3: p(fuu(.2, 400, 1800), .5, .35); p(metalico(1300, .3, dec=8), .66, .45); golpe(.66, .4); p(croac(140, .2), 1.15, .45); p(ras(.2, 900), 1.2, .35)
    elif i == 4: p(lengua(), .38, .65); p(cachetada(), .50, .5); p(boing(300, 900, .15), .62, .3)
    elif i == 5: p(chapuzon(.6), .55, .4); p(fuu(.35, 300, 1800), .85, .45); p(croac(150, .2), .95, .35); p(chapuzon(1.0), 1.48, .7); golpe(1.48, .4)
    elif i == 6: [p(chapuzon(.4), .1 + .2*k, .25) for k in range(2)]; p(madera(700, .1), .5, .45); p(fuu(.6, 400, 2200), .6, .35); p(croac(180, .2), 1.2, .4); golpe(1.42, .8); p(chapuzon(.8), 1.85, .5)
    elif i == 7: p(croac(170, .2), .3, .35); p(fuu(.5, 300, 2400), .42, .45); p(soplido(.8, 2400, 300, .6, .3), 1.0, .15); p(chapuzon(1.2), 1.82, .9); p(pum(120, 40, .5), 1.82, .7); p(croac(110, .4), 2.4, .35)
    elif i == 8: p(chupa(1.0), .15, .45); p(croac(95, .8, 1.0), 1.30, .95); p(soplido(.8, 200, 900, .9, .4), 1.32, .4)
    elif i == 9: p(burbujas(6), .15, .4); p(fuu(.15, 900, 300), .85, .5); p(soplido(.3, 600, 1800, .6, .3), .9, .3); p(pop(), 1.30, .6); p(burbujas(8), 1.4, .35)
    elif i == 10: p(chupa(1.0), .15, .45); p(soplido(.7, 300, 1400, .9, .5), 1.25, .6); [p(croac(220 + 20*k, .08), 2.05 + .15*k, .3) for k in range(3)]
    elif i == 11: p(croac(140, .5, .8), .1, .5); p(madera(500, .12), 1.0, .4); p(chapuzon(.7), 1.45, .5); p(zumbido_(1.5), 1.8, .15)
    elif i == 12: p(zumbido_(2.2), .1, .1)
A.efectos = efectos

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i in range(len(ESC)): efectos(S, i, float(t0[i]), d[i])
    s = lambda i, a=0.0: float(t0[i]) + a
    tramo(M, 0, s(2, 0), 'paseo', .55); tramo(M, s(2, 0), s(11, 0), 'pelea', .50); tramo(M, s(11, 0), total, 'calma', .5)
    ir = respuesta_sala(1.0, .5, 9); out = []
    for Z in (S, M):
        moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.92; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.5, .84)

def junta(salida):
    import ardilla_video as V
    f = f'{V.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{V.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(V.ESCENAS)))
    x = pista(V.ESCENAS, V.FPS); w = f'{V.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

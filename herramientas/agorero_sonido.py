"""Sonido del video corto del Cuervo Agorero: graznidos, aleteos, cartas, fuego y una música en menor que acompaña. Usa los sonidos de ardilla_sonido.py.

Lo usa agorero_video.py junta.
"""
import math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ardilla_sonido as A
from ardilla_sonido import *

def cra(f=760, seg=.26, ronco=.75): return pico(voz(f, f*.68, seg, 'aa', vib=.03, ronco=ronco))
def ja(n=4, f=820): return pico(np.concatenate([np.concatenate([cra(f*(1 - .03*k), .13, .6), np.zeros(int(.05*SR))]) for k in range(n)]))
def aleteo(n=3, paso=.12): return pico(np.concatenate([np.concatenate([fuu(.09, 300, 1400), np.zeros(int(paso*SR))]) for _ in range(n)]))
def carta(): return ras(.05, 3200)
def fuego(seg=.6): return pico(mix(crepitar(seg, 140, 1.0), soplido(seg, 200, 900, .8, .3)*.6))
def sello(): return pico(mix(golpe_seco(90, 40, .7, .5, 900), metalico(220, 1.2, dec=3)*.5, soplido(.8, 120, 600, .9, .5)*.6))

def efectos(Z, i, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.18: Z.poner(x, t0 + t, v, pan, rev)
    if i == 0: p(cra(700, .22), 1.1, .30); p(fuu(.10, 600, 1800), 2.6, .12)
    elif i == 1: p(ras(.10, 1500), .75, .25, -.3); p(carta(), 1.1, .35); p(fuu(.10, 1200, 3000), 1.7, .18); p(ja(5), 3.65, .45)
    elif i == 2: p(carta(), 1.0, .3); p(chillido(900, 1500, .25), 2.22, .30); p(fuu(.18, 900, 2600), 2.65, .25); p(fuego(.8), 3.1, .30); p(aleteo(2, .1), 3.3, .2)
    elif i == 3: p(zumbido(1.0, 230, .6), .4, .12); p(zumbido(1.6, 240, .3), 1.4, .06); p(madera(1300, .06), 2.9, .4); p(madera(1250, .06), 3.2, .4); p(zumbido(1.6, 230, .6), 3.2, .10)
    elif i == 4: p(soplido(.5, 300, 2400, .8, .4), .3, .35); p(chillido(1100, 600, .3), .95, .3); p(aleteo(8, .05), 1.6, .3); p(fuego(.5), 2.9, .3); p(tin(), 3.4, .15)
    elif i == 5: p(cra(900, .30, .9), .45, .55); p(tin(2600, .4), .1, .2)
    elif i == 6: p(fuu(.12, 500, 1600), .3, .2); p(madera(820, .1), .62, .6); p(pum(170, 60, .3), .64, .35)
    elif i == 7: p(fuu(.25, 300, 1200), .3, .25); p(soplido(.5, 200, 2600, .9, .45), .75, .55); p(pum(150, 55, .35), 1.12, .4)
    elif i == 8: [p(carta(), .4 + .1*k, .3) for k in range(3)]; p(fuu(.2, 900, 3600), .9, .4); p(cachetada(), 1.52, .5)
    elif i == 9: p(soplido(1.6, 120, 500, .9, .4), .4, .30); [p(carta(), .3 + .08*k, .2) for k in range(6)]; p(cra(600, .4, .9), 1.85, .35); p(sello(), 2.15, .7)
    elif i == 10: p(soplido(.4, 300, 900, .6, .3), .1, .2); p(cra(620, .7, 1.0), .6, .75)
    elif i == 11: p(aleteo(4, .08), .2, .35); p(fuu(.4, 3000, 500), .95, .45); p(pum(160, 45, .45), 1.32, .7); p(ras(.12, 2500), 1.34, .4)
    elif i == 12: p(ja(6, 860), .1, .5); p(aleteo(3, .1), .3, .2); p(tada(), 2.2, .35)
    elif i == 13: p(cra(560, .5, .9), .05, .5); p(pum(140, 40, .5), 1.5, .6); p(fuu(.3, 1800, 400), 1.2, .2); p(madera(500, .15), 2.3, .3)
    elif i == 14: p(madera(1300, .05), .9, .25)
A.efectos = efectos

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i in range(len(ESC)): efectos(S, i, float(t0[i]), d[i])
    s = lambda i, a=0.0: float(t0[i]) + a
    tramo(M, 0, s(5, 0), 'calma', .70); tramo(M, s(6, 0), s(12, 0), 'pelea', .50); tramo(M, s(12, 0), s(13, 0), 'baile', .8); tramo(M, s(13, 0), total, 'calma', .5)
    ir = respuesta_sala(1.3, .55, 9); out = []
    for Z in (S, M):
        moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.92; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.5, .84)

def junta(salida):
    import ardilla_video as V
    f = f'{V.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{V.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(V.ESCENAS)))
    x = pista(V.ESCENAS, V.FPS); w = f'{V.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

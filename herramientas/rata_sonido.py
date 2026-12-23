"""Sonido del video corto de la Rata de granero: chillidos, olfateos, roídos, la ratonera, el cascabel del gato y una música traviesa.
Usa los sonidos de ardilla_sonido.py. Lo usa rata_video.py junta.
"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ardilla_sonido as A
from ardilla_sonido import *

def chilla(f=1700, seg=.18): return pico(mix(chillido(f, f*1.25, seg), voz(f*.6, f*.7, seg, 'ii', ronco=.3)*.4))
def husmea(n=4, paso=.09): return pico(np.concatenate([np.concatenate([fuu(.05, 1500, 4200), np.zeros(int(paso*SR))]) for _ in range(n)]))
def roe(seg=1.0): return pico(np.concatenate([np.concatenate([ras(.03, 2600), np.zeros(int(.025*SR))]) for _ in range(int(seg/.055))]))
def eructo(): return pico(voz(160, 110, .45, 'oa', ronco=.9))
def cascabel(n=6): return pico(np.concatenate([np.concatenate([tin(2700 + 80*(k % 2), .14), np.zeros(int(.03*SR))]) for k in range(n)]))
def trampa(): return pico(mix(madera(900, .12), metalico(1500, .35, dec=9)*.5, golpe_seco(240, 90, .12, .6, 3000)*.7))
def estornudo(): return achis()
def piso(): return pum(130, 50, .35)
def risa(n=5, f=1500): return pico(np.concatenate([np.concatenate([chilla(f*(1 + .03*(k % 2)), .09), np.zeros(int(.05*SR))]) for k in range(n)]))

def efectos(Z, i, t0, dur):
    p = lambda x, t, v=.5, pan=0.0, rev=.16: Z.poner(x, t0 + t, v, pan, rev)
    if i == 0: p(husmea(3), .3, .22); p(husmea(3), 2.5, .22)
    elif i == 1: p(husmea(4, .07), .7, .3); p(husmea(3, .07), 1.3, .3); p(husmea(4, .07), 1.9, .3); p(chilla(1300, .15), 2.8, .2)
    elif i == 2: p(ras(.08, 1400), .5, .3); p(husmea(2), 1.0, .2); p(roe(2.0), 1.4, .35); p(eructo(), 3.72, .55)
    elif i == 3: p(chilla(1500, .2), 1.2, .25); p(trampa(), 1.95, .7); p(chilla(2400, .35), 2.0, .5); p(fuu(.3, 700, 1800), 3.0, .25)
    elif i == 4: p(boing(400, 900, .12), .35, .25); p(zumbido(1.0, 330, .3), 1.0, .06); p(cachetada(), 2.25, .6); p(chilla(2200, .25), 2.3, .4); p(boing(500, 1000, .12), 2.3, .25); p(risa(4, 2600), 3.0, .15)
    elif i == 5: p(chilla(1900, .12), .1, .4); p(fuu(.5, 2500, 5000), .5, .4)
    elif i == 6: p(fuu(.15, 400, 1400), .3, .3); p(chilla(1600, .15), .6, .35); p(golpe_seco(220, 90, .2, .6, 2500), .70, .7); p(tin(1800, .3), .70, .2)
    elif i == 7: p(fuu(.5, 300, 1800), .6, .45); p(pum(170, 60, .3), .66, .4); p(pum(170, 60, .3), .86, .4)
    elif i == 8: p(fuu(.08, 1200, 3000), .45, .25); p(madera(1100, .08), .56, .6); p(chilla(1400, .12), .45, .3)
    elif i == 9: p(fuu(.4, 300, 1500), .4, .35); p(trampa(), .88, .8)
    elif i == 10: p(husmea(3, .06), .2, .3); p(estornudo(), 1.2, .7); p(soplido(.8, 200, 900, .9, .4), 1.3, .3)
    elif i == 11: p(piso(), .6, .7); p(chilla(2000, .5), .85, .5); [p(chilla(2600 + 200*k, .08), 1.2 + .15*k, .25) for k in range(6)]; [p(pum(200, 80, .2), 2.35 + .15*k, .3) for k in range(3)]
    elif i == 12: p(roe(.5), .4, .3); [p(pop(700 + 30*k, .05), 1.0 + .045*k, .3) for k in range(10)]; [p(madera(1400, .05), 1.26 + .045*k, .3) for k in range(8)]
    elif i == 13: p(risa(8), .1, .4); [p(madera(500, .06), .4*k, .3) for k in range(6)]; p(cascabel(8), 2.4, .5); p(tada(), 2.9, .3)
    elif i == 14: p(chilla(1800, .5), .05, .5); p(madera(400, .12), 1.0, .4); p(pum(140, 40, .5), 1.45, .6); p(trampa(), 2.6, .5); p(boing(300, 700, .2), 2.7, .2)
    elif i == 15: p(madera(1300, .05), .85, .2)
A.efectos = efectos

def pista(ESC, FPS):
    d = [round(e['dur']*FPS)/FPS for e in ESC]; t0 = np.concatenate([[0], np.cumsum(d)]); total = float(t0[-1]); S, M = Mezcla(total + .4, False), Mezcla(total + .4, False)
    for i in range(len(ESC)): efectos(S, i, float(t0[i]), d[i])
    s = lambda i, a=0.0: float(t0[i]) + a
    tramo(M, 0, s(5, 0), 'paseo', .55); tramo(M, s(6, 0), s(13, 0), 'pelea', .50); tramo(M, s(13, 0), s(14, 0), 'baile', .8); tramo(M, s(14, 0), total, 'calma', .5)
    ir = respuesta_sala(1.0, .5, 9); out = []
    for Z in (S, M):
        moj = np.array([signal.oaconvolve(Z.envio[c], ir[c])[:Z.n] for c in range(2)]); out.append(Z.seco + moj*.9)
    sfx, mus = out; e = paso_bajo(np.abs(sfx).max(0), 6); du = 1/(1 + np.clip(e, 0, 1)*2.2); x = sfx*.92 + mus*du*.92; n = int(total*SR); x = x[:, :n]; t = np.arange(n)/SR; x = x*np.minimum(1, (total - t)/.7).clip(0, 1); return dominar(paso_alto(x, 35), -17.5, .84)

def junta(salida):
    import ardilla_video as V
    f = f'{V.OUT}/lista.txt'; open(f, 'w').writelines(f"file '{V.OUT}/escena_{i:02d}.mp4'\n" for i in range(len(V.ESCENAS)))
    x = pista(V.ESCENAS, V.FPS); w = f'{V.OUT}/sonido.wav'; guardar(x, w); tmp = salida.replace('.mp4', '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', tmp], check=True); os.replace(tmp, salida); print(salida, round(x.shape[1]/SR, 2), 's')

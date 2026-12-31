"""La pelea en el patio de la tormenta, para la lámina de ataques y el video: pone a los dos donde van y agrega lo que deja cada golpe: agua, paja, piedra rota, bruma, chispas y la luz del rayo.

Todo es función del segundo (nada se acumula), así que cualquier cuadro se puede dibujar solo.
EVENTOS[clip] = [(segundo, qué, lugar, hacia dónde, fuerza)], en el lugar del mob (mira a +z). Los usan las gotas, el temblor de la cámara (tigre_video.py) y el sonido (tigre_sonido.py).
  golpe: pega con el cuerpo; toc: golpe chico; piso: pisotón (piedra rota y bruma); cae: alguien cae; pie: gira o frena; agua: chapoteo; ruge: grito que empuja el aire; nota: se le enciende un arma;
  trueno: cae un rayo (alumbra todo el patio); lanza: suelta algo; muerde: la tormenta; choca: los dos pegan a la vez.
  Solo para el sonido: agarra, soga (aprieta el nudo), corre (galope de agua), crece, vuelan (las rayas), vuelve, dice (junta las palmas).
"""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np
import pantera_luz as L, tigre_templo as TM, tigre_ataques as A, tigre_lamina as LA
from pantera_pelea import Monton, _abanico, _uni, _rot, _v, donde, lleva, mueve, mundo, PAJA
from estudio import hx
G = A.GOLPES; g = lambda c, i=0: G[c][i]
_o1, _o2 = A._llega('Dos_llamaradas', 0, A.ZDO), A._llega('Dos_llamaradas', 1, A.ZDO); _re = lambda c, t: tuple(A.RIVAL[c](t)[0]['lugar'])
EVENTOS = dict(
    Volado=[(g('Volado'), 'golpe', (.03, 1.30, 1.44), (0, .1, 1), .5), (g('Volado', 1), 'golpe', (0, 1.32, 1.54), (.2, .1, 1), .75), (g('Volado', 2), 'golpe', (0, 1.36, 1.72), (0, -.3, 1), 1.25), (g('Volado', 2) + .10, 'pie', (0, 0, .8), (0, 0, 1), .7), (g('Volado', 2) + .42, 'cae', (0, 0, 2.9), (0, 0, 1), .8)],
    Tres_canillas=[(.36, 'nota', (0, .8, .4), (0, 0, 1), .3), (g('Tres_canillas'), 'golpe', (.05, .52, 1.52), (-.8, .15, .5), .85), (g('Tres_canillas', 1), 'golpe', (-.05, 1.02, 1.60), (.8, .2, .5), 1.0), (g('Tres_canillas', 2), 'golpe', (.10, 1.52, 1.72), (-.8, .3, .5), 1.4), (g('Tres_canillas', 2) + .72, 'cae', (-1.0, 0, 3.2), (-1, 0, .6), 1.0)],
    Paso_del_tigre=[(.76, 'pie', (0, 0, -.4), (0, 0, -1), .9), (.92, 'corre', (0, 0, .4), (0, 0, 1), .8), (1.06, 'pie', (0, 0, .9), (0, 0, -1), 1.0), (g('Paso_del_tigre'), 'golpe', (0, 1.38, 3.52), (0, .35, 1), 1.45), (g('Paso_del_tigre') + .22, 'piso', (0, 0, 3.25), (0, 0, 1), .6), (g('Paso_del_tigre') + .70, 'cae', (0, 0, 5.8), (0, 0, 1), 1.0), (2.12, 'pie', (0, 0, 3.1), (0, 0, 1), .6), (2.60, 'pie', (0, 0, .4), (0, 0, -1), .6)],
    Codo_en_picada=[(.76, 'pie', (0, 0, .1), (0, 0, -1), .7), (g('Codo_en_picada'), 'golpe', (.05, .48, 1.62), (0, -.4, .5), .6), (g('Codo_en_picada', 1), 'golpe', (0, 1.16, 1.84), (0, -.4, 1), 1.5), (g('Codo_en_picada', 1), 'estalla', (0, 1.3, 1.84), (0, 1, 0), .6), (g('Codo_en_picada', 1) + .13, 'piso', (0, 0, 1.0), (0, 0, 1), .7), (g('Codo_en_picada', 1) + .24, 'cae', (0, 0, 2.3), (0, 0, 1), 1.0)],
    La_novena=[(.44, 'nota', (.6, .7, -.4), (0, 0, 1), .4), (g('La_novena'), 'golpe', (0, .32, 1.80), (.8, .4, .4), .85), (g('La_novena', 1), 'golpe', (0, 1.16, 1.86), (.7, .3, .8), 1.4), (g('La_novena', 1) + .28, 'pie', (0, 0, 0), (0, 0, 1), .8), (g('La_novena', 1) + .62, 'cae', (1.0, 0, 3.85), (.4, 0, 1), 1.0)],
    Clinch=[(g('Clinch'), 'agarra', (0, 1.36, 1.44), (0, .1, 1), .7), (g('Clinch', 1), 'golpe', (.05, .98, 1.18), (0, .6, 1), .95), (g('Clinch', 2), 'golpe', (-.05, .98, 1.18), (0, .6, 1), 1.15), (g('Clinch', 3) + .20, 'cae', (1.05, 0, 1.45), (0, 1, 0), 1.5), (g('Clinch', 3) + .20, 'piso', (1.05, 0, 1.45), (0, 0, 1), 1.2), (g('Clinch', 3) + .20, 'fogonazo', (1.05, .1, 1.45), (0, 1, 0), 1.3), (g('Clinch', 3) + .20, 'estalla', (1.0, .1, 1.4), (0, 1, 0), .9)],
    Codos_que_suben=[(g('Codos_que_suben') - .20, 'fogonazo', (0, .05, .1), (0, 1, 0), .6), (g('Codos_que_suben'), 'golpe', (.02, 1.36, 1.10), (0, .7, 1), .85), (g('Codos_que_suben', 1), 'golpe', (0, 1.66, 1.05), (0, 1, .4), 1.5), (g('Codos_que_suben', 1), 'estalla', (0, 2.0, .2), (0, 1, 0), .8), (g('Codos_que_suben', 1) + .80, 'piso', (0, 0, 0), (0, 0, 1), 1.0), (g('Codos_que_suben', 1) + 1.0, 'cae', (0, 0, 2.1), (0, 0, 1), 1.0)],
    Puno_meteoro=[(.67, 'piso', (0, 0, 0), (0, 0, 1), .8), (A.T_RAYO_CR, 'estalla', (0, 4.6, 1.7), (0, 1, 0), 1.2), (g('Puno_meteoro'), 'estalla', (0, .1, A.ZCR), (0, 1, 0), 2.0), (g('Puno_meteoro'), 'golpe', (0, .5, A.ZCR + .2), (0, 1, .5), 1.9), (g('Puno_meteoro'), 'piso', (0, 0, A.ZCR), (0, 0, 1), 2.0), (g('Puno_meteoro'), 'fogonazo', (0, .1, A.ZCR), (0, 1, 0), 1.6), (g('Puno_meteoro') + .85, 'cae', (.7, 0, 5.4), (0, 0, 1), 1.0), (3.06, 'pie', (0, 0, .6), (0, 0, -1), .7)],
    Dos_llamaradas=[(g('Dos_llamaradas'), 'lanza', (0, 1.4, 1.1), (0, 0, 1), 1.0), (_o1, 'toc', (0, 1.5, 3.7), (0, .2, 1), .3), (g('Dos_llamaradas', 1), 'lanza', (0, .2, 1.1), (0, 0, 1), 1.0), (_o2, 'golpe', (0, .25, 3.45), (0, .6, .8), 1.0), (_o2, 'fogonazo', (0, .2, 3.5), (0, 1, .4), .9), (_o2 + .46, 'cae', (0, 0, 4.2), (0, 0, 1), 1.0)],
    Zarpazo_de_fuego=[(.50, 'crece', (.4, 2.2, 0), (0, 1, 0), 1.0), (g('Zarpazo_de_fuego'), 'golpe', (0, .9, 2.95), (-1, .4, .5), 1.9), (g('Zarpazo_de_fuego'), 'piso', (.6, 0, 2.9), (0, 0, 1), 1.7), (g('Zarpazo_de_fuego'), 'fogonazo', (0, .2, 2.95), (-.5, .8, .3), 1.8), (g('Zarpazo_de_fuego'), 'estalla', (0, .2, 2.95), (0, 1, 0), .9), (g('Zarpazo_de_fuego') + .85, 'cae', (-2.4, 0, 4.4), (-1, 0, .6), 1.1)],
    Siete_punos=[(.44 + .10*i, 'nota', (0, 1.1, .3), (0, 0, 1), .3 + .05*i) for i in range(7)] + [(h - A.VUELA_P, 'lanza', (0, 1.32, 1.2), tuple(q), .7 if i < 6 else 1.3) for i, (h, q) in enumerate(zip(G['Siete_punos'], A.P_SP))] + [(h, 'estalla', tuple(q + np.array([0, .1, 0])), (0, 1, 0), .85 + .04*i if i < 6 else 1.5) for i, (h, q) in enumerate(zip(G['Siete_punos'], A.P_SP))],
    Molino_de_fuego=[(.80, 'pie', (0, 0, 0), (1, 0, 0), .8)] + [(h, 'golpe', (_re('Molino_de_fuego', h)[0], .95 + .12*(i % 3), _re('Molino_de_fuego', h)[2] - .26), ((-1)**i*.7, .2, .8), .75 + .05*i) for i, h in enumerate(G['Molino_de_fuego'])] + [(3.40, 'pie', (0, 0, 2.15), (1, 0, 0), .6)],
    Juramento=[(q, 'soga', (.2, 1.3, .7), (0, .3, 1), .6 + .15*i) for i, q in enumerate((.96, 1.96, 2.72))] + [(g('Juramento'), 'toc', (0, 1.20, .66), (0, .2, -1), .6), (g('Juramento', 1), 'toc', (0, 1.20, .66), (0, .2, -1), .7), (g('Juramento', 2), 'golpe', (0, 1.25, .80), (0, .4, 1), 1.3), (g('Juramento', 2), 'ruge', (0, 1.3, .4), (0, 1, 0), 1.4), (g('Juramento', 2), 'piso', (0, 0, 0), (0, 0, 1), 1.2), (g('Juramento', 2), 'estalla', (0, 1.4, .5), (0, 1, 0), .8), (g('Juramento', 2) + .60, 'cae', (0, 0, 3.5), (0, 0, 1), .9)],
    Dragon_de_fuego=[(c, 'nota', (0, 1.0, .2), (0, 0, 1), .3 + .06*i) for i, c in enumerate(A.T_CUENTA)] + [(g('Dragon_de_fuego', 8) - .62, 'junta', (-.5, 1.1, -.3), (0, 0, 1), 1.6), (g('Dragon_de_fuego', 8), 'dragon', (0, 1.2, 1.4), (0, 0, 1), 2.4), (g('Dragon_de_fuego', 8) + 1.45, 'rugido', (0, 7, 8), (0, 0, 1), 1.6), (g('Dragon_de_fuego', 9), 'cae_dragon', (0, 0, A.Z_DF), (0, 1, 0), 2.6)],
    Cola_que_corta=[(.62, 'pie', (0, 0, 0), (0, 0, -1), .9), (g('Cola_que_corta'), 'piso', (0, 0, 1.9), (0, 0, 1), 1.7), (g('Cola_que_corta'), 'fogonazo', (0, .05, 2.2), (0, .7, 1), 1.0), (g('Cola_que_corta') + .28, 'pie', (0, 0, .95), (0, 0, 1), .8), (g('Cola_que_corta', 1), 'estalla', (0, .2, 3.6), (0, 1, 0), 1.7), (g('Cola_que_corta', 1), 'golpe', (0, .7, 3.6), (0, 1, .1), 1.5), (g('Cola_que_corta', 1), 'fogonazo', (0, .1, 3.4), (0, 1, 0), 1.7), (g('Cola_que_corta', 1) + .95, 'cae', (-1.0, 0, 4.5), (-1, 0, 0), 1.0)],
    Dos_palmas=[(.55, 'crece', (0, 1.2, .6), (0, 0, 1), .8), (g('Dos_palmas'), 'lanza', (0, .8, .9), (0, .2, 1), 1.2), (g('Dos_palmas') + .06, 'corre', (0, 0, 2.0), (0, 0, 1), 1.0), (g('Dos_palmas'), 'piso', (0, 0, .5), (0, 0, 1), .8), (g('Dos_palmas', 1), 'golpe', (0, .9, A.Z_TG), (0, .8, .2), 1.9), (g('Dos_palmas', 1), 'estalla', (0, .1, A.Z_TG), (0, 1, 0), 1.5), (g('Dos_palmas', 1), 'fogonazo', (0, .5, A.Z_TG), (0, 1, 0), 2.0), (g('Dos_palmas', 1), 'piso', (0, 0, A.Z_TG), (0, 0, 1), 1.4), (g('Dos_palmas', 1) + .90, 'cae', (.5, 0, 5.2), (0, 0, 1), 1.1)],
    La_octava=[(0.0, 'golpe', (0, 1.25, .75), (0, .2, -1), 1.0), (.52, 'piso', (-.4, 0, .5), (0, 0, 1), .8)] + [(q, 'nota', (0, .1, .2), (0, 0, 1), .4 + .07*i) for i, q in enumerate(A.T_SIETE)] + [(A.T_OCTAVO, 'estalla', (0, 1.2, 0), (0, 1, 0), 2.2), (A.T_OCTAVO, 'piso', (0, 0, 0), (0, 0, 1), 1.4), (2.96, 'ruge', (0, 1.5, .3), (0, 1, 0), 1.8)] + [(g('La_octava', k), 'golpe', (_re('La_octava', g('La_octava', k))[0], 1.0 + .1*k, _re('La_octava', g('La_octava', k))[2]), tuple(_uni(A._PF[k + 1] - A._PF[k]) + np.array([0, .25, 0])), .95 + .10*k) for k in range(5)] + [(6.30, 'crece', (0, 3.4, -4.5), (0, 0, 1), 1.4), (6.80, 'ruge', (0, 1.5, .2), (0, 1, 0), 1.4), (g('La_octava', 5), 'estalla', (0, .8, 2.7), (0, 1, .3), 2.0), (g('La_octava', 5), 'golpe', (0, .8, 2.7), (0, 1, .5), 2.2), (g('La_octava', 5), 'estalla', (0, .2, 2.7), (0, 1, 0), 2.4), (g('La_octava', 5), 'piso', (0, 0, 2.75), (0, 0, 1), 2.2), (g('La_octava', 5), 'fogonazo', (0, .5, 2.75), (0, 1, .1), 2.2), (g('La_octava', 5) + 1.15, 'cae', (-.9, 0, 4.4), (0, 0, 1), 1.2)])

# ------------------------------------------------------------------------------ partículas: todo se calcula para el segundo t
AGUA3 = [((.42, .62, .82), (.05, .13, .22)), ((.80, .92, 1.0), (.18, .30, .38)), ((.12, .30, .56), (.02, .07, .17))]; ORO_ = ((1.0, .74, .34), (1.7, 1.05, .36)); LOSA = [np.asarray(c, float)*.62 for c in ((.26, .32, .40), (.34, .41, .50), (.18, .23, .31))]; LUZ_ = hx('ffd080'); FRIO = hx('a8d4ff')
late = A._late
class Agua(Monton):
    def gota(s, p, d, r, L_, c, e):
        """Una gota: ocho caras, gorda adelante y con cola atrás, según para dónde vuela."""
        d = _uni(d); a = _uni(np.cross(d, (.13, 1, .07))); b = np.cross(d, a); m = p; p1, p0 = p + d*r*1.0, p - d*r*L_; q = [m + a*r, m + b*r, m - a*r, m - b*r]
        for i in range(4): k = (1.15, .95, .70, .85)[i]; s.T += [(p1, q[i], q[(i + 1) % 4]), (p0, q[(i + 1) % 4], q[i])]; s.C += [np.asarray(c)*k, np.asarray(c)*k*.85]; s.E += [np.asarray(e)*k, np.asarray(e)*k*.8]
def _gotas(M, az, p, d, k, u, n, abre=.9, v=(1.4, 6.5), r=(.008, .030), oro=.10):
    D = _abanico(az, d, n, abre); V = az.uniform(*v, n)*(.7 + .35*k); W = az.uniform(.45, 1.15, n); RA = az.uniform(*r, n)*(.8 + .25*k); X = az.random(n)
    for i in range(n):
        if u >= W[i]: continue
        o = X[i] < oro; x, y = _v(p, D[i]*V[i]*(1.25 if o else 1), u, -8.5, 1.9), _v(p, D[i]*V[i]*(1.25 if o else 1), u + .015, -8.5, 1.9); f = 1 - (u/W[i])**3
        if x[1] < .014: continue
        c, e = ORO_ if o else AGUA3[i % 3]; M.gota(x, y - x + 1e-6, RA[i]*f*(.55 if o else 1) + .002, 1.2 + min(2.8, float(np.linalg.norm(y - x))*24), c, e)
def evento(t, ev, M, N, LU, sem=0, chispa=1.0):
    """Agrega a M (triángulos), N (nubes) y LU (luces) lo que se ve de un evento en el segundo t."""
    t0, q, p, d, k = ev; u = t - t0; p = np.asarray(p, float); az = np.random.default_rng(abs(int(t0*997)) + sem*31 + len(q))
    if u < -.001 or u > 2.2: return
    if q in ('golpe', 'toc', 'choca'):
        _gotas(M, az, p, np.asarray(d, float) + (0, .25, 0), k, u, int((26 if q != 'toc' else 7)*k*chispa) + 2, 1.0 if q != 'choca' else 2.4)
        if q == 'golpe':
            n = int(8*k); D = _abanico(az, np.asarray(d, float) + (0, .5, 0), n, .9)          # paja del muñeco
            for i in range(n):
                W = az.uniform(.6, 1.1)
                if u < W: x = _v(p, D[i]*az.uniform(1.4, 3.6), u, -4.2, 2.6) + np.array([math.sin(9*u + i), 0, math.cos(8*u + 2*i)])*.03*u; x[1] = max(.012, x[1]); M.pedazo(x, (.008, .055, .006), _rot((300*u + 70*i, 210*u + 40*i, 90*i)), np.asarray(PAJA[i % 3])*.8)
        for i in range(3 if q != 'toc' else 1): w = .28 + .1*i; u < w and N.append((p + _uni(d)*(.1 + .5*u) + az.normal(0, .09, 3), (.12 + .85*u)*(.8 + .3*k), '#cfe8ff', .30*(1 - u/w)*min(1, k)))
        LU.append(L.farol(p - _uni(d)*.05 + np.array([0, .05, 0]), (LUZ_*2.6 + FRIO*1.4)*k*math.exp(-u*14), .10)) if u < .30 else None
    elif q in ('agua', 'muerde'):
        _gotas(M, az, p, d, k, u, int(52*k*chispa), 1.15, (1.8, 7.4), (.010, .040), .06); LU.append(L.farol(p + np.array([0, .25, 0]), FRIO*2.4*k*math.exp(-u*6), .16)) if u < .6 else None
        for i in range(int(6*k)): a = 2*math.pi*i/max(1, int(6*k)); w = az.uniform(.6, 1.2); u < w and N.append((p*np.array([1, 0, 1]) + np.array([math.sin(a)*(.3 + 1.2*k*(1 - math.exp(-3*u))), .20 + .5*u, math.cos(a)*(.3 + 1.2*k*(1 - math.exp(-3*u)))]), (.25 + .6*u)*(.6 + .4*k), '#9cc4e6', .26*(1 - u/w)))
    elif q in ('piso', 'cae'):
        _gotas(M, az, p*np.array([1, 0, 1]) + np.array([0, .04, 0]), (0, 1, 0), k*.8, u, int((26 if q == 'piso' else 16)*k*chispa), 1.35, (1.2, 5.0), (.007, .024), .03)
        n = int((14 if q == 'piso' else 9)*k + 4)
        for i in range(n): a = 2*math.pi*(i + az.uniform(0, .6))/n; r = (.22 + 1.5*k*(1 - math.exp(-3.2*u)))*az.uniform(.75, 1.1); w = az.uniform(.6, 1.0); u < w and N.append((p*np.array([1, 0, 1]) + np.array([math.sin(a)*r, .06 + .22*u*az.uniform(.4, 1.2), math.cos(a)*r]), (.14 + .38*u)*(.6 + .45*k), '#8fb4d8', .24*(1 - u/w)*min(1.0, .5 + .5*k)))
        n = int((17 if q == 'piso' else 4)*k); D = _abanico(az, (0, 1, 0), n, .85); V = az.uniform(1.6, 4.6, n)*(.7 + .3*k)          # pedazos de losa
        for i in range(n):
            tv = max(.05, 2*D[i][1]*V[i]/9.0); w = min(u, tv + .10); y = D[i][1]*V[i]*u - 4.5*u*u if u < tv else max(0.0, .22*D[i][1]*V[i]*(u - tv) - 4.5*(u - tv)**2); r = az.uniform(.012, .034)*(1.35 if i < 4 else 1); f = 1 - max(0.0, (u - 1.5)/.6)
            if f > .05: M.pedazo(p*np.array([1, 0, 1]) + np.array([D[i][0]*V[i]*w, y + r*.6 + .01, D[i][2]*V[i]*w]), (r*f, r*.70*f, r*.85*f), _rot((420*w + 70*i, 260*w, 90*i)), LOSA[i % 3])
        if q == 'cae':
            for i in range(int(6*k)): w = az.uniform(.6, 1.1); D1 = _abanico(az, (0, 1, 0), 1, 1.0)[0]; x = _v(p + np.array([0, .1, 0]), D1*az.uniform(1.2, 2.8), u, -4.2, 2.8); x[1] = max(.012, x[1]); u < w and M.pedazo(x, (.008, .055, .006), _rot((260*u + 70*i, 190*u, 90*i)), np.asarray(PAJA[i % 3])*.8)
    elif q == 'trueno':          # alumbra el patio entero, tiritando
        f = late(u, .55) if u < .55 else 0.0; _gotas(M, az, p*np.array([1, 0, 1]) + np.array([0, max(.04, p[1]*.6), 0]), (0, 1, 0), k*.8, u, int(16*k*chispa), 1.3, (1.6, 5.6), (.006, .020), .55)
        if f > .02: LU.append(L.farol(p + np.array([.9, 4.6, .6]), hx('d6eaff')*30*k*f, .55)); LU.append(L.farol(p + np.array([0, .35, 0]), LUZ_*5.5*k*f, .16))
        for i in range(int(5*k)): a = 2*math.pi*i/max(1, int(5*k)); w = az.uniform(.7, 1.3); u < w and N.append((p*np.array([1, 0, 1]) + np.array([math.sin(a)*(.15 + .5*u), .10 + .9*u, math.cos(a)*(.15 + .5*u)]), (.14 + .5*u)*(.7 + .3*k), '#b8d4ee', .26*(1 - u/w)))
    elif q in ('pie', 'corre'):
        _gotas(M, az, p*np.array([1, 0, 1]) + np.array([0, .03, 0]), _uni(np.asarray(d, float)*np.array([1, 0, 1]) + np.array([0, .8, 0])), k*.7, u, int(14*k*chispa), .8, (1.0, 3.8), (.006, .020), 0.0)
        for i in range(5): a = 2*math.pi*(i + az.uniform(0, .8))/5; r = .10 + .55*k*(1 - math.exp(-4*u))*az.uniform(.6, 1.1); w = az.uniform(.5, .85); u < w and N.append((p*np.array([1, 0, 1]) + _uni(d)*.45*k*(1 - math.exp(-4*u)) + np.array([math.sin(a)*r, .05 + .18*u, math.cos(a)*r]), (.10 + .30*u)*(.7 + .4*k), '#8fb4d8', .22*(1 - u/w)*min(1.0, k + .2)))
    elif q in ('ruge', 'vuelve'):
        n = int(26*k*chispa)
        for i in range(n):          # el agua del piso sale empujada en redondo
            a = 2*math.pi*(i + az.uniform(0, .7))/n; w = az.uniform(.4, .8); b = np.array([math.sin(a), .22, math.cos(a)]); x, y = (_v(np.array([p[0], .05, p[2]*.35]) + b*.35, b*az.uniform(3.0, 6.5)*(.6 + .4*k), v, -7.0, 2.6) for v in (u, u + .015))
            if u < w and x[1] > .014: c, e = AGUA3[i % 3]; M.gota(x, y - x + 1e-6, az.uniform(.008, .024)*(1 - (u/w)**2) + .002, 2.6, c, e)
        for i in range(int(10*k + 4)): a = 2*math.pi*i/int(10*k + 4); w = az.uniform(.5, .95); b = np.array([math.sin(a), 0, math.cos(a)]); r = (.35 + 2.3*k*(1 - math.exp(-3*u)))*az.uniform(.7, 1.1); u < w and N.append((np.array([p[0], .10 + .22*u, p[2]*.35]) + b*r, (.18 + .45*u)*(.7 + .25*k), '#a4c6e4', .24*(1 - u/w)))
        LU.append(L.farol(p + np.array([0, .1, .2]), LUZ_*2.6*k*math.exp(-u*4), .16)) if u < .9 else None
    elif q == 'nota': LU.append(L.farol(p, LUZ_*(1.6 + 2.2*k)*math.exp(-u*7), .14)) if u < .5 else None

# ------------------------------------------------------------------------------ poner a los dos en el patio
_LZ = dict(FxZarpa=(FRIO*.95 + LUZ_*.45, .34, (0, .10, .60)), FxCaraA=(FRIO*.9 + LUZ_*.8, .30, (0, .30, .9)), FxCorona=(FRIO*.45, .30, (0, .30, 0)), FxSalpica=(LUZ_*.9 + FRIO*.4, .09, (0, 0, .1)), FxCharco=(FRIO*.14, .30, (0, .22, 0)), FxRemolino=(FRIO*.75, .20, (0, .5, 0)), FxEnso=(FRIO*.35 + LUZ_*.25, .30, (0, 0, 0)), FxTajo=(FRIO*.30 + LUZ_*.30, .16, (0, 0, 0)), FxArco=(FRIO*.28 + LUZ_*.25, .16, (0, 0, 0)), FxGancho=(FRIO*.28 + LUZ_*.25, .16, (0, 0, 0)), FxFelC=(FRIO*.55 + LUZ_*.55, .22, (0, .6, .1)), FxHoja=(LUZ_*.30, .10, (0, 0, 0)))
_BASE = lambda n: n if n[:6] == 'FxCara' else 'FxFel' + n[-1] if n[:5] == 'FxFel' else n.rstrip('0123456789')
def luces_de(e, M):
    """La luz que echan sus efectos y sus rayas encendidas, para que alumbren de verdad el patio y a los dos."""
    o = []; OC = [0.0, np.zeros(3)]; RA = [0.0, np.zeros(3)]; TR = []
    for i, q in enumerate(e.nodos):
        n = q['name']
        if i not in M or n[:2] not in ('Fx', 'Lu') or n[:3] == 'Luz' and n[3:7] == 'Cola': continue
        m = M[i]; s = float(np.linalg.norm(m[:3, :3], axis=0).max())
        if n[:3] == 'Luz':
            if s > .5: RA[0] += 1; RA[1] += m[:3, 3]
            continue
        if s < .02: continue
        b = _BASE(n)
        if b == 'FxTrueno': TR.append((m[:3, 3], m[:3, 3] + m[:3, 0], float(np.linalg.norm(m[:3, 1])))); continue
        if b == 'FxOcho': OC[0] += min(s, 6); OC[1] += m[:3, 3]*min(s, 6); continue
        if b in _LZ: c, r, d = _LZ[b]; u = m[:3, :3] @ np.asarray(d, float); o.append(L.farol(u + m[:3, 3], c*min(s, 2.2)*(min(s, 2.2) if b in ('FxZarpa', 'FxCaraA') else 1), r*min(1.0, s + .2)))
    for a, b, w in TR[:5]: L_ = float(np.linalg.norm(b - a)); c = a + (b - a)*.72; o.append(L.farol(c, LUZ_*.85*min(w, 3.0)*min(L_, 1.6)/len(TR)**.5, .10))
    if RA[0]: o.append(L.farol(RA[1]/RA[0] + np.array([0, .05, 0]), LUZ_*.075*RA[0], .30))
    if OC[0] > .3: o.append(L.farol(OC[1]/OC[0] + np.array([0, .45, 0]), (FRIO*.05 + LUZ_*.05)*min(OC[0], 24), .34))
    return o
def sin_rayas(clip, t): r = A.LISO.get(clip); return bool(r) and r[0] <= t < r[1]
def arma(e, g_, clip, t, W, antes=None, rival=True, chispa=1.0, eventos=None, te=None):
    """Todo lo de un cuadro de pelea: (cosas, marcas del piso, luces, nubes, posturas del rival). antes: el segundo del cuadro anterior, para filmar. El lugar va aparte: tigre_lamina.lugar(). te: el segundo de los eventos, si no es el mismo."""
    M = mundo(e, clip, t, W); o = L.de_modelo(e, M, antes=None if antes is None else mundo(e, clip, antes, W)); K = [liso(o) if sin_rayas(clip, t) else o]; RI = []; Mo, N, LU = Agua(), [], []
    f = rival if callable(rival) else A.RIVAL.get(clip) if rival else None          # rival: True, el de ese ataque; o una función del segundo
    if f:
        RI = f(t); RA = f(antes) if antes is not None else []; RA = RA if len(RA) == len(RI) else [None]*len(RI); K += [mueve(g_.cosas(p, a), W) for p, a in zip(RI, RA)]
    for ev in (EVENTOS.get(clip, ()) if eventos is None else eventos): evento(t if te is None else te, ev, Mo, N, LU, chispa=chispa)
    q = Mo.cosas(); K += [mueve(q, W)] if q is not None else []; N = [(lleva(W, c), r, co, al) for c, r, co, al in N]; LU = [(l[0], *lleva(W, l[1:4]), *l[4:]) for l in LU] + luces_de(e, M); return K, _marcas(clip, t, W), LU, N, M
def liso(q): k = np.array([n not in ('Raya', 'OroMojado') for n in q.nombres])[q.M]; o = L.Cosas(q.T[k], q.C[k], q.E[k], q.M[k], q.nombres); o.Tp = None if q.Tp is None else q.Tp[k]; return o
def _marcas(clip, t, W):
    a = math.atan2(W[0, 2], W[2, 2]); o = []
    for m in A.piso_en(clip, t):
        m = list(m); p = lleva(W, (m[1], 0, m[2])); m[1], m[2] = p[0], p[2]
        if m[0] == 2: m[3] = m[3] + a
        elif m[0] in (1, 4): d = W[:3, :3] @ np.array([m[3], 0, m[4]]); m[3], m[4] = d[0], d[2]
        o.append(tuple(m))
    return o

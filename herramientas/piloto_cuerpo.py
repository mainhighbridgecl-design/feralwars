"""Halcón Piloto: su guardia, sus caras y todo lo que el motor (aereo.py) necesita saber de su cuerpo.

Cara: up, lo (párpados en grados), ceno (enojo), ceja = (alto, giro), mira, pup, abre, parp, feliz, equis, mareo, amor, llama, agua, boca (grados), comis (-1 triste,
1 sonrisa), lengua, cach. Casco: vise (0 visera arriba, 1 abajo), hud (ojos de luz: 0 a 1), hudf (contentos), hudx (en X), hudm (mira roja), hudg (giro de enojo),
cop (peinado: 0 aplastado bajo el casco, 1 parado).
Hélice: hel = (alto, giros), helb = aletea (0 a 1), helf contenta, hcab = cabeza; heli = dónde está (None = parada en el casco).
El Cabo Cascarón: pel, pcab, palD, palI, pfeliz, pceja, ppico, pcasco, y pollo = dónde está (NADAP = no está).
Cosas: casco, masca (None = colgando; PUESTA), lentes, avion, mapa, paraca, peine, pollo, heli. mangas = la manguera se ve.
"""
import math
import numpy as np
from prismas import *
from aereo import *
import piloto
from piloto import EC, TOE, H_J, K_J, A_J, F_J, CC, MASC, T_J, S_J, E_J, W_J

NADA = lugar('raiz', (0, .6, .5), s=.002); NADAP = lugar('piso', (0, .05, .5), s=.002)
OBJETOS = ('casco', 'masca', 'lentes', 'avion', 'mapa', 'paraca', 'peine', 'pollo', 'heli')
PUESTA = lugar('Cabeza', tuple(MASC)); CUELGA_M = lugar('Cabeza', (-.190, .878, .072), (38, -58, -16), .84)
GUARDIA = dict(BASE_AVE, cad=(0, -.045, 0), cadg=(6, 0, 0), pec=(-4, 0, 0), cab=(0, 0, 0), pD=pie(.100, .020, 14), pI=pie(-.100, .020, -14), mD=None, mI=None, barre=-17, tuerce=0, alza=0, cola=(26, 0, 0), eje=(0, .62, 0),
               up=(38, 38), lo=(40, 40), ceno=(8, 8), ceja=((-2, 8), (-2, 8)), mira=(0, 0), pup=(1.0, 1.0), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, llama=0.0, agua=0.0, boca=0.0, comis=(0, 0), lengua=0.0, cach=(.80, .80),
               vise=0.0, hud=0.0, hudf=0.0, hudx=0.0, hudm=0.0, hudg=0.0, cop=0.0, mangas=1.0, hel=(0, 0, 0, 0), helb=0.0, helf=0.0, hcab=(0, 0, 0), pel=(0, 0, 0, 0), pcab=(0, 0, 0), palD=(0, 0), palI=(0, 0), pfeliz=0.0, pceja=0.0, ppico=0.0, pcasco=0.0,
               casco=None, masca=None, lentes=NADA, avion=NADA, mapa=NADAP, paraca=NADA, peine=NADA, pollo=NADAP, heli=None)
_c = lambda up, lo, ceno, al, an, pw=1.0, ph=None, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, pw if ph is None else ph), feliz=0, equis=0, mareo=0, amor=0, llama=0, agua=0), **k)
CARAS = dict(serio=_c(38, 40, 8, -2, 8), orgullo=_c(24, 34, 4, 2, 6, .95), alerta=_c(50, 46, 4, 6, 6, .78), enojo=_c(28, 28, 21, -12, 22, .72), furia=_c(30, 27, 24, -13, 26, .55, llama=1), concentra=_c(25, 24, 15, -8, 16, .70), sorpresa=_c(64, 58, 0, 14, -10, .70), susto=_c(68, 60, -4, 16, -20, .42), miedo=_c(54, 48, -12, 7, -26, .55), triste=_c(34, 46, -15, 3, -26, 1.35), llora=_c(22, 26, -17, 0, -30, 1.4, agua=1), emocion=_c(50, 50, -10, 8, -22, 1.5, agua=1),
             aburrido=_c(13, 38, 2, -7, 2, 1.0), astuto=_c(20, 24, 9, -8, 14, .85), tierno=_c(46, 48, -4, 8, -14, 1.5), sereno=_c(-12, 14, 0, 2, -4), feliz=_c(24, 24, 0, 9, -8, feliz=1), dolor=_c(-14, 9, 6, -9, 24), normal=_c(43, 44, 3, 3, 3, 1.05), equis=_c(-12, 14, 0, 6, -14, equis=1), mareo=_c(58, 54, 0, 8, -14, mareo=1), amor=_c(56, 52, 0, 12, -10, amor=1), vanidad=_c(16, 30, -2, 9, -4, 1.0))
COMBATE = dict(vise=1.0, hud=1.0, masca=PUESTA)          # visera abajo, mascarilla puesta: listo para volar
CALMA = dict(vise=0.0, hud=0.0, masca=None)

def cara(c, q, t):
    S = c.S; pon = c.pon; vi = lim(float(q['vise'])); pon('Mandibula', giro(q['boca'], 0, 0)); le = float(q['lengua']); pon('Lengua', giro(26*le, 5*le*math.sin(t*9), 0), (0, -.004*le, .040*le)); S['Lengua'] = np.array([1, 1, 1 + .25*le]); c.gira = {}
    for i, (l, g) in enumerate(LADO):
        k = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*k; co = q['comis'][i]; pon('Comisura' + l, eje_giro(X, math.radians(-34*co)), (0, .010*co, -.003*abs(co))); S['Comisura' + l] = np.ones(3)*(1 + .35*abs(co))
        ab = q['abre']*(1 - .16*vi); pon('Ojo' + l, giro(0, g*TOE, 0), (-g*.004*vi, 0, -.016*vi)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.75, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
        f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 14*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
        pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
        for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Llama', q['llama']*(1 + .10*math.sin(t*31 + g))), ('Agua', q['agua']*(1 + .06*math.sin(t*17 + g)))): v = float(v)*(vi < .5); pon(n + l, rz(g*t*7.0) if n == 'Mareo' else I3); S[n + l] = np.ones(3)*max(.002, v) if n != 'Llama' else np.maximum(.002, np.array([1, 1 + .16*math.sin(t*23 + g), 1])*v)
    co = float(q['cop'])
    for i in range(6): pon(f'Copete{i}'); S[f'Copete{i}'] = np.ones(3)*max(.002, co*(1 + .08*math.sin(t*5 + i)))

def extra(c, q, t):
    """Lo que se mueve aparte: visera y luces del casco, manguera, Hélice y el Cabo."""
    W, pos, S, P = c.W, c.pos, c.S, c.P; vi = float(q['vise']); c.pon('Visera', rx(math.radians(-50*(1 - vi)))); h = float(q['hud'])*(vi > .82); par = 1 - float(q['parp'].max()); gf, gx = float(q['hudf']), float(q['hudx']); base_h = h*max(0.0, 1 - gf - gx)
    for i, (l, g) in enumerate(LADO): c.pon('Hud' + l, rz(math.radians(g*float(q['hudg'])))); S['Hud' + l] = np.maximum(.002, np.array([1, max(.08, par), 1])*base_h); c.pon('HudFeliz' + l); S['HudFeliz' + l] = np.ones(3)*max(.002, h*gf); c.pon('HudX' + l); S['HudX' + l] = np.ones(3)*max(.002, h*gx)
    c.pon('HudMira', rz(t*2.5)); S['HudMira'] = np.ones(3)*max(.002, float(q['hudm'])*(vi > .82)*(1 + .12*math.sin(t*20)))
    # manguera: curva floja de la mascarilla al arnés
    a = pos['Mascarilla'] + W['Mascarilla'] @ (c.m.boca_o2 - P['Mascarilla']); b = pos['Torax'] + W['Torax'] @ (c.m.o2 - P['Torax']); da = W['Mascarilla'] @ uni(V(0, -1, .15)); db = W['Torax'] @ uni(V(-.45, -.25, 1.0)); L = float(np.linalg.norm(b - a)); hol = max(.05, .30 - L*.55); c1, c2 = a + da*hol, b + db*hol; e = c.ant.get('mang'); ob = [c1, c2]
    B = lambda u: a*(1 - u)**3 + 3*c1*u*(1 - u)**2 + 3*c2*u*u*(1 - u) + b*u**3; Q = [B(i/8) for i in range(9)]; up = W['Torax'] @ X; ve = float(q['mangas'])*(float(q['vis']) > .1)
    for i in range(8): d = Q[i + 1] - Q[i]; n = float(np.linalg.norm(d)); z = d/max(n, 1e-6); x = uni(up - z*np.dot(up, z)); W[f'Mang{i}'] = np.column_stack([x, np.cross(z, x), z]); pos[f'Mang{i}'] = Q[i]; S[f'Mang{i}'] = np.array([ve, ve, max(.002, n*ve)]) if ve > .01 else np.ones(3)*.002
    # Hélice
    y, *g = q['hel']; n = 'Heli'; R, p = W[n], pos[n]; W[n], pos[n] = R @ giro(*g), p + R @ V(0, y, 0); S['Heli'] = c.S.get('Heli', np.ones(3))
    for h_ in c.m.familia['Heli'] + c.m.familia['Pollo']:
        if h_ not in ('Heli', 'Pollo'): W.pop(h_, None)
    c.pon('HelCuerpo'); c.pon('HelCabeza', giro(*q['hcab'])); f = float(q['helf']); fl = float(q['helb'])
    for i in range(3): c.pon(f'HelCola{i}', giro(-6*math.sin(t*4 - i*.9) - 4*fl*math.sin(t*21 - i), 7*math.sin(t*2.7 - i*.8), 0))
    for l, s in LADO:
        c.pon('HelOjo' + l); S['HelOjo' + l] = np.ones(3)*max(.002, 1 - f if f < .5 else .002); c.pon('HelFeliz' + l); S['HelFeliz' + l] = np.ones(3)*max(.002, f if f >= .5 else .002)
        for j in range(2): a_ = fl*52*math.sin(t*TAU*13.7 + j*1.9) + (1 - fl)*(14 - 26*j + 5*math.sin(t*3 + j)); c.pon(f'HelAla{l}{j}', rz(math.radians(s*a_)) @ ry(math.radians(-s*(1 - fl)*(26 if j else 34))))
    # el Cabo
    y, *g = q['pel']; n = 'Pollo'; R, p = W[n], pos[n]; W[n], pos[n] = R @ giro(*g), p + R @ V(0, y, 0); f = float(q['pfeliz']); c.pon('PolCuerpo'); c.pon('PolCabeza', giro(*q['pcab'])); c.pon('PolPico', giro(34*float(q['ppico']), 0, 0)); c.pon('PolCasco', giro(0, 0, float(q['pcasco'])))
    for l, s in LADO:
        a_, d = q['pal' + l]; c.pon('PolAla' + l, rz(math.radians(s*a_)) @ rx(math.radians(-d))); c.pon('PolOjo' + l); S['PolOjo' + l] = np.ones(3)*max(.002, 1 - f if f < .5 else .002); c.pon('PolFeliz' + l); S['PolFeliz' + l] = np.ones(3)*max(.002, f if f >= .5 else .002); c.pon('PolCeja' + l, rz(math.radians(s*16*float(q['pceja']))), (0, .0015*abs(float(q['pceja'])), 0))
    for h_ in c.m.familia['Pollo'] + c.m.familia['Heli']:
        if h_ not in W: c.pon(h_)

CASA_H = lugar('Casco', (.150, 1.268, -.010), (0, 24, -34), 1.15)
def montar(m):
    m.raiz = 'Halcon'; m.objetos = dict(casco='Casco', masca='Mascarilla', lentes='Lentes', avion='Avion', mapa='Mapa', paraca='Paracaidas', peine='Peine', pollo='Pollo', heli='Heli')
    m.casa = dict(casco=lugar('Cabeza', tuple(m.piezas['Casco']['pivote'])), masca=CUELGA_M, lentes=NADA, avion=NADA, mapa=NADAP, paraca=NADA, peine=NADA, pollo=NADAP, heli=CASA_H); m.cara, m.extra = cara, extra
    m.apoya = ['Cadera', 'Torax', 'Cabeza', 'Casco', 'Mochila', 'PiernaD', 'PiernaI', 'CanaD', 'CanaI', 'PieD', 'PieI']; m.cuelga = [(f'Cola{b}{i}', 2.5 - .22*i, .28, 74, 2.6 + .7*i, .30) for b in 'AB' for i in range(5)] + [('Argolla', 3.0, .22, 50, .2, .2)]
    fam = lambda n: [n] + [k for h in m.orden if m.piezas[h]['padre'] == n for k in fam(h)]; m.familia = {'Pollo': fam('Pollo'), 'Heli': fam('Heli')}; m.rebota = []; m.salta = {}; m.dueno = {}; return m

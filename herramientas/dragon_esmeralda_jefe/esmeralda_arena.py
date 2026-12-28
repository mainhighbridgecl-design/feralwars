"""La cumbre donde duerme: columnas de basalto de seis lados, vetas de calcita, cubos de pirita, esmeraldas que crecieron alrededor de las
armas de quienes lo enfrentaron, el nido con el huevo, picos nevados y un mar de nubes. El piso lleva la estrella trapiche: seis rayos de esmeralda."""
import math, os, numpy as np
from forma import *
import set3d as s3
from set3d import *

ROCA = [hx(c) for c in ('27302f', '1f2829', '313a37', '2a3431', '39423d')]; NIEVE = hx('dfe9f2'); CALC = hx('cfc8b4'); PIR = hx('e0b24a')
RH = .66                                                     # radio de cada columna
def fbm(x, y, sem=0, oct_=5):
    rg = np.random.default_rng(sem); T = rg.random((64, 64)); o = 0; a = .5; f = 1.0
    for _ in range(oct_):
        u, v = x*f, y*f; i, j = np.floor(u).astype(int), np.floor(v).astype(int); p, q = u - i, v - j; p = p*p*(3 - 2*p); q = q*q*(3 - 2*q); g = lambda a_, b_: T[a_ % 64, b_ % 64]; o = o + a*((g(i, j)*(1 - p) + g(i + 1, j)*p)*(1 - q) + (g(i, j + 1)*(1 - p) + g(i + 1, j + 1)*p)*q); a *= .5; f *= 2.03
    return o

class Suma:
    def __init__(s): s.P, s.T, s.C, s.B, s.n = [], [], [], [], 0
    def __call__(s, P, T, C, b=0.0): P = np.asarray(P, float); T = np.asarray(T, int); s.P.append(P); s.T.append(T + s.n); s.C.append(np.broadcast_to(np.asarray(C, float), (len(T), 3))); s.B.append(np.full(len(T), b)); s.n += len(P)
    def g(s): P = np.concatenate(s.P); return dict(P=P, T=np.concatenate(s.T), col=np.clip(np.concatenate(s.C), 0, 1), br=np.concatenate(s.B), ex=np.zeros((len(P), 3)))

def columnas(rg):
    S, I = Suma(), Suma(); a = TAU*np.arange(6)/6; ca, sa = np.cos(a), np.sin(a); R = 30; D = {}; celdas = []
    for q in range(-R, R + 1):
        for r in range(-R, R + 1):
            x, z = RH*1.5*q, RH*math.sqrt(3)*(r + q/2); d = math.hypot(x, z)
            if d > 27: continue
            n = max(abs(q), abs(r), abs(q + r)); an = math.degrees(math.atan2(x, z)); borde = ss(11.5, 22, d); fr = .45 + .55*ss(20, 95, abs(an)); v = fbm(np.array([x*.16 + 9]), np.array([z*.16 + 4]), 3)[0]; h = rg.uniform(-.018, .018) + (borde*7.0*(v - .30)*fr + borde*rg.uniform(-.35, .35) if d > 11.5 else 0)
            if d > 22: h -= (d - 22)*rg.uniform(1.1, 2.2)
            est = n > 1 and n <= 9 and (q == 0 or r == 0 or q + r == 0) or n == 9; pie = -9 if d > 14 else -1.2; rr = RH*.972; col = ROCA[rg.integers(5)]*rg.uniform(.8, 1.25)
            if est: ch = .02; A = [np.stack([x + ca*rr*k, np.full(6, h + y), z + sa*rr*k], 1) for y, k in ((-.6, 1), (-.045, 1), (-.02, .94))]; P, T, u, k = loft(A); S(P, T, col*.8); P, T, u, k = loft([np.stack([x + ca*rr*w, np.full(6, h + y), z + sa*rr*w], 1) for y, w in ((-.10, .84), (.0, .84), (.022, .62))]); I(P, T, (.05, .55, .28)*np.array([.7, 1.0, .85, 1.25, .8, 1.1])[np.maximum(k, 0) % 6][:, None], n); celdas.append((x, z, n)); continue
            A = [np.stack([x + ca*rr*k, np.full(6, h + y), z + sa*rr*k], 1) for y, k in ((pie - h, 1), (-.05, 1), (0, .925))]; P, T, u, k = loft(A); c = np.repeat(col[None], len(T), 0)*np.where(k == -2, 1.12, .82)[:, None]; bis = (u > .5) & (k >= 0); c[bis] *= 1.55
            if rg.random() < .045: c[k == -2] = CALC*.75
            nie = d > 13 and (h > 1.6 or rg.random() < .30)
            if nie: c[(k == -2) | bis] = NIEVE*rg.uniform(.85, 1)
            S(P, T, c); D[(q, r)] = h
    return S, I, celdas

def espada(L=1.7):
    """Una espada de los que vinieron antes, clavada: P, T, color."""
    o = Suma(); hj = hx('b9c6cf'); P, T, u, k = loft([np.array([(-.075*w, y, 0), (0, y, .022*w), (.075*w, y, 0), (0, y, -.022*w)]) for y, w in ((0, .02), (.18, .9), (L*.72, 1.05))]); o(P, T, hj); 
    for a, b, r, c in ((V(-.26, L*.73, 0), V(.26, L*.73, 0), .045, PIR), (V(0, L*.73, 0), V(0, L*.93, 0), .034, hx('5a3320')), (V(0, L*.93, 0), V(0, L, 0), .065, PIR)): P, T, u, k = tubo([a, b], [r, r], 6); o(P, T, c)
    return o
def escudo():
    o = Suma(); a = TAU*np.arange(10)/10; an = lambda r, z: np.stack([np.cos(a)*r, np.sin(a)*r, np.full(10, z)], 1); P, T, u, k = loft([an(.50, 0), an(.50, .05), an(.42, .08), an(.12, .13)]); o(P, T, np.where((k % 2 == 0)[:, None], hx('7a2f2a'), hx('b8a27a'))); P, T, u, k = loft([an(.15, .10), an(.11, .19), an(.02, .21)]); o(P, T, PIR); return o
def casco():
    o = Suma(); a = TAU*np.arange(8)/8; an = lambda r, y: np.stack([np.cos(a)*r, np.full(8, y), np.sin(a)*r*1.1], 1); P, T, u, k = loft([an(.25, 0), an(.26, .16), an(.19, .30), an(.03, .37)]); o(P, T, hx('93a2ab')*np.where(k % 2 == 0, 1.1, .8)[:, None]); return o
def lleva(o, R, t, e=1.0): return [(P*e @ np.asarray(R).T + t, T, C) for P, T, C in zip(o.P, [t_ - n for t_, n in zip(o.T, np.cumsum([0] + [len(p) for p in o.P[:-1]]))], o.C)]

HUEVO = V(0, 1.25, -11.6)
def huevo(M):
    """El huevo: cáscara de esmeralda tallada, la luz que late adentro y la cría dormida, a contraluz."""
    n = 14; a = TAU*np.arange(n)/n; H_ = 2.05; sec = []
    for i, v in enumerate(np.linspace(0, 1, 11)): y = v*H_; r = .70*math.sin(math.pi*v**.86)**.82 if 0 < v < 1 else .02; sec.append(np.stack([np.cos(a + (i % 2)*TAU/n/2)*r, np.full(n, y - H_*.42), np.sin(a + (i % 2)*TAU/n/2)*r], 1))
    P, T, u, k = loft(sec); g = dict(P=P + HUEVO, T=T, col=np.tile(hx('18b86a'), (len(T), 1))*np.random.default_rng(3).uniform(.7, 1.3, (len(T), 1)), br=np.zeros(len(T)), ex=np.zeros((len(P), 3))); c = MallaB('huevo', g, M['cascara'], luz=1.0)
    o = Suma(); osc = hx('02140c'); t = np.linspace(0, 1, 22); esp = np.stack([.30*np.cos(t*5.2 - 1.2)*(1 - .45*t), -.10 + .40*np.sin(t*5.2 - 1.2)*(1 - .35*t) + .05, .03*np.sin(t*4)], 1); r = np.interp(t, [0, .12, .35, .7, 1], [.03, .10, .155, .08, .006]); P, T, _, _ = tubo(esp, r, 8); o(P, T, osc)      # cuerpo enroscado
    cab = esp[0]; P, T, _, _ = tubo([cab + V(.03, .02, 0), cab + V(-.06, -.05, 0), cab + V(-.19, -.10, 0), cab + V(-.27, -.11, 0)], [.05, .10, .062, .02], 7); o(P, T, osc); [o(*tubo([cab + V(-.02, .02, z), cab + V(.10, .10, z*1.6)], [.022, .002], 4)[:2], osc) for z in (-.04, .04)]
    for d in range(4): P, T, _, _ = tubo([V(.02, .02, .10), V(.16 + .05*d, .30 - .11*d, .12), V(.26 + .02*d, .30 - .23*d, .08)], [.018, .014, .003], 4); o(P, T, osc)
    P = np.array([V(.02, .02, .10)] + [V(.26 + .02*d, .30 - .23*d, .08) for d in range(4)]); o(P, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 2, 1), (0, 3, 2), (0, 4, 3)], osc); [o(*tubo([V(.10, -.18, z), V(-.04, -.26, z), V(-.14, -.21, z)], [.05, .035, .012], 5)[:2], osc) for z in (-.05, .07)]
    g = o.g(); g['P'] = g['P']*1.15 + HUEVO + V(0, .10, 0); cria = MallaB('cria', g, simple('cria', (.0, .02, .012), 1.0)); return c, cria

def nido(rg, roca, gem):
    for i in range(30):                                       # corona de cristales inclinados hacia afuera, más altos atrás
        a = TAU*i/30 + rg.uniform(-.08, .08); at = .5 - .5*math.cos(a); r = rg.uniform(1.25, 1.85); L = mz(.45, 2.7, at**1.5)*rg.uniform(.75, 1.2); p = HUEVO + V(math.sin(a)*r, -1.35, math.cos(a)*r); P, T, u, k = cristal(p, uni(V(math.sin(a)*.55, 1, math.cos(a)*.55)), L*.13 + .05, L + .5, rg); gem(P, T, tono_gema(u, k, rg))
    for y, r in ((-.95, 2.3), (-.55, 1.75)): a = TAU*np.arange(6)/6; P, T, u, k = loft([np.stack([np.cos(a)*r*w, np.full(6, HUEVO[1] + y + h), np.sin(a)*r*w + HUEVO[2]], 1) for h, w in ((-1, 1), (.0, 1), (.05, .95))]); roca(P, T, ROCA[2]*1.2)
def tono_gema(u, k, rg): t6 = rg.permutation([.34, .55, .80, 1.05, 1.45, .62]); G = hx('16c46c'); c = mz(G*.35, G, u[:, None])*t6[np.maximum(k, 0) % 6][:, None]; q = u > .8; c[q] = mz(G, hx('7fe0a8'), .45)*t6[(np.maximum(k[q], 0) + 2) % 6][:, None]; return c

def picos(rg):
    """Cordillera alrededor: crestas con nieve arriba y roca en lo empinado."""
    nr, na = 70, 380; r = np.geomspace(85, 620, nr); a = TAU*np.arange(na)/na; RR, AA = np.meshgrid(r, a, indexing='ij'); X, Z = RR*np.sin(AA), RR*np.cos(AA); X = X + rg.normal(0, .010, X.shape)*RR; Z = Z + rg.normal(0, .010, Z.shape)*RR; h = np.zeros_like(X); am, fr, pr = 1.0, .0100, 1.0
    for o_ in range(6): n = 1 - np.abs(2*fbm(X*fr + 40 + o_*7, Z*fr + 30 + o_*3, 20 + o_, 1)*1.0 - 1.0*.5*2); n = np.clip(n, 0, 1)**2.2; h += n*am*pr; pr = np.clip(n*1.6, 0, 1); am *= .52; fr *= 2.1
    h = h/1.35; env = ss(80, 170, RR)*(.42 + .75*ss(110, 420, RR)); Y = -42 + h*118*env; P = np.stack([X, Y, Z], -1).reshape(-1, 3); T = []
    for i in range(nr - 1):
        for j in range(na): x, y, z, w = i*na + j, i*na + (j + 1) % na, (i + 1)*na + (j + 1) % na, (i + 1)*na + j; T += [(x, y, z), (x, z, w)] if (i + j) % 2 else [(x, y, w), (y, z, w)]
    T = np.array(T); N_ = uni(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]))
    if N_[:, 1].mean() < 0: T = T[:, ::-1]; N_ = -N_
    cy = P[T].mean(1)[:, 1]; nie = (N_[:, 1] > .52 + .10*rg.random(len(T)) - .20*ss(5, 60, cy)) & (cy > -22); o = Suma(); o(P, T, np.where(nie[:, None], NIEVE*rg.uniform(.88, 1.0, (len(T), 1)), hx('46545e')*rg.uniform(.7, 1.2, (len(T), 1)))); return o
def nubes(rg):
    n = 110; x = np.concatenate([-np.geomspace(420, 14, n//2), np.geomspace(14, 420, n//2)]); X, Z = np.meshgrid(x, x, indexing='ij'); f = fbm(X*.045 + 50, Z*.045 + 31, 8); f2 = fbm(X*.011 + 5, Z*.011 + 3, 9); Y = -15.5 + (f - .45)*9 + (f2 - .5)*16; Y -= 10*np.exp(-(X*X + Z*Z)/400); P = np.stack([X, Y, Z], -1).reshape(-1, 3); m = len(x); T = [t for i in range(m - 1) for j in range(m - 1) for a in [i*m + j] for t in ((a, a + 1, a + m + 1), (a, a + m + 1, a + m))]; return P, np.array(T)

def cielos(dirc='/tmp/cielos'):
    """Tres cielos en panorámica: tarde (sol bajo y dorado), ira (noche de tormenta verde) y alba."""
    os.makedirs(dirc, exist_ok=True); W, H_ = 2048, 1024; u, v = np.meshgrid((np.arange(W) + .5)/W, (np.arange(H_) + .5)/H_); ph = (u - .5)*TAU; el = (.5 - v)*math.pi; dx, dz, dy = -np.cos(ph)*np.cos(el), -np.sin(ph)*np.cos(el), np.sin(el); e = dy; out = {}
    for nom, S, hor, med, alto, abajo, solc, cu, f0, bri in (
        ('tarde', SOL_T, 'ffb469', 'd98a7c', '27466e', 'b9807c', (1.0, .62, .28), ('ffd9a6', '7a5876'), .47, 1.0),
        ('ira', SOL_N, '5a4a86', '262250', '080a1e', '1c1a3c', (.82, .86, 1.0), ('7a72b4', '100e26'), .42, .72),
        ('alba', SOL_A, 'ffe2b8', 'f2b7a6', '5f8fc4', 'dcb7b0', (1.0, .82, .56), ('fff2dc', 'b48f9e'), .52, 1.05)):
        S = uni(S); c = mz(hx(hor), hx(med), ss(.0, .20, e)[..., None]); c = mz(c, hx(alto), ss(.10, .75, e)[..., None]); c = mz(c, hx(abajo), ss(.0, -.12, e)[..., None]); s = np.clip(dx*S[0] + dy*S[1] + dz*S[2], 0, 1); hacia = np.clip((dx*S[0] + dz*S[2])/np.maximum(1e-4, np.hypot(dx, dz)*math.hypot(S[0], S[2])), 0, 1); c = c*(.72 + .55*hacia[..., None]**2*ss(.6, .0, e)[..., None])
        k = 1/(np.maximum(e, 0) + .10); n = fbm(dx*k*.95 + 20, dz*k*.95 + 40, 5, 6); n2 = fbm(dx*k*.95 + 20 + S[0]*.12, dz*k*.95 + 40 + S[2]*.12, 5, 6); q = ss(f0, f0 + .22, n)*ss(.0, .06, e)*(1 - .55*ss(.45, 1, e)); lu = np.clip(.5 + (n2 - n)*-5.5 + .35*s**6, 0, 1.6); cc = mz(hx(cu[1]), hx(cu[0]), np.minimum(1, lu)[..., None])*(1 + .8*s[..., None]**5); c = c*(1 - q[..., None]*.92) + cc*q[..., None]*.92
        c = c + np.array(solc)*(s**900*9 + s**90*.55 + s**14*.24)[..., None]*(1 if nom != 'ira' else .7)
        if nom == 'ira':
            rg = np.random.default_rng(4); st = np.zeros((H_, W)); y = rg.integers(20, 470, 1500); x = rg.integers(0, W, 1500); st[y, x] = rg.random(1500)**5*2.4; c = c + (st*(1 - q))[..., None]; ve = np.exp(-((e - .30 - .08*np.sin(ph*3 + 1))/.10)**2)*(.35 + .65*fbm(ph*5 + 8, e*3, 7)); c = c + np.array([.04, .55, .30])*ve[..., None]*.62*(1 - .7*q[..., None])
        out[nom] = f'{dirc}/{nom}.exr'; import OpenEXR; OpenEXR.File({'compression': OpenEXR.ZIP_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGB': (c*bri).astype(np.float32)}).write(out[nom])
    return out
SOL_T = V(-.62, .20, -.76); SOL_N = V(.55, .62, -.55); SOL_A = V(.72, .22, -.40)

def aire(s, nt, sh, k=1.0):
    """Aire entre las cosas: lejos, cada material se pierde en el color del horizonte."""
    z = N(nt, 'ShaderNodeCameraData').outputs['View Distance']; a = mate(nt, 'SUBTRACT', 1.0, mate(nt, 'EXPONENT', mate(nt, 'DIVIDE', mate(nt, 'MAXIMUM', mate(nt, 'SUBTRACT', z, 16.0), 0.0), -190.0/k)), clamp=True); a = mate(nt, 'MULTIPLY', a, .93); em = N(nt, 'ShaderNodeEmission', {1: 1.0}); s.aires.append(em); lp = N(nt, 'ShaderNodeLightPath').outputs['Is Camera Ray']; return N(nt, 'ShaderNodeMixShader', {0: mate(nt, 'MULTIPLY', a, lp), 1: sh, 2: em.outputs[0]}).outputs[0]
class Arena:
    def __init__(s, sem=5):
        rg = np.random.default_rng(sem); s.aires = []; s.M = M = materiales(lambda nt, sh: aire(s, nt, sh))
        m, nt = nodos('roca'); c = atr(nt, 'Col'); no = N(nt, 'ShaderNodeTexNoise', {'Vector': atr(nt, 'rep').outputs['Vector'], 'Scale': 3.0, 'Detail': 5.0}); col = mezcla(nt, .55, c.outputs['Color'], rampa(nt, no.outputs[0], [(.3, (.55, .55, .55)), (.7, (1.35, 1.35, 1.35))]), 'MULTIPLY'); M['roca'] = fin(m, nt, aire(s, nt, N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': .52, 'Coat Weight': .12, 'Coat Roughness': .25}).outputs[0]))
        m, nt = nodos('nube'); a, b = N(nt, 'ShaderNodeBsdfDiffuse', {0: (.80, .84, .92, 1)}), N(nt, 'ShaderNodeBsdfTranslucent', {0: (.95, .90, .88, 1)}); M['nube'] = fin(m, nt, aire(s, nt, N(nt, 'ShaderNodeMixShader', {0: .4, 1: a.outputs[0], 2: b.outputs[0]}).outputs[0]))
        m, nt = nodos('pico'); M['pico'] = fin(m, nt, aire(s, nt, N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': atr(nt, 'Col').outputs['Color'], 'Roughness': .8}).outputs[0]))
        m, nt = nodos('cascara'); c = atr(nt, 'Col').outputs['Color']; t = N(nt, 'ShaderNodeBsdfTransparent', {0: (.34, .96, .60, 1)}); g = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .06, 'Coat Weight': 1.0, 'Coat Roughness': .02}); fr = N(nt, 'ShaderNodeLayerWeight', {'Blend': .45}); sh = N(nt, 'ShaderNodeMixShader', {0: mate(nt, 'MULTIPLY_ADD', fr.outputs['Facing'], .62, .16), 1: t.outputs[0], 2: g.outputs[0]}).outputs[0]; at = N(nt, 'ShaderNodeEmission', {0: mezcla(nt, fr.outputs['Facing'], (.55, 1.0, .66), (.04, .55, .24)), 1: atr(nt, 'luz').outputs['Fac']}); at2 = N(nt, 'ShaderNodeMixShader', {0: N(nt, 'ShaderNodeMath', {0: atr(nt, 'luz').outputs['Fac'], 1: .001}, operation='GREATER_THAN').outputs[0], 1: t.outputs[0], 2: at.outputs[0]}).outputs[0]; M['cascara'] = fin(m, nt, N(nt, 'ShaderNodeMixShader', {0: N(nt, 'ShaderNodeNewGeometry').outputs['Backfacing'], 1: sh, 2: at2}).outputs[0])
        m, nt = nodos('nucleo'); lw = N(nt, 'ShaderNodeLayerWeight', {'Blend': .3}); em = N(nt, 'ShaderNodeEmission', {0: (.42, 1.0, .62, 1), 1: atr(nt, 'luz').outputs['Fac']}); tr = N(nt, 'ShaderNodeBsdfTransparent'); M['nucleo'] = fin(m, nt, N(nt, 'ShaderNodeMixShader', {0: mate(nt, 'POWER', lw.outputs['Facing'], 1.2), 1: em.outputs[0], 2: tr.outputs[0]}).outputs[0])
        roca, inc, s.celdas = columnas(rg); gem = Suma(); fino = Suma(); s.pilares = []
        nido(rg, roca, gem)
        # esmeraldas grandes al borde, con armas adentro
        for i, (an, d, L, arma) in enumerate(((-158, 14.0, 4.6, 0), (-128, 15.5, 3.6, 1), (150, 14.5, 5.2, 2), (122, 13.6, 3.2, 0), (98, 16.0, 4.4, 1), (-98, 14.2, 4.2, 2), (-72, 15.6, 3.0, 0), (66, 14.6, 3.4, 0), (-42, 17.0, 2.4, 1), (38, 17.2, 2.6, 2), (178, 18.5, 7.4, None), (-140, 19.5, 6.6, None), (135, 19.6, 6.0, None))):
            a = math.radians(an); c = V(math.sin(a)*d, .1, math.cos(a)*d); h0 = 0 if d < 14.4 else 1.0*ss(14, 20, d)
            for j in range(9 if L > 3 else 6): f = 0 if j == 0 else 1; b = rg.uniform(0, TAU); l = L*(1 if j == 0 else rg.uniform(.25, .62)); p = c + V(math.cos(b), 0, math.sin(b))*f*rg.uniform(.35, 1.0)*L*.26 + V(0, h0, 0); dd = uni(V(math.cos(b)*f*rg.uniform(.25, .7) + rg.uniform(-.12, .12), 1, math.sin(b)*f*rg.uniform(.25, .7) + rg.uniform(-.12, .12))); P, T, u, k = cristal(p, dd, l*rg.uniform(.15, .19), l, rg); gem(P, T, tono_gema(u, k, rg))
            if arma is not None:
                hac = uni(V(-math.sin(a), 0, -math.cos(a))); q = c + hac*(L*.42 + .35); G_ = [espada, escudo, casco][arma](); R_ = {0: eje(V(0, 0, 1), rg.uniform(-.2, .2)) @ eje(V(1, 0, 0), .12), 1: eje(V(0, 1, 0), a + math.pi + rg.uniform(-.3, .3)) @ eje(V(1, 0, 0), -.35), 2: eje(V(0, 1, 0), rg.uniform(0, 6))}[arma]
                y0 = .75 if arma == 1 else (.95 if arma == 2 else .15)
                for P, T, C in lleva(G_, R_, q + V(0, y0, 0), 1.25): fino(P, T, C)
                P, T, u, k = cristal(q - V(0, .1, 0), uni(V(rg.uniform(-.1, .1), 1, rg.uniform(-.1, .1))), .52, 2.75, rg, punta=.22); s.pilares.append((P, T))
        for i in range(70): a = rg.uniform(0, TAU); d = rg.uniform(11.8, 19); l = rg.uniform(.15, .7); P, T, u, k = cristal(V(math.sin(a)*d, 0, math.cos(a)*d), uni(V(rg.uniform(-.5, .5), 1, rg.uniform(-.5, .5))), l*.18, l, rg); gem(P, T, tono_gema(u, k, rg))
        for i in range(110):                                   # pirita: cubos perfectos, como en la mina
            a = rg.uniform(0, TAU); d = rg.uniform(10.5, 19); e_ = rg.uniform(.04, .13); R_ = eje(rg.normal(size=3), rg.uniform(0, 3)); q = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)*e_ @ R_.T + V(math.sin(a)*d, e_*.4, math.cos(a)*d); T = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]; fino(q, T, PIR*rg.uniform(.7, 1.1))
        s.roca = MallaB('roca', roca.g(), M['roca']); s.inc = MallaB('estrella', inc.g(), M['gemas'], luz=.25); s.inc_n = np.concatenate(inc.B); s.gem = MallaB('gemas_a', gem.g(), M['gemas'], luz=.22); s.fino = MallaB('fino', fino.g(), simple('fino', rug=.32, met=.75, atrib=True))
        v = Suma(); [v(P, T, hx('2fd07c')) for P, T in s.pilares]; s.vitrina = MallaB('vitrina', v.g(), M['cascara'], luz=0.0)
        pk = picos(rg); s.picos = MallaB('picos', pk.g(), M['pico']); P, T = nubes(rg); s.nub = malla_fija('nubes', P, T, M['nube'], liso=True); s.huevo, s.cria = huevo(M); s.huevo.brillo_cara(np.full(len(s.huevo.g['T']), 1.1))
        ci = cielos() if not os.path.exists('/tmp/cielos/alba.exr') else {k: f'/tmp/cielos/{k}.exr' for k in ('tarde', 'ira', 'alba')}
        w = bpy.data.worlds.new('cielo'); bpy.context.scene.world = w; w.mist_settings.start = 0; w.mist_settings.depth = 600; w.mist_settings.falloff = 'LINEAR'; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); im = {k: N(nt, 'ShaderNodeTexEnvironment', image=bpy.data.images.load(v)) for k, v in ci.items()}; s.m1 = N(nt, 'ShaderNodeMix', {}, data_type='RGBA'); s.m2 = N(nt, 'ShaderNodeMix', {}, data_type='RGBA'); nt.links.new(im['tarde'].outputs[0], s.m1.inputs[6]); nt.links.new(im['ira'].outputs[0], s.m1.inputs[7]); nt.links.new(s.m1.outputs[2], s.m2.inputs[6]); nt.links.new(im['alba'].outputs[0], s.m2.inputs[7]); s.bg = N(nt, 'ShaderNodeBackground', {0: s.m2.outputs[2], 1: 1.0}); nt.links.new(s.bg.outputs[0], N(nt, 'ShaderNodeOutputWorld').inputs[0])
        s.luces()
    def luces(s, ira=0.0, alba=0.0, fuerza=1.0):
        """ira 0..1 pasa de la tarde a la noche de tormenta; alba 0..1, al amanecer."""
        s.ira, s.alba = ira, alba; s.m1.inputs[0].default_value = ira; s.m2.inputs[0].default_value = alba; T, I_, A = (np.array(x) for x in ((1.0, .60, .30), (.70, .80, 1.0), (1.0, .76, .50))); d = uni(mz(mz(SOL_T, SOL_N, ira), SOL_A, alba)); c = mz(mz(T, I_, ira), A, alba); e = mz(mz(4.6, 2.3, ira), 4.2, alba); sol('sol', d, c.tolist(), e*fuerza, 1.2); r = mz(mz(np.array([.86, .84, 1.0]), np.array([.50, .46, .95]), ira), np.array([.75, .82, 1.0]), alba); sol('relleno', V(.55, .62, .85) if ira < .5 else V(-.4, .7, .8), r.tolist(), mz(mz(2.5, 1.15, ira), 2.0, alba)*fuerza, 14); s.bg.inputs[1].default_value = mz(mz(1.0, .75, ira), 1.0, alba)*fuerza; c = mz(mz(NIEBLA['tarde'], NIEBLA['ira'], ira), NIEBLA['alba'], alba); [setattr(e.inputs[0], 'default_value', (*c.tolist(), 1)) for e in s.aires]
    def estrella(s, L): s.inc.brillo_cara(L if np.ndim(L) else np.full(len(s.inc_n), L))           # brillo por anillo: L = f(s.inc_n)

NIEBLA = {'tarde': hx('e9a98a')*.95, 'ira': hx('3a3768')*.55, 'alba': hx('f3cdbb')*1.0}

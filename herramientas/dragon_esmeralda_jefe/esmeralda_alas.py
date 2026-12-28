"""Alas: brazo con músculo y escamas, cuatro dedos y una membrana de vitral verde que deja pasar la luz.
Cada paño se reparte entre sus dos dedos y una fila de huesos al medio (velas) que lo inflan con el aire."""
import math, numpy as np
from forma import *
import esmeralda as e
from esmeralda import H, IX, LUT, LUT2, ESM, ESM2, GEMA, MENTA, CAL, CAL2, CAL3, NOCHE, ASTA, ORO

def dedo(d, s, n):
    """Puntos de un dedo en reposo, con u de 0 a 1."""
    a = [H[f'dedo{d}0{s}']['p'], H[f'dedo{d}0{s}']['q'], H[f'dedo{d}1{s}']['q'], H[f'dedo{d}2{s}']['q']]; u = np.linspace(0, 1, n); return np.stack([np.interp(u, [0, .40, .73, 1], [p[k] for p in a]) for k in range(3)], 1)

def peso_dedo(d, s, u):
    """Reparto a lo largo del dedo (suave en las coyunturas): lista de (hueso, peso)."""
    a = ss(.32, .48, u); b = ss(.65, .81, u); return [(IX[f'dedo{d}0{s}'], 1 - a), (IX[f'dedo{d}1{s}'], a*(1 - b)), (IX[f'dedo{d}2{s}'], a*b)]
def peso_vela(v, s, u): a = ss(.15, .5, u); b = ss(.5, .9, u); return [(IX[f'vela{v}0{s}'], 1 - a), (IX[f'vela{v}1{s}'], a*(1 - b)), (IX[f'vela{v}2{s}'], a*b)]

def alas(D, rg):
    M = D.malla
    for s, g in (('D', 1), ('I', -1)):
        b = Bulto(); A0, A1, A2, A3 = H['ala0' + s]['p'], H['ala1' + s]['p'], H['ala2' + s]['p'], H['ala2' + s]['q']; h = b.hueso
        h(A0, A1, .30, .17, .1); b.bola(mz(A0, A1, .35) + V(0, .06, .05), (.42, .24, .26), .15); h(A1, A2, .185, .115, .08); b.bola(mz(A1, A2, .28) + V(0, .02, .06), (.42, .16, .17), .12); b.bola(A1 + V(0, 0, -.05), .19, .08); h(A2, A3, .135, .11, .08)
        P, T = b.malla(.03); P, T = aligerar(P, T, 1800); nom = ['ala0' + s, 'ala1' + s, 'ala2' + s]; J, W = e.pesos(P, nom); M.pon('piel', P, T, e.PIEL, J, W)
        _, Q = repartir(P, T, lambda p: np.interp(np.abs(p[:, 0]), [.5, 2.25, 5.0], [.118, .088, .058]), 3 + (g > 0)); N = b.normal(Q); Q = b.posar(Q, 2); J, W = e.pesos(Q, nom); F = np.where((np.abs(Q[:, 0]) < 2.45)[:, None], uni(A1 - A0), uni(A2 - A1)); col, oro = e.tono(Q, N, rg); r = np.interp(np.abs(Q[:, 0]), [.5, 2.25, 5.0], [.118, .088, .058]); e.pon_escamas(M, Q, N, F, r*1.36*rg.uniform(.92, 1.15, len(Q)), col, J, W, alto=rg.uniform(.65, 1.05, len(Q)))
        # dedos: varillas con nudillos
        for d in range(4):
            n = 19; F_ = dedo(d, s, n); u = np.linspace(0, 1, n); nud = sum(np.exp(-((u - c)/.03)**2) for c in (.0, .40, .73)); R = (.072 if d < 2 else .062)*(1 - .80*u)*(1 + .42*nud) + .004; P, T, U, K = tubo(F_, R, 7, fijo=True); c = mz(LUT2, LUT, .4)*np.where(K % 2 == 0, 1.15, .85)[:, None]; c = mz(c, CAL2*.8, (ss(.55, 1.0, U)*.8)[:, None]); w = [peso_dedo(d, s, x) for x in u]; J = np.repeat(np.array([[q[0] for q in x] for x in w]), 7, 0); W = np.repeat(np.array([[q[1] for q in x] for x in w]), 7, 0); M.pon('cuerpo', P, T, c, J, W)
            for c in (.40, .73): i = int(c*(n - 1)); garrita(M, F_[i] + V(0, .04, 0), V(0, .85, -.35), .15*(1.1 - c*.5), IX[f'dedo{d}{0 if c < .5 else 1}{s}'])
        # pulgar: la garra de la muñeca; de esmeralda en el ala izquierda
        base = A2 + V(.10*g, .10, .06); d_ = uni(V(.25*g, .75, .85)); 
        if g > 0: e.garra(M, base, d_, .62, .085, 'ala2' + s, .8)
        else:
            from esmeralda_gemas import pon; pon(M, base, d_, .10, .66, rg, IX['ala2' + s], None, punta=.5); pon(M, base + V(.05, .02, -.05), uni(d_ + V(-.5, .2, -.2)), .06, .34, rg, IX['ala2' + s], None, punta=.5)
        membrana(M, s, g, rg)

def garrita(M, p, d, L, hu): d = uni(d); P, T, u, k = tubo([p - d*L*.2, p + d*L*.4, p + d*L + V(0, 0, -.25*L)], [L*.26, L*.20, .003], 5); M.pon('cuerpo', P, T, mz(ASTA*1.5, CAL, ss(.1, .8, u)[:, None]), hu, None)

def membrana(M, s, g, rg):
    nu, nv = fino.grilla; us = np.linspace(0, 1, nu); B = 60
    hip = V(.50*g, 3.25, -1.75); flanco = catmull([H['ala0' + s]['p'] + V(.02*g, -.05, -.10), V(.62*g, 3.62, -.4), V(.60*g, 3.42, -1.1), hip], nu); raiz_w = lambda w: mz(H['ala2' + s]['p'], H['ala1' + s]['p'], w/.62) if w < .62 else mz(H['ala1' + s]['p'], flanco[0], (w - .62)/.38)
    # muescas del borde: años de peleas (paño, dónde, hondura, ancho)
    mue = {('I', 1): [(.35, .20, .05), (.72, .10, .04)], ('D', 0): [(.62, .13, .04)], ('I', 3): [(.40, .16, .05)], ('D', 2): [(.45, .22, .045)], ('D', 3): [(.7, .10, .04)], ('I', 0): [(.30, .08, .03)]}
    for v in range(4):
        F0 = dedo(v, s, B); F1 = dedo(v + 1, s, B) if v < 3 else None; P = np.zeros((nu, nv + 1, 3)); X = np.zeros((nu, nv + 1, 3)); Js, Ws = [], []; ini = .02 if v < 3 else 0
        for j in range(nv + 1):
            w = j/nv; hon = 1 - (.20 if v < 3 else .10)*(4*w*(1 - w))**.8 - sum(h*max(0, 1 - abs(w - c)/a) for c, h, a in mue.get((s, v), []))
            if v == 3: hon -= .10*(abs(math.sin(w*math.pi*2)))**.8
            for i in range(nu):
                u = ini + (us[i]*hon)*(1 - ini); q = lambda F: np.array([np.interp(u*(B - 1), np.arange(B), F[:, k]) for k in range(3)])
                if v < 3: P[i, j] = mz(q(F0), q(F1), w)
                else:
                    fl = np.array([np.interp(u*(nu - 1), np.arange(nu), flanco[:, k]) for k in range(3)]); c00, c10, c01, c11 = F0[0], F0[-1], flanco[0], flanco[-1]; far = mz(c10, c11, w); P[i, j] = mz(q(F0), fl, w) + mz(raiz_w(w) + (c00 - raiz_w(0))*max(0, 1 - w/.3), far, u) - (mz(mz(c00, c01, w), mz(c10, c11, w), u))
                X[i, j] = (u, w, us[i])
                b0, b1, b2 = (1 - w)**2, 2*w*(1 - w), w*w; L = [(a, k*b0) for a, k in peso_dedo(v, s, u)] + [(a, k*b1) for a, k in peso_vela(v, s, u)]
                if v < 3: L += [(a, k*b2) for a, k in peso_dedo(v + 1, s, u)]
                else:
                    z = P[i, j][2]; k = ss(.25, .80, u); L += [(IX['pecho'], b2*(1 - k)), (IX['lomo1'], b2*k)]; a = (1 - u)**4*ss(-.02, .24, w); rz = [(IX['ala1' + s], 1 - ss(.50, .74, w)), (IX['ala0' + s], ss(.50, .74, w))]; L = [(k, x*(1 - a)) for k, x in L] + [(k, x*a) for k, x in rz]
                L = sorted(L, key=lambda t: -t[1])[:8]; t = sum(x for _, x in L); L += [(0, 0.0)]*(8 - len(L)); Js.append([k for k, _ in L]); Ws.append([x/t for _, x in L])
        Js = np.array(Js).reshape(nv + 1, nu, 8).transpose(1, 0, 2).reshape(-1, 8); Ws = np.array(Ws).reshape(nv + 1, nu, 8).transpose(1, 0, 2).reshape(-1, 8); T, C = [], []
        for i in range(nu - 1):
            for j in range(nv):
                a = i*(nv + 1) + j; T += [(a, a + 1, a + nv + 2), (a, a + nv + 2, a + nv + 1)]; u = (i + .5)/(nu - 1); c = mz(ESM*.7, GEMA, ss(.05, .75, u)); c = mz(c, hx('9be86a'), ss(.70, 1.0, u)*.55); C += [c, c]
        T = np.array(T); PP = P.reshape(-1, 3); n = np.cross(PP[T[:, 1]] - PP[T[:, 0]], PP[T[:, 2]] - PP[T[:, 0]]).sum(0)
        if n[1] < 0: T = T[:, ::-1]
        M.pon('vela', PP, T, np.array(C), np.array(Js), np.array(Ws), 0, extra=np.stack([X[..., 0].ravel() + v*2 + (8 if g < 0 else 0), X[..., 1].ravel(), np.zeros(nu*(nv + 1))], 1))
        for k in range(3):                                      # la vela descansa al medio del paño
            i = int([.18, .50, .85][k]*(nu - 1)); H[f'vela{v}{k}{s}']['p'] = P[i, nv//2].copy(); H[f'vela{v}{k}{s}']['q'] = P[min(nu - 1, i + 4), nv//2].copy()
        # costuras de esmeralda: donde se rajó, sanó en cristal
        for c, h, a in mue.get((s, v), []):
            j = c*nv; cam = []; Jc, Wc = [], []
            for i in np.linspace(nu - 1, nu*(.62 - h), 9): i0 = int(np.clip(round(i), 0, nu - 1)); jj = int(np.clip(round(j + math.sin(i*.55)*1.1), 0, nv)); cam.append(P[i0, jj]); q = i0*(nv + 1) + jj; Jc.append(Js[q]); Wc.append(Ws[q])
            P_, T_, u_, k_ = tubo(np.array(cam), [.026]*3 + [.022]*3 + [.017, .010, .002], 4, aplana=.8, fijo=True); M.pon('costura', P_, T_, GEMA, np.repeat(np.array(Jc), 4, 0), np.repeat(np.array(Wc), 4, 0), 1.0)
    # paño chico de adelante, del hombro a la muñeca
    a0, a1, a2 = H['ala0' + s]['p'] + V(.05*g, 0, .25), H['ala1' + s]['p'], H['ala2' + s]['p']; bo = catmull([a0, mz(a0, a2, .5) + V(0, -.08, .30), a2 + V(0, 0, .02)], 12); ho = [mz(a0, a1, x/.45) if x < .45 else mz(a1, a2, (x - .45)/.55) for x in np.linspace(0, 1, 12)]; P, J, W, X = [], [], [], []
    for i in range(12):
        for j in range(5): f = j/4; P.append(mz(ho[i], bo[i], f)); x = i/11; k = ss(.35, .55, x); J.append([IX['ala0' + s], IX['ala1' + s]]); W.append([1 - k, k]); X.append((f*.6 + 16, x, 0))
    T = [t for i in range(11) for j in range(4) for a in [i*5 + j] for t in ((a, a + 1, a + 6), (a, a + 6, a + 5))]; M.pon('vela', np.array(P), np.array(T), ESM*.9, np.array(J), np.array(W), 0, extra=np.array(X))

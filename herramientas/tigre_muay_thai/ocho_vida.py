"""Las animaciones de Ocho en el juego. CLIPS[nombre] = (duración, postura(t), efectos o None). Los golpes salen de la guardia y vuelven a ella."""
from ocho_fx import *
TAU = 2*math.pi; seno = lambda x: math.sin(TAU*x); tramo = lambda t, a, b: float(S_(t, a, b)); az_ = random.Random(77)
def puls(t, a, b, e=.10, s=.16): return tramo(t, a, a + e)*(1 - tramo(t, b - s, b))
# ------------------------------------------------------------------ posturas base
GMD = lambda x=.37, y=1.19, z=.40: mano((x, y, z), (-.35, .5, -.79), (-.18, .84, .51), 1.0, 'R', (.75, -.70, 0), .6)
GMI = lambda x=-.35, y=1.21, z=.50: mano((x, y, z), (.35, .5, -.79), (.14, .82, .55), 1.0, 'R', (.75, -.66, 0), .6)
GA = cara(con(P_['guardia'], cadera=(0, -.06, 0), manoD=GMD(), manoI=GMI(), cola=(16, 0, 10, 0)), 'fiero')
SD = lambda x=.58, y=.80, z=.14, c=.6: mano((x, y, z), (-.1, .25, 1), (.22, -1, .16), c, 'T', (.62, -.45, -.55)); SI = lambda x=-.58, y=.80, z=.14, c=.6: espejo(SD(-x, y, z, c))
IDL = cara(con(cadera=(0, -.025, 0), giro=(2, 9, 0), torso=(5, -5, 0), cabeza=(0, 0, 0), pieD=pie(.05, 0, -.07, 0, 20), pieI=pie(-.04, 0, .06, 0, -12), manoD=SD(), manoI=SI(), respira=.3), 'calma')
ABD = lambda x=.84, y=1.20, z=.20, c=.15: mano((x, y, z), (.1, 1, .1), (.75, .15, .55), c, 'T', (.2, -1, -.4)); ABI = lambda x=-.84, y=1.20, z=.20, c=.15: espejo(ABD(-x, y, z, c))
def guino(p, t, ts):
    for a in ts:
        k = puls(t, a, a + .20, .07, .09)
        for l in 'DI': p['parpado' + l] = p['parpado' + l]*(1 - k) + k
def vive(T, n=1, cola=9, v=1, resp=.35, pes=()):
    """Lo que nunca se queda quieto: respira, mueve la cola y pestañea."""
    def s(p, t): p['respira'] = p['respira'] + resp*seno(n*t/T - .2); p['torso'][0] += -.9*seno(n*t/T - .2); p['onda'] = np.array([cola, v*t/T]); guino(p, t, pes)
    return s
def tiembla(t, a, b, k=1.0): e = puls(t, a, b, .06, .12)*k; return np.array([math.sin(t*71)*.8 + math.sin(t*113)*.5, math.sin(t*89 + 1)*.8, math.sin(t*97 + 2)*.6])*e
# ------------------------------------------------------------------ la tinta: quién aparece, dónde y cuándo
class Tinta:
    def __init__(s): s.L = []; s.n = {}
    def toma(s, q): i = s.n.get(q, 0); s.n[q] = i + 1; assert f'{q}{i}' in M_JUEGO.piezas, (q, i); return f'{q}{i}'
    def __call__(s, t, W, pos): return {n: r for n, f in s.L for r in (f(t, W, pos),) if r is not None}
    def pone(s, n, f): s.L.append((n, f))
    def pinta(s, P, ts, w, ce=(0, .9, 0), dura=.24, q='FxT', plano=None, grueso=1.0, afina=.55):
        """Pincelada por los puntos P: cada tramo aparece en su segundo ts[i] y se seca adelgazando. ce: centro del giro, para saber qué lado es ancho."""
        P = np.asarray(P, float)
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; d = b - a; L = np.linalg.norm(d)
            if L < 1e-4: continue
            z = d/L; x = (np.asarray(plano, float) if plano is not None else (a + b)/2 - np.asarray(ce, float)); x = x - z*(x @ z); x = uni(x) if np.linalg.norm(x) > 1e-4 else uni(np.cross(Y, z)); R = np.stack([x, np.cross(z, x), z], 1); u = (i + .5)/(len(P) - 1); k0 = (afina + (1 - afina)*u)*w
            def f(t, W, pos, a=a, b=b, R=R, L=L, t0=ts[i], k0=k0):
                if not t0 <= t < t0 + dura: return None
                e = min(1, (t - t0)/.035 + .35)*(1 - ((t - t0)/dura)**1.6); return (a + b)/2, R, np.array([k0*e, k0*e*grueso, L*1.65])
            s.pone(s.toma(q), f)
    def estela(s, f, h, pt, t0, t1, K=8, w=.26, **k):
        """La pincelada que deja una parte del cuerpo."""
        ts = np.linspace(t0, t1, K + 1); P = []
        for t in ts: o, W, pos = E_.resolver(f(t)); P.append(pos[h] + W[h] @ np.asarray(pt, float))
        s.pinta(P, ts[:-1], w, **k); return P
    def golpe(s, t0, x, r=.45, gotas=7, sube=1.2, dir=(0, .2, 1), dura=.22):
        x = np.asarray(x, float); g = az_.uniform(0, 6)
        def f(t, W, pos):
            u = (t - t0)/dura
            if not 0 <= u < 1: return None
            k = r*(min(1, u/.22)*.25 + .85)*(1 - max(0, (u - .30)/.70)**1.5); return x, rz(g + u*.5), np.array([k, k, k*.8])
        s.pone(s.toma('FxEst'), f)
        for i in range(gotas):
            a = az_.uniform(0, TAU); v = uni(np.asarray(dir, float)*.8 + V(math.cos(a), math.sin(a)*.8 + .35, az_.uniform(-.3, .5)))*az_.uniform(1.6, 3.4)*sube; T_ = az_.uniform(.30, .46); b = az_.uniform(.030, .062)
            def g_(t, W, pos, v=v, T_=T_, b=b):
                u = t - t0
                if not 0 <= u < T_: return None
                vv = v + V(0, -7.5*u, 0); return x + v*u + V(0, -3.75*u*u, 0), marco3(vv), np.array([b, b, b*2.2])*(1 - (u/T_)**2)
            s.pone(s.toma('FxG'), g_)
    def onda(s, t0, x, r, dura=.42, alto=1.0):
        x = np.asarray(x, float)
        def f(t, W, pos):
            u = (t - t0)/dura
            if not 0 <= u < 1: return None
            k = r*(1 - (1 - u)**2.4)*.92 + r*.08; return x, ry(u*.4), np.array([k, r*alto*(1 - u)**1.2*1.3, k])
        s.pone(s.toma('FxAro'), f)
    def polvo(s, t0, x, r=.5, n=4, tam=.17, dura=.55):
        x = np.asarray(x, float)
        for i in range(n):
            a = TAU*(i + az_.uniform(-.2, .2))/n + .5; d = V(math.cos(a), 0, math.sin(a)); b = tam*az_.uniform(.8, 1.25); g = az_.uniform(0, 6)
            def f(t, W, pos, d=d, b=b, g=g):
                u = (t - t0)/dura
                if not 0 <= u < 1: return None
                return x + d*r*(1 - (1 - u)**2.6) + V(0, .06 + .22*u, 0), ry(g + u*2), b*(.45 + .75*min(1, u*4))*(1 - u**2.4)
            s.pone(s.toma('FxP'), f)
    def prende(s, H, t0, t1, e=.10, sa=.20):
        """Las rayas de esas partes se encienden doradas: es el aviso de con qué va a pegar."""
        for h in H:
            if f'FxLuz{h}' not in M_JUEGO.piezas: continue
            def f(t, W, pos, h=h):
                k = puls(t, t0, t1, e, sa)
                return None if k < .02 else (pos[h], W[h], .90 + .12*k + .012*math.sin(t*38) if k > .5 else .82 + .16*k)
            s.pone(f'FxLuz{h}', f)
    def aura(s, t0, t1, r=.62, h=1.1, n=8, x=(0, 0, 0)):
        for i in range(n):
            a = TAU*i/n + .3; fa = az_.uniform(0, 1); hh = h*az_.uniform(.7, 1.15); n_ = s.toma('FxLl')
            def f(t, W, pos, a=a, fa=fa, hh=hh):
                k = puls(t, t0 + fa*.12, t1, .25, .25)
                if k < .02: return None
                w = (t*1.9 + fa) % 1; return np.asarray(x, float) + V(math.sin(a + t*.9)*r, .02, math.cos(a + t*.9)*r), ry(a + t*.9), np.array([1.0*k*(.7 + .3*math.sin(math.pi*w)), hh*k*(.55 + .45*math.sin(math.pi*w)), 1.0*k])
            s.pone(n_, f)
def marco3(v): z = uni(np.asarray(v, float)); x = np.cross(Y, z); x = uni(x) if np.linalg.norm(x) > 1e-3 else X; return np.stack([x, np.cross(z, x), z], 1)
CLIPS, ORDEN_ = {}, []
def clip(nombre, T): 
    def d(g): CLIPS[nombre] = (T, g); ORDEN_.append(nombre); return g
    return d
# ================================================================== la vida
@clip('Idle_loop', 4.8)
def _():
    T = 4.8; a = con(IDL, cabeza=(1, 26, -2), torso=(4, 4, 1), cadera=(-.03, -.03, 0), mirada=(.35, 0)); b = con(IDL, cabeza=(4, -24, 3), torso=(6, -12, -1), cadera=(.03, -.035, 0), mirada=(-.35, .1), manoD=SD(.55, .84, .20, .8))
    return claves([(0, IDL), (.9, IDL), (1.4, a), (2.3, a), (2.9, b), (3.7, b), (4.3, IDL), (T, IDL)], suma=vive(T, 2, 9, 2, pes=(.5, 2.55, 4.0))), None
@clip('Guardia_loop', 1.3)
def _():
    T = 1.3
    def s(p, t):
        u = t/T; b = math.cos(TAU*2*u); p['cadera'][1] += .020*b - .006; k = max(0, seno(u)); p['pieI'][1] += .11*k**1.5; p['pieI'][5] += 16*k; p['cadera'][0] += .022*k; p['giro'][2] += 2.2*k; r = max(0, -seno(u)); p['pieD'][3] += 10*r
        p['manoI'][:3] += np.array([.012*seno(2*u), .020*b, .030*seno(2*u + .2)]); p['manoD'][:3] += np.array([-.010*seno(2*u), .020*b, .022*seno(2*u + .6)]); p['torso'][1] += 3*seno(u + .1); p['onda'] = np.array([13, u]); p['respira'] = p['respira'] + .2*b; guino(p, t, (.95,))
    return claves([(0, GA), (T, GA)], suma=s), None
def _paso(u, S, alto, apoyo=.60, abre=0.0, giro_=0.0):
    """Un pie al caminar: apoyado va hacia atrás con el suelo; en el aire, adelante."""
    u = u % 1
    if u < apoyo: v = u/apoyo; return (abre, 0, S*(1 - 2*v), 26*max(0, v - .72)/.28, giro_, -14*max(0, 1 - v/.14), 0, 0)
    v = (u - apoyo)/(1 - apoyo); return (abre, alto*math.sin(math.pi*v)**.9, S*(-1 + 2*(v*v*(3 - 2*v))), 26*(1 - min(1, v/.35)), giro_, 30*math.sin(math.pi*min(1, v*1.15))*(1 - v), 0, 0)
@clip('Caminar_loop', 1.05)
def _():
    T = 1.05
    def f(t):
        u = t/T; p = con(IDL); p['pieD'][:] = _paso(u, .235, .11, abre=-.02, giro_=8); p['pieI'][:] = _paso(u + .5, .235, .11, abre=.02, giro_=-8); c = math.cos(TAU*(u - .02)); s = seno(u); p['cadera'][:] = (.028*seno(u + .20), -.050 + .018*math.cos(2*TAU*(u - .30)), .0); p['giro'][:] = (4, -8*c, 3.2*seno(u + .20)); p['torso'][:] = (7, 17*c, -4*seno(u + .20)); p['cabeza'][:] = (2, 3*c, 2*s)
        p['manoD'][:] = SD(.58 + .02*c, .82 + .04*abs(c), .10 - .26*c, .75); p['manoI'][:] = SI(-.58 + .02*c, .82 + .04*abs(c), .10 + .26*c, .75); p['hombroD'][:] = (4*c, -6*c); p['hombroI'][:] = (-4*c, 6*c); p['onda'] = np.array([15, u]); p['respira'][:] = .3; guino(p, t, (.5,)); return p
    return f, None
V_CAMINA = 2*.235/(.60*1.05)
@clip('Correr_loop', .62)
def _():
    """A la carga corre en cuatro patas, como tigre: puños al suelo, patas que pasan por fuera de los brazos."""
    T = .62; ap = .32
    def pata(u, z0, z1, alto, y0):
        u = u % 1
        if u < ap: v = u/ap; return y0, z0 + (z1 - z0)*v, v, True
        v = (u - ap)/(1 - ap); return y0 + alto*math.sin(math.pi*v)**.85, z1 + (z0 - z1)*(v*v*(3 - 2*v)), v, False
    def f(t):
        u = t/T; p = cara(IDL, 'fiero'); lomo = seno(u - .06); p['raiz'][:] = (0, .055*max(0, seno(u*1 + .06)) + .03*max(0, seno(u + .56)), 0); p['cadera'][:] = (0, -.225 - .02*lomo, -.12); p['giro'][:] = (69 + 9*lomo, 0, 0); p['torso'][:] = (-6 - 15*lomo, 0, 0); p['cabeza'][:] = (4 - 5*lomo, 0, 0)
        for l, s, d in (('D', 1, 0), ('I', -1, .10)):
            y, z, v, ap_ = pata(u + d, .98, .50, .26, .135); p['mano' + l][:] = mano((s*.25, y, z), (-s*.9, .2, .3), (0, -1 if ap_ else -.75, .15 if ap_ else -.7), .95, 'R', (.8, -.2, -.9)); y, z, v, ap_ = pata(u + .50 + d*.8, .36, -.12, .20, 0); p['pie' + l][:] = (s*.17, y, z, 34*max(0, v - .5)*2 if ap_ else 30*(1 - v), s*12, 0 if ap_ else 44*math.sin(math.pi*v), 0, 0)
        p['cola'][:] = (30, 0, -10, 0); p['onda'] = np.array([10, u]); p['boca'][:] = 8 + 6*lomo; p['orejaD'][:] = (-26, 12, 0); p['orejaI'][:] = (-26, 12, 0); return p
    return f, None
V_CORRE = .48/(.32*.62)
RUGE_ = cara(con(cadera=(0, -.10, .02), giro=(-6, 0, 0), torso=(-6, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.13, 0, -.04, 0, 24), pieI=pie(-.13, 0, .08, 0, -24), manoD=ABD(.80, 1.05, .22), manoI=ABI(-.80, 1.05, .22), cola=(40, 0, 20, 0)), 'ruge')
@clip('Te_vio', 2.0)
def _():
    T = 2.0; a = cara(con(IDL, cadera=(0, 0, 0), torso=(0, 0, 0), cabeza=(-4, 0, 0)), 'susto'); b = cara(con(IDL, cadera=(0, -.17, -.05), giro=(20, 0, 0), torso=(22, 0, 0), cabeza=(16, 0, 0), manoD=mano((.16, 1.02, .42), (-.4, .6, .3), (-.9, -.2, .3), 1, 'T'), manoI=mano((-.16, .98, .44), (.4, .6, .3), (.9, -.2, .3), 1, 'T'), pieD=pie(.10, 0, -.06, 0, 22), pieI=pie(-.10, 0, .08, 0, -22)), 'aprieta')
    def s(p, t): q = tiembla(t, .78, 1.45, 1.3); p['cabeza'][:3] += q; p['torso'][:3] += q*.4; p['onda'] = np.array([12, 2*t/T])
    return claves([(0, IDL), (.16, a), (.34, a), (.60, b), (.80, RUGE_), (1.36, con(RUGE_, cadera=(0, -.13, .04))), (1.72, GA), (T, GA)], suma=s), None
@clip('Impacto', .46)
def _(): return claves([(0, GA), (.09, cara(mas(con(GA), torso=(-15, 14, -7), cabeza=(-15, 20, 9), cadera=(0, -.02, -.04), manoD=np.r_[.06, -.10, -.08, np.zeros(14)], manoI=np.r_[-.07, -.12, -.10, np.zeros(14)]), 'duele')), (.26, cara(mas(con(GA), torso=(4, 3, 0), cabeza=(4, 4, 0)), 'aprieta')), (.46, GA)]), None
@clip('Impacto_fuerte', .95)
def _():
    a = cara(mas(con(GA), torso=(-24, 22, -12), giro=(-14, 8, 0), cabeza=(-22, 26, 12), cadera=(0, -.03, -.10)), 'duele'); a = con(a, manoD=ABD(.80, 1.28, .10, .6), manoI=ABI(-.78, 1.06, .28, .6), pieI=pie(-.05, .16, .20, 0, -10, -26)); b = cara(con(GA, cadera=(0, -.17, -.12), giro=(16, 22, 0), torso=(20, -6, 0), cabeza=(14, 0, 0), pieI=pie(-.06, 0, .10, 0, -10), pieD=pie(.10, 0, -.32, 20, 34), manoD=GMD(.42, .92, .26), manoI=GMI(-.36, .94, .36)), 'aprieta')
    return claves([(0, GA), (.13, a), (.26, a), (.50, b), (.62, b), (.95, GA)]), None
@clip('Aturdido_loop', 2.0)
def _():
    T = 2.0; b = cara(con(IDL, cadera=(0, -.12, 0), giro=(8, 0, 0), torso=(16, 0, 0), manoD=SD(.52, .74, .26, .25), manoI=SI(-.52, .74, .26, .25), pieD=pie(.10, 0, -.05, 0, 24), pieI=pie(-.10, 0, .05, 0, -24), parpadoD=.55, parpadoI=.30, cenoD=-12, cenoI=-12, cejaD=.12, cejaI=.05, boca=17), 'calma', parpadoD=.55, parpadoI=.30, cenoD=-12, cenoI=-12, boca=17, orejaD=(-10, 30, 0), orejaI=(-10, 30, 0)); ti = Tinta()
    def s(p, t): u = t/T; a, c = seno(u), math.cos(TAU*u); p['cabeza'][:3] += (10*c + 6, 9*a, 14*a); p['torso'][:3] += (4*c, 0, 7*a); p['cadera'][0] += .05*a; p['giro'][2] += 3*a; p['mirada'][:] = (.5*c, .4*a); p['onda'] = np.array([10, u])
    for i in range(3):
        def f(t, W, pos, i=i): a = TAU*(t/T*2 + i/3); return pos['Cabeza'] + V(math.cos(a)*.44, .60 + .05*math.sin(a*2), .02 + math.sin(a)*.44), ry(-a) @ rz(t*4), .115
        ti.pone(ti.toma('FxEst'), f)
    return claves([(0, b), (T, b)], suma=s), ti
@clip('Victoria', 3.2)
def _():
    T = 3.2; a = cara(con(IDL, cadera=(0, -.13, 0), torso=(16, 0, 0), manoD=mano((.44, .72, .20), (0, .3, 1), (.2, -1, .1), 1), manoI=SI(c=1)), 'aprieta'); b = cara(con(IDL, cadera=(0, 0, .02), giro=(-6, -10, 0), torso=(-10, -8, 6), cabeza=(-24, 0, 0), manoD=mano((.36, 1.92, .14), (-1, 0, .1), (0, 1, .1), 1, 'R', (.9, 0, .3)), manoI=mano((-.50, .86, .10), (0, .3, 1), (.5, -.5, .4), 1), pieD=pie(.08, 0, .06, 0, 18), pieI=pie(-.08, 0, -.05, 0, -18), cola=(46, 0, 26, 0)), 'ruge')
    c = cara(con(IDL, torso=(-4, 0, 0), cabeza=(4, 0, 0), manoD=mano((.13, 1.10, .34), (-.2, 1, .1), (-1, .2, 0), 1), manoI=SI(c=.9)), 'fiero'); d = con(c, torso=(4, 6, 0), manoD=mano((.10, 1.10, .24), (-.2, 1, .1), (-1, .2, 0), 1)); e = cara(con(IDL, torso=(2, -8, 0), cabeza=(-2, 6, 5), manoD=mano((.31, 1.63, .52), (-.2, .5, .8), (-.88, .35, -.25), .45, 'R', (1, -.5, 0))), 'feliz', boca=12)
    def s(p, t): q = tiembla(t, .55, 1.30, 1.2); p['cabeza'][:3] += q; p['onda'] = np.array([11, 3*t/T])
    return claves([(0, GA), (.32, a), (.56, b), (1.28, b), (1.62, c), (1.74, d), (1.90, c), (2.02, d), (2.34, e), (2.82, e), (T, IDL)], suma=s), None
@clip('Muerte', 5.2)
def _():
    """Cae de rodillas, moja la mano en la cola y se pinta en la frente la raya que le faltaba —la tuya, porque le ganaste—, saluda y se duerme de lado."""
    a = cara(con(GA, giro=(-14, 14, 0), torso=(-26, 12, -10), cabeza=(-24, 20, 10), cadera=(0, -.03, -.08), manoD=ABD(.80, 1.30, .05, .4), manoI=ABI(-.80, 1.20, .18, .4), pieI=pie(-.05, .14, .16, 0, -10, -24)), 'duele'); b = cara(con(GA, giro=(10, 0, 0), torso=(16, 0, 4), cabeza=(16, 0, -6), cadera=(0, -.12, -.05), manoD=SD(.52, .76, .24, .3), manoI=SI(-.52, .76, .24, .3), pieD=pie(.06, 0, -.10, 0, 20), pieI=pie(-.06, 0, .04, 0, -16)), 'duele')
    RO_ = dict(cadera=(0, -.395, -.02), pieD=pie(.05, .03, -.36, 0, 12, 82), pieI=pie(-.05, .03, -.36, 0, -12, 82)); k = cara(con(IDL, giro=(4, 0, 0), torso=(16, 0, 0), cabeza=(14, 0, 0), manoD=SD(.46, .72, .30, .3), manoI=SI(-.46, .72, .30, .3), **RO_), 'duele', boca=12); k2 = cara(con(k, torso=(10, -8, -5), cabeza=(20, -24, -4), cola=(60, 52, 58, 0), manoI=espejo(mano((.46, .62, .30), (-.1, .25, 1), (.1, -1, .3), .55, 'R', (.9, -.3, -.4)))), 'calma', boca=4, mirada=(-.3, .3)); k3 = cara(con(k, torso=(4, 0, 0), cabeza=(-2, 4, -5), cola=(60, 52, 58, 0), manoI=espejo(mano((.31, 1.27, .50), (-.2, .5, .8), (-.88, .35, -.25), .45, 'R', (1, -.5, 0)))), 'feliz', boca=10)
    wai = lambda y, z: dict(manoD=mano((.055, y, z), (0, .2, -1), (0, 1, .12), .05, 'T', (1, -.6, 0)), manoI=mano((-.055, y, z), (0, .2, -1), (0, 1, .12), .05, 'T', (1, -.6, 0))); w = cara(con(k, torso=(6, 0, 0), cabeza=(6, 0, 0), cola=(20, 0, 0, 0), **wai(1.16, .42)), 'feliz', boca=8); w2 = cara(con(k, torso=(34, 0, 0), cabeza=(40, 0, 0), cola=(20, 0, 0, 0), **wai(1.20, .42)), 'feliz', boca=4)
    x = cara(con(k, raiz=(0, .06, -.10), raiz_g=(-34, 0, 0), torso=(-6, 0, 6), cabeza=(-6, 0, 6), manoD=ABD(.80, 1.36, .20, .2), manoI=ABI(-.80, 1.30, .24, .2), pieD=pie(.06, .10, .02, 0, 12, 20, 0, 1), pieI=pie(-.06, .10, .02, 0, -12, 20, 0, 1)), 'feliz', boca=14)
    z = cara(con(IDL, raiz=(0, -.535, -.16), raiz_g=(-87, 0, 0), giro=(0, 0, 0), cadera=(0, 0, 0), torso=(-3, 0, 0), cabeza=(6, 10, 9), manoD=mano((.84, 1.34, -.10), (-.2, 1, .2), (.8, .35, .1), .2, 'T', (.2, -1, -.2)), manoI=mano((-.80, 1.52, -.10), (.2, 1, .2), (-.6, .7, .1), .2, 'T', (-.2, -1, -.2)), pieD=pie(.16, .02, .06, 0, 26, 24, 0, 1), pieI=pie(-.13, .12, .12, 0, -22, 30, 0, 1), cola=(-30, 34, 20, 0)), 'feliz', boca=9, cejaD=0, cejaI=0); ti = Tinta()
    def s(p, t): p['onda'] = np.array([6*(1 - tramo(t, 4.2, 4.8)), t*.5]); p['respira'] = p['respira'] + .4*seno(t*.45)*tramo(t, 4.3, 4.7)
    f = claves([(0, GA), (.13, a), (.34, a), (.66, b), (.92, b), (1.20, k), (1.52, k), (1.80, k2), (1.94, k2), (2.24, k3), (2.62, k3), (2.95, w), (3.12, w), (3.40, w2), (3.60, w2), (3.88, x), (4.12, z), (4.22, con(z, raiz=(0, -.505, -.16))), (4.32, z), (5.2, z)], suma=s, atraso=dict(cola=.0))
    ti.pone('FxFrente', lambda t, W, pos: None if t < 2.24 else (pos['Cabeza'] + W['Cabeza'] @ (M_JUEGO.piezas['FxFrente']['pivote'] - M_JUEGO.piezas['Cabeza']['pivote']), W['Cabeza'], 1.0*min(1, (t - 2.24)/.10 + .3))); ti.golpe(2.26, (0, 1.30, .62), .26, gotas=6, sube=.55); ti.polvo(1.16, (0, 0, .1), .42, 4, .13); ti.polvo(4.10, (0, 0, -.55), .70, 5, .17); return f, ti
# ------------------------------------------------------------------ gracias
@clip('Sombra', 2.8)
def _():
    T = 2.8; jab = con(GA, giro=(4, 40, 0), torso=(10, 0, 0), manoI=mano((-.02, 1.28, 1.10), (1, .1, 0), (.05, 0, 1), 1, 'R', (.8, -.5, 0))); cr = con(GA, giro=(6, -22, 0), torso=(12, -10, 0), cadera=(0, -.07, .05), manoD=mano((.02, 1.28, 1.10), (-1, .1, 0), (-.05, 0, 1), 1, 'R', (.8, -.5, 0)), pieD=pie(.07, 0, -.16, 34, 6)); kn = cara(con(GA, cadera=(0, .02, .04), giro=(-12, -14, 0), torso=(12, 12, 0), pieD=pie(-.05, .44, .22, 0, -4, 46, 0, 0), manoD=SD(.60, .84, -.10, 1)), 'aprieta')
    return claves([(0, IDL), (.34, GA), (.50, jab), (.64, GA), (.78, cr), (.98, GA), (1.10, mas(con(GA), cadera=(0, -.06, -.04))), (1.34, kn), (1.50, kn), (1.80, GA), (2.10, GA), (T, IDL)], suma=vive(T, 2, 9, 2)), None
@clip('Cosquillas', 3.0)
def _():
    """La cola le hace cosquillas en la raya chueca: el terrible tigre se ríe, y mira si alguien lo vio."""
    T = 3.0; a = con(IDL, cola=(60, 52, 58, 0)); b = cara(con(a, torso=(12, 6, 16), cadera=(-.05, -.06, 0), cabeza=(-6, 6, 12), manoD=mano((.24, .98, .32), (-.4, .6, .2), (-.9, -.1, .3), .4), manoI=mano((-.20, 1.02, .34), (.4, .6, .2), (.9, -.1, .3), .4), pieD=pie(.05, .08, -.04, 0, 20, 20)), 'feliz', boca=26); c = cara(con(b, torso=(20, -4, -8), cadera=(.04, -.10, 0), cabeza=(8, -4, -10), pieD=pie(.05, 0, -.04, 0, 20)), 'feliz', boca=22); d = cara(con(IDL, cabeza=(0, 34, 0), torso=(0, 6, 0), mirada=(.5, 0)), 'susto', ojo=1.03, boca=0); e = con(d, cabeza=(0, -32, 0), torso=(0, -8, 0), mirada=(-.5, 0))
    def s(p, t): k = puls(t, .55, 1.75, .1, .2); p['torso'][0] += 3.5*math.sin(t*34)*k; p['cabeza'][0] += 3*math.sin(t*34 + 1)*k; p['onda'] = np.array([7, 3*t/T])
    return claves([(0, IDL), (.45, a), (.62, b), (1.00, c), (1.35, b), (1.72, c), (2.02, d), (2.30, d), (2.50, e), (2.74, e), (T, IDL)], suma=s), None
@clip('Saludo', 3.6)
def _():
    """El saludo del ring: palmas juntas, reverencia y los brazos que se abren como alas."""
    T = 3.6; wai = lambda y, z: dict(manoD=mano((.055, y, z), (0, .2, -1), (0, 1, .12), .05, 'T', (1, -.6, 0)), manoI=mano((-.055, y, z), (0, .2, -1), (0, 1, .12), .05, 'T', (1, -.6, 0))); a = con(IDL, **wai(1.10, .40)); b = con(IDL, torso=(28, 0, 0), cabeza=(34, 0, 0), parpadoD=1, parpadoI=1, **wai(1.24, .42)); c = con(IDL, cadera=(0, -.16, 0), torso=(4, 0, 0), manoD=ABD(.88, 1.34, .06, .05), manoI=ABI(-.88, 1.34, .06, .05), pieI=pie(-.02, .30, .22, 0, -8, 30)); d = con(c, manoD=ABD(.88, 1.10, .12, .05), manoI=ABI(-.88, 1.10, .12, .05), pieI=pie(-.02, .24, .24, 0, -8, 20))
    return claves([(0, IDL), (.45, a), (.70, a), (1.10, b), (1.50, b), (1.85, a), (2.35, c), (2.62, d), (2.90, c), (T, IDL)], suma=vive(T, 2, 9, 2)), None
@clip('Falta_una', 3.2)
def _():
    """Se cuenta las rayas del brazo y se toca la frente: falta una."""
    T = 3.2; br = dict(manoI=mano((-.42, 1.18, .44), (.2, 1, .1), (.8, .1, .5), .9)); a = con(IDL, cabeza=(14, -26, 0), torso=(8, -10, 0), manoD=mano((-.06, 1.24, .50), (-.2, .8, .3), (-.9, -.1, -.2), .45), mirada=(-.4, .5), **br); b = con(a, manoD=mano((-.16, 1.18, .46), (-.2, .8, .3), (-.9, -.1, -.2), .45)); c = cara(con(IDL, cabeza=(-6, 4, 6), manoD=mano((.31, 1.63, .52), (-.2, .5, .8), (-.88, .35, -.25), .45, 'R', (1, -.5, 0)), manoI=SI(c=.8)), 'calma', cejaD=.12, cejaI=.12, cenoD=-6, cenoI=-6, mirada=(0, -.6)); d = cara(con(IDL, manoD=SD(c=1), manoI=SI(c=1), cabeza=(6, 0, 0), torso=(10, 0, 0)), 'fiero')
    def s(p, t): vive(T, 2, 8, 2, pes=(1.7,))(p, t); k = puls(t, .55, 1.55, .1, .1); p['manoD'][1] += .035*abs(math.sin(t*8))*k; p['cabeza'][0] += 3*abs(math.sin(t*8))*k
    return claves([(0, IDL), (.50, a), (1.0, b), (1.50, a), (1.95, c), (2.45, c), (2.75, d), (2.95, d), (T, IDL)], suma=s), None
# ================================================================== los golpes
@clip('Punos', 1.98)
def _():
    jab = cara(con(GA, giro=(4, 44, 0), torso=(12, 2, 0), cadera=(0, -.07, .05), manoI=mano((.0, 1.26, 1.15), (1, .1, 0), (.05, 0, 1), 1, 'R', (.8, -.5, 0))), 'aprieta'); cr = cara(con(GA, giro=(6, -26, 0), torso=(14, -12, 0), cadera=(0, -.08, .08), manoD=mano((.0, 1.26, 1.15), (-1, .1, 0), (-.05, 0, 1), 1, 'R', (.8, -.5, 0)), pieD=pie(.07, 0, -.14, 36, 0)), 'aprieta'); ca = con(GA, giro=(6, -44, 0), torso=(12, -18, 0), manoI=mano((-.56, 1.20, .02), (.2, .6, .6), (.5, .1, .8), 1, 'R', (1, .3, -.5))); co = cara(con(GA, giro=(8, 52, 0), torso=(14, 16, 0), cadera=(0, -.08, .10), manoI=mano((.16, 1.30, .46), (0, 1, 0), (1, 0, -.35), 1, 'R', (-.6, .35, 1.2)), pieI=pie(-.02, 0, .28, 0, 6)), 'ruge', boca=20)
    ar = cara(mas(con(GA), giro=(0, -20, 0), torso=(-3, -6, 0), cadera=(0, -.03, -.06), manoI=np.r_[.02, -.06, -.16, np.zeros(14)]), 'aprieta')
    f = claves([(0, GA), (.30, ar), (.46, ar), (.63, jab), (.70, jab), (.83, mas(con(GA), giro=(0, 8, 0))), (.97, cr), (1.05, cr), (1.23, ca), (1.39, co), (1.51, co), (1.98, GA)]); ti = Tinta(); ti.estela(f, 'PuntasI', (0, 0, 0), .54, .64, 5, .15, dura=.15); ti.golpe(.64, (0, 1.24, 1.12), .24, gotas=2); ti.estela(f, 'PuntasD', (0, 0, 0), .88, .98, 5, .17, dura=.15); ti.golpe(.98, (.02, 1.24, 1.12), .28, gotas=3); ti.estela(f, 'AntebrazoI', (0, 0, 0), 1.26, 1.41, 6, .22, dura=.18); ti.golpe(1.40, (.02, 1.30, .98), .36, gotas=5); return f, ti
@clip('Rodilla_voladora', 2.3)
def _():
    a = cara(con(GA, cadera=(0, -.24, -.06), giro=(24, 20, 0), torso=(22, -4, 0), cabeza=(10, 0, 0), manoD=SD(.62, .84, -.24, 1), manoI=SI(-.60, .86, -.16, 1), pieD=pie(.06, 0, -.24, 24, 26), pieI=pie(-.02, 0, .16, 0, -6)), 'aprieta'); a2 = con(a, cadera=(0, -.29, -.09)); v = cara(con(P_['rodilla'], raiz=(0, .30, 0), pieD=pie(0, .30, .02, 0, -4, 50, 0, 1), manoD=mano((.40, 1.45, .55), (-.3, .5, .2), (-.2, .4, .9), .3, 'R'), manoI=mano((-.34, 1.50, .58), (.3, .5, .2), (.2, .4, .9), .3, 'R')), 'ruge'); h = cara(con(P_['rodilla'], raiz=(0, .42, .06), cola=(30, 0, 10, 0)), 'ruge'); h2 = con(h, raiz=(0, .30, .08)); la = cara(con(GA, cadera=(0, -.25, 0), giro=(20, 0, 0), torso=(16, 0, 0), manoD=SD(.60, .80, .20, 1), manoI=GMI(-.38, .90, .44), pieD=pie(.06, 0, .22, 0, 16), pieI=pie(-.04, 0, -.18, 22, -14)), 'aprieta')
    f = claves([(0, GA), (.38, a), (.80, a2), (.90, v), (1.12, h), (1.24, h), (1.42, h2), (1.58, la), (1.76, la), (2.3, GA)]); ti = Tinta(); ti.prende(['MusloD', 'CanillaD'], .20, 1.55); ti.polvo(.86, (0, 0, -.1), .45, 4, .15); ti.estela(f, 'CanillaD', (0, 0, .04), .88, 1.14, 9, .34, dura=.30); ti.estela(f, 'CanillaD', (.10, -.10, -.02), .90, 1.14, 6, .13, dura=.34, q='FxS'); ti.golpe(1.13, (.06, 1.24, .80), .62, gotas=12)
    for x, y, w, q in ((.10, 1.12, .30, 'FxT'), (-.16, .78, .16, 'FxS')): zz = np.linspace(-1.9, .55, 6); ti.pinta([V(x*(1 + .3*(q_ - .55)), y - .16*(.55 - q_)**1.3, q_) for q_ in zz], .93 + .16*(zz[:-1] + 1.9)/2.45, w, dura=.26, plano=(0, 1, 0), q=q)            # lo que deja al volar
    ti.onda(1.58, (0, .02, .1), .80, alto=.7); ti.polvo(1.58, (0, 0, .1), .50, 4, .15); return f, ti
@clip('Gancho_remolino', 2.4)
def _():
    a = cara(con(GA, cadera=(0, -.27, 0), giro=(18, 52, -6), torso=(20, 26, -10), cabeza=(-6, 0, 0), manoD=mano((.62, .42, -.18), (0, .3, 1), (.2, -1, .2), 1, 'R', (.6, -.2, -.9)), pieD=pie(.10, 0, -.16, 12, 44), pieI=pie(-.06, 0, .18, 0, 4)), 'aprieta'); a2 = con(a, cadera=(0, -.31, 0), torso=(24, 34, -12)); u = cara(con(P_['gancho'], raiz=(0, .16, 0), cola=(10, 0, 30, 0)), 'ruge'); t_ = cara(con(P_['gancho'], raiz=(0, .72, 0), cola=(-10, 0, 40, 0)), 'ruge'); la = cara(con(GA, cadera=(0, -.24, 0), giro=(16, 0, 0), torso=(12, 0, 0), manoD=GMD(.44, .96, .32), manoI=SI(-.60, .84, .06, 1)), 'aprieta')
    g = claves([(0, GA), (.42, a), (.96, a2), (1.13, u), (1.42, t_), (1.62, con(t_, raiz=(0, .52, 0))), (1.82, la), (1.98, la), (2.4, GA)])
    def f(t): p = g(t); p['raiz_g'][1] += -360*tramo(t, 1.06, 1.80)*(1 if t < 1.80 else 0); return p
    ti = Tinta(); ti.prende(['BrazoD', 'AntebrazoD', 'Torso'], .20, 1.70); ti.onda(1.12, (0, .02, 0), 1.35, dura=.5, alto=.8); ti.polvo(1.10, (0, 0, 0), .60, 5, .16)
    for fa, r0, w, q in ((0, .92, .34, 'FxT'), (math.pi, .92, .26, 'FxT')): K = 9; uu = np.linspace(0, 1, K + 1); P = [V(math.cos(fa - x*TAU*1.15)*r0*(1 - .42*x), .12 + 2.25*x, math.sin(fa - x*TAU*1.15)*r0*(1 - .42*x)) for x in uu]; ti.pinta(P, 1.08 + .32*uu[:-1], w, dura=.42, q=q)
    K = 9; uu = np.linspace(0, 1, K + 1); ti.pinta([V(math.cos(1.6 - x*TAU*1.3)*1.10*(1 - .45*x), .06 + 2.0*x, math.sin(1.6 - x*TAU*1.3)*1.10*(1 - .45*x)) for x in uu], 1.10 + .32*uu[:-1], .16, dura=.46, q='FxS'); ti.golpe(1.16, (.12, 1.66, .50), .58, gotas=12, dir=(0, 1, .2)); return f, ti
@clip('Raya_alta', 2.0)
def _():
    a = cara(con(GA, cadera=(0, -.13, -.05), giro=(8, 48, 0), torso=(8, 14, 0), cabeza=(2, 0, 0), manoD=mano((.52, .92, -.02), (0, .4, 1), (.1, .2, 1), .45, 'R', (.8, .1, -.9)), manoI=mano((.26, .98, .22), (.2, .9, .3), (.7, -.1, .2), .4, 'R', (-.4, -.6, .6)), pieD=pie(.08, 0, -.22, 6, 34), pieI=pie(-.05, 0, .20, 0, -2)), 'aprieta'); a2 = con(a, cadera=(0, -.17, -.08), giro=(8, 56, 0)); d = cara(con(P_['alta'], cola=(20, 0, 10, 0)), 'ruge'); d2 = con(d, cadera=d['cadera'] + V(0, -.01, -.02))
    f = claves([(0, GA), (.38, a), (.88, a2), (1.0, d), (1.12, d), (1.42, d2), (2.0, GA)]); ti = Tinta(); ti.prende(['BrazoD', 'AntebrazoD', 'BrazoI', 'AntebrazoI'], .22, 1.10); n0 = ti.toma('FxEst')
    ti.pone(n0, lambda t, W, pos: None if not .30 < t < .98 else (pos['DedosD'] + V(0, .02, .12), rz(t*5), .10 + .22*tramo(t, .30, .95) + .02*math.sin(t*40)))            # la bola de tinta que junta en la cadera
    z = lambda t: .95 + (4.75 - .95)*min(1, max(0, (t - 1.0)/.26))
    ti.pone('FxLuna', lambda t, W, pos: None if not 1.0 <= t < 1.36 else (V(0, 1.02, z(t)), rz(-.16) @ ry(0), np.array([.62, .62, .70])*(.55 + .45*min(1, (t - 1.0)/.10))*(1 - tramo(t, 1.27, 1.36)))); K = 7; zz = np.linspace(.9, 4.6, K + 1); [ti.pinta([V(x, y, q) for q in zz], 1.0 + .26*(zz[:-1] - .9)/3.85, .12, dura=.26, plano=(0, 1, 0)) for x, y in ((.38, .80), (-.38, 1.22))]; ti.golpe(1.0, (.05, 1.12, .95), .42, gotas=6); ti.golpe(1.27, (0, 1.05, 4.7), .50, gotas=5); return f, ti
@clip('Raya_rasante', 2.1)
def _():
    a = cara(con(GA, cadera=(0, .0, -.03), giro=(-10, 26, 6), torso=(-12, 14, 8), cabeza=(-4, 0, 0), manoD=mano((.44, 1.86, -.10), (-.8, .3, .4), (.1, .9, -.4), .1, 'R', (.9, .2, .2)), manoI=GMI(-.40, 1.10, .46), pieD=pie(.07, 0, -.18, 26, 30), pieI=pie(-.03, .10, .22, 0, -4, -10)), 'ruge'); d = cara(con(P_['rasante'], cola=(40, 0, 20, 0)), 'aprieta')
    f = claves([(0, GA), (.45, a), (.95, mas(con(a), torso=(-4, 3, 2))), (1.10, d), (1.22, d), (1.55, d), (2.1, GA)]); ti = Tinta(); ti.prende(['BrazoD', 'AntebrazoD', 'MusloI', 'CanillaI'], .22, 1.25); ti.estela(f, 'PuntasD', (0, 0, .02), .97, 1.13, 7, .30, dura=.26); ti.golpe(1.10, (0, .22, 1.05), .40, gotas=6, dir=(0, .6, 1)); ti.polvo(1.10, (0, 0, .9), .35, 3, .13)
    for i in range(4):
        z = 1.35 + 1.0*i; t0 = 1.10 + .055*i
        ti.pone(f'FxAleta{i}', lambda t, W, pos, z=z, t0=t0, i=i: None if not t0 <= t < t0 + .42 else (V(.05*(-1)**i, -.02, z + .55*(t - t0)/.42), ry(.10*(-1)**i), np.array([.80, .95, .80])*(.72 + .09*i)*min(1, (t - t0)/.07 + .25)*(1 - tramo(t, t0 + .22, t0 + .42))))
    K = 8; zz = np.linspace(1.0, 4.7, K + 1); [ti.pinta([V(x, .05, q) for q in zz], 1.10 + .24*(zz[:-1] - 1)/3.7, .17, dura=.36, plano=(1, 0, 0), q=q) for x, q in ((.52, 'FxT'), (-.52, 'FxS'))]; return f, ti
@clip('Zarpazo_gigante', 2.4)
def _():
    a = cara(con(GA, cadera=(0, .01, -.04), giro=(-10, 0, 0), torso=(-16, 0, 0), cabeza=(-8, 0, 0), manoD=mano((.86, 1.66, -.12), (.1, .3, 1), (.55, .8, .1), .05, 'R', (.6, -.6, -.7)), manoI=espejo(mano((.86, 1.66, -.12), (.1, .3, 1), (.55, .8, .1), .05, 'R', (.6, -.6, -.7))), pieD=pie(.12, 0, -.12, 0, 26), pieI=pie(-.10, 0, .14, 0, -16), cola=(46, 0, 30, 0)), 'ruge'); d = cara(con(P_['zarpazo'], cadera=(0, -.17, .08), giro=(22, 0, 0), torso=(26, 0, 0), manoD=mano((-.30, .78, .66), (.2, .6, .5), (-.6, -.55, .5), .15, 'R', (.8, -.2, .6)), manoI=mano((.30, .92, .74), (-.2, .6, .5), (.6, -.55, .5), .15, 'R', (.8, -.2, .6)), pieD=pie(.12, 0, -.24, 26, 20), pieI=pie(-.10, 0, .26, 0, -10)), 'ruge')
    def s(p, t): q = tiembla(t, .55, 1.14, .9); p['cabeza'][:3] += q; p['torso'][:3] += q*.3
    f = claves([(0, GA), (.50, a), (1.12, mas(con(a), torso=(-4, 0, 0))), (1.26, d), (1.40, d), (1.72, mas(con(d), torso=(-4, 0, 0))), (2.4, GA)], suma=s); ti = Tinta(); ti.prende(['BrazoD', 'AntebrazoD', 'BrazoI', 'AntebrazoI', 'Torso'], .25, 1.50)
    for j in range(6):
        A = j < 3; i = j % 3; t0 = (1.17 if A else 1.24) + .014*i; s_ = 1 if A else -1; y0 = .50 + .50*i; r = 2.0 + .07*i
        def g(t, W, pos, t0=t0, s_=s_, y0=y0, r=r):
            u = (t - t0)/.40
            if not 0 <= u < 1: return None
            k = min(1, u/.18); g_ = (1 - k)*1.5*s_ - u*.18*s_; fl = np.diag([s_*1.0, 1, 1]) if False else np.eye(3); return V(0, y0 + .05*s_, 0), ry(g_) @ rz(.34*s_) @ (np.eye(3) if s_ > 0 else ry(0)), np.array([r, 1.55*(1 - max(0, (u - .22)/.78)**1.2), r])*np.array([.35 + .65*k, 1, .35 + .65*k])
        ti.pone(f'FxZ{j}', g)
    ti.golpe(1.26, (0, 1.05, 1.95), .66, gotas=14, dir=(0, .3, 1)); ti.polvo(1.26, (0, 0, .5), .6, 5, .16); return f, ti
@clip('Tres_canillas', 2.9)
def _():
    PATA = P_['patada']; lo = lambda g: cara(con(GA, **g), 'aprieta'); car = lo(dict(cadera=(0, -.10, -.04), giro=(8, 46, 0), torso=(12, -8, 0), manoD=GMD(.44, 1.10, .22))); k1 = lo(dict(cadera=(-.03, -.06, .06), giro=(2, -46, 10), torso=(8, 22, -4), pieD=pie(-.10, .24, .86, 0, -62, 34, 0, 0), pieI=pie(.05, 0, .08, 18, 46), manoD=SD(.62, .84, -.18, 1))); re = lo(dict(cadera=(0, -.04, 0), giro=(4, -14, 4), torso=(8, 6, 0), pieD=pie(-.02, .42, .06, 0, -8, 46, 0, 0), pieI=pie(.05, 0, .06, 10, 40))); k2 = lo(dict(cadera=(-.03, -.02, .06), giro=(4, -66, 20), torso=(4, 30, 0), pieD=pie(-.08, .66, .74, 0, -76, 50, 0, 0), pieI=pie(.06, 0, .05, 28, 74), manoD=SD(.62, .84, -.18, 1))); k3 = cara(con(PATA, cola=(24, 0, 10, 0)), 'ruge')
    f = claves([(0, GA), (.42, car), (.86, mas(con(car), cadera=(0, -.03, -.02), giro=(0, 8, 0))), (1.0, k1), (1.06, k1), (1.21, re), (1.36, k2), (1.42, k2), (1.60, mas(con(re), cadera=(0, -.05, 0))), (1.84, k3), (1.96, k3), (2.30, mas(con(GA), cadera=(0, -.06, 0))), (2.9, GA)]); ti = Tinta(); ti.prende(['MusloD', 'CanillaD'], .22, 2.05)
    for t, K, w, r in ((1.0, 5, .24, .34), (1.36, 5, .28, .40), (1.84, 8, .38, .60)): P = ti.estela(f, 'PieD', (0, .04, 0), t - .13, t + .015, K, w, dura=.24); ti.golpe(t, P[-1] + V(0, .02, .10), r, gotas=4 if K < 8 else 8)
    ti.polvo(1.84, (0, 0, 0), .4, 4, .12); return f, ti
@clip('Se_acuerda', 3.4)
def _():
    """Se acuerda de cada pelea que ganó: se ríe, se le encienden las rayas una por una y ruge."""
    a = cara(con(IDL, cabeza=(4, 0, 10), torso=(2, 0, 0), manoD=mano((.30, 1.12, .42), (-.3, .8, .2), (-.8, .1, .4), .5), manoI=SI(c=.8)), 'calma', cejaD=.14, cenoD=-8); b = cara(con(IDL, cadera=(0, -.05, 0), torso=(-14, 0, 0), cabeza=(-20, 0, 0), manoD=mano((.30, .96, .34), (-.4, .6, .2), (-.9, -.1, .3), .5), manoI=mano((-.30, .98, .34), (.4, .6, .2), (.9, -.1, .3), .5), pieD=pie(.10, 0, -.04, 0, 22), pieI=pie(-.10, 0, .06, 0, -22)), 'feliz', boca=30); c = cara(con(IDL, cadera=(0, -.20, 0), giro=(14, 0, 0), torso=(26, 0, 0), cabeza=(12, 0, 0), manoD=mano((.34, .86, .36), (-.4, .6, .2), (-.6, -.5, .3), 1), manoI=mano((-.34, .86, .36), (.4, .6, .2), (.6, -.5, .3), 1), pieD=pie(.12, 0, -.05, 0, 24), pieI=pie(-.12, 0, .07, 0, -24)), 'aprieta'); r = con(RUGE_, cadera=(0, -.04, .02), manoD=ABD(.86, 1.22, .10), manoI=ABI(-.86, 1.22, .10))
    def s(p, t): k = puls(t, .75, 1.85, .1, .2); p['torso'][0] += 3.2*math.sin(t*30)*k; p['cabeza'][0] += 3.4*math.sin(t*30 + 1)*k; q = tiembla(t, 2.45, 3.0, 1.4); p['cabeza'][:3] += q; p['torso'][:3] += q*.4; p['onda'] = np.array([12, t*.9])
    f = claves([(0, GA), (.45, a), (.68, a), (.95, b), (1.80, b), (2.20, c), (2.36, c), (2.50, r), (2.98, r), (3.4, GA)], suma=s); ti = Tinta(); L = ['CanillaI', 'CanillaD', 'MusloI', 'MusloD', 'Torso', 'BrazoI', 'BrazoD', 'AntebrazoI', 'AntebrazoD']; [ti.prende([h], .85 + .16*i, 3.25) for i, h in enumerate(L)]; ti.aura(1.0, 3.2, .66, 1.15); ti.onda(2.50, (0, .02, 0), 1.4, dura=.5); ti.golpe(2.50, (0, 1.5, .55), .50, gotas=10, dir=(0, 1, .3)); return f, ti
@clip('Las_ocho', 5.0)
def _():
    """Suelta las ocho rayas de una vez: la cara gigante de tinta le sale por detrás, salta y la estrella contra el suelo. Después queda reventado."""
    a = cara(con(GA, cadera=(0, -.20, 0), giro=(14, 0, 0), torso=(24, 0, 0), cabeza=(10, 0, 0), manoD=mano((-.10, .98, .46), (.2, .7, .2), (-.8, .2, .4), 1, 'T'), manoI=mano((.10, 1.06, .48), (-.2, .7, .2), (.8, .2, .4), 1, 'T'), pieD=pie(.14, 0, -.04, 0, 26), pieI=pie(-.14, 0, .06, 0, -26)), 'aprieta'); b = cara(con(P_['ocho'], cola=(50, 0, 30, 0)), 'ruge'); ju = cara(con(GA, raiz=(0, .95, 0), giro=(-14, 0, 0), torso=(-18, 0, 0), cabeza=(8, 0, 0), manoD=mano((.20, 1.92, -.10), (-1, .1, .1), (0, .8, -.6), 1, 'R', (.9, .1, .3)), manoI=mano((-.20, 1.92, -.10), (1, .1, .1), (0, .8, -.6), 1, 'R', (.9, .1, .3)), pieD=pie(.04, .30, -.22, 0, 10, 60, 0, 1), pieI=pie(-.04, .34, -.10, 0, -10, 50, 0, 1)), 'ruge'); go = cara(con(GA, cadera=(0, -.36, .02), giro=(40, 0, 0), torso=(30, 0, 0), cabeza=(6, 0, 0), manoD=mano((.22, .14, .72), (-.9, .2, .3), (0, -1, .15), 1, 'R', (.9, .2, -.3)), manoI=mano((-.22, .14, .72), (.9, .2, .3), (0, -1, .15), 1, 'R', (.9, .2, -.3)), pieD=pie(.14, 0, -.10, 10, 28), pieI=pie(-.14, 0, .02, 0, -28)), 'ruge')
    ca = cara(con(GA, cadera=(0, -.30, -.04), giro=(26, 0, 0), torso=(30, 0, 0), cabeza=(22, 0, 0), manoD=mano((.24, .55, .42), (-.6, .6, .3), (-.2, -.9, .3), .4, 'R', (.9, .2, -.3)), manoI=mano((-.24, .55, .42), (.6, .6, .3), (.2, -.9, .3), .4, 'R', (.9, .2, -.3)), pieD=pie(.12, 0, -.08, 0, 26), pieI=pie(-.12, 0, .06, 0, -26), cola=(-14, 0, 0, 0)), 'duele', boca=20, parpadoD=.75, parpadoI=.75)
    def s(p, t): q = tiembla(t, .95, 2.15, 1.2); p['cabeza'][:3] += q; p['torso'][:3] += q*.4; k = tramo(t, 2.9, 3.1)*(1 - tramo(t, 4.35, 4.6)); p['torso'][0] += 4.5*math.sin(t*9)*k; p['cabeza'][0] += 3*math.sin(t*9 + .6)*k; p['respira'] = p['respira'] + .6*math.sin(t*9)*k; p['onda'] = np.array([10*(1 - k), t*.9])
    f = claves([(0, GA), (.55, a), (.80, a), (1.05, b), (2.00, b), (2.14, mas(con(a), cadera=(0, -.06, 0))), (2.34, ju), (2.44, ju), (2.56, go), (2.86, go), (3.15, ca), (4.35, ca), (5.0, GA)], suma=s); ti = Tinta(); ti.prende(['CanillaI', 'CanillaD', 'MusloI', 'MusloD', 'Torso', 'BrazoI', 'BrazoD', 'AntebrazoI', 'AntebrazoD', 'Cadera'], .70, 2.70); ti.aura(.80, 2.2, .75, 1.35)
    def cg(t, W, pos):
        if not .85 <= t < 2.72: return None
        k = tramo(t, .85, 1.30); k *= 1 + .16*math.sin(min(1, max(0, (t - 1.15)/.5))*math.pi); q = tramo(t, 2.40, 2.58); y = 3.05 + .06*math.sin(t*5); return V(0, y*(1 - q) + .30*q, -.75*(1 - q) + .75*q), rx(-.10 + 1.25*q), 1.50*k*(1 + .30*q)*(1 - tramo(t, 2.58, 2.72))
    ti.pone('FxCara', cg); ti.golpe(2.57, (0, .25, .75), .95, gotas=14, sube=1.5, dir=(0, 1, 0)); ti.onda(2.57, (0, .02, 0), 3.2, dura=.55, alto=.55); ti.onda(2.66, (0, .02, 0), 2.1, dura=.5, alto=.6); ti.polvo(2.57, (0, 0, .3), 1.2, 7, .24, .7)
    for i in range(8):                                             # las ocho rayas corren por el piso
        a_ = TAU*(i + .5)/8; q = 'FxT' if i < 6 else 'FxS'; K = 3; zz = np.linspace(.55, 3.05, K + 1); ti.pinta([V(math.sin(a_ + .10*z), .05, math.cos(a_ + .10*z))*np.array([z, 1, z]) for z in zz], 2.57 + .16*(zz[:-1] - .5)/2.5, .34, dura=.55, plano=(math.cos(a_), 0, -math.sin(a_)), q=q)
    return f, ti
M_JUEGO = E_ = None
def prepara(m, o):
    global M_JUEGO, E_; M_JUEGO, E_ = m, o.e
def hace(n): T, g = CLIPS[n]; f, fx = g(); return T, f, fx
def hornea(m, O_, nombres=None, fps=30):
    """Todas las animaciones con lo que cuelga simulado. Devuelve {nombre: cuadros}."""
    prepara(m, O_); R = {}; gu = None; idl = None
    N_ = ['Guardia_loop', 'Idle_loop'] + [n for n in ORDEN_ if n not in ('Guardia_loop', 'Idle_loop')]; vida = {'Te_vio': (0, 1), 'Victoria': (1, 0), 'Muerte': (1, None), 'Sombra': (0, 0), 'Cosquillas': (0, 0), 'Saludo': (0, 0), 'Falta_una': (0, 0)}
    for n in N_:
        if nombres and n not in nombres and n not in ('Guardia_loop', 'Idle_loop'): continue
        T, f, fx = hace(n); k = {} if n.endswith('_loop') else (lambda a, b: dict(sale=(idl, gu)[a], llega=None if b is None else (idl, gu)[b]))(*vida.get(n, (1, 1))); R[n] = (T, hornear(m, O_.e, O_.ine, n, T, f, fps, fx, **k))
        if n == 'Guardia_loop': gu = R[n][1][0]
        if n == 'Idle_loop': idl = R[n][1][0]
    return R

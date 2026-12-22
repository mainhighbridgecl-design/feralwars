"""Animaciones del Erizo Espadachín (107). El esqueleto, la inercia y la tela están en bipedo.py y pano.py.

Es un mosquetero chiquito y orgulloso: pecho afuera, pera en alto, saluda antes de cada duelo y reta a cualquiera, por grande que sea.
La capa es tela de verdad (choca con las púas, el brazo y las piernas); la pluma, la hebra, las púas, el alfiletero y el carrete se
mueven por inercia. Los gestos salen y vuelven a Idle; los ataques, a la guardia (Guardia_loop), que es como espera en un combate.
"""
import math, random
import numpy as np
from prismas import *
from bipedo import *
from bipedo import _une
from raton_ladron_clips import pie_ciclo, aire, parpadeo, Vuela, humo, polvo, estallido, brillo
from pano import Pano, elipsoide, capsula

# ------------------------------------------------------------------------------ postura base
CADERA_I = mano((-.468, .742, .060), (-.10, .86, .50), (.80, -.42, .42), .85, polo=(1.0, .12, -.62))          # la mano del escudo en la cadera, en jarra
AGUJA_B = mano((.545, .735, .160), (.36, -.40, .84), (.10, -.80, .58), 1.0, polo=(.90, -.45, -.55))           # la aguja baja, al costado
BASE = dict(cadera=(-.012, -.022, 0), giro=(-1, 4, 0), torso=(-5, 4, 0), cabeza=(-6, 0, 0), parpadoD=.34, parpadoI=.42, cenoD=2, cenoI=6, cejaD=.10, cejaI=-.02, pieD=pie(.020, 0, .060, 0, 20), pieI=pie(-.030, 0, -.045, 0, -28), manoD=AGUJA_B, manoI=CADERA_I,
            erizar=(0, 0), escudo=(-.62, .10, .78), dedal=0.0, capa_mano=0.0, gola=0.0, corre=0.0, capa_fila=6.0)
ATRASO = dict(cadera=-.030, giro=-.025, torso=0.0, cabeza=.030, manoD=.022, manoI=.034, orejaD=.03, orejaI=.045, bigoteD=.03, bigoteI=.04, erizar=-.01)
con, mas, claves = posturas(BASE, ATRASO)
E_ = {}                                                          # el esqueleto en uso, para las ayudas de abajo

def punta_en(Q, a, d=(0, -1, .1), w='R', polo=(.85, -.6, -.4), cierra=1.0, corre=0.0):
    """La mano de la espada puesta para que la punta de la aguja quede justo en Q, con la hoja hacia a. corre: cuánto más adelante la tiene tomada."""
    e = E_['e']; a = uni(np.array(a, float)); RM = M_(a, np.cross(np.array(d, float), a)) @ e.ma['D']['M'].T; return mano(np.array(Q, float) - RM @ (e.punta - e.ma['D']['a']*corre), a, d, cierra, w, polo)
def pinza(Q, a, d, w='C', cierra=.5, polo=(1, -.4, 0), largo=.205, pulgar=None):
    """La mano del escudo puesta para que las yemas queden en Q."""
    e = E_['e']; a = uni(np.array(a, float)); RM = M_(a, np.cross(np.array(d, float), a)) @ e.ma['I']['M'].T; return mano(np.array(Q, float) - RM @ (e.ma['I']['d']*largo + e.ma['I']['n']*.045), a, d, cierra, w, polo, pulgar)


class PanoCapa:
    """La capa: cuelga del torso, choca con el cuerpo y mueve sus huesos. Con capa_mano > 0 la mano del escudo la tiene agarrada del borde."""
    def __init__(s, e, R):
        s.e, s.R = e, R; s.p = Pano(R.molde_capa()); s.ag = R.agarre_capa(); s.X0 = R.CAPA['malla']; s.M0 = R.CAPA['marcos']; s.sueltas = [f'Capa{f}_{c}' for f in R.HF for c in R.HC_]; s.x = None
    def reinicia(s): s.x = None
    def paso(s, p, o, W, pos, dt, vi):
        P, T, t0 = s.e.P, W['Torso'], pos['Torso']
        if float(p['tam'][0]) < .9:                               # hecho una bola no hay capa que mover
            s.x = None
            for n in s.sueltas: o[n] = dict(r=I3, t=np.zeros(3)); W[n], pos[n] = T, t0
            return
        ag = t0 + (s.ag - P['Torso']) @ T.T; ma = float(p['capa_mano'][0]); ch = s.R.choques_capa(P, W, pos, ma)
        if s.x is None: s.p.poner(t0 + (s.X0 - P['Torso']) @ T.T); s.x = True
        extra = {}
        if ma > .01:
            m_ = s.e.ma['I']; g = pos['ManoI'] + W['ManoI'] @ (m_['d']*.12 + m_['n']*.06)
            for df, dg in ((0, 0), (1, .055)): f, c = int(round(float(p['capa_fila'][0]))) + df, 0; x = s.p.x[f*s.p.C + c].astype(float); q = g - Y1*dg; d = q - x; L = np.linalg.norm(d); extra[f, c] = x + d*min(1.0, ma, 14*dt/max(L, 1e-6)) if L > .02 else q
        s.p.paso(ag, ch, dt, vi, extra)
        for (f, c), (x, R_) in s.p.marcos(s.R.HF, s.R.HC_).items(): n = f'Capa{f}_{c}'; o[n] = dict(r=T.T @ R_ @ s.M0[f, c][1].T, t=T.T @ (x - t0) - (P[n] - P['Torso'])); W[n], pos[n] = T @ o[n]['r'], x


class GiroEscudo:
    """El escudo gira en el antebrazo con un poco de peso: sin tirones cuando le cambian de golpe adónde mirar."""
    sueltas = ['Escudo']
    def __init__(s, e, R): s.e, s.eje, s.g = e, R.EJES['Escudo'][1], None
    def reinicia(s): s.g = None
    def paso(s, p, o, W, pos, dt, vi):
        g = s.e.g_escudo
        if s.g is None: s.g, s.u = g, 0.0
        om = TAU*8.0; n = max(1, int(round(dt*240)))
        for _ in range(n): d = (g - s.g + math.pi) % TAU - math.pi; s.u += (d*om*om - 2*om*s.u)*dt/n; s.g += s.u*dt/n
        o['Escudo']['r'] = eje_giro(s.eje, s.g); W['Escudo'] = W['AntebrazoI'] @ o['Escudo']['r']


def extras(R):
    n0, e0, _ = R.EJES['Escudo']
    def f(e, p, poner, o, W, pos):
        v = lambda k: float(p[k][0]); poner('Gola', giro(x=v('gola')))
        A = W['AntebrazoI']; ej, nw = A @ e0, A @ n0; d = W[e.raiz] @ uni(p['escudo']); d = d - ej*np.dot(d, ej); e.g_escudo = math.atan2(np.dot(np.cross(nw, d), ej), np.dot(nw, d)) if np.linalg.norm(d) > .05 else getattr(e, 'g_escudo', 0.0); poner('Escudo', eje_giro(e0, e.g_escudo))          # el escudo gira en el antebrazo para mirar adonde se le pide
        for n, (pv, eje, pa) in R.GRUPOS.items(): k = float(p['erizar'][0 if pa == 'Cabeza' else 1]); poner(n, eje_giro(eje, math.radians(36*k)), e=1 + .16*max(0, k))
        poner('Dedal'); k = v('dedal')
        if k > 0 and e.toma: R1, x1 = W['ManoI'] @ e.toma[0], pos['ManoI'] + W['ManoI'] @ e.toma[1]; e.suelto('Dedal', mz(pos['Dedal'], x1, k), mezcla_giro(W['Dedal'], R1, k), o, W, pos)          # el dedal, en la mano
        poner('Aguja', eje_giro(e.ma['D']['n'], math.radians(v('arma'))), -e.ma['D']['a']*v('corre'))
        for n in ('Alfiletero', 'Carrete', 'Capa', *(f'Pluma{i}' for i in range(6)), *(f'Hebra{i}' for i in range(3))): poner(n)
        for f_ in R.HF:
            for c in R.HC_: poner(f'Capa{f_}_{c}')
    return f

def inercia(m, e, R):
    P = e.P; pu = lambda n: punta(m, P, n)
    N1 = [('OrejaD', pu('OrejaD'), 7.0, .26, 24, 1.6, .06, .02), ('OrejaI', pu('OrejaI'), 6.6, .26, 24, 1.6, .06, .02), ('BigoteD', V(.26, .02, -.10), 5.6, .20, 15, .8, .08, .01), ('BigoteI', V(-.26, .02, -.10), 5.9, .20, 15, .8, .08, .01),
          ('Alfiletero', V(.02, -.16, .06), 0, 3.0, 30, .3, 1.0, .10), ('Carrete', V(.06, -.16, .01), 0, 2.4, 42, .3, 1.0, .06), ('Hebra0', V(0, -.12, 0), 0, 2.2, 95, 1.8, 1.0, .02), ('Gola', V(0, -.04, .40), 7.5, .30, 7, .4, .05, .02)]
    N1 += [(n, V(*(uni(np.mean([f[0].mean(0) for f in m.piezas[n]['caras'][-40:]], 0) - P[n])*.36)), 8.6 + .5*(i % 3), .15, 11, .35, .03, .01) for i, n in enumerate(R.GRUPOS)]
    N2 = [('Hebra1', V(0, -.115, 0), 0, 2.0, 80, 2.4, 1.0, .02)]; N3 = [('Hebra2', V(0, -.15, 0), 0, 2.0, 80, 3.0, 1.0, .02)]
    pl = Cadena(e, [f'Pluma{i}' for i in range(6)], R.PLUMA[-1], hz=(7.6, 3.4), amortigua=.30, aire=2.0, tope=.42, base=.30)
    return Inercia(e, [N1, N2, N3], [pl], [GiroEscudo(e, R), PanoCapa(e, R)])

def junta(*L):
    d = {}
    for q in L: d.update(q)
    return d
def hoja(e, W, pos, u):
    """Punto de la aguja: u = 0 en la cazoleta, 1 en la punta."""
    g0 = e.P['Aguja']; a = e.ma['D']['a']; return pos['Aguja'] + W['Aguja'] @ (mz(.16, 1.40, u)*a)
def temblor(t, hz, *f): return [math.sin(TAU*hz*t + q) for q in f]


# ------------------------------------------------------------------------------ quieto y en guardia
T_IDLE = 5.0
def p_idle(t):
    """En jarra, pecho afuera: respira hondo, mira de reojo a los dos lados y golpetea el suelo con la punta de la bota."""
    T = T_IDLE; b = aire(t, 1.667); s1 = seno(t, T); par = parpadeo(t, .92, 2.78, 4.45); p = con()
    mir = curva([(0, 0), (.45, 0), (.60, -9), (1.50, -9), (1.66, 10), (2.70, 10), (2.86, 0), (5.0, 0)], t); cab = curva([(0, 0), (.55, 0), (.95, -17), (1.50, -18), (2.0, 19), (2.70, 20), (3.20, 0), (5.0, 0)], t); tap = sum(campana(t, c, .115) for c in (3.42, 3.70, 3.98))
    mas(p, cadera=(.016*s1, -.004 + .011*b, 0), giro=(0, 1.5*s1, 1.8*s1), torso=(-2.4*b + 1.0, cab*.14, -2.2*s1), cabeza=(-1.4*b + .7 + 2.0*campana(t, 1.52, .4), cab, 1.8*s1 + 3.0*campana(t, 2.35, .6)), respira=b*1.0 - .25, mirada=(mir, 1.2*seno(t, T/2)), parpadoD=par*.60, parpadoI=par*.55,
        cejaD=.10*campana(t, 2.25, .55), cejaI=.13*campana(t, 1.20, .5), cenoI=-5*campana(t, 1.20, .5), olfatea=.40*tramo(t, 4.15, 4.80, .12, .2), vuela=t*4.0, bigoteD=(0, 0, 9*campana(t, 3.05, .18) + 6*campana(t, 4.5, .2)), bigoteI=(0, 0, 9*campana(t, 3.12, .18) + 6*campana(t, 4.55, .2)),
        manoD=(.004*s1, .008*b, 0, .035*seno(t, T/2), .030*seno(t, T/3), 0, *[0]*11), manoI=(0, .008*b, 0, *[0]*14), pieD=(0, .016*tap, 0, 0, 0, -17*tap, 0, 0), erizar=(.05*b, .07*b)); return p

T_GUA = 1.30
def GU(): return con(cadera=(0, -.092, .010), giro=(5, -20, 0), torso=(6, -13, 0), cabeza=(0, 0, 0), pieD=pie(-.030, 0, .165, 0, 8), pieI=pie(-.010, 0, -.135, 10, -46), manoD=mano((.350, .890, .500), (-.17, .24, .95), (.05, -1, .15), 1.0, 'R', polo=(.85, -.6, -.4)), manoI=mano((-.300, .855, .330), (.15, .95, .20), (.80, -.05, .60), .9, 'R', polo=(1, -.55, -.2)),
                     escudo=(-.22, .12, .97), parpadoD=.20, parpadoI=.20, cenoD=12, cenoI=12, cejaD=-.03, cejaI=-.03, erizar=(.25, .20))
def p_guardia(t):
    """Botecitos de esgrima, con la punta buscando al rival."""
    T = T_GUA; u = TAU*2*t/T; w = math.sin(TAU*t/T); p = GU(); mas(p, cadera=(.006*w, .016*math.cos(u) - .016, .012*w), torso=(1.4*math.cos(u + .5) - 1.4*math.cos(.5), 0, 0), cabeza=(-1.2*math.cos(u + .9) + 1.2*math.cos(.9), 1.5*w, 0), pieD=(0, 0, 0, 5 - 5*math.cos(u - .4) - 5*(1 - math.cos(.4)), 0, 0, 0, 0), pieI=(0, 0, 0, 5 - 5*math.cos(u - .4) - 5*(1 - math.cos(.4)), 0, 0, 0, 0), respira=.4*math.sin(u),
        manoD=(.012*w, .012*math.sin(u), .014*w, .045*w, .040*math.sin(u), 0, *[0]*11), manoI=(0, .010*math.sin(u + .6) - .010*math.sin(.6), 0, *[0]*14), parpadoD=.6*campana(t, .85, .09), parpadoI=.6*campana(t, .85, .09)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)


# ------------------------------------------------------------------------------ andar
T_CAM, A_CAM, B_CAM = .76, .215, .58
def p_caminar(t):
    """Desfila: pecho inflado, pera en alto, puntas hacia afuera y las espuelas sonando."""
    u = t/T_CAM; reb = math.cos(2*TAU*u - .5); g = math.sin(TAU*(u + .05)); g2 = math.cos(TAU*u); par = parpadeo(t, .40); p = con(); p['pieD'], p['pieI'] = (np.array(pie_ciclo(u + f, A_CAM, .095, B_CAM, 26, 0, sg*-.020, sg*17, 13)) for f, sg in ((0, 1), (.5, -1)))
    mas(p, cadera=(-.034*g, .004 - .020*reb, .0), giro=(1, 10*g2, -6.0*g), torso=(1 + 1.6*reb, -17*g2, 7.0*g), cabeza=(-1 - 1.6*math.cos(2*TAU*u - 1.3), 4*g2, 2.6*g), parpadoD=.6*par, parpadoI=.6*par, respira=.25*reb, cejaD=.03, bigoteD=(0, 0, 4*reb), bigoteI=(0, 0, 4*reb),
        manoD=(0, .016*reb + .020*g2, -.075*g2, 0, .10*g2, 0, *[0]*11), viento=1.2)
    p['manoI'] = np.array(mano((-.500, .735 + .012*reb - .020*g2, .070 + .110*g2), (.10, .80, .55), (.30, -.72, .62), .9, polo=(1.0, -.05, -.60))); p['escudo'] = np.array([-.88, .10, .46 + .2*g2]); return p

T_COR, A_COR, B_COR = .40, .300, .32
def p_correr(t):
    """¡A la carga!: la aguja por delante como una lanza, el escudo cubriendo, la capa y la pluma atrás."""
    u = t/T_COR; reb = math.cos(2*TAU*(u - .06)); g = math.sin(TAU*(u + .10)); g2 = math.cos(TAU*(u + .02))
    p = con(manoD=mano((.395, .860, .480), (-.16, .10, .98), (.05, -1, .10), 1.0, 'R', polo=(.9, -.4, -.5)), manoI=mano((-.330, .860, .330), (.15, .95, .20), (.80, -.05, .60), .9, 'R', polo=(1, -.4, -.3)), escudo=(-.30, .10, .95), cabeza=(-4, 0, 0), parpadoD=.16, parpadoI=.16, cenoD=13, cenoI=13, cejaD=-.03, cejaI=-.03, boca=11, erizar=(-.22, -.22))
    p['pieD'], p['pieI'] = (np.array(pie_ciclo(u + f, A_COR, .200, B_COR, 46, 8, sg*-.040, sg*6, 30)) for f, sg in ((0, 1), (.5, -1)))
    mas(p, cadera=(-.018*g, .020 - .046*reb, .02), giro=(9, 13*g2, -5*g), torso=(15 + 3*reb, -19*g2, 6*g), cabeza=(-2.5*math.cos(2*TAU*u - 1.6), 0, 2.5*g), respira=.3*reb, manoD=(0, .022*reb, .035*g2, 0, .03*reb, 0, *[0]*11), manoI=(0, .022*reb, -.035*g2, *[0]*14), viento=6.0, boca=3*reb, orejaD=(-16, 0, 0), orejaI=(-16, 0, 0)); return p


# ------------------------------------------------------------------------------ gracias
T_VIG = 4.6
def p_vigilar(t):
    """La aguja al hombro y la mano en la perilla: estudia el horizonte con cara de sospecha."""
    T = T_VIG; k = curva([(0, 0), (.60, 1), (4.0, 1), (4.6, 0)], t); b = aire(t, 1.5333); par = parpadeo(t, .30, 2.30, 4.25); lado = curva([(0, 0), (.65, -1), (1.65, -1), (2.25, .1), (2.65, 1), (3.70, 1), (4.6, 0)], t); ac = math.sin(TAU*t*1.9)*tramo(t, .75, 3.85, .2, .2)
    q = con(P0(), cadera=(0, -.018, 0), torso=(1, 0, 0), cabeza=(-1, 0, 0), manoD=mano((.420, .900, .290), (.30, .62, -.72), (.0, .72, .60), 1.0, polo=(.9, -.7, -.3)), manoI=pinza((-.020, 1.190, .575), (.55, .55, -.20), (.42, .72, .25), 'C', .62, (1, -.55, 0)), escudo=(-.34, -.94, .02), parpadoD=.52, parpadoI=.30, cenoD=8, cenoI=-4, cejaD=-.02, cejaI=.17)
    p = mezcla(P0(), q, k); mas(p, cadera=(-.030*lado*k, .008*b, 0), giro=(0, 7*lado, -2.5*lado), torso=(-1.2*b, 12*lado, -4*lado), cabeza=(2*b, 30*lado, 5*lado), mirada=(8*lado, 0), respira=b*.9 - .2, parpadoD=par*.45, parpadoI=par*.6, olfatea=.30*k*(abs(lado) > .9), vuela=t*4, manoI=(0, .016*ac*k, .006*ac*k, *[0]*14), boca=0, erizar=(.05*b, .05*b)); return p

T_SOR = 1.35
def _sorpresa():
    """Pega un salto con todas las púas paradas, y cae en guardia."""
    a = P0(); ag = con(a, cadera=(0, -.125, .02), giro=(4, 0, 0), torso=(20, 0, 0), cabeza=(14, 0, 0), parpadoD=.95, parpadoI=.95, manoD=mano((.46, .72, .24), (.10, .35, .93), (.1, -.9, .3), 1), manoI=mano((-.42, .72, .24), (.4, .6, .5), (.2, -.8, .5), .8), erizar=(-.5, -.5))
    ar = con(a, cadera=(0, .230, -.03), giro=(-5, 0, 0), torso=(-9, 0, 0), cabeza=(-8, 0, 0), parpadoD=-.12, parpadoI=-.12, ojo=1.15, cejaD=.32, cejaI=.32, cenoD=-6, cenoI=-6, boca=24, manoD=mano((.600, 1.130, .150), (.45, .85, .25), (.3, .3, .9), 1.0, polo=(.6, -.9, 0)), manoI=mano((-.600, 1.120, .150), (.35, .60, .60), (-.40, .80, .35), .10, polo=(.6, -.9, 0)), escudo=(-.8, .3, .5),
             pieD=pie(.07, .235, .05, 0, 24, 30), pieI=pie(-.07, .250, -.02, 0, -24, 28), erizar=(1.35, 1.30), bigoteD=(0, 0, 26), bigoteI=(0, 0, 26))
    ca = con(GU(), cadera=(0, -.165, .0), torso=(15, -10, 0), cabeza=(3, 0, 0), ojo=1.08, parpadoD=0, parpadoI=0, erizar=(1.0, .9), boca=8); g = G0(); gg = con(g, erizar=(.75, .65), boca=5)
    return claves([(0, a), (.13, ag), (.27, ar), (.33, ar), (.47, ca), (.66, gg), (1.0, con(gg, erizar=(.5, .4), boca=0)), (T_SOR, g)], suma=lambda p, t: mas(p, erizar=(.10*math.sin(TAU*15*t)*tramo(t, .22, .95), .10*math.sin(TAU*15*t + 1)*tramo(t, .22, .95))))
def fx_sorpresa(t, W, pos):
    k = t - .22; e = 0 if k < 0 else (1 + .35*math.exp(-9*k)*math.sin(TAU*3.2*k))*min(1, k/.07)*(1 - ps(t, .95, 1.10)); d = {}
    if e > .01: d['Exclama'] = (V(-.02, 2.62 + .05*math.sin(TAU*1.4*k), .22), rz(.10*math.sin(TAU*2.2*k)), e*1.25)
    d.update(polvo(t, .445, V(0, .06, .03), 6, 1.0)); return d

TOMA = lambda **k: dict(manoI=mano((-.262, 1.480, .270), (.45, -.25, .85), (.42, .88, -.10), .55, 'C', polo=(1, -.35, .1)), escudo=(-1, .10, -.25), **k)          # la mano en el ala del dedal
T_SAL = 3.3
def _saludo():
    """Saludo de duelo: la hoja frente a la cara, y después la reverencia con el dedal en la mano."""
    a = P0(); f1 = con(a, manoD=mano((.170, .985, .480), (.03, 1, .05), (-.60, 0, .80), 1.0, 'T', polo=(1, -.7, .1)), torso=(-7, 0, 0), cabeza=(-4, 0, 0), parpadoD=.40, parpadoI=.40, cejaD=.05, cejaI=.05, pieD=pie(.0, 0, .010, 0, 16), pieI=pie(0, 0, .0, 0, -20), cadera=(0, .0, 0)); f2 = con(f1, manoD=mano((.170, 1.010, .470), (.03, 1, .05), (-.60, 0, .80), 1.0, 'T', polo=(1, -.7, .1)))
    ba = con(f1, manoD=mano((.640, .760, .100), (.62, -.50, .60), (.30, -.80, .30), 1.0, polo=(.8, -.6, -.4)), **TOMA(), cabeza=(2, 0, 0)); to = con(ba, dedal=1.0)
    al = con(to, manoI=mano((-.460, 1.330, .420), (.65, -.10, .75), (.10, .98, .15), .55, 'R', polo=(1, -.4, 0)), cabeza=(-4, 8, 0), escudo=(-1, .1, .0), torso=(-5, -4, 0), cenoD=0, cenoI=0, cejaD=.12, cejaI=.12)
    re = con(a, cadera=(0, -.070, -.075), giro=(16, 0, 0), torso=(27, 6, 0), cabeza=(33, 4, 0), dedal=1.0, manoI=mano((-.080, .665, .560), (.55, .80, .15), (.88, -.35, .30), .55, 'R', polo=(1, -.2, -.3)), escudo=(-.45, .25, .85), manoD=mano((.640, .860, -.180), (.62, .10, -.78), (.30, .55, .30), 1.0, 'R', polo=(.7, -.5, -.7)), pieD=pie(.02, 0, .230, 0, 14, 0), pieI=pie(-.03, 0, -.060, 0, -36), parpadoD=.95, parpadoI=.95, cenoD=-6, cenoI=-6, cejaD=.08, cejaI=.08, gola=-4)
    m1 = con(al, manoI=mano((-.520, 1.020, .400), (.70, .55, .45), (.45, .35, .82), .55, 'R', polo=(1, -.3, -.1)), escudo=(-.95, .1, -.1), cabeza=(8, 8, 0), torso=(8, 0, 0), giro=(5, 0, 0), cadera=(0, -.030, -.030), parpadoD=.6, parpadoI=.6)
    r2 = con(re, cadera=(0, -.076, -.080), torso=(30, 6, 0), cabeza=(37, 4, 0)); su = con(al, cadera=(0, .004, 0), torso=(-6, -3, 0), manoI=mano((-.440, 1.380, .390), (.60, -.20, .78), (.22, .96, .10), .55, 'R', polo=(1, -.4, 0))); pu = con(ba, dedal=1.0, cabeza=(0, 0, 0), manoD=AGUJA_B); p2 = con(pu, dedal=0.0); pa = con(p2, cabeza=(5, 0, 3), parpadoD=.7, parpadoI=.1, cejaI=.16)
    return claves([(0, a), (.32, f1), (.50, f2), (.86, ba), (.98, ba), (1.0, to), (1.22, al), (1.42, m1), (1.66, re), (2.04, r2), (2.22, con(m1, torso=(12, 0, 0), cadera=(0, -.040, -.040))), (2.42, su), (2.62, pu), (2.68, pu), (2.70, p2), (2.86, pa), (T_SAL, a)], atraso=dict(manoI=0, dedal=0, cabeza=0))
class FxSaludo:
    def __init__(s, e): s.e = e
    def __call__(s, t, W, pos): return junta(brillo(t, .42, hoja(s.e, W, pos, .97), 0, 1.5, .42), brillo(t, 2.86, pos['Cabeza'] + W['Cabeza'] @ V(.20, .20, .62), 1, 1.0, .34))

T_ATU_B = 2.8
def _atusar():
    """Se retuerce la punta del bigote, muy satisfecho de sí mismo."""
    a = P0(); tip = V(-.300, 1.440, .500); mo = con(a, manoI=pinza(tip, (.70, .20, -.55), (.42, .74, .52), 'C', .60, (1, -.45, .1)), escudo=(-1, -.1, -.15), cabeza=(-7, 6, -6), parpadoD=.52, parpadoI=.62, cejaD=.16, cejaI=.02, mirada=(5, 0), torso=(-6, 5, 0)); ti = con(mo, manoI=pinza(tip + V(-.035, .055, -.010), (.70, .20, -.55), (.42, .74, .52), 'C', .60, (1, -.45, .1)), bigoteI=(0, 0, 16)); su = con(mo, manoI=pinza(tip + V(-.130, .120, .030), (.55, .40, -.50), (.20, .85, .48), 'C', .05, (1, -.45, .1)), cabeza=(-9, 8, -7), cejaD=.26, cejaI=.12, parpadoD=.35)
    def f(p, t):
        k = tramo(t, .55, 1.75, .12, .10); w = TAU*2.6*t; r = .030*k; mas(p, manoI=(r*math.cos(w), r*math.sin(w), 0, *[0]*14), bigoteI=(0, 6*k*math.cos(w), 11*k*math.sin(w) + 5*k), cabeza=(0, 0, 1.6*k*math.sin(w))); j = tramo(t, 1.95, 2.35, .06, .1); mas(p, cejaD=.12*abs(math.sin(TAU*2.6*(t - 1.95)))*j, cejaI=.12*abs(math.sin(TAU*2.6*(t - 1.95)))*j)
    return claves([(0, a), (.45, mo), (1.72, mo), (1.80, ti), (1.90, su), (2.32, su), (T_ATU_B, a)], atraso=dict(manoI=0, cabeza=.01), suma=f)
def fx_atusar(t, W, pos): return brillo(t, 1.86, pos['Cabeza'] + W['Cabeza'] @ V(-.36, .32, .50), 0, 1.3, .42)

T_PUL = 3.6
def _pulir():
    """Le echa el aliento a la aguja, la frota y se mira en el filo."""
    a = P0(); h = con(a, manoD=mano((.420, .980, .430), (-.96, .16, .24), (.15, -.30, .94), 1.0, 'T', polo=(1, -.55, -.1)), manoI=mano((-.480, .930, .290), (.60, .60, .30), (.40, -.30, .85), .5, polo=(1, -.6, 0)), torso=(4, 0, 0), cabeza=(9, 0, 0), mirada=(0, -5), parpadoD=.30, parpadoI=.30, cejaD=.02, cejaI=.02, escudo=(-.80, .10, .55)); ja = con(h, cabeza=(14, -3, 0), boca=25, torso=(9, 0, 0), cejaD=.18, cejaI=.18, cadera=(0, -.012, .035));
    en = lambda x, y: mano((x, y, .500), (.30, .86, -.35), (.60, -.10, .78), .72, 'T', polo=(1, -.6, .1)); f0 = con(h, manoI=en(-.130, 1.005), cabeza=(11, -6, -4), parpadoD=.42, parpadoI=.42); f1 = con(f0, manoI=en(-.420, 1.040), cabeza=(11, -9, 4))
    mi = con(a, manoD=mano((.330, .960, .470), (-.22, .97, .08), (-.55, -.10, .82), 1.0, 'T', polo=(1, -.65, 0)), cabeza=(-5, 12, 5), mirada=(8, 4), parpadoD=.18, parpadoI=.46, cejaD=.24, cejaI=.04, torso=(-5, 6, 0)); m2 = con(mi, cabeza=(-6, 6, -6), mirada=(8, 4), parpadoD=.40, parpadoI=.22, cejaD=.04, cejaI=.22)
    K = [(0, a), (.45, h), (.62, ja), (.92, ja), (1.08, f0)] + [(1.08 + .17*(i + 1), f1 if i % 2 == 0 else f0) for i in range(6)] + [(2.36, mi), (2.72, mi), (2.92, m2), (3.18, m2), (T_PUL, a)]; return claves(K, atraso=dict(manoI=0, manoD=0))
class FxPulir:
    def __init__(s, e): s.e = e; s.c = None
    def __call__(s, t, W, pos):
        d = {}; b = pos['Cabeza'] + W['Cabeza'] @ V(0, .06, .60)
        for i in range(3):                                        # el vaho
            u = (t - .66 - .07*i)/.50
            if 0 < u < 1: d[f'Polvo{i}'] = (b + V(-.05 - .16*u + .03*i, -.05 - .06*u, .10 + .22*u), eje_giro(V(.3, 1, .2), 2*u + i), .52*math.sin(math.pi*min(1, u*1.1))**.7)
        for i, (t0, u) in enumerate(((2.44, .15), (2.52, .45), (2.60, .72), (2.68, .98))): d.update(brillo(t, t0, hoja(s.e, W, pos, u) + V(0, 0, .04), i, .7 + .30*i, .30))
        return d

T_ZUR = 4.6
def _zurcir():
    """Las púas le rompieron la capa otra vez: la trae hacia adelante, le da dos puntadas con la espada y corta el hilo con los dientes."""
    a = P0(); mi = con(a, cabeza=(8, -38, -4), mirada=(-9, -4), torso=(0, -12, -4), parpadoD=.05, parpadoI=.05, cejaD=.14, cejaI=.14, cenoD=-8, cenoI=-8, boca=8, manoI=mano((-.560, .690, -.080), (.30, .40, .85), (-.10, -.80, -.45), .15, polo=(.9, .2, -.8)), escudo=(-.95, .1, .2)); ag = con(mi, capa_mano=1.0, manoI=mano((-.560, .700, -.080), (.30, .40, .85), (-.10, -.80, -.45), .95, polo=(.9, .2, -.8)))
    CO = .80; pt = lambda Q, d: punta_en(Q, d, (-.10, -.55, .83), polo=(1, -.75, -.1), corre=CO); c = V(-.300, .925, .520)
    tr = con(a, capa_mano=1.0, corre=CO, manoI=mano(c, (.30, .85, .40), (.70, .10, .70), 1.0, 'R', polo=(1, -.45, 0)), escudo=(-.25, -.95, .10), cabeza=(17, -12, 5), mirada=(-5, -7), torso=(9, -2, 0), manoD=pt((-.040, 1.090, .690), (-.93, -.36, -.05)), parpadoD=.34, parpadoI=.34, cenoD=6, cenoI=6, cejaD=-.01, cejaI=-.01, boca=0)
    cl = con(tr, manoD=pt((-.330, .960, .690), (-.95, -.30, .02)), bigoteD=(0, 0, 8), bigoteI=(0, 0, 8), cabeza=(19, -14, 6)); fu = con(tr, manoD=pt((-.250, 1.330, .680), (-.62, .76, .16)), cabeza=(6, -10, -5), mirada=(-3, 4), cejaD=.10, cejaI=.10)
    di = con(tr, corre=0.0, cabeza=(24, -10, -14), manoI=mano((-.215, .985, .500), (.30, .85, .40), (.70, .10, .70), 1.0, 'R', polo=(1, -.45, 0)), manoD=AGUJA_B, boca=12, parpadoD=.9, parpadoI=.9); d2 = con(di, cabeza=(14, 10, 10), boca=2); lu = con(a, capa_mano=1.0, manoI=mano((-.440, 1.040, .420), (.20, .75, .60), (.35, .10, .93), 1.0, 'R', polo=(1, -.4, 0)), escudo=(-1, .1, .05), cabeza=(-2, -22, 6), mirada=(-7, 1), parpadoD=.12, parpadoI=.12, cejaD=.15, cejaI=.15, torso=(-4, -4, 0), boca=9); so = con(lu, manoI=mano((-.600, .800, .100), (.20, .60, .75), (-.20, -.10, .95), .05, polo=(.9, -.2, -.5)), capa_mano=0.0, cabeza=(-6, -12, 3))
    def f(p, t): k = tramo(t, 3.36, 3.66, .06, .06); mas(p, manoI=(0, .035*math.sin(TAU*6.5*t)*k, 0, *[0]*14))
    return claves([(0, a), (.34, mi), (.50, mi), (.62, ag), (1.02, tr), (1.16, tr), (1.32, cl), (1.40, cl), (1.62, fu), (1.70, fu), (1.92, tr), (2.06, cl), (2.14, cl), (2.36, fu), (2.42, fu), (2.72, di), (2.86, di), (2.96, d2), (3.30, lu), (3.76, lu), (3.94, so), (T_ZUR, a)], atraso=dict(manoI=0, manoD=0, capa_mano=0, corre=0), suma=f)
def fx_zurcir(t, W, pos): c = pos['ManoI'] + W['ManoI'] @ V(0, 0, 0); return junta(brillo(t, 1.34, c + V(.02, .10, .20), 0, .8, .26), brillo(t, 2.08, c + V(.02, .10, .20), 1, .8, .26), brillo(t, 3.42, c + V(.02, -.20, .16), 2, 1.2, .40))

T_PRA = 3.9
def _practicar():
    """Se bate solo contra el aire, muy lucido, hasta que casi se va de boca; mira si alguien lo vio y hace como si nada."""
    a = P0(); g = con(GU(), parpadoD=.30, parpadoI=.30, cejaD=.10, cejaI=.10, cenoD=4, cenoI=4); e1 = _fondo(.7, 1.05, .10); e1 = con(e1, cenoD=6, cenoI=6); r1 = con(g, manoD=mano((.420, 1.240, .260), (-.20, .75, -.62), (.1, .5, .85), 1.0, 'R', polo=(.9, -.4, -.3)), torso=(-2, 4, 4)); t1 = con(g, manoD=mano((-.080, .760, .500), (-.92, -.25, .30), (-.2, -.7, -.5), 1.0, 'R', polo=(.8, .4, .2)), torso=(16, 24, -5), giro=(8, 12, 0), cadera=(-.02, -.110, .06)); t2 = con(g, manoD=mano((.600, 1.150, .180), (.90, .40, .10), (.35, .8, .40), 1.0, 'R', polo=(.8, -.6, -.2)), torso=(-4, -28, 8), giro=(2, -20, 0))
    e2 = _fondo(1.12, .95, .0); tr = con(e2, cadera=(.03, -.150, .345), giro=(24, -20, 0), torso=(34, -14, 6), cabeza=(-14, 0, 0), manoD=mano((.300, .800, .960), (.10, -.30, .95), (0, -1, 0), 1.0, 'R'), manoI=mano((-.620, 1.120, -.100), (.4, .6, .5), (-.6, .7, .2), .0, 'R', polo=(.6, -.6, -.4)), pieI=pie(-.02, .150, -.200, 0, -30, 40), parpadoD=-.12, parpadoI=-.12, ojo=1.14, boca=20, cejaD=.30, cejaI=.30, cenoD=-8, cenoI=-8, erizar=(.9, .8)); t3 = con(tr, cadera=(-.04, -.120, .330), torso=(28, 6, -10), manoI=mano((-.600, .900, .200), (.4, .6, .5), (-.6, .2, .7), .0, 'R', polo=(.6, -.6, -.4)), pieI=pie(.02, .170, -.180, 0, -10, 30))
    fi = con(a, cadera=(0, -.030, 0), torso=(2, 0, 0), cabeza=(4, 0, 0), parpadoD=-.05, parpadoI=-.05, cejaD=.18, cejaI=.18, cenoD=-6, cenoI=-6); li = con(fi, cabeza=(4, -32, 0), mirada=(-10, 0)); ld = con(fi, cabeza=(4, 32, 0), mirada=(10, 0)); to = con(a, manoI=mano((-.080, 1.080, .500), (.25, .90, .25), (.90, .30, .30), 1.0, polo=(1, -.5, 0)), escudo=(-.35, -.2, .9), cabeza=(12, 0, 0), parpadoD=1, parpadoI=1, boca=3)
    def f(p, t): k = campana(t, 3.34, .10) + campana(t, 3.54, .10); mas(p, torso=(7*k, 0, 0), cabeza=(6*k, 0, 0), boca=10*k, cadera=(0, -.015*k, 0)); q = tramo(t, 1.62, 2.02, .06, .08); mas(p, cadera=(.012*math.sin(TAU*4*t)*q, 0, 0), manoI=(0, .06*math.sin(TAU*4*t)*q, 0, *[0]*14))
    return claves([(0, a), (.22, g), (.42, e1), (.50, e1), (.66, r1), (.84, t1), (.92, t1), (1.12, t2), (1.24, g), (1.44, e2), (1.58, tr), (1.80, t3), (1.98, tr), (2.22, fi), (2.40, li), (2.62, li), (2.80, ld), (3.02, ld), (3.24, to), (3.62, to), (T_PRA, a)], atraso=dict(manoD=.0, cadera=-.02), suma=f)
def fx_practicar(t, W, pos):
    u = (t - 2.36)/.72; d = polvo(t, 1.45, V(.18, .05, .42), 4, .8)
    if 0 < u < 1: d['Gota'] = (pos['Cabeza'] + W['Cabeza'] @ V(-.34, .52 - .10*u*u, .28), W['Cabeza'], .95*min(1, u*6)*(1 - ps(u, .8, 1)))          # la gota de vergüenza
    return d


# ------------------------------------------------------------------------------ ataques (salen y vuelven a la guardia)
def _fondo(k=1.0, alto=.95, sube=.02):
    """El fondo de esgrima: brazo primero, pie adelante, el cuerpo entero detrás de la punta. k: qué tan largo."""
    return con(GU(), cadera=(0, -.090 - .085*k, .060 + .215*k), giro=(6 + 5*k, -24 - 14*k, 0), torso=(8 + 5*k, -16 - 10*k, 0), cabeza=(-3, 0, 0), manoD=mano((.150, alto, .700 + .240*k), (-.05, sube, 1), (0, -1, .05), 1.0, 'R', polo=(.9, -.5, 0)), manoI=mano((-.520, .960, -.180), (.35, .75, .45), (-.55, .10, -.60), .85, 'R', polo=(.8, -.2, -.9)), escudo=(-.95, .15, -.10),
               pieD=pie(-.050, 0, .200 + .215*k, 0, 4), pieI=pie(-.020, 0, -.155, 22 + 14*k, -50), parpadoD=.06, parpadoI=.06, ojo=1.05, boca=15, erizar=(.55, .45), viento=2.5)
T_EST = .92; G_EST = .34                                          # G_: segundo en que pega
def _estocada():
    a = G0(); at = con(a, cadera=(0, -.110, -.085), giro=(3, -26, 0), torso=(2, -20, 0), manoD=mano((.400, .930, .260), (-.14, .12, .98), (.05, -1, .10), 1.0, 'R', polo=(.9, -.3, -.8)), manoI=mano((-.240, .900, .370), (.15, .95, .20), (.80, -.05, .60), .9, 'R', polo=(1, -.55, -.2)), pieD=pie(-.030, .035, .130, 0, 8, -10), parpadoD=.42, parpadoI=.42, cenoD=15, cenoI=15); go = _fondo(1.0)
    return claves([(0, a), (.17, at), (.225, con(at, cadera=(0, -.116, -.100))), (G_EST, go), (.47, con(go, cadera=(0, -.180, .290))), (.66, con(a, cadera=(0, -.110, .085), pieD=pie(-.03, .035, .260, 0, 8, -6), torso=(8, -14, 0))), (T_EST, a)], ritmo=.45)
class FxEstocada:
    """Rayas que acompañan la hoja y chispazo en la punta, en cada golpe."""
    def __init__(s, e, golpes, polvo_=True): s.e, s.g, s.p = e, golpes, polvo_
    def __call__(s, t, W, pos):
        d = {}
        for i, (g, k) in enumerate(s.g):
            x = hoja(s.e, W, pos, 1.0); u = (t - g + .055)/.21; a = W['Aguja'] @ s.e.ma['D']['a']
            if 0 < u < 1: d['Punza'] = (hoja(s.e, W, pos, .62) + a*.25*u, lleva(V(0, 0, 1), a), np.array([(1 - u)**.7, (1 - u)**.7, .55 + .75*u])*k)
            d.update(estallido(t, g - .005, x + a*.06, .86*k, .22, .3 + i, mira=(0, .1, 1))); d.update(brillo(t, g + .02, x + a*.10 + V(.10, .12, 0), i % 5, .8*k, .24))
            if s.p: d.update({k_: v for k_, v in polvo(t, g - .01, V(.17, .05, .40 + .1*k), 3, .7*k, base=(3*i) % 6).items() if int(k_[5:]) < 6})
        return d

T_TRI = 1.50; G_TR1, G_TR2, G_TR3 = .27, .52, .84
def _triple():
    """Tres estocadas: a la cara, a los pies y al medio."""
    a = G0(); at = con(a, cadera=(0, -.105, -.050), manoD=mano((.400, .960, .300), (-.14, .14, .98), (.05, -1, .10), 1.0, 'R', polo=(.9, -.3, -.8)), parpadoD=.4, parpadoI=.4, cenoD=15, cenoI=15); g1 = con(_fondo(.42, 1.04, .15), manoI=a['manoI'], escudo=a['escudo']); r1 = con(a, cadera=(0, -.110, .070), manoD=mano((.380, .880, .400), (-.12, -.04, .99), (.05, -1, .10), 1.0, 'R', polo=(.9, -.3, -.8)), pieD=pie(-.03, 0, .270, 0, 8)); g2 = con(_fondo(.55, .700, -.12), cadera=(0, -.185, .180), manoI=a['manoI'], escudo=a['escudo'], cabeza=(6, 0, 0)); r2 = con(r1, cadera=(0, -.115, .030), giro=(3, -28, 0), torso=(2, -22, 0), manoD=mano((.410, .940, .250), (-.12, .10, .99), (.05, -1, .10), 1.0, 'R', polo=(.9, -.3, -.8)), pieD=pie(-.03, .02, .250, 0, 8, -8)); g3 = _fondo(1.12)
    return claves([(0, a), (.15, at), (G_TR1, g1), (.31, g1), (.40, r1), (G_TR2, g2), (.57, g2), (.70, r2), (.75, r2), (G_TR3, g3), (1.00, con(g3, cadera=(0, -.190, .315))), (1.22, con(a, cadera=(0, -.110, .090), pieD=pie(-.03, .035, .270, 0, 8, -6))), (T_TRI, a)], ritmo=.35)

T_TAJ = 1.22; G_TA1, G_TA2 = .42, .72
def _tajo():
    """Molinete por arriba de la cabeza, tajo cruzado y revés."""
    a = G0(); mo = con(a, manoD=mano((.300, 1.330, .220), (-.55, .55, -.62), (.2, .5, .8), 1.0, 'R', polo=(.9, -.3, -.2)), torso=(-6, 6, 4), giro=(0, -4, 0), cadera=(0, -.050, -.040), cabeza=(-3, 0, 0), cenoD=13, cenoI=13, boca=8); m2 = con(mo, manoD=mano((.480, 1.300, -.020), (.55, .45, -.70), (.3, .7, .4), 1.0, 'R', polo=(.9, -.3, -.4)), torso=(-7, -26, 8), giro=(-1, -20, 0), manoI=mano((-.180, .930, .400), (.2, .9, .3), (.8, .1, .6), .9, 'R', polo=(1, -.5, 0)), pieD=pie(-.02, .03, .120, 0, 10, -8))
    t1 = con(a, manoD=mano((.230, .990, .640), (-.12, .10, .98), (-.55, -.60, .2), 1.0, 'R', polo=(.9, -.3, 0)), cadera=(-.01, -.130, .110), giro=(9, -10, 0), torso=(16, -4, 0), pieD=pie(-.03, 0, .280, 0, 8), boca=16, erizar=(.5, .4), parpadoD=.05, parpadoI=.05); f1 = con(t1, manoD=mano((-.130, .720, .480), (-.93, -.28, .22), (-.35, -.62, -.60), 1.0, 'R', polo=(.8, .5, .3)), giro=(10, 14, 0), torso=(20, 26, -8), cadera=(-.035, -.140, .115), manoI=mano((-.520, .900, .100), (.35, .75, .45), (-.35, .10, .60), .85, 'R', polo=(.9, -.2, -.6)), escudo=(-.9, .1, .3))
    t2 = con(t1, manoD=mano((.260, .960, .640), (.06, .12, .99), (.55, .30, .2), 1.0, 'R', polo=(.9, -.5, 0)), giro=(7, -6, 0), torso=(9, -8, 3)); f2 = con(t1, manoD=mano((.610, 1.150, .180), (.93, .35, -.08), (.35, .80, .40), 1.0, 'R', polo=(.8, -.6, -.2)), giro=(3, -28, 0), torso=(-5, -30, 9), cadera=(.03, -.070, .080), cabeza=(-4, 0, 3), manoI=mano((-.560, .860, -.060), (.35, .75, .45), (-.55, .0, -.10), .85, 'R', polo=(.8, -.2, -.9)), escudo=(-.95, .1, .0))
    return claves([(0, a), (.16, mo), (.29, m2), (.325, m2), (G_TA1, t1), (.475, f1), (.60, con(f1, cadera=(-.04, -.144, .115), torso=(21, 29, -8))), (G_TA2, t2), (.78, f2), (.92, con(f2, cadera=(.03, -.065, .075))), (T_TAJ, a)], atraso=dict(cadera=-.018, giro=-.014, manoD=.0))

T_GIR = 1.55; G_GIR = .50
def _girar():
    """Dos vueltas con la aguja extendida y la capa abierta como un paraguas; termina envuelto en ella."""
    a = G0(); en = con(a, raiz_g=(0, 42, 0), cadera=(0, -.150, 0), torso=(14, 20, 0), cabeza=(6, -18, 0), manoD=mano((.220, .830, .440), (-.85, .20, .45), (-.5, -.6, .4), 1.0, polo=(.9, .1, 0)), manoI=mano((-.420, .930, .200), (.35, .85, .30), (.50, .10, .80), .9), parpadoD=.42, parpadoI=.42, cenoD=12, cenoI=12)
    ab = lambda g, y=-.040: con(a, raiz_g=(0, g, 0), cadera=(0, y, 0), giro=(0, 0, 0), torso=(3, -8, 0), cabeza=(0, 14, 0), manoD=mano((.690, .985, .100), (.98, .06, .16), (.20, -.55, .80), 1.0, polo=(.3, -1, 0)), manoI=mano((-.690, .985, .060), (.20, .85, .45), (-.95, .10, .15), .9, polo=(.3, -1, 0)), escudo=(-.5, .5, .7), pieD=pie(-.190, 0, -.040, 38, 6), pieI=pie(.060, .190, -.020, 10, -8, 32), boca=16, parpadoD=.0, parpadoI=.0, erizar=(.7, .6), viento=0)
    fi = con(a, raiz_g=(0, -720, 0), cadera=(0, -.075, .0), giro=(3, -14, 0), torso=(2, 12, 0), cabeza=(-6, 0, 0), manoI=mano((-.180, 1.060, .440), (.35, .85, .30), (.85, .30, .40), .9, 'R', polo=(1, -.3, 0)), escudo=(-.35, .10, .9), manoD=mano((.590, .820, -.180), (.55, -.10, -.80), (.2, .7, .5), 1.0, 'R', polo=(.8, -.2, -.8)), parpadoD=.46, parpadoI=.46, cejaD=.16, cejaI=-.03, boca=0, cenoD=4, cenoI=8)
    return claves([(0, a), (.23, en), (.29, con(en, raiz_g=(0, 47, 0), cadera=(0, -.160, 0))), (.40, ab(-60)), (.60, ab(-355)), (.80, ab(-635)), (.96, fi), (1.22, con(fi, cadera=(0, -.070, 0))), (T_GIR, con(a, raiz_g=(0, -720, 0)))], atraso={k: 0 for k in ('manoD', 'manoI', 'cadera', 'giro', 'cabeza')})

T_BOT = 1.08; G_BOT = .36
def _boton():
    """Golpe con el botón: se carga entero detrás del escudo y suena como una olla."""
    a = G0(); at = con(a, cadera=(.02, -.120, -.090), giro=(3, -32, 0), torso=(4, -26, 0), manoI=mano((-.440, .880, .060), (.15, .90, .40), (.60, .05, .80), .95, 'R', polo=(1, -.1, -.6)), escudo=(-.50, .10, .85), manoD=mano((.500, .860, .180), (.25, .35, .90), (.1, -.9, .3), 1.0, 'R', polo=(.8, -.3, -.9)), pieI=pie(-.01, .03, -.170, 10, -40, 10), parpadoD=.45, parpadoI=.45, cenoD=15, cenoI=15)
    go = con(a, cadera=(-.02, -.130, .200), giro=(12, 30, 0), torso=(14, 26, 4), cabeza=(-2, 0, 0), manoI=mano((-.140, .960, .660), (.10, .97, .10), (.94, .10, .25), 1.0, 'R', polo=(1, -.2, .2)), escudo=(.0, .05, 1.0), manoD=mano((.520, .820, -.140), (.45, .30, -.80), (.1, .7, .5), 1.0, 'R', polo=(.7, -.2, -1)), pieI=pie(.0, 0, .270, 0, -14), pieD=pie(.0, 0, -.030, 36, 24), parpadoD=.10, parpadoI=.10, boca=18, erizar=(.5, .5), viento=2)
    re = con(go, cadera=(-.02, -.120, .165), torso=(9, 20, 3), manoI=mano((-.180, .960, .580), (.10, .97, .10), (.94, .10, .25), 1.0, 'R', polo=(1, -.2, .2)))
    def f(p, t): k = math.exp(-11*max(0, t - G_BOT))*(t > G_BOT); w = math.sin(TAU*14*(t - G_BOT))*k; mas(p, escudo=(.14*w, .10*w, 0), manoI=(0, .012*w, 0, *[0]*14))
    return claves([(0, a), (.18, at), (.245, con(at, cadera=(.02, -.126, -.105))), (G_BOT, go), (.44, re), (.56, re), (.80, con(a, cadera=(0, -.110, .060), pieI=pie(-.01, .04, .060, 0, -26, -6))), (T_BOT, a)], ritmo=.4, suma=f)
class FxBoton:
    def __init__(s, e, R): s.e = e; s.n = R.EJES['Escudo'][0]; s.c = R.EJES['Escudo'][2]
    def __call__(s, t, W, pos):
        n = W['Escudo'] @ s.n; c = pos['Escudo'] + W['Escudo'] @ (s.c - s.e.P['Escudo']) + n*.10; d = estallido(t, G_BOT - .01, c, 1.15, .22, .2, mira=n); u = (t - G_BOT)/.30
        if 0 < u < 1: d['Onda'] = (c + n*.10*u, lleva(Y1, n), np.array([1, (1 - u)*.8, 1])*(.22 + .62*(1 - (1 - u)**2)))
        d.update(polvo(t, G_BOT - .02, V(-.20, .05, .32), 5, 1.0)); return d

T_PAR = .82; G_PAR = .15
def _parada():
    """Desvía el golpe con un quite seco y vuelve a la línea."""
    a = G0(); q = con(a, cadera=(0, -.120, -.095), giro=(-2, -12, 0), torso=(-5, 2, 3), cabeza=(3, -4, 0), manoD=mano((.120, 1.010, .460), (-.52, .78, .35), (-.55, -.45, .55), 1.0, 'R', polo=(.95, -.5, 0)), manoI=mano((-.330, .960, .290), (.15, .95, .20), (.80, -.05, .60), .9, 'R', polo=(1, -.45, -.2)), pieI=pie(-.01, 0, -.200, 14, -46), parpadoD=.55, parpadoI=.55, cenoD=15, cenoI=15); ab = con(q, manoD=mano((.500, 1.050, .430), (.48, .74, .46), (.45, -.55, .55), 1.0, 'R', polo=(.95, -.5, 0)), torso=(-2, -14, -4), cadera=(0, -.110, -.070), parpadoD=.22, parpadoI=.40, cejaD=.12, boca=6)
    return claves([(0, a), (.10, q), (G_PAR, con(q, manoD=mano((.170, 1.030, .470), (-.44, .82, .37), (-.55, -.45, .55), 1.0, 'R', polo=(.95, -.5, 0)))), (.30, ab), (.46, ab), (T_PAR, a)], ritmo=.3)
class FxParada:
    def __init__(s, e): s.e = e; s.x = None
    def __call__(s, t, W, pos):
        x = hoja(s.e, W, pos, .60)
        if t < G_PAR: s.x = None
        elif s.x is None: s.x = x + V(0, 0, .06)
        c = s.x if s.x is not None else x; d = estallido(t, G_PAR, c, .70, .16, .4); az = random.Random(4)
        for i in range(5):
            u = (t - G_PAR)/(.24 + .03*i); v = V(az.uniform(-1, 1), az.uniform(-.2, 1), az.uniform(.1, .8))
            if 0 < u < 1: d[f'Destello{i}'] = (c + uni(v)*(.10 + .55*(1 - (1 - u)**2)) - Y1*.30*u*u, rz(u*5 + i), .75*(1 - u)**.8)
        return d

T_ERI = 1.75; G_ERI = .60
def _erizarse():
    """Se encoge, tiembla… y estalla en púas."""
    a = G0(); en = con(a, cadera=(0, -.200, .0), giro=(8, 0, 0), torso=(30, 0, 0), cabeza=(24, 0, 0), manoD=mano((.330, .800, .370), (-.35, .90, .25), (-.6, -.2, .75), 1.0, 'R'), manoI=mano((-.330, .840, .360), (.35, .85, .35), (.75, .0, .65), .9, 'R'), escudo=(-.3, .2, .95), parpadoD=1, parpadoI=1, cenoD=12, cenoI=12, cejaD=-.05, cejaI=-.05, erizar=(-.60, -.60), pieD=pie(-.02, 0, .080, 0, 14), pieI=pie(.01, 0, -.030, 0, -22), respira=-.6)
    ex = con(a, cadera=(0, .075, 0), giro=(-4, 0, 0), torso=(-12, 0, 0), cabeza=(-14, 0, 0), manoD=mano((.640, 1.180, .060), (.60, .78, -.05), (.4, .2, .9), 1.0, 'R', polo=(.5, -1, 0)), manoI=mano((-.640, 1.160, .060), (.20, .75, .60), (-.85, .45, .20), .1, 'R', polo=(.5, -1, 0)), escudo=(-.75, .35, .55), parpadoD=-.15, parpadoI=-.15, ojo=1.10, boca=27, cenoD=12, cenoI=12, erizar=(1.45, 1.45), pieD=pie(.05, .055, .060, 0, 22, 22), pieI=pie(-.05, .060, .0, 0, -26, 22), respira=1.2, bigoteD=(0, 0, 22), bigoteI=(0, 0, 22))
    ca = con(ex, cadera=(0, -.085, 0), torso=(-2, 0, 0), cabeza=(-5, 0, 0), pieD=pie(.05, 0, .060, 0, 22), pieI=pie(-.05, 0, .0, 0, -26), boca=16, erizar=(1.30, 1.30))
    def f(p, t): k = tramo(t, .20, .56, .08, .03); w = temblor(t, 17, 0, 1, 2); mas(p, cadera=(.007*w[0]*k, .004*w[1]*k, 0), cabeza=(0, 0, 2.0*w[2]*k), erizar=(.10*w[0]*k, .10*w[1]*k)); q = tramo(t, .62, 1.25, .03, .35); mas(p, erizar=(.13*math.sin(TAU*13*t)*q, .13*math.sin(TAU*13*t + 1.4)*q))
    return claves([(0, a), (.24, en), (.53, con(en, cadera=(0, -.215, 0), torso=(33, 0, 0))), (G_ERI, ex), (.70, ex), (.82, ca), (1.10, ca), (T_ERI, a)], ritmo=.3, suma=f)
def fx_erizarse(t, W, pos):
    d = {}; u = (t - G_ERI + .01)/.40; az = random.Random(8)
    for i in range(12):
        a = TAU*(i + az.uniform(-.25, .25))/12; o = uni(V(math.sin(a), az.uniform(-.05, .55), math.cos(a))); k = u*az.uniform(.90, 1.15)
        if 0 < k < 1: d[f'Pua{i}'] = (V(0, .86, 0) + o*(.45 + 2.0*(1 - (1 - k)**1.6)) - Y1*.35*k*k, lleva(V(0, 0, 1), o - Y1*.35*k), 1.25*(1 - ps(k, .75, 1)))
    v = (t - G_ERI)/.38
    if 0 < v < 1: d['Onda'] = (V(0, .55, 0), I3, np.array([1, (1 - v)*1.6, 1])*(.45 + 1.75*(1 - (1 - v)**2)))
    d.update(polvo(t, .80, V(0, .05, .02), 6, 1.2)); return d

YB = .50                                                         # altura del centro de la bola cuando rueda
def bola_en(y, g, e=1.0, x=0.0, z=0.0, aplasta=0.0): return {'Bola': (V(x, y, z), rx(math.radians(g)), e if not aplasta else np.array([1 + aplasta*.5, 1, 1])*e)}
T_HAC, T_ROD, T_SAB = .56, .40, 1.05
OV = lambda b, **k: con(b, **{**dict(cadera=(0, -.040, 0), giro=(26, 0, 0), torso=(40, 0, 0), cabeza=(34, 0, 0), suelta=1.0, manoD=mano((.300, .760, .420), (-.5, .75, .3), (-.6, -.3, .7), 1.0), manoI=mano((-.300, .780, .420), (.4, .8, .4), (.7, -.2, .6), .9), pieD=pie(.0, .200, .170, 0, 8, 20), pieI=pie(0, .200, .150, 0, -8, 20), parpadoD=1, parpadoI=1, erizar=(.8, .9)), **k})
def _hacerse():
    """Salta, se mete para adentro y cae hecho una rueda de púas."""
    a = G0(); ag = con(a, cadera=(0, -.190, -.02), torso=(24, -6, 0), cabeza=(10, 0, 0), manoD=mano((.480, .720, .120), (.2, .4, .9), (0, -.9, .3), 1.0), parpadoD=.6, parpadoI=.6, cenoD=14, cenoI=14); sa = OV(a, raiz=(0, .30, 0), raiz_g=(95, 0, 0)); no = OV(a, raiz=(0, .34, 0), raiz_g=(190, 0, 0), tam=.002)
    return claves([(0, a), (.15, ag), (.29, sa), (.37, no), (T_HAC, no)], atraso={k: 0 for k in ATRASO} | dict(cadera=0))
def fx_hacerse(t, W, pos):
    d = {}
    if t > .285: u = (t - .285)/(T_HAC - .285); k = min(1, (t - .285)/.07); d.update(bola_en(mz(1.10, YB, u*u), 110 + 250*u, .55 + .45*k if k < 1 else 1.0))
    d.update(polvo(t, .13, V(0, .05, 0), 5, .9)); return d
def p_bola(t): return OV(G0(), raiz_g=(0, 0, 0), tam=.002)
def fx_rodar(t, W, pos):
    u = t/T_ROD; d = bola_en(YB + .035*abs(math.sin(TAU*u)), 360*u)
    for i in range(5):
        v = (u + i/5) % 1.0; d[f'Polvo{i}'] = (V(.16*math.sin(i*2.4), .07 + .22*v, -.35 - .85*v), eje_giro(V(.3, 1, .2), i + 2*v), max(.002, .85*math.sin(math.pi*min(1, v*1.15))**.8))
    return d
def _salir(fin=None, T=T_SAB):
    """Frena, se abre en el aire y cae con los brazos abiertos."""
    a = G0() if fin is None else fin; no = OV(a, raiz=(0, .42, 0), raiz_g=(-150, 0, 0), tam=.002); ab = OV(a, raiz=(0, .46, 0), raiz_g=(-60, 0, 0)); es = con(a, raiz=(0, .20, 0), raiz_g=(0, 0, 0), cadera=(0, .02, 0), giro=(-3, 0, 0), torso=(-8, 0, 0), cabeza=(-8, 0, 0), manoD=mano((.640, 1.180, .100), (.55, .82, .10), (.4, .2, .9), 1.0, 'R', polo=(.5, -1, 0)), manoI=mano((-.640, 1.160, .100), (.20, .75, .60), (-.85, .45, .20), .1, 'R', polo=(.5, -1, 0)), escudo=(-.75, .35, .55), pieD=pie(.05, .02, .08, 0, 20, 20), pieI=pie(-.05, .02, .02, 0, -22, 20), erizar=(1.2, 1.2), parpadoD=-.05, parpadoI=-.05, ojo=1.06, boca=20)
    ca = con(es, raiz=(0, 0, 0), cadera=(0, -.165, 0), torso=(8, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.05, 0, .08, 0, 20), pieI=pie(-.05, 0, .02, 0, -24), erizar=(.9, .9), boca=12); ta = con(es, raiz=(0, 0, 0), cadera=(0, -.020, 0), torso=(-9, 0, 0), cabeza=(-11, 0, 0), pieD=pie(.05, 0, .08, 0, 20), pieI=pie(-.05, 0, .02, 0, -24), erizar=(.5, .5), boca=16, parpadoD=.25, parpadoI=.25, cejaD=.2, cejaI=.2)
    return claves([(0, no), (.22, no), (.30, ab), (.42, es), (.52, ca), (.68, ta), (.84, ta), (T, a)], atraso={k: 0 for k in ATRASO} | dict(cadera=0))
def fx_salir(t, W, pos):
    d = {}
    if t < .295: u = t/.295; d.update(bola_en(YB + .62*(1 - (1 - u)**2) - .02*u, 460*u - 60*u*u, 1.0 if t < .235 else 1 - ps(t, .235, .295)))
    d.update(polvo(t, .0, V(0, .05, .25), 3, .9, base=3)); d.update({k: v for k, v in polvo(t, .50, V(0, .05, .02), 3, 1.1).items()}); return d
T_APA = 1.55
def fx_aparecer(t, W, pos):
    d = {}                                                        # cae girando, rebota y ahí se abre
    if t < .17: u = t/.17; d.update(bola_en(mz(3.3, YB, u*u), 300*u, min(1, .3 + u*3)))
    elif t < .795: d.update(fx_salir(t - .50, W, pos) if t > .50 else bola_en(YB + .30*math.sin(math.pi*(t - .17)/.33), 300 + 330*(t - .17)/.33))
    d.update(polvo(t, .165, V(0, .05, 0), 6, 1.25) if t < .60 else polvo(t, 1.00, V(0, .05, .02), 5, 1.0)); return d
def _aparecer(): f = _salir(P0(), 1.05); return lambda t: f(max(0.0, t - .50))

T_LAN = 1.25; G_LAN = .50
def _lanzar():
    """Saca tres alfileres del tomate y los tira en abanico."""
    a = G0(); sa = con(a, manoI=mano((-.310, .755, .400), (.70, .30, .45), (.10, -.97, .15), .30, 'R', polo=(1, .1, -.3)), escudo=(-.85, .10, .50), cabeza=(15, -12, 0), mirada=(-6, -6), torso=(9, -6, -3)); s2 = con(sa, manoI=mano((-.310, .755, .400), (.70, .30, .45), (.10, -.97, .15), .85, 'R', polo=(1, .1, -.3)))
    at = con(a, cadera=(0, -.110, -.070), giro=(3, -34, 0), torso=(0, -30, -3), cabeza=(-2, 0, 0), manoI=mano((-.560, 1.200, -.200), (.40, .55, .70), (-.15, .75, -.62), .85, 'R', polo=(.8, -.3, -.6)), escudo=(-.9, .2, .1), parpadoD=.44, parpadoI=.18, cenoD=12, cenoI=12); ti = con(a, cadera=(0, -.125, .130), giro=(9, 22, 0), torso=(14, 24, 3), manoI=mano((-.130, 1.050, .620), (.55, .75, -.30), (.05, .10, 1), .05, 'R', polo=(.9, -.6, 0)), escudo=(-.95, .0, -.1), manoD=mano((.520, .840, -.060), (.45, .30, -.80), (.1, .7, .5), 1.0, 'R', polo=(.7, -.2, -1)), pieI=pie(.0, 0, .130, 0, -20), pieD=pie(-.01, 0, .040, 24, 14), boca=14); fo = con(ti, manoI=mano((.020, .860, .560), (.75, .50, -.30), (.30, -.50, .80), .15, 'R', polo=(.9, -.4, 0)), torso=(18, 30, 4))
    return claves([(0, a), (.17, sa), (.22, s2), (.37, at), (.42, at), (G_LAN, ti), (.60, fo), (.72, fo), (T_LAN, a)], atraso=dict(manoI=0), ritmo=.5)
class FxLanzar:
    def __init__(s, e): s.e = e; s.x = None
    def __call__(s, t, W, pos):
        m_ = s.e.ma['I']; g = pos['ManoI'] + W['ManoI'] @ (m_['d']*.16 + m_['n']*.05); d = {}
        if t < .20: s.x = None; return d
        for i, a in enumerate((-13, 0, 13)):
            if t < G_LAN: o = W['ManoI'] @ uni(m_['s'] + m_['d']*(a/26)); d[f'Alfiler{i}'] = (g + o*.12, lleva(V(0, 0, 1), o), .72*ps(t, .20, .24)); continue
            if s.x is None: s.x = g + V(0, .02, .05)
            u = (t - G_LAN)/.36; o = uni(V(math.sin(math.radians(a)), -.10, math.cos(math.radians(a))))
            if u < 1: d[f'Alfiler{i}'] = (s.x + o*(.25 + 3.4*u), lleva(V(0, 0, 1), o) @ rz(8*u), .80*(1 - ps(u, .85, 1)))
        d.update(brillo(t, G_LAN - .01, g + V(0, .02, .12), 0, .9, .20)); return d

T_OLE = 1.35
def _ole():
    """Esquiva con una pirueta: gira en la punta de una bota, la capa se abre sola, zapatazo y pose. ¡Olé!"""
    a = G0(); en = con(a, raiz_g=(0, -34, 0), cadera=(-.02, -.135, 0), torso=(8, -16, -4), cabeza=(4, 24, 0), manoD=mano((.420, .820, .360), (.55, .30, .75), (.2, -.8, .5), 1.0, polo=(.9, -.4, -.3)), manoI=mano((-.330, .820, .330), (.2, .9, .3), (.7, .0, .7), .9), parpadoD=.35, parpadoI=.35)
    ar = lambda g, x, y=.050: con(a, raiz=(x, 0, 0), raiz_g=(0, g, 0), cadera=(.06, y, 0), giro=(-2, 0, 3), torso=(-7, 0, 5), cabeza=(-6, 12, -3), manoD=mano((.330, 1.400, .160), (-.12, .98, -.10), (.1, .1, .98), 1.0, 'T', polo=(1, -.4, 0)), manoI=CADERA_I, escudo=(-.62, .10, .78), pieD=pie(-.190, .0, -.010, 44, 4), pieI=pie(.150, .230, .060, 0, -30, 26), parpadoD=.55, parpadoI=.55, cejaD=.18, cejaI=.18, cenoD=0, cenoI=0, boca=6, erizar=(.5, .4))
    za = con(a, raiz=(.20, 0, 0), raiz_g=(0, 366, 0), cadera=(.0, -.050, .01), giro=(-4, 0, -4), torso=(-13, -6, -7), cabeza=(-10, -10, 8), manoD=mano((.360, 1.360, .150), (-.62, .76, .10), (.2, .1, .95), 1.0, 'T', polo=(1, -.4, 0)), manoI=CADERA_I, escudo=(-.62, .10, .78), pieD=pie(.030, 0, .060, 0, 24), pieI=pie(-.040, 0, -.050, 0, -34), parpadoD=.70, parpadoI=.70, cejaD=.26, cejaI=.26, cenoD=-3, cenoI=-3, boca=21, erizar=(.3, .3)); z2 = con(za, cadera=(0, -.022, .01), torso=(-14, -6, -8), boca=17)
    vu = con(a, raiz=(.09, .0, 0), raiz_g=(0, 360, 0), cadera=(0, -.045, 0), pieD=pie(-.030, .055, .110, 0, 8, 6), pieI=pie(-.010, .060, -.090, 0, -40, 8))
    return claves([(0, a), (.14, en), (.24, ar(38, .05, .02)), (.38, ar(178, .11)), (.52, ar(312, .17)), (.62, za), (.68, con(za, cadera=(0, -.075, .01))), (.80, z2), (1.02, z2), (1.18, vu), (T_OLE, con(a, raiz_g=(0, 360, 0)))], atraso={k: 0 for k in ('manoD', 'manoI', 'cadera', 'giro', 'cabeza')})
def fx_ole(t, W, pos): return junta(polvo(t, .20, V(0, .05, 0), 3, .8), polvo(t, .625, V(.12, .05, 0), 3, 1.0, base=3), brillo(t, .74, hoja(E_['e'], W, pos, 1.0), 0, 1.6, .40))


# ------------------------------------------------------------------------------ recibir
T_IMP = .52
def _impacto():
    a = G0(); g = con(a, cadera=(0, -.085, -.120), giro=(-9, -8, 0), torso=(-12, 4, 6), cabeza=(-22, 10, 8), parpadoD=.94, parpadoI=.94, cenoD=-14, cenoI=-14, cejaD=.1, cejaI=.1, boca=20, manoD=mano((.500, 1.000, .360), (.15, .80, .55), (.2, -.5, .7), 1.0, 'R'), manoI=mano((-.460, .990, .260), (.35, .75, .45), (-.10, .35, .85), .6, 'R'), pieI=pie(-.02, 0, -.210, 8, -46), erizar=(.9, .8), bigoteD=(0, 0, -14), bigoteI=(0, 0, -14))
    return claves([(0, a), (.07, g), (.15, con(g, cadera=(0, -.080, -.135))), (.32, con(a, cadera=(0, -.110, -.040), torso=(13, -10, 0), parpadoD=.5, parpadoI=.5)), (T_IMP, a)], ritmo=.4)
class FxGolpe:
    """Chispazo, y un par de barbas de la pluma que se sueltan."""
    def __init__(s, t0, n, sem, cae=(), fuerte=1.0): s.t0, s.n, s.cae, s.f, az = t0, n, cae, fuerte, random.Random(sem); s.v = [(V(az.uniform(-1, 1)*.9, az.uniform(1.2, 2.2), az.uniform(-1.2, .2)), az.uniform(0, 6), az.uniform(3, 5)) for _ in range(n)]; s.x = None
    def __call__(s, t, W, pos):
        d = estallido(t, s.t0 - .045, V(.02, 1.18, .72), .78*s.f, .18, .5)
        if t < s.t0: s.x = pos['Pluma2'].copy()
        for i, (v, f, w) in enumerate(s.v):
            u = (t - s.t0)/(.42 + .10*i)
            if 0 < u < 1 and s.x is not None: d[f'Barba{i}'] = (s.x + v*u*(1 - .35*u)*.55 - Y1*.35*u*u, eje_giro(V(.4, 1, .3), f + w*u) @ rz(math.sin(6*u)), 1 - ps(u, .7, 1))
        for tc, c, n, b in s.cae: d.update({k: v for k, v in polvo(t, tc, V(*c), n, 1.15, base=b).items() if int(k[5:]) < 6})
        return d

ACOSTADO = dict(cadera=(0, -.150, -.300), giro=(-86, 0, 0), torso=(4, 0, 0))
T_FUE = 2.05
def _impacto_fuerte():
    """Cae de espaldas y queda clavado en sus propias púas: patalea hasta que se hamaca y salta de pie."""
    a = G0(); g = con(a, cadera=(0, .060, -.220), giro=(-28, 0, 0), torso=(-10, 0, 0), cabeza=(-18, 6, 6), parpadoD=1, parpadoI=1, cenoD=-14, cenoI=-14, cejaD=.12, cejaI=.12, boca=26, manoD=mano((.600, 1.050, .330), (.4, .75, .5), (.3, .2, .9), 1), manoI=mano((-.600, 1.050, .330), (.4, .7, .5), (-.3, .3, .9), .1), escudo=(-.8, .4, .4), pieD=pie(.04, .10, .06, 0, 12, -24), pieI=pie(-.04, .13, .08, 0, -12, -28), erizar=(1.1, 1.0), viento=-3)
    pa = lambda s_, y=0.0, gg=0.0: con(a, cadera=(0, -.150 + y, -.300), giro=(-86 + gg, 0, 0), torso=(6, 0, 0), cabeza=(-22, 0, 7*s_), suelta=.55, parpadoD=.05, parpadoI=.05, ojo=1.06, cejaD=.22, cejaI=.22, cenoD=-10, cenoI=-10, boca=13, manoD=mano((.640, 1.020 + .10*s_, .260), (.45, .60, .65), (.35, .20, .90), 1.0, polo=(.6, -.7, -.3)), manoI=mano((-.640, 1.020 - .10*s_, .260), (.40, .60, .65), (-.35, .20, .90), .1, polo=(.6, -.7, -.3)), escudo=(-.6, .7, .3), pieD=pie(.05, .10 + .08*s_, .17 - .03*s_, 0, 16, -20 + 24*s_, 0, 1.0), pieI=pie(-.05, .10 - .08*s_, .17 + .03*s_, 0, -16, -20 - 24*s_, 0, 1.0), erizar=(.6, .35))
    re = con(pa(0), cadera=(0, -.090, -.380), giro=(-124, 0, 0), torso=(28, 0, 0), cabeza=(20, 0, 0), pieD=pie(.02, .30, .26, 0, 10, 10, 0, 1.0), pieI=pie(-.02, .30, .26, 0, -10, 10, 0, 1.0), cenoD=8, cenoI=8, parpadoD=.6, parpadoI=.6, boca=4); sa = con(a, cadera=(0, .200, -.110), giro=(-16, 0, 0), torso=(16, 0, 0), cabeza=(-4, 0, 0), manoD=mano((.600, 1.080, .200), (.4, .85, .3), (.3, .2, .9), 1), manoI=mano((-.600, 1.080, .200), (.3, .75, .5), (-.5, .4, .7), .1), escudo=(-.8, .3, .5), pieD=pie(.04, .17, .10, 0, 16, -8), pieI=pie(-.04, .17, .02, 0, -20, 6), erizar=(.9, .8), boca=14); ca = con(a, cadera=(0, -.190, -.02), torso=(20, -8, 0), cabeza=(4, 0, 0), erizar=(.6, .5))
    def f(p, t): k = tramo(t, .42, 1.34, .08, .08); w = math.sin(TAU*2.9*(t - .42)); q = np.array(pa(w)['pieD']) - np.array(pa(0)['pieD']); mas(p, pieD=q*k, pieI=(np.array(pa(w)['pieI']) - np.array(pa(0)['pieI']))*k, manoD=(np.array(pa(w)['manoD']) - np.array(pa(0)['manoD']))*k, manoI=(np.array(pa(w)['manoI']) - np.array(pa(0)['manoI']))*k, cabeza=(0, 14*math.sin(TAU*1.45*(t - .42))*k, 6*w*k), giro=(5*math.sin(TAU*1.45*(t - .42))*k, 0, 4*w*k))
    return claves([(0, a), (.08, g), (.19, con(g, cadera=(0, .055, -.330), giro=(-60, 0, 0))), (.32, pa(0, -.01)), (.40, pa(0, .045, 6)), (.48, pa(0)), (1.30, pa(0)), (1.50, re), (1.56, re), (1.72, sa), (1.84, ca), (T_FUE, a)], atraso={k: 0 for k in ('cadera', 'giro')}, ritmo=.4, suma=f)

T_ATU = 1.90
def p_aturdido(t):
    """Se bambolea bizco, con la espada arrastrando, y le dan vueltas las estrellas."""
    T = T_ATU; w, v = seno(t, T), math.cos(TAU*t/T); p = con(P0(), cadera=(.052*w, -.075 - .014*math.cos(2*TAU*t/T), .022*v), giro=(5 + 3*v, 0, 7*w), torso=(13 + 6*v, 6*w, 9*w), cabeza=(8 + 9*v, 10*w, 15*seno(t, T, -.12)), parpadoD=.20, parpadoI=.48, cenoD=-10, cenoI=-6, cejaD=.20, cejaI=.05, boca=12 + 3*w, manoD=mano((.500, .680, .200), (.20, -.52, .83), (.10, -.80, -.50), .95, polo=(.8, .1, -.8)), manoI=mano((-.500, .650, .190), (.55, .25, .75), (.05, -.97, .20), .25, polo=(.8, .1, -.8)), escudo=(-.80, -.10, .55), pieD=pie(.05, 0, .06, 0, 22), pieI=pie(-.06, 0, -.03, 0, -26), hombroD=(-8, 0), hombroI=(-8, 0), erizar=(-.35, -.35), bigoteD=(0, 0, -12), bigoteI=(0, 0, -12))
    mas(p, mirada=(7.5*math.cos(TAU*2*t/T), 7.5*math.sin(TAU*2*t/T)), respira=.3*seno(t, T/2)); return p
def fx_aturdido(t, W, pos):
    d = {}; c = pos['Cabeza'] + W['Cabeza'] @ V(0, .74, .02)
    for i in range(3): a = TAU*(t/T_ATU + i/3); d[f'Estrella{i}'] = (c + V(math.cos(a)*.50, .06*math.sin(2*a) + .04, math.sin(a)*.46), ry(-2*a + 1.2) @ rz(.3*math.sin(3*a)), 1.15)
    return d

T_VIC = 4.4; FIRMA_T = ((.62, .78), (.92, 1.04), (1.16, 1.26), (1.38, 1.52))
def _victoria():
    """Un molinete, firma el aire con una E de cuatro tajos y se atusa el bigote mientras brilla."""
    a = P0(); R = E_['R']; ap = lambda Q: uni(np.array(Q) - V(.36, 1.04, .10)); h = lambda Q: (Q[0] - .86)/.30; T_ = lambda Q, **k: con(GU(), manoD=punta_en(Q, ap(Q), (.05, -1, .1)), giro=(4, 6, 0), torso=(4 - 12*(Q[1] - 1.25), 10 + 7*h(Q), 0), cadera=(.03*h(Q), -.050 + .05*(Q[1] - 1.25), .02), cabeza=(-10*(Q[1] - 1.25), 22 + 7*h(Q), 0), mirada=(4 + 4*h(Q), 8*(Q[1] - 1.25)), parpadoD=.18, parpadoI=.18, cenoD=9, cenoI=9, boca=6, manoI=CADERA_I, escudo=(-.62, .10, .78), **k)
    ma = con(a, arma=0, manoD=mano((.400, 1.130, .420), (-.10, .90, .42), (.0, -.5, .85), 1.0, 'R', polo=(.9, -.6, 0)), cabeza=(-6, 6, 0), torso=(-4, -8, 0)); K = [(0, a), (.24, ma), (.46, con(ma, arma=360.0)), (.47, con(ma, arma=0.0))]
    for (p0, p1, _), (t0, t1) in zip(R.E_FIRMA, FIRMA_T): K += [(t0, T_(p0)), (t1, T_(p1))]
    of = con(a, manoD=mano((.650, .960, .140), (.80, .52, .30), (.4, -.4, .8), 1.0, 'R', polo=(.8, -.6, -.2)), torso=(-6, -12, 3), cabeza=(-8, 8, 4), parpadoD=.3, parpadoI=.3, cejaD=.2, cejaI=.05); mo = con(a, manoI=pinza((-.300, 1.440, .500), (.70, .20, -.55), (.42, .74, .52), 'C', .60, (1, -.45, .1)), escudo=(-1, -.1, -.15), cabeza=(-9, 7, -6), parpadoD=.55, parpadoI=.60, cejaD=.18, cejaI=.02, mirada=(5, 0)); al = con(a, cadera=(0, .010, 0), torso=(-9, -6, 0), cabeza=(-13, 6, 4), manoD=mano((.420, 1.330, .180), (.08, .99, .08), (.2, .1, .95), 1.0, 'R', polo=(.9, -.4, 0)), parpadoD=.9, parpadoI=.9, boca=17, cejaD=.2, cejaI=.2, bigoteD=(0, 0, 10), bigoteI=(0, 0, 10))
    K += [(1.72, of), (1.94, of), (2.24, mo), (2.98, mo), (3.22, con(a, cadera=(0, -.060, 0), torso=(8, 0, 0))), (3.44, al), (3.94, con(al, cadera=(0, .014, 0))), (T_VIC, a)]
    def f(p, t): k = tramo(t, 2.26, 2.92, .1, .1); w = TAU*2.7*t; mas(p, manoI=(.028*k*math.cos(w), .028*k*math.sin(w), 0, *[0]*14), bigoteI=(0, 6*k*math.cos(w), 11*k*math.sin(w) + 5*k)); j = tramo(t, 2.35, 2.90, .06, .08); mas(p, cejaD=.13*abs(math.sin(TAU*2.4*t))*j, cejaI=.13*abs(math.sin(TAU*2.4*t))*j); p['feliz'] = np.array([ps(t, 3.34, 3.39)*(1 - ps(t, 4.0, 4.05))])
    c = claves(K, atraso={k: 0 for k in ('manoD', 'manoI', 'cabeza', 'torso', 'cadera', 'giro', 'arma')}, suma=f)
    def g(t):
        p = c(t); p['arma'] = np.array([360*suave((t - .24)/.22) % 360.0 if .24 < t < .46 else 0.0]); return p
    return g
class FxVictoria:
    def __init__(s, e): s.e = e
    def __call__(s, t, W, pos):
        d = {}; R = E_['R']; sale = 3.02; PU = R.puntadas()
        for i, (tz, u, a, b) in enumerate(PU):
            t0, t1 = FIRMA_T[tz]; tk = mz(t0, t1, u); q = 1 - ps(t, sale + .045*i, sale + .16 + .045*i); c = (a + b)/2
            if t > tk and q > .01: k = min(1, (t - tk)/.05); e = k*(1 + .55*math.exp(-13*(t - tk))*math.cos(TAU*4.5*(t - tk)))*(1 + .05*math.sin(TAU*1.6*t - i*.5)); d[f'Firma{i}'] = (c, I3, max(.002, e*q))
            if i % 3 == 0: d.update(brillo(t, sale + .10 + .045*i, c, i//3, 1.3, .36))
        d.update(brillo(t, 1.60, R.E_FIRMA[3][1] + V(.05, .03, .02), 4, 2.0, .50) if t < 2.5 else brillo(t, 3.46, hoja(s.e, W, pos, 1.0), 4, 2.0, .50)); return d

T_MUE = 3.9
def _muerte():
    """Muere como en el teatro: la aguja sale volando, mano al pecho, mano a la frente, y se desploma tieso sobre las púas."""
    a = G0(); g = con(a, cadera=(0, .020, -.120), giro=(-12, 0, 0), torso=(-14, 0, 0), cabeza=(-24, 0, 0), parpadoD=-.15, parpadoI=-.15, ojo=1.14, cejaD=.32, cejaI=.32, cenoD=-8, cenoI=-8, boca=26, manoD=mano((.600, 1.180, .300), (.2, .9, .4), (.3, .2, .9), .3), manoI=mano((-.600, 1.060, .260), (.4, .7, .5), (-.4, .5, .7), .0), escudo=(-.8, .3, .5), pieD=pie(.0, 0, .100, 0, 10), pieI=pie(-.02, 0, -.080, 10, -30), erizar=(1.1, 1.0))
    PE = mano((-.090, .940, .420), (.35, .85, .30), (.93, .15, .10), .30, polo=(1, -.2, -.1)); FR = mano((.170, 1.585, .420), (.10, .35, -.92), (-.80, .55, .15), .10, 'C', polo=(1, .1, .1))
    t1 = con(a, raiz=(.05, 0, -.03), raiz_g=(0, 12, 0), cadera=(.03, -.030, -.02), giro=(-3, 0, -5), torso=(-8, 4, -8), cabeza=(-14, 8, -12), manoI=PE, escudo=(-.6, .2, .75), manoD=FR, parpadoD=.72, parpadoI=.72, cenoD=-15, cenoI=-15, cejaD=.16, cejaI=.16, boca=12, pieD=pie(.02, 0, .07, 0, 20), pieI=pie(-.02, 0, -.06, 18, -24), erizar=(-.3, -.3)); t2 = con(t1, raiz=(-.06, 0, -.10), raiz_g=(0, -14, 0), cadera=(-.04, -.050, 0), giro=(-2, 0, 6), torso=(-6, -4, 9), cabeza=(-10, -8, 14), pieD=pie(.02, 0, .02, 20, 20), pieI=pie(-.02, 0, .02, 0, -24), boca=18); t3 = con(t1, raiz=(0, 0, -.12), raiz_g=(0, 0, 0), cadera=(0, .005, -.05), giro=(-10, 0, 0), torso=(-14, 0, 0), cabeza=(-24, 0, 0), boca=22, parpadoD=.9, parpadoI=.9, pieD=pie(.02, 0, .06, 14, 14), pieI=pie(-.02, 0, .05, 14, -18))
    cy = con(t3, cadera=(0, .010, -.200), giro=(-52, 0, 0), torso=(-6, 0, 0), cabeza=(-20, 0, 0), suelta=.6, pieD=pie(.02, .05, .10, 0, 12, -36), pieI=pie(-.02, .06, .10, 0, -14, -36))
    su_ = con(a, raiz=(0, 0, -.12), cadera=(0, -.150, -.300), giro=(-88, 0, 0), torso=(-2, 0, 0), cabeza=(4, 0, 0), suelta=1.0, parpadoD=.92, parpadoI=.92, cejaD=.12, cejaI=.12, cenoD=-12, cenoI=-12, equis=1.0, boca=17, manoI=PE, escudo=(-.3, .9, .3), manoD=mano((.660, .960, .060), (.3, .3, .9), (.90, .25, .15), .15, polo=(.5, -.6, -.5)), pieD=pie(.05, .01, .06, 0, 20, 14, 0, 1.0), pieI=pie(-.05, .01, .06, 0, -22, 14, 0, 1.0), erizar=(-.2, -.1), bigoteD=(0, 0, -16), bigoteI=(0, 0, -16)); reb = con(su_, cadera=(0, -.075, -.300), giro=(-82, 0, 0), pieD=pie(.05, .06, .08, 0, 20, 0, 0, 1.0), pieI=pie(-.05, .06, .08, 0, -22, 0, 0, 1.0)); fin = con(su_, cabeza=(8, 26, -20), pieD=pie(.07, -.02, .04, 0, 30, 20, 0, 1.0), pieI=pie(-.07, -.02, .04, 0, -32, 20, 0, 1.0), manoI=mano((-.330, .840, .330), (.4, .7, .5), (.6, .1, .8), .25), escudo=(-.35, .9, .2))
    def f(p, t):
        p['equis'] = np.array([ps(t, 1.40, 1.45)]); k = campana(t, 2.42, .12) + campana(t, 2.66, .10); mas(p, pieD=(0, .03*k, 0, 0, 0, -26*k, 0, 0)); q = tramo(t, .55, 1.15, .1, .1); mas(p, cabeza=(0, 0, 2*math.sin(TAU*5*t)*q), boca=4*math.sin(TAU*5*t)*q)
    return claves([(0, a), (.09, g), (.20, g), (.50, t1), (.62, t1), (.88, t2), (1.0, t2), (1.18, t3), (1.32, cy), (1.42, su_), (1.53, reb), (1.64, su_), (2.95, su_), (3.25, fin), (T_MUE, fin)], ritmo=.3, suma=f)
class FxMuerte:
    """La aguja sube girando y cae clavada al lado; el dedal rebota y rueda; una barba de la pluma baja flotando."""
    CLAVO = V(.86, .0, -.62)
    def __init__(s, e): s.e = e; s.a = s.d = s.b = None
    def __call__(s, t, W, pos):
        d = estallido(t, .05, V(.02, 1.22, .74), 1.0, .20); e = s.e; ax = e.ma['D']['a']; Lp = 1.42
        if t < .14: s.a = s.d = s.b = None; return d
        if s.a is None: s.a = (pos['Aguja'].copy(), W['Aguja'].copy())
        T0, T1 = .14, 1.98; ej = V(-.16, -1, .10); Rf = lleva(ax, uni(ej)); u = (t - T0)/(T1 - T0)
        if u < 1: xf = s.CLAVO - uni(ej)*(Lp - .20); x = mz(s.a[0], xf, u) + Y1*4*2.35*u*(1 - u); R = eje_giro(V(1, 0, .25), -TAU*3*(1 - u)**1.15*1.0) @ mezcla_giro(s.a[1], Rf, suave(min(1, u*1.6)))
        else: k = math.exp(-5.5*(t - T1)); w = .16*k*math.sin(TAU*9*(t - T1)); xf = s.CLAVO - uni(ej)*(Lp - .20); R0 = eje_giro(V(0, 0, 1), w); x = s.CLAVO + R0 @ (xf - s.CLAVO); R = R0 @ Rf
        d['Aguja'] = (x, R, 1.0); d.update(estallido(t, T1, s.CLAVO + V(0, .10, .06), .55, .16)); d.update({k_: v for k_, v in polvo(t, T1, s.CLAVO + V(0, .05, 0), 3, .7).items()})
        if t > 1.42:
            if s.d is None: s.d = Vuela(t, V(-1.75, 5.0, 2.15), V(9, 2, 6), .255, .40, piso_R=ry(-.7) @ rx(math.pi/2 + .10)); s.b = pos['Pluma3'].copy()
            x, R = s.d(t, pos['Dedal'], W['Dedal']); d['Dedal'] = (x, R, 1.0); v = min(1.0, (t - 1.42)/2.2); fi = s.b*V(1, 0, 1) + V(.45, .02, .95); oz = math.sin(TAU*1.5*v)*(1 - v)
            d['Barba0'] = (mz(s.b, fi, v) + V(.34*oz, .30*math.sin(math.pi*v), .10*oz), eje_giro(V(.2, 1, .1), 2.4*v) @ rz(.8*oz) @ rx(.5*math.cos(TAU*1.5*v)*(1 - v)), min(1, v*8))
        d.update({k_: v for k_, v in polvo(t, 1.405, V(0, .06, -.62), 3, 1.25, base=3).items()}); return d
FIN = {}
T_DER = 2.6
def p_derrotado(t):
    """Tirado, apenas respira."""
    p = FIN['pose'](T_MUE - 1e-4); b = aire(t, T_DER); mas(p, respira=b*.9, boca=3*b, bigoteD=(0, 0, 5*b), bigoteI=(0, 0, 5*b)); return p
def fx_derrotado(t, W, pos): return FIN['fx']


# ------------------------------------------------------------------------------ estelas: salen del recorrido de verdad de la hoja
ESTELAS = {}
def estela(m, e, ine, nom, f, t0, t1, bordes, K, ancho, mat='Tajo', dura=.13, monta=.62, barre=.55):
    """Corre el clip, junta por dónde pasó la punta entre t0 y t1 y la borda con K puntadas con punta que se montan una sobre otra: juntas son
    una medialuna; al apagarse, cada una se afina hasta quedar en hebra. bordes(W, pos) -> (filo, adentro). Cada puntada se modela en su propio
    marco (x adentro, y grosor, z a lo largo) para poder adelgazarla sin acortarla."""
    ine.reinicia(); dt = 1/240; pts = []
    for i in range(120): ine.paso(f(0.0), dt)
    for i in range(int(round(t1/dt)) + 1):
        o, W, pos = ine.paso(f(i*dt), dt)
        if i*dt >= t0 - 1e-6: pts.append((i*dt, *(q.copy() for q in bordes(W, pos))))
    S = np.concatenate([[0], np.cumsum([np.linalg.norm(b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])])]); S /= S[-1]; tt = np.array([q[0] for q in pts]); A = np.array([q[1] for q in pts]); B = np.array([q[2] for q in pts])
    en = lambda M, u: np.array([np.interp(u, S, M[:, k]) for k in range(3)]); pf = lambda u: max(.05, math.sin(math.pi*min(1, u**.80))**.75); L = []
    def marco(u): p, q = en(A, u), en(B, u); d = uni(en(A, min(1, u + .02)) - en(A, max(0, u - .02))); ad = uni(q - p - d*np.dot(q - p, d)); return p, d, ad, np.linalg.norm(q - p)
    for i in range(K):
        u0, u1 = max(0, (i - monta)/K), min(1, (i + 1 + monta)/K); um = (u0 + u1)/2; p, d, ad, w = marco(um); c = p + ad*w*ancho*pf(um)*.25; F = np.array([ad, np.cross(d, ad), d]).T; n = f'{nom}{i}'; m.pieza(n, c, e.raiz, .002)
        for an, gr, mt in ((1.0, .012, mat), (.24, .020, 'Brillo')):
            sec = []
            for k in range(9):
                s = k/8; p, d, ad, w = marco(mz(u0, u1, s)); g = max(.02, math.sin(math.pi*s**.85))**.80; w = w*ancho*pf(um)*g*an; nn = np.cross(d, ad); fi = p + ad*(1 - g)*w*.4
                sec.append(c + (np.array([fi - ad*.02*g, fi + ad*w*.30 - d*w*barre*.2 + nn*gr*g, fi + ad*w - d*w*barre, fi + ad*w*.30 - d*w*barre*.2 - nn*gr*g]) - c) @ F)
            m.loft(sec, V(1, 1, 1), mt, jit=0, jit_p=0)
        L.append((n, c, F, float(np.interp((i + .5)/K, S, tt)), float(np.interp(min(1, (i + 1)/K), S, tt))))
    def fx(t):
        d = {}
        for n, c, F, tm, tf in L:
            u = (t - tm)/(tf - tm + dura)
            if 0 < u < 1: k = max(0, (t - tf - .015)/(dura - .015)); g = min(1, (t - tm)/.018 + .3); d[n] = (c, F, np.array([g*max(.02, 1 - k**1.15), g*max(.10, 1 - k**2), g**.5*(1 - .40*k**2)]))
        return d
    ESTELAS[nom] = fx
def fx_tajo(t, W, pos): return junta(ESTELAS['EstelaA'](t), ESTELAS['EstelaB'](t), estallido(t, G_TA1 + .005, V(-.05, 1.02, 1.55), .85, .21, .1), estallido(t, G_TA2 + .01, V(.05, 1.10, 1.55), .85, .21, .7), polvo(t, G_TA1 - .02, V(.17, .05, .32), 4, .8))
def fx_giro(t, W, pos): return junta(ESTELAS['Vuelta'](t), {k: v for k, v in polvo(t, .42, V(0, .05, 0), 6, 1.0, .46, abre=.80).items()})
def estelas(m, e, ine):
    ta = _tajo(); filo = lambda W, pos: (hoja(e, W, pos, 1.0), hoja(e, W, pos, .28)); estela(m, e, ine, 'EstelaA', ta, .345, .480, filo, 9, .50, dura=.16); estela(m, e, ine, 'EstelaB', ta, .640, .800, filo, 9, .50, dura=.16); estela(m, e, ine, 'Vuelta', _girar(), .385, .845, lambda W, pos: (hoja(e, W, pos, 1.0), hoja(e, W, pos, .30)), 16, .42, dura=.17)


# ------------------------------------------------------------------------------ todo junto
def clips(e, R):
    """nombre, segundos, pose, efectos, cuadros por segundo, de dónde sale y adónde vuelve (I = Idle, G = Guardia, - = suelto)"""
    mu = _muerte(); FIN['pose'] = mu
    return [('Idle_loop', T_IDLE, p_idle, None, 30, '--'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '--'), ('Vigilar_loop', T_VIG, p_vigilar, None, 30, '--'), ('Caminar_loop', T_CAM, p_caminar, None, 60, '--'), ('Correr_loop', T_COR, p_correr, None, 60, '--'),
            ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 30, 'IG'), ('Saludo', T_SAL, _saludo(), FxSaludo(e), 30, 'II'), ('Atusar_bigote', T_ATU_B, _atusar(), fx_atusar, 30, 'II'), ('Pulir_aguja', T_PUL, _pulir(), FxPulir(e), 30, 'II'), ('Zurcir_capa', T_ZUR, _zurcir(), fx_zurcir, 30, 'II'), ('Practicar', T_PRA, _practicar(), fx_practicar, 60, 'II'),
            ('Estocada', T_EST, _estocada(), FxEstocada(e, [(G_EST, 1.0)]), 60, 'GG'), ('Triple_estocada', T_TRI, _triple(), FxEstocada(e, [(G_TR1, .7), (G_TR2, .7), (G_TR3, 1.1)]), 60, 'GG'), ('Tajo_doble', T_TAJ, _tajo(), fx_tajo, 60, 'GG'), ('Giro_de_capa', T_GIR, _girar(), fx_giro, 60, 'GG'), ('Golpe_de_boton', T_BOT, _boton(), FxBoton(e, R), 60, 'GG'), ('Parada', T_PAR, _parada(), FxParada(e), 60, 'GG'),
            ('Erizarse', T_ERI, _erizarse(), fx_erizarse, 60, 'GG'), ('Hacerse_bola', T_HAC, _hacerse(), fx_hacerse, 60, 'G-'), ('Rodar_loop', T_ROD, p_bola, fx_rodar, 60, '--'), ('Salir_de_bola', T_SAB, _salir(), fx_salir, 60, '-G'), ('Lanzar_alfileres', T_LAN, _lanzar(), FxLanzar(e), 60, 'GG'), ('Ole', T_OLE, _ole(), fx_ole, 60, 'GG'),
            ('Impacto', T_IMP, _impacto(), FxGolpe(.05, 1, 12), 60, 'GG'), ('Impacto_fuerte', T_FUE, _impacto_fuerte(), FxGolpe(.07, 3, 14, [(.30, (0, .06, -.55), 6, 0)], 1.25), 30, 'GG'), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '--'),
            ('Victoria', T_VIC, _victoria(), FxVictoria(e), 60, 'II'), ('Muerte', T_MUE, mu, FxMuerte(e), 60, 'G-'), ('Derrotado_loop', T_DER, p_derrotado, fx_derrotado, 30, '--'), ('Aparecer', T_APA, _aparecer(), fx_aparecer, 60, '-I')]

def esqueleto(m, R):
    e = Bipedo(m, R.NOMBRE, R.EJES_MANO, R.EJE_OJO, R.EJES['Aguja'][0], None, centro=(0, .78, 0), extras=extras(R)); a = e.ma['D']['a']; V_ = np.concatenate([f[0] for f in m.piezas['Aguja']['caras']]) - e.P['ManoD']; e.punta = V_[np.argmax(V_ @ a)]; e.toma = None; E_.update(e=e, R=R)
    o, W, pos = e.resolver(con(P0(), **TOMA())); e.toma = (W['ManoI'].T @ W['Dedal'], W['ManoI'].T @ (pos['Dedal'] - pos['ManoI'])); return e

def animar(m, R, escala, solo=None):
    e = esqueleto(m, R)
    if solo is None or {'Tajo_doble', 'Giro_de_capa'} & set(solo): estelas(m, e, inercia(m, e, R)); e = esqueleto(m, R)
    ine = inercia(m, e, R); base = {}
    for n, T, f, fx, fps, va in clips(e, R):
        if solo is not None and n not in solo and n not in ('Idle_loop', 'Guardia_loop') and not (n == 'Muerte' and 'Derrotado_loop' in solo): continue
        z = hornear(m, e, ine, n, T, f, fps, fx, escala, sigue=n == 'Derrotado_loop', sale=base.get(va[0]), llega=base.get(va[1]))
        if n in ('Idle_loop', 'Guardia_loop'): base[n[0]] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in z[0].items() if k in ine.sueltas}
        if n == 'Muerte': FIN['fx'] = {k: v for k, v in fx(T, *ine.ultimo).items()}
    return e

"""Seis ataques más del León del Alba. Cada función devuelve la postura del segundo t (ver leon_alba_clips.py).

    Mordida             se lanza, muerde (.46 s), sacude a la presa y la suelta (1.30 s)
    Coletazo            se enrosca, salta y gira entero: la llama de la cola barre un círculo (golpe .70 s)
    Embestida_carga / Embestida_loop / Embestida_frena     escarba, corre envuelto en fuego y clava las manos
    Lanzas_del_alba     los nueve rayos grandes se sueltan, apuntan y caen de a uno (LANZAS: cuándo sale cada uno y dónde pega)
    Mirada_fulminante   los ojos queman el piso de lado a lado (de 1.00 a 2.05 s; MIRA: dónde pegan)
    Caida_del_sol       se para en dos patas y golpea el piso (1.34 s): cae una columna de luz en el blanco

Los clips no traen desplazamiento: al león lo mueve el juego. Los blancos que usan las lanzas y la mirada son los del video; en el
juego los pone el script.
"""
from leon_alba_clips import *

PARA_JUEGO = False                                  # en el juego la lanza que sale es otra pieza: la de la espalda se esconde hasta que vuelve a crecer
POS_R = dict(FD=.13, FI=-.11, TD=-.20, TI=.12)          # dónde descansa cada zarpa
def arco(t, a, b): k = (t - a)/(b - a); return math.sin(math.pi*k) if 0 < k < 1 else 0.0
def ps(t, a, b): return suave((t - a)/(b - a))
def bajo(t, *k): return curva(k, t)


# ------------------------------------------------------------------------------ mordida
T_MOR, T_MOR_GOLPE, T_MOR_SUELTA = 1.80, .46, 1.30
def p_mordida(t):
    """Mordida: junta el cuerpo, estira el cuello con la boca abierta y cierra. Sacude tres veces con todo el lomo y revolea a la presa."""
    c = lambda *k: curva(k, t); en = ps(t, .54, .66)*(1 - ps(t, 1.04, 1.18)); s = lambda d: math.sin(TAU*4.4*(t - .56 - d))*en; q = dict(POSTURA); rev = lambda d: curva(((1.05, 0), (1.18, 26), (1.34, -36), (1.55, -10), (1.80, 0)), t - d)
    q['FD'] = pata(.02 + .10*ps(t, .24, .42)*(1 - ps(t, 1.42, 1.68)), .26*arco(t, .22, .42) + .18*arco(t, 1.42, 1.68), .13 + .66*(ps(t, .24, .42) - ps(t, 1.42, 1.68)), 0, inclina=36*arco(t, .22, .42) + 30*arco(t, 1.42, 1.68))
    q['FI'] = pata(-.02 - .08*ps(t, .52, .70)*(1 - ps(t, 1.55, 1.75)), .16*arco(t, .52, .70) + .12*arco(t, 1.55, 1.75), -.11 + .44*(ps(t, .52, .70) - ps(t, 1.55, 1.75)), 22*ps(t, .30, .46)*(1 - ps(t, .50, .56)), inclina=28*arco(t, .52, .70))
    q['TD'] = pata(.06, .12*arco(t, .60, .78) + .10*arco(t, 1.48, 1.70), -.20 + .42*(ps(t, .60, .78) - ps(t, 1.48, 1.70)), 8 + 24*ps(t, .28, .46)*(1 - ps(t, .58, .64)), inclina=22*arco(t, .60, .78)); q['TI'] = pata(-.06, 0, .12, 18*ps(t, .30, .46)*(1 - ps(t, 1.35, 1.6)))
    return con(patas=q, cuerpo=(-.05*s(.10), -.05 + c((0, 0), (.25, -.16), (.40, -.14), (.47, -.24), (.62, -.10), (1.14, -.08), (1.32, -.16), (1.80, 0)), c((0, 0), (.25, -.26), (.40, .36), (.47, .62), (.62, .54), (1.14, .50), (1.32, .46), (1.80, 0))),
               giro=(c((0, 0), (.25, -7), (.44, 10), (.62, 3), (1.14, -3), (1.32, 3), (1.80, 0)), 6*s(.08) + .22*rev(.05), 7*s(.05)), cintura=(c((0, 0), (.25, -7), (.44, 9), (.70, 2), (1.80, 0)), -7*s(.14), -6*s(.12)), grupa=(c((0, 0), (.25, -8), (.44, 10), (.70, 2), (1.80, 0)), -9*s(.20), -8*s(.18)),
               cuello=(c((0, -6), (.25, -24), (.40, 14), (.47, 24), (.62, 6), (1.10, -2), (1.30, -16), (1.52, -4), (1.80, -6)), 15*s(.03) + .55*rev(.02), 11*s(.04)), cabeza=(c((0, 5), (.25, 18), (.40, -18), (.47, -4), (.62, 6), (1.10, 4), (1.30, -12), (1.80, 5)), 22*s(0) + .75*rev(0), 20*s(.02) + .30*rev(.04)),
               boca=c((0, 2), (.20, 16), (.36, 48), (.445, 47), (.475, 15), (1.25, 15), (1.305, 42), (1.46, 18), (1.80, 2)), hombros=dict(D=(c((0, 0), (.25, .10), (.47, .02), (.8, .05), (1.80, 0)), c((0, 0), (.25, -.08), (.47, .17), (1.3, .10), (1.80, 0))), I=(c((0, 0), (.25, .10), (.47, .10), (1.80, 0)), c((0, 0), (.25, -.05), (.47, .06), (1.80, 0)))),
               respira=c((0, .3), (.24, 1), (.47, -.4), (.8, .3), (1.32, -.3), (1.80, .3)), cola=(c((0, 0), (.25, 24), (.50, 6), (1.80, 0)), -16*s(.26), 7, t/T_MOR*2), melena=(2.4, t/T_MOR*2, c((0, 0), (.25, 6), (.44, -5), (.60, 5), (1.80, 0))), orejas=(28*en + 20*ps(t, .1, .3)*(1 - ps(t, 1.3, 1.6)), 28*en + 20*ps(t, .1, .3)*(1 - ps(t, 1.3, 1.6))),
               rayos=(.06*en + .15*campana(t, .47, .12), 0, 1, 0), furia=c((0, 0), (.20, .75), (.44, 1.20), (1.15, 1.0), (1.45, .35), (1.72, 0), (1.80, 0)))


# ------------------------------------------------------------------------------ coletazo
T_COLA, T_COLA_GOLPE = 1.70, .70
GIRO_COLA = ((0, 0), (.20, -16), (.36, -34), (.45, -8), (.56, 84), (.70, 214), (.82, 312), (.92, 356), (1.03, 369), (1.22, 360), (1.70, 360))
def p_coletazo(t):
    """Coletazo: se enrosca mirando hacia atrás, salta y da la vuelta entera. La cola va estirada y llega un poco después que el cuerpo."""
    c = lambda *k: curva(k, t); R = giro(y=c(*GIRO_COLA)); C = np.array([0, 0, -.35]); v = (t - .42)/(.94 - .42); alto = 4*.52*v*(1 - v) if 0 < v < 1 else 0.0; su = ps(t, .40, .48)*(1 - ps(t, .78, .92)); vu = ps(t, .40, .50)*(1 - ps(t, .84, .98)); q = {}
    for l, sg in (('D', 1), ('I', -1)):
        q['F' + l] = pata(sg*(.02 + .10*ps(t, .85, .95)*(1 - ps(t, 1.35, 1.6))), 0, POS_R['F' + l]*(1 - ps(t, .5, .8)) + (.22 if l == 'D' else .05)*ps(t, .5, .8)*(1 - ps(t, 1.35, 1.62)) + POS_R['F' + l]*ps(t, 1.35, 1.62), 20*ps(t, .30, .41)*(1 - ps(t, .5, .7)), suelto=su, cuelga=(34, sg*6, .60), pie=46)
        q['T' + l] = pata(sg*(.02 + .12*ps(t, .85, .95)*(1 - ps(t, 1.35, 1.6))), 0, POS_R['T' + l], (8 if l == 'D' else 0) + 40*ps(t, .33, .42)*(1 - ps(t, .5, .7)), suelto=su, cuelga=(-14, sg*8, .62), pie=40)
    return con(raiz=(C - R @ C + np.array([0, alto, 0]), R), patas=q, cuerpo=(0, -.05 + c((0, 0), (.34, -.30), (.44, .02), (.60, 0), (.92, -.04), (1.02, -.36), (1.24, -.14), (1.70, 0)), c((0, 0), (.34, -.08), (.6, 0), (1.70, 0))),
               giro=(c((0, 0), (.34, 5), (.50, -7), (.80, -3), (1.02, 7), (1.70, 0)), -10*campana(t, .34, .22), -15*vu), cintura=(c((0, 0), (.34, -5), (.55, 6), (1.02, -6), (1.70, 0)), c((0, 0), (.34, -14), (.50, 10), (.80, 12), (1.02, -4), (1.70, 0)), 0), grupa=(c((0, 0), (.34, -4), (.55, 7), (1.02, -8), (1.70, 0)), c((0, 0), (.34, -18), (.50, 14), (.80, 16), (1.02, -6), (1.70, 0)), 0),
               cuello=(c((0, -6), (.34, 4), (.60, -4), (1.02, 8), (1.70, -6)), c((0, 0), (.20, -16), (.34, -26), (.50, 20), (.84, 14), (1.05, -6), (1.70, 0)), 0), cabeza=(c((0, 5), (.34, -6), (.60, -2), (1.02, -8), (1.70, 5)), c((0, 0), (.16, -22), (.32, -30), (.47, 26), (.84, 16), (1.05, -8), (1.70, 0)), 0),
               boca=c((0, 2), (.30, 10), (.48, 30), (.86, 26), (1.10, 12), (1.70, 2)), hombros={l: (c((0, 0), (.34, .12), (.5, 0), (1.02, .16), (1.2, .05), (1.70, 0)), 0) for l in 'DI'}, respira=c((0, .3), (.34, 1), (.70, .1), (1.02, -.5), (1.35, .8), (1.70, .3)),
               cola=(c((0, 0), (.20, 6), (.36, 16), (.52, 18), (.64, 12), (.86, 9), (1.10, 5), (1.70, 0)), c((0, 0), (.34, 26), (.48, -16), (.84, -12), (1.0, 4), (1.70, 0)), 5*(1 - vu) + 1, t/T_COLA*2), cola_fuerza=1 + 3.2*vu, llama=1 + .85*ps(t, .44, .66)*(1 - ps(t, .95, 1.30)), melena=(2.0, t/T_COLA*2, -3*vu + 6*campana(t, 1.04, .18)),
               orejas=(26*ps(t, .1, .3)*(1 - ps(t, 1.2, 1.5)),)*2, rayos=(.10*vu, -.04*vu, 1, 0), furia=c((0, 0), (.20, .55), (.42, 1.15), (.92, 1.12), (1.25, .35), (1.55, 0), (1.70, 0)), viento=0)


# ------------------------------------------------------------------------------ embestida
T_EMC = 1.10
def p_embestida_carga(t):
    """Antes de embestir: baja la cabeza, echa el peso atrás y escarba dos veces con la mano derecha. Los ojos avisan."""
    c = lambda *k: curva(k, t); q = dict(POSTURA); z = .13; y = inc = 0.0; ra = 0.0
    for a in (.14, .54):
        k = (t - a)/.38
        if 0 <= k < 1: z = .13 + curva(((0, 0), (.30, .46), (.50, .40), (.88, -.34), (1, 0)), k); y = curva(((0, 0), (.22, .30), (.50, .02), (.85, 0), (1, 0)), k); inc = curva(((0, 0), (.20, 46), (.50, -8), (.85, 26), (1, 0)), k); ra = campana(k, .66, .30); y += .17*max(0, inc)/26*(k > .5)
    q['FD'] = pata(.02, y, z, 0, inclina=inc); q['FI'] = pata(-.04, 0, -.02, 6*ps(t, .95, 1.10)); q['TD'] = pata(.04, 0, -.34, 14 + 14*ps(t, .95, 1.10)); q['TI'] = pata(-.04, 0, .02, 10*ps(t, .95, 1.10)); h = ps(t, 0, .30)
    return con(patas=q, cuerpo=(-.05*h, -.05 - .16*h - .05*ra - .10*ps(t, .92, 1.10), -.20*h - .10*ps(t, .92, 1.08)), giro=(6*h + 3*ra, 0, -2.5*h + 2*ra), cintura=(-3*h, 0, 0), grupa=(-4*h - 5*ps(t, .92, 1.10), 0, 2*h), cuello=(-6 + 32*h + 5*ra, 0, 0), cabeza=(5 - 27*h - 4*ra, 0, 0), boca=c((0, 2), (.4, 9), (.55, 16), (.70, 8), (.95, 18), (1.10, 22)),
               hombros=dict(D=(.05*h + .10*ra, .10*arco(t, .14, .33) + .10*arco(t, .54, .73) - .12*ra), I=(.10*h, 0)), respira=.5 + .5*seno(t, .55), cola=(6*h, 14*seno(t, .55), 8, t/T_EMC*2), melena=(2.2, t/T_EMC*2, 4*h), orejas=(28*h, 28*h), rayos=(-.05*h, -.10*h, .97, 16*h), furia=c((0, 0), (.25, .45), (.60, .75), (.95, 1.10), (1.10, 1.15)))

T_EMB, A_EMB, AP_EMB = .46, .88, .28; V_EMB = 2*A_EMB/(AP_EMB*T_EMB)
def p_embestida(t):
    """Embestida: el galope más bajo y más rápido, con la cabeza de ariete y la melena pegada atrás."""
    u = t/T_EMB; q = {}
    for k, f in FASE_COR.items():
        b = paso(u - f, A_EMB*(1 if k[0] == 'F' else 1.02), .42 if k[0] == 'F' else .30, AP_EMB, k[0] == 'T', 42, 86 if k[0] == 'F' else 80); q[k] = sumar(b, z=.20 if k[0] == 'F' else .16, x=(-.10 if k[1] == 'D' else .10))
    fl = math.cos(TAU*(u + .05)); ca = math.sin(TAU*(u - .20)); y = .075*math.cos(TAU*(2*u - .82)) + .045*math.cos(TAU*(u - .34)) + .05*fl; gx, cx, gr = 5.0*ca + 4, -8.5*fl + .5, -11*math.cos(TAU*(u + .01)) + .5
    return con(patas=q, cuerpo=(.02*math.sin(TAU*u), -.24 + y, .08*fl), giro=(gx, 0, 1.5*math.sin(TAU*(u + .3))), cintura=(cx, 0, 0), grupa=(gr, 0, 2*math.sin(TAU*(u + .1))), cuello=(31 - 4*ca + 2*fl, 0, 0), cabeza=(-19 - 1.5*ca - 3*fl, 0, 0), boca=27 + 5*math.cos(TAU*(u - .10)), hombros={l: paleta(u - FASE_COR['F' + l], AP_EMB, .10, .20, .6) for l in 'DI'},
               respira=.5 - .5*fl, cola=(15 - .8*(gx + cx + gr), 0, 4, u), llama=1.35, melena=(3.0, u*2, -9 + 4*math.sin(TAU*(u + .2))), rayos=(.02 + .04*fl, -.22, .95, 34 + 3*ca), orejas=(30, 30), furia=1.12 + .06*fl, viento=V_EMB)

T_EMF = 1.05
def p_embestida_frena(t):
    """Clava las manos y resbala; la melena se le viene adelante y las ancas se levantan antes de acomodarse."""
    c = lambda *k: curva(k, t); q = {}
    for l, sg in (('D', 1), ('I', -1)):
        q['F' + l] = pata(sg*c((0, .02), (.12, .10), (.6, .10), (1.05, .01)), .10*arco(t, 0, .10) + .14*arco(t, .62 + .10*(l == 'I'), .86 + .10*(l == 'I')), curva(((0, .40), (.10, .78), (.50, .74), (.62 + .10*(l == 'I'), .72), (.86 + .10*(l == 'I'), POS_R['F' + l]), (1.05, POS_R['F' + l])), t), 0, inclina=c((0, 0), (.08, -16), (.40, -6), (.55, 0), (1.05, 0)) + 26*arco(t, .62 + .10*(l == 'I'), .86 + .10*(l == 'I')))
        q['T' + l] = pata(sg*c((0, .02), (.14, .14), (.6, .10), (1.05, .02)), .22*arco(t, .02, .20) + .10*arco(t, .70, .92), curva(((0, -.30), (.20, .52), (.60, .46), (.70, .44), (.92, POS_R['T' + l]), (1.05, POS_R['T' + l])), t), c((0, 0), (.2, 22), (.55, 14), (1.05, 8 if l == 'D' else 0)), inclina=20*arco(t, .70, .92))
    return con(patas=q, cuerpo=(0, -.05 + c((0, -.16), (.14, -.32), (.40, -.36), (.66, -.12), (1.05, 0)), c((0, .10), (.14, -.12), (.40, -.24), (.70, -.06), (1.05, 0))), giro=(c((0, 6), (.12, -3), (.30, -6), (.50, 4), (.72, -2), (1.05, 0)), 0, 0), cintura=(c((0, 2), (.16, -10), (.45, -6), (1.05, 0)), 0, 0), grupa=(c((0, 4), (.16, -14), (.45, -8), (1.05, 0)), 0, 0),
               cuello=(c((0, 28), (.14, 4), (.32, -12), (.55, 6), (1.05, -6)), 0, 0), cabeza=(c((0, -18), (.14, -2), (.32, 8), (.55, -2), (1.05, 5)), 0, 0), boca=c((0, 28), (.20, 20), (.50, 10), (1.05, 2)), hombros={l: (c((0, 0), (.16, .17), (.45, .12), (1.05, 0)), c((0, .10), (.16, .16), (.6, .08), (1.05, 0))) for l in 'DI'}, respira=c((0, 0), (.3, -.5), (.62, 1), (1.05, .3)),
               cola=(c((0, 10), (.20, 26), (.5, 8), (1.05, 0)), 0, 6, t/T_EMF*2), llama=c((0, 1.35), (.4, 1.2), (1.05, 1)), melena=(2.4, t/T_EMF*2, c((0, -8), (.14, 8), (.35, 5), (1.05, 0))), orejas=(24*(1 - ps(t, .5, .9)),)*2, rayos=(.02, -.18*(1 - ps(t, .1, .6)), 1, 32*(1 - ps(t, .05, .45))), furia=c((0, 1.12), (.30, .8), (.75, .1), (.9, 0), (1.05, 0)), viento=c((0, V_EMB), (.10, 2), (.18, -9), (.42, -4), (.70, 0), (1.05, 0)))


# ------------------------------------------------------------------------------ lanzas del alba
T_LAN = 3.40; ORDEN_LANZAS = (0, 16, 2, 14, 4, 12, 6, 10, 8); VUELO = .26; MEDIO = {0: 1.16, 2: .76, 4: .93, 6: .62, 8: .70}; CLAVADA = {i: .58*1.22*MEDIO[abs(i - 8)] for i in range(0, 17, 2)}          # medio largo de cada rayo; se clava un quinto
LANZAS = {i: dict(sale=1.12 + .125*k, cae=1.12 + .125*k + VUELO, blanco=np.array([(-1.15, 1.05, -.60, .62, -.32, -1.05, .88, .15, 0.0)[k], 0.0, (4.0, 4.5, 5.6, 3.75, 3.6, 4.95, 5.5, 5.8, 4.75)[k]])) for k, i in enumerate(ORDEN_LANZAS)}
def _lanzas(t):
    def f(s, dt, o, W, pos):
        e = s.e; Wp = W['Rayos']; pp = pos['Rayos']
        for i, L in LANZAS.items():
            n = f'Rayo{i}'; k = ORDEN_LANZAS.index(i); casa, Rc = pos[n].copy(), W[n].copy(); g = math.radians((i - 8)*10.0); alto = np.array([2.45*math.sin(g), 2.95 + 1.65*math.cos(g), .30 + .35*math.cos(g)]); ta = .16 + .035*k; u = suave((t - ta)/.50)
            ap = uni(L['blanco'] + np.array([0, .3, 0]) - alto); fl = np.array([0, .05*math.sin(TAU*1.3*t + i), 0]); x = casa*(1 - u) + (alto + fl)*u + np.array([0, .55*math.sin(math.pi*u), 0])*.5; R = mezcla_giro(Rc, lleva(e.dir_rayo[n], ap), suave((t - ta - .22)/.42)); esc = 1 + .22*u; ts = L['sale']
            if t > ts - .13: x = x - ap*.38*suave((t - ts + .13)/.12)*(1 - min(1, max(0, (t - ts)/.05)))
            if t > ts: v = min(1, (t - ts)/VUELO); ini = alto - ap*.38; fin = L['blanco'] - ap*CLAVADA[i]; x = ini + (fin - ini)*v**1.6; R = lleva(e.dir_rayo[n], ap) @ np.eye(3)
            if PARA_JUEGO and t > ts: x, R = casa, Rc; esc = 0.0
            elif t > L['cae']:
                q = t - L['cae']; x = fin; R = giro(z=3*math.sin(q*70)*math.exp(-q*9), x=3*math.sin(q*61)*math.exp(-q*9)) @ R; esc = 1.22*(1 - suave((q - .34)/.12))
            tr = 2.62 + .045*abs(i - 8)
            if t > L['cae'] + .50: x, R = casa, Rc; esc = curva(((0, 0), (.14, 1.28), (.26, .94), (.36, 1.0)), t - tr) if t > tr else 0.0
            o[n] = dict(t=Wp.T @ (x - pp) - (e.P[n] - e.P['Rayos']), r=Wp.T @ R, s=max(.002, esc))
    return f
def p_lanzas(t):
    """Lanzas del alba: planta las manos, los rayos suben y apuntan; cada uno que sale le da un empujón en los hombros."""
    c = lambda *k: curva(k, t); h = ps(t, 0, .45)*(1 - ps(t, 2.45, 3.0)); em = sum(campana(t, L['sale'] + .05, .10) for L in LANZAS.values()); em2 = sum(campana(t, L['sale'] + .10, .12) for L in LANZAS.values())
    q = dict(FD=pata(.10*h + .01, .14*arco(t, .05, .28) + .10*arco(t, 2.75, 3.0), .13 + .16*(ps(t, .05, .28) - ps(t, 2.75, 3.0)), inclina=26*arco(t, .05, .28) + 22*arco(t, 2.75, 3.0)), FI=pata(-.10*h - .01, .14*arco(t, .20, .42) + .10*arco(t, 2.95, 3.2), -.11 + .30*(ps(t, .20, .42) - ps(t, 2.95, 3.2)), inclina=26*arco(t, .20, .42) + 22*arco(t, 2.95, 3.2)), TD=pata(.05*h, 0, -.20, 8), TI=pata(-.05*h, 0, .12))
    return con(patas=q, cuerpo=(0, -.05 - .15*h - .05*em2, .05*h - .06*em), giro=(3*h - 1.6*em, 0, 0), cintura=(-2*h + 2*em2, 0, 0), grupa=(-3*h + 2*em2, 0, 0), cuello=(c((0, -6), (.40, 14), (.75, -12), (1.05, 2), (2.3, 2), (2.7, -14), (3.4, -6)) - 2.5*em, 0, 0), cabeza=(c((0, 5), (.40, -4), (.75, 2), (1.05, -9), (2.3, -9), (2.7, 4), (3.4, 5)) - 2*em, 0, 0),
               boca=c((0, 2), (.40, 4), (.80, 20), (1.05, 12), (1.12, 26), (2.25, 24), (2.6, 8), (3.4, 2)), hombros={l: (.09*h + .03*em, .03*h - .05*em) for l in 'DI'}, respira=c((0, .3), (.6, 1), (1.1, .4), (2.2, -.2), (2.7, .9), (3.4, .3)), cola=(8*h, 8*seno(t, 1.1)*h, 7, t/T_LAN*3), melena=(2.2 + h, t/T_LAN*4, 7*h + 2*em), orejas=(22*h, 22*h),
               rayos=(.10*h, .10*h, 1, 0), arco=1 + .10*h, furia=c((0, 0), (.45, .40), (1.0, .95), (1.15, 1.12), (2.25, 1.05), (2.75, .2), (3.0, 0), (3.4, 0)), libre=_lanzas(t))


# ------------------------------------------------------------------------------ mirada fulminante
T_MIR, MIR0, MIR1 = 2.75, 1.00, 2.05
def MIRA(t):
    """Dónde pega la luz de los ojos en el piso: entra por la derecha, barre y se va por la izquierda."""
    u = (t - MIR0)/(MIR1 - MIR0); return np.array([curva(((0, 2.35), (.18, 1.70), (.80, -1.60), (1, -2.30)), u), 0.0, curva(((0, 3.6), (.2, 4.3), (.5, 4.7), (.8, 4.3), (1, 3.7)), u)])
def _mira(t):
    def f(s, dt, o, W, pos):
        g = suave((t - MIR0 + .02)/.05)*(1 - suave((t - MIR1)/.10))
        for l, sg in (('D', 1), ('I', -1)):
            n = 'FxMirada' + l
            if g < .02: o[n] = dict(s=.002); continue
            Rc = W['Cabeza']; x = pos['Cabeza'] + Rc @ (s.e.P[n] - s.e.P['Cabeza']) + Rc @ np.array([sg*.035, .002, .07]); G = MIRA(t) + np.array([sg*.10, 0, 0]); v = G - x; a = .046*g*(1 + .18*math.sin(TAU*31*t))
            o[n] = dict(t=Rc.T @ (x - pos['Cabeza']) - (s.e.P[n] - s.e.P['Cabeza']), r=Rc.T @ lleva(np.array([0, 0, 1.0]), v), s=(a, a, float(np.linalg.norm(v))))
    return f
def p_mirada(t):
    """Mirada fulminante: se agazapa y aprieta los ojos mientras cargan; los abre de golpe y barre el piso, con todo el cuerpo aguantando."""
    c = lambda *k: curva(k, t); h = ps(t, 0, .50)*(1 - ps(t, 2.15, 2.6)); d = ps(t, MIR0 - .03, MIR0 + .05)*(1 - ps(t, MIR1, MIR1 + .12)); v = math.sin(TAU*19*t)*d; G = MIRA(min(MIR1, max(MIR0, t))); la = math.degrees(math.atan2(G[0], G[2] - 1.6))*ps(t, .55, .95)*(1 - ps(t, 2.10, 2.45)); re = campana(t, MIR0 + .05, .14)
    q = dict(FD=pata(.02 + .13*h, .16*arco(t, .10, .34) + .10*arco(t, 2.25, 2.5), .13 + .20*(ps(t, .10, .34) - ps(t, 2.25, 2.5)), inclina=28*arco(t, .10, .34) + 22*arco(t, 2.25, 2.5)), FI=pata(-.02 - .13*h, .16*arco(t, .26, .50) + .10*arco(t, 2.42, 2.66), -.11 + .36*(ps(t, .26, .50) - ps(t, 2.42, 2.66)), inclina=28*arco(t, .26, .50) + 22*arco(t, 2.42, 2.66)), TD=pata(.07*h, 0, -.26, 10 + 8*h), TI=pata(-.07*h, 0, -.02, 8*h))
    return con(patas=q, cuerpo=(.006*v - .0025*la, -.05 - .30*h + .003*v, -.12*h - .14*re - .05*d), giro=(6*h - 3*re, .20*la, -.05*la), cintura=(-3*h, -.10*la, 0), grupa=(-3*h + 3*re, -.08*la, 0), cuello=(c((0, -6), (.50, 18), (.90, 10), (1.02, 24), (2.05, 24), (2.25, 2), (2.75, -6)) + .5*v, .42*la, 0), cabeza=(c((0, 5), (.50, -2), (.90, -10), (1.02, -4), (2.05, -4), (2.25, -6), (2.75, 5)) + .6*v, .40*la, .05*la),
               boca=c((0, 2), (.50, 6), (.94, 4), (1.04, 24), (2.0, 21), (2.3, 9), (2.75, 2)), hombros={l: (.13*h, -.03*h) for l in 'DI'}, respira=c((0, .3), (.80, 1.2), (1.05, .4), (2.05, -.6), (2.4, .9), (2.75, .3)), cola=(-4*h, 6*seno(t, .5)*h, 5, t/T_MIR*3), melena=(1.8 + 1.6*d, t/T_MIR*4, 3*h + 9*d + 2*v), orejas=(26*h, 26*h), rayos=(.16*h + .45*d, -.04*h, 1, 6*h),
               parpado=.62*ps(t, .30, .62)*(1 - ps(t, MIR0 - .10, MIR0 - .01)), mirada=1 + .25*d, furia=c((0, 0), (.35, .45), (.92, 1.05), (1.02, 1.42), (2.05, 1.38), (2.25, .5), (2.55, 0), (2.75, 0)), viento=c((0, 0), (.96, 0), (1.05, 5), (2.0, 5), (2.2, 0), (2.75, 0)), libre=_mira(t))


# ------------------------------------------------------------------------------ caída del sol
T_SOL, T_SOL_GOLPE = 2.80, 1.34
def p_caida(t):
    """Caída del sol: junta las patas de atrás, se para, ruge al cielo y se deja caer con todo el peso sobre las manos."""
    c = lambda *k: curva(k, t); pa = c((0, 0), (.22, -.10), (.70, 1.0), (.86, 1.04), (1.14, 1.0), (1.24, .62), (T_SOL_GOLPE, 0), (1.42, -.10), (1.7, 0), (2.80, 0)); su = ps(t, .24, .40)*(1 - ps(t, 1.22, T_SOL_GOLPE)); at = ps(t, .02, .20) - ps(t, 2.10, 2.40); v = math.sin(TAU*15*t)*ps(t, .72, .84)*(1 - ps(t, 1.10, 1.18)); q = {}
    for l, sg in (('D', 1), ('I', -1)):
        de = .06*(l == 'I'); q['F' + l] = pata(sg*(.02 + .12*ps(t, 1.2, 1.34)*(1 - ps(t, 2.2, 2.5))), .10*arco(t, 2.20 + de*2, 2.42 + de*2), POS_R['F' + l] + (.34 - POS_R['F' + l])*(ps(t, .6, 1.2) - ps(t, 2.20 + de*2, 2.42 + de*2)), 0, inclina=22*arco(t, 2.20 + de*2, 2.42 + de*2), suelto=su, cuelga=(curva(((.2, 20), (.62, 38 + 9*sg), (.95, 50 + 9*sg), (1.12, 64 + 4*sg), (1.26, 54), (1.4, 40)), t) + 2.5*math.sin(TAU*1.6*t + sg), sg*curva(((.2, 2), (.8, 13), (1.15, 12), (1.3, 2)), t), curva(((.2, .85), (.6, .62), (.95, .70 + .06*sg), (1.12, .84), (1.25, .92)), t)), pie=curva(((.2, 20), (.6, 62), (.95, 44 - 8*sg), (1.12, 16), (1.3, 0)), t))
        q['T' + l] = pata(sg*(.02 + .13*at), .16*arco(t, .02 + de, .22 + de) + .10*arco(t, 2.12 + de, 2.36 + de), POS_R['T' + l] + (.36 - POS_R['T' + l] + .10*sg)*(ps(t, .02 + de, .22 + de) - ps(t, 2.12 + de, 2.36 + de)), c((0, 0), (.3, 8), (.8, 16), (1.2, 20), (1.36, 8), (2.8, 8 if l == 'D' else 0)), inclina=20*arco(t, .02 + de, .22 + de))
    g = -50*pa; im = campana(t, T_SOL_GOLPE + .06, .16)
    return con(patas=q, cadera=(.004*v, c((0, 0), (.24, -.20), (.55, -.10), (.85, -.02), (1.15, -.06), (T_SOL_GOLPE, -.24), (1.44, -.30), (1.75, -.12), (2.8, -.04)), c((0, 0), (.24, .10), (.70, .22), (1.15, .30), (T_SOL_GOLPE, .16), (1.7, .06), (2.8, 0))), giro=(g + c((0, 0), (1.24, 0), (T_SOL_GOLPE, 9), (1.46, 11), (1.75, 3), (2.8, 0)) + .4*v, 0, 1.5*math.sin(TAU*1.1*t)*max(0, pa)),
               cintura=(9*max(0, pa) - 9*im, 0, 0), grupa=(12*max(0, pa) - 12*im, 0, 0), cuello=(c((0, -6), (.24, 10), (.60, 10), (.86, 2), (1.12, -2), (1.26, 18), (1.40, 22), (1.75, 4), (2.8, -6)) + .8*v, 5*math.sin(TAU*.9*t)*max(0, pa), 0), cabeza=(c((0, 5), (.24, -4), (.60, 8), (.86, -8), (1.12, -14), (1.26, 0), (1.40, -8), (1.75, -4), (2.8, 5)) + .8*v, 0, 0),
               boca=c((0, 2), (.50, 10), (.80, 34), (1.12, 38), (1.30, 26), (1.50, 14), (2.8, 2)) + 1.5*v, hombros={l: (c((0, 0), (.24, .08), (.8, -.02), (1.2, 0), (T_SOL_GOLPE + .03, .19), (1.7, .06), (2.8, 0)), c((0, 0), (.8, .12), (1.2, .18), (1.4, .05), (2.8, 0))) for l in 'DI'}, respira=c((0, .3), (.70, 1.3), (1.15, .2), (1.38, -1.2), (1.8, .9), (2.8, .3)),
               cola=(c((0, 0), (.30, 12), (.80, 34), (1.15, 32), (1.42, 24), (1.8, 6), (2.8, 0)), 7*seno(t, .9), 6, t/T_SOL*3), llama=1 + .5*max(0, pa), melena=(2.0 + max(0, pa), t/T_SOL*4, c((0, 0), (.8, 9), (1.15, 11), (1.30, -6), (1.42, 12), (1.8, 2), (2.8, 0))), orejas=(26*(ps(t, .1, .3) - ps(t, 1.9, 2.3)),)*2, rayos=(c((0, 0), (.40, .15), (.95, .85), (1.20, .95), (1.42, .30), (1.9, 0), (2.8, 0)), .10*max(0, pa), 1 + .06*max(0, pa), -20*max(0, pa)),
               furia=c((0, 0), (.30, .35), (.80, 1.0), (1.30, 1.25), (1.75, .8), (2.2, 0), (2.8, 0)), viento=c((0, 0), (1.32, 0), (1.42, 8), (1.85, 4), (2.2, 0), (2.8, 0)))


ATAQUES = [('Mordida', T_MOR, p_mordida, 60), ('Coletazo', T_COLA, p_coletazo, 60), ('Embestida_carga', T_EMC, p_embestida_carga), ('Embestida_loop', T_EMB, p_embestida, 60), ('Embestida_frena', T_EMF, p_embestida_frena, 60),
           ('Lanzas_del_alba', T_LAN, p_lanzas), ('Mirada_fulminante', T_MIR, p_mirada), ('Caida_del_sol', T_SOL, p_caida)]

"""Salamandra Malabarista: su guardia arriba de la pelota, sus caras, la cola que hace girar los aros y Foquito.

Cara: up, lo (abertura de los párpados en grados), ceno (enojo), ceja = (alto, giro), mira, pup (ancho, alto de la pupila), abre (tamaño del ojo), parp,
feliz, equis, mareo, amor, estre (estrellas en los ojos), agua (lágrimas al borde), boca (grados), comis (-1 triste, 1 sonrisa), lengua, cach, risa.
luz = semáforo: 0 verde (tranquila), 1 amarillo (viene un ataque), 2 rojo (función), 3 apagado.
cola = (alto, lado), onda = cuánto se mueve sola.   enc = (0 a 1) por aro: 1 = gira en la cola.   vuelta = hacia qué lado giran.
mecha = qué tan prendidas van las clavas (0 a 1), fue = lo mismo para las bolas, lla = para los aros.
bote = cuánto se aplasta la pelota (1 = nada).
Foquito: fo = (alto, giros), focab, alea = aletea (0 a 1), foluz = su foco (0 a 1), silba = toca el pito, fofel, fopar (párpados), fobra = brazos arriba (0 a 1), gorro = 1 lo lleva puesto.
Los malabares: malabar(t, ...) da las manos y dónde va cada cosa, con lanzamientos de verdad (caen en la otra mano).
"""
import math
import numpy as np
from prismas import *
from marcial import *
import malabarista
from malabarista import CUE, HC, EC, TOE, A_J, GPIE, PLANTA, ATRAS, BOM, RB, NB, RAR, NAR, RP, COLA, CR, NCOLA, CARC, CARE, cara_

NADA = lugar('raiz', (0, .8, .5), s=.002); NADAP = lugar('piso', (0, .05, .6), s=.002); GR = 9.8
COSAS = dict({f'bola{i}': f'Bola{i}' for i in range(NB)}, **{f'clava{i}': f'Clava{i}' for i in range(3)}, **{f'aro{i}': f'Aro{i}' for i in range(NAR)}, pelota='Pelota', semaforo='Semaforo', foquito='Foquito', bombin='Bombin', aji='Aji', panuelo='Panuelo', espejo='Espejo', pincel='Pincel', boton='Boton', piedra0='Piedra0', piedra1='Piedra1', piedra2='Piedra2'); OBJETOS = tuple(COSAS)
_e = marco(CARE, Z); _RC = np.column_stack([_e[0], CARE, np.cross(_e[0], CARE)])
CARCAJ = [lugar('Pecho', CARC + CARE*a + _e[0]*x + _e[1]*z, _RC @ rz(math.radians(gx)) @ rx(math.radians(gz)) @ ry(k*2.0)) for k, (a, x, z, gx, gz) in enumerate(((.112, -.034, .006, 9, 0), (.128, .004, -.018, 0, -7), (.106, .036, .010, -10, 3)))]
CABEZA = lugar('Cabeza', BOM); SEMAFORO = lugar('piso', (-.68, 0, -.16), (0, 12, 0)); ALTO_P = 2*RP
def pelota(x=0.0, z=0.0, g=(0, 0, 0), y=0.0): return lugar('piso', (x, RP + y, z), g)
def en_pelota(x, z, yaw=0.0, c=(0.0, 0.0), ded=8, y=0.0, rod=None, gira=0.0, arco=0.0):
    """Un pie que pisa la pelota en ese punto (medido desde su centro), con la planta pegada a la curva. gira = hacia dónde mira ella."""
    R = ry(math.radians(gira)); u = V(x, math.sqrt(max(.01, RP*RP - x*x - z*z)), z)/RP; a = math.radians(yaw); f = V(math.sin(a), 0, math.cos(a)); d = uni(f - u*float(f @ u)); return pata(tuple(V(c[0], RP + y, c[1]) + R @ u*(RP + .003)), tuple(R @ d), tuple(-(R @ u)), 'piso', rod=tuple(R @ V(*(rod or (math.sin(a)*1.1, .25, 1)))), planta=True, dedos=ded, arco=arco)
PISA = dict(D=(.082, .018, 16), I=(-.080, .058, -14))
def so(x=0.0, z=0.0, yaw=0.0, y=0.0, salto=0.0, k=1.0, **e):
    """Parada arriba de la pelota, que está en (x, z). y = la pelota va en el aire; salto = ella se separa de la pelota."""
    o = dict(raiz=(x, ALTO_P - .040 + y + salto, z), gir=(0, yaw, 0)); [o.__setitem__('p' + l, en_pelota(a*k, b, g, (x, z), y=y + salto, gira=yaw)) for l, (a, b, g) in PISA.items()]; return dict(o, **e)
def ab(x=0.0, z=0.0, yaw=0.0, y=0.0, k=1.0, **e):
    """Parada en el piso."""
    R = ry(math.radians(yaw)); o = dict(raiz=(x, y, z), gir=(0, yaw, 0)); [o.__setitem__('p' + l, (lambda v: pie(x + v[0], z + v[2], yaw + g, arco=.05))(R @ (V(a, 0, b)*k))) for l, (a, b, g) in dict(D=(.118, .030, 14), I=(-.118, -.010, -14)).items()]; return dict(o, **e)
class Rueda:
    """La pelota que rueda: K = claves (segundo, (x, z)) y gira sola con lo que avanza. y(t) = si va botando. bucle = largo del ciclo (repite sin saltos)."""
    LARGO = .22
    def __init__(s, K, y=None, dt=1/120, T=None, tope=4.6, v=None):
        s.K, s.y, s.dt, s.v = K, y, dt, v; T = T or K[-1][0]; R = I3; p = ks(0, *K); s.R, s.f = [R], [0.0]
        for i in range(1, int(T/dt) + 2):
            q = ks(i*dt, *K); d = V(q[0] - p[0], 0, q[1] - p[1]); L = float(np.linalg.norm(d)); R = eje_giro(np.cross(Y, d/L), L/RP) @ R if L > 1e-7 else R; s.R.append(R); s.f.append(s.f[-1] + min(L/dt/(s.LARGO/.6), tope)*dt); p = q
    def p(s, t): return ks(t, *s.K)
    def _i(s, L, t): u = max(0.0, t/s.dt); i = min(len(L) - 2, int(u)); return L[i], L[i + 1], min(1.0, u - i)
    def fase(s, t): a, b, u = s._i(s.f, t); return a + (b - a)*u
    def __call__(s, c): t = c.q_t; q = s.p(t); i = min(len(s.R) - 1, max(0, int(round(t/s.dt)))); return V(q[0], RP + (s.y(t) if s.y else 0), q[1]), s.R[i], 1.0
    def monta(s, t, yaw=0.0, inc=0.0, ladea=0.0, salto=0.0, abre=1.0, quieta=None):
        """Ella arriba, dando pasitos para que la pelota avance: el pie que apoya se va con la pelota y el otro vuelve. Devuelve lo que va en «extra»."""
        q = s.p(t); y = s.y(t) if s.y else 0.0; fa = s.fase(t); L = s.LARGO; o = {'pelota': [(1.0, s)]}; w = 1.0 if quieta is None else quieta; alza = 0.0
        for l, g in LADO:
            a, b, gy = PISA[l]; u = (fa + (0 if g > 0 else .5)) % 1.0; z, h = (-L/2 + L*u/.6, 0.0) if u < .6 else ((lambda v: (L/2 - L*suave(v), .055*math.sin(math.pi*v)))((u - .6)/.4)); z, h = b*(1 - w) + (z*.85 + .02)*w, h*w; o['p' + l] = [(1.0, en_pelota(a*abre, lim(z, -.13, .13), gy, (q[0], q[1]), y=y + salto + h, gira=yaw))]; alza += h
        return dict(o, raiz=(q[0], ALTO_P - .040 + y + salto + .16*alza, q[1]), gir=(inc, yaw, ladea))
def _mano0(l):
    """Los ejes de la mano en reposo: dedos, palma y pulgar."""
    g = 1 if l == 'D' else -1; W0, E0 = malabarista.esp(malabarista.W_J, g), malabarista.esp(malabarista.E_J, g); f = uni(W0 - E0); p = uni(-X*g - f*float(np.dot(-X*g, f))); t = np.cross(f, p); return f, p, (t if t[2] > 0 else -t)
def empuna(l, gira=0.0, sube_=0.0, inclina=0.0, s=1.0, fuera=.004):
    """Un palo tomado con la mano cerrada: la punta (+y) sale por el lado del pulgar. inclina = grados hacia los dedos."""
    f, p, t = _mano0(l); d = uni(t*math.cos(math.radians(inclina)) + f*math.sin(math.radians(inclina))); return lugar('Mano' + l, tuple(p*fuera + d*sube_), lleva(Y, d) @ ry(math.radians(gira)), s)
PARADA = dict(raiz=(0, 0, 0), cad=(0, -.008, 0), cadg=(3, 0, 0), cin=(2, 0, 0), pec=(-2, 0, 0), tw=0, cab=(-2, 0, 0), pD=pie(.115, .020, 14), pI=pie(-.115, -.006, -14))
PALMA_D = mano((.275, .790, .215), 'raiz', (-.15, .10, 1), (0, 1, -.08), 'abierta', codo=(.75, -.70, -.45)); PALMA_I = espejo(PALMA_D)
GUARDIA = dict(raiz=(0, ALTO_P - .040, -.010), eje=(0, 0, 0), cad=(0, -.010, -.010), cadg=(6, 0, 0), cin=(3, 0, 0), pec=(-2, 0, 0), tw=-6, cab=(-8, 0, 0), pD=en_pelota(.082, .018, 16), pI=en_pelota(-.080, .058, -14), mD=PALMA_D, mI=PALMA_I,
               up=(48, 48), lo=(46, 46), ceno=(0, 0), ceja=((5, -3), (5, -3)), mira=(0, -9), pup=(1.0, 1.0), abre=1.0, parp=(0, 0), feliz=(0, 0), equis=0.0, mareo=0.0, amor=0.0, estre=0.0, agua=0.0, boca=9.0, comis=(.8, .8), lengua=0.0, cach=(1, 1), risa=0.0,
               luz=0.0, cola=(.55, -1.0), onda=1.0, enc=(1, 1, 0), vuelta=1.0, mecha=.62, fue=1.0, lla=1.0, fo=(0, 0, 0, 0), focab=(0, 0, 0), alea=1.0, foluz=1.0, fofel=0.0, fopar=0.0, fobra=0.0, gorro=1.0, silba=0.0, bote=1.0,
               **{k: NADA for k in OBJETOS if k.startswith(('bola', 'aro', 'aji', 'panuelo', 'espejo', 'pincel', 'boton'))}, **{k: NADAP for k in OBJETOS if k.startswith('piedra')}, **{f'clava{i}': CARCAJ[i] for i in range(3)}, pelota=pelota(), semaforo=SEMAFORO, foquito=lugar('raiz', (.02, 1.60, .30)), bombin=None)
_c = lambda up, lo, ceno, al, an, pw=1.0, ph=None, **k: dict(dict(up=up, lo=lo, ceno=ceno, ceja=(al, an), pup=(pw, pw if ph is None else ph), feliz=0, equis=0, mareo=0, amor=0, estre=0, agua=0), **k)
CARAS = dict(serio=_c(38, 38, 8, -3, 9, .9), alerta=_c(54, 50, 2, 6, 4, .78), enojo=_c(30, 30, 19, -12, 20, .74), furia=_c(32, 28, 22, -13, 24, .58), concentra=_c(27, 27, 11, -7, 13, .72), sorpresa=_c(68, 62, 0, 14, -8, .76), susto=_c(70, 62, -4, 16, -18, .46), miedo=_c(56, 50, -12, 7, -26, .56), triste=_c(33, 48, -15, 3, -27, 1.28), llora=_c(22, 26, -17, 1, -31, 1.30, agua=1), emocion=_c(54, 54, -10, 9, -22, 1.42, agua=1),
             aburrido=_c(12, 38, 2, -7, 2, 1.0), astuto=_c(20, 27, 9, -9, 14, .88), coqueta=_c(24, 40, 0, 9, -5, 1.18), tierno=_c(50, 50, -4, 9, -13, 1.38), sereno=_c(-12, 14, 0, 2, -4), feliz=_c(24, 24, 0, 10, -8, 1.2, feliz=1), dolor=_c(-14, 9, 6, -9, 24), normal=_c(48, 46, 0, 5, -3, 1.0), equis=_c(-12, 14, 0, 6, -14, equis=1), mareo=_c(56, 52, 0, 8, -14, mareo=1), amor=_c(54, 50, 0, 12, -10, amor=1), fama=_c(58, 54, 0, 13, -9, estre=1),
             verguenza=_c(35, 50, -13, 8, -24, .85), orgullo=_c(16, 34, 0, 6, -5, 1.0), asco=_c(22, 14, 6, -5, 16, .8), esfuerzo=_c(12, 8, 15, -10, 19, .7), ilusion=_c(58, 56, -5, 13, -13, 1.46), nervio=_c(60, 52, -6, 11, -16, .52))

# ------------------------------------------------------------------------------ malabares de verdad
def malabar(t, n=5, b=.24, d=.30, xa=.335, xt=.165, y=.800, z=.245, alto=None, hunde=.070, fase=0.0, en='raiz', abre=0.0):
    """Cascada de n cosas (impar): cada mano recibe afuera, hace la cuchara y lanza por dentro hacia la otra. b = tiempo entre un lanzamiento y el siguiente,
    d = cuánto la tiene en la mano. Devuelve (mD, mI, [(punto, velocidad, en la mano)]). El largo del ciclo entero es 2·n·b."""
    t = t + fase; vue = n*b - d; H = alto if alto is not None else GR*vue*vue/8
    def palma(g, f):          # f = segundos desde que recibió
        if f < d: u = f/d; s_ = suave(u); return V(g*(xa + (xt - xa)*s_), y - hunde*math.sin(math.pi*u)**1.2 + .018*u, z + .012*math.sin(math.pi*u)), u
        u = (f - d)/(2*b - d); s_ = suave(u); return V(g*(xt + (xa - xt)*s_), y + .018*(1 - u) + .030*math.sin(math.pi*u), z), None
    def fase_mano(g): k0 = 0 if g > 0 else 1; return ((t - (k0*b - d)) % (2*b))
    ma = {}
    for g, l in ((1, 'D'), (-1, 'I')):
        p, u = palma(g, fase_mano(g)); lad = (p[0]*g - xt)/(xa - xt); ma[l] = mano(tuple(p), en, (-g*(.32 - .20*lad), .12 + .16*(u is None), 1), (g*(.10 - .26*lad), 1, -.06), 'abierta' if u is None else 'suave', codo=(g*.80, -.70, -.45))
    out = []
    for i in range(n):
        q = (t - i*b) % (2*n*b); j = int(q//(n*b)); f = q - j*n*b; g = (1 if (i + j*n) % 2 == 0 else -1)          # f = segundos desde el último lanzamiento, que hizo la mano g
        sube_ = V(0, RB + .012, 0)
        if f < vue: u = f/vue; a, c = palma(g, d - 1e-9)[0] + sube_, palma(-g, 0)[0] + sube_; p = a + (c - a)*u + V(0, 4*H*u*(1 - u), .045*math.sin(math.pi*u)*(1 if g > 0 else -1)); v = (c - a)/vue + V(0, 4*H*(1 - 2*u)/vue, 0); out.append((p, v, False))
        else: h = f - vue; p = palma(-g, h)[0]; p2 = palma(-g, min(d - 1e-6, h + .01))[0]; out.append((p + sube_, (p2 - p)/.01, True))
    return ma['D'], ma['I'], out
def arcoiris(t, n=6, p=2/9, xl=.430, xr=.270, y0=.890, y1=.790, z=.190, alto=1.02, en='raiz', lado=1, rec=.12, pas=.13, tir=.11):
    """El arcoíris: la mano derecha lanza todo por arriba y la izquierda lo recibe y lo pasa por abajo. La cara queda siempre libre. p = tiempo entre lanzamientos;
    rec, pas, tir = cuánto la aguanta la que recibe, cuánto demora el pase y cuánto la aguanta la que lanza. lado = -1: al revés. El ciclo entero dura n·p."""
    C = n*p; vue = C - rec - pas - tir; sb = V(0, RB + .012, 0)
    def dd(f):          # la que lanza; f = segundos desde que recibió el pase
        f = f % p
        if f < tir: u = suave(f/tir); return V(lado*(xr + (xl - xr)*u), y1 - .030*math.sin(math.pi*u) + (y0 - y1)*u**1.6, z), True
        u = suave((f - tir)/(p - tir)); return V(lado*(xl + (xr - xl)*u), y0 + .020*math.sin(math.pi*u) + (y1 - y0)*u, z), False
    def ii(f):          # la que recibe; f = segundos desde que la recibió
        f = f % p
        if f < rec: u = suave(f/rec); return V(-lado*(xl + (xr - xl)*u), y0 - .015 + (y1 - y0 + .025)*u, z), True
        u = suave((f - rec)/(p - rec)); return V(-lado*(xr + (xl - xr)*u), y1 + .010 + (y0 - .025 - y1)*u, z), False
    fd, fi = t % p, (t - (tir + vue)) % p; (pd, hd), (pi, hi) = dd(fd), ii(fi); g = lado
    D = mano(tuple(pd), en, (-g*.18, .16, 1), (g*(.14 if hd else .02), 1, -.06), 'suave' if hd else 'abierta', codo=(g*.85, -.70, -.40)); I = mano(tuple(pi), en, (g*.18, .16, 1), (-g*.30 if hi else -g*.06, 1, -.06), 'suave' if hi else 'abierta', codo=(-g*.85, -.70, -.40)); out = []
    for i in range(n):
        f = (t - i*p) % C          # segundos desde que llegó a la mano que lanza
        if f < tir: q = dd(f)[0]; q2 = dd(min(f + .008, tir - 1e-6))[0]; out.append((q + sb, (q2 - q)/.008, True)); continue
        f -= tir; a, c = dd(tir - 1e-7)[0] + sb, ii(0)[0] + sb
        if f < vue: u = f/vue; out.append((a + (c - a)*u + V(0, 4*alto*u*(1 - u), -.10*math.sin(math.pi*u)), (c - a)/vue + V(0, 4*alto*(1 - 2*u)/vue, 0), False)); continue
        f -= vue
        if f < rec: q = ii(f)[0]; out.append((q + sb, V(0, 0, 0), True)); continue
        u = (f - rec)/pas; a, c = ii(rec - 1e-7)[0] + sb, dd(0)[0] + sb; out.append((a + (c - a)*u + V(0, .035*math.sin(math.pi*u), .03*math.sin(math.pi*u)), (c - a)/pas, False))
    return (D, I, out) if lado > 0 else (I, D, out)
def vuela(p, v, en='raiz', s=1.0, llama_=1.0):
    """El lugar de una bola: el fuego queda atrás de su movimiento y siempre tira hacia arriba."""
    n = float(np.linalg.norm(v)); d = uni(-np.asarray(v)*lim(n/2.2)*.55 + Y*(.55 if n > .1 else 1) + V(1e-4, 0, 0)); return lugar(en, tuple(p), lleva(Y, d), s)

C8 = 2/9; ARCO = 6*C8          # una corchea: lo que hay entre un lanzamiento y el siguiente; la vuelta entera es un compás
FOQ = 2          # el lugar de Foquito en el arcoíris
FOQ_LADO = lugar('raiz', (.50, 1.40, .14), (0, -10, 0))
def _con(w, a, L):
    """Mezcla: w de «a» y el resto de lo que ya venía en las claves."""
    if w >= .999: return [(1.0, a)]
    if w <= .001: return L
    return [(w, a)] + ([(1 - w, a)] if L is None else [((1 - w)*v, l) for v, l in L if l is not None] or [(1 - w, a)])
def malabares(t, q, libre=(), foq=FOQ, alto_=7.5, mano_libre=.16, sin=(), propias=None, quieto=None, **k):
    """Los malabares de siempre, sumados a un clip. libre = [(t0, t1)]: ahí necesita las manos y manda todo al cielo; en t1 ya lo está recibiendo.
    sin = números de bola que no están (o {número: (desde, hasta)}); propias = lo mismo, pero las mueven las claves; quieto = (t0, t1): todo se queda congelado en el aire."""
    te = t
    if quieto: te = t if t < quieto[0] else quieto[0] if t < quieto[1] else t - (quieto[1] - quieto[0])
    mD, mI, O = arcoiris(te, **k); H = 0.0; w = 1.0; sube_ = 0.0
    for a, b in libre:
        if a <= t < b: H = max(H, alto_*min(1.0, lim((t - a)/.46)**1.7, lim((b - t)/.42)**1.5)); sube_ = lim((t - a)/.46)
        w = min(w, 1 - pulso(t, a + .02, a + .02 + mano_libre, b - .30, b - .04)); 
    o = {'mD': _con(w, mD, q['mD']), 'mI': _con(w, mI, q['mI'])}; j = 0
    for i, (p, v, en) in enumerate(O):
        if i == foq:
            f = lugar('raiz', tuple(p + V(0, .004, 0)), (-14*lim(v[1]/4, -1, 1), 0, -16*lim(v[0]/1.0, -1, 1))); o['foquito'] = _con(w, f, q['foquito'] or [(1.0, FOQ_LADO)])
            if w > .5: o['fobra'] = 1.0 if not en else .2; o['alea'] = .25 if not en else 0.0; o['fofel'] = 1.0 if not en else 0.0
            continue
        if propias and j in propias and propias[j][0] <= t < propias[j][1]: j += 1; continue
        fu = sin.get(j) if isinstance(sin, dict) else ((-1, 99) if j in sin else None); x = V(p[0]*(1 + .35*lim(H/3)), p[1] + H, p[2])
        o[f'bola{j}'] = [(1.0, NADA if (fu and fu[0] <= t < fu[1]) or H > alto_*.985 else vuela(x, v if H < .02 else V(0, 5*(1 if sube_ < 1 else -1), 0)))]; j += 1
    return o

def cara(c, q, t):
    S = c.S; pon = c.pon; ri = float(q['risa']); ja = ri*abs(math.sin(t*math.pi*6)); b = float(q['boca'])*(1 - .55*min(1, ri)*(1 - abs(math.sin(t*math.pi*6)))); pon('Mandibula', giro(b, 0, 0)); le = float(q['lengua']); pon('Lengua', giro(24*le - 4*ja, 6*le*math.sin(t*9), 0), (0, -.004*le, .070*le)); S['Lengua'] = np.array([1, 1, 1 + .25*le]); gi = c.gira = {}
    for i, (l, g) in enumerate(LADO):
        k = q['cach'][i]; pon('Cachete' + l); S['Cachete' + l] = np.ones(3)*k; co = q['comis'][i]; pon('Comisura' + l, eje_giro(V(g*.95, 0, .25), g*math.radians(34*co)), (0, .008*co, 0)); S['Comisura' + l] = np.ones(3)*(1 + .30*abs(co))
        ab = q['abre']; pon('Ojo' + l, giro(0, g*TOE, 0)); S['Ojo' + l] = np.ones(3)*ab; mx, my = q['mira'][i] if np.ndim(q['mira'][0]) else q['mira']; pon('Globo' + l, giro(-my, mx - g*TOE*.75, 0)); pon('Pupila' + l); pw, ph = q['pup']; S['Pupila' + l] = np.array([pw, ph, 1.0]); pon('Destello' + l)
        f = q['feliz'][i]; cie = max(q['parp'][i], f, 1.0 if q['equis'] > .5 else 0); up = q['up'][i]*(1 - cie) - 14*cie; lo = q['lo'][i]*(1 - cie) + 11*cie; cn = q['ceno'][i]*(1 - .8*cie)
        pon('Parpado' + l, rz(math.radians(g*cn)) @ rx(math.radians(-up))); pon('Bajo' + l, rz(math.radians(g*cn*.25)) @ rx(math.radians(lo))); al, an = q['ceja'][i]; pon('Ceja' + l, rz(math.radians(g*an)) @ rx(math.radians(-al)))
        for n, v in (('Risa', lim(f*3 - 2)), ('Equis', q['equis']), ('Mareo', q['mareo']), ('Corazon', q['amor']*(1 + .12*math.sin(t*14))), ('Estrella', q['estre']*(1 + .10*math.sin(t*11 + g))), ('Agua', q['agua']*(1 + .06*math.sin(t*17 + g)))): v = float(v); pon(n + l, rz(g*t*7.0) if n == 'Mareo' else rz(.25*math.sin(t*5)) if n == 'Estrella' else I3); S[n + l] = np.ones(3)*max(.002, v)
    al, la = (float(x) for x in q['cola']); on = float(q['onda'])
    for i in range(NCOLA): f = i/(NCOLA - 1); gi[f'Cola{i}'] = giro((9 if i < 5 else 12)*al + on*2.2*math.sin(t*2.6 - i*.55), (la*9 + on*3.4*math.sin(t*1.9 - i*.60))*(1 if i else .5), 0)

def _otra_vez(c, raiz):
    for h in c.m.familia[raiz]:
        if h != raiz: c.W.pop(h, None)

def extra(c, q, t):
    """El semáforo, los fuegos y Foquito."""
    S, m, W, pos = c.S, c.m, c.W, c.pos; lz = int(round(float(q['luz'])))
    for i, l in enumerate('VAR'): c.pon('Luz' + l); S['Luz' + l] = np.ones(3)*(1.0 if i == lz else .002)
    k = float(q['bote'])
    if abs(k - 1) > 1e-3: p_ = pos['Pelota']; S['Pelota'] = S['Pelota']*V(k**-.5, k, k**-.5); pos['Pelota'] = V(p_[0], p_[1] - RP*(1 - k), p_[2])
    lat = lambda k, a=.10: 1 + a*math.sin(t*(17 + 2.3*k) + k*2.1) + a*.5*math.sin(t*(29 - k) + k)
    for i in range(NB): c.pon(f'Fuego{i}', ry(t*5 + i)); S[f'Fuego{i}'] = np.array([1, lat(i, .16), 1])*max(.002, float(q['fue']))
    for i in range(3): c.pon(f'Mecha{i}', ry(t*4 + 2*i)); S[f'Mecha{i}'] = np.array([1, lat(i + 7, .14), 1])*max(.002, float(q['mecha']))
    n = 'Foquito'; y, *g = q['fo']; R, p = W[n], pos[n]; W[n], pos[n] = R @ giro(*g), p + R @ V(0, y, 0); _otra_vez(c, n); vu = float(q['alea']); fl = math.sin(t*TAU*7); br = float(q['fobra']); fe, pa = float(q['fofel']), float(q['fopar'])
    c.pon('FoCuerpo', giro(-10*vu, 0, 0), (0, .004*vu*fl, 0)); lu = float(q['foluz']); c.pon('FoLuz'); S['FoLuz'] = np.ones(3)*(.55 + .45*lu)*(1 + .05*math.sin(t*9)); c.pon('FoCabeza', giro(*q['focab']) @ giro(8*vu, 0, 0)); c.pon('FoBoca'); S['FoBoca'] = np.array([1 + .25*fe, 1 + .5*fe, 1]); c.pon('FoGorro', rz(math.radians(3*math.sin(t*4)))); S['FoGorro'] = np.ones(3)*max(.002, float(q['gorro'])); c.pon('FoSilbato'); S['FoSilbato'] = np.ones(3)*max(.002, float(q['silba']))
    for i, (l, s) in enumerate(LADO):
        c.pon('FoOjo' + l); S['FoOjo' + l] = np.ones(3)*(1 if fe < .5 else .002); c.pon('FoFeliz' + l); S['FoFeliz' + l] = np.ones(3)*max(.002, fe if fe >= .5 else .002); c.pon('FoParp' + l, rx(math.radians(-58 + 62*pa))); S['FoParp' + l] = np.ones(3)*(1.0 if pa > .05 and fe < .5 else .002); c.pon('FoAntena' + l, rz(math.radians(-s*6*math.sin(t*5 + i))))
        c.pon('FoAla' + l, rz(math.radians(s*(vu*42*fl + 4))) @ ry(math.radians(s*(-46*(1 - vu))))); [c.pon(f'FoPata{l}{k}', rz(math.radians(s*(118*br if k == 0 else 10*math.sin(t*6)))) @ rx(math.radians(-8*math.sin(t*7 + i*2 + k)*(1 - br)))) for k in (0, 1)]
    for h_ in m.familia['Foquito']:
        if h_ not in W: c.pon(h_)

SEG_ARO = ((6.35, 0.0, 1.0), (4.25, 2.3, .82), (7.9, 4.2, 1.15))          # en qué tramo de la cola gira cada aro, su fase y su apuro
def aros_en_cola(c, q, t):
    """Los aros giran en la cola como un ula-ula: el borde de adentro siempre la toca. Va al final, cuando la cola ya se movió."""
    W, pos, S = c.W, c.pos, c.S; lla = float(q['lla']); c.ant['Cola9'] = (W['Cola9'], pos['Cola9'])          # para lo que agarra con la punta
    for i, (sg, fa, ap) in enumerate(SEG_ARO[:NAR]):
        e = float(q['enc'][i]); n = f'Aro{i}'
        if e > .001:
            k = int(sg); u = sg - k; a = pos[f'Cola{k}']; b = pos[f'Cola{k + 1}'] if k + 1 < NCOLA else a + W[f'Cola{k}'] @ (COLA[k + 1] - COLA[k]); d = uni(b - a); p = a + (b - a)*u; r = CR[k] + (CR[k + 1] - CR[k])*u; x = W[f'Cola{k}'] @ X; x = uni(x - d*float(x @ d)); y_ = np.cross(d, x); an = float(q['vuelta'])*ap*t*TAU*1.25 + fa; w = x*math.cos(an) + y_*math.sin(an); eje = uni(d + w*.20 + np.cross(d, w)*.10); R = lleva(Y, eje) @ ry(-an*.86); P = p + w*(RAR - .0165 - r); baja = .015 - (P[1] - (RAR + .062*lla)*math.sqrt(max(0.0, 1 - float(eje[1])**2))); P = P + Y*min(max(0.0, baja), 2*(RAR - .0165 - r))          # con la cola cerca del piso, el aro sube por dentro en vez de enterrarse
            if e > .999: W[n], pos[n], S[n] = R, P, np.ones(3)*c.vis
            else: from leon_alba_clips import mezcla_giro; S[n] = S[n]*(1 - e) + np.ones(3)*e; W[n], pos[n] = mezcla_giro(W[n], R, e), pos[n]*(1 - e) + P*e
        c.W.pop(f'LlamaAro{i}', None); c.pon(f'LlamaAro{i}', ry(.25*math.sin(t*13 + i))); S[f'LlamaAro{i}'] = np.ones(3)*max(.002, lla*(1 + .07*math.sin(t*19 + 3*i)))

def montar(m):
    m.raiz = 'Salamandra'; m.objetos = dict(COSAS); m.casa = dict({k: NADAP if k.startswith('piedra') else NADA for k in COSAS}, **{f'clava{i}': CARCAJ[i] for i in range(3)}, pelota=pelota(), semaforo=SEMAFORO, foquito=lugar('raiz', (.02, 1.60, .30)), bombin=CABEZA)
    m.cara, m.extra, m.final = cara, extra, aros_en_cola; m.tobillo, m.bola, m.taco, m.gpie = A_J[1], PLANTA, ATRAS - .02, GPIE; m.apoya = ['Cadera', 'Cintura', 'Pecho', 'Cabeza', 'MusloD', 'MusloI', 'BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI', 'PiernaD', 'PiernaI', 'PieD', 'PieI', 'PuntaD', 'PuntaI']
    m.cuelga = [(f'Cola{i}', 3.4 - .12*i, .80, 36, .5, .05) for i in range(NCOLA)] + [('PuntaX', 2.6, .28, 70, 1.3, .12), ('PuntaY', 2.9, .28, 70, 1.3, .12), ('Cartel', 1.7, .16, 34, .5, .10), ('PanueloB', 2.6, .30, 80, 1.6, .10), ('Gola', 5.0, .35, 9, .1, .0)]
    fam = lambda n: [n] + [k for h in m.orden if m.piezas[h]['padre'] == n for k in fam(h)]; m.familia = {'Foquito': fam('Foquito')}; m.rebota = []; m.salta = {}; m.dueno = {}; return m

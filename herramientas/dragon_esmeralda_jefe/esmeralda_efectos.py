"""Efectos del Dragón Esmeralda. Todo se calcula desde el segundo t (nada se acumula), así cada cuadro se puede filmar suelto.
FX: mallas de tamaño fijo que se reescriben en cada cuadro (marcas, luz, cristales, piedras). Post: humo, brillo y chispas pintados sobre la foto con la distancia de cada punto."""
import bpy, math, numpy as np
from set3d import *
from forma import *
from esmeralda_huesos import RX, RY, RZ, entre, entra, pulso, camp

VERDE_L = np.array([.05, 1.0, .40]); CLARO = np.array([.55, 1.0, .72]); ROJO = np.array([1.0, .035, .02]); ROJO2 = np.array([1.0, .22, .10]); HIELO = np.array([.80, 1.0, .90]); ORO_L = np.array([1.0, .62, .18]); GEMA_L = np.array(hx('16c46c'))
def ejes(d): m = marco(d); return np.stack([m[0], m[1]], 1)
def azar(sem): return np.random.default_rng(int(sem) % (2**31))
def ruido1(x, sem=0):
    """Ruido suave de una dimensión."""
    x = np.asarray(x, float) + sem*17.31; i = np.floor(x); f = x - i; h = lambda k: np.modf(np.sin(k*127.1 + 311.7)*43758.5453)[0]; f = f*f*(3 - 2*f); return h(i)*(1 - f) + h(i + 1)*f
def ruido2(x, y, sem=0):
    x = np.asarray(x, float) + sem*7.7; y = np.asarray(y, float); i, j = np.floor(x), np.floor(y); f, g = x - i, y - j; h = lambda a, b: np.modf(np.abs(np.sin(a*127.1 + b*311.7)*43758.5453))[0]; f = f*f*(3 - 2*f); g = g*g*(3 - 2*g); return (h(i, j)*(1 - f) + h(i + 1, j)*f)*(1 - g) + (h(i, j + 1)*(1 - f) + h(i + 1, j + 1)*f)*g

class Dina:
    def __init__(s, nombre, cap, mat, sombra=True):
        s.cap = cap; me = bpy.data.meshes.new(nombre); s.me = me; me.vertices.add(cap*3); me.loops.add(cap*3); me.polygons.add(cap); me.loops.foreach_set('vertex_index', np.arange(cap*3, dtype=np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, cap*3, 3, dtype=np.int32)); me.vertices.foreach_set('co', np.zeros(cap*9, np.float32)); me.update(calc_edges=True); s.o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(s.o); me.materials.append(mat)
        if not sombra: s.o.visible_shadow = False; s.o.visible_diffuse = False
        for n, t, d in (('Col', 'FLOAT_COLOR', 'CORNER'), ('luz', 'FLOAT', 'CORNER'), ('rep', 'FLOAT_VECTOR', 'POINT'), ('ex', 'FLOAT_VECTOR', 'POINT')): me.attributes.new(n, t, d)
        s.vacia()
    def vacia(s): s.P, s.C, s.L, s.R = [], [], [], []
    def __call__(s, P, T, col, luz=0.0, alfa=None, rep=None):
        """col y alfa: un valor, uno por triángulo, o uno por vértice (si vienen con el largo de P y se pide alfa por vértice)."""
        P = np.asarray(P, float); T = np.asarray(T, int); n = len(T); 
        if not n: return
        C = np.ones((n, 3, 4)); c = np.asarray(col, float); C[..., :3] = c[T] if c.ndim == 2 and len(c) == len(P) and len(P) != n else (c[:, None] if c.ndim == 2 else c)
        if alfa is not None: a = np.asarray(alfa, float); C[..., 3] = a[T] if a.ndim == 1 and len(a) == len(P) and len(P) != n else (a[:, None] if a.ndim == 1 else a)
        l = np.asarray(luz, float); L = np.broadcast_to(l[:, None] if l.ndim == 1 else l, (n, 3)); s.P.append(P[T].reshape(-1, 3)); s.C.append(C.reshape(-1, 4)); s.L.append(L.reshape(-1)); s.R.append((P if rep is None else np.asarray(rep, float))[T].reshape(-1, 3))
    def cierra(s):
        n = sum(len(p) for p in s.P); m = s.cap*3; s.o.hide_render = n == 0; s.usa = n//3
        if n == 0: s.vacia(); return
        P = np.zeros((m, 3)); C = np.zeros((m, 4)); L = np.zeros(m); R = np.zeros((m, 3)); k = min(n, m); P[:k] = np.concatenate(s.P)[:k]; P[k:] = P[k - 1]; C[:k] = np.concatenate(s.C)[:k]; L[:k] = np.concatenate(s.L)[:k]; R[:k] = np.concatenate(s.R)[:k]
        if n > m: print('OJO: se pasó', s.o.name, n//3, s.cap)
        a = s.me.attributes; s.me.vertices.foreach_set('co', B(P).astype(np.float32).reshape(-1)); a['Col'].data.foreach_set('color', C.astype(np.float32).reshape(-1)); a['luz'].data.foreach_set('value', L.astype(np.float32)); a['rep'].data.foreach_set('vector', R.astype(np.float32).reshape(-1)); s.me.update(); s.vacia()

def _mat_luz():
    m, nt = nodos('fx_luz'); c = atr(nt, 'Col'); e = N(nt, 'ShaderNodeEmission', {0: c.outputs['Color'], 1: c.outputs['Alpha']}); t = N(nt, 'ShaderNodeBsdfTransparent'); return fin(m, nt, N(nt, 'ShaderNodeAddShader', {0: e.outputs[0], 1: t.outputs[0]}).outputs[0])
def _mat_marca():
    m, nt = nodos('fx_marca'); c = atr(nt, 'Col'); e = N(nt, 'ShaderNodeEmission', {0: c.outputs['Color'], 1: 1.15}); t = N(nt, 'ShaderNodeBsdfTransparent'); return fin(m, nt, N(nt, 'ShaderNodeMixShader', {0: c.outputs['Alpha'], 1: t.outputs[0], 2: e.outputs[0]}).outputs[0])
def _mat_solido():
    m, nt = nodos('fx_solido'); c = atr(nt, 'Col'); p = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c.outputs['Color'], 'Roughness': .5, 'Emission Color': c.outputs['Color'], 'Emission Strength': atr(nt, 'luz').outputs['Fac']}); return fin(m, nt, p.outputs[0])

_HEX = np.arange(6)*TAU/6
class FX:
    def __init__(s, M):
        s.lz = Dina('fx_luz', 14000, _mat_luz(), False); s.ma = Dina('fx_marca', 6000, _mat_marca(), False); s.so = Dina('fx_solido', 9000, _mat_solido()); s.ge = Dina('fx_gema', 9000, M['gemas']); bpy.context.scene.cycles.transparent_max_bounces = 16; s.nl = 6; s.luces = []; s.cam = V(0, 5, 20); s.post = Post(); s.ro = azar(77)
    def empieza(s, cam): s.cam = np.asarray(cam, float); s.luces = []; s.post.vacia(); [d.vacia() for d in (s.lz, s.ma, s.so, s.ge)]
    def termina(s):
        for d in (s.lz, s.ma, s.so, s.ge): d.cierra()
        s.luces.sort(key=lambda q: -q[2])
        for i in range(s.nl): q = s.luces[i] if i < len(s.luces) else (V(0, -5, 0), (1, 1, 1), 0, .3); setattr(punto(f'fx{i}', q[0], tuple(q[1]), q[2], abs(q[3])), 'visible_glossy', q[3] > 0)          # radio negativo = que no se refleje en los cristales
    def luz(s, p, col, w, r=.35): s.luces.append((np.asarray(p, float), col, w, r)) if w > .5 else None

    # -------------------------------------------------------------- avisos en el suelo (rojo)
    def _anillo(s, x, z, r0, r1, a0, a1, col, y=.055, n=72, ang=(0, 360)):
        a = np.radians(np.linspace(*ang, n + 1)); P = np.concatenate([np.stack([x + r*np.sin(a), np.full(n + 1, y), z + r*np.cos(a)], 1) for r in (r0, r1)]); i = np.arange(n); T = np.concatenate([np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)]); s.ma(P, T, np.asarray(col), 0, np.concatenate([np.full(n + 1, a0), np.full(n + 1, a1)]))
    def circulo(s, x, z, r, prog, vis=1.0, y=.055):
        """Se llena de adentro hacia afuera: cuando el relleno toca el borde, pega."""
        if vis <= .01: return
        s._anillo(x, z, 0, r, .08*vis, .20*vis, ROJO, y); s._anillo(x, z, r*.955, r*1.0, .95*vis, .95*vis, ROJO2, y + .012); p = r*min(1, max(.02, prog)); s._anillo(x, z, 0, p, .05*vis, .36*vis, ROJO, y + .006)
        for k in range(6):                                       # los seis rayos de la esmeralda trapiche, para que se sepa de quién es
            a = k*TAU/6; d = V(math.sin(a), 0, math.cos(a)); l = V(d[2], 0, -d[0])*.028*max(1, r*.4); c = V(x, y + .014, z); P = [c + d*r*.30 + l, c + d*r*.30 - l, c + d*r*.95 - l, c + d*r*.95 + l]; s.ma(P, [(0, 1, 2), (0, 2, 3)], ROJO2, 0, .60*vis)
    def franja(s, x, z, ang, largo, ancho, prog, vis=1.0, y=.055, desde=0.0):
        if vis <= .01: return
        a = math.radians(ang); d = V(math.sin(a), 0, math.cos(a)); l = V(d[2], 0, -d[0]); o = V(x, y, z); q = lambda u0, u1, w0, w1, a0, a1, c, dy=0: s.ma([o + d*u0 + l*w0 + V(0, dy, 0), o + d*u0 + l*w1 + V(0, dy, 0), o + d*u1 + l*w1 + V(0, dy, 0), o + d*u1 + l*w0 + V(0, dy, 0)], [(0, 1, 2), (0, 2, 3)], c, 0, np.array([a0, a0, a1, a1])); w = ancho/2; b = min(.10, ancho*.06)
        q(desde, largo, -w, w, .10*vis, .20*vis, ROJO); q(desde, desde + (largo - desde)*min(1, max(.01, prog)), -w, w, .10*vis, .36*vis, ROJO, .006)
        for k in (-1, 1): q(desde, largo, k*w, k*(w - b), .9*vis, .9*vis, ROJO2, .012)
        q(largo - b, largo, -w, w, .9*vis, .9*vis, ROJO2, .013)
    def cono(s, x, z, ang, ap, r, prog, vis=1.0, y=.055, r0=0.0):
        if vis <= .01: return
        e = (ang - ap/2, ang + ap/2); s._anillo(x, z, r0, r, .09*vis, .20*vis, ROJO, y, 48, e); s._anillo(x, z, r0, r0 + (r - r0)*min(1, max(.02, prog)), .06*vis, .38*vis, ROJO, y + .006, 48, e); s._anillo(x, z, r*.97, r, .92*vis, .92*vis, ROJO2, y + .012, 48, e)
        for a in e: g = math.radians(a); d = V(math.sin(g), 0, math.cos(g)); l = V(d[2], 0, -d[0])*.05; c = V(x, y + .012, z); s.ma([c + d*r0 + l, c + d*r0 - l, c + d*r - l, c + d*r + l], [(0, 1, 2), (0, 2, 3)], ROJO2, 0, .9*vis)

    # -------------------------------------------------------------- luz
    def cinta(s, A, C, col, a, borde=1.0):
        """Cinta de luz entre dos líneas de puntos. a: brillo por punto. Más viva en el lado A."""
        A, C = np.asarray(A, float), np.asarray(C, float); n = len(A); a = np.broadcast_to(np.asarray(a, float), n); P = np.concatenate([A, mz(A, C, .22), C]); i = np.arange(n - 1); T = np.concatenate([np.concatenate([np.stack([i + k*n, i + (k + 1)*n, i + (k + 1)*n + 1], 1), np.stack([i + k*n, i + (k + 1)*n + 1, i + k*n + 1], 1)]) for k in (0, 1)]); s.lz(P, T, np.asarray(col), 0, np.concatenate([a*.2*borde, a, a*0]))
    def onda(s, x, z, r, alto, a, col=VERDE_L, y=.05, n=64, grosor=.8):
        """Onda que corre por el piso: una pared baja que se apaga hacia arriba y un aro plano detrás."""
        if a <= .01 or r <= .05: return
        g = np.linspace(0, TAU, n + 1); d = np.stack([np.sin(g), np.zeros(n + 1), np.cos(g)], 1); c = V(x, y, z); h = alto*(.75 + .5*ruido1(g*4.0, r//1)); s.cinta(c + d*r, c + d*(r - alto*.25) + h[:, None]*V(0, 1, 0), col, a*.42*(.55 + .9*ruido1(g*9 + r, 3)), 5); s.cinta(c + d*r + V(0, .02, 0), c + d*max(.01, r - grosor) + V(0, .02, 0), col, np.full(n + 1, a*.35), 5)
    def haz(s, a, b, r0, r1, f, t, col=VERDE_L, nuc=CLARO, sem=0, punta=True, capas=((1.0, .55), (.55, 1.3), (.22, 4.5))):
        """Chorro de luz con remolino: capas una dentro de otra. El borde de cada capa se apaga según cómo la mira la cámara."""
        if f <= .01: return
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); e = (b - a)/L; m = ejes(e); nu, nv = 26, 20; u = np.linspace(0, 1, nu); g = np.arange(nv)*TAU/nv
        for c, (k, br) in enumerate(capas):
            rr = mz(r0, r1, u)*k*(1 + .10*np.sin(u*L*2.2 - t*26 + c)); U, G = np.meshgrid(u, g, indexing='ij'); ro = ruido2(U*L*.9 - t*13, np.cos(G + U*5 - t*7)*2.0 + 5, sem + c); ro2 = ruido2(U*L*2.3 - t*21, np.sin(G*2 + U*6 - t*9)*2.0 + 5, sem + c + 9); n = m[:, 0]*np.cos(G)[..., None] + m[:, 1]*np.sin(G)[..., None]; R = rr[:, None]*(1 + (.40*(ro - .5) if c < 2 else .15*(ro - .5))); P = a + e*(U*L)[..., None] + n*R[..., None]; vi = uni((s.cam - P).reshape(-1, 3)).reshape(P.shape); q = np.abs((n*vi).sum(-1))**1.7; al = br*f*q*(.35 + 1.1*ro*ro2*2.2 if c < 2 else .8 + .4*ro)*(ss(0, .05, U)*.9 + .1)*((1 - ss(.88, 1, U)*.8) if punta else 1); idx = lambda i, j: i*nv + j % nv; i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv), indexing='ij'); i, j = i.ravel(), j.ravel(); T = np.concatenate([np.stack([idx(i, j), idx(i + 1, j), idx(i + 1, j + 1)], 1), np.stack([idx(i, j), idx(i + 1, j + 1), idx(i, j + 1)], 1)]); s.lz(P.reshape(-1, 3), T, col if c < 1 else (mz(col, nuc, .5) if c == 1 else nuc), 0, al.reshape(-1))
    def bola(s, p, r, f, col=VERDE_L, n=10):
        if f <= .01: return
        p = np.asarray(p, float); g = np.arange(2*n)*TAU/(2*n); la = np.linspace(-math.pi/2, math.pi/2, n + 1); L, G = np.meshgrid(la, g, indexing='ij'); d = np.stack([np.cos(L)*np.sin(G), np.sin(L), np.cos(L)*np.cos(G)], -1); P = p + d*r; vi = uni((s.cam - P).reshape(-1, 3)).reshape(P.shape); q = np.maximum(0, (d*vi).sum(-1))**2.2; m = 2*n; i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij'); i, j = i.ravel(), j.ravel(); k = lambda a, b: a*m + b % m; T = np.concatenate([np.stack([k(i, j), k(i + 1, j), k(i + 1, j + 1)], 1), np.stack([k(i, j), k(i + 1, j + 1), k(i, j + 1)], 1)]); s.lz(P.reshape(-1, 3), T, col, 0, (q*f).reshape(-1))
    def domo(s, p, r, f, col=VERDE_L, n=14):
        """Cáscara de luz: encendida en el borde, casi nada al medio."""
        if f <= .01: return
        p = np.asarray(p, float); m = 3*n; g = np.arange(m)*TAU/m; la = np.linspace(0, math.pi/2, n + 1); L, G = np.meshgrid(la, g, indexing='ij'); d = np.stack([np.cos(L)*np.sin(G), np.sin(L), np.cos(L)*np.cos(G)], -1); P = p + d*r; vi = uni((s.cam - P).reshape(-1, 3)).reshape(P.shape); q = (1 - np.abs((d*vi).sum(-1)))**2.6 + .05; i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij'); i, j = i.ravel(), j.ravel(); k = lambda a, b: a*m + b % m; T = np.concatenate([np.stack([k(i, j), k(i + 1, j), k(i + 1, j + 1)], 1), np.stack([k(i, j), k(i + 1, j + 1), k(i, j + 1)], 1)]); s.lz(P.reshape(-1, 3), T, col, 0, (q*f).reshape(-1))

    # -------------------------------------------------------------- materia
    def cristal(s, base, dire, r, L, k, sem=0, luz=.3, tono=1.0, punta=.28):
        """Esmeralda de seis caras que crece desde la base (k de 0 a 1)."""
        if k <= .01: return
        rg = azar(sem*7919 + 13); P, T, u, c = cristal(np.zeros(3), uni(np.asarray(dire, float)), r*min(1, k*1.6 + .1), L*k, rg, punta=punta); t6 = rg.permutation([.34, .55, .80, 1.05, 1.45, .62]); C = mz(GEMA_L*.35, GEMA_L, np.asarray(u)[:, None])*t6[np.maximum(c, 0) % 6][:, None]; q = np.asarray(u) > .8; C[q] = mz(GEMA_L, hx('7fe0a8'), .45)*t6[(np.maximum(c, 0)[q] + 2) % 6][:, None]; s.ge(P + np.asarray(base, float), T, np.clip(C*tono, 0, 1), luz, rep=P + sem*3.1)
    def racimo(s, x, z, L, k, sem=0, n=7, luz=.3, y=0, abre=.6, r=.17):
        """Corona de cristales: el del medio, alto; los otros, abiertos."""
        if k <= .01: return
        rg = azar(sem*104729 + 7)
        for j in range(n): f = 0 if j == 0 else 1; b = rg.uniform(0, TAU); l = L*(1 if j == 0 else rg.uniform(.35, .75)); kk = min(1.0, max(0, k*1.5 - .5*f*rg.random())); s.cristal(V(x + math.cos(b)*f*L*.16, y - .08, z + math.sin(b)*f*L*.16), V(math.cos(b)*f*rg.uniform(.3, 1)*abre + rg.uniform(-.1, .1), 1, math.sin(b)*f*rg.uniform(.3, 1)*abre + rg.uniform(-.1, .1)), l*r*rg.uniform(.8, 1.15), l, kk, sem*31 + j, luz)
    def piedra(s, p, r, sem=0, giro_=0.0, col=None, luz=0.0, gema=False):
        rg = azar(sem*613 + 3); n = 5; a = np.arange(n)*TAU/n + rg.uniform(0, 1); P = np.concatenate([[[0, -r*rg.uniform(.6, 1), 0]], np.stack([np.cos(a), np.zeros(n) + rg.uniform(-.25, .25, n), np.sin(a)], 1)*r*rg.uniform(.7, 1.15, (n, 1)), [[0, r*rg.uniform(.6, 1.1), 0]]]); P = P @ eje(rg.normal(size=3), giro_*rg.uniform(.6, 1.4) + rg.uniform(0, 6)).T + np.asarray(p, float); T = [t for i in range(n) for t in ((0, 1 + i, 1 + (i + 1) % n), (n + 1, 1 + (i + 1) % n, 1 + i))]; c = (np.array(hx('2d3836'))*rg.uniform(.7, 1.6) if col is None else np.asarray(col, float))*rg.uniform(.7, 1.25, (len(T), 1)); (s.ge if gema else s.so)(P, T, np.clip(c, 0, 1), luz, rep=P)
    def esquirla(s, p, d, r, L, sem=0, luz=.6, col=None):
        """Aguja de esmeralda en vuelo, con doble punta."""
        rg = azar(sem*97 + 5); e = uni(np.asarray(d, float)); m = ejes(e); a = _HEX[::2] + rg.uniform(0, 2); an = np.array([m[:, 0]*math.cos(q) + m[:, 1]*math.sin(q) for q in a])*r; p = np.asarray(p, float); P = np.concatenate([[p - e*L*.38], an + p, [p + e*L*.62]]); T = [t for i in range(3) for t in ((0, 1 + (i + 1) % 3, 1 + i), (4, 1 + i, 1 + (i + 1) % 3))]; c = (GEMA_L if col is None else np.asarray(col, float))*np.array([.6, .5, 1.0, .9, 1.5, 1.3])[:, None]; s.so(P, T, np.clip(c, 0, 1.5), luz)
    def salpica(s, t, p, n, vel, sem=0, tam=.12, g=13.0, vida=1.4, gema=0.4, col=None, dire=None, abre=1.0, piso=.05):
        """Trozos que saltan de un golpe en el segundo 0 y rebotan una vez."""
        if t <= 0 or t > vida: return
        rg = azar(sem*31337 + 11)
        for i in range(n):
            a = rg.uniform(0, TAU); v = V(math.cos(a)*rg.uniform(.2, 1), rg.uniform(.5, 1.25), math.sin(a)*rg.uniform(.2, 1))*vel*rg.uniform(.5, 1.1) if dire is None else (uni(np.asarray(dire, float)) + rg.normal(0, .35*abre, 3))*vel*rg.uniform(.5, 1.2); r = tam*rg.uniform(.35, 1.2); q = np.asarray(p, float) + V(rg.uniform(-.3, .3), 0, rg.uniform(-.3, .3)); y = q[1] + v[1]*t - g*t*t/2; tc = (v[1] + math.sqrt(max(0, v[1]**2 + 2*g*max(0, q[1] - piso))))/g; tt = t
            if t > tc: t2 = t - tc; y = piso + max(0, abs(v[1])*.32*t2 - g*t2*t2/2); tt = tc + (1 - math.exp(-3*t2))/3*.7
            k = r*(1 - ss(vida*.7, vida, t)); esg = rg.random() < gema; s.piedra(V(q[0] + v[0]*tt, max(y, piso), q[2] + v[2]*tt), max(.004, k), sem*100 + i, min(t, tc + .3)*9, col=GEMA_L*rg.uniform(.7, 1.6) if esg else col, luz=.55 if esg else 0)

# ------------------------------------------------------------------ lo que se pinta sobre la foto
def _nubecitas(n=10, w=160):
    import cv2; o = []; rg = azar(4); yy, xx = np.mgrid[0:w, 0:w]/(w - 1)*2 - 1; rr = np.sqrt(xx**2 + yy**2)
    for i in range(n):
        q = np.zeros((w, w), np.float32)
        for k, a in ((5, 1), (10, .55), (22, .28), (44, .14)): q += cv2.resize(rg.random((k, k)).astype(np.float32), (w, w), interpolation=cv2.INTER_CUBIC)*a
        q /= 1.97; f = np.clip(1.0 - rr*1.02 + (q - .5)*1.15, 0, 1); a = ss(.05, .75, f)*(1 - ss(.86, 1.0, rr)); h = cv2.GaussianBlur(f, (0, 0), 4); gy = np.gradient(h, axis=0)*w; gx = np.gradient(h, axis=1)*w; luz = np.clip(.62 + .16*gy + .05*gx, .25, 1.25); o.append((a.astype(np.float32), luz.astype(np.float32)))
    return o
class Post:
    def __init__(s): s.tx = _nubecitas(); s.vacia()
    def vacia(s): s.h, s.b, s.c = [], [], []
    def humo(s, p, r, a, col, sem=0, giro_=0.0): s.h.append((np.asarray(p, float), r, a, np.asarray(col, float), sem, giro_)) if a > .01 and r > .02 else None
    def brillo(s, p, r, a, col=VERDE_L): s.b.append((np.asarray(p, float), r, a, np.asarray(col, float))) if a > .004 else None
    def chispa(s, p, v, largo, a, col=CLARO, w=1.6): s.c.append((np.asarray(p, float), np.asarray(v, float)*largo, a, np.asarray(col, float), w)) if a > .01 else None
    def polvareda(s, t, p, n, r, sem=0, col=(.42, .40, .38), vida=1.6, sube=1.2, a=.55, tam=1.0, anillo=0.0, viento=None):
        """Polvo que se abre de golpe y se queda flotando."""
        if t <= 0 or t > vida: return
        rg = azar(sem*911 + 5); k = t/vida; ab = 1 - math.exp(-5.5*k)
        for i in range(n): g = rg.uniform(0, TAU); d = r*(anillo + (1 - anillo)*math.sqrt(rg.random()))*rg.uniform(.8, 1.1); s.humo(np.asarray(p, float) + V(math.cos(g)*d*ab, .15 + sube*rg.uniform(.1, 1)*ab, math.sin(g)*d*ab) + (0 if viento is None else np.asarray(viento, float)*(1 - math.exp(-2.6*t))/2.6*rg.uniform(.6, 1.3)), tam*rg.uniform(.6, 1.25)*(.45 + .85*ab), a*(1 - k)**1.4*rg.uniform(.6, 1)*min(1, t*20), np.asarray(col)*rg.uniform(.85, 1.15), i + sem, g*30 + t*rg.uniform(-25, 25))
    def chispas(s, t, p, n, vel, sem=0, col=CLARO, vida=.8, g=6.0, a=2.0, dire=None, abre=1.0, w=1.6):
        if t <= 0 or t > vida*1.3: return
        rg = azar(sem*433 + 17)
        for i in range(n): L = vida*rg.uniform(.5, 1.3); d = uni(rg.normal(size=3) + V(0, .5, 0)) if dire is None else uni(uni(np.asarray(dire, float)) + rg.normal(0, .38*abre, 3)); v = d*vel*rg.uniform(.15, 1.25)**1.3; tt = max(0, t - rg.uniform(0, .07)); fr = (1 - math.exp(-2.2*tt))/2.2 + rg.uniform(0, .05); s.chispa(np.asarray(p, float) + v*fr - V(0, g*tt*tt/2, 0), v*math.exp(-2.2*tt) - V(0, g*tt, 0), rg.uniform(.015, .05), a*(1 - t/L)**1.3 if t < L else 0, col, w)
    def motas(s, t, n, caja, col=(1, .8, .5), a=.5, sem=0, sube=.25, tam=.035):
        """Polvillo de luz que flota siempre: da aire y escala."""
        rg = azar(sem + 1); c0, c1 = np.asarray(caja[0], float), np.asarray(caja[1], float); P = rg.random((n, 3)); f = rg.uniform(0, TAU, (n, 3)); w = rg.uniform(.3, 1.1, (n, 3)); P[:, 1] = (P[:, 1] + t*sube*rg.uniform(.4, 1.3, n)/(c1[1] - c0[1])) % 1; Q = c0 + P*(c1 - c0) + np.sin(f + w*t)*.35; al = a*(.35 + .65*np.sin(f[:, 0] + t*w[:, 1]*2.2)**2)*np.sin(np.pi*P[:, 1])**.5; [s.brillo(q, tam*k, e, col) for q, k, e in zip(Q, rg.uniform(.5, 1.5, n), al)]
    def pinta(s, im, z, cam, fov, lejos=600.0):
        """cam = (pos, derecha, arriba, adelante). im lineal; z = distancia de la foto."""
        import cv2; H, W = im.shape[:2]; f = H/2/math.tan(math.radians(fov)/2); pos, r, u, fz = cam; Z = cv2.medianBlur(cv2.erode(z.astype(np.float32), np.ones((3, 3), np.uint8)), 5)*lejos if z is not None else np.full((H, W), 1e6, np.float32); im = im.copy()
        def pr(p): d = p - pos; w = float(d @ fz); return (W/2 + f*float(d @ r)/max(w, 1e-3), H/2 - f*float(d @ u)/max(w, 1e-3), w)
        def caja(x, y, R): x0, x1, y0, y1 = int(max(0, x - R)), int(min(W, x + R + 1)), int(max(0, y - R)), int(min(H, y + R + 1)); return (x0, x1, y0, y1) if x1 - x0 > 0 and y1 - y0 > 0 else None
        L = [(*pr(h[0]), h) for h in s.h]
        for x, y, w, (p, ra, a, col, sem, gi) in sorted([q for q in L if q[2] > .4], key=lambda q: -q[2]):
            R = ra*f/w*1.12
            if R < 1.5 or R > 2.2*W: continue
            q = caja(x, y, R)
            if q is None: continue
            x0, x1, y0, y1 = q; al, lu = s.tx[sem % len(s.tx)]; tw = al.shape[0]; e = tw/(2*R); g = math.radians(gi); c_, s_ = math.cos(g)*e, math.sin(g)*e; M = np.array([[c_, s_, tw/2 + c_*(x0 - x) + s_*(y0 - y)], [-s_, c_, tw/2 - s_*(x0 - x) + c_*(y0 - y)]], np.float32); sz = (x1 - x0, y1 - y0); A = cv2.warpAffine(al, M, sz, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); Lu = cv2.warpAffine(lu, M, sz, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); A = A*a*np.clip((Z[y0:y1, x0:x1] - w + ra*.6)/(ra*1.1), 0, 1)*min(1, max(0, (w - .5)/2.5)); A = A[..., None]; im[y0:y1, x0:x1] = im[y0:y1, x0:x1]*(1 - A) + (col*Lu[..., None])*A
        for p, ra, a, col in s.b:
            x, y, w = pr(p)
            if w < .3: continue
            R = max(1.1, ra*f/w); q = caja(x, y, R*2.4)
            if q is None or R > W: continue
            x0, x1, y0, y1 = q; gx = np.exp(-((np.arange(x0, x1) - x)/R)**2*1.6); gy = np.exp(-((np.arange(y0, y1) - y)/R)**2*1.6); G = np.outer(gy, gx)*a*np.clip((Z[y0:y1, x0:x1] - w + ra)/(ra + .05), 0, 1); im[y0:y1, x0:x1] += (G[..., None]*col*.45).astype(np.float32)
        for p, v, a, col, wd in s.c:
            x, y, w = pr(p); xb, yb, wb = pr(p - v)
            if w < .3 or wb < .3: continue
            l = math.hypot(x - xb, y - yb); n = int(min(24, max(1, l/1.6))); R = max(.8, wd*H/720*min(2.2, 14/w))
            q = caja((x + xb)/2, (y + yb)/2, l/2 + R*3)
            if q is None or l > W/2: continue
            x0, x1, y0, y1 = q; X = np.arange(x0, x1) - x; Y = (np.arange(y0, y1) - y)[:, None]; dx, dy = (xb - x)/max(l, 1e-3), (yb - y)/max(l, 1e-3); h = np.clip(X*dx + Y*dy, 0, l); D = (X - h*dx)**2 + (Y - h*dy)**2; G = np.exp(-D/(R*R))*a*(1 - .85*h/max(l, 1e-3))*(Z[y0:y1, x0:x1] > w - .15); im[y0:y1, x0:x1] += (G[..., None]*col).astype(np.float32)
        return im

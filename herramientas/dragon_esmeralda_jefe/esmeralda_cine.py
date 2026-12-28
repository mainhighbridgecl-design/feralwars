"""El rodaje: junta cumbre, dragón, gato, efectos, cámara y letras. Cada toma es una función del segundo t; un cuadro se puede filmar solo."""
import sys, os, math, pickle, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from set3d import *; from esmeralda_huesos import *; from forma import *
import esmeralda_arena as ea, esmeralda_clips as C; from esmeralda_efectos import *; from heroe import Gato; import set3d as s3; from esmeralda_huesos import mezcla
AQUI = os.path.dirname(os.path.abspath(__file__)); FPS = 24
TOMAS = {}; ORDEN = []
def toma(nombre, dur, **k):
    def d(f): TOMAS[nombre] = (dur, f, k); ORDEN.append(nombre); return f
    return d

class Cuento:
    """Lo que hace el gato: clips=[(t, clip, velocidad)], pasos=[(t, x, z)], mira=ángulo, función(t) o (x, z) al que mira, alto=función(t)."""
    def __init__(s, G, clips, pasos, mira=(0, 0), alto=None, voltea=None): s.G, s.c, s.p, s.m, s.a, s.v = G, clips, pasos, mira, alto or (lambda t: 0), voltea
    def donde(s, t): x = ks(t, *[(a, b) for a, b, c, *m in [(*q[:3], *q[3:]) for q in s.p]]) if len(s.p) > 1 else s.p[0][1]; z = ks(t, *[(q[0], q[2]) for q in s.p]) if len(s.p) > 1 else s.p[0][2]; return V(x, s.a(t), z)
    def rumbo(s, t, x): m = s.m(t) if callable(s.m) else s.m; return m if np.ndim(m) == 0 else math.degrees(math.atan2(m[0] - x[0], m[1] - x[2]))
    def _v(s, i, t, R, x):
        t0, n, v = s.c[i]; d = s.G.g.dura(n); q = (t - t0)*v; q = q % d if n.endswith('_loop') else min(q, d - .01); return s.G(n, max(0, q), R, x)
    def __call__(s, t):
        x = s.donde(t); R = RY(s.rumbo(t, x)); R = R @ s.v(t) if s.v else R; i = max(j for j, q in enumerate(s.c) if q[0] <= max(t, s.c[0][0])); P = s._v(i, t, R, x); k = (t - s.c[i][0])/.13
        if i and k < 1: P = mz(s._v(i - 1, t, R, x), P, ss(0, 1, k))
        return P

class Cine:
    def __init__(s, W=1280, H=720, spp=5):
        s.W, s.H = W, H; s.sc = limpio(W, H, spp, rebotes=2); s.A = ea.Arena(); s.g = pickle.load(open('/tmp/esm_g.pkl', 'rb')); s.Ac = Actor(); s.piv = np.array([s.Ac.p[n] for n in s.Ac.NOM]); s.ix = s.Ac.ix; D = pickle.load(open('/tmp/esm_h.pkl', 'rb')); s.anc = D['anclas']
        s.luz0 = dict(cuerpo=0, piel=0, gemas=.30, corazon=1.3, costura=.5, ojos=None, vela=.03); s.M = {k: MallaB(k, s.g[k], s.A.M[k], k in ('vela', 'ojos'), s.luz0[k]) for k in s.g}; s.G = Gato(); s.mg = MallaB('gato', s.G.grupo, simple('gato', rug=.55, atrib=True)); s.F = FX(s.A.M); s._mascaras(); s.fant = None; s.col0 = {k: s.g[k]['col'] for k in s.g}; s.crist = 0.0
        import esmeralda as e; s.e = e; cb = e.cb; s.pt = dict(boca=('cabeza', cb(0, -.10, 1.02)), garganta=('cabeza', cb(0, -.12, .25)), corazon=('pecho', s.anc['corazon'][0] + V(0, 0, .12)), ojoI=('ojoI', s.Ac.p['ojoI'] + V(-.18, .02, .15)), ojoD=('ojoD', s.Ac.p['ojoD'] + V(.18, .02, .15)), frente=('cabeza', cb(0, .42, .30)))
        for l in 'DI': s.pt['mano' + l] = ('garra' + l, s.Ac.q['garra' + l] + V(0, .05, .25)); s.pt['ala' + l] = (f'dedo02{l}', s.Ac.q[f'dedo02{l}']); s.pt['muneca' + l] = ('ala2' + l, s.Ac.p['ala2' + l]); s.pt['pie' + l] = ('pie' + l, s.Ac.q['pie' + l])
        s.pt['cola'] = ('cola13', s.Ac.q['cola13']); s.pt['lomo'] = ('lomo2', s.Ac.p['lomo2'] + V(0, .9, 0)); s.pt['cristI'] = ('hombroI', s.Ac.p['hombroI'] + V(-.35, .9, .2))
    def _mascaras(s):
        """De dónde a dónde corre la luz por debajo de las escamas: 0 en el corazón, 1 en la boca; y la distancia al corazón para las heridas."""
        e = {}; c = s.anc['corazon'][0]
        for k in s.g:
            P = s.g[k]['P'][s.g[k]['T']].reshape(-1, 3); d = np.linalg.norm(P - c, axis=1); e[k] = dict(d=d, z=P[:, 2], y=P[:, 1], n=len(P))
            if k in ('piel', 'cuerpo'):
                cam = np.array([s.Ac.p[f'cuello{i}'] for i in range(8)] + [s.Ac.p['cabeza'], s.Ac.p['cabeza'] + V(0, .1, 1.3)]); D = np.linalg.norm(P[:, None] - cam[None], axis=2) if len(P) < 2e5 else np.stack([np.linalg.norm(P - q, axis=1) for q in cam], 1); w = 1/(D + .05)**6; w /= w.sum(1, keepdims=True); e[k]['u'] = w @ np.linspace(.12, 1, len(cam)); e[k]['cu'] = ss(1.25, .62, D.min(1)); bajo = np.clip(1.0 - (P[:, 1] - np.interp(P[:, 2], cam[:, 2], cam[:, 1]))*1.6, .12, 1); e[k]['cu'] = e[k]['cu']*bajo
        s.mk = e
    def punto(s, n, R, X): h, p = s.pt[n]; i = s.ix[h]; return X[i] + R[i] @ (p - s.piv[i])
    def viste(s, R, X):
        for k in s.g: s.M[k].pon(viste(s.g[k], R, X, s.piv))
    def brillos(s, t, q):
        """q: cora (corazón), garg (0..1.3 hasta dónde llegó la luz por el cuello), gf (su fuerza), heridas, ojo, furia, crist (0..1 vuelto esmeralda)."""
        co = q.get('cora', 1.0); s.M['corazon'].brillo(np.full(s.mk['corazon']['n'], 1.3*co)); he = q.get('heridas', 1.0); d = s.mk['gemas']['d']; ol = .75 + .25*np.sin(d*2.2 - t*4.0); s.M['gemas'].brillo(.30*he*ol); s.M['costura'].brillo(np.full(s.mk['costura']['n'], .5*he)); gu, gf = q.get('garg', 0), q.get('gf', 0); fu = q.get('furia', 0); cr = q.get('crist', 0)
        for k, f in (('piel', 2.6), ('cuerpo', .30)):
            m = s.mk[k]; L = np.zeros(m['n'])
            if gf > 0: L = L + f*gf*m['cu']*ss(gu + .06, gu - .16, m['u'])*(.7 + .3*np.sin(m['u']*22 - t*20))
            if fu > 0: L = L + (f*.16 if k == 'piel' else .015)*fu*(.55 + .45*np.sin(m['d']*1.9 - t*5.5))
            if cr > 0: fr = cr*11.5; L = L + ((.03 if k == 'cuerpo' else .08)*(m['d'] < fr) + 1.6*np.exp(-((m['d'] - fr)/.35)**2)*(cr < .995))
            s.M[k].brillo(L)
        if cr != s.crist:
            for k in ('cuerpo', 'piel', 'vela', 'ojos'):
                g = s.g[k]; c = s.col0[k]; dc = s.mk[k]['d'].reshape(-1, 3).mean(1); m = ss(cr*11.5 + .1, cr*11.5 - .5, dc)[:, None]; lum = c @ np.array([.3, .6, .1]); ge_ = GEMA_L*(.24 + 1.7*np.clip(lum, 0, .6))[:, None] + .02; A = np.ones((len(c)*3, 4), np.float32); A[:, :3] = np.repeat(np.clip(c*(1 - m) + ge_*m, 0, 1), 3, 0); s.M[k].me.attributes['Col'].data.foreach_set('color', A.reshape(-1)); s.M[k].me.update()
            s.crist = cr
        oj = q.get('ojo', 1.0); br = np.repeat(s.g['ojos']['br'], 3); s.M['ojos'].brillo(br*oj*(1 - .8*cr))
    def fantasma(s, R, X, a):
        """Su reflejo: el mismo dragón hecho de luz verde."""
        if s.fant is None:
            m, nt = nodos('fantasma'); c = atr(nt, 'Col').outputs['Color']; lw = N(nt, 'ShaderNodeLayerWeight', {'Blend': .30}); em = N(nt, 'ShaderNodeEmission', {0: s3.mezcla(nt, lw.outputs['Facing'], (.02, .42, .19), (.35, 1.0, .62)), 1: 1.0}); tr = N(nt, 'ShaderNodeBsdfTransparent'); s.fv = N(nt, 'ShaderNodeValue'); gl = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .08, 'Metallic': .2, 'Coat Weight': 1.0, 'Coat Roughness': .03, 'Emission Color': s3.mezcla(nt, lw.outputs['Facing'], (.01, .30, .13), (.20, 1.0, .50)), 'Emission Strength': mate(nt, 'MULTIPLY_ADD', mate(nt, 'POWER', lw.outputs['Facing'], 2.0), .75, .07)}); ru = N(nt, 'ShaderNodeTexNoise', {'Vector': atr(nt, 'rep').outputs['Vector'], 'Scale': 1.1, 'Detail': 2.0}); vis = mate(nt, 'LESS_THAN', ru.outputs[0], mate(nt, 'MULTIPLY_ADD', s.fv.outputs[0], .62, .20)); fin(m, nt, N(nt, 'ShaderNodeMixShader', {0: vis, 1: tr.outputs[0], 2: gl.outputs[0]}).outputs[0]); lum = {k: s.g[k]['col'] @ np.array([.3, .6, .1]) for k in s.g}; s.fant = {k: MallaB('f_' + k, {**s.g[k], 'col': np.clip(GEMA_L*(.30 + 2.4*np.clip(lum[k], 0, .6))[:, None], 0, 1)}, m, False, 0) for k in ('piel', 'cuerpo', 'vela', 'gemas', 'ojos')}
            for o in s.fant.values(): o.o.visible_shadow = False
        import bpy; bpy.context.scene.cycles.transparent_max_bounces = 200 if .01 < a < .995 else 16          # al deshacerse hay muchas capas transparentes: con pocas sale negro
        for k, o in s.fant.items(): o.o.hide_render = a <= .01; (o.pon(viste(s.g[k], R, X, s.piv)) if a > .01 else None)
        s.fv.outputs[0].default_value = a
    def rueda(s, nombre, cuadros, salida, letras=True, dice=False):
        import cv2; dur, f, kw = TOMAS[nombre]; S = Escena(s, dur, kw); f(S); n = int(round(dur*FPS)); cuadros = [i for i in (range(n) if cuadros is None else cuadros) if i < n]
        if S.fant_f is None and s.fant is not None:
            for o in s.fant.values(): o.o.hide_render = True
        R, X = s.Ac.hornea(S.drag, dur + .09, FPS, S.calienta); R2 = X2 = None; S.R, S.X, S._pt = R, X, {}
        if S.fant_f: R2, X2 = s.Ac.hornea(S.fant_f, dur + .02, FPS, .5)
        for i in cuadros:
            t0 = time.time(); t = i/FPS; F = s.F; r, x = R[i], X[i]; pos, mira, fov, *gi = S.cam(t); gi = gi[0] if gi else 0; am = sum(a*math.exp(-(t - g)*5.5) for g, a in S.golpes if t >= g); q = am*.11*(1 if S.lejos is None else S.lejos); pos = np.asarray(pos, float) + V(math.sin(t*83), math.sin(t*97 + 1), math.sin(t*71 + 2))*q; mira = np.asarray(mira, float) + V(math.sin(t*89 + 2), math.sin(t*101), 0)*q; F.empieza(pos); pu = lambda n: s.punto(n, r, x)
            s.viste(r, x); s.brillos(t, S.brillo(t)); ira, alba, fz = S.luz(t); s.A.luces(ira, alba, fz); s.A.estrella(S.piso(t)); hv = S.huevo(t); s.A.huevo.brillo_cara(np.full(len(s.A.huevo.g['T']), hv)); s.A.cria.pon((s.A.cria.g['P'] - ea.HUEVO)*(1 + .035*latido(t) + S.cria(t)) + ea.HUEVO); cl = S.clave(t); area('clave', cl[0], cl[1], cl[2], cl[3], cl[4] if len(cl) > 4 else 4.0); ct = S.contra(t); area('contra', ct[0], ct[1], ct[2], ct[3], 5.0)
            if S.gato: s.mg.o.hide_render = False; s.mg.pon(S.gato(t))
            else: s.mg.o.hide_render = True
            if S.fant_f: s.fantasma(R2[i], X2[i], S.fant_a(t))
            S.fx(t, F, pu); cv = pu('corazon'); F.luz(cv, (.25, 1, .55), 26*S.brillo(t).get('cora', 1.0), .25); F.termina(); cam = camara(pos, mira, fov, gi, S.foco(t, pu) if S.foco else None, S.f); t1 = time.time(); im, z = dispara(); t2 = time.time(); F.post.motas(t, S.motas, ((-14, .2, -10), (14, 9, 14)), S.mota_col(ira, alba), .42, 3); im = F.post.pinta(im, z, cam, fov); ex = S.expo(t); o = guarda_np(im, ex, S.bloom, S.grado(t)); o = S.letras(o, t) if letras else o; cv2.imwrite(f'{salida}/{nombre}_{i:04d}.jpg', o[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95]); dice and print(nombre, i, f'arma {t1 - t0:.2f} foto {t2 - t1:.2f} pinta {time.time() - t2:.2f}', 'tris', s.F.lz.usa, s.F.so.usa, s.F.ge.usa, flush=True)

def guarda_np(im, exp, bloom, grado):
    im = florece(im, 1.0, bloom); o = tono_cine(im, exp); h, w = o.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; v = 1 - .30*ss(.62, 1.25, np.sqrt(((xx/w - .5)*2)**2*.8 + ((yy/h - .5)*2)**2*.7)); o = o*v[..., None]; sat, con_, som = grado; l = o.mean(-1, keepdims=True); o = np.clip(l + (o - l)*sat, 0, 1); o = np.clip(o + con_*(o - .18)*(1 - o)*o*4*.5, 0, 1) + np.asarray(som)*(1 - l)**4; return (srgb(np.clip(o, 0, 1))*255 + .5).astype(np.uint8)

_F = {}
def letra(n, t):
    from PIL import ImageFont
    if (n, t) not in _F: f = ImageFont.truetype(f'{AQUI}/{n[0]}', t); (f.set_variation_by_axes([n[1]]) if n[1] else None); _F[(n, t)] = f
    return _F[(n, t)]
MB, MM, CA, CR = ('Montserrat.ttf', 800), ('Montserrat.ttf', 600), ('Cardo-Bold.ttf', None), ('CrimsonText-SemiBold.ttf', None); CRI = ('CrimsonText-Italic.ttf', None)
class Escena:
    def __init__(s, cine, dur, kw):
        s.c = cine; s.dur = dur; s.kw = kw; s.gato = None; s.golpes = kw.get('golpes', []); s.fant_f = None; s.fant_a = lambda t: 0; s.f = kw.get('f'); s.foco = None; s.calienta = kw.get('calienta', .8); ira = kw.get('ira', 0); s.ira = ira; s.luz = lambda t: (ira, kw.get('alba', 0), 1.0); s.piso = lambda t: .30 + .10*math.sin(t*2.2) if ira < .5 else .9 + .25*math.sin(t*3); s.huevo = lambda t: 1.1 + .35*latido(t); s.bloom = .42; s.cria = lambda t: 0.0; s.expo = lambda t: 1.0; s.motas = 70; s.mota_col = lambda i, a: (1, .72, .42) if i < .5 else (.35, 1, .62); s.grado = lambda t: (1.06, .35, (0, 0, 0)); s.lejos = 1.0
        s.clave = lambda t: ((5, 8, 14), (0, 4, 3), (1, .90, .78) if ira < .5 else (.78, 1, .92), 800 if ira < .5 else 900); s.contra = lambda t: ((-8, 7, -7), (0, 4, 1), (1, .62, .36) if ira < .5 else (.35, 1, .66), 500 if ira < .5 else 700); s.brillo = lambda t: dict(cora=1.0 + .25*latido(t)) if ira < .5 else dict(cora=1.6 + .5*latido(t*1.5), heridas=3.2, furia=1.0, ojo=1.8); s.fx = lambda t, F, pu: None; s.cam = lambda t: ((8, 3, 14), (0, 3, 2), 42); s.drag = lambda t: C.idle(t)
        s.rot = kw.get('rotulo'); s.sub = kw.get('sub', []); s.extra = None
    def camk(s, *K, suave='s'):
        """Cámara por claves: (t, pos, mira, fov, giro)."""
        K = [(k[0], np.array([*k[1], *k[2], k[3], k[4] if len(k) > 4 else 0], float), *([suave] if j else [])) for j, k in enumerate(K)]; s.cam = lambda t: (lambda v: (v[:3], v[3:6], float(v[6]), float(v[7])))(ks(t, *K) if len(K) > 1 else K[0][1])
    def en(s, n, t):
        """Dónde está (o estaba) un punto del dragón en el segundo t."""
        if n not in s._pt: s._pt[n] = np.array([s.c.punto(n, r, x) for r, x in zip(s.R, s.X)])
        P = s._pt[n]; q = np.clip(t*FPS, 0, len(P) - 1.001); i = int(q); f = q - i; a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; return .5*(2*b + (c - a)*f + (2*a - 5*b + 4*c - d)*f*f + (3*b - a - 3*c + d)*f**3)
    def dire(s, n, t, d=(0, 0, 1)): i = min(len(s.R) - 1, int(round(t*FPS))); return s.R[i][s.c.ix[n]] @ np.asarray(d, float)
    def estela(s, F, n, t, t0, t1, a=2.5, cola=.17, hacia=None, ancho=.5, col=VERDE_L, dy=0.0, gira=None):
        """Medialuna de luz por donde pasó un punto, entre t0 y t1."""
        fin_ = min(t, t1); ini = max(t0, t - cola)
        if t < t0 or ini >= fin_ - .004: return
        T = np.linspace(ini, fin_, 14); A = np.array([s.en(n, q) for q in T]) + V(0, dy, 0); C_ = np.array([s.en(hacia, q) for q in T]) if hacia else np.zeros_like(A) + V(0, 1, 0); d = C_ - A; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; u = np.linspace(0, 1, 14); F.cinta(A, A + d*(ancho*u**.7)[:, None], col, a*u**1.5*(1 - ss(t1, t1 + cola, t)), 3)
    def letras(s, o, t):
        from PIL import Image, ImageDraw, ImageFilter
        h = o.shape[0]; e = h/720; im = Image.fromarray(o); capa = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa); hay = False
        if s.rot:
            num, nom, tip = (*s.rot, None)[:3]; a = entra(t, .10, .40)*(1 - entra(t, s.dur - .25, s.dur - .02)); x0, y0 = 44*e - (1 - entra(t, .10, .45))*26*e, 40*e
            if a > .01:
                hay = True; A = int(255*a); x = x0
                if num is not None:
                    r = 27*e; cx, cy = x0 + r, y0 + r; P = [(cx + r*math.sin(k*TAU/6), cy - r*math.cos(k*TAU/6)) for k in range(6)]; d.polygon(P, fill=(8, 60, 40, int(A*.86))); [d.line([(cx + r*.52*math.sin(k*TAU/6), cy - r*.52*math.cos(k*TAU/6)), P[k]], fill=(110, 240, 170, int(A*.55)), width=max(1, int(1.6*e))) for k in range(6)]; d.line(P + [P[0], P[1]], fill=(120, 245, 180, A), width=max(2, int(2.6*e)), joint='curve'); f = letra(MB, int(24*e)); d.text((cx, cy + 1*e), str(num), font=f, fill=(255, 255, 255, A), anchor='mm'); x = x0 + 2*r + 16*e
                f = letra(MB, int((32 if num is not None else 30)*e)); d.text((x, y0 + (19 if tip else 27)*e), nom, font=f, fill=(255, 255, 255, A), anchor='lm')
                if tip: d.text((x + 1*e, y0 + 48*e), tip, font=letra(MM, int(17.5*e)), fill=(196, 246, 216, int(A*.95)), anchor='lm')
        for t0, t1, tx, *cl in s.sub:
            a = pulso(t, t0, t0 + .22, t1 - .3, t1)
            if a > .01: hay = True; d.text((im.size[0]/2, h - 66*e), tx, font=letra(CR, int(37*e)), fill=(255, 246, 226, int(255*a)) if not cl else (*cl[0], int(255*a)), anchor='mm')
        if hay: so = capa.split()[3].filter(ImageFilter.GaussianBlur(5*e)); so = so.point(lambda v: min(255, int(v*1.5))); im.paste((0, 12, 8), (int(1*e), int(3*e)), so.point(lambda v: int(v*.80))); im.paste(capa, (0, 0), capa)
        if s.extra: im = s.extra(im, t)
        return np.asarray(im)
def latido(t, T=1.15): f = (t/T) % 1; return math.exp(-((f - .10)/.055)**2) + .6*math.exp(-((f - .30)/.065)**2)

if __name__ == '__main__':
    # python3 esmeralda_cine.py carpeta W H spp toma[:t,t,..|:a-b] ...
    import esmeralda_guion

"""Renderiza un GLB por piezas (como el del Espectro) en una pose de animación, sin Godot."""
import sys, os, ctypes, math, subprocess, tempfile, hashlib, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import leer, acc
def _compilar():
    fuente = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rast.c')
    h = hashlib.md5(open(fuente, 'rb').read()).hexdigest()[:10]
    so = os.path.join(tempfile.gettempdir(), f'feral_rast_{h}.so')
    if not os.path.exists(so):
        subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', fuente, '-o', so])
    return so
_lib = ctypes.CDLL(_compilar())
_lib.raster.argtypes = [ctypes.c_int]*3 + [ctypes.c_void_p]*5
_lib.raster_alfa.argtypes = [ctypes.c_int]*3 + [ctypes.c_void_p]*7

def q2m(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def slerp(a, b, f):
    a = np.asarray(a, float); b = np.asarray(b, float)
    d = float(np.dot(a, b))
    if d < 0: b = -b; d = -d
    if d > 0.9995:
        r = a + f*(b-a); return r/np.linalg.norm(r)
    th = math.acos(d); s = math.sin(th)
    return (math.sin((1-f)*th)*a + math.sin(f*th)*b)/s

def srgb2lin(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)

class Escena:
    def __init__(self, ruta=None, jb=None):
        self.j, self.b = jb if jb else leer(ruta)
        j, b = self.j, self.b
        self.nodos = j['nodes']
        self.padre = {}
        for i, n in enumerate(self.nodos):
            for c in n.get('children', []): self.padre[c] = i
        self.prims = {}
        for mi, me in enumerate(j['meshes']):
            L = []
            for p in me['primitives']:
                P = acc(j, b, p['attributes']['POSITION']).astype(np.float64)
                idx = acc(j, b, p['indices']).reshape(-1) if 'indices' in p else np.arange(len(P))
                C = acc(j, b, p['attributes']['COLOR_0'])[:, :3].astype(np.float64) if 'COLOR_0' in p['attributes'] else None
                L.append((P, idx.reshape(-1, 3), C, p.get('material')))
            self.prims[mi] = L
        self.anims = {}
        for a in j.get('animations', []):
            chs = []
            for ch in a['channels']:
                s = a['samplers'][ch['sampler']]
                T = acc(j, b, s['input']).reshape(-1)
                V = acc(j, b, s['output']).astype(np.float64)
                chs.append((ch['target']['node'], ch['target']['path'], T, V, s.get('interpolation', 'LINEAR')))
            self.anims[a['name']] = (chs, max(c[2][-1] for c in chs))

    def duracion(self, nombre):
        return self.anims[nombre][1]

    def pose(self, nombre=None, t=0.0):
        return self.componer(self.locales(nombre, t))

    def locales(self, nombre=None, t=0.0):
        """Corrimiento, giro y escala de cada nodo respecto de su padre (para mezclar dos clips antes de componer)."""
        loc = {}
        for i, n in enumerate(self.nodos):
            loc[i] = [np.array(n.get('translation', [0, 0, 0]), float),
                      np.array(n.get('rotation', [0, 0, 0, 1]), float),
                      np.array(n.get('scale', [1, 1, 1]), float)]
        if nombre:
            chs, dur = self.anims[nombre]
            for nodo, path, T, V, interp in chs:
                k = int(np.searchsorted(T, t, side='right')) - 1
                if k < 0: v = V[0]
                elif k >= len(T)-1: v = V[-1]
                else:
                    f = (t - T[k])/(T[k+1]-T[k])
                    if interp == 'STEP': v = V[k]
                    elif path == 'rotation': v = slerp(V[k], V[k+1], f)
                    else: v = V[k] + f*(V[k+1]-V[k])
                ix = {'translation': 0, 'rotation': 1, 'scale': 2}[path]
                loc[nodo][ix] = np.array(v, float)
        return loc

    def componer(self, loc):
        mundo = {}
        def M(i):
            if i in mundo: return mundo[i]
            t_, r, s = loc[i]
            m = np.eye(4); m[:3, :3] = q2m(r)*s[None, :]; m[:3, 3] = t_
            if i in self.padre: m = M(self.padre[i]) @ m
            mundo[i] = m; return m
        for i in range(len(self.nodos)): M(i)
        return mundo

    def triangulos(self, mundo, ocultar=()):
        Ps, Cs, Es, As = [], [], [], []
        mats = self.j['materials']
        for i, n in enumerate(self.nodos):
            if 'mesh' not in n or n['name'] in ocultar: continue
            m = mundo[i]
            if abs(np.linalg.det(m[:3, :3])) < 1e-9: continue
            for P, idx, C, mat in self.prims[n['mesh']]:
                W = P @ m[:3, :3].T + m[:3, 3]
                md = mats[mat] if mat is not None else {}
                pb = md.get('pbrMetallicRoughness', {})
                base = np.array(pb.get('baseColorFactor', [1, 1, 1, 1])[:3])
                em = np.array(md.get('emissiveFactor', [0, 0, 0]))*md.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1.0)
                col = (C if C is not None else np.ones((len(P), 3)))*base
                tri = W[idx]
                alfa = float(pb.get('baseColorFactor', [1, 1, 1, 1])[3]) if md.get('alphaMode') == 'BLEND' else 1.0
                Ps.append(tri); Cs.append(col[idx].mean(1)); Es.append(np.repeat(em[None, :], len(idx), 0)); As.append(np.full(len(idx), alfa))
        if not Ps: return np.zeros((0, 3, 3)), np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0)
        return np.concatenate(Ps), np.concatenate(Cs), np.concatenate(Es), np.concatenate(As)

def camara(giro=-0.22, altura=0.31, distancia=3.15, foco=(0, 0.84, 0)):
    foco = np.array(foco, float)
    pos = foco + distancia*np.array([math.sin(giro)*math.cos(altura), math.sin(altura), math.cos(giro)*math.cos(altura)])
    f = foco - pos; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return pos, r, u, f

def _dir_luz(rx, ry):
    rx, ry = math.radians(rx), math.radians(ry)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    return (Ry @ Rx) @ np.array([0, 0, -1.0])

LUCES = [(_dir_luz(-47, 36), srgb2lin([0xee/255, 0xf4/255, 1.0])*1.36),
         (_dir_luz(-24, -146), srgb2lin([0x70/255, 0x9d/255, 1.0])*2.9)]
AMBIENTE = srgb2lin([0xba/255, 0xcf/255, 0xee/255])*0.65

def fondo(W, H, c1=(0x46, 0x58, 0x77), c2=(0x2a, 0x36, 0x4c)):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx-W/2)/(W*0.7))**2 + ((yy-H*0.42)/(H*0.8))**2)
    d = np.clip(d, 0, 1)[..., None]
    c1 = np.array(c1, np.float32)[None, None, ::-1]; c2 = np.array(c2, np.float32)[None, None, ::-1]
    return (c1*(1-d) + c2*d).astype(np.uint8)

_lib.sprites.argtypes = [ctypes.c_int]*3 + [ctypes.c_void_p]*6 + [ctypes.c_int]
_lib.quads.argtypes = [ctypes.c_int]*3 + [ctypes.c_void_p]*6 + [ctypes.c_int]
_TEX = None
def _texturas():
    global _TEX
    if _TEX is None:
        import texturas
        _TEX = texturas.para_c(64)
    return _TEX

def render(esc, mundo, W=640, H=720, cam=None, fov=44.0, ss=2, ocultar=(), bg=None, brillo=1.0, sombra=True,
           particulas=None, planos=None, luces=(), glow=1.0):
    pos, r, u, f = cam if cam is not None else camara()
    tri, col, em, alf = esc.triangulos(mundo, ocultar)
    WW, HH = W*ss, H*ss
    img = np.zeros((HH, WW, 3), np.float32); emi = np.zeros((HH, WW, 3), np.float32)
    zb = np.full((HH, WW), 1e9, np.float32)
    imt = np.zeros((HH, WW, 3), np.float32); cob = np.zeros((HH, WW), np.float32)
    suma = np.zeros((HH, WW, 3), np.float32)
    foc = (HH/2)/math.tan(math.radians(fov)/2)
    def proj(P):
        rel = P - pos; zc = rel @ f; xc = rel @ r; yc = rel @ u
        zc2 = np.maximum(zc, 1e-6)
        return WW/2 + xc/zc2*foc, HH/2 - yc/zc2*foc, zc
    if len(tri):
        n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); nl = np.linalg.norm(n, axis=1, keepdims=True); n = n/np.maximum(nl, 1e-12)
        cen = tri.mean(1); vista = pos[None, :] - cen
        n = np.where((np.sum(n*vista, 1) < 0)[:, None], -n, n)
        luz = np.repeat(AMBIENTE[None, :], len(tri), 0)
        for d, c in LUCES:
            luz = luz + np.clip(-(n @ d), 0, None)[:, None]*c[None, :]
        for lp, lc, le, la in luces:
            dv = np.asarray(lp)[None, :] - cen; dist = np.linalg.norm(dv, axis=1); l = dv/np.maximum(dist, 1e-6)[:, None]
            att = np.clip(1 - dist/la, 0, 1)**2
            luz = luz + (np.clip(np.sum(n*l, 1), 0, None)*att*le)[:, None]*np.asarray(lc)[None, :]
        lit = col*luz*0.62
        sx, sy, zc = proj(tri.reshape(-1, 3)); sx = sx.reshape(-1, 3); sy = sy.reshape(-1, 3); zc = zc.reshape(-1, 3)
        T3 = np.stack([sx, sy, zc], -1).astype(np.float32)
        op = alf >= 0.999
        lit2 = lit + np.where(op[:, None], 0.0, em*0.22)
        C2 = np.concatenate([lit2, em], 1).astype(np.float32)
        T = np.ascontiguousarray(T3[op]).reshape(-1); C = np.ascontiguousarray(C2[op]).reshape(-1)
        _lib.raster(WW, HH, int(op.sum()), T.ctypes.data, C.ctypes.data, zb.ctypes.data, img.ctypes.data, emi.ctypes.data)
        if (~op).any():
            orden = np.argsort(-T3[~op][:, :, 2].mean(1))
            Tt = np.ascontiguousarray(T3[~op][orden]).reshape(-1); Ct = np.ascontiguousarray(C2[~op][orden]).reshape(-1)
            At = np.ascontiguousarray(alf[~op][orden].astype(np.float32))
            _lib.raster_alfa(WW, HH, len(At), Tt.ctypes.data, Ct.ctypes.data, At.ctypes.data, zb.ctypes.data, imt.ctypes.data, emi.ctypes.data, cob.ctypes.data)
    TEX = _texturas(); TS = TEX.shape[1]
    if planos:
        Q = []
        for esq, tex, colr, aditivo in planos:
            E = np.asarray(esq, float)
            lado = max(np.linalg.norm(E[1] - E[0]), np.linalg.norm(E[3] - E[0]))
            nd = 1 if lado < 0.25 else 6        # los grandes se parten para que la textura no se deforme
            for i in range(nd):
                for k in range(nd):
                    us = [i/nd, (i + 1)/nd, (i + 1)/nd, i/nd]; vs = [k/nd, k/nd, (k + 1)/nd, (k + 1)/nd]
                    pts = np.array([E[0]*(1 - a)*(1 - b) + E[1]*a*(1 - b) + E[2]*a*b + E[3]*(1 - a)*b for a, b in zip(us, vs)])
                    sx, sy, zc = proj(pts)
                    fila = []
                    for m in range(4): fila += [sx[m], sy[m], zc[m], us[m], vs[m]]
                    Q.append(fila + [tex] + list(colr) + [1.0 if aditivo else 0.0])
        Q = np.ascontiguousarray(np.array(Q, np.float32)).reshape(-1)
        _lib.quads(WW, HH, len(Q)//26, Q.ctypes.data, zb.ctypes.data, suma.ctypes.data, imt.ctypes.data, cob.ctypes.data, TEX.ctypes.data, TS)
    if particulas is not None and len(particulas['pos']):
        P = particulas
        sx, sy, zc = proj(P['pos'])
        rad = P['tam']*0.5/np.maximum(zc, 1e-3)*foc
        rot = np.asarray(P['rot'], float).copy()
        est = np.ones(len(rot)) if 'estira' not in P else np.asarray(P['estira'], float)
        if 'dir' in P:
            al = est > 1.001
            if al.any():
                d = np.asarray(P['dir'], float)[al]
                sx2, sy2, _ = proj(P['pos'][al] + d*0.05)
                rot[al] = np.arctan2(sy2 - sy[al], sx2 - sx[al])
        S = np.stack([sx, sy, zc, rad, rot, P['tex'], P['col'][:, 0], P['col'][:, 1], P['col'][:, 2], P['col'][:, 3],
                      P['add'].astype(np.float32), P['suave'], est], 1).astype(np.float32)
        ok = (zc > 0.05) & (P['col'][:, 3] > 0.002)
        S = S[ok]; add = P['add'][ok]
        mezcla = S[~add]; mezcla = mezcla[np.argsort(-mezcla[:, 2])]
        S = np.ascontiguousarray(np.concatenate([mezcla, S[add]]))
        _lib.sprites(WW, HH, len(S), S.ctypes.data, zb.ctypes.data, suma.ctypes.data, imt.ctypes.data, cob.ctypes.data, TEX.ctypes.data, TS)
    mask = (zb < 1e8)
    if bg is None: bg = fondo(WW, HH)
    fondo_lin = srgb2lin(bg[..., ::-1].astype(np.float32)/255.0).astype(np.float32)/1.25
    if sombra and len(tri):
        Pp = tri.reshape(-1, 3); sel = Pp[:, 1] > 0.2
        if sel.any():
            c = np.median(Pp[sel], 0); c[1] = 0.0
            rad = float(np.percentile(np.linalg.norm((Pp[sel] - c)[:, [0, 2]], axis=1), 60))*0.6
            ang = np.linspace(0, 2*math.pi, 48)
            ring = c[None, :] + np.stack([np.cos(ang)*rad, np.zeros_like(ang), np.sin(ang)*rad], 1)
            qx, qy, _ = proj(ring)
            pts = np.stack([qx, qy], 1).astype(np.int32)
            sh = np.zeros((HH, WW), np.float32); cv2.fillPoly(sh, [pts], 1.0)
            sh = cv2.resize(sh, (WW//4, HH//4), interpolation=cv2.INTER_AREA); sh = cv2.GaussianBlur(sh, (0, 0), 5)
            sh = cv2.resize(sh, (WW, HH))*0.30
            fondo_lin = fondo_lin*(1 - sh[..., None])
    lin = np.where(mask[..., None], img + emi*0.22, fondo_lin)
    lin = lin*(1 - cob[..., None]) + imt
    lin = lin + suma
    fuente = emi*np.maximum(mask, cob)[..., None]*0.22 + suma*0.55
    q = cv2.resize(fuente, (WW//4, HH//4), interpolation=cv2.INTER_AREA)
    g1 = cv2.GaussianBlur(q, (0, 0), 2.0*ss); g2 = cv2.GaussianBlur(q, (0, 0), 7.0*ss); g3 = cv2.GaussianBlur(q, (0, 0), 16.0*ss)
    lin = lin + cv2.resize(g1*0.55 + g2*0.45 + g3*0.3, (WW, HH))*glow
    lin = lin/(1 + lin*0.35)*1.25*brillo
    out = np.where(lin <= 0.0031308, lin*12.92, 1.055*np.power(np.clip(lin, 0, None), 1/2.4) - 0.055)
    out = cv2.resize(np.clip(out, 0, 1).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    return (np.clip(out, 0, 1)*255).astype(np.uint8)

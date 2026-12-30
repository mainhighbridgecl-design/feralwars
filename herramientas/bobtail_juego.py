"""El Bobtail japonés jugable, él y ella, en el formato del juego: <salida>/gato_gato_rubio[_hembra]/modelo.glb, datos.json y efectos.glb.

    python3 herramientas/bobtail_juego.py el|ella [--a=carpeta]         (antes hay que hornear: deja piel_*.npz, H_*.pkl, ejes_*.json y sale_*.json en BOBTAIL_DATOS)

Es mau_juego.py con lo propio del samurái: sus rarezas, qué es acero, oro, laca y cordón en su ropa, y sus huesos guía (Mandoble y Vaina). Lo demás va igual, con las
mismas formas para elegir (var_*) y la misma manera de guardar los colores, para que el juego lo lea sin cambios.
"""
import colorsys, json, math, os, pickle, struct, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
from prismas import cuat, _claves_utiles
from scipy.spatial import cKDTree
import ctypes, meshoptimizer as mo
from meshoptimizer import simplifier as _sm
_f = _sm.lib.meshopt_simplifyWithAttributes; _z, _pf, _pu = ctypes.c_size_t, ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint); _f.restype = _z; _f.argtypes = [_pu, _pu, _z, _pf, _z, _z, _pf, _z, _pf, _z, ctypes.POINTER(ctypes.c_ubyte), _z, ctypes.c_float, ctypes.c_uint, _pf]          # el paquete no declara los tipos
DATOS = os.environ.get('BOBTAIL_DATOS', '/tmp/evb'); LUZ = np.array([.30, .59, .11])
ROL = {'acero': 1, 'oro': 2, 'tela': 3, 'cuero': 4}; RANURAS = ('armadura', 'pantalones', 'zapatos', 'casco', 'arma')
srgb = lambda c: np.where(np.asarray(c, float) <= .0031308, np.asarray(c, float)*12.92, 1.055*np.maximum(np.asarray(c, float), 1e-9)**(1/2.4) - .055)
lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float)/12.92, ((np.asarray(c, float) + .055)/1.055)**2.4)
# los tonos de cada rareza: [el del medio, el de los cantos claros] de plata, oro, tela y cuero. «superior» es el modelo tal cual
RAREZAS = {
    'el': {'normal': {1: ((.34, .33, .33), (.62, .60, .58)), 2: ((.40, .29, .18), (.68, .53, .36)), 3: ((.30, .20, .15), (.58, .42, .32)), 4: ((.22, .20, .20), (.46, .43, .42))},      # hierro viejo y laca café
           'epico': {1: ((.46, .56, .82), (.92, .97, 1.0)), 2: ((.52, .58, .70), (.96, .98, 1.0)), 3: ((.07, .16, .46), (.24, .46, .88)), 4: ((.10, .09, .17), (.32, .30, .48))},        # azul marino y plata
           'legendario': {1: ((.80, .54, .12), (1.0, .91, .46)), 2: ((.80, .54, .12), (1.0, .91, .46)), 3: ((.74, .69, .60), (1.0, .98, .93)), 4: ((.42, .03, .05), (.82, .18, .15))}},   # laca blanca, carmesí y oro
    'ella': {'normal': {1: ((.36, .35, .35), (.64, .62, .60)), 2: ((.42, .31, .20), (.72, .57, .40)), 3: ((.27, .24, .24), (.54, .49, .47)), 4: ((.38, .30, .25), (.68, .57, .48))},
             'epico': {1: ((.52, .56, .80), (.95, .97, 1.0)), 2: ((.55, .58, .70), (.97, .98, 1.0)), 3: ((.05, .30, .36), (.24, .66, .70)), 4: ((.30, .50, .58), (.70, .90, .94))},          # verde agua y plata
             'legendario': {1: ((.80, .54, .12), (1.0, .91, .46)), 2: ((.80, .54, .12), (1.0, .91, .46)), 3: ((.52, .03, .08), (.88, .20, .22)), 4: ((.76, .66, .56), (1.0, .96, .90))}}}
PESO_AREA = 1.0                                                                                                 # los ribetes finos traen muchas caras chicas: con menos de 1 ganaban la votación y la ropa salía dorada
SIN_LUZ = ('Petalo', 'PielLuz', 'OrejaLuz')
lu_ = lambda C: C @ LUZ
def papeles(z):
    """De qué está hecha cada cara de la ropa, su color de siempre (sRGB) y qué tan clara es respecto de las de su clase."""
    MN = [str(x) for x in z['MN']]; RA = [str(x) for x in z['RA']]; MT, R = z['MT'], z['R']; base = np.array([MN[i] for i in range(len(MN))]); C = np.clip(srgb(z['C']), 0, 1); mx, mi = C.max(1), C.min(1); sa = np.where(mx > 0, (mx - mi)/np.maximum(1e-6, mx), 0); d = np.maximum(1e-6, mx - mi)
    h = np.where(mx == C[:, 0], ((C[:, 1] - C[:, 2])/d) % 6, np.where(mx == C[:, 1], (C[:, 2] - C[:, 0])/d + 2, (C[:, 0] - C[:, 1])/d + 4))*60; es = lambda *n: np.isin(MT, [i for i, x in enumerate(MN) if x in n]); eq = np.isin(R, [i for i, x in enumerate(RA) if x in RANURAS]); r = np.zeros(len(C), np.int8)
    viva = es('Laca') & eq & (mx > .34); ella = bool(viva.any()) and ((h > 230) & (h < 322) & (sa > .14))[viva].mean() > .3          # la laca de ella es ciruela; la de él, roja
    if ella: r[es('Laca', 'Tela') & (h > 225) & (h < 318) & (sa > .14)] = 3; r[es('Tela') & ((h >= 318) | (h < 12)) & (sa > .20)] = 4
    else: r[es('Laca', 'Tela') & ((h < 24) | (h > 338)) & (sa > .36)] = 3; r[es('Tela') & (h > 185) & (h < 290) & (sa > .16)] = 4
    r[es('Metal') & (sa <= .25)] = 1; r[es('Metal') & (h > 20) & (h < 66) & (sa > .25)] = 2; r[~eq] = 0
    A = z['T']; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); lu = C @ LUZ; k = np.zeros(len(C), np.float32); med = {}
    for v in (1, 2, 3, 4):
        q = np.nonzero(r == v)[0]
        if len(q): o = q[np.argsort(lu[q])]; w = np.cumsum(ar[o]); med[v] = float(lu[o[np.searchsorted(w, w[-1]/2)]]); k[q] = lu[q]/med[v]
    return r, C, k, med
def pinta(r, C, k, tonos):
    """Lo mismo que hace el sombreador: los colores de otra rareza."""
    o = C.copy()
    for v, (m, c) in tonos.items(): q = r == v; x = k[q][:, None]; m, c = np.array(m), np.array(c); o[q] = np.where(x < 1, m*x, m + (c - m)*np.clip((x - 1)/1.1, 0, 1))
    return np.clip(o, 0, 1)

# ------------------------------------------------------------------------------ aligerar una malla que se dobla
# lo de aquí es sin contar los mechones, que tienen su propia forma liviana (ver baratos)
CUENTA = {'': (8200, 3500, 1800), 'var_entera': (620, 260, 90), 'var_mordida': (660, 280, 94), 'var_cicatriz': (240, 120, 40), 'var_jopo': (400, 180, 60), 'var_patillas': (0, 0, 0), 'armadura': (10600, 4600, 1200), 'pantalones': (4800, 2500, 520), 'zapatos': (1500, 560, 170), 'casco': (3700, 1500, 480), 'arma': (3300, 1250, 360), 'sin_armadura': (1500, 700, 330), 'sin_pantalones': (160, 90, 50), 'sin_zapatos': (420, 200, 90), 'sin_casco': (900, 420, 170), 'con_armadura': (760, 300, 0), 'con_pantalones': (480, 200, 0), 'con_zapatos': (420, 160, 0), 'con_casco': (420, 160, 0),
          'armadura_epico': (352, 200, 100), 'casco_epico': (176, 90, 50), 'arma_epico': (528, 240, 100), 'armadura_legendario': (360, 200, 110), 'casco_legendario': (900, 400, 150), 'zapatos_legendario': (176, 88, 48), 'arma_legendario': (132, 80, 40)}
CUENTA_ELLA = {**CUENTA, '': (8000, 3400, 1750), 'armadura': (11000, 4700, 1250), 'casco': (3900, 1600, 440), 'arma': (3500, 1300, 360), 'pantalones': (4600, 2300, 520)}
def cuida(n, nivel):
    """Cuánto hay que cuidar cada pieza: la cara manda; de lejos, lo que hace la silueta."""
    b = n[:-1] if n[-1] in 'DI' else n
    if nivel == 2 and n.startswith(('Dientes', 'Arrugas', 'Bigotes', 'Rubor', 'ParpadoB', 'PupilaG', 'Lengua', 'Colmillo', 'Pestana', 'Feliz')): return 0
    if n.startswith('Bigotes'): return (2.8, 2.2)[nivel]                                          # con menos cuidado se cortaban y las puntas quedaban en el aire
    P = dict(Ojo=2.0, Pupila=2.4, PupilaG=1.8, Parpado=1.7, ParpadoB=1.3, Ceja=1.6, Feliz=1.6, Hocico=1.7, Comisura=1.8, Colmillo=1.4, Rubor=1.2, Oreja=1.5, Mano=1.2, Dedos=1.2, Puntas=1.2, Pulgar=1.2, Garra=1.2, Nariz=2.0, PielCabeza=1.8, Mandibula=1.4, PielCola=1.2, Gorro=1.35, Capa=1.35, Pelerina=1.15, PlumaC0=1.3, Mandoble=1.7, Vaina=1.4, Casco=1.25, Cresta=1.2, Carcaj=1.3, Capucha=1.2)
    return P.get(n, P.get(b, 1.0))*(1.35 if nivel and (b in ('Oreja', 'PielCola', 'PielCabeza', 'Capa', 'Gorro') or n.startswith(('Mandoble', 'Vaina'))) else 1)*(1.6 if nivel == 2 and n.startswith(('Mandoble', 'Vaina', 'Ojo')) else 3.2 if nivel == 2 and n == 'Piel' else .7 if nivel == 2 and n.startswith('Oreja') else 1)
TOSCAS = ('Pelerina', 'Gorro', 'Capa', 'Manga', 'Astro', 'Hombrera', 'PlumaC', 'Jubon', 'Pano', 'Faldon', 'Lino', 'Lado', 'Cinto', 'Bolsa', 'Soga', 'Frasco', 'Bufanda', 'ColaB', 'Vaina', 'Correa')
TOSCAS_1 = ('PlumaC',)
def aligera(A, total, nivel, nom, tosca=False, ella=False):
    """A: dict con T (n,3,3), C color sRGB, K clase de material (no se mezclan), J pieza, B y W por vértice. Devuelve lo mismo con unos `total` triángulos."""
    n = len(A['T'])
    pe = np.array([cuida(nom[j], nivel) for j in range(len(nom))]); vale = pe[A['J']] > 0
    if not vale.all(): A = {k: (v[np.repeat(vale, 3)] if k in 'BW' else v[vale]) for k, v in A.items()}
    if tosca and nivel == 2:                                                                     # de lejos, los bordados de luz se vuelven manchones: afuera
        q = ~((A['K'] >= 40) & np.array([nom[j].startswith(TOSCAS) for j in A['J']])); A = {k: (v[np.repeat(q, 3)] if k in 'BW' else v[q]) for k, v in A.items()}
    n = len(A['T'])
    if n <= total: return A
    V_ = A['T'].reshape(-1, 3); cl = A['J'].astype(np.int64)*4 + np.where(A['K'] >= 40, 2, A['K'] >> 1 & 1);          # la luz y la tinta no se mezclan con nada; lo demás se suelda y cada cara vota de qué es
    key = np.concatenate([np.round(V_/2e-4).astype(np.int64), np.repeat(cl, 3)[:, None]], 1); _, pr, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); f = inv.reshape(-1, 3); X = V_[pr]; nv = len(X)
    cv = np.zeros((nv, 3)); w = np.zeros(nv); ar = np.linalg.norm(np.cross(A['T'][:, 1] - A['T'][:, 0], A['T'][:, 2] - A['T'][:, 0]), axis=1) + 1e-12
    for i in range(3): np.add.at(cv, f[:, i], A['C']*ar[:, None]); np.add.at(w, f[:, i], ar)
    cv = (cv/w[:, None]).astype(np.float32); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); G = []
    for j in np.unique(A['J']):
        q = np.nonzero(ok & (A['J'] == j))[0]
        if not len(q): continue
        ind = f[q].reshape(-1); u, ii = np.unique(ind, return_inverse=True); G.append((j, u, ii.reshape(-1).astype(np.uint32), np.ascontiguousarray((X[u] - X[u].mean(0)).astype(np.float32)), np.ascontiguousarray(cv[u]), pe[j]))
    pc = np.full(3, (.012, .022, .030)[nivel], np.float32); op = mo.SIMPLIFY_ERROR_ABSOLUTE | mo.SIMPLIFY_PRUNE
    tosco = {j for j, *_ in G if tosca and nom[j].startswith(TOSCAS if nivel == 2 else TOSCAS_1 if nivel == 1 and ella else ('nada',))}
    def con(e):
        R = []
        for j, u, ii, x, c, p in G:
            sal = np.zeros(len(ii), np.uint32)
            if j in tosco: k = mo.simplify_sloppy(sal, ii, x, target_index_count=0, target_error=float(e/p/max(1e-6, np.ptp(x, axis=0).max()))); R.append((j, u[sal[:k]].reshape(-1, 3))); continue
            k = mo.simplify_with_attributes(sal, ii, x, c, pc, target_index_count=0, target_error=float(e/p), options=op)
            R.append((j, u[sal[:k]].reshape(-1, 3)))
        return R
    if nivel == 2:                                                                               # de lejos cada pieza tiene su cuota según lo que se ve de ella: con un error parejo el pelo se comía la cuenta y desaparecían brazos, orejas y arco
        arj = np.bincount(A['J'], ar, minlength=len(nom)); w = np.array([max(arj[j], .004)**.62*p for j, *_, p in G]); tope = np.array([len(ii)//3 for _, _, ii, *_ in G], float); cu_ = np.zeros(len(G)); libre_ = np.ones(len(G), bool); queda = float(total)
        for _ in range(12):
            cu_[libre_] = queda*w[libre_]/w[libre_].sum(); ll = libre_ & (cu_ > tope)
            if not ll.any(): break
            cu_[ll] = tope[ll]; libre_ &= ~ll; queda = total - cu_[~libre_].sum()
            if not libre_.any(): break
        R = []
        for (j, u, ii, x, c, p), n_ in zip(G, cu_):
            n_ = max(int(n_), 8); sal = np.zeros(len(ii), np.uint32)
            if len(ii)//3 <= n_: R.append((j, u[ii].reshape(-1, 3))); continue
            k = mo.simplify_with_attributes(sal, ii, x, c, pc, target_index_count=3*n_, target_error=.05, options=op)
            if k > 3*n_*1.15 or k == 0: sal = np.zeros(len(ii), np.uint32); k = mo.simplify_sloppy(sal, ii, x, target_index_count=3*n_, target_error=1.0)
            R.append((j, u[sal[:k]].reshape(-1, 3)))
        b = 0.0
    else:
        a, b = 1e-5, .3
        for _ in range(18):
            e = math.sqrt(a*b); R = con(e)
            if sum(len(t) for _, t in R) > total: a = e
            else: b = e
        R = con(b)
    print('      error %.1f mm' % (b*1000), end=''); F2 = np.concatenate([t for _, t in R]); J2 = np.concatenate([np.full(len(t), j) for j, t in R]); T2 = X[F2]; nn = np.cross(T2[:, 1] - T2[:, 0], T2[:, 2] - T2[:, 0]); la = np.linalg.norm(nn, axis=1); g = la > 1e-10; F2, J2, T2, nn = F2[g], J2[g], T2[g], nn[g]/la[g][:, None]
    # el color de cada cara nueva: votan las viejas de su misma clase que tenía encima
    ce = A['T'].mean(1); on = np.cross(A['T'][:, 1] - A['T'][:, 0], A['T'][:, 2] - A['T'][:, 0]); on = on/np.maximum(1e-12, np.linalg.norm(on, axis=1))[:, None]; k2 = np.repeat(cl, 3)[pr][F2[:, 0]]; C2 = np.zeros((len(F2), 3)); ex = {'K': np.zeros(len(F2), A['K'].dtype)}; pun = np.array([[1/3]*3, [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]])
    aro = np.linalg.norm(np.cross(A['T'][:, 1] - A['T'][:, 0], A['T'][:, 2] - A['T'][:, 0]), axis=1); aro = aro/aro.mean() + .02
    fino = np.array([x.startswith(('Pelerina', 'Gorro', 'Capa', 'Pano', 'Faldon', 'Lino', 'Jubon', 'Bufanda', 'Pelerina', 'Petalo', 'Tunica', 'Faldon', 'Capucha', 'Velo', 'Manga', 'Capa', 'Pano', 'Punta', 'Corona', 'Tocado', 'Diadema', 'Loto')) for x in nom])           # prendas con ribete de oro: el ribete es un hilo
    for c in np.unique(k2):
        m, o = np.nonzero(k2 == c)[0], np.nonzero(cl == c)[0]; tr = cKDTree(np.concatenate([ce[o]*60, on[o]*.9], 1)); I_, W_ = [], []
        for b_ in pun: d, i = tr.query(np.concatenate([(b_ @ T2[m])*60, nn[m]*.9], 1), k=min(14, len(o))); I_.append(o[i.reshape(len(m), -1)]); W_.append(aro[I_[-1]]**PESO_AREA/(d.reshape(len(m), -1)**2 + .02))
        I_, W_ = np.concatenate(I_, 1), np.concatenate(W_, 1); kv = A['K'][I_]; W_ = np.where((kv < 40) & (kv//4 == 2) & fino[A['J'][I_]], W_*.38, W_); g_ = np.zeros(len(m), kv.dtype); me_ = np.full(len(m), -1.0)                                                          # gana la clase de material que más pesa ahí, y el color es el de esas caras
        for v_ in np.unique(kv): x_ = (W_*(kv == v_)).sum(1); q_ = x_ > me_; g_[q_] = v_; me_[q_] = x_[q_]
        W_ = W_*(kv == g_[:, None]); C2[m] = (A['C'][I_]*W_[..., None]).sum(1)/W_.sum(1)[:, None]; ex['K'][m] = g_
    v = F2.reshape(-1); return dict(T=T2, C=C2, J=J2, B=A['B'][pr][v], W=A['W'][pr][v], **ex)

class Glb:
    def __init__(s): s.buf, s.bv, s.ac = bytearray(), [], []
    def dato(s, a, tipo, comp, objetivo=None, mm=False, norm=False):
        while len(s.buf) % 4: s.buf.append(0)
        a = np.ascontiguousarray(a); s.bv.append(dict(buffer=0, byteOffset=len(s.buf), byteLength=a.nbytes, **({'target': objetivo} if objetivo else {}))); s.buf.extend(a.tobytes()); d = dict(bufferView=len(s.bv) - 1, componentType=comp, count=len(a), type=tipo)
        if norm: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in np.atleast_1d(a.min(0))]; d['max'] = [float(x) for x in np.atleast_1d(a.max(0))]
        s.ac.append(d); return len(s.ac) - 1
    def guarda(s, ruta, g):
        while len(s.buf) % 4: s.buf.append(0)
        g.update(accessors=s.ac, bufferViews=s.bv, buffers=[dict(byteLength=len(s.buf))]); js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4); os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(s.buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(s.buf), 0x004E4942) + s.buf)
        return (28 + len(js) + len(s.buf))/1048576

def a_la_vista(q, z, ropas):
    """Qué caras se ven alguna vez: se dobla la malla en varias poses y se la mira desde 26 lados, con cada ropa."""
    sys.path[:0] = [AQUI + '/bobtail_pelicula']; import estudio as CI, ctypes, tempfile, subprocess, hashlib
    src = r'''#include <math.h>
    void ids(int n,const float*P,const int*id,int S,float*Z,int*I){ for(int t=0;t<n;t++){ const float*v=P+9*t; float ar=(v[3]-v[0])*(v[7]-v[1])-(v[6]-v[0])*(v[4]-v[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar; float a0=fminf(v[0],fminf(v[3],v[6])),a1=fmaxf(v[0],fmaxf(v[3],v[6])),b0=fminf(v[1],fminf(v[4],v[7])),b1=fmaxf(v[1],fmaxf(v[4],v[7])); int x0=(int)fmaxf(0,floorf(a0)),x1=(int)fminf(S-1,ceilf(a1)),y0=(int)fmaxf(0,floorf(b0)),y1=(int)fminf(S-1,ceilf(b1));
      for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f,a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<-.02f||b<-.02f||c<-.02f) continue; float zz=a*v[2]+b*v[5]+c*v[8]; if(zz>Z[y*S+x]){ Z[y*S+x]=zz; I[y*S+x]=id[t]; } } } }'''
    f = os.path.join(tempfile.gettempdir(), 'esfve_' + hashlib.md5(src.encode()).hexdigest()[:10])
    if not os.path.exists(f + '.so'): open(f + '.c', 'w').write(src); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', f + '.so', f + '.c', '-lm'], check=True)
    L = ctypes.CDLL(f + '.so'); a = CI.Actor(q, esc=1.0); ve = np.zeros(len(a.T), bool); S_ = 900; D = []; g = math.pi*(3 - math.sqrt(5))
    for i in range(26): y = 1 - 2*(i + .5)/26; r = math.sqrt(1 - y*y); D.append(np.array([r*math.cos(g*i), max(-.55, y), r*math.sin(g*i)]))
    poses = [('Idle', 1.0), ('Correr', .1), ('Risa', .5), ('Sorpresa', .5), ('Tajo_del_cerezo', .3), ('Enojo', 1.4), ('Se_estira', 1.4), ('Dormido', 1.0), ('Corte_ascendente', .3), ('Ataque1', .3), ('Saludo', .8), ('Cae', .6), ('Tristeza', 1.8)]
    for ropa, sin in [(r, 'var_mordida') for r in ropas] + [(ropas[0], 'var_entera')]:                    # la oreja entera y la mordida van de a una: juntas se tapan entre ellas
        a.formas = {'var_entera', 'var_mordida', 'var_cicatriz', 'var_jopo', 'var_patillas'} - {sin}
        for c, t in poses:
            p = a.pose(c, t); W, X = a.huesos(p); M = np.zeros((len(W), 3, 4)); M[:, :, :3] = W; M[:, :, 3] = X - np.einsum('nij,nj->ni', W, a.pv); vis = a.caras(ropa) & (np.abs(W).max((1, 2)) > .01)[a.B[::3, 0]]; q_ = np.nonzero(vis)[0]; v = (q_[:, None]*3 + np.arange(3)).ravel(); P, B, w = CI.f32(a.T.reshape(-1, 3)[v]), np.ascontiguousarray(a.B[v]), CI.f32(a.W[v]); o = np.zeros_like(P); Mf = CI.f32(M); CI.CI._lib().dobla(len(P), CI.pt(P), CI.pt(B), CI.pt(w), CI.pt(Mf), CI.pt(o)); ce = (o.min(0) + o.max(0))/2; lado = np.linalg.norm(o.max(0) - o.min(0))
            for d in D:
                d = d/np.linalg.norm(d); x = np.cross([0, 1, 0], d); x /= max(1e-6, np.linalg.norm(x)); y = np.cross(d, x); s = CI.f32(np.stack([(o - ce) @ x*S_/lado + S_/2, (o - ce) @ y*S_/lado + S_/2, (o - ce) @ d], 1)); Z = np.full(S_*S_, -9e9, np.float32); I = np.full(S_*S_, -1, np.int32); id_ = q_.astype(np.int32); L.ids(len(q_), CI.pt(s) if False else ctypes.c_void_p(s.ctypes.data), ctypes.c_void_p(id_.ctypes.data), S_, ctypes.c_void_p(Z.ctypes.data), ctypes.c_void_p(I.ctypes.data)); ve[np.unique(I[I >= 0])] = True
    return ve

def exporta(q, sal):
    t0 = time.time(); z = dict(np.load(f'{DATOS}/piel_{q}.npz')); H = pickle.load(open(f'{DATOS}/H_{q}.pkl', 'rb')); D = json.load(open(f'{DATOS}/ejes_{q}.json')); hu = [str(x) for x in z['hu']]; RA = [str(x) for x in z['RA']]; MN = [str(x) for x in z['MN']]; pa, pv, es = z['pa'].copy(), z['pv'].astype(float), z['es'].astype(float); n = len(hu); T, B, W = z['T'], z['B'].copy(), z['W']; PZ = z['PZ']
    import bobtail_vivo as G; z['TI'] = np.zeros(len(T), np.float32); fx = np.array([h.startswith(G.EFECTOS) for h in hu]); r, C, k, med = papeles(z); import bobtail_tonos as TO; r5, _, _, med5 = TO.clases(z, RANURAS); r = np.where((r == 0) & (r5 > 0) & (r5 != TO.IRIS), r5, r); med = {**med, **med5}; nomb = np.array(hu)
    # ---- los huesos que nunca se mueven respecto de su madre se funden con ella
    mueve = np.zeros(n, bool); ix = {h: i for i, h in enumerate(hu)}
    for nom, (TT, fps, P) in H.items():
        for p in P[::2]:
            for h, o in p.items():
                i = ix.get(h)
                if i is None or mueve[i]: continue
                if ('r' in o and np.abs(np.asarray(o['r']) - np.eye(3)).max() > .0015) or ('t' in o and o['t'] is not None and np.abs(np.asarray(o['t'], float)).max() > .0006) or ('s' in o and np.abs(np.asarray(o['s'], float) - es[i]).max() > .003): mueve[i] = True
    GU = ('Mandoble', 'Vaina', 'DedosD', 'DedosI', 'ManoD', 'ManoI', 'Cabeza'); mueve |= fx | (pa < 0) | np.array([h in GU for h in hu]) | (es != 1); va_a = np.arange(n)
    for i in range(n):
        j = i
        while not mueve[j] and pa[j] >= 0: j = pa[j]
        va_a[i] = j
    usa_fx = {h for nom, (TT, fps, P) in H.items() for p in P for h, o in p.items() if fx[ix[h]] and np.max(np.abs(o.get('s', es[ix[h]]))) > .03}; fuera = np.array([fx[i] and hu[i] not in usa_fx for i in range(n)]); viven = [i for i in range(n) if va_a[i] == i and not fuera[i]]; nue = {i: k_ for k_, i in enumerate(viven)}; print(q, 'huesos', n, '->', len(viven), 'efectos sin usar', [hu[i] for i in np.nonzero(fuera)[0]])
    padre = {i: (va_a[pa[i]] if pa[i] >= 0 else -1) for i in viven}; B = np.array([nue.get(int(va_a[i]), 0) for i in range(n)], np.int64)[B]
    # cuatro huesos por vértice, sin repetidos
    W4 = np.zeros((len(B), 4), np.float32); B4 = np.zeros((len(B), 4), np.int64); w_ = W.copy()
    for a in range(5):
        for b in range(a + 1, 6): ig = (B[:, a] == B[:, b]) & (w_[:, b] > 0); w_[ig, a] += w_[ig, b]; w_[ig, b] = 0
    o = np.argsort(-w_, 1)[:, :4]; W4 = np.take_along_axis(w_, o, 1); B4 = np.take_along_axis(B, o, 1); W4 /= W4.sum(1, keepdims=True); B4[W4 < 1e-4] = 0
    # ---- color y alfa de cada cara
    E = z['E']; f = E.max(1); luz = (f > 0) & ~np.isin(z['MT'], [i for i, m in enumerate(MN) if m in SIN_LUZ]); fu = np.clip(f, .3, 1.35); Cf = C.copy(); Cf[luz] = srgb(np.clip(E[luz]/fu[luz][:, None], 0, 1)); al = np.where(luz, .4*fu, np.where(z['M'] > 0, .8, 1.0)); al8 = np.round(al*255).astype(int); cu = np.unique(al8[luz]); K = np.where(luz, 40 + np.minimum(23, np.searchsorted(cu, al8)), r*4 + (z['M'] > 0)*1 + (z['TI'] > 0)*2)
    cv = f'{DATOS}/ve_{q}.npy'; ve = np.load(cv) if os.path.exists(cv) and os.path.getmtime(cv) > os.path.getmtime(f'{DATOS}/piel_{q}.npz') else a_la_vista(q, z, ('superior', '', 'legendario', 'epico')); np.save(cv, ve); print('a la vista %d de %d (%.0f s)' % (ve.sum(), len(ve), time.time() - t0), flush=True)
    zonas_h = TO.zona_de([hu[i] for i in viven]); iris = [Cf[(z['MT'] == MN.index(m)) & np.isin(nomb[PZ], ('OjoD', 'OjoI'))].mean(0) for m in ('Iris', 'IrisMedio', 'IrisLuz')]
    g = Glb(); nodos = []; nh = len(viven)
    for i in viven:
        m_ = padre[i]; d = dict(name=hu[i], translation=[float(x) for x in pv[i] - (pv[m_] if m_ >= 0 else 0)]); hi = [nue[j] for j in viven if padre[j] == i]
        if hi: d['children'] = hi
        if es[i] != 1: d['scale'] = [float(es[i])]*3
        nodos.append(d)
    mallas, cuenta = [], {}
    def pon(nom, A, uv=True):
        if nom.startswith('casco') and nom[-1] in '01':          # el casco visto por dentro: la cabeza que tapa se saca, y por la rendija de la visera se veía el cielo
            i = np.nonzero((nomb[A['J']] == 'Gorro') & (np.linalg.norm(np.cross(A['T'][:, 1] - A['T'][:, 0], A['T'][:, 2] - A['T'][:, 0]), axis=1) > 6e-4))[0]; v = (i[:, None]*3 + [2, 1, 0]).ravel()
            A = {k_: np.concatenate([x, x[v] if k_ in 'BW' else x[i][:, ::-1] if k_ == 'T' else x[i]*(.45 if k_ == 'C' else 1)]) for k_, x in A.items()}; print(nom, 'forro', len(i))
        P = A['T'].reshape(-1, 3).astype(np.float32); nn = np.cross(A['T'][:, 1] - A['T'][:, 0], A['T'][:, 2] - A['T'][:, 0]); nn = nn/np.maximum(1e-12, np.linalg.norm(nn, axis=1))[:, None]; kk = A['K']; esl = kk >= 40; a8 = np.where(esl, cu[np.minimum(len(cu) - 1, np.maximum(0, kk - 40))] if len(cu) else 255, np.where(kk % 2 == 1, 204, 255)); ro = np.where(esl, 0, kk//4); ti = np.where(esl, 0, kk//2 % 2); c8 = np.concatenate([np.round(np.clip(A['C'], 0, 1)*255), a8[:, None]], 1).astype(np.uint8)
        lu = A['C'] @ LUZ; u = np.zeros((len(kk), 2), np.float32); pz_ = nomb[A['J']]; zo = zonas_h[A['B'][::3, 0]].astype(np.float32); zo = np.where(ro == TO.TINTA, np.where(np.char.startswith(pz_, 'Ceja'), 0, zo), np.where(ro == TO.BORLA, TO.COLA, np.where((ro == TO.ROSADO) & (pz_ == 'Nariz'), 1, 0)))
        ir = esl & np.isin(pz_, ('OjoD', 'OjoI')); ro = np.where(ir, TO.IRIS, ro); zo[ir & (pz_ == 'OjoI')] = 8; lu[ir] = np.array([((A['C'][ir] - t)**2).sum(1) for t in iris]).argmin(0)*1.3 if ir.any() else lu[ir]
        for v, md in med.items(): qv = ro == v; u[qv, 0] = v/8; u[qv, 1] = np.clip(lu[qv]/md/2.6, 0, 1)
        J8 = A['B'].astype(np.uint16); w8 = np.floor(A['W']*255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); at = dict(POSITION=g.dato(P, 'VEC3', 5126, 34962, True), NORMAL=g.dato(np.repeat(nn, 3, 0).astype(np.float32), 'VEC3', 5126, 34962), COLOR_0=g.dato(np.repeat(c8, 3, 0), 'VEC4', 5121, 34962, norm=True), JOINTS_0=g.dato(J8, 'VEC4', 5123, 34962), WEIGHTS_0=g.dato(w8.astype(np.uint8), 'VEC4', 5121, 34962, norm=True))
        uv = uv or (ro > 0).any()
        if uv: at['TEXCOORD_0'] = g.dato(np.repeat(u, 3, 0), 'VEC2', 5126, 34962)
        if ti.any() or zo.any(): at.setdefault('TEXCOORD_0', None); at['TEXCOORD_0'] = at['TEXCOORD_0'] if at['TEXCOORD_0'] is not None else g.dato(np.repeat(u, 3, 0), 'VEC2', 5126, 34962); at['TEXCOORD_1'] = g.dato(np.repeat(np.stack([ti, zo/8], 1).astype(np.float32), 3, 0), 'VEC2', 5126, 34962)
        nodos.append(dict(name=nom, mesh=len(mallas), skin=0)); mallas.append(dict(name=nom, primitives=[dict(attributes=at, indices=g.dato(np.arange(len(P), dtype=np.uint32), 'SCALAR', 5125, 34963), material=0)])); cuenta[nom] = len(kk)
    saca = lambda q_: dict(T=T[q_].astype(np.float64), C=Cf[q_], K=K[q_], J=PZ[q_].astype(int), B=B4[(np.nonzero(q_)[0][:, None]*3 + np.arange(3)).ravel()], W=W4[(np.nonzero(q_)[0][:, None]*3 + np.arange(3)).ravel()])
    fxt = fx[PZ]; de_piel = np.isin(nomb[PZ], ('Piel', 'PielCabeza', 'PielCola')) & np.isin(z['R'], [i for i, x in enumerate(RA) if x == '' or x.startswith('sin_')]) & (z['TI'] == 0)
    llave = np.round(T.reshape(-1, 3)/2e-4).astype(np.int64) @ np.array([1, 1 << 20, 1 << 40]); ncara = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float)
    def solapa(A, q0, an=.045, hu_=.0045):
        """La piel que se saca con cada prenda sigue 4 cm por debajo de la de al lado: aligeradas por separado, las orillas no calzan y se veía el fondo por la rendija."""
        a, b = np.nonzero(q0 & de_piel)[0], np.nonzero(de_piel & ~q0)[0]
        if not len(a): return A
        la, lb = llave.reshape(-1, 3)[a], llave.reshape(-1, 3)[b]; or_ = np.isin(lb, la)
        if not or_.any(): return A
        d = cKDTree(T[b].reshape(-1, 3)[or_.ravel()]).query(T[b].reshape(-1, 3))[0].reshape(-1, 3); e = d.max(1) < an; r = b[e]; B_ = saca(np.isin(np.arange(len(T)), r)); v = llave.reshape(-1, 3)[r].ravel(); u, i = np.unique(v, return_inverse=True); nv = np.zeros((len(u), 3)); np.add.at(nv, i, np.repeat(ncara[r], 3, 0)); nv /= np.maximum(1e-12, np.linalg.norm(nv, axis=1))[:, None]
        B_['T'] = B_['T'] - (nv[i]*(hu_*np.clip(d[e].ravel()/.02, 0, 1))[:, None]).reshape(-1, 3, 3); return {k_: np.concatenate([A[k_], B_[k_]]) for k_ in A}
    MQ, MI = z['MQ'].astype(np.float64), z['MI']; es_mec = np.zeros(len(T), bool); es_mec[(MI[:, None] + np.arange(36)).ravel()] = True; col36 = Cf[MI[:, None] + np.arange(36)]
    ve_m = ve[MI[:, None] + np.arange(36)].any(1) & ~fxt[MI]; assert np.abs(T[MI[:, None] + np.arange(32, 36)] - MQ[:, 5, 0][:, None, None]).sum(-1).min(-1).max() < 1e-4, 'los mechones no calzan con la malla'
    def baratos(s, nivel):
        """Los mechones, dibujados con pocas caras: de cerca un prisma de tres lados y punta (17), a media distancia sus dos lados de afuera (6) y de lejos uno sí y uno no, más anchos (2)."""
        i = np.nonzero((z['R'][MI] == RA.index(s)) & ve_m)[0]
        if nivel == 2: i = i[::2] if s != 'var_patillas' else i
        if not len(i): return None
        Q = MQ[i].copy(); sec = ((0, 2, 4, 5), (0, 3, 5), (1, 5))[nivel]; O = []
        if nivel == 2: me = (Q[:, 2, 0] + Q[:, 2, 2])/2; Q[:, 1] = Q[:, 2] + (Q[:, 2] - me[:, None])*.45 + (Q[:, 1].mean(1) - me)[:, None]*.8
        for u, (a, b) in enumerate(zip(sec[:-1], sec[1:])):
            for k0, k1 in (((0, 1), (1, 2), (2, 0)) if nivel == 0 else ((0, 1), (1, 2))):
                if nivel == 0 and k0 == 2 and a == 0: continue                                           # la raíz por debajo no se ve nunca
                co = col36[i][:, (min(a, 4)*8 + (0 if k0 == 0 else 2 if k0 == 1 else 5)):][:, 0] if a < 4 else col36[i][:, 32 + min(k0, 2)]; co2 = col36[i][:, min(b - 1, 3)*8 + (0 if k0 == 0 else 2 if k0 == 1 else 5)]; c = (co + co2)/2
                O.append((np.stack([Q[:, a, k0], Q[:, a, k1], Q[:, b, k1]], 1), c))
                if b != 5: O.append((np.stack([Q[:, a, k0], Q[:, b, k1], Q[:, b, k0]], 1), c))
        N_ = Q[:, 2, 1] - Q[:, 2, 3]; R_ = []
        for t, c in O:
            no = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ce = Q[:, 1:5].mean((1, 2)); al = ((no*(t.mean(1) - ce)).sum(1) < 0) if nivel == 0 else ((no*N_).sum(1) < 0); t = np.where(al[:, None, None], t[:, ::-1], t); R_.append((t, c))
        nt = len(R_); v0 = MI[i]*3; return dict(T=np.concatenate([t for t, _ in R_]), C=np.concatenate([c for _, c in R_]), K=np.tile(K[MI[i]], nt), J=np.tile(PZ[MI[i]].astype(int), nt), B=np.repeat(np.tile(B4[v0], (nt, 1)), 3, 0), W=np.repeat(np.tile(W4[v0], (nt, 1)), 3, 0))
    for s, cta in (CUENTA_ELLA if q == 'ella' else CUENTA).items():
        if s not in RA: continue
        q0 = (z['R'] == RA.index(s)) & ~fxt & ~es_mec & (ve | s.endswith(('_epico', '_legendario'))); A = saca(q0)
        if s.startswith('sin_'): A = solapa(A, q0)
        pz_, mt_ = nomb[PZ], np.array(MN)[z['MT']]; q1 = (z['R'] == RA.index(s)) & ~fxt & ~es_mec & (ve | np.isin(pz_, ('Piel', 'PielCabeza', 'PielCola'))) if s == '' or s.startswith('sin_') else q0          # la piel que tapaban los mechones hace falta cuando ellos se van: sin ella quedaban agujeros
        q2 = q1 & ~np.isin(pz_, ('Corto', 'Marcas', 'Labio')) & ~np.array([x.startswith(('ColaE', 'Pincel', 'Feliz')) for x in hu])[PZ]          # de lejos no hay mechones: la piel ya va pintada con sus manchas
        A2 = saca(q2) if q2.any() else A
        if s.startswith('sin_') and q2.any(): A2 = solapa(A2, q2, .120, .008)
        A1 = solapa(saca(q1), q1, .080, .006) if s.startswith('sin_') else saca(q1) if s == '' else A
        for nivel in range(3):
            G_ = aligera((A, A1, A2)[nivel], cta[nivel], nivel, hu, s in RANURAS, q == 'ella') if cta[nivel] and len((A, A1, A2)[nivel]['T']) else None; X_ = baratos(s, nivel)
            if G_ is None and X_ is None: continue
            G_ = X_ if G_ is None else G_ if X_ is None else {k_: np.concatenate([G_[k_], X_[k_].astype(G_[k_].dtype)]) for k_ in G_}
            pon(f"{s or 'cuerpo'}_{nivel}", G_, s in RANURAS)
        print('  %-20s %6d -> %s  (%.0f s)' % (s or 'cuerpo', q0.sum(), [cuenta.get(f"{s or 'cuerpo'}_{v}", 0) for v in range(3)], time.time() - t0), flush=True)
    q0 = fxt & ~fuera[PZ]; pon('efectos_0', aligera(saca(q0), 9000, 0, hu), False)
    puesta_ = lambda v, L: sum(cuenta.get(f'{x}_{v}', 0) for x in L); vest = [puesta_(v, ('cuerpo', 'var_entera', *RANURAS, *('con_' + x for x in RANURAS))) for v in range(3)]; nada = [puesta_(v, ('cuerpo', 'var_entera', *('sin_' + x for x in RANURAS))) for v in range(3)]; print('vestido', vest, 'sin nada', nada, 'efectos', cuenta['efectos_0'])
    ib = np.tile(np.eye(4, dtype=np.float32), (nh, 1, 1)); ib[:, 3, :3] = -pv[viven].astype(np.float32); piel = dict(joints=list(range(nh)), inverseBindMatrices=g.dato(ib.reshape(-1, 16), 'MAT4', 5126), skeleton=0)
    # ---- animaciones: Godot importa a 30 por segundo, así que lo horneado a 60 va al doble de largo y con «_x2» (como los Maine Coon)
    anims, clips = [], {}; madres = set(padre.values()); suelto = ('Cola', 'Manto', 'Falda', 'Boca', 'Punta', 'PlumaC', 'Bufanda', 'Bolsa', 'Soga', 'Frasco', 'Aro', 'Bigotes', 'Ala', 'Gorro', 'Cresta')
    for nom, (TT, fps, P) in H.items():
        x2 = fps == 60; dur = TT*(2 if x2 else 1); nk = len(P); ts = np.linspace(0, dur, nk); it = g.dato(ts.astype(np.float32), 'SCALAR', 5126, mm=True); ti = {tuple(range(nk)): it}; ch, sa = [], []; clips[nom.replace('_loop', '')] = dict(t=round(TT, 4), x2=x2, bucle='_loop' in nom)
        for i in viven:
            h = hu[i]; L = [p.get(h) for p in P]
            if all(o is None for o in L): continue
            r0 = pv[i] - (pv[padre[i]] if padre[i] >= 0 else 0); Q = np.array([cuat(np.asarray(o['r'], float)) if o and 'r' in o else (0, 0, 0, 1.0) for o in L])
            for a in range(1, nk):
                if Q[a] @ Q[a - 1] < 0: Q[a] = -Q[a]
            X = np.array([r0 + (np.asarray(o['t'], float) if o and o.get('t') is not None else 0) for o in L]); S_ = np.array([np.asarray(o['s'], float)*np.ones(3) if o and 's' in o else np.ones(3)*es[i] for o in L])
            if fx[i]:
                v = S_.max(1) > .012; v[:-1] |= v[1:].copy(); v[1:] |= v[:-1].copy(); de = np.nonzero(v)[0]
                if not len(de): continue
                j_ = [a if v[a] else de[min(np.searchsorted(de, a), len(de) - 1)] for a in range(nk)]; Q, X = Q[j_], X[j_]
            tol = (.020, .005, .020) if fx[i] else (.014, .0020, .015) if h.startswith(suelto) else (.0045, .0006, .006) if i in madres else (.010, .0014, .012)
            for via, A_, rep, tp, e in (('rotation', Q, np.array([0, 0, 0, 1.0]), 'VEC4', tol[0]*.5), ('translation', X, r0, 'VEC3', tol[1]), ('scale', S_, np.ones(3)*es[i], 'VEC3', tol[2])):
                if np.abs(A_ - rep).max() < e: continue
                if np.abs(A_ - A_[0]).max() < e: tt, A_ = g.dato(np.zeros(1, np.float32), 'SCALAR', 5126, mm=True), A_[:1]
                else:
                    u = _claves_utiles(A_, e)
                    if u not in ti: ti[u] = g.dato(ts[list(u)].astype(np.float32), 'SCALAR', 5126, mm=True)
                    tt, A_ = ti[u], A_[list(u)]
                sa.append(dict(input=tt, output=g.dato(A_.astype(np.float32), tp, 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=nue[i], path=via)))
        anims.append(dict(name=nom + ('_x2' if x2 else ''), channels=ch, samplers=sa))
    carpeta = os.path.join(sal, 'gato_gato_rubio' + ('_hembra' if q == 'ella' else '')); mb = g.guarda(carpeta + '/modelo.glb', dict(asset=dict(version='2.0', generator='bobtail_juego.py'), scene=0, scenes=[dict(nodes=[0] + list(range(nh, len(nodos))))], nodes=nodos, meshes=mallas, skins=[piel], materials=[dict(name='Facetado', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.8))], animations=anims))
    import bobtail_pelea as PE, bobtail_sonidos as SO; pre = 'gba_' if q == 'ella' else 'gb_'
    D.update(clips=clips, triangulos=dict(vestido=vest, sin_nada=nada), rarezas={a: {str(v): [list(x) for x in t] for v, t in b.items()} for a, b in RAREZAS[q].items()}, tonos=TO.para_el_juego(carpeta + '/modelo.glb'), sale=json.load(open(f'{DATOS}/sale_{q}.json')),
             porte=dict(alto_modelado=round((2.278 if q == 'el' else 2.289)*.78, 3), propuesto=1.95 if q == 'el' else 1.85), suena={a: [[pre + x[0], *x[1:]] for x in L] for a, L in SO.SUENA.items() if a in clips},
             con_efectos=sorted({nom.replace('_loop', '') for nom, (TT, fps, P) in H.items() for p in P[::3] for h, o in p.items() if fx[ix[h]] and np.max(np.abs(o.get('s', 0))) > .03}))
    json.dump(D, open(carpeta + '/datos.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(q, 'modelo.glb %.1f MB, %d huesos, %d animaciones (%.0f s)' % (mb, nh, len(anims), time.time() - t0)); return carpeta

def color_de_rareza(q, k, a):
    """Para la película: el color lineal de cada cara en esa rareza."""
    z = np.load(f'{DATOS}/piel_{q}.npz'); r, C, cl, _ = papeles(z); return np.where((r > 0)[:, None], lin(pinta(r, C, cl, RAREZAS[q][k])), a.C).astype(np.float32)

def filos(carpeta):
    """Dónde está la punta de la katana, en las medidas de su hueso: de ahí salen los efectos en el juego (datos.json, «filos»)."""
    import json, struct
    b = open(carpeta + '/modelo.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); bn = b[28 + n:]; nm = [x.get('name') for x in g['nodes']]
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; dt = np.dtype({5126: np.float32, 5121: np.uint8, 5123: np.uint16}[a['componentType']])
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or k*dt.itemsize; r = np.frombuffer(bn, np.uint8)[o:o + st*(a['count'] - 1) + k*dt.itemsize]
        return np.array([np.frombuffer(r[j*st:j*st + k*dt.itemsize].tobytes(), dt) for j in range(a['count'])])
    no = next(x for x in g['nodes'] if x.get('name') == 'arma_0'); p = g['meshes'][no['mesh']]['primitives'][0]['attributes']; sk = g['skins'][no['skin']]; J = acc(p['JOINTS_0'])[:, 0]; T = acc(p['POSITION']); I = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4)
    j = next(i for i, x in enumerate(sk['joints']) if nm[x] == 'Mandoble'); x = np.c_[T[J == j], np.ones((J == j).sum())] @ I[j]; x = x[:, :3]; f = x[np.linalg.norm(x, axis=1).argmax()]*.92; q = {'D': [round(float(y), 5) for y in f]}
    d = json.load(open(carpeta + '/datos.json')); d['filos'] = q; json.dump(d, open(carpeta + '/datos.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('filos', q)

if __name__ == '__main__':
    a = next((x[4:] for x in sys.argv if x.startswith('--a=')), '/mnt/project-files/bobtail-samurai/juego'); q = [x for x in sys.argv[1:] if not x.startswith('--')][0]; import bobtail_vivo as G; G.quien(q); c = exporta(q, a); filos(c)
    if q == 'el' or True:
        import bobtail_trucos as HE; m = HE.mallas(); m.escribir(c + '/efectos.glb'); print('efectos.glb', os.path.getsize(c + '/efectos.glb')//1024, 'KB')

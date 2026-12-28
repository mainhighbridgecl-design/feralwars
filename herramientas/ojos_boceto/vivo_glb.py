"""vivo_glb.py: lee un personaje con esqueleto de su propio .glb (arte3d/vivos/…), lo pone en un segundo de una animación y deja cambiarle los ojos.
Así las láminas muestran al gato tal como está en el juego, sin volver a armarlo y sin Godot. Solo numpy."""
import json, os, struct, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..')); VIVOS = os.path.join(AQUI, '..', '..', 'arte3d', 'vivos')
TIPO = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}; ANCHO = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def mat(p, q, s):
    x, y, z, w = q/np.linalg.norm(q); m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])*s; m[:3, 3] = p; return m

class Vivo:
    def __init__(s, raza):
        b = open(os.path.join(VIVOS, raza, 'modelo.glb'), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.raza, s.j, s.B = raza, json.loads(b[20:20 + n]), b[28 + n:]; s.N = s.j['nodes']; s.sk = s.j['skins'][0]
        s.hueso = {s.N[k]['name']: i for i, k in enumerate(s.sk['joints'])}; s.IB = s.acc(s.sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); s.reposo = np.linalg.inv(s.IB); s.datos = json.load(open(os.path.join(VIVOS, raza, 'datos.json'))); s._malla = {}
    def acc(s, i):
        a = s.j['accessors'][i]; a = {**a, 'count': a.get('extras', {}).get('con_ojos', a['count'])}      # el cuerpo, con los ojos que ojos_al_juego.py dejó fuera de la cuenta
        v = s.j['bufferViews'][a['bufferView']]; T = TIPO[a['componentType']]; k = ANCHO[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); sz = np.dtype(T).itemsize; st = v.get('byteStride') or k*sz
        q = np.lib.stride_tricks.as_strided(np.frombuffer(s.B, np.uint8, offset=o, count=st*(a['count'] - 1) + k*sz), (a['count'], k*sz), (st, 1)).copy().view(T).reshape(a['count'], k)
        return q.astype(np.float32)/{np.uint8: 255, np.uint16: 65535, np.int8: 127, np.int16: 32767}[T] if a.get('normalized') else q
    def malla(s, nombre):
        """Sus vértices en reposo: puntos, color (con alfa), huesos, pesos e índices."""
        if nombre not in s._malla:
            p = next(m for m in s.j['meshes'] if m['name'] == nombre)['primitives'][0]; a = p['attributes']; P = s.acc(a['POSITION']).astype(float); I = s.acc(p['indices']).reshape(-1, 3).astype(int) if 'indices' in p else np.arange(len(P)).reshape(-1, 3); W = s.acc(a['WEIGHTS_0']).astype(float); s._malla[nombre] = [P, s.acc(a['COLOR_0']), s.acc(a['JOINTS_0']).astype(int), W/np.maximum(1e-9, W.sum(1, keepdims=True)), I]
        return s._malla[nombre]
    def extra(s, nombre):
        """Sus normales y su UV2 (ceros si no trae)."""
        a = next(m for m in s.j['meshes'] if m['name'] == nombre)['primitives'][0]['attributes']; N = s.acc(a['NORMAL']); return N, s.acc(a['TEXCOORD_1']) if 'TEXCOORD_1' in a else np.zeros((len(N), 2), np.float32)
    def ojo(s, l):
        """El globo del ojo en reposo: centro, hacia dónde mira, su lado y su arriba."""
        d = s.datos['ojos'][l]; return s.reposo[s.hueso['Pupila' + l]][:3, 3].copy(), *(np.array(d[k], float) for k in ('n', 'lado', 'arriba'))
    def pose(s, clip, t=0.0, encima=None):
        """Las matrices de cada hueso. encima: {hueso: función(posición, giro, escala)} para retocar (pupilas, párpados)."""
        tr = [[np.array(x.get('translation', (0, 0, 0)), float), np.array(x.get('rotation', (0, 0, 0, 1)), float), np.array(x.get('scale', (1, 1, 1)), float)] for x in s.N]; A = next(a for a in s.j['animations'] if a['name'] in (clip, clip + '_loop', clip + '_x2')); t = t*(2 if A['name'].endswith('_x2') else 1)
        for c in A['channels']:
            q = A['samplers'][c['sampler']]; ti, va = s.acc(q['input'])[:, 0], s.acc(q['output']).astype(float); k = {'translation': 0, 'rotation': 1, 'scale': 2}.get(c['target']['path'])
            if k is None: continue
            i = int(np.clip(np.searchsorted(ti, t) - 1, 0, max(0, len(ti) - 2))); h = min(len(ti) - 1, i + 1); f = 0 if h == i else float(np.clip((t - ti[i])/(ti[h] - ti[i]), 0, 1)); a, b = va[i], va[h]
            if k == 1 and a @ b < 0: b = -b
            tr[c['target']['node']][k] = a if q.get('interpolation') == 'STEP' else a*(1 - f) + b*f
        for h, fn in (encima or {}).items(): i = s.sk['joints'][s.hueso[h]]; tr[i] = list(fn(*tr[i]))
        G = [None]*len(s.N)
        def baja(i, P): G[i] = P @ (np.array(s.N[i]['matrix']).reshape(4, 4).T if 'matrix' in s.N[i] else mat(*tr[i])); [baja(h, G[i]) for h in s.N[i].get('children', ())]
        [baja(i, np.eye(4)) for i in s.j['scenes'][s.j.get('scene', 0)]['nodes']]; return np.array([G[k] @ s.IB[i] for i, k in enumerate(s.sk['joints'])]), {n: tr[s.sk['joints'][i]] for n, i in s.hueso.items()}
    def del_ojo(s, nombre='cuerpo_0'):
        """Qué triángulos de esa malla son de los ojos: los de sus huesos y, de la cabeza, los trozos sueltos pegados al globo (iris, borde, brillos y ojera)."""
        P, C, J, W, I = s.malla(nombre); H = {s.hueso[k + l] for k in ('Pupila', 'PupilaG', 'Parpado', 'ParpadoB', 'Feliz') for l in 'DI'}; jo = J[np.arange(len(P)), W.argmax(1)]; suyo = np.isin(jo[I[:, 0]], list(H)); cab = (jo[I] == s.hueso['Cabeza']).all(1); esc = s.datos['escala']; R = (.152 if not s.raza.endswith('hembra') else .160)*esc
        _, uno = np.unique(np.round(P, 5), axis=0, return_inverse=True); uno = uno.ravel(); pa = np.arange(uno.max() + 1)
        def raiz(a):
            while pa[a] != a: pa[a] = pa[pa[a]]; a = pa[a]
            return a
        for a, b, c in uno[I[cab]]: ra, rb, rc = raiz(a), raiz(b), raiz(c); pa[rb] = ra; pa[raiz(rc)] = ra
        gr = np.array([raiz(a) for a in uno[I[:, 0]]])
        for l in 'DI':
            c, n, _, _ = s.ojo(l); d = P[I] - c; r = np.linalg.norm(d, axis=2); an = np.degrees(np.arccos(np.clip((d @ n)/np.maximum(r, 1e-9), -1, 1))); dentro = cab & (r > R*.955).all(1) & (r < R + .034*esc).all(1) & (an < 60).all(1)
            for g in np.unique(gr[cab & dentro]):
                q = cab & (gr == g)
                if dentro[q].all(): suyo |= q
            if s.raza.endswith('hembra'):                       # el rabito del delineado, que en ella va dibujado en la cabeza
                m = P[I].mean(1) - c; _, _, la, ar = s.ojo(l); x, y = np.degrees(np.arctan2(m @ la*(1 if l == 'D' else -1), m @ n)), np.degrees(np.arctan2(m @ ar, np.hypot(m @ la, m @ n))); suyo |= (jo[I[:, 0]] == s.hueso['Cabeza']) & (C[I[:, 0]][:, :3].max(1) < .11) & (np.linalg.norm(m, axis=1) < R*1.3) & (x > 35) & (x < 80) & (y > 10) & (y < 40)
        return suyo
    def figura(s, clip, t=0.0, ropa=('armadura_0', 'pantalones_0', 'zapatos_0', 'arma_0', 'casco_0'), ojos=None, encima=None, extra=()):
        """Los triángulos listos para foto.py: (T, color, brillo, metal). ojos: None = los suyos; si no, función(l) -> [(hueso, triángulos en reposo, color, brillo)] que los reemplaza."""
        M, tr = s.pose(clip, t, encima); T, C, E, Q = [], [], [], []; eq = {q.rsplit('_', 1)[0] for q in ropa}; hay = {m['name'] for m in s.j['meshes']}
        L = ['cuerpo_0', *[q for q in ropa if q in hay], *[f'sin_{q}_0' for q in ('armadura', 'pantalones', 'zapatos', 'casco') if q not in eq and f'sin_{q}_0' in hay], *[q for q in extra if q in hay]]; L += [q for q in ('var_cicatriz_0', 'var_mordida_0') if q in hay and q not in L]
        for n in L:
            P, c, J, W, I = s.malla(n)
            if n == 'cuerpo_0' and ojos: I = I[~s.del_ojo()]
            elif n == 'var_cicatriz_0' and ojos: pass
            H = np.c_[P, np.ones(len(P))]; X = sum((M[J[:, k]] @ H[:, :, None])[:, :3, 0]*W[:, k:k + 1] for k in range(4)); a = c[:, 3][I].mean(1); q = c[:, :3][I].mean(1); q = np.where(q <= .04045, q/12.92, ((q + .055)/1.055)**2.4); br = (a < .55)[:, None]
            T.append(X[I]); C.append(np.where(br, q*.17, q*.62)); E.append(np.where(br, q*(a[:, None]/.4), 0)); Q.append(((a < .9) & (a >= .55)).astype(float))
        for l in 'DI' if ojos else '':
            for h, tri, co, em in ojos(l): m = M[s.hueso[h]]; T.append(np.asarray(tri) @ m[:3, :3].T + m[:3, 3]); C.append(co); E.append(em); Q.append(np.zeros(len(tri)))
        return tuple(np.concatenate(x).astype(np.float32) for x in (T, C, E, Q))

# ------------------------------------------------------------------------------------------------------ cambiarle los ojos
def lineal(q): q = np.asarray(q, float); return np.where(q <= .04045, q/12.92, ((q + .055)/1.055)**2.4)
def _tris(P): return [(P[0], P[a], P[a + 1]) for a in range(1, len(P) - 1)]
def gira_en(eje, grados):
    a = np.radians(grados)/2; e = np.asarray(eje, float); e = e/np.linalg.norm(e); return np.array([*(e*np.sin(a)), np.cos(a)])
def por(a, b): x, y, z, w = a; X, Y, Z, W = b; return np.array([w*X + x*W + y*Z - z*Y, w*Y - x*Z + y*W + z*X, w*Z + x*Y - y*X + z*W, w*W - x*X - y*Y - z*Z])
def parte(q, k):
    """Una fracción (o un exceso) del mismo giro."""
    q = np.asarray(q, float)/np.linalg.norm(q); q = q if q[3] >= 0 else -q; a = np.arccos(np.clip(q[3], -1, 1)); s = np.sin(a); return q if s < 1e-6 else np.array([*(q[:3]/s*np.sin(a*k)), np.cos(a*k)])

class Cambia:
    """Los ojos de un modelo de ojos_gato.py puestos en este personaje: el párpado toma los colores del suyo, y los cerrados de contento y el párpado de abajo son los de siempre."""
    def __init__(s, v, nombre, tonos=None):
        import sys; sys.path.insert(0, os.path.join(AQUI, '..')); import ojos_gato as O
        s.v, s.nombre, s.q = v, nombre, O.OJOS[nombre]; hembra = v.raza.endswith('hembra'); e = v.datos['escala']; R = .160 if hembra else .152; P, C, J, W, I = v.malla('cuerpo_0'); suyo = v.del_ojo(); jo = J[np.arange(len(P)), W.argmax(1)][I[:, 0]]; s.piezas = {}
        for l, sg in (('D', 1), ('I', -1)):
            c, n, la, ar = v.ojo(l); g = O.ojo(nombre, sg, c, n, la, ar, R, e, tonos or O.AMBAR, hembra); o = {}
            viejo = suyo & (jo == v.hueso['Parpado' + l]); cv = P[I[viejo]].mean(1) - c; cv /= np.linalg.norm(cv, axis=1, keepdims=True); colv = C[I[viejo]].mean(1)[:, :3]; claro = colv.max(1) > .22; ex = cv @ la; el_ = np.degrees(np.arctan2(cv @ ar, cv @ n)); medio = claro & (np.abs(ex) < .45); ar_ = np.linalg.norm(np.cross(P[I[viejo]][:, 1] - P[I[viejo]][:, 0], P[I[viejo]][:, 2] - P[I[viejo]][:, 0]), axis=1); br_ = colv.max(1); lejos_ = medio & (el_ > 48); piel = colv[lejos_][np.argsort(br_[lejos_])[int(lejos_.sum()*.6)]]; orilla = colv[medio & (el_ < 48)]; orilla = orilla[np.argmin(orilla.max(1))] if len(orilla) else piel*.85; aba = suyo & (jo == v.hueso['ParpadoB' + l]); cb = C[I[aba]].mean(1)[:, :3]; cb = np.median(cb[cb.max(1) > .4], axis=0)
            for f in g.caras:
                h = f['h'] if f['h'] == 'Cabeza' else f['h'] + l; col = f['col']
                if f['cl'] == 1: col = np.clip((orilla if f['fila'] < 6 else piel)*f['som'], 0, 1)
                elif f['cl'] == 5: col = cb
                q = lineal(col); br = f['a'] < .55
                for t in _tris(f['P']): o.setdefault(h, []).append((t, q*.17 if br else q*.62, q*(f['a']/.4) if br else q*0))
            for n_ in ('ParpadoB', 'Feliz'):
                if n_ + l in o: continue
                k = suyo & (jo == v.hueso[n_ + l]); T = P[I[k]]; q = lineal(C[I[k]].mean(1)[:, :3]); T = c + (T - c)*(1.022 if n_ == 'Feliz' else 1); o[n_ + l] = [(t, x*.62, x*0) for t, x in zip(T, q)]
            s.piezas[l] = [(h, np.array([x[0] for x in z]), np.array([x[1] for x in z]), np.array([x[2] for x in z])) for h, z in o.items()]
    def __call__(s, l): return s.piezas[l]
    def encima(s, noche=0.0, mas=None):
        """Lo que hace el juego con cada modelo: cuánto baja el párpado y cuánto se mueve la pupila; de noche, la pupila grande."""
        o = {}
        for l in 'DI':
            o['Parpado' + l] = lambda p, q, e: (p, parte(q, s.q['cierra']), e); o['ParpadoB' + l] = lambda p, q, e: (p, parte(q, min(1.0, s.q['cierra'])), e); o['Pupila' + l] = lambda p, q, e: (p, parte(q, s.q['mira']), e); o['PupilaG' + l] = lambda p, q, e: (p, q, np.maximum(e, noche))
        return {**o, **(mas or {})}

# ------------------------------------------------------------------------------------------------------ los de vidrio
def piel_de(v,l,cache={}):
    """a qué distancia del centro del ojo está la piel, en cada dirección (en radios del globo)"""
    k=(v.raza,l)
    if k not in cache:
        f=os.path.join(tempfile.gettempdir(), f'piel_{v.raza}_{l}.npy')
        if os.path.exists(f): q=np.load(f)
        else:
            P,C,J,W,I=v.malla('cuerpo_0'); s=v.del_ojo(); jo=J[np.arange(len(P)),W.argmax(1)][I[:,0]]; T=P[I[~s&(jo==v.hueso['Cabeza'])]]; c,n,la,ar=v.ojo(l); T=T[np.linalg.norm(T.mean(1)-c,axis=1)<.32]
            X=np.arange(-60,61,3); Y=np.arange(-60,82,3); q=np.zeros((len(Y),len(X))); e=v.datos['escala']; R=(.160 if 'hembra' in v.raza else .152)*e
            a_,b_,c_=T[:,0]-c,T[:,1]-c,T[:,2]-c; nn=np.cross(b_-a_,c_-a_); num=(a_*nn).sum(1)
            for i,y in enumerate(Y):
                for j,x in enumerate(X):
                    xx,yy=np.radians(x),np.radians(y); d=n*np.cos(xx)*np.cos(yy)+la*np.sin(xx)*np.cos(yy)+ar*np.sin(yy); den=nn@d; t=num/np.where(np.abs(den)<1e-12,np.nan,den); p=t[:,None]*d; ok=(t>0)&(t<R*1.35)
                    for u,w in ((a_,b_),(b_,c_),(c_,a_)): ok&=(np.cross(w-u,p-u)*nn).sum(1)>=-1e-12
                    q[i,j]=(t[ok].max() if ok.any() else R*.8)/R
            np.save(f,q)
        X=np.arange(-60,61,3); Y=np.arange(-60,82,3)
        def fn(x,y,q=q):
            i=np.clip((y+60)/3,0,len(Y)-1.001); j=np.clip((x+60)/3,0,len(X)-1.001); a,b=int(i),int(j); f,h=i-a,j-b; return float(q[a,b]*(1-f)*(1-h)+q[a+1,b]*f*(1-h)+q[a,b+1]*(1-f)*h+q[a+1,b+1]*f*h)
        cache[k]=fn
    return cache[k]
class Vidrio:
    """Como Cambia, con los modelos de ojos_vidrio.py. Parte cada triángulo para que se vean los degradados, que en el juego salen solos."""
    def __init__(s,v,q,tonos=None,negro=False):
        import ojos_vidrio as Z
        q=Z.VIDRIO[q] if isinstance(q,str) else q; s.v,s.q=v,q; hembra='hembra' in v.raza; e=v.datos['escala']; R=.160 if hembra else .152; P,C,J,W,I=v.malla('cuerpo_0'); suyo=v.del_ojo(); jo=J[np.arange(len(P)),W.argmax(1)][I[:,0]]; s.piezas={}
        for l,sg in (('D',1),('I',-1)):
            c,n,la,ar=v.ojo(l); g=Z.Ojo(sg,c,n,la,ar,R,e,tonos or Z.AMBAR,piel_de(v,l),q,hembra); g.prepara(); q['hace'](g); g.parpado() if q.get('tapa',1) else None; o={}
            viejo=suyo&(jo==v.hueso['Parpado'+l]); cv=P[I[viejo]].mean(1)-c; colv=C[I[viejo]].mean(1)[:,:3]; claro=colv.max(1)>.22; el_=np.degrees(np.arctan2(cv@ar,cv@n)); lej=claro&(el_>40); piel=np.median(colv[lej],axis=0); aba=suyo&(jo==v.hueso['ParpadoB'+l]); cb=C[I[aba]].mean(1)[:,:3]; cb=np.median(cb[cb.max(1)>.4],axis=0)
            hun=(1-Z.HUNDE)*(v.reposo[v.hueso['PupilaG'+l]][:3,3]-c)
            for f in g.caras:
                if f['h']=='PupilaG': f['P']=f['P']+hun
                h=f['h'] if f['h']=='Cabeza' else f['h']+l; K=len(f['P']); col=f['col'] if f['col'].ndim==2 else np.repeat(f['col'][None],K,0)
                if f['cl']==1: col=np.repeat(np.clip(piel*f['som'],0,1)[None],K,0)
                elif f['cl']==5: col=np.repeat(np.clip(cb*f['som'],0,1)[None],K,0)
                if negro and f['cl'] not in(1,5): col=np.full((K,3),.03)
                m=f['P'].mean(0); q_=np.cross(f['P'][1]-f['P'][0],f['P'][2]-f['P'][0])
                Pp=f['P'] if q_@(m-g.c)>=0 or 0 else f['P'][::-1]; col=col if q_@(m-g.c)>=0 else col[::-1]; a=f['a'] if not negro else 1.0; br=a<.55; z=o.setdefault(h,[])
                for i in range(1,K-1):
                    t=Pp[[0,i,i+1]]; k=col[[0,i,i+1]]
                    if np.ptp(k,0).max()<.03: z.append((t,k.mean(0),a)); continue
                    M=[(t[0]+t[1])/2,(t[1]+t[2])/2,(t[2]+t[0])/2]; N_=[(k[0]+k[1])/2,(k[1]+k[2])/2,(k[2]+k[0])/2]
                    for tt,kk in (((t[0],M[0],M[2]),(k[0],N_[0],N_[2])),((M[0],t[1],M[1]),(N_[0],k[1],N_[1])),((M[2],M[1],t[2]),(N_[2],N_[1],k[2])),((M[0],M[1],M[2]),tuple(N_))): z.append((np.array(tt),np.mean(kk,0),a))
            for n_ in ('ParpadoB','Feliz'):
                if n_=='ParpadoB' and q.get('sin_bajo',1): continue
                k=suyo&(jo==v.hueso[n_+l]); T=P[I[k]]; T=c+(T-c)*(1.022 if n_=='Feliz' else 1); o[n_+l]=[(t,x,1.0) for t,x in zip(T,C[I[k]].mean(1)[:,:3])]
            s.piezas[l]=[]
            for h,z in o.items(): qq=lineal(np.array([x[1] for x in z])); a=np.array([x[2] for x in z]); br=(a<.55)[:,None]; s.piezas[l].append((h,np.array([x[0] for x in z]),np.where(br,qq*.17,qq*.62),np.where(br,qq*(a[:,None]/.4),0)))
    def __call__(s,l): return s.piezas[l]
    def encima(s,noche=0.0):
        import ojos_vidrio as Z
        o={}; mi,(a0,a1),me=Z.MIRA,Z.ASOMA,Z.METE
        for l in 'DI':
            la=s.v.ojo(l)[2]
            def pa(p,q,e,la=la):
                q=np.asarray(q,float); q=q if q[3]>=0 else -q; ang=np.degrees(2*np.arctan2(q[:3]@la,q[3])); k=np.clip((ang-a0)/(a1-a0),0,1); k=k*k*(3-2*k); return p,parte(q,min(1.05*Z.CIERRA,1.05*60/max(ang,1)) if ang>1 else 1.0),np.ones(3)*(me+(1-me)*k)
            o['Parpado'+l]=pa; o['Pupila'+l]=lambda p,q,e:(p,parte(q,mi),e); o['PupilaG'+l]=lambda p,q,e:(p*Z.HUNDE,q,np.maximum(e,noche))
        return o

# ------------------------------------------------------------------------------------------------------ los tallados
class Tallado:
    """Como Cambia, con los modelos de ojos_tallados.py: el párpado es el suyo, corrido al arco del ojo nuevo."""
    def __init__(s,v,nombre,tonos=None):
        import ojos_tallados as T
        ella='hembra' in v.raza; e=v.datos['escala']; R=.160 if ella else .152; s.v,s.q=v,T.TALLADOS[nombre]; s.p={}; P,C,J,W,I=v.malla('cuerpo_0'); suyo=v.del_ojo(); jo=J[np.arange(len(P)),W.argmax(1)][I[:,0]]
        for l,sg in (('D',1),('I',-1)):
            c,n,la,ar=v.ojo(l); o={}
            for f in T.ojo(nombre,sg,c,n,la,ar,R,e,*((tonos,) if tonos else ()),ella=ella):
                q=lineal(f['col']); br=f['a']<.55; h=f['h'] if f['h']=='Cabeza' else f['h']+l
                for t in [(f['P'][0],f['P'][i],f['P'][i+1]) for i in range(1,len(f['P'])-1)]: o.setdefault(h,[]).append((t,q*.17 if br else q*.62,q*(f['a']/.4) if br else q*0))
            for n_ in ('Parpado','ParpadoB','Feliz'):
                k=suyo&(jo==v.hueso[n_+l]); X=P[I[k]]; q=lineal(C[I[k]].mean(1)[:,:3]); X=c+(X-c)*(1.12 if n_=='Feliz' else 1); X=T.corre_parpado(X.reshape(-1,3),nombre,sg,c,n,la,ar,ella).reshape(-1,3,3) if n_=='Parpado' else X; o[n_+l]=[(t,x*.62,x*0) for t,x in zip(X,q)]
            s.p[l]=[(h,*(np.array([x[i] for x in z]) for i in range(3))) for h,z in o.items()]
    def __call__(s,l): return s.p[l]
    def encima(s,noche=0):
        o={}
        for l in 'DI':
            la=s.v.ojo(l)[2]
            def pa(p,q,e,la=la): q=np.asarray(q,float); q=q if q[3]>=0 else -q; b=s.q['ella' if 'hembra' in s.v.raza else 'el'].get('baja',(4,26)); k=np.clip((np.degrees(2*np.arctan2(q[:3]@la,q[3]))-b[0])/(b[1]-b[0]),0,1); k=k*k*(3-2*k); return p,parte(q,s.q['cierra']),np.ones(3)*(1+(s.q['abulta']-1)*k)
            o['Parpado'+l]=pa; o['Pupila'+l]=lambda p,q,e:(p,parte(q,s.q['mira']),e); o['PupilaG'+l]=lambda p,q,e:(p,q,np.minimum(np.maximum(e,noche),s.q['tope']))
        return o

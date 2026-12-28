"""El modelo con su esqueleto y sus animaciones en un .glb (30 cuadros por segundo). python3 esmeralda_glb.py salida.glb
Las alas llevan su vitral en una textura (vitral.png, hecha una vez con python3 esmeralda_glb.py vitral). Los efectos (luz, cristales, polvo) son de la película y no van aquí."""
import sys, os, json, struct, pickle, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
def uv_alas(P): x = np.abs(P[:, 0]).max(); z0, z1 = P[:, 2].min(), P[:, 2].max(); return np.stack([(P[:, 0]/x*.5 + .5), 1 - (P[:, 2] - z0)/(z1 - z0)], 1)
def vitral(ruta, W=3072, H=1024):
    """Pinta el vitral de las alas en una imagen: el mismo material de la película, aplastado sobre el plano del ala."""
    from set3d import limpio, materiales; import bpy
    limpio(64, 64, 1, denoise=False); M = materiales(); g = pickle.load(open('/tmp/esm_g.pkl', 'rb'))['vela']; P, T = g['P'], g['T']; sel = (np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])[:, 1] > 0); T = T[sel]; col = g['col'][sel]; m = M['vela']; nt = m.node_tree
    me = bpy.data.meshes.new('v'); B = P[:, [0, 2, 1]].copy(); B[:, 1] *= -1; me.from_pydata(B.tolist(), [], T.tolist()); uv = me.uv_layers.new(name='uv'); U = uv_alas(P)[T.reshape(-1)]; U[:, 1] = 1 - U[:, 1]; uv.data.foreach_set('uv', U.reshape(-1).astype(np.float32))
    ca = me.attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.concatenate([np.repeat(col, 3, 0), np.ones((len(T)*3, 1))], 1).reshape(-1).astype(np.float32)); at = me.attributes.new('rep', 'FLOAT_VECTOR', 'CORNER'); at.data.foreach_set('vector', P[T.reshape(-1)].reshape(-1).astype(np.float32)); ex = me.attributes.new('ex', 'FLOAT_VECTOR', 'CORNER'); ex.data.foreach_set('vector', g['ex'][T.reshape(-1)].reshape(-1).astype(np.float32))
    o = bpy.data.objects.new('v', me); bpy.context.collection.objects.link(o); me.materials.append(m); bpy.context.view_layer.objects.active = o; o.select_set(True)
    sal = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; pr = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; li = pr.inputs['Base Color'].links[0].from_socket; e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(li, e.inputs[0]); nt.links.new(e.outputs[0], sal.inputs['Surface'])
    im = bpy.data.images.new('vitral', W, H, float_buffer=False); im.colorspace_settings.name = 'sRGB'; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n; bpy.context.scene.cycles.samples = 4; bpy.ops.object.bake(type='EMIT', margin=12, use_clear=True); im.filepath_raw = ruta; im.file_format = 'PNG'; im.save(); print('vitral', W, H)
def glb(ruta, fps=30):
    from esmeralda_huesos import Actor, a_cuat; import esmeralda_clips as C
    g = pickle.load(open('/tmp/esm_g.pkl', 'rb')); H = pickle.load(open('/tmp/esm_h.pkl', 'rb'))['H']; A = Actor(); NOM = A.NOM; ix = A.ix; piv = np.array([A.p[n] for n in NOM]); pad = [ix[H[n]['padre']] if H[n]['padre'] else -1 for n in NOM]; nb = len(NOM)
    buf, bv, ac = bytearray(), [], []
    def mete(x, tipo, comp, obj=None, norm=False, mm=False):
        x = np.asarray(x, dtype={5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5120: np.int8, 5122: np.int16}[comp]); (buf.extend(b'\0'*(-len(buf) % 4))); b = x.tobytes(); v = dict(buffer=0, byteOffset=len(buf), byteLength=len(b)); (v.update(target=obj) if obj else None); buf.extend(b); bv.append(v); a = dict(bufferView=len(bv) - 1, componentType=comp, count=len(x), type=tipo); (a.update(normalized=True) if norm else None); (a.update(min=np.atleast_1d(x.min(0)).tolist(), max=np.atleast_1d(x.max(0)).tolist()) if mm else None); ac.append(a); return len(ac) - 1
    MAT = [dict(name='Escama', pbrMetallicRoughness=dict(metallicFactor=.25, roughnessFactor=.38)), dict(name='Piel', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.6)), dict(name='Vitral', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.35, baseColorTexture=dict(index=0)), emissiveTexture=dict(index=0), emissiveFactor=[.35, .35, .35]), dict(name='Ojos', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.12)),
           dict(name='Costura', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.2), emissiveFactor=[.05, .75, .32]), dict(name='Gema', pbrMetallicRoughness=dict(metallicFactor=.15, roughnessFactor=.10), emissiveFactor=[.004, .10, .035]), dict(name='Corazon', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.1), emissiveFactor=[.12, 1.0, .48], extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=1.8)))]
    prims = []; tot = 0
    for k, mi in (('cuerpo', 0), ('piel', 1), ('vela', 2), ('ojos', 3), ('costura', 4), ('gemas', 5), ('corazon', 6)):
        q = g[k]; P, T = q['P'], q['T']; n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); l = np.linalg.norm(n, axis=1); ok = l > 1e-10; T, n, col = T[ok], n[ok]/l[ok, None], np.clip(q['col'][ok], 0, 1); tot += len(T)
        N8 = np.round(np.repeat(n, 3, 0)*127).astype(np.int8); C16 = np.round(np.repeat(col, 3, 0)*65535).astype(np.uint16) if k != 'vela' else np.full((len(T)*3, 3), 65535, np.uint16); cl = np.concatenate([T.reshape(-1)[:, None].astype(np.int64), N8.astype(np.int64), C16.astype(np.int64)], 1); _, un, inv = np.unique(cl, axis=0, return_index=True, return_inverse=True); vi = T.reshape(-1)[un]
        W = q['W'][vi]; J = q['J'][vi]; o = np.argsort(-W, 1); W = np.take_along_axis(W, o, 1); J = np.take_along_axis(J, o, 1); W = W/W.sum(1, keepdims=True); W8 = np.round(W*255).astype(int); W8[:, 0] += 255 - W8.sum(1); J = np.where(W8 > 0, J, 0)
        at = dict(POSITION=mete(P[vi], 'VEC3', 5126, 34962, mm=True), NORMAL=mete((lambda v: v/np.linalg.norm(v, axis=1, keepdims=True))(N8[un].astype(float)), 'VEC3', 5126, 34962), JOINTS_0=mete(J[:, :4], 'VEC4', 5121, 34962), WEIGHTS_0=mete(W8[:, :4], 'VEC4', 5121, 34962, True))
        if W8[:, 4:].any(): at.update(JOINTS_1=mete(J[:, 4:], 'VEC4', 5121, 34962), WEIGHTS_1=mete(W8[:, 4:], 'VEC4', 5121, 34962, True))
        if k == 'vela': at['TEXCOORD_0'] = mete(uv_alas(P)[vi], 'VEC2', 5126, 34962)
        else: at['COLOR_0'] = mete(np.concatenate([C16[un], np.full((len(un), 1), 65535, np.uint16)], 1), 'VEC4', 5123, 34962, True)
        prims.append(dict(attributes=at, indices=mete(np.asarray(inv).reshape(-1), 'SCALAR', 5125, 34963), material=mi))
    ibm = np.tile(np.eye(4), (nb, 1, 1)); ibm[:, 3, :3] = -piv; nodos = [dict(name=n, translation=(piv[i] - (piv[pad[i]] if pad[i] >= 0 else 0)).tolist()) for i, n in enumerate(NOM)]
    for i, p in enumerate(pad): (nodos[p].setdefault('children', []).append(i) if p >= 0 else None)
    piel = dict(inverseBindMatrices=mete(ibm.reshape(-1, 16), 'MAT4', 5126), joints=list(range(nb)), skeleton=0); nodos += [dict(name='Dragon', mesh=0, skin=0), dict(name='Dragon_Esmeralda', children=[0, nb])]; an = []; quieto = 0
    LOC = {}
    for nom, (dur, bucle, f) in C.CLIPS.items():
        n = int(round(dur*fps)); v = 3 if bucle else 1; R, X = A.hornea(f, dur*v + 2/fps, fps, 1.0 if bucle else .6); k = int(round(dur*(v - 1)*fps)); R, X = np.asarray(R[k:k + n + 1], float), np.asarray(X[k:k + n + 1], float)
        if bucle: av = X[-1, 0] - X[0, 0]; X = X - X[0, 0]*[1, 0, 1] - np.linspace(0, 1, n + 1)[:, None, None]*av           # las marchas caminan en el sitio
        Q, L = np.zeros((n + 1, nb, 4)), np.zeros((n + 1, nb, 3))
        for i in range(nb):
            p = pad[i]; Rl = np.einsum('tji,tjk->tik', R[:, p], R[:, i]) if p >= 0 else R[:, i]; L[:, i] = np.einsum('tji,tj->ti', R[:, p], X[:, i] - X[:, p]) if p >= 0 else X[:, i]; q = np.array([a_cuat(r) for r in Rl])[:, [1, 2, 3, 0]]; Q[:, i] = q*np.cumprod(np.concatenate([[1], np.where((q[1:]*q[:-1]).sum(1) < 0, -1, 1)]))[:, None]
        if bucle:                                                                    # lo que falta para calzar se reparte en la vuelta
            u = np.linspace(0, 1, n + 1)[:, None, None]; sg = np.where((Q[-1]*Q[0]).sum(-1) < 0, -1, 1)[:, None]; Q = Q + u*(Q[0]*sg - Q[-1]); Q /= np.linalg.norm(Q, axis=-1, keepdims=True); L = L + u*(L[0] - L[-1])
        LOC[nom] = [n, bucle, Q, L]
    SALE = {**{k: 'Guardia' for k in LOC}, **{k: 'Idle' for k in ('Abre_las_alas', 'Ternura', 'Orgullo', 'Pena', 'Desprecio')}, 'Despierta': 'Dormido'}; LLEGA = {**SALE, 'Despierta': 'Idle', 'Muerte': None}
    for nom, (n, bucle, Q, L) in LOC.items():                                        # cada acción sale de su reposo y vuelve a él, también con la cola
        if bucle: continue
        t = np.arange(n + 1)/fps; ss = lambda x: np.clip(x, 0, 1)**2*(3 - 2*np.clip(x, 0, 1))
        for ref, w in ((SALE[nom], 1 - ss(t/.35)), (LLEGA[nom], 1 - ss((t[-1] - t)/.60))):
            if ref is None: continue
            q0, l0 = LOC[ref][2][0], LOC[ref][3][0]; w = w[:, None, None]; sg = np.where((Q[:, 1:]*q0[None, 1:]).sum(-1, keepdims=True) < 0, -1, 1); Q[:, 1:] = Q[:, 1:]*(1 - w) + q0[None, 1:]*sg*w; Q[:, 1:] /= np.linalg.norm(Q[:, 1:], axis=-1, keepdims=True); L[:, 1:] = L[:, 1:]*(1 - w) + l0[None, 1:]*w
    for nom, (n, bucle, Q_, L_) in LOC.items():
        t = mete(np.arange(n + 1)/fps, 'SCALAR', 5126, mm=True); cs, sa = [], []
        for i in range(nb):
            Q, Xl = Q_[:, i], L_[:, i]
            for camino, v, tp in (('rotation', Q, 'VEC4'), ('translation', Xl, 'VEC3')):
                if np.abs(v - v[0]).max() < 1e-5:
                    if camino == 'translation' and np.abs(v[0] - nodos[i]['translation']).max() < 1e-4 or camino == 'rotation' and abs(v[0][3]) > .999999: continue
                    quieto += 1; vv, tk = v[:1], mete([0.0], 'SCALAR', 5126, mm=True)
                else: vv, tk = v, t
                sa.append(dict(input=tk, output=mete(vv, tp, 5126), interpolation='LINEAR')); cs.append(dict(sampler=len(sa) - 1, target=dict(node=i, path=camino)))
        an.append(dict(name=nom + ('_loop' if bucle else ''), channels=cs, samplers=sa))
    from PIL import Image; import io; b = io.BytesIO(); Image.open(f'{AQ}/vitral.png').convert('RGB').save(b, 'JPEG', quality=90); buf.extend(b'\0'*(-len(buf) % 4)); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b.getvalue()))); buf.extend(b.getvalue()); buf.extend(b'\0'*(-len(buf) % 4))
    J = dict(asset=dict(version='2.0', generator='esmeralda_glb.py'), scene=0, scenes=[dict(nodes=[nb + 1])], nodes=nodos, meshes=[dict(name='Dragon', primitives=prims)], skins=[piel], materials=MAT, animations=an, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))], images=[dict(bufferView=len(bv) - 1, mimeType='image/jpeg')], textures=[dict(source=0, sampler=0)], samplers=[dict(magFilter=9729, minFilter=9987)], extensionsUsed=['KHR_materials_emissive_strength'])
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); open(ruta, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf)); print(ruta, round(os.path.getsize(ruta)/1e6, 1), 'MB', tot, 'triángulos', nb, 'huesos', len(an), 'animaciones')
if __name__ == '__main__': vitral(f'{AQ}/vitral.png') if sys.argv[1] == 'vitral' else glb(sys.argv[1])

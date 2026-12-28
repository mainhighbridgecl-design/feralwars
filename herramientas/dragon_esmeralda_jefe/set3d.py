"""Set de filmación con Cycles: materiales, mallas que se actualizan cuadro a cuadro desde numpy, luces, cámara y fotos."""
import bpy, math, os, time, numpy as np
from mathutils import Matrix
B = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)       # y arriba del juego -> z arriba de Blender

def limpio(W, H_, muestras=8, denoise=True, semilla=0, rebotes=4):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H_, 100; c = sc.cycles; c.device = 'CPU'; c.samples = muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.use_denoising = denoise
    c.use_light_tree = False; c.max_bounces = rebotes; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = rebotes; c.transparent_max_bounces = 6; c.volume_bounces = 0; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 12; c.seed = semilla; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'; c.blur_glossy = .6
    try: c.denoising_quality = 'FAST' if muestras < 24 else 'HIGH'
    except Exception: pass
    r.use_persistent_data = True; r.film_transparent = False; sc.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'; return sc

def nodos(nombre):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt
def N(nt, tipo, _in=None, **kw):
    n = nt.nodes.new(tipo)
    for k, v in kw.items(): setattr(n, k, v)
    for k, v in (_in or {}).items():
        s = n.inputs[k]
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, s)
        else: s.default_value = v
    return n
def atr(nt, n): return N(nt, 'ShaderNodeAttribute', attribute_name=n)
def mate(nt, op, a, b=0.0, c=0.0, clamp=False): return N(nt, 'ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
def mezcla(nt, f, a, b, modo='MIX'):
    n = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type=modo); n.inputs[0].default_value = f if not isinstance(f, bpy.types.NodeSocket) else 0
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[i])
        elif i: n.inputs[i].default_value = (*v, 1)[:4]
    return n.outputs[2]
def rampa(nt, f, claves):
    n = N(nt, 'ShaderNodeValToRGB', {0: f}); e = n.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position = claves[0][0]; e[0].color = (*claves[0][1], 1)
    for p, c in claves[1:]: q = e.new(p); q.color = (*c, 1)
    return n.outputs[0]
def fin(m, nt, sh):
    nt.links.new(sh, N(nt, 'ShaderNodeOutputMaterial').inputs[0])
    try: m.cycles.emission_sampling = 'NONE'          # lo que brilla no se muestrea como luz: para alumbrar van luces de punto
    except Exception: pass
    return m

VERDE = (.06, 1.0, .42); VIVO = (.30, 1.0, .62)
def materiales(aire=lambda nt, sh: sh):
    """Los del dragón. «luz» es un número por vértice que se cambia en cada cuadro: por ahí corre el brillo."""
    M = {}
    m, nt = nodos('escama'); c = atr(nt, 'Col'); l = atr(nt, 'luz'); p = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c.outputs['Color'], 'Metallic': .30, 'Roughness': .36, 'Coat Weight': .45, 'Coat Roughness': .16, 'Coat Tint': (.75, 1, .85, 1), 'Emission Color': (*VERDE, 1), 'Emission Strength': l.outputs['Fac']}); M['cuerpo'] = fin(m, nt, p.outputs[0])
    m, nt = nodos('piel'); c = atr(nt, 'Col'); l = atr(nt, 'luz'); p = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c.outputs['Color'], 'Roughness': .55, 'Emission Color': (.10, 1.0, .46, 1), 'Emission Strength': l.outputs['Fac']}); M['piel'] = fin(m, nt, p.outputs[0])
    m, nt = nodos('gema'); c = atr(nt, 'Col'); l = atr(nt, 'luz'); lw = N(nt, 'ShaderNodeLayerWeight', {'Blend': .35}); g = N(nt, 'ShaderNodeNewGeometry'); esp = N(nt, 'ShaderNodeTexNoise', {'Vector': atr(nt, 'rep').outputs['Vector'], 'Scale': 1.3, 'Detail': 1.0, 'Distortion': .6}); jar = rampa(nt, esp.outputs[0], [(.30, (.62, .62, .62)), (.52, (1, 1, 1)), (.72, (1.45, 1.45, 1.45))])
    col = mezcla(nt, 1.0, c.outputs['Color'], jar, 'MULTIPLY'); f = mate(nt, 'MULTIPLY_ADD', mate(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), .55, .10); em = mate(nt, 'MULTIPLY', f, l.outputs['Fac']); v = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': .02, 'IOR': 1.58, 'Transmission Weight': 1.0, 'Specular IOR Level': .7}); d = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': .10, 'Metallic': .15, 'Coat Weight': 1.0, 'Coat Roughness': .03, 'Emission Color': col, 'Emission Strength': em}); M['gemas'] = fin(m, nt, aire(nt, N(nt, 'ShaderNodeMixShader', {0: .52, 1: v.outputs[0], 2: d.outputs[0]}).outputs[0]))
    for n, fz in (('corazon', 1.0), ('costura', 1.0)):
        m, nt = nodos(n); l = atr(nt, 'luz'); lw = N(nt, 'ShaderNodeLayerWeight', {'Blend': .5}); col = mezcla(nt, lw.outputs['Facing'], (.40, 1.0, .68) if n == 'corazon' else (.12, .95, .45), (.02, .60, .24)); d = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': (.05, .8, .35, 1), 'Roughness': .06, 'Coat Weight': 1.0, 'Emission Color': col, 'Emission Strength': l.outputs['Fac']}); M[n] = fin(m, nt, d.outputs[0])
    m, nt = nodos('ojos'); c = atr(nt, 'Col'); l = atr(nt, 'luz'); p = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c.outputs['Color'], 'Roughness': .12, 'Coat Weight': 1.0, 'Coat Roughness': .02, 'Emission Color': c.outputs['Color'], 'Emission Strength': l.outputs['Fac']}); M['ojos'] = fin(m, nt, p.outputs[0])
    # membrana: vitral. Celdas con su tono, plomo oscuro entre ellas, y luz que la atraviesa
    m, nt = nodos('vela'); c = atr(nt, 'Col'); rp = atr(nt, 'rep').outputs['Vector']; ex = atr(nt, 'ex').outputs['Vector']; l = atr(nt, 'luz'); de = N(nt, 'ShaderNodeTexNoise', {'Vector': rp, 'Scale': 2.2}); rp2 = N(nt, 'ShaderNodeVectorMath', {0: rp, 1: N(nt, 'ShaderNodeVectorMath', {0: de.outputs['Color'], 3: .16}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    q = N(nt, 'ShaderNodeVectorMath', {0: rp2, 1: (1.0, .25, 1.0)}, operation='MULTIPLY').outputs[0]; ce = N(nt, 'ShaderNodeTexVoronoi', {'Vector': q, 'Scale': 3.4}); bo = N(nt, 'ShaderNodeTexVoronoi', {'Vector': q, 'Scale': 3.4}, feature='DISTANCE_TO_EDGE'); fi = N(nt, 'ShaderNodeTexVoronoi', {'Vector': q, 'Scale': 10.5}, feature='DISTANCE_TO_EDGE')
    sep = N(nt, 'ShaderNodeSeparateColor', {0: ce.outputs['Color']}); tono = mate(nt, 'MULTIPLY_ADD', sep.outputs[0], .85, .50); col = N(nt, 'ShaderNodeVectorMath', {0: c.outputs['Color'], 3: tono}, operation='SCALE').outputs[0]; col = mezcla(nt, mate(nt, 'MULTIPLY', sep.outputs[1], .28), col, (.30, .85, .20)); plo = mate(nt, 'SUBTRACT', 1.0, mate(nt, 'MULTIPLY', bo.outputs[0], 26.0), clamp=True); plo2 = mate(nt, 'MULTIPLY', mate(nt, 'SUBTRACT', 1.0, mate(nt, 'MULTIPLY', fi.outputs[0], 17.0), clamp=True), .42); ven = mate(nt, 'MAXIMUM', plo, plo2); col = mezcla(nt, ven, col, (.004, .040, .022)); tr = N(nt, 'ShaderNodeBsdfTranslucent', {0: col}); df = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': .30, 'Coat Weight': .35, 'Coat Roughness': .12, 'Emission Color': col, 'Emission Strength': l.outputs['Fac']}); M['vela'] = fin(m, nt, N(nt, 'ShaderNodeMixShader', {0: .60, 1: df.outputs[0], 2: tr.outputs[0]}).outputs[0])
    return M

def simple(nombre, col=(.5, .5, .5), rug=.7, met=0.0, emi=None, fuerza=1.0, atrib=False):
    m, nt = nodos(nombre); p = N(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': atr(nt, 'Col').outputs['Color'] if atrib else (*col, 1), 'Roughness': rug, 'Metallic': met})
    if emi is not None: p.inputs['Emission Color'].default_value = (*emi, 1); p.inputs['Emission Strength'].default_value = fuerza
    return fin(m, nt, p.outputs[0])

class MallaB:
    """Una malla de Blender alimentada con numpy. liso: comparte vértices y suaviza; si no, caras planas."""
    def __init__(s, nombre, g, mat, liso=False, luz=0.0):
        s.g = g; s.liso = liso; T = g['T']; s.idx = None if liso else T.reshape(-1); me = bpy.data.meshes.new(nombre); s.me = me; nv = len(g['P']) if liso else len(T)*3; nt = len(T)
        me.vertices.add(nv); me.loops.add(nt*3); me.polygons.add(nt); me.loops.foreach_set('vertex_index', (T if liso else np.arange(nt*3)).reshape(-1).astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, nt*3, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(nt, liso)); s.o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(s.o); me.materials.append(mat); s.pon(g['P'])
        me.update(calc_edges=True)
        ca = me.attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); C = np.ones((nt*3, 4), np.float32); C[:, :3] = np.repeat(g['col'], 3, 0); ca.data.foreach_set('color', C.reshape(-1))
        s.luz_a = me.attributes.new('luz', 'FLOAT', 'CORNER'); s.brillo(np.repeat(g['br'], 3)*1.0 if luz is None else np.full(nt*3, luz)); r = me.attributes.new('rep', 'FLOAT_VECTOR', 'POINT'); r.data.foreach_set('vector', B(s.elige(g['P'])).astype(np.float32).reshape(-1)); x = me.attributes.new('ex', 'FLOAT_VECTOR', 'POINT'); x.data.foreach_set('vector', s.elige(g['ex']).astype(np.float32).reshape(-1))
    def elige(s, A): return A if s.liso else A[s.idx]
    def pon(s, P): s.me.vertices.foreach_set('co', B(s.elige(np.asarray(P))).astype(np.float32).reshape(-1)); s.me.update()
    def brillo(s, L): s.me.attributes['luz'].data.foreach_set('value', np.asarray(L, np.float32).reshape(-1)); s.me.update()          # por esquina
    def brillo_cara(s, L): s.brillo(np.repeat(L, 3))

def malla_fija(nombre, P, T, mat, col=None, liso=False):
    n = len(T); g = dict(P=np.asarray(P, float), T=np.asarray(T, int), col=np.broadcast_to(np.asarray((1, 1, 1) if col is None else col, float), (n, 3)), br=np.zeros(n), ex=np.zeros((len(P), 3))); return MallaB(nombre, g, mat, liso)

def camara(pos, mira, fov=35, gira=0.0, foco=None, f=None):
    sc = bpy.context.scene; o = sc.camera
    if o is None: c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = 'VERTICAL'; c.clip_end = 900
    pos, mira = np.asarray(pos, float), np.asarray(mira, float); fz = mira - pos; fz /= np.linalg.norm(fz); r = np.cross(fz, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, fz); c_, s_ = math.cos(math.radians(gira)), math.sin(math.radians(gira)); r, u = r*c_ + u*s_, u*c_ - r*s_
    R = np.stack([B(r), B(u), B(-fz)], 1); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = B(pos); o.matrix_world = Matrix(M.tolist()); o.data.angle_y = math.radians(fov); o.data.dof.use_dof = f is not None
    if f is not None: o.data.dof.focus_distance = float(np.linalg.norm(np.asarray(foco if foco is not None else mira) - pos)); o.data.dof.aperture_fstop = f
    return pos, r, u, fz
def sol(nombre, desde, col, fuerza, ang=2.0):
    o = bpy.data.objects.get(nombre)
    if o is None: l = bpy.data.lights.new(nombre, 'SUN'); o = bpy.data.objects.new(nombre, l); bpy.context.scene.collection.objects.link(o)
    d = B(np.asarray(desde, float)); from mathutils import Vector; o.rotation_euler = Vector(d.tolist()).to_track_quat('Z', 'Y').to_euler(); o.data.energy = fuerza; o.data.color = col; o.data.angle = math.radians(ang); return o
def punto(nombre, p, col, fuerza, r=.3):
    o = bpy.data.objects.get(nombre)
    if o is None: l = bpy.data.lights.new(nombre, 'POINT'); o = bpy.data.objects.new(nombre, l); bpy.context.scene.collection.objects.link(o)
    o.location = B(np.asarray(p, float)).tolist(); o.data.energy = fuerza; o.data.color = col; o.data.shadow_soft_size = r; o.hide_render = fuerza <= .01; return o
def area(nombre, p, mira, col, fuerza, tam=3.0):
    o = bpy.data.objects.get(nombre)
    if o is None: l = bpy.data.lights.new(nombre, 'AREA'); o = bpy.data.objects.new(nombre, l); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; o.visible_glossy = False
    from mathutils import Vector; o.location = B(np.asarray(p, float)).tolist(); o.rotation_euler = Vector((B(np.asarray(p, float)) - B(np.asarray(mira, float))).tolist()).to_track_quat('Z', 'Y').to_euler(); o.data.energy = fuerza; o.data.color = col; o.data.size = tam; return o
def fondo(claves, fuerza=1.0):
    """Cielo en degradé por altura."""
    sc = bpy.context.scene; w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); tc = N(nt, 'ShaderNodeTexCoord'); z = N(nt, 'ShaderNodeSeparateXYZ', {0: tc.outputs['Generated']}).outputs[2]; f = mate(nt, 'MULTIPLY_ADD', z, .5, .5); c = rampa(nt, f, claves); b = N(nt, 'ShaderNodeBackground', {0: c, 1: fuerza}); nt.links.new(b.outputs[0], N(nt, 'ShaderNodeOutputWorld').inputs[0]); return w

def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-9), 1/2.4) - .055)
def tono_cine(x, exp=1.0):
    """Curva suave que guarda el color de lo que brilla (no lo vuelve blanco de golpe)."""
    x = np.maximum(x, 0)*exp; m = x.max(-1, keepdims=True); f = lambda v: (v*(2.51*v + .03))/(v*(2.43*v + .59) + .14); a = f(x); b = x/np.maximum(m, 1e-6)*f(m); return np.clip(.55*a + .45*b, 0, 1)

def dispara(ruta=f'/dev/shm/_c{os.getpid()}.exr'):
    sc = bpy.context.scene; vl = sc.view_layers[0]; vl.use_pass_z = True; vl.pass_alpha_threshold = .30; vl.cycles.denoising_store_passes = False;  r = sc.render; r.image_settings.media_type = 'MULTI_LAYER_IMAGE' if hasattr(r.image_settings, 'media_type') else r.image_settings.color_mode; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'NONE' if 'NONE' in [i.identifier for i in r.image_settings.bl_rna.properties['exr_codec'].enum_items] else 'ZIPS'; r.filepath = ruta; bpy.ops.render.render(write_still=True); return lee(ruta)
def lee(ruta):
    """Imagen lineal (H, W, 3) y distancia al frente (0 a 1, sobre 600)."""
    import OpenEXR; ch = {}
    for p in OpenEXR.File(ruta, separate_channels=False).parts: ch.update(p.channels)
    im = next(v for k, v in ch.items() if 'ombined' in k).pixels; z = next((v for k, v in ch.items() if 'Depth' in k), None); return np.array(im, np.float32)[..., :3], None if z is None else np.nan_to_num(np.array(z.pixels, np.float32), posinf=600, nan=600).clip(0, 600)/600
def florece(im, umbral=1.0, fuerza=.5):
    import cv2; h = im.shape[0]/720; q = np.maximum(im - umbral, 0); q = np.minimum(q, 6); s = cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); b = sum(cv2.GaussianBlur(s, (0, 0), k*h/2)*w for k, w in ((4, .45), (14, .32), (40, .23))); return im + cv2.resize(b, (im.shape[1], im.shape[0]))*fuerza
def guarda(im, ruta, exp=1.0, bloom=.5): import cv2; o = (srgb(tono_cine(florece(im, 1.0, bloom), exp))*255 + .5).astype(np.uint8); cv2.imwrite(ruta, o[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94]); return o

import bpy,sys
from mathutils import Vector
inp,outp=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=60
bpy.ops.import_scene.gltf(filepath=inp,import_shading='NORMALS')
s=bpy.context.scene
s.world=bpy.data.worlds.new('Niebla')
s.world.color=(.24,.33,.4)
for pos,power,size,clr in [((4,-4,7),680,5,(1,.87,.7)),((-4,-2,5),550,4,(.78,.9,1)),((0,3.5,5),720,3,(1,.8,.52))]:
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object
 o.data.energy=power;o.data.size=size;o.data.color=clr
 o.rotation_euler=(Vector((0,0,1.2))-o.location).to_track_quat('-Z','Y').to_euler()
s.render.fps=60
clips=[('Carrera',60),('Trote',80),('Salida_Frenada',240),('Reposo',300),('Curiosidad',180),('Alerta',180),('Enfado',180),('Olfateo',180),('Bostezo',180),('Calma',180),]
es_dragon='Dragon' in inp
clips+=([('Rugido',180),('Aleteo',132),('Planeo',120),('Despegue_Aterrizaje',360)] if es_dragon else [('Bufido',180)])
agendas={}
dur=1
for nom,cant in clips:
 s.timeline_markers.new(nom,frame=dur)
 agendas[nom]=dur
 dur+=cant
s.frame_start=1;s.frame_end=dur-1
s.frame_set(1)
for ob in list(s.objects):
 ad=ob.animation_data
 if not ad:continue
 actions={tr.name:tr.strips[0].action for tr in ad.nla_tracks}
 ad.action=None
 for tr in list(ad.nla_tracks):ad.nla_tracks.remove(tr)
 pista=ad.nla_tracks.new();pista.name="Montura"
 for nom,cuadros in clips:
  assert nom in actions
  act=actions[nom]
  clip=pista.strips.new(nom,agendas[nom],act)
  clip.name=nom
  clip.extrapolation='NOTHING'
  clip.blend_type='REPLACE'
  clip.use_auto_blend=False
  clip.blend_in=clip.blend_out=0.
bpy.ops.object.camera_add(location=(-5.7,-3.2,2.1))
cam=bpy.context.object;cam.name='Perfil de carrera'
cam.rotation_euler=(Vector((0,0,1.04))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=7.95 if es_dragon else 4.82;s.camera=cam
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=100
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True
s.render.filepath='//Montura.png'
s.sync_mode='FRAME_DROP'
s.frame_set(2)
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active
  sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=11.
  sp.shading.type='SOLID';sp.shading.color_type='VERTEX'
  sp.overlay.show_overlays=False
print("MARCAS",agendas)
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=outp,compress=True)
